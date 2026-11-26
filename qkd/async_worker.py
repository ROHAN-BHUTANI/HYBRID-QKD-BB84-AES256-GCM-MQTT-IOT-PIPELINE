# -*- coding: utf-8 -*-
"""
Q-Res Asynchronous QKD Producer Daemon.
Executes Qiskit Aer BB84 circuit simulation, modified 4-pass Cascade reconciliation,
and 2-universal Toeplitz privacy amplification in an independent background worker thread.
Maintains reservoir depth between B_low and B_high without ever blocking the telemetry stream.
"""
import logging
import secrets
import threading
import time
from typing import Optional, Callable, Dict, Any

import config
from qkd.bb84 import BB84Simulator
from qkd.models import KeyRecord, KeyStatus
from qkd.reservoir import QuantumKeyReservoir

logger = logging.getLogger(__name__)


class AsyncQKDWorker:
    """
    Dedicated background producer daemon that replenishes the QuantumKeyReservoir.
    
    Invariants:
    1. Operates on its own OS thread; never invokes telemetry publishing.
    2. Respects B_high hysteresis; sleeps when reservoir is sufficiently full.
    3. Respects QBER abort thresholds; drops insecure keys immediately.
    4. Attaches full statistical metadata to all validated keys.
    """

    def __init__(
        self,
        reservoir: QuantumKeyReservoir,
        num_qubits: int = config.NUM_QUBITS,
        channel_noise_lambda: float = 0.0,
        enable_eve: bool = False,
        p_eve: float = 0.0,
        key_delivery_callback: Optional[Callable[[KeyRecord], None]] = None,
        key_ttl_seconds: float = 3600.0,
        worker_id: str = "QKD-WORKER-01",
    ):
        self.reservoir = reservoir
        self.num_qubits = num_qubits
        self.channel_noise_lambda = channel_noise_lambda
        self.enable_eve = enable_eve
        self.p_eve = p_eve
        self.key_delivery_callback = key_delivery_callback
        self.key_ttl_seconds = key_ttl_seconds
        self.worker_id = worker_id

        self._sim = BB84Simulator()
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()

        self._epoch_counter: int = 0
        self._epoch_lock = threading.Lock()

        # Operational metrics
        self.total_sessions_attempted: int = 0
        self.total_sessions_successful: int = 0
        self.total_sessions_aborted_qber: int = 0
        self.total_sessions_aborted_lhl: int = 0
        self.last_qber: float = 0.0
        self.last_session_duration_ms: float = 0.0
        self.last_leak_ec: int = 0

    def start(self):
        """Start the background QKD worker thread."""
        if self._thread and self._thread.is_alive():
            logger.warning("[AsyncQKDWorker] Worker thread already running")
            return

        self._stop_event.clear()
        self._pause_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop,
            name=f"AsyncQKDWorker-{self.worker_id}",
            daemon=True,
        )
        self._thread.start()
        logger.info("[AsyncQKDWorker] Worker %s started", self.worker_id)

    def stop(self, timeout: float = 5.0):
        """Signal the worker to stop and wait for thread termination."""
        self._stop_event.set()
        self._pause_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)
        logger.info("[AsyncQKDWorker] Worker %s stopped", self.worker_id)

    def pause(self):
        """Temporarily suspend QKD generation."""
        self._pause_event.set()

    def resume(self):
        """Resume suspended QKD generation."""
        self._pause_event.clear()

    def set_channel_conditions(
        self,
        noise_lambda: Optional[float] = None,
        enable_eve: Optional[bool] = None,
        p_eve: Optional[float] = None,
    ):
        """Dynamically update quantum channel parameters for stress testing."""
        if noise_lambda is not None:
            self.channel_noise_lambda = float(noise_lambda)
        if enable_eve is not None:
            self.enable_eve = bool(enable_eve)
        if p_eve is not None:
            self.p_eve = float(p_eve)
        logger.info("[AsyncQKDWorker] Updated conditions: noise=%.4f, eve=%s (p=%.2f)",
                    self.channel_noise_lambda, self.enable_eve, self.p_eve)

    def _next_epoch(self) -> int:
        with self._epoch_lock:
            self._epoch_counter += 1
            return self._epoch_counter

    def _run_loop(self):
        """Main worker execution loop."""
        while not self._stop_event.is_set():
            # Check pause state
            if self._pause_event.is_set():
                time.sleep(0.05)
                continue

            # Check reservoir high watermark: pause generation when full
            if self.reservoir.is_high:
                time.sleep(0.05)
                continue

            # Execute a full QKD session in background
            self._execute_single_qkd_session()
            time.sleep(0.01)

    def _execute_single_qkd_session(self):
        """Run one full Qiskit BB84 session + Cascade + Toeplitz hashing."""
        self.total_sessions_attempted += 1
        t0 = time.perf_counter()

        try:
            result = self._sim.run(
                num_qubits=self.num_qubits,
                enable_eve=self.enable_eve,
                eve_prob=self.p_eve,
                noise_param=self.channel_noise_lambda,
            )
            duration_ms = (time.perf_counter() - t0) * 1000.0
            self.last_session_duration_ms = duration_ms
            self.last_qber = result.qber
            self.last_leak_ec = result.ec_leakage_bits

            # Check validity under QBER threshold and Leftover Hash Lemma
            if not result.is_valid or not result.alice_key:
                if result.qber > config.QBER_THRESHOLD:
                    self.total_sessions_aborted_qber += 1
                    logger.debug("[AsyncQKDWorker] Session aborted: QBER=%.4f exceeds threshold", result.qber)
                else:
                    self.total_sessions_aborted_lhl += 1
                    logger.debug("[AsyncQKDWorker] Session aborted: Leftover Hash Lemma length insufficient")
                # Back off briefly to prevent 100% CPU spinning during persistent aborts
                time.sleep(0.02)
                return

            # Distilled key is valid and passed all security criteria
            now = time.time()
            epoch = self._next_epoch()
            key_id = "QKID-" + secrets.token_hex(6).upper()

            record = KeyRecord(
                key_id=key_id,
                epoch=epoch,
                key_bytes=result.alice_key,
                generation_timestamp=now,
                expiry_timestamp=now + self.key_ttl_seconds,
                qber=result.qber,
                reconciliation_leakage=result.ec_leakage_bits,
                source="BB84_QISKIT_CASCADE_TOEPLITZ",
                metadata={
                    "duration_ms": duration_ms,
                    "num_qubits": result.num_qubits,
                    "sifted_length": result.sifted_length,
                    "reconciled_length": result.reconciled_length,
                    "bob_key": result.bob_key,  # Retained for authenticated distribution validation
                },
            )

            # Insert into local reservoir
            pushed = self.reservoir.push_key(record)
            if pushed:
                self.total_sessions_successful += 1
                logger.debug("[AsyncQKDWorker] Distilled key %s (epoch=%d, qber=%.4f in %.1fms)",
                             key_id, epoch, result.qber, duration_ms)

                # If a delivery callback is registered (e.g. key distribution network daemon), invoke it
                if self.key_delivery_callback:
                    try:
                        self.key_delivery_callback(record)
                    except Exception as e:
                        logger.error("[AsyncQKDWorker] Key delivery callback error: %s", e)

        except Exception as exc:
            logger.error("[AsyncQKDWorker] Error during QKD execution: %s", exc)
            time.sleep(0.05)

    def get_metrics(self) -> Dict[str, Any]:
        """Telemetry metrics for dashboard and logging."""
        return {
            "worker_id": self.worker_id,
            "running": self._thread.is_alive() if self._thread else False,
            "paused": self._pause_event.is_set(),
            "total_attempted": self.total_sessions_attempted,
            "total_successful": self.total_sessions_successful,
            "aborted_qber": self.total_sessions_aborted_qber,
            "aborted_lhl": self.total_sessions_aborted_lhl,
            "last_qber": self.last_qber,
            "last_duration_ms": self.last_session_duration_ms,
            "last_leak_ec": self.last_leak_ec,
            "channel_noise_lambda": self.channel_noise_lambda,
            "enable_eve": self.enable_eve,
            "p_eve": self.p_eve,
        }
