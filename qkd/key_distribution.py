# -*- coding: utf-8 -*-
"""
Q-Res Authenticated Key Distribution Service.
Provides a secure, authenticated, network-facing control channel between independent
Alice (QKD producer / IoT edge node) and Bob (Cloud Ingestion / AKS) processes.

Invariants:
1. Processes are independent OS processes communicating over network sockets.
2. Zero raw key material is transmitted in plaintext: all payloads are authenticated
   and encrypted using AES-256-GCM under a pre-shared control-plane master key.
3. A key does NOT become active until Bob has returned a cryptographically signed KEY_ACK.
4. Duplicate, replayed, or unauthenticated key proposals are rejected immediately.
"""
import hmac
import hashlib
import json
import logging
import os
import secrets
import socket
import threading
import time
from typing import Optional, Dict, Any, Callable, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cloud_receiver.aks import AssociativeKeyStore
from qkd.models import KeyRecord, KeyStatus

logger = logging.getLogger(__name__)

# Pre-shared control-plane secret for authenticating the out-of-band management channel
DEFAULT_CONTROL_SECRET = b"QRES-CONTROL-PLANE-AUTHENTICATION-SECRET-V1-256BITS!"[:32]


class KeyDistributionProtocolError(Exception):
    """Raised when control-plane packet authentication or framing fails."""


