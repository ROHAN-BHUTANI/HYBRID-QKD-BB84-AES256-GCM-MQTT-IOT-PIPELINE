# -*- coding: utf-8 -*-
"""
Q-Res Comprehensive Unit Test Suite.
Verifies reservoir concurrency, atomic consumption, duplicate prevention,
expiration, state transitions, associative O(1) lookup, and rate controller dynamics.
"""
import concurrent.futures
import time
import pytest

from qkd.models import KeyRecord, KeyStatus, SecurityMode
from qkd.reservoir import QuantumKeyReservoir, DuplicateKeyError
from cloud_receiver.aks import AssociativeKeyStore
from qkd.rate_controller import AdaptiveRateController


class TestQResModelsAndLifecycle:
    """Verifies KeyRecord state transitions and security invariants."""

    def test_key_record_initialization(self):
        key_bytes = b"\x01" * 32
        rec = KeyRecord(key_id="KID-001", epoch=1, key_bytes=key_bytes, qber=0.015)
        assert rec.key_id == "KID-001"
        assert rec.epoch == 1
        assert rec.key_bytes == key_bytes
        assert rec.key_length_bits == 256
        assert rec.lifecycle_status == KeyStatus.GENERATED
        assert "010101" not in repr(rec)  # Never expose raw key in repr

    def test_valid_state_transitions(self):
        rec = KeyRecord("KID-002", 1, b"\x02" * 32)
        assert rec.lifecycle_status == KeyStatus.GENERATED
        rec.transition_to(KeyStatus.VALIDATED)
        assert rec.lifecycle_status == KeyStatus.VALIDATED
        rec.transition_to(KeyStatus.AVAILABLE)
        assert rec.lifecycle_status == KeyStatus.AVAILABLE
        rec.transition_to(KeyStatus.CONSUMED)
        assert rec.lifecycle_status == KeyStatus.CONSUMED

    def test_invalid_state_transitions_rejected(self):
        rec = KeyRecord("KID-003", 1, b"\x03" * 32)
        # Cannot jump from GENERATED to CONSUMED directly
        with pytest.raises(ValueError):
            rec.transition_to(KeyStatus.CONSUMED)

    def test_consumed_is_terminal(self):
        rec = KeyRecord("KID-004", 1, b"\x04" * 32)
        rec.transition_to(KeyStatus.VALIDATED)
        rec.transition_to(KeyStatus.AVAILABLE)
        rec.transition_to(KeyStatus.CONSUMED)
        # Cannot transition out of CONSUMED
        with pytest.raises(ValueError):
            rec.transition_to(KeyStatus.AVAILABLE)

    def test_expiration_check(self):
        now = time.time()
        rec = KeyRecord("KID-005", 1, b"\x05" * 32, generation_timestamp=now - 100, expiry_timestamp=now - 10)
        assert rec.is_expired(now) is True
        rec_future = KeyRecord("KID-006", 1, b"\x06" * 32, generation_timestamp=now, expiry_timestamp=now + 100)
        assert rec_future.is_expired(now) is False


