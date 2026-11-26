# -*- coding: utf-8 -*-
"""
Q-Res Deadline-Constrained, Security-State-Aware Adaptive Key-Telemetry Controller.
Provides joint key-allocation and telemetry admission control under stochastic QKD key generation:
1. Enforces strict message freshness deadlines (D_max) to prevent unbounded queue bloat.
2. Implements bounded FIFO telemetry buffering (Q_max) with head-of-line/tail pruning.
3. Formally arbitrates transitions between NORMAL_QUANTUM, DEGRADED_CLASSICAL, and UNAVAILABLE.
4. Dynamically adapts reservoir watermarks based on consumption velocity and channel noise.
5. Manages key allocation lifecycle to eliminate key double-popping and premature reservoir exhaustion.
"""
import collections
import dataclasses
import logging
import threading
import time
from typing import Dict, Any, Optional, List, Tuple

from qkd.models import SecurityMode, SecurityPolicy, KeyRecord
from qkd.reservoir import QuantumKeyReservoir

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class TelemetryFrame:
    """Telemetry item with explicit arrival timestamp and freshness deadline."""
    seq: int
    data: Dict[str, Any]
    arrival_time_s: float
    deadline_s: float
    status: str = "QUEUED"  # QUEUED, TRANSMITTED, DROPPED_DEADLINE, DROPPED_OVERFLOW, DROPPED_UNAVAILABLE