class AuthenticatedKeyDistributionServer:
    """
    Server-side key management daemon running on the Cloud Receiver host (Bob).
    Receives encrypted key installation proposals from Alice, verifies authenticity,
    installs keys into the AssociativeKeyStore (AKS), and returns authenticated ACKs.
    """

    def __init__(
        self,
        aks: AssociativeKeyStore,
        host: str = "127.0.0.1",
        port: int = 18835,
        shared_secret: bytes = DEFAULT_CONTROL_SECRET,
    ):
        self.aks = aks
        self.host = host
        self.port = port
        self.shared_secret = shared_secret

        self._server_sock: Optional[socket.socket] = None
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

        self._installed_keys: set = set()
        self._highest_control_seq: int = 0
        self.total_proposals_received: int = 0
        self.total_keys_installed: int = 0
        self.total_auth_failures: int = 0
        self.total_replays_rejected: int = 0

    def start(self):
        """Bind TCP socket and start listening in background thread."""
        self._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_sock.bind((self.host, self.port))
        self._server_sock.listen(10)
        self._server_sock.settimeout(0.5)

        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._listen_loop,
            name="KeyDistServerThread",
            daemon=True,
        )
        self._thread.start()
        logger.info("[KeyDistServer] Listening on %s:%d", self.host, self.port)

    def stop(self):
        """Stop server thread and close socket."""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        if self._server_sock:
            try:
                self._server_sock.close()
            except Exception:
                pass
        logger.info("[KeyDistServer] Server stopped")

    def _listen_loop(self):
        while not self._stop_event.is_set():
            try:
                client_sock, client_addr = self._server_sock.accept()
                threading.Thread(
                    target=self._handle_client,
                    args=(client_sock, client_addr),
                    daemon=True,
                ).start()
            except socket.timeout:
                continue
            except Exception as e:
                if not self._stop_event.is_set():
                    logger.error("[KeyDistServer] Accept error: %s", e)
                break

    def _handle_client(self, client_sock: socket.socket, client_addr: Tuple[str, int]):
        with client_sock:
            try:
                data = self._recv_framed_message(client_sock)
                if not data:
                    return

                self.total_proposals_received += 1
                response = self._process_request(data)
                self._send_framed_message(client_sock, response)
            except Exception as exc:
                logger.error("[KeyDistServer] Error handling client %s: %s", client_addr, exc)

    def _process_request(self, raw_bytes: bytes) -> bytes:
        """Decrypt, verify HMAC/GCM, install key in AKS, and construct ACK."""
        try:
            # Framing: [12-byte Nonce][16-byte Tag][Ciphertext]
            if len(raw_bytes) < 28:
                self.total_auth_failures += 1
                return self._make_error_response("MALFORMED_FRAME")

            nonce = raw_bytes[:12]
            tag = raw_bytes[12:28]
            ciphertext = raw_bytes[28:]

            # Decrypt with control-plane AES-GCM
            aesgcm = AESGCM(self.shared_secret)
            # Associated data binds action type
            aad = b"QRES-KEY-PROPOSAL-V1"
            plaintext = aesgcm.decrypt(nonce, ciphertext + tag, aad)

            msg = json.loads(plaintext.decode("utf-8"))
            action = msg.get("action")

            if action == "KEY_PROPOSE":
                control_seq = msg.get("control_seq", 0)
                if control_seq > 0:
                    if control_seq <= self._highest_control_seq:
                        self.total_replays_rejected += 1
                        logger.warning("[KeyDistServer] REPLAY DETECTED! control_seq %d <= highest %d",
                                       control_seq, self._highest_control_seq)
                        return self._make_error_response("REPLAY_REJECTED")
                    self._highest_control_seq = control_seq

                epoch = msg["epoch"]
                key_id = msg["key_id"]

                if (epoch, key_id) in self._installed_keys:
                    logger.warning("[KeyDistServer] Duplicate key proposal rejected: epoch=%d, id=%s", epoch, key_id)
                    return self._make_error_response("DUPLICATE_KEY_REJECTED")

                key_hex = msg["key_hex"]
                key_bytes = bytes.fromhex(key_hex)
                ttl = msg.get("ttl_seconds", 3600.0)
                sec_mode = msg.get("sec_mode", "QUANTUM_SECURE")

                # Install into Associative Key Store
                success = self.aks.register_key(
                    epoch=epoch,
                    key_id=key_id,
                    key_bytes=key_bytes,
                    ttl_seconds=ttl,
                    sec_mode=sec_mode,
                )

                if success:
                    self._installed_keys.add((epoch, key_id))
                    self.total_keys_installed += 1
                    logger.debug("[KeyDistServer] Installed key: epoch=%d, id=%s", epoch, key_id)
                    return self._make_ack_response(epoch, key_id, "INSTALLED", control_seq=control_seq)
                else:
                    return self._make_error_response("AKS_REJECTED")

            elif action == "HEARTBEAT":
                return self._make_ack_response(0, "HEARTBEAT", "PONG")

            else:
                return self._make_error_response("UNKNOWN_ACTION")

        except Exception as e:
            self.total_auth_failures += 1
            logger.warning("[KeyDistServer] Decryption or tag failure: %s", e)
            return self._make_error_response("AUTH_FAILED")

    def _make_ack_response(self, epoch: int, key_id: str, status: str, control_seq: int = 0) -> bytes:
        ack_data = {
            "action": "KEY_ACK",
            "epoch": epoch,
            "key_id": key_id,
            "status": status,
            "control_seq": control_seq,
            "timestamp": time.time(),
        }
        return self._encrypt_response(ack_data)

    def _make_error_response(self, error_msg: str) -> bytes:
        err_data = {
            "action": "ERROR",
            "error": error_msg,
            "timestamp": time.time(),
        }
        return self._encrypt_response(err_data)

    def _encrypt_response(self, payload_dict: dict) -> bytes:
        nonce = secrets.token_bytes(12)
        pt = json.dumps(payload_dict).encode("utf-8")
        aesgcm = AESGCM(self.shared_secret)
        ct_and_tag = aesgcm.encrypt(nonce, pt, b"QRES-KEY-RESPONSE-V1")
        # Format: [12-byte Nonce][16-byte Tag][Ciphertext]
        tag = ct_and_tag[-16:]
        ct = ct_and_tag[:-16]
        return nonce + tag + ct

    @staticmethod
    def _recv_framed_message(sock: socket.socket) -> Optional[bytes]:
        # 4-byte big-endian length prefix
        len_prefix = sock.recv(4)
        if not len_prefix or len(len_prefix) < 4:
            return None
        length = int.from_bytes(len_prefix, byteorder="big")
        received = b""
        while len(received) < length:
            chunk = sock.recv(min(4096, length - len(received)))
            if not chunk:
                break
            received += chunk
        return received

    @staticmethod
    def _send_framed_message(sock: socket.socket, data: bytes):
        length_prefix = len(data).to_bytes(4, byteorder="big")
        sock.sendall(length_prefix + data)


