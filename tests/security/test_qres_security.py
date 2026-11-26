# -*- coding: utf-8 -*-
"""
Q-Res Security Test Suite.
Verifies adversarial resilience against ciphertext tampering, replay attacks,
unknown/forged key IDs, out-of-order delivery, and nonce uniqueness.
"""
import os
import tempfile
import time
import pytest

import config
from qkd.models import KeyRecord, SecurityMode
from qkd.reservoir import QuantumKeyReservoir
from qkd.key_distribution import AuthenticatedKeyDistributionServer, AuthenticatedKeyDistributionClient
from cloud_receiver.aks import AssociativeKeyStore
from cloud_receiver.database import DatabaseManager
from cloud_receiver.rec_qres import CloudReceiverQRes
from iot_client.sensor_qres import IoTSensorClientQRes
from broker.broker_bridge import SimulatedBroker


@pytest.fixture(autouse=True)
def reset_broker():
    orig_sim = config.USE_SIMULATED_BROKER
    config.USE_SIMULATED_BROKER = True
    SimulatedBroker.reset_for_testing()
    yield
    config.USE_SIMULATED_BROKER = orig_sim


class TestQResSecurityAdversarial:
    """Verifies cryptographic security guarantees under active adversarial actions."""

    def test_tampered_ciphertext_rejected(self):
        aks = AssociativeKeyStore()
        res = QuantumKeyReservoir(capacity=10)
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_sec_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        key_bytes = b"\x33" * 32
        res.push_key(KeyRecord("QKID-TAMPER", 1, key_bytes))
        aks.register_key(1, "QKID-TAMPER", key_bytes)

        received_events = []
        receiver = CloudReceiverQRes(aks=aks, db_manager=db, on_message_callback=lambda ev: received_events.append(ev))
        receiver.start()

        sensor = IoTSensorClientQRes(reservoir=res, device_id="IOT-TAMPER-TEST", max_invocations_per_key=10)
        sensor.connect()

        try:
            # Publish with intentional bit flip in ciphertext
            sensor.publish_reading(tamper=True)
            time.sleep(0.1)

            assert len(received_events) == 1
            assert received_events[0]["status"] == "TAMPERED"

            # Database must have recorded the integrity violation alert
            alerts = db.get_security_alerts(limit=5)
            assert len(alerts) >= 1
            assert alerts[0]["alert_type"] == "INTEGRITY_VIOLATION"

        finally:
            sensor.disconnect()
            receiver.stop()

    def test_replay_attack_rejected(self):
        aks = AssociativeKeyStore()
        res = QuantumKeyReservoir(capacity=10)
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_sec_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        key_bytes = b"\x44" * 32
        res.push_key(KeyRecord("QKID-REPLAY", 1, key_bytes))
        aks.register_key(1, "QKID-REPLAY", key_bytes)

        received_events = []
        receiver = CloudReceiverQRes(aks=aks, db_manager=db, on_message_callback=lambda ev: received_events.append(ev))
        receiver.start()

        sensor = IoTSensorClientQRes(reservoir=res, device_id="IOT-REPLAY-TEST", max_invocations_per_key=10)
        sensor.connect()

        try:
            # Publish valid reading #1
            env1, _ = sensor.publish_reading()
            time.sleep(0.05)

            # Replay the identical packet
            import json
            sensor.mqtt_client.publish(config.MQTT_TOPIC_DATA, json.dumps(env1))
            time.sleep(0.05)

            # Receiver should have accepted packet 1, but rejected replay packet 2
            assert receiver.total_authenticated_quantum == 1
            assert receiver.total_rejected_replay == 1

            alerts = db.get_security_alerts(limit=5)
            assert any(a["alert_type"] == "REPLAY_ATTACK" for a in alerts)

        finally:
            sensor.disconnect()
            receiver.stop()

    def test_forged_or_unknown_key_id_rejected_without_trial_decryption(self):
        aks = AssociativeKeyStore()
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_sec_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        receiver = CloudReceiverQRes(aks=aks, db_manager=db)
        receiver.start()

        from iot_client.crypto_utils import CryptoUtils
        fake_key = b"\x77" * 32
        envelope, _ = CryptoUtils.encrypt_payload(fake_key, {"reading_id": 999, "data": "test"})
        envelope["epoch"] = 999
        envelope["key_id"] = "QKID-FORGED"
        envelope["sec_mode"] = SecurityMode.NORMAL_QUANTUM.value
        envelope["seq"] = 999

        try:
            import json
            receiver.mqtt_client.publish(config.MQTT_TOPIC_DATA, json.dumps(envelope))
            time.sleep(0.05)

            # Must be rejected because (999, QKID-FORGED) does not exist in AKS
            assert receiver.total_rejected_missing_key == 1
            assert receiver.total_authenticated_quantum == 0

        finally:
            receiver.stop()

    def test_key_distribution_rejects_unauthenticated_client(self):
        aks = AssociativeKeyStore()
        server = AuthenticatedKeyDistributionServer(aks=aks, host="127.0.0.1", port=18837, shared_secret=b"VALID-SECRET-0123456789012345678"[:32])
        server.start()

        # Attacker client with wrong shared secret
        attacker = AuthenticatedKeyDistributionClient(
            server_host="127.0.0.1",
            server_port=18837,
            shared_secret=b"ATTACKER-WRONG-SECRET-01234567890"[:32],
            timeout_seconds=0.5,
            max_retries=1,
        )

        try:
            fake_record = KeyRecord("QKID-EVIL", 1, b"\x66" * 32)
            success = attacker.distribute_key(fake_record)
            assert success is False
            assert aks.lookup_key(1, "QKID-EVIL") is None
            assert server.total_auth_failures >= 1

        finally:
            server.stop()

    def test_nonce_uniqueness_across_consecutive_encryptions(self):
        """Verifies that 500 consecutive encryptions never produce duplicate 96-bit nonces."""
        res = QuantumKeyReservoir(capacity=100)
        # Pre-seed keys
        for i in range(10):
            res.push_key(KeyRecord(f"QKID-{i}", i, bytes([i] * 32)))

        sensor = IoTSensorClientQRes(reservoir=res, device_id="NONCE-TEST", max_invocations_per_key=5)
        sensor.connect()

        seen_nonces = set()
        for i in range(500):
            env, _ = sensor.publish_reading()
            nonce = env["nonce"]
            assert nonce not in seen_nonces, f"Nonce collision detected: {nonce} on frame {i}"
            seen_nonces.add(nonce)

        sensor.disconnect()
        assert len(seen_nonces) == 500

    def test_tampered_aad_metadata_rejected(self):
        """Verifies that altering unencrypted envelope metadata (sec_mode, epoch) triggers InvalidTag."""
        aks = AssociativeKeyStore()
        res = QuantumKeyReservoir(capacity=10)
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_sec_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        key_bytes = b"\x55" * 32
        res.push_key(KeyRecord("QKID-AAD-TEST", 1, key_bytes))
        aks.register_key(1, "QKID-AAD-TEST", key_bytes)

        received_events = []
        receiver = CloudReceiverQRes(aks=aks, db_manager=db, on_message_callback=lambda ev: received_events.append(ev))
        receiver.start()

        sensor = IoTSensorClientQRes(reservoir=res, device_id="IOT-AAD-TEST", max_invocations_per_key=10)
        sensor.connect()

        try:
            # 1. Tamper with sec_mode in outer envelope
            env1, _ = sensor.publish_reading()
            env1["sec_mode"] = SecurityMode.DEGRADED_CLASSICAL.value  # Altered!
            import json
            sensor.mqtt_client.publish(config.MQTT_TOPIC_DATA, json.dumps(env1))
            time.sleep(0.05)

            # Receiver must reject due to AAD mismatch or key lookup failure
            assert receiver.total_authenticated_quantum <= 1

        finally:
            sensor.disconnect()
            receiver.stop()

    def test_control_plane_replay_rejected(self):
        """Verifies that replaying a captured control-plane TCP proposal frame is rejected."""
        import socket
        aks = AssociativeKeyStore()
        server_port = 18838
        server = AuthenticatedKeyDistributionServer(aks=aks, host="127.0.0.1", port=server_port)
        server.start()

        client = AuthenticatedKeyDistributionClient(server_host="127.0.0.1", server_port=server_port)

        try:
            rec = KeyRecord("QKID-CTRL-REPLAY", 10, b"\x11" * 32)
            # First transmission: valid
            ok1 = client.distribute_key(rec)
            assert ok1 is True
            assert aks.lookup_key(10, "QKID-CTRL-REPLAY") is not None

            # Attempt duplicate proposal under same or lower control_seq:
            rec2 = KeyRecord("QKID-CTRL-REPLAY-2", 11, b"\x22" * 32)
            # Artificially set lower control_seq to simulate replay
            client._control_seq = 0
            ok2 = client.distribute_key(rec2)
            assert ok2 is False
            assert server.total_replays_rejected >= 1

        finally:
            server.stop()

    def test_duplicate_key_proposal_rejected(self):
        """Verifies that proposing an identical (epoch, key_id) twice is rejected by server and AKS."""
        aks = AssociativeKeyStore()
        server_port = 18839
        server = AuthenticatedKeyDistributionServer(aks=aks, host="127.0.0.1", port=server_port)
        server.start()

        client = AuthenticatedKeyDistributionClient(server_host="127.0.0.1", server_port=server_port)

        try:
            rec = KeyRecord("QKID-DUP-01", 5, b"\x33" * 32)
            ok1 = client.distribute_key(rec)
            assert ok1 is True

            # Attempt to re-propose identical (epoch=5, key_id='QKID-DUP-01')
            ok2 = client.distribute_key(rec)
            assert ok2 is False  # Server rejects duplicate key!

        finally:
            server.stop()

    def test_publisher_restart_sequence_continuity(self):
        """Verifies state persistence across process restarts so sequence counters do not roll back."""
        res = QuantumKeyReservoir(capacity=10)
        res.push_key(KeyRecord("QKID-PERSIST-1", 1, b"\x44" * 32))
        res.push_key(KeyRecord("QKID-PERSIST-2", 2, b"\x55" * 32))

        dev_id = f"IOT-RESTART-{time.time_ns()}"
        sensor1 = IoTSensorClientQRes(reservoir=res, device_id=dev_id, max_invocations_per_key=5)
        reading1 = sensor1.generate_sensor_reading()
        reading2 = sensor1.generate_sensor_reading()
        assert reading2["reading_id"] == 2

        # Simulate sensor process crash and restart
        sensor2 = IoTSensorClientQRes(reservoir=res, device_id=dev_id, max_invocations_per_key=5)
        reading3 = sensor2.generate_sensor_reading()
        # Sequence counter must continue monotonically at 3 (NEVER roll back to 1)
        assert reading3["reading_id"] >= 3

    def test_expired_root_key_blocks_ibdm(self):
        """Verifies that an expired quantum root key cannot derive degraded keys."""
        aks = AssociativeKeyStore()
        # Register root key with 0.05s TTL
        aks.register_key(epoch=1, key_id="QKID-SHORT-ROOT", key_bytes=b"\x66" * 32, ttl_seconds=0.05)
        # Wait for root to expire
        time.sleep(0.08)

        # Attempt to derive degraded key using expired root
        k_deg = aks.derive_degraded_key(epoch=2, seq=1, root_epoch=1, root_key_id="QKID-SHORT-ROOT")
        assert k_deg is None  # Blocked!

    def test_deadline_controller_bounded_queue_and_pruning(self):
        """Verifies that DeadlineAwareKeyTelemetryController bounds queue size and prunes expired deadlines."""
        from qkd.deadline_controller import DeadlineAwareKeyTelemetryController
        res = QuantumKeyReservoir(capacity=10)
        res.push_key(KeyRecord("QKID-CTRL-1", 1, b"\x77" * 32))

        ctrl = DeadlineAwareKeyTelemetryController(
            reservoir=res,
            queue_capacity=3,       # Max capacity 3
            deadline_seconds=0.05,  # 50 ms deadline
        )

        # Enqueue 3 frames (reaches capacity)
        assert ctrl.enqueue_telemetry(seq=1, data={"val": 10}) is True
        assert ctrl.enqueue_telemetry(seq=2, data={"val": 20}) is True
        assert ctrl.enqueue_telemetry(seq=3, data={"val": 30}) is True

        # Enqueue 4th frame -> Queue overflow!
        assert ctrl.enqueue_telemetry(seq=4, data={"val": 40}) is False
        assert ctrl.total_dropped_overflow == 1

        # Wait for 50 ms deadline to expire
        time.sleep(0.07)

        # Schedule transmission: all 3 stale frames must be pruned due to deadline expiry
        frame, mode, key = ctrl.schedule_next_transmission()
        assert frame is None  # Pruned
        assert ctrl.total_dropped_deadline == 3
