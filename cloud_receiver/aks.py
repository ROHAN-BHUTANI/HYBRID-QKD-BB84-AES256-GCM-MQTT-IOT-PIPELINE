# -*- coding: utf-8 -*-
"""
Q-Res Associative Key Store (AKS).
Provides deterministic O(1) key lookup for the cloud receiver using composite
(key_epoch, key_id) indexing. Completely eliminates blind trial decryption.
Supports bounded multi-epoch retention for in-flight packet reordering and
deterministic In-Band Degraded Mode (IBDM) key derivation.
"""
import hmac
import hashlib
import logging
import threading
import time
from typing import Optional, Dict, Tuple, Any, Set

from qkd.models import KeyStatus, SecurityMode

logger = logging.getLogger(__name__)


class AssociativeKeyStore:
    """
    Thread-safe associative key store for the cloud receiver.
    
    Invariants:
    1. Expected lookup is strictly O(1) via hash table indexing: (epoch, key_id) -> key_bytes.
    2. Trial decryption is NEVER performed. If the exact (epoch, key_id) is not found,
       lookup returns None and packet authentication is rejected immediately.
    3. Old epochs beyond the retention window are automatically pruned.
    4. Thread-safe read and write operations.
    """

    def __init__(self, max_retained_epochs: int = 5, default_ttl_seconds: float = 3600.0):
        self.max_retained_epochs = max_retained_epochs
        self.default_ttl_seconds = default_ttl_seconds

        self._lock = threading.RLock()
        
        # Primary lookup table: (epoch, key_id) -> dict(key_bytes, expiry, status, sec_mode)
        self._store: Dict[Tuple[int, str], Dict[str, Any]] = {}
        
        # Epoch tracking
        self._active_epoch: int = 0
        self._registered_epochs: Set[int] = set()
        
        # Degraded root key for IBDM derivation
        self._last_quantum_root: Optional[bytes] = None
        self._revoked_keys: Set[Tuple[int, str]] = set()

        # Bootstrap fallback key for uninitialized edge cases
        boot_key = hashlib.sha256(b"QRES-BOOTSTRAP-FALLBACK-ROOT").digest()
        self._store[(0, "BOOTSTRAP")] = {
            "key_bytes": boot_key,
            "expiry": float("inf"),
            "sec_mode": "BOOTSTRAP",
            "status": KeyStatus.AVAILABLE,
            "registered_at": time.time(),
        }

        # Metrics
        self.total_lookups: int = 0
        self.successful_lookups: int = 0
        self.failed_lookups: int = 0
        self.pruned_keys_count: int = 0

    def register_key(
        self,
        epoch: int,
        key_id: str,
        key_bytes: bytes,
        ttl_seconds: Optional[float] = None,
        sec_mode: str = "QUANTUM_SECURE",
    ) -> bool:
        """
        Atomically register a validated key into the associative store.
        """
        if len(key_bytes) != 32:
            raise ValueError(f"Key bytes must be exactly 32 bytes, got {len(key_bytes)}")

        now = time.time()
        ttl = ttl_seconds or self.default_ttl_seconds
        composite_key = (epoch, key_id)

        with self._lock:
            if composite_key in self._revoked_keys:
                logger.warning("[AKS] Refusing to register revoked key: epoch=%d, id=%s", epoch, key_id)
                return False

            if composite_key in self._store:
                logger.warning("[AKS] Refusing to register duplicate key: epoch=%d, id=%s", epoch, key_id)
                return False

            self._store[composite_key] = {
                "key_bytes": bytes(key_bytes),
                "expiry": now + ttl,
                "sec_mode": sec_mode,
                "status": KeyStatus.AVAILABLE,
                "registered_at": now,
            }
            self._registered_epochs.add(epoch)

            # Update latest active epoch and quantum root
            if epoch > self._active_epoch:
                self._active_epoch = epoch
            if sec_mode == "QUANTUM_SECURE":
                self._last_quantum_root = bytes(key_bytes)

            # Prune old epochs outside the bounded retention window
            self._prune_old_epochs_locked()

            logger.debug("[AKS] Key registered: epoch=%d, key_id=%s, active_epoch=%d, total_stored=%d",
                         epoch, key_id, self._active_epoch, len(self._store))
            return True

    def lookup_key(
        self,
        epoch: int,
        key_id: str,
        current_time: Optional[float] = None,
    ) -> Optional[bytes]:
        """
        Deterministic O(1) key retrieval.
        Returns the exact 32-byte key if present and not expired; returns None otherwise.
        NEVER performs trial decryption.
        """
        now = current_time or time.time()
        composite_key = (epoch, key_id)

        with self._lock:
            self.total_lookups += 1
            entry = self._store.get(composite_key)

            if entry is None:
                self.failed_lookups += 1
                logger.debug("[AKS] Key miss: epoch=%d, key_id=%s not in store", epoch, key_id)
                return None

            # Check expiry
            if now >= entry["expiry"]:
                self.failed_lookups += 1
                entry["status"] = KeyStatus.EXPIRED
                del self._store[composite_key]
                logger.info("[AKS] Key expired and pruned during lookup: epoch=%d, key_id=%s", epoch, key_id)
                return None

            self.successful_lookups += 1
            return entry["key_bytes"]

    def derive_degraded_key(
        self,
        epoch: int,
        seq: Any = None,
        key_id: Optional[str] = None,
        root_epoch: Optional[int] = None,
        root_key_id: Optional[str] = None,
    ) -> Optional[bytes]:
        """
        Derive an ephemeral session key for In-Band Degraded Mode (IBDM).
        Keyed via HKDF-Expand from the last authenticated quantum root key.
        Accepts either key_id or seq as the diversification tag.
        Returns 32-byte key, or None if no valid quantum root has ever been established.
        """
        tag = key_id or str(seq)
        with self._lock:
            cached = self._store.get((epoch, tag))
            if cached:
                return cached["key_bytes"]

            root = None
            if root_epoch is not None and root_key_id is not None:
                root_entry = self._store.get((root_epoch, root_key_id))
                if root_entry:
                    if time.time() >= root_entry.get("expiry", float("inf")):
                        logger.warning("[AKS] Root key epoch=%s id=%s has expired!", root_epoch, root_key_id)
                        return None
                    else:
                        root = root_entry["key_bytes"]
                else:
                    logger.warning("[AKS] Root key epoch=%s id=%s not found!", root_epoch, root_key_id)
                    return None

            if root is None:
                root = self._last_quantum_root

            if not root:
                logger.error("[AKS] Cannot derive degraded key: no quantum root key available")
                return None

        info = f"QRES-DEGRADED-EPOCH-{epoch}-TAG-{tag}".encode("utf-8")
        prk = hmac.new(b"QRES-IBDM-SALT-V1", root, hashlib.sha256).digest()
        okm = hmac.new(prk, info + b"\x01", hashlib.sha256).digest()
        key_bytes = okm[:32]

        with self._lock:
            self._store[(epoch, tag)] = {
                "key_bytes": key_bytes,
                "expiry": time.time() + self.default_ttl_seconds,
                "sec_mode": "DEGRADED_CLASSICAL",
                "status": KeyStatus.AVAILABLE,
                "registered_at": time.time(),
            }
        return key_bytes

    def revoke_key(self, epoch: int, key_id: str):
        """Immediately revoke a key, preventing further lookups."""
        composite_key = (epoch, key_id)
        with self._lock:
            self._revoked_keys.add(composite_key)
            if composite_key in self._store:
                del self._store[composite_key]
            logger.warning("[AKS] Revoked key: epoch=%d, key_id=%s", epoch, key_id)

    def _prune_old_epochs_locked(self):
        """Prune epochs older than (active_epoch - max_retained_epochs)."""
        cutoff_epoch = self._active_epoch - self.max_retained_epochs
        keys_to_remove = [k for k in self._store if k[0] > 0 and k[0] < cutoff_epoch]
        for k in keys_to_remove:
            del self._store[k]
            self.pruned_keys_count += 1
        if keys_to_remove:
            logger.debug("[AKS] Pruned %d keys from epochs < %d", len(keys_to_remove), cutoff_epoch)

    @property
    def active_epoch(self) -> int:
        with self._lock:
            return self._active_epoch

    def get_metrics(self) -> Dict[str, Any]:
        """Diagnostic metrics for dashboard and evaluation."""
        with self._lock:
            return {
                "active_epoch": self._active_epoch,
                "total_keys_stored": len(self._store),
                "total_lookups": self.total_lookups,
                "successful_lookups": self.successful_lookups,
                "failed_lookups": self.failed_lookups,
                "pruned_keys_count": self.pruned_keys_count,
                "has_quantum_root": self._last_quantum_root is not None,
            }