class AuthenticatedKeyDistributionClient:
    """
    Client-side key distribution agent running on the IoT Edge Node (Alice).
    Submits newly distilled QKD keys to Bob over the authenticated control channel
    and waits for Bob's signed KEY_ACK before releasing keys to the active reservoir.
    """

    def __init__(
        self,
        server_host: str = "127.0.0.1",
        server_port: int = 18835,
        shared_secret: bytes = DEFAULT_CONTROL_SECRET,
        timeout_seconds: float = 3.0,
        max_retries: int = 3,
    ):
        self.server_host = server_host
        self.server_port = server_port
        self.shared_secret = shared_secret
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._control_seq = 0

    def distribute_key(self, record: KeyRecord) -> bool:
        """
        Transmit key proposal to Bob and wait for authenticated KEY_ACK.
        Returns True if Bob acknowledged installation; False on timeout or rejection.
        """
        self._control_seq += 1
        current_seq = self._control_seq
        payload = {
            "action": "KEY_PROPOSE",
            "control_seq": current_seq,
            "epoch": record.epoch,
            "key_id": record.key_id,
            "key_hex": record.key_bytes.hex(),
            "ttl_seconds": record.expiry_timestamp - record.generation_timestamp,
            "sec_mode": "QUANTUM_SECURE",
            "timestamp": time.time(),
        }

        # Encrypt with control-plane AES-GCM
        nonce = secrets.token_bytes(12)
        pt = json.dumps(payload).encode("utf-8")
        aesgcm = AESGCM(self.shared_secret)
        ct_and_tag = aesgcm.encrypt(nonce, pt, b"QRES-KEY-PROPOSAL-V1")
        tag = ct_and_tag[-16:]
        ct = ct_and_tag[:-16]
        framed_data = nonce + tag + ct

        for attempt in range(1, self.max_retries + 1):
            try:
                with socket.create_connection((self.server_host, self.server_port), timeout=self.timeout_seconds) as s:
                    # Send 4-byte length prefix + payload
                    s.sendall(len(framed_data).to_bytes(4, byteorder="big") + framed_data)

                    # Read 4-byte response length
                    len_prefix = s.recv(4)
                    if not len_prefix or len(len_prefix) < 4:
                        continue
                    resp_len = int.from_bytes(len_prefix, byteorder="big")
                    resp_bytes = b""
                    while len(resp_bytes) < resp_len:
                        chunk = s.recv(min(4096, resp_len - len(resp_bytes)))
                        if not chunk:
                            break
                        resp_bytes += chunk

                    # Decrypt response
                    if len(resp_bytes) < 28:
                        continue
                    r_nonce = resp_bytes[:12]
                    r_tag = resp_bytes[12:28]
                    r_ct = resp_bytes[28:]
                    r_pt = aesgcm.decrypt(r_nonce, r_ct + r_tag, b"QRES-KEY-RESPONSE-V1")
                    ack_msg = json.loads(r_pt.decode("utf-8"))

                    if (ack_msg.get("action") == "KEY_ACK" and
                        ack_msg.get("epoch") == record.epoch and
                        ack_msg.get("control_seq", current_seq) == current_seq):
                        logger.debug("[KeyDistClient] Received valid ACK from Bob for epoch=%d, key_id=%s",
                                     record.epoch, record.key_id)
                        return True
                    else:
                        logger.warning("[KeyDistClient] Invalid ACK response: %s", ack_msg)

            except Exception as e:
                logger.debug("[KeyDistClient] Attempt %d failed to distribute key: %s", attempt, e)
                time.sleep(0.05 * attempt)

        logger.error("[KeyDistClient] Failed to deliver key epoch=%d to server after %d attempts",
                     record.epoch, self.max_retries)
        return False