class DeadlineAwareKeyTelemetryController:
    """
    Joint controller managing key inventory, telemetry admission, and security states.
    
    Mathematical Formulation:
      - Inventory state: K(t) in [0, C_max]
      - Telemetry queue: Q(t) in [0, Q_max]
      - Telemetry deadline: D_max (seconds)
      - Rate estimates: R_d (demand, Hz), R_k (key generation, Hz)
      - Security state: S(t) in {NORMAL_QUANTUM, DEGRADED_CLASSICAL, UNAVAILABLE}
      - Policy: STRICT_QUANTUM (no classical degradation) vs AVAILABILITY_ORIENTED (IBDM fallback permitted)
    """

    def __init__(
        self,
        reservoir: QuantumKeyReservoir,
        queue_capacity: int = 50,
        deadline_seconds: float = 0.200,  # 200 ms max freshness deadline
        base_b_low: int = 3,
        base_b_high: int = 15,
        max_invocations_per_key: int = 3,
        rate_window_seconds: float = 2.0,
        policy: SecurityPolicy = SecurityPolicy.AVAILABILITY_ORIENTED,
    ):
        self.reservoir = reservoir
        self.queue_capacity = queue_capacity
        self.deadline_seconds = deadline_seconds
        self.base_b_low = base_b_low
        self.base_b_high = base_b_high
        self.max_invocations = max_invocations_per_key
        self.rate_window_seconds = rate_window_seconds
        self.policy = policy

        self._lock = threading.Lock()
        self._queue: collections.deque[TelemetryFrame] = collections.deque(maxlen=queue_capacity)

        # Active key lifecycle tracking (prevents key double-popping)
        self._active_key: Optional[KeyRecord] = None
        self._invocations_remaining: int = 0
        self._last_quantum_root: Optional[bytes] = None
        self._last_root_expiry: Optional[float] = None

        # Operational metrics
        self.total_enqueued: int = 0
        self.total_serviced: int = 0
        self.total_dropped_deadline: int = 0
        self.total_dropped_overflow: int = 0
        self.total_quantum_allocated: int = 0
        self.total_degraded_allocated: int = 0
        self.total_unavailable_events: int = 0

        # Rate tracking
        self._consumption_timestamps: List[float] = []
        self._generation_timestamps: List[float] = []
        self._arrival_timestamps: List[float] = []

        self.dynamic_b_low = base_b_low
        self.dynamic_b_high = base_b_high
        self.current_security_mode = SecurityMode.NORMAL_QUANTUM.value

    def enqueue_telemetry(self, seq: int, data: Dict[str, Any]) -> bool:
        """
        Admit telemetry message into bounded queue.
        Returns True if admitted; False if dropped due to queue overflow.
        """
        now = time.time()
        deadline = now + self.deadline_seconds
        frame = TelemetryFrame(seq=seq, data=data, arrival_time_s=now, deadline_s=deadline)

        with self._lock:
            self._arrival_timestamps.append(now)
            self._prune_history_locked(now)

            if len(self._queue) >= self.queue_capacity:
                # Buffer overflow policy: discard new or tail
                self.total_dropped_overflow += 1
                logger.warning("[Controller] Queue overflow (%d/%d)! Dropping seq=%d",
                               len(self._queue), self.queue_capacity, seq)
                return False

            self._queue.append(frame)
            self.total_enqueued += 1
            return True

    def schedule_next_transmission(self) -> Tuple[Optional[TelemetryFrame], Optional[str], Optional[KeyRecord]]:
        """
        Pulls the next eligible, non-expired telemetry frame from the queue,
        evaluates key inventory according to policy, and allocates either a fresh
        quantum key (reused for max_invocations), triggers IBDM degradation, or transitions to UNAVAILABLE.
        
        Returns:
            Tuple of (frame, security_mode, allocated_key_record)
        """
        now = time.time()
        with self._lock:
            # 1. Prune expired frames from head of queue (Deadline Enforcement)
            while self._queue:
                head = self._queue[0]
                if now > head.deadline_s:
                    expired = self._queue.popleft()
                    expired.status = "DROPPED_DEADLINE"
                    self.total_dropped_deadline += 1
                    logger.debug("[Controller] Deadline missed (age=%.3fs > %.3fs)! Dropping seq=%d",
                                 now - expired.arrival_time_s, self.deadline_seconds, expired.seq)
                else:
                    break

            if not self._queue:
                return None, None, None

            # 2. Key Allocation & Security State Decision
            # Check if current active quantum key is valid and has invocations remaining
            has_active_quantum = (
                self._active_key is not None
                and self._invocations_remaining > 0
                and now < self._active_key.expiry_timestamp
            )

            if has_active_quantum:
                # Key reuse within invocation limit M
                self._invocations_remaining -= 1
                frame = self._queue.popleft()
                frame.status = "SERVICED"
                self.total_serviced += 1
                self.total_quantum_allocated += 1
                self.current_security_mode = SecurityMode.NORMAL_QUANTUM.value
                self._consumption_timestamps.append(now)
                self._adapt_watermarks_locked()
                return frame, SecurityMode.NORMAL_QUANTUM.value, self._active_key

            # Need a fresh quantum key: pop from reservoir exactly once
            fresh_key: Optional[KeyRecord] = self.reservoir.pop_key()

            if fresh_key is not None:
                self._active_key = fresh_key
                self._invocations_remaining = self.max_invocations - 1
                self._last_quantum_root = bytes(fresh_key.key_bytes)
                self._last_root_expiry = fresh_key.expiry_timestamp

                frame = self._queue.popleft()
                frame.status = "SERVICED"
                self.total_serviced += 1
                self.total_quantum_allocated += 1
                self.current_security_mode = SecurityMode.NORMAL_QUANTUM.value
                self._consumption_timestamps.append(now)
                self._adapt_watermarks_locked()
                return frame, SecurityMode.NORMAL_QUANTUM.value, self._active_key

            # RESERVOIR EMPTY (QUANTUM STARVATION)
            self._active_key = None
            self._invocations_remaining = 0

            # Evaluate policy
            if self.policy == SecurityPolicy.STRICT_QUANTUM or self.policy == "STRICT_QUANTUM":
                # Strict quantum policy: Classical degraded fallback is strictly prohibited!
                # Telemetry remains buffered in queue awaiting QKD keys until D_max expires
                self.current_security_mode = SecurityMode.UNAVAILABLE.value
                self.total_unavailable_events += 1
                self._adapt_watermarks_locked()
                return None, SecurityMode.UNAVAILABLE.value, None

            # AVAILABILITY_ORIENTED: check if an unexpired root key exists for IBDM derivation
            has_valid_root = (
                self._last_quantum_root is not None
                and (self._last_root_expiry is None or now < self._last_root_expiry)
            )

            if has_valid_root:
                frame = self._queue.popleft()
                frame.status = "SERVICED"
                self.total_serviced += 1
                self.current_security_mode = SecurityMode.DEGRADED_CLASSICAL.value
                self.total_degraded_allocated += 1
                self._adapt_watermarks_locked()
                return frame, SecurityMode.DEGRADED_CLASSICAL.value, None
            else:
                # No valid root key available: transition to UNAVAILABLE
                frame = self._queue.popleft()
                frame.status = "DROPPED_UNAVAILABLE"
                self.current_security_mode = SecurityMode.UNAVAILABLE.value
                self.total_unavailable_events += 1
                self._adapt_watermarks_locked()
                return frame, SecurityMode.UNAVAILABLE.value, None

    def _adapt_watermarks_locked(self):
        """Dynamic watermark adaptation based on consumption velocity."""
        now = time.time()
        cutoff = now - self.rate_window_seconds
        recent_cons = [t for t in self._consumption_timestamps if t >= cutoff]
        r_d = len(recent_cons) / max(0.1, self.rate_window_seconds)

        if r_d > 10.0:
            self.dynamic_b_low = min(
                self.reservoir.capacity - 5,
                max(self.base_b_low + 2, int(r_d * 0.35))
            )
            self.dynamic_b_high = min(
                self.reservoir.capacity,
                max(self.base_b_high, self.dynamic_b_low + 8)
            )
        else:
            self.dynamic_b_low = self.base_b_low
            self.dynamic_b_high = self.base_b_high

    def _prune_history_locked(self, current_time: float):
        cutoff = current_time - self.rate_window_seconds
        self._arrival_timestamps = [t for t in self._arrival_timestamps if t >= cutoff]
        self._consumption_timestamps = [t for t in self._consumption_timestamps if t >= cutoff]
        self._generation_timestamps = [t for t in self._generation_timestamps if t >= cutoff]

    def get_metrics(self) -> Dict[str, Any]:
        """Telemetry queue and controller diagnostics."""
        with self._lock:
            q_occ = len(self._queue)
            return {
                "queue_occupancy": q_occ,
                "queue_capacity": self.queue_capacity,
                "total_enqueued": self.total_enqueued,
                "total_serviced": self.total_serviced,
                "total_dropped_deadline": self.total_dropped_deadline,
                "total_dropped_overflow": self.total_dropped_overflow,
                "total_quantum_allocated": self.total_quantum_allocated,
                "total_degraded_allocated": self.total_degraded_allocated,
                "total_unavailable_events": self.total_unavailable_events,
                "current_security_mode": self.current_security_mode,
                "dynamic_b_low": self.dynamic_b_low,
                "dynamic_b_high": self.dynamic_b_high,
            }
