# -*- coding: utf-8 -*-
"""
Q-Res Quantum Key Reservoir (QKR).
Implements a bounded, concurrency-safe, multi-watermarked cryptographic reservoir
that decouples stochastic quantum key generation from real-time telemetry encryption.
"""
import logging
import threading
import time
from collections import deque
from typing import Optional, Dict, Any, List, Set, Tuple

from qkd.models import KeyRecord, KeyStatus, SecurityMode

logger = logging.getLogger(__name__)


class ReservoirCapacityExceededError(Exception):
    """Raised when an attempt is made to insert into a full reservoir."""


class DuplicateKeyError(Exception):
    """Raised when a key with an already-seen key_id is presented for insertion."""


class QuantumKeyReservoir:
    """
    Thread-safe, bounded, multi-watermarked quantum key reservoir.
    
    Invariants:
    1. A key is consumed AT MOST ONCE.
    2. Duplicate key IDs are strictly rejected.
    3. Keys are validated prior to insertion.
    4. Expired keys are purged immediately on inspection.
    5. Access is completely non-blocking for telemetry consumers.
    """

    def __init__(
        self,
        capacity: int = 50,
        b_low: Optional[int] = None,
        b_high: Optional[int] = None,
        default_ttl_seconds: float = 3600.0,
    ):
        self.capacity: int = capacity
        if b_high is None:
            self.b_high = min(15, max(2, capacity - 1))
        else:
            self.b_high = b_high

        if b_low is None:
            self.b_low = max(1, self.b_high // 3)
        else:
            self.b_low = b_low

        if self.b_low >= self.b_high:
            raise ValueError(f"b_low ({self.b_low}) must be strictly less than b_high ({self.b_high})")
        if self.b_high > capacity:
            raise ValueError(f"b_high ({self.b_high}) cannot exceed total capacity ({capacity})")

        self.default_ttl_seconds: float = default_ttl_seconds

        self._lock = threading.RLock()
        self._not_empty = threading.Condition(self._lock)

        self._queue: deque[KeyRecord] = deque()
        self._seen_key_ids: Set[str] = set()
        self._consumed_key_ids: Set[str] = set()
        self._revoked_key_ids: Set[str] = set()

        # Operational counters
        self._total_generated: int = 0
        self._total_consumed: int = 0
        self._total_expired: int = 0
        self._total_rejected_capacity: int = 0

        self._closed: bool = False

    # ------------------------------------------------------------------
    # Producer API (Called by AsyncQKDWorker)
    # ------------------------------------------------------------------

    def push_key(self, record: KeyRecord) -> bool:
        """
        Atomically insert a validated key record into the reservoir.
        
        Returns True if accepted; False if rejected due to capacity limit or closure.
        Raises DuplicateKeyError if key_id was previously registered.
        """
        with self._lock:
            if self._closed:
                logger.warning("[QKR] push_key rejected: reservoir is closed")
                return False

            if record.key_id in self._seen_key_ids:
                raise DuplicateKeyError(f"Key ID {record.key_id} has already been registered in this reservoir")

            if len(self._queue) >= self.capacity:
                self._total_rejected_capacity += 1
                logger.warning("[QKR] Reservoir capacity exceeded (%d/%d). Dropping key %s",
                               len(self._queue), self.capacity, record.key_id)
                return False

            # Ensure valid transition to AVAILABLE
            if record.lifecycle_status == KeyStatus.GENERATED:
                record.transition_to(KeyStatus.VALIDATED)
            if record.lifecycle_status == KeyStatus.VALIDATED:
                record.transition_to(KeyStatus.AVAILABLE)

            self._seen_key_ids.add(record.key_id)
            self._queue.append(record)
            self._total_generated += 1

            self._not_empty.notify()
            logger.debug("[QKR] Key pushed: %s (epoch=%d, occupancy=%d/%d)",
                         record.key_id, record.epoch, len(self._queue), self.capacity)
            return True

    # ------------------------------------------------------------------
    # Consumer API (Called by Telemetry Publisher)
    # ------------------------------------------------------------------

    def pop_key(self, current_time: Optional[float] = None) -> Optional[KeyRecord]:
        """
        Atomically consume the next available quantum key in O(1) time.
        Non-blocking: returns None immediately if reservoir is empty (starvation).
        Automatically purges any expired keys found at the head of the queue.
        """
        now = current_time or time.time()
        with self._lock:
            while self._queue:
                candidate = self._queue.popleft()

                # Check expiration
                if candidate.is_expired(now):
                    candidate.transition_to(KeyStatus.EXPIRED)
                    self._total_expired += 1
                    logger.info("[QKR] Purged expired key: %s (expired at %s)",
                                candidate.key_id, candidate.expiry_timestamp)
                    continue

                # Valid key found: transition atomically to CONSUMED
                candidate.transition_to(KeyStatus.CONSUMED)
                self._consumed_key_ids.add(candidate.key_id)
                self._total_consumed += 1

                logger.debug("[QKR] Key consumed: %s (epoch=%d, remaining=%d)",
                             candidate.key_id, candidate.epoch, len(self._queue))
                return candidate

            # Queue empty: return None to signal starvation to caller
            return None

    def peek_key(self, current_time: Optional[float] = None) -> Optional[KeyRecord]:
        """Inspect next available key without consuming it."""
        now = current_time or time.time()
        with self._lock:
            while self._queue:
                head = self._queue[0]
                if head.is_expired(now):
                    expired = self._queue.popleft()
                    expired.transition_to(KeyStatus.EXPIRED)
                    self._total_expired += 1
                    continue
                return head
            return None

    # ------------------------------------------------------------------
    # Lifecycle & Revocation
    # ------------------------------------------------------------------

    def revoke_key(self, key_id: str) -> bool:
        """Revoke a key currently residing in the reservoir."""
        with self._lock:
            for idx, key in enumerate(self._queue):
                if key.key_id == key_id:
                    key.transition_to(KeyStatus.REVOKED)
                    self._revoked_key_ids.add(key_id)
                    del self._queue[idx]
                    logger.warning("[QKR] Revoked key %s from queue", key_id)
                    return True
            return False

    def close(self):
        """Gracefully close reservoir, waking any waiters."""
        with self._lock:
            self._closed = True
            self._not_empty.notify_all()

    # ------------------------------------------------------------------
    # State Inspection & Watermark Metrics
    # ------------------------------------------------------------------

    @property
    def occupancy(self) -> int:
        with self._lock:
            return len(self._queue)

    @property
    def is_low(self) -> bool:
        """True if reservoir occupancy is at or below the low watermark."""
        with self._lock:
            return len(self._queue) <= self.b_low

    @property
    def is_high(self) -> bool:
        """True if reservoir occupancy is at or above the high watermark."""
        with self._lock:
            return len(self._queue) >= self.b_high

    @property
    def is_empty(self) -> bool:
        with self._lock:
            return len(self._queue) == 0

    def get_metrics(self) -> Dict[str, Any]:
        """Snapshot of current reservoir occupancy, watermarks, and historical counts."""
        with self._lock:
            occ = len(self._queue)
            return {
                "occupancy": occ,
                "capacity": self.capacity,
                "b_low": self.b_low,
                "b_high": self.b_high,
                "is_low": occ <= self.b_low,
                "is_high": occ >= self.b_high,
                "is_empty": occ == 0,
                "total_generated": self._total_generated,
                "total_consumed": self._total_consumed,
                "total_expired": self._total_expired,
                "total_rejected_capacity": self._total_rejected_capacity,
                "closed": self._closed,
            }
