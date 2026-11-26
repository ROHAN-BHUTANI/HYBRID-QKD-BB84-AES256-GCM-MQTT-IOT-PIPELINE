# -*- coding: utf-8 -*-
"""
MQTT Broker Bridge Module.
Provides dual-mode MQTT connectivity:
1. Simulated In-Memory Broker (default: zero-dependency, thread-safe, 100% offline reproducible)
2. Live Paho-MQTT Client (connects to local Eclipse Mosquitto or public cloud brokers)
"""
import sys
import os
import json
import time
import queue
import threading
from typing import Callable, Dict, List, Any, Optional, Tuple

# Ensure project root is in python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config

try:
    import paho.mqtt.client as mqtt
    PAHO_AVAILABLE = True
except ImportError:
    PAHO_AVAILABLE = False


class SimulatedBroker:
    """
    Thread-safe in-memory publish/subscribe broker for offline prototype execution.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(SimulatedBroker, cls).__new__(cls)
                cls._instance.subscribers: Dict[str, List[Callable]] = {}
                cls._instance.queue = queue.Queue()
                cls._instance.running = True
                cls._instance.worker = threading.Thread(
                    target=cls._instance._dispatch_loop, daemon=True
                )
                cls._instance.worker.start()
            return cls._instance

    def _dispatch_loop(self):
        while self.running:
            try:
                topic, payload_str = self.queue.get(timeout=0.1)
                with self._lock:
                    handlers = list(self.subscribers.get(topic, []))
                for handler in handlers:
                    try:
                        handler(topic, payload_str)
                    except Exception as e:
                        print(f"[SimulatedBroker Error] Handler exception: {e}")
                self.queue.task_done()
            except queue.Empty:
                continue

    def publish(self, topic: str, payload_str: str):
        self.queue.put((topic, payload_str))

    def subscribe(self, topic: str, callback: Callable[[str, str], None]):
        with self._lock:
            if topic not in self.subscribers:
                self.subscribers[topic] = []
            self.subscribers[topic].append(callback)

    def unsubscribe(self, topic: str, callback: Callable[[str, str], None]):
        with self._lock:
            if topic in self.subscribers and callback in self.subscribers[topic]:
                self.subscribers[topic].remove(callback)

    @classmethod
    def reset_for_testing(cls):
        """Clear all subscriptions and queue. ONLY for use in automated tests."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.subscribers.clear()
                try:
                    while not cls._instance.queue.empty():
                        cls._instance.queue.get_nowait()
                        cls._instance.queue.task_done()
                except Exception:
                    pass

    @classmethod
    def drain(cls, timeout: float = 2.0):
        """Wait until all queued messages are processed with explicit timeout."""
        if cls._instance is not None:
            t0 = time.time()
            while cls._instance.queue.unfinished_tasks > 0 and (time.time() - t0) < timeout:
                time.sleep(0.005)
            time.sleep(0.02)


class BaseMQTTClient:
    """Unified interface for both simulated and live MQTT clients."""
    def connect(self):
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError

    def publish(self, topic: str, payload: str, qos: int = 1):
        raise NotImplementedError

    def subscribe(self, topic: str, callback: Callable[[str, str], None], qos: int = 1):
        raise NotImplementedError


class LocalSimulatedClient(BaseMQTTClient):
    """Client that communicates via the in-memory SimulatedBroker."""
    def __init__(self, client_id: str):
        self.client_id = client_id
        self.broker = SimulatedBroker()
        self.connected = False
        self._subscriptions: List[tuple] = []

    def connect(self):
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False
        for topic, callback in self._subscriptions:
            self.broker.unsubscribe(topic, callback)
        self._subscriptions.clear()

    def publish(self, topic: str, payload: str, qos: int = 1):
        if not self.connected:
            raise ConnectionError("Client is not connected.")
        self.broker.publish(topic, payload)

    def subscribe(self, topic: str, callback: Callable[[str, str], None], qos: int = 1):
        if not self.connected:
            raise ConnectionError("Client is not connected.")
        self.broker.subscribe(topic, callback)
        self._subscriptions.append((topic, callback))


