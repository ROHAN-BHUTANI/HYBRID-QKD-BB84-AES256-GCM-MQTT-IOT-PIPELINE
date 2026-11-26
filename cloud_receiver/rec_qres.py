# -*- coding: utf-8 -*-
"""
Q-Res Cloud Ingestion Receiver.
Subscribes to encrypted telemetry over MQTT, resolves candidate AES keys in O(1)
time via AssociativeKeyStore (eliminating blind trial decryption), verifies 128-bit
GHASH authentication tags, enforces RFC 4303 sliding window anti-replay filtering,
and persists records into SQLite.
"""
import json
import logging
import os
import sys
import threading
import time
from typing import Optional, Callable, Dict, Any, Tuple

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cryptography.exceptions import InvalidTag

import config
from iot_client.crypto_utils import CryptoUtils
from cloud_receiver.database import DatabaseManager
from cloud_receiver.receiver import SlidingWindowAntiReplay
from cloud_receiver.aks import AssociativeKeyStore
from broker.broker_bridge import get_mqtt_client, BaseMQTTClient
from qkd.models import SecurityMode, SecurityPolicy

logger = logging.getLogger(__name__)


class CloudReceiverQRes:
    """
    Q-Res Cloud Ingestion Engine with O(1) Associative Key Store lookup.
    """

    def __init__(
        self,
        aks: AssociativeKeyStore,
        db_manager: Optional[DatabaseManager] = None,
        on_message_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
        client_id: Optional[str] = None,
        policy: SecurityPolicy = SecurityPolicy.AVAILABILITY_ORIENTED,
    ):
        self.aks = aks
        self.db = db_manager or DatabaseManager()
        self.on_message_callback = on_message_callback
        self.mqtt_client: BaseMQTTClient = get_mqtt_client(client_id or "cloud_receiver_qres_sub")
        self.is_subscribed = False
        self.policy = policy

        self.anti_replay = SlidingWindowAntiReplay(window_size=64)

        # Operational metrics
        self.total_received: int = 0
        self.total_authenticated_quantum: int = 0
        self.total_authenticated_degraded: int = 0
        self.total_delivered_on_time: int = 0
        self.total_delivered_late: int = 0
        self.total_rejected_tag: int = 0
        self.total_rejected_replay: int = 0
        self.total_rejected_missing_key: int = 0

    def start(self):
        """Connects to MQTT broker and subscribes to data topic."""
        self.mqtt_client.connect()
        self.mqtt_client.subscribe(config.MQTT_TOPIC_DATA, self._on_mqtt_message)
        self.is_subscribed = True
        logger.info("[CloudReceiverQRes] Subscribed to %s", config.MQTT_TOPIC_DATA)

    def stop(self):
        """Disconnects from MQTT broker."""
        self.mqtt_client.disconnect()
        self.is_subscribed = False
        logger.info("[CloudReceiverQRes] Stopped and disconnected")

    def _on_mqtt_message(self, topic: str, payload_str: str):
        """Processes incoming encrypted MQTT envelope."""
        recv_time_ns = time.time_ns()
        self.total_received += 1

        try:
            envelope = json.loads(payload_str)
        except Exception as e:
            logger.error("[CloudReceiverQRes] Malformed JSON: %s", e)
            return

        sent_time_ns = envelope.get("timestamp_ns", recv_time_ns)
        gen_time_ns = envelope.get("generation_time_ns", sent_time_ns)
        e2e_latency_ms = max(0.0, (recv_time_ns - gen_time_ns) / 1_000_000.0)
        deadline_ms = envelope.get("deadline_ms", None)

        device_id = envelope.get("device_id", "UNKNOWN_DEVICE")
        epoch = envelope.get("epoch")
        key_id = envelope.get("key_id")
        sec_mode = envelope.get("sec_mode", SecurityMode.NORMAL_QUANTUM.value)
        seq = envelope.get("seq")
        experiment_id = envelope.get("experiment_id")

        # Strict quantum policy enforcement at receiver
        if (self.policy == SecurityPolicy.STRICT_QUANTUM or self.policy == "STRICT_QUANTUM") and sec_mode != SecurityMode.NORMAL_QUANTUM.value:
            self.total_rejected_missing_key += 1
            logger.warning("[CloudReceiverQRes] Strict policy rejected non-quantum packet from %s (seq=%s)", device_id, seq)
            if self.on_message_callback:
                self.on_message_callback({
                    "status": "REJECTED_STRICT_POLICY_VIOLATION",
                    "device_id": device_id,
                    "seq": seq,
                    "reading_id": seq,
                    "sec_mode": sec_mode,
                    "e2e_latency_ms": e2e_latency_ms,
                    "is_on_time": False,
                })
            return

        if epoch is None or key_id is None:
            self.total_rejected_missing_key += 1
            logger.warning("[CloudReceiverQRes] Missing epoch/key_id metadata from %s", device_id)
            return

        # ------------------------------------------------------------------
        # Deterministic O(1) Key Lookup (NO TRIAL DECRYPTION)
        # ------------------------------------------------------------------
        t_lookup0 = time.perf_counter()
        if sec_mode == SecurityMode.NORMAL_QUANTUM.value:
            key = self.aks.lookup_key(epoch, key_id)
        else:
            # In-Band Degraded Mode: derive session key via HKDF ratchet
            root_epoch = envelope.get("root_epoch")
            root_key_id = envelope.get("root_key_id")
            key = self.aks.derive_degraded_key(
                epoch=epoch,
                key_id=key_id,
                seq=seq,
                root_epoch=root_epoch,
                root_key_id=root_key_id,
            )
        lookup_duration_us = (time.perf_counter() - t_lookup0) * 1_000_000.0

        if not key:
            self.total_rejected_missing_key += 1
            logger.warning("[CloudReceiverQRes] Key not found for epoch=%s, key_id=%s. Rejecting packet.",
                           epoch, key_id)
            if self.db:
                try:
                    self.db.log_security_alert(
                        alert_type="UNKNOWN_OR_EXPIRED_KEY",
                        details=f"Packet from {device_id} rejected: no key found for epoch {epoch}, id {key_id}.",
                        device_id=device_id,
                        severity="HIGH",
                    )
                except Exception as dbe:
                    logger.error("[CloudReceiverQRes] DB alert error: %s", dbe)
            return

        # ------------------------------------------------------------------
        # Authenticated Decryption with exact key and canonical bound AAD
        # ------------------------------------------------------------------
        try:
            expected_aad = CryptoUtils.build_canonical_aad(
                device_id=device_id,
                epoch=epoch,
                key_id=key_id,
                sec_mode=sec_mode,
                seq=seq if seq is not None else 0,
                protocol_version=envelope.get("protocol_version", "2.0"),
                root_epoch=envelope.get("root_epoch"),
                root_key_id=envelope.get("root_key_id"),
            )
            decrypted_data, dec_latency_ms = CryptoUtils.decrypt_payload(key, envelope, associated_data=expected_aad)

            reading_id = decrypted_data.get("reading_id", seq)
            sensor_ts = decrypted_data.get("timestamp", "")
            temp = decrypted_data.get("temperature_c")
            humidity = decrypted_data.get("humidity_percent")
            pressure = decrypted_data.get("pressure_hpa")

            # Anti-replay sliding window check
            if reading_id is not None:
                is_fresh, replay_reason = self.anti_replay.check_and_update(device_id, reading_id)
                if not is_fresh:
                    self.total_rejected_replay += 1
                    logger.warning("[CloudReceiverQRes] Replay rejected: %s", replay_reason)
                    if self.db:
                        self.db.log_security_alert(
                            alert_type="REPLAY_ATTACK",
                            details=f"Sequence #{reading_id} rejected: {replay_reason}",
                            device_id=device_id,
                            severity="HIGH",
                        )
                    return

            # Evaluate deadline compliance
            is_on_time = True
            if deadline_ms is not None:
                is_on_time = (e2e_latency_ms <= float(deadline_ms))

            if is_on_time:
                self.total_delivered_on_time += 1
                status_str = "AUTHENTICATED" if sec_mode == SecurityMode.NORMAL_QUANTUM.value else "DEGRADED_AUTHENTICATED"
                delivery_status = "ON_TIME"
            else:
                self.total_delivered_late += 1
                status_str = "AUTHENTICATED_LATE" if sec_mode == SecurityMode.NORMAL_QUANTUM.value else "DEGRADED_AUTHENTICATED_LATE"
                delivery_status = "LATE"

            if sec_mode == SecurityMode.NORMAL_QUANTUM.value:
                self.total_authenticated_quantum += 1
            else:
                self.total_authenticated_degraded += 1

            if self.db:
                self.db.log_sensor_reading(
                    device_id=device_id,
                    reading_id=reading_id,
                    sensor_timestamp=sensor_ts,
                    temp=temp,
                    humidity=humidity,
                    pressure=pressure,
                    status=status_str,
                    dec_latency_ms=dec_latency_ms,
                    e2e_latency_ms=e2e_latency_ms,
                    key_id=key_id,
                    experiment_id=experiment_id,
                )

            # Log degraded alert if applicable
            if self.db and sec_mode != SecurityMode.NORMAL_QUANTUM.value:
                self.db.log_security_alert(
                    alert_type="DEGRADED_MODE_TELEMETRY",
                    details=f"Telemetry #{reading_id} received in DEGRADED_CLASSICAL mode under epoch {epoch}",
                    device_id=device_id,
                    severity="MEDIUM",
                )

            if self.on_message_callback:
                self.on_message_callback({
                    "status": status_str,
                    "delivery_status": delivery_status,
                    "is_on_time": is_on_time,
                    "data": decrypted_data,
                    "sec_mode": sec_mode,
                    "epoch": epoch,
                    "key_id": key_id,
                    "dec_latency_ms": dec_latency_ms,
                    "e2e_latency_ms": e2e_latency_ms,
                    "lookup_us": lookup_duration_us,
                    "device_id": device_id,
                    "reading_id": reading_id,
                    "experiment_id": experiment_id,
                })

        except InvalidTag:
            self.total_rejected_tag += 1
            logger.error("[CloudReceiverQRes] Tampering detected from %s! Invalid GMAC tag.", device_id)
            if self.db:
                self.db.log_security_alert(
                    alert_type="INTEGRITY_VIOLATION",
                    details="AES-256-GCM authentication tag mismatch. Ciphertext or metadata altered.",
                    device_id=device_id,
                    severity="CRITICAL",
                )
            if self.on_message_callback:
                self.on_message_callback({
                    "status": "TAMPERED",
                    "device_id": device_id,
                    "e2e_latency_ms": e2e_latency_ms,
                })
        except Exception as ex:
            logger.error("[CloudReceiverQRes] Processing exception: %s", ex)

    def get_metrics(self) -> Dict[str, Any]:
        """Receiver metrics."""
        return {
            "total_received": self.total_received,
            "total_authenticated_quantum": self.total_authenticated_quantum,
            "total_authenticated_degraded": self.total_authenticated_degraded,
            "total_rejected_tag": self.total_rejected_tag,
            "total_rejected_replay": self.total_rejected_replay,
            "total_rejected_missing_key": self.total_rejected_missing_key,
        }