class TestQuantumKeyReservoir:
    """Verifies thread-safety, bounded capacity, watermarks, and atomic consumption."""

    def test_push_and_pop_atomic_fifo(self):
        res = QuantumKeyReservoir(capacity=10, b_low=2, b_high=8)
        k1 = KeyRecord("KID-A", 1, b"\xAA" * 32)
        k2 = KeyRecord("KID-B", 2, b"\xBB" * 32)

        assert res.push_key(k1) is True
        assert res.push_key(k2) is True
        assert res.occupancy == 2

        popped1 = res.pop_key()
        assert popped1.key_id == "KID-A"
        assert popped1.lifecycle_status == KeyStatus.CONSUMED
        assert res.occupancy == 1

        popped2 = res.pop_key()
        assert popped2.key_id == "KID-B"
        assert popped2.lifecycle_status == KeyStatus.CONSUMED
        assert res.occupancy == 0

        # Now empty: pop returns None (starvation signal)
        assert res.pop_key() is None

    def test_duplicate_key_id_strictly_rejected(self):
        res = QuantumKeyReservoir(capacity=10, b_low=2, b_high=8)
        k1 = KeyRecord("KID-DUP", 1, b"\x11" * 32)
        k2 = KeyRecord("KID-DUP", 2, b"\x22" * 32)

        res.push_key(k1)
        with pytest.raises(DuplicateKeyError):
            res.push_key(k2)

    def test_capacity_bounding(self):
        res = QuantumKeyReservoir(capacity=3, b_low=1, b_high=2)
        for i in range(3):
            k = KeyRecord(f"KID-{i}", i, bytes([i] * 32))
            assert res.push_key(k) is True

        # 4th push exceeds capacity: rejected
        k4 = KeyRecord("KID-OVERFLOW", 4, b"\x99" * 32)
        assert res.push_key(k4) is False
        assert res.occupancy == 3

    def test_watermark_flags(self):
        res = QuantumKeyReservoir(capacity=10, b_low=2, b_high=5)
        assert res.is_empty is True
        assert res.is_low is True
        assert res.is_high is False

        for i in range(3):
            res.push_key(KeyRecord(f"KID-{i}", i, bytes([i] * 32)))
        assert res.is_low is False
        assert res.is_high is False

        for i in range(3, 6):
            res.push_key(KeyRecord(f"KID-{i}", i, bytes([i] * 32)))
        assert res.is_high is True

    def test_expired_key_purged_on_pop(self):
        res = QuantumKeyReservoir(capacity=10, b_low=2, b_high=8)
        now = time.time()
        expired_k = KeyRecord("KID-EXP", 1, b"\xEE" * 32, expiry_timestamp=now - 50)
        fresh_k = KeyRecord("KID-FRESH", 2, b"\xFF" * 32, expiry_timestamp=now + 500)

        res.push_key(expired_k)
        res.push_key(fresh_k)

        # Pop should automatically purge expired_k and return fresh_k
        popped = res.pop_key(current_time=now)
        assert popped.key_id == "KID-FRESH"
        assert res.get_metrics()["total_expired"] == 1

    def test_concurrent_producers_and_consumers(self):
        res = QuantumKeyReservoir(capacity=200, b_low=10, b_high=150)
        num_keys = 100

        def producer():
            for i in range(num_keys):
                k = KeyRecord(f"KID-CONC-{i}", i, bytes([i % 256] * 32))
                res.push_key(k)
                time.sleep(0.001)

        consumed = []
        def consumer():
            while len(consumed) < num_keys:
                k = res.pop_key()
                if k:
                    consumed.append(k.key_id)
                else:
                    time.sleep(0.002)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            f_prod = ex.submit(producer)
            f_cons = ex.submit(consumer)
            f_prod.result(timeout=10.0)
            f_cons.result(timeout=10.0)

        assert len(consumed) == num_keys
        # Invariant: Each key was consumed exactly once with no duplicates
        assert len(set(consumed)) == num_keys


class TestAssociativeKeyStore:
    """Verifies deterministic O(1) key retrieval and anti-trial-decryption enforcement."""

    def test_o1_lookup_success(self):
        aks = AssociativeKeyStore(max_retained_epochs=5)
        key_bytes = b"\x42" * 32
        aks.register_key(epoch=10, key_id="QKID-A", key_bytes=key_bytes)

        retrieved = aks.lookup_key(epoch=10, key_id="QKID-A")
        assert retrieved == key_bytes

    def test_unknown_key_returns_none_instantly(self):
        aks = AssociativeKeyStore(max_retained_epochs=5)
        # Lookup on non-registered key returns None immediately
        assert aks.lookup_key(epoch=99, key_id="NON_EXISTENT") is None

    def test_bounded_epoch_pruning(self):
        aks = AssociativeKeyStore(max_retained_epochs=3)
        # Register epochs 1, 2, 3, 4, 5
        for ep in range(1, 6):
            aks.register_key(epoch=ep, key_id=f"KID-{ep}", key_bytes=bytes([ep] * 32))

        # Active epoch is 5; retention window is max 3 epochs (epochs >= 2 retained, epoch 1 pruned)
        assert aks.lookup_key(epoch=5, key_id="KID-5") is not None
        assert aks.lookup_key(epoch=4, key_id="KID-4") is not None
        assert aks.lookup_key(epoch=2, key_id="KID-2") is not None
        assert aks.lookup_key(epoch=1, key_id="KID-1") is None  # Pruned

    def test_ibdm_degraded_key_derivation(self):
        aks = AssociativeKeyStore()
        root_key = b"\xDE" * 32
        aks.register_key(epoch=1, key_id="KID-ROOT", key_bytes=root_key, sec_mode="QUANTUM_SECURE")

        # Derive degraded key for epoch 100, seq 1
        k_deg1 = aks.derive_degraded_key(epoch=100, seq=1)
        k_deg2 = aks.derive_degraded_key(epoch=100, seq=2)
        assert k_deg1 is not None
        assert len(k_deg1) == 32
        assert k_deg1 != k_deg2  # Distinct sequence yields distinct ephemeral session key


