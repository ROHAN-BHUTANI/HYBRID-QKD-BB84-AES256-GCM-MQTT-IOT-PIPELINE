# -*- coding: utf-8 -*-
"""
Q-Res Non-Blocking IoT Sensor Publisher.
Implements high-frequency telemetry streaming with zero synchronous QKD blocking:
1. Draws ready quantum keys from QuantumKeyReservoir in O(1) time.
2. Enforces NIST SP 800-38D invocation bounds (M frames per key).
3. If reservoir starves (B(t) == 0), seamlessly transitions to In-Band Degraded Mode
   (IBDM) using authenticated HKDF ratcheting without halting the telemetry loop.
4. Stamps explicit (epoch, key_id, sec_mode, seq) metadata in the envelope.
5. Publishes across native Mosquitto MQTT sockets with QoS 1 delivery confirmations.
"""
import hmac
import hashlib
import json
import logging
import os
import random
import secrets
import sys
import tempfile
import time
from datetime import datetime, timezone
from typing import Optional, Dict, Any, Tuple

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from iot_client.crypto_utils import CryptoUtils
from broker.broker_bridge import get_mqtt_client, BaseMQTTClient
from qkd.models import KeyRecord, KeyStatus, SecurityMode
from qkd.reservoir import QuantumKeyReservoir
from qkd.rate_controller import AdaptiveRateController

logger = logging.getLogger(__name__)


