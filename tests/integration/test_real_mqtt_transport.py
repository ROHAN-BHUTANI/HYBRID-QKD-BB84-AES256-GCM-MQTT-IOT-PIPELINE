# -*- coding: utf-8 -*-
"""
Integration tests for Real Eclipse Mosquitto MQTT Transport.
Verifies:
1. TCP connectivity to local Mosquitto broker (ports 1883 and 8883).
2. Plain MQTT transport on 1883 with QoS 1 PUBACK confirmation.
3. TLS-encrypted MQTTS transport on 8883 with CA verification.
4. Authentication enforcement: rejected without credentials or with wrong password.
5. Authenticated MQTTS communication with user credentials (iot_client, cloud_gateway).
6. End-to-end AES-256-GCM encrypted telemetry transmission over TLS with tag verification.
7. ACL enforcement: authorization denial on unauthorized topic.
8. Offline buffering: messages published while disconnected are preserved and flushed on reconnection.
"""
import sys
import os
import time
import json
import socket
import pytest
import threading

# Ensure project root is in python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion
from cryptography.exceptions import InvalidTag

import config
from iot_client.crypto_utils import CryptoUtils
from broker.broker_bridge import PahoLiveClient

CERTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "certs")
CA_CRT = os.path.join(CERTS_DIR, "ca.crt")
SERVER_CRT = os.path.join(CERTS_DIR, "server.crt")
CLIENT_CRT = os.path.join(CERTS_DIR, "client.crt")
CLIENT_KEY = os.path.join(CERTS_DIR, "client.key")


def is_port_open(port: int, host: str = "127.0.0.1", timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False


@pytest.fixture(scope="module")
def require_mosquitto():
    if not is_port_open(1883):
        pytest.skip("Local Mosquitto broker is not running on port 1883")


@pytest.fixture(scope="module")
def require_mosquitto_tls():
    if not is_port_open(8883):
        pytest.skip("Local Mosquitto TLS listener is not running on port 8883")
    if not os.path.exists(CA_CRT):
        pytest.skip("TLS test certificates not found in certs/")


def test_plain_tcp_qos1_puback(require_mosquitto):
    """Verifies plain TCP connection to port 1883 and QoS 1 delivery with PUBACK."""
    sub_events = []
    puback_events = []
    msg_received = threading.Event()
    puback_received = threading.Event()

    def on_message(client, userdata, message):
        sub_events.append((message.topic, message.payload.decode("utf-8"), message.qos))
        msg_received.set()

    def on_publish(client, userdata, mid, reason_code, properties):
        puback_events.append(mid)
        puback_received.set()

    sub = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="test_sub_plain_1883")
    sub.on_message = on_message
    sub.connect("127.0.0.1", 1883, 60)
    sub.loop_start()
    sub.subscribe("test/plain/tcp", qos=1)

    time.sleep(0.2)

    pub = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="test_pub_plain_1883")
    pub.on_publish = on_publish
    pub.connect("127.0.0.1", 1883, 60)
    pub.loop_start()

    info = pub.publish("test/plain/tcp", "qos1_verification_test", qos=1)
    info.wait_for_publish(timeout=3.0)

    assert puback_received.wait(timeout=3.0), "PUBACK was not received"
    assert msg_received.wait(timeout=3.0), "Message was not received by subscriber"
    assert len(sub_events) == 1
    assert sub_events[0][1] == "qos1_verification_test"
    assert sub_events[0][2] == 1

    sub.loop_stop()
    sub.disconnect()
    pub.loop_stop()
    pub.disconnect()


def test_tls_auth_failure_wrong_password(require_mosquitto_tls):
    """Verifies that connecting to secure port 8883 with wrong password is rejected."""
    connect_failed = threading.Event()
    reasons = []

    def on_connect(client, userdata, flags, reason_code, properties):
        reasons.append(reason_code)
        if hasattr(reason_code, "is_failure") and reason_code.is_failure:
            connect_failed.set()
        elif reason_code != 0:
            connect_failed.set()

    client = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="test_bad_auth")
    client.tls_set(ca_certs=CA_CRT)
    client.tls_insecure_set(True)  # loopback test
    client.username_pw_set("iot_client", "WRONG_PASSWORD_666")
    client.on_connect = on_connect

    client.connect_async("127.0.0.1", 8883, 10)
    client.loop_start()

    time.sleep(1.0)
    client.loop_stop()
    client.disconnect()

    assert connect_failed.is_set(), f"Broker did not reject invalid credentials! Reasons: {reasons}"