class TestAdaptiveRateController:
    """Verifies rate estimation, starvation tracking, and block size recommendation."""

    def test_rate_controller_watermark_adaptation(self):
        ctrl = AdaptiveRateController(base_b_low=3, base_b_high=15, max_capacity=50)

        # Under low demand: watermarks remain at base
        eval_low = ctrl.update_and_evaluate(current_occupancy=4, recent_qber=0.01)
        assert eval_low["dynamic_b_low"] == 3

        # Simulate burst consumption: 40 keys consumed in 0.5s
        t_now = time.time()
        for i in range(40):
            ctrl.record_key_consumption(t_now)

        eval_burst = ctrl.update_and_evaluate(current_occupancy=2, recent_qber=0.01)
        assert eval_burst["dynamic_b_low"] > 3  # Watermark dynamically raised
        assert eval_burst["should_run_worker"] is True

    def test_controller_recommends_n3072_under_noise(self):
        ctrl = AdaptiveRateController()
        # Normal QBER (1.5%): recommends N=1536
        res_normal = ctrl.update_and_evaluate(current_occupancy=10, recent_qber=0.015)
        assert res_normal["recommended_block_size"] == 1536

        # Elevated QBER (3.5%): recommends N=3072 for Leftover Hash Lemma yield
        res_noisy = ctrl.update_and_evaluate(current_occupancy=10, recent_qber=0.035)
        assert res_noisy["recommended_block_size"] == 3072


class TestKeyLifecycleAndControllerPolicies:
    """Regression test suite for key double-popping and explicit policy states."""

    def test_key_double_popping_regression(self):
        """Verifies that 1 key is reused for max_invocations frames and never double-popped."""
        from qkd.deadline_controller import DeadlineAwareKeyTelemetryController
        res = QuantumKeyReservoir(capacity=10)
        # Push 5 initial quantum keys
        for i in range(1, 6):
            res.push_key(KeyRecord(f"QKID-REUSE-{i}", i, bytes([i] * 32)))
        assert res.occupancy == 5

        ctrl = DeadlineAwareKeyTelemetryController(
            reservoir=res,
            queue_capacity=50,
            deadline_seconds=2.0,
            max_invocations_per_key=3,  # 3 frames per key
        )

        # Enqueue 9 frames
        for seq in range(1, 10):
            assert ctrl.enqueue_telemetry(seq=seq, data={"seq": seq}) is True

        # Schedule all 9 frames
        allocated_keys = []
        for _ in range(9):
            frame, mode, key = ctrl.schedule_next_transmission()
            assert frame is not None
            assert mode == SecurityMode.NORMAL_QUANTUM.value
            allocated_keys.append(key.key_id)

        # 9 frames with 3 invocations/key must consume EXACTLY 3 keys from reservoir
        # Keys 1-3 for frames 1-3, Keys 4-6 for frames 4-6, Keys 7-9 for frames 7-9
        assert allocated_keys[0] == allocated_keys[1] == allocated_keys[2] == "QKID-REUSE-1"
        assert allocated_keys[3] == allocated_keys[4] == allocated_keys[5] == "QKID-REUSE-2"
        assert allocated_keys[6] == allocated_keys[7] == allocated_keys[8] == "QKID-REUSE-3"

        # Reservoir occupancy must be EXACTLY 5 - 3 = 2 (NOT empty due to double-popping!)
        assert res.occupancy == 2

    def test_strict_quantum_policy_rejects_classical_degradation(self):
        """Under STRICT_QUANTUM, empty reservoir must transition to UNAVAILABLE without fallback."""
        from qkd.deadline_controller import DeadlineAwareKeyTelemetryController
        from qkd.models import SecurityPolicy
        res = QuantumKeyReservoir(capacity=10)
        assert res.occupancy == 0  # Empty

        ctrl = DeadlineAwareKeyTelemetryController(
            reservoir=res,
            queue_capacity=10,
            deadline_seconds=0.2,
            policy=SecurityPolicy.STRICT_QUANTUM,
        )

        ctrl.enqueue_telemetry(seq=1, data={"msg": "strict_test"})
        frame, mode, key = ctrl.schedule_next_transmission()
        assert frame is None  # Frame stays queued awaiting quantum keys
        assert mode == SecurityMode.UNAVAILABLE.value
        assert key is None
        assert ctrl.total_unavailable_events == 1
        assert ctrl.total_degraded_allocated == 0

    def test_sensor_uses_allocated_key_without_reservoir_pop(self):
        """Verifies that passing allocated_key to Sensor does not pop from the reservoir."""
        from iot_client.sensor_qres import IoTSensorClientQRes
        res = QuantumKeyReservoir(capacity=10)
        res.push_key(KeyRecord("QKID-SENSOR-1", 1, b"\x88" * 32))
        assert res.occupancy == 1

        sensor = IoTSensorClientQRes(reservoir=res, device_id="IOT-NO-DOUBLE-POP")
        sensor.connect()
        custom_key = KeyRecord("QKID-EXPLICIT", 99, b"\x99" * 32)

        try:
            # Publish reading passing explicit allocated_key
            env, enc_ms = sensor.publish_reading(
                reading_dict={"reading_id": 1, "temp": 21.0},
                allocated_key=custom_key,
            )

            assert env["key_id"] == "QKID-EXPLICIT"
            assert env["epoch"] == 99
            # Reservoir occupancy must remain 1 because sensor did NOT call pop_key()
            assert res.occupancy == 1
        finally:
            sensor.disconnect()
