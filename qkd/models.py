# -*- coding: utf-8 -*-
"""
Q-Res Data Models and State Enums.
Defines explicit key lifecycle states, security modes, and structured key records
for the decoupled asynchronous quantum key reservoir.
"""
import time
import secrets
from enum import Enum
from typing import Optional, Dict, Any


class KeyStatus(str, Enum):
    """Explicit lifecycle states for each quantum key in Q-Res."""
    GENERATED = "GENERATED"
    VALIDATED = "VALIDATED"
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    CONSUMED = "CONSUMED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"


class SecurityMode(str, Enum):
    """System-level operational security modes for telemetry streaming."""
    NORMAL_QUANTUM = "NORMAL_QUANTUM"
    LOW_RESERVOIR = "LOW_RESERVOIR"
    QUANTUM_STARVED = "QUANTUM_STARVED"
    DEGRADED_CLASSICAL = "DEGRADED_CLASSICAL"
    RECOVERY_PENDING = "RECOVERY_PENDING"
    RECOVERED = "RECOVERED"
    SUSPENDED = "SUSPENDED"
    UNAVAILABLE = "UNAVAILABLE"


class SecurityPolicy(str, Enum):
    """Policy governing degraded classical fallback when quantum keys are depleted."""
    STRICT_QUANTUM = "STRICT_QUANTUM"
    AVAILABILITY_ORIENTED = "AVAILABILITY_ORIENTED"


# Valid state transitions for key lifecycle
VALID_KEY_TRANSITIONS = {
    KeyStatus.GENERATED: {KeyStatus.VALIDATED, KeyStatus.REVOKED},
    KeyStatus.VALIDATED: {KeyStatus.AVAILABLE, KeyStatus.REVOKED, KeyStatus.EXPIRED},
    KeyStatus.AVAILABLE: {KeyStatus.RESERVED, KeyStatus.CONSUMED, KeyStatus.EXPIRED, KeyStatus.REVOKED},
    KeyStatus.RESERVED: {KeyStatus.CONSUMED, KeyStatus.AVAILABLE, KeyStatus.EXPIRED, KeyStatus.REVOKED},
    KeyStatus.CONSUMED: set(),  # Terminal state
    KeyStatus.EXPIRED: set(),   # Terminal state
    KeyStatus.REVOKED: set(),   # Terminal state
}


class KeyRecord:
    """
    Immutable cryptographic key container with explicit lifecycle tracking.
    Never exposes raw key material in string representations or logs.
    """

    def __init__(
        self,
        key_id: str,
        epoch: int,
        key_bytes: bytes,
        generation_timestamp: Optional[float] = None,
        expiry_timestamp: Optional[float] = None,
        qber: float = 0.0,
        reconciliation_leakage: int = 0,
        source: str = "BB84_QISKIT",
        metadata: Optional[Dict[str, Any]] = None,
    ):
        if len(key_bytes) != 32:
            raise ValueError(f"AES-256 key must be exactly 32 bytes, got {len(key_bytes)}")

        self.key_id: str = key_id
        self.epoch: int = epoch
        self._key_bytes: bytes = bytes(key_bytes)
        self.key_length_bits: int = len(self._key_bytes) * 8
        self.generation_timestamp: float = generation_timestamp or time.time()
        self.expiry_timestamp: float = expiry_timestamp or (self.generation_timestamp + 3600.0)
        self.qber: float = float(qber)
        self.reconciliation_leakage: int = int(reconciliation_leakage)
        self.source: str = source
        self.lifecycle_status: KeyStatus = KeyStatus.GENERATED
        self.metadata: Dict[str, Any] = metadata or {}

    @property
    def key_bytes(self) -> bytes:
        """Access raw key material."""
        return self._key_bytes

    def is_expired(self, current_time: Optional[float] = None) -> bool:
        """Check if current time has exceeded key expiry."""
        now = current_time or time.time()
        return now >= self.expiry_timestamp

    def can_transition_to(self, target_status: KeyStatus) -> bool:
        """Validate if a lifecycle state transition is legally permissible."""
        return target_status in VALID_KEY_TRANSITIONS.get(self.lifecycle_status, set())

    def transition_to(self, target_status: KeyStatus) -> None:
        """Transition key to new lifecycle status or raise ValueError."""
        if not self.can_transition_to(target_status):
            raise ValueError(
                f"Invalid key state transition: cannot transition from {self.lifecycle_status} to {target_status}"
            )
        self.lifecycle_status = target_status

    def to_metadata_dict(self) -> Dict[str, Any]:
        """Export non-sensitive metadata for logging, telemetry, or network framing."""
        return {
            "key_id": self.key_id,
            "epoch": self.epoch,
            "key_length_bits": self.key_length_bits,
            "generation_timestamp": self.generation_timestamp,
            "expiry_timestamp": self.expiry_timestamp,
            "qber": self.qber,
            "reconciliation_leakage": self.reconciliation_leakage,
            "source": self.source,
            "lifecycle_status": self.lifecycle_status.value,
        }

    def __repr__(self) -> str:
        # Security invariant: Never log raw key bytes
        return (
            f"<KeyRecord id={self.key_id} epoch={self.epoch} "
            f"status={self.lifecycle_status.value} qber={self.qber:.4f}>"
        )
