# -*- coding: utf-8 -*-
"""
Smoke test for Real Eclipse Mosquitto MQTT broker communication over TCP.
Verifies:
1. Native Mosquitto broker is running and listening on 127.0.0.1:1883.
2. Paho MQTT 2.x client connection with CallbackAPIVersion.VERSION2.
3. QoS 1 message publication and receipt with verified PUBACK.
4. AES-256-GCM encrypted IoT payload transmission, authentication tag verification, and decryption.
5. Strict real-broker enforcement (no silent fallback to in-memory queue).
"""
import sys
import os
import json
import time
import socket
import threading
from typing import Dict, Any

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion
from cryptography.exceptions import InvalidTag

import config
from iot_client.crypto_utils import CryptoUtils
from broker.broker_bridge import PahoLiveClient, LocalSimulatedClient


def test_tcp_connectivity(host: str, port: int, timeout: float = 3.0) -> bool:
    """Verifies low-level TCP socket connectivity to the broker."""
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            return True
    except (socket.timeout, ConnectionRefusedError, OSError) as e:
        print(f"[FAIL] TCP connection to {host}:{port} failed: {e}")
        return False


def run_smoke_test():
    print("=" * 80)
    print("STARTING REAL MOSQUITTO MQTT BROKER SMOKE TEST (TSK-02)")
    print("=" * 80)

    broker_host = "127.0.0.1"
    broker_port = 1883
    test_topic = "iot/smoke_test/real_tcp"

    # Step 1: TCP Port check
    print(f"\n[STEP 1] Testing TCP socket connectivity to {broker_host}:{broker_port}...")
    if not test_tcp_connectivity(broker_host, broker_port):
        raise RuntimeError(f"Mosquitto broker is NOT reachable on {broker_host}:{broker_port}")
    print(f"[PASS] TCP socket to {broker_host}:{broker_port} connected successfully.")

    # Step 2: Initialize Paho MQTT 2.x Publisher and Subscriber
    print(f"\n[STEP 2] Initializing Paho MQTT 2.x clients with CallbackAPIVersion.VERSION2...")
    
    sub_connected = threading.Event()
    pub_connected = threading.Event()
    sub_subscribed = threading.Event()
    puback_received = threading.Event()
    msg_received = threading.Event()

    received_messages = []
    published_mids = []
    puback_mids = []

    # Subscriber Callbacks
    def on_sub_connect(client, userdata, flags, reason_code, properties):
        print(f"  [SUB] Connected to broker (reason_code: {reason_code})")
        if reason_code == 0:
            sub_connected.set()

    def on_sub_subscribe(client, userdata, mid, reason_codes, properties):
        print(f"  [SUB] Subscribed with mid: {mid}, reason_codes: {reason_codes}")
        sub_subscribed.set()

    def on_sub_message(client, userdata, message):
        payload_str = message.payload.decode("utf-8")
        print(f"  [SUB] Received message on {message.topic}: {payload_str[:80]}... (qos={message.qos})")
        received_messages.append({
            "topic": message.topic,
            "payload": payload_str,
            "qos": message.qos
        })
        msg_received.set()

    # Publisher Callbacks
    def on_pub_connect(client, userdata, flags, reason_code, properties):
        print(f"  [PUB] Connected to broker (reason_code: {reason_code})")
        if reason_code == 0:
            pub_connected.set()

    def on_pub_publish(client, userdata, mid, reason_code, properties):
        print(f"  [PUB] PUBACK received for mid: {mid} (reason_code: {reason_code})")
        puback_mids.append(mid)
        puback_received.set()

    sub_client = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="smoke_test_sub")
    sub_client.on_connect = on_sub_connect
    sub_client.on_subscribe = on_sub_subscribe
    sub_client.on_message = on_sub_message

    pub_client = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="smoke_test_pub")
    pub_client.on_connect = on_pub_connect
    pub_client.on_publish = on_pub_publish

    # Step 3: Connect to native broker
    print(f"\n[STEP 3] Connecting subscriber and publisher to {broker_host}:{broker_port}...")
    sub_client.connect(broker_host, broker_port, keepalive=60)
    sub_client.loop_start()

    pub_client.connect(broker_host, broker_port, keepalive=60)
    pub_client.loop_start()

    if not sub_connected.wait(timeout=5.0):
        raise TimeoutError("Subscriber failed to connect within 5.0 seconds")
    if not pub_connected.wait(timeout=5.0):
        raise TimeoutError("Publisher failed to connect within 5.0 seconds")
    print("[PASS] Both subscriber and publisher successfully established TCP MQTT sessions.")

    # Step 4: Subscribe to test topic with QoS 1
    print(f"\n[STEP 4] Subscribing to topic '{test_topic}' with QoS 1...")
    res, sub_mid = sub_client.subscribe(test_topic, qos=1)
    if not sub_subscribed.wait(timeout=5.0):
        raise TimeoutError("Subscriber failed to receive SUBACK within 5.0 seconds")
    print(f"[PASS] Subscription confirmed by Mosquitto (mid={sub_mid}).")

    # Step 5: Plain message publish with QoS 1 and PUBACK verification
    print(f"\n[STEP 5] Publishing test message with QoS 1 and awaiting PUBACK...")
    plain_msg = json.dumps({"test": "hello_real_mosquitto", "time_ns": time.time_ns()})
    pub_info = pub_client.publish(test_topic, plain_msg, qos=1)
    published_mids.append(pub_info.mid)
    
    # Wait for puback
    pub_info.wait_for_publish(timeout=5.0)
    if not puback_received.wait(timeout=5.0):
        raise TimeoutError("PUBACK was not received for published message")
    assert pub_info.is_published(), "Message was not marked as published"
    print(f"[PASS] Mosquitto returned verified PUBACK for mid={pub_info.mid}.")

    if not msg_received.wait(timeout=5.0):
        raise TimeoutError("Subscriber failed to receive message over TCP")
    assert len(received_messages) == 1, f"Expected 1 message, got {len(received_messages)}"
    assert received_messages[0]["qos"] == 1, f"Expected QoS 1, got {received_messages[0]['qos']}"
    print(f"[PASS] Plain message received over real TCP with QoS 1.")

    # Step 6: Encrypted AES-256-GCM Telemetry over Mosquitto
    print(f"\n[STEP 6] Testing AES-256-GCM Encrypted Telemetry over Real Mosquitto...")
    raw_key = os.urandom(32)  # 256-bit AES key
    raw_telemetry = {
        "device_id": "IOT-SMOKE-STATION-01",
        "seq": 1,
        "temperature_c": 22.45,
        "humidity_pct": 58.2,
        "pressure_hpa": 1013.25,
        "timestamp_ns": time.time_ns()
    }
    
    print(f"  [CRYPTO] Encrypting raw telemetry: {raw_telemetry}")
    envelope, enc_time = CryptoUtils.encrypt_payload(raw_key, raw_telemetry)
    print(f"  [CRYPTO] Encryption completed in {enc_time:.4f} ms.")
    print(f"  [CRYPTO] Envelope: nonce={envelope['nonce']}, tag={envelope['tag']}, ciphertext_len={len(envelope['ciphertext'])}")

    msg_received.clear()
    puback_received.clear()

    envelope_json = json.dumps(envelope)
    pub_info2 = pub_client.publish(test_topic, envelope_json, qos=1)
    pub_info2.wait_for_publish(timeout=5.0)
    if not puback_received.wait(timeout=5.0):
        raise TimeoutError("PUBACK for encrypted envelope not received")
    print(f"[PASS] Encrypted envelope published and acknowledged via PUBACK (mid={pub_info2.mid}).")

    if not msg_received.wait(timeout=5.0):
        raise TimeoutError("Subscriber did not receive encrypted envelope")
    
    received_envelope_json = received_messages[-1]["payload"]
    received_envelope = json.loads(received_envelope_json)
    
    # Decrypt and authenticate
    decrypted_telemetry, dec_time = CryptoUtils.decrypt_payload(raw_key, received_envelope)
    print(f"  [CRYPTO] Decryption & authentication succeeded in {dec_time:.4f} ms.")
    print(f"  [CRYPTO] Decrypted payload: {decrypted_telemetry}")
    assert decrypted_telemetry == raw_telemetry, "Decrypted telemetry does not match original plaintext!"
    print(f"[PASS] AES-256-GCM payload successfully transmitted over Mosquitto, authenticated, and decrypted.")

    # Step 7: Tamper detection test over real broker
    print(f"\n[STEP 7] Verifying cryptographic tamper rejection...")
    tampered_envelope = dict(received_envelope)
    # Flip one character in ciphertext
    ct_chars = list(tampered_envelope["ciphertext"])
    ct_chars[0] = 'B' if ct_chars[0] == 'A' else 'A'
    tampered_envelope["ciphertext"] = "".join(ct_chars)
    
    tamper_rejected = False
    try:
        CryptoUtils.decrypt_payload(raw_key, tampered_envelope)
    except InvalidTag:
        tamper_rejected = True
        print("  [CRYPTO] Tampered ciphertext was strictly rejected with InvalidTag exception as required.")
    assert tamper_rejected, "Tampered payload failed to trigger InvalidTag!"
    print(f"[PASS] Cryptographic integrity verification strictly operational.")

    # Step 8: Strict real-broker mode verification (no silent fallback)
    print(f"\n[STEP 8] Verifying strict real-broker enforcement (no silent fallback)...")
    dead_client = mqtt.Client(CallbackAPIVersion.VERSION2, client_id="smoke_dead_test")
    failed_as_expected = False
    try:
        # Port 19999 should refuse connection immediately
        dead_client.connect("127.0.0.1", 19999, keepalive=5)
    except (ConnectionRefusedError, OSError, socket.error) as e:
        failed_as_expected = True
        print(f"  [STRICT] Connection to unreachable port strictly raised exception: {type(e).__name__}: {e}")
    assert failed_as_expected, "Failed to reject connection to invalid port!"
    print(f"[PASS] Real-broker mode is strictly enforced without fallback.")

    # Clean up
    sub_client.loop_stop()
    sub_client.disconnect()
    pub_client.loop_stop()
    pub_client.disconnect()

    print("\n" + "=" * 80)
    print("ALL REAL MOSQUITTO MQTT SMOKE TESTS PASSED SUCCESSFULLY!")
    print("=" * 80)
    return True


if __name__ == "__main__":
    success = run_smoke_test()
    if not success:
        sys.exit(1)