class PahoLiveClient(BaseMQTTClient):
    """
    Robust client communicating with a real MQTT broker via paho-mqtt 2.x.
    Features:
    - Paho 2.x CallbackAPIVersion.VERSION2
    - QoS 0 / 1 / 2 publish and subscribe
    - Synchronous connection handshake with timeout (raises ConnectionError if broker down, NEVER falls back)
    - Automatic resubscription on reconnection
    - Bounded offline buffer when disconnected
    - Optional TLS configuration
    - Optional username/password authentication
    """
    def __init__(
        self,
        client_id: str,
        host: Optional[str] = None,
        port: Optional[int] = None,
        keepalive: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        ca_certs: Optional[str] = None,
        certfile: Optional[str] = None,
        keyfile: Optional[str] = None,
        tls_insecure: bool = False,
        buffer_capacity: int = 100
    ):
        if not PAHO_AVAILABLE:
            raise RuntimeError("paho-mqtt is not installed.")
        self.client_id = client_id
        self.host = host or config.MQTT_BROKER_HOST
        self.port = port or config.MQTT_BROKER_PORT
        self.keepalive = keepalive or config.MQTT_KEEPALIVE
        
        # Callbacks map: topic -> (callback, qos)
        self.callbacks: Dict[str, Tuple[Callable, int]] = {}
        self.connected = False
        self._connected_event = threading.Event()
        self._connect_rc = None
        self._offline_buffer: queue.Queue = queue.Queue(maxsize=buffer_capacity)
        self._lock = threading.Lock()

        # Support Paho MQTT v2 CallbackAPIVersion
        try:
            self.client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2, client_id=client_id
            )
        except AttributeError:
            self.client = mqtt.Client(client_id=client_id)

        # Configure credentials if provided
        if username is not None:
            self.client.username_pw_set(username, password)

        # Configure TLS if certificates provided
        if ca_certs is not None:
            self.client.tls_set(
                ca_certs=ca_certs,
                certfile=certfile,
                keyfile=keyfile
            )
            if tls_insecure:
                self.client.tls_insecure_set(True)

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_publish = self._on_publish
        self.client.on_subscribe = self._on_subscribe

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        self._connect_rc = reason_code
        if reason_code == 0 or (hasattr(reason_code, "is_failure") and not reason_code.is_failure):
            self.connected = True
            self._connected_event.set()
            # Resubscribe to all registered topics
            with self._lock:
                for topic, (cb, qos) in self.callbacks.items():
                    self.client.subscribe(topic, qos=qos)
            # Flush offline buffer
            self._flush_buffer()
        else:
            self.connected = False
            self._connected_event.set()

    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code=None, properties=None):
        self.connected = False
        self._connected_event.clear()

    def _on_message(self, client, userdata, message):
        payload_str = message.payload.decode("utf-8")
        topic = message.topic
        with self._lock:
            cb_entry = self.callbacks.get(topic)
        if cb_entry:
            cb, _ = cb_entry
            try:
                cb(topic, payload_str)
            except Exception as e:
                print(f"[PahoLiveClient Error] Handler exception: {e}")

    def _on_publish(self, client, userdata, mid, reason_code=None, properties=None):
        pass

    def _on_subscribe(self, client, userdata, mid, reason_codes=None, properties=None):
        pass

    def _flush_buffer(self):
        while not self._offline_buffer.empty() and self.connected:
            try:
                topic, payload, qos = self._offline_buffer.get_nowait()
                self.client.publish(topic, payload, qos=qos)
                self._offline_buffer.task_done()
            except queue.Empty:
                break

    def connect(self, timeout: float = 5.0) -> bool:
        self._connected_event.clear()
        try:
            self.client.connect(self.host, self.port, self.keepalive)
        except Exception as e:
            raise ConnectionError(f"Could not initiate TCP connection to MQTT broker at {self.host}:{self.port}: {e}")
        self.client.loop_start()
        if not self._connected_event.wait(timeout=timeout):
            self.disconnect()
            raise TimeoutError(f"Timed out connecting to MQTT broker at {self.host}:{self.port} within {timeout}s")
        if not self.connected:
            rc = self._connect_rc
            self.disconnect()
            raise ConnectionRefusedError(f"MQTT broker at {self.host}:{self.port} rejected connection (reason_code={rc})")
        return True

    def disconnect(self):
        self.connected = False
        self._connected_event.clear()
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass

    def publish(self, topic: str, payload: str, qos: int = 1):
        if not self.connected:
            try:
                self._offline_buffer.put_nowait((topic, payload, qos))
                return None
            except queue.Full:
                raise BufferError("PahoLiveClient offline buffer is full; message dropped.")
        return self.client.publish(topic, payload, qos=qos)

    def subscribe(self, topic: str, callback: Callable[[str, str], None], qos: int = 1):
        with self._lock:
            self.callbacks[topic] = (callback, qos)
        if self.connected:
            self.client.subscribe(topic, qos=qos)


def get_mqtt_client(client_id: str) -> BaseMQTTClient:
    """Factory function returning the configured MQTT client implementation."""
    if config.USE_SIMULATED_BROKER:
        return LocalSimulatedClient(client_id)
    else:
        return PahoLiveClient(client_id)