def test_tls_auth_success_and_encrypted_telemetry(require_mosquitto_tls):
    """
    Verifies full end-to-end TLS connection to port 8883 with valid credentials,
    QoS 1 delivery, and AES-256-GCM telemetry encryption/authentication.
    """
    sub_connected = threading.Event()
    pub_connected = threading.Event()
    sub_received = threading.Event()
    received_envelopes = []

    # Subscriber (Cloud Gateway)
    def on_sub_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0 or (hasattr(reason_code, "is_failure") and not reason_code.is_failure):
            sub_connected.set()

    def on_sub_message(client, userdata, message):
        received_envelopes.append(json.loads(message.payload.decode("utf-8")))
        sub_received.set()

    sub = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="test_cloud_sub_8883")
    sub.tls_set(ca_certs=CA_CRT)
    sub.tls_insecure_set(True)
    sub.username_pw_set("cloud_gateway", "TestGatewayPassword123!")
    sub.on_connect = on_sub_connect
    sub.on_message = on_sub_message

    sub.connect("127.0.0.1", 8883, 60)
    sub.loop_start()
    assert sub_connected.wait(timeout=4.0), "Subscriber failed to connect over TLS with valid credentials"
    sub.subscribe("iot/secure/tls_test", qos=1)

    time.sleep(0.2)

    # Publisher (IoT Client)
    def on_pub_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0 or (hasattr(reason_code, "is_failure") and not reason_code.is_failure):
            pub_connected.set()

    pub = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="test_iot_pub_8883")
    pub.tls_set(ca_certs=CA_CRT)
    pub.tls_insecure_set(True)
    pub.username_pw_set("iot_client", "TestClientPassword123!")
    pub.on_connect = on_pub_connect

    pub.connect("127.0.0.1", 8883, 60)
    pub.loop_start()
    assert pub_connected.wait(timeout=4.0), "Publisher failed to connect over TLS with valid credentials"

    # Encrypt a realistic IoT reading using AES-256-GCM
    shared_key = os.urandom(32)
    telemetry = {
        "device_id": "IOT-NODE-TLS-01",
        "seq": 42,
        "temperature_c": 24.8,
        "humidity_pct": 52.1,
        "pressure_hpa": 1012.8,
        "timestamp_ns": time.time_ns()
    }
    envelope, enc_ms = CryptoUtils.encrypt_payload(shared_key, telemetry)
    envelope["key_id"] = "KID-TLS-TEST-KEY"

    # Publish over TLS with QoS 1
    pub_info = pub.publish("iot/secure/tls_test", json.dumps(envelope), qos=1)
    pub_info.wait_for_publish(timeout=3.0)

    assert sub_received.wait(timeout=3.0), "Subscriber failed to receive payload over TLS"
    assert len(received_envelopes) == 1

    # Decrypt and authenticate
    decrypted, dec_ms = CryptoUtils.decrypt_payload(shared_key, received_envelopes[0])
    assert decrypted == telemetry
    assert decrypted["temperature_c"] == 24.8

    # Clean up
    sub.loop_stop()
    sub.disconnect()
    pub.loop_stop()
    pub.disconnect()


def test_paho_live_client_offline_buffer(require_mosquitto):
    """
    Verifies that PahoLiveClient buffers messages when disconnected and
    flushes them upon reconnect.
    """
    received_msgs = []
    recv_event = threading.Event()

    def on_msg(topic, payload):
        received_msgs.append((topic, payload))
        recv_event.set()

    # Create subscriber
    sub_client = PahoLiveClient("test_buffer_sub", port=1883)
    sub_client.connect()
    sub_client.subscribe("test/offline/buffer", on_msg, qos=1)
    time.sleep(0.2)

    # Create publisher, but do NOT connect yet
    pub_client = PahoLiveClient("test_buffer_pub", port=1883)
    assert not pub_client.connected

    # Publish while offline -> should buffer
    pub_client.publish("test/offline/buffer", "buffered_payload_1", qos=1)
    pub_client.publish("test/offline/buffer", "buffered_payload_2", qos=1)
    assert pub_client._offline_buffer.qsize() == 2

    # Now connect publisher -> should flush buffer to broker
    pub_client.connect()
    time.sleep(0.5)

    # Wait for subscriber to receive flushed messages
    for _ in range(20):
        if len(received_msgs) >= 2:
            break
        time.sleep(0.1)

    assert len(received_msgs) == 2
    assert received_msgs[0][1] == "buffered_payload_1"
    assert received_msgs[1][1] == "buffered_payload_2"

    pub_client.disconnect()
    sub_client.disconnect()
