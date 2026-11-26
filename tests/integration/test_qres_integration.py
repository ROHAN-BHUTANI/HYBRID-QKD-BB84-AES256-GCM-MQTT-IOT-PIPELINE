# -*- coding: utf-8 -*-
"""
Q-Res Integration Test Suite.
Verifies network-facing key distribution over sockets, continuous non-blocking
telemetry streaming, in-band epoch dispatch, and starvation recovery.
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
def reset_simulated_broker():
    """Reset in-memory broker queue between tests."""
    orig_sim = config.USE_SIMULATED_BROKER
    config.USE_SIMULATED_BROKER = True
    SimulatedBroker.reset_for_testing()
    yield
    config.USE_SIMULATED_BROKER = orig_sim


class TestKeyDistributionSocket:
    """Verifies independent key distribution across TCP socket without in-memory callbacks."""

    def test_key_distribution_propose_and_ack(self):
        aks = AssociativeKeyStore()
        server_port = 18836
        server = AuthenticatedKeyDistributionServer(aks=aks, host="127.0.0.1", port=server_port)
        server.start()

        client = AuthenticatedKeyDistributionClient(server_host="127.0.0.1", server_port=server_port)

        try:
            record = KeyRecord(
                key_id="QKID-TEST-01",
                epoch=101,
                key_bytes=b"\x55" * 32,
                qber=0.012,
            )

            # Transmit proposal over socket and wait for ACK
            success = client.distribute_key(record)
            assert success is True

            # Verify Bob installed the key in his AKS
            installed_key = aks.lookup_key(epoch=101, key_id="QKID-TEST-01")
            assert installed_key == b"\x55" * 32

        finally:
            server.stop()


class TestQResEndToEndStreaming:
    """Verifies non-blocking streaming, zero trial decryption, and multi-epoch rollover."""

    def test_continuous_telemetry_streaming_with_rollover(self):
        aks = AssociativeKeyStore()
        reservoir = QuantumKeyReservoir(capacity=20, b_low=2, b_high=15)
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_int_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        # Pre-seed 3 quantum keys in both Alice's reservoir and Bob's AKS
        for ep in range(1, 4):
            k_bytes = bytes([ep * 10] * 32)
            kid = f"QKID-GEN-{ep}"
            rec = KeyRecord(key_id=kid, epoch=ep, key_bytes=k_bytes)
            reservoir.push_key(rec)
            aks.register_key(epoch=ep, key_id=kid, key_bytes=k_bytes)

        received_events = []
        receiver = CloudReceiverQRes(
            aks=aks,
            db_manager=db,
            on_message_callback=lambda ev: received_events.append(ev),
            client_id="rec_test_sub",
        )
        receiver.start()

        # Invocation limit M = 2 frames per key
        sensor = IoTSensorClientQRes(
            reservoir=reservoir,
            device_id="IOT-QRES-TEST-01",
            max_invocations_per_key=2,
            experiment_id="EXP-QRES-TEST",
        )
        sensor.connect()

        try:
            published_frames = []
            # Publish 6 frames across 3 key generations (2 frames per key)
            for i in range(1, 7):
                env, enc_ms = sensor.publish_reading()
                published_frames.append(env)
                time.sleep(0.01)

            # Wait for broker queue drain
            SimulatedBroker.drain(timeout=3.0)

            assert len(received_events) == 6
            assert all(ev["status"] == "AUTHENTICATED" for ev in received_events)
            assert all(ev["sec_mode"] == SecurityMode.NORMAL_QUANTUM.value for ev in received_events)

            # Verify 3 distinct epochs used
            epochs_received = [ev["epoch"] for ev in received_events]
            assert epochs_received == [1, 1, 2, 2, 3, 3]

            # Verify zero trial decryptions (successful lookups match packet count)
            aks_metrics = aks.get_metrics()
            assert aks_metrics["successful_lookups"] == 6
            assert aks_metrics["failed_lookups"] == 0

        finally:
            sensor.disconnect()
            receiver.stop()

    def test_starvation_and_seamless_recovery(self):
        """Tests that when QKD is starved, IBDM maintains continuous delivery with zero drops."""
        aks = AssociativeKeyStore()
        reservoir = QuantumKeyReservoir(capacity=20, b_low=2, b_high=15)
        tmp_db = os.path.join(tempfile.gettempdir(), f"qres_int_test_{time.time_ns()}.db")
        db = DatabaseManager(tmp_db)

        # Alice and Bob start with 1 initial quantum key
        root_key = b"\x88" * 32
        rec_init = KeyRecord(key_id="QKID-ROOT-01", epoch=1, key_bytes=root_key)
        reservoir.push_key(rec_init)
        aks.register_key(epoch=1, key_id="QKID-ROOT-01", key_bytes=root_key)

        received_events = []
        receiver = CloudReceiverQRes(
            aks=aks,
            db_manager=db,
            on_message_callback=lambda ev: received_events.append(ev),
        )
        receiver.start()

        # Invocation limit M = 1 (every packet demands a new key!)
        sensor = IoTSensorClientQRes(
            reservoir=reservoir,
            device_id="IOT-STARVE-TEST",
            max_invocations_per_key=1,
        )
        sensor.connect()

        try:
            # Packet 1 consumes the single available quantum key
            env1, _ = sensor.publish_reading()
            time.sleep(0.05)

            # Packet 2 encounters EMPTY RESERVOIR (Starvation!)
            # Must NOT block: enters In-Band Degraded Mode (IBDM)
            env2, _ = sensor.publish_reading()
            time.sleep(0.05)

            # Packet 3 also in degraded mode
            env3, _ = sensor.publish_reading()
            time.sleep(0.05)

            # Now QKD recovers and supplies fresh key
            fresh_key = b"\x99" * 32
            rec_fresh = KeyRecord(key_id="QKID-RECOVERED", epoch=2, key_bytes=fresh_key)
            reservoir.push_key(rec_fresh)
            aks.register_key(epoch=2, key_id="QKID-RECOVERED", key_bytes=fresh_key)

            # Packet 4 consumes the recovered quantum key
            env4, _ = sensor.publish_reading()
            SimulatedBroker.drain(timeout=3.0)

            assert len(received_events) == 4
            # Packet 1: Normal Quantum
            assert received_events[0]["status"] == "AUTHENTICATED"
            assert received_events[0]["sec_mode"] == SecurityMode.NORMAL_QUANTUM.value

            # Packet 2 & 3: Degraded Mode (Delivered with zero drops!)
            assert received_events[1]["status"] == "DEGRADED_AUTHENTICATED"
            assert received_events[1]["sec_mode"] == SecurityMode.DEGRADED_CLASSICAL.value
            assert received_events[2]["status"] == "DEGRADED_AUTHENTICATED"

            # Packet 4: Recovered Normal Quantum!
            assert received_events[3]["status"] == "AUTHENTICATED"
            assert received_events[3]["sec_mode"] == SecurityMode.NORMAL_QUANTUM.value

        finally:
            sensor.disconnect()
            receiver.stop()