class IoTSensorClientQRes:
    """
    Non-blocking IoT Edge Sensor Client powered by the Q-Res reservoir.
    """

    def __init__(
        self,
        reservoir: QuantumKeyReservoir,
        device_id: str = config.DEVICE_ID,
        max_invocations_per_key: int = 3,
        rate_controller: Optional[AdaptiveRateController] = None,
        initial_seq: int = 0,
        experiment_id: Optional[str] = None,
    ):
        self.reservoir = reservoir
        self.device_id = device_id
        self.max_invocations = max_invocations_per_key
        self.rate_controller = rate_controller
        self.seq_num = initial_seq
        self.experiment_id = experiment_id

        self.mqtt_client: BaseMQTTClient = get_mqtt_client(f"{device_id}_pub")
        self.connected = False

        # Active cryptographic session state
        self._active_key: Optional[bytes] = None
        self._active_key_id: Optional[str] = None
        self._active_epoch: int = 0
        self._active_sec_mode: str = SecurityMode.NORMAL_QUANTUM.value
        self._invocation_count: int = 0
        self._last_quantum_root: Optional[bytes] = None
        self._last_quantum_epoch: Optional[int] = None
        self._last_quantum_key_id: Optional[str] = None

        # Degraded mode tracking & state persistence
        self._state_file = os.path.join(tempfile.gettempdir(), f".qres_state_{device_id}.json")
        self._init_persisted_state(initial_seq)
        self.total_frames_published: int = 0
        self.total_quantum_frames: int = 0
        self.total_degraded_frames: int = 0

    def _init_persisted_state(self, fallback_seq: int):
        try:
            if os.path.exists(self._state_file):
                with open(self._state_file, "r") as f:
                    st = json.load(f)
                    self.seq_num = max(fallback_seq, st.get("seq_num", fallback_seq))
                    self._degraded_epoch_counter = max(900000, st.get("degraded_epoch", 900000))
                    return
        except Exception:
            pass
        self.seq_num = fallback_seq
        self._degraded_epoch_counter = 900000

    def _persist_state(self):
        try:
            temp_path = self._state_file + ".tmp"
            with open(temp_path, "w") as f:
                json.dump({
                    "device_id": self.device_id,
                    "seq_num": self.seq_num,
                    "degraded_epoch": self._degraded_epoch_counter,
                    "last_updated": time.time(),
                }, f)
            os.replace(temp_path, self._state_file)
        except Exception:
            pass

    def connect(self):
        """Connects to MQTT broker."""
        self.mqtt_client.connect()
        self.connected = True
        logger.info("[SensorQRes] Connected to MQTT broker")

    def disconnect(self):
        """Disconnects from MQTT broker."""
        self.mqtt_client.disconnect()
        self.connected = False
        logger.info("[SensorQRes] Disconnected from MQTT broker")

    def generate_sensor_reading(self) -> Dict[str, Any]:
        """Generates realistic synthetic environmental telemetry."""
        self.seq_num += 1
        self._persist_state()
        now_utc = datetime.now(timezone.utc).isoformat()
        temp = round(22.0 + random.uniform(-4.0, 6.0), 2)
        humidity = round(55.0 + random.uniform(-10.0, 15.0), 2)
        pressure = round(1013.25 + random.uniform(-5.0, 5.0), 2)

        return {
            "device_id": self.device_id,
            "reading_id": self.seq_num,
            "timestamp": now_utc,
            "sensor_type": "BME280_ENVIRONMENTAL",
            "temperature_c": temp,
            "humidity_percent": humidity,
            "pressure_hpa": pressure,
        }

    def _ensure_active_key(self):
        """
        Retrieves or rotates the active key.
        NEVER BLOCKS for QKD: draws from reservoir in O(1) or enters IBDM.
        """
        # Key rotation needed if uninitialized or invocation limit reached
        if self._active_key is None or self._invocation_count >= self.max_invocations:
            # Attempt to pop fresh quantum key from reservoir in O(1)
            fresh_record: Optional[KeyRecord] = self.reservoir.pop_key()

            if fresh_record is not None:
                # Normal Quantum Key Available
                self._active_key = fresh_record.key_bytes
                self._active_key_id = fresh_record.key_id
                self._active_epoch = fresh_record.epoch
                self._active_sec_mode = SecurityMode.NORMAL_QUANTUM.value
                self._last_quantum_root = bytes(fresh_record.key_bytes)
                self._last_quantum_epoch = fresh_record.epoch
                self._last_quantum_key_id = fresh_record.key_id
                self._invocation_count = 0

                if self.rate_controller:
                    self.rate_controller.record_key_consumption()

                logger.debug("[SensorQRes] Activated fresh QKD key: epoch=%d, key_id=%s",
                             self._active_epoch, self._active_key_id)

            else:
                # RESERVOIR STARVATION: Activate In-Band Degraded Mode (IBDM)
                if self._last_quantum_root is None:
                    # Uninitialized edge case: generate temporary bootstrap fallback
                    self._last_quantum_root = hashlib.sha256(b"QRES-BOOTSTRAP-FALLBACK-ROOT").digest()
                    self._last_quantum_epoch = 0
                    self._last_quantum_key_id = "BOOTSTRAP"

                if self.rate_controller:
                    self.rate_controller.record_starvation_event()

                self._degraded_epoch_counter += 1
                self._persist_state()
                degraded_epoch = self._degraded_epoch_counter
                degraded_key_id = f"DEGR-{secrets.token_hex(4).upper()}"

                # Derive ephemeral session key via HKDF-Expand
                info = f"QRES-DEGRADED-EPOCH-{degraded_epoch}-TAG-{degraded_key_id}".encode("utf-8")
                prk = hmac.new(b"QRES-IBDM-SALT-V1", self._last_quantum_root, hashlib.sha256).digest()
                okm = hmac.new(prk, info + b"\x01", hashlib.sha256).digest()

                self._active_key = okm[:32]
                self._active_key_id = degraded_key_id
                self._active_epoch = degraded_epoch
                self._active_sec_mode = SecurityMode.DEGRADED_CLASSICAL.value
                self._invocation_count = 0

                logger.warning("[SensorQRes] STARVATION! Activated IBDM degraded ratchet: epoch=%d, key_id=%s",
                               self._active_epoch, self._active_key_id)

    def publish_reading(
        self,
        reading_dict: Optional[Dict[str, Any]] = None,
        tamper: bool = False,
        allocated_key: Optional[KeyRecord] = None,
        sec_mode: Optional[str] = None,
    ) -> Tuple[Optional[Dict[str, Any]], float]:
        """
        Non-blocking telemetry publish.
        Guarantees zero pauses for QKD execution.
        Supports explicit allocated_key from DeadlineAwareKeyTelemetryController
        to guarantee keys are never double-popped or discarded.
        """
        if allocated_key is not None:
            # Explicit key allocated by controller: use directly without popping from reservoir
            self._active_key = allocated_key.key_bytes
            self._active_key_id = allocated_key.key_id
            self._active_epoch = allocated_key.epoch
            self._active_sec_mode = SecurityMode.NORMAL_QUANTUM.value
            self._last_quantum_root = bytes(allocated_key.key_bytes)
            self._last_quantum_epoch = allocated_key.epoch
            self._last_quantum_key_id = allocated_key.key_id
            self._invocation_count = 0
        elif sec_mode == SecurityMode.DEGRADED_CLASSICAL.value:
            if self._active_sec_mode != SecurityMode.DEGRADED_CLASSICAL.value:
                self._ensure_active_key()
        else:
            # Atomic O(1) key check / rotation
            self._ensure_active_key()

        self._invocation_count += 1
        self.total_frames_published += 1

        if self._active_sec_mode == SecurityMode.NORMAL_QUANTUM.value:
            self.total_quantum_frames += 1
        else:
            self.total_degraded_frames += 1

        if reading_dict is None:
            reading_dict = self.generate_sensor_reading()
        else:
            reading_dict["device_id"] = self.device_id

        seq = reading_dict.get("reading_id", self.seq_num)
        root_ep = self._last_quantum_epoch if self._active_sec_mode == SecurityMode.DEGRADED_CLASSICAL.value else None
        root_kid = self._last_quantum_key_id if self._active_sec_mode == SecurityMode.DEGRADED_CLASSICAL.value else None

        # Build canonical length-prefixed AAD to bind envelope metadata
        aad = CryptoUtils.build_canonical_aad(
            device_id=self.device_id,
            epoch=self._active_epoch,
            key_id=self._active_key_id,
            sec_mode=self._active_sec_mode,
            seq=seq,
            protocol_version=CryptoUtils.PROTOCOL_VERSION,
            root_epoch=root_ep,
            root_key_id=root_kid,
        )

        # Encrypt with AES-256-GCM using active key and bound AAD
        t0 = time.perf_counter()
        envelope, _ = CryptoUtils.encrypt_payload(self._active_key, reading_dict, associated_data=aad)
        enc_time_ms = (time.perf_counter() - t0) * 1000.0

        # Stamp explicit Q-Res protocol metadata in header
        envelope["protocol_version"] = CryptoUtils.PROTOCOL_VERSION
        envelope["epoch"] = self._active_epoch
        envelope["key_id"] = self._active_key_id
        envelope["sec_mode"] = self._active_sec_mode
        if self._active_sec_mode == SecurityMode.DEGRADED_CLASSICAL.value:
            envelope["root_epoch"] = root_ep
            envelope["root_key_id"] = root_kid
        envelope["seq"] = seq
        gen_ns = reading_dict.get("generation_time_ns", time.time_ns()) if reading_dict else time.time_ns()
        deadline_ms = reading_dict.get("deadline_ms", 200.0) if reading_dict else 200.0
        envelope["generation_time_ns"] = gen_ns
        envelope["deadline_ms"] = deadline_ms
        envelope["timestamp_ns"] = time.time_ns()
        if self.experiment_id:
            envelope["experiment_id"] = self.experiment_id

        # Intentional tampering for security test suites
        if tamper:
            raw_ct = list(envelope["ciphertext"])
            raw_ct[0] = 'Z' if raw_ct[0] != 'Z' else 'Y'
            envelope["ciphertext"] = "".join(raw_ct)

        # Publish over MQTT socket
        payload_str = json.dumps(envelope)
        self.mqtt_client.publish(config.MQTT_TOPIC_DATA, payload_str)

        return envelope, enc_time_ms

    def get_metrics(self) -> Dict[str, Any]:
        """Publisher diagnostic metrics."""
        return {
            "device_id": self.device_id,
            "connected": self.connected,
            "total_frames_published": self.total_frames_published,
            "total_quantum_frames": self.total_quantum_frames,
            "total_degraded_frames": self.total_degraded_frames,
            "active_epoch": self._active_epoch,
            "active_key_id": self._active_key_id,
            "active_sec_mode": self._active_sec_mode,
            "invocations_on_active_key": self._invocation_count,
            "max_invocations": self.max_invocations,
        }
