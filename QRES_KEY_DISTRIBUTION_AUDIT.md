# Q-Res Key Distribution Protocol Security Audit

**Auditor:** Independent Cryptographic Systems Reviewer and Experimental Auditor  
**Date:** 2026-11-23  
**Target Module:** [`qkd/key_distribution.py`](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/qkd/key_distribution.py)  
**Evaluated Components:** `AuthenticatedKeyDistributionServer`, `AuthenticatedKeyDistributionClient`  

---

## 1. Protocol Architecture Overview

The key-distribution module implements an out-of-band control channel over TCP to transfer distilled quantum key records from Alice (IoT edge node / QKD post-processor) to Bob (Cloud ingestion / Associative Key Store). It replaces the legacy in-process Python callback with explicit network socket communication.

Each key distribution transaction follows a synchronous Request-Response pattern over a transient TCP connection:
$$\text{Alice} \xrightarrow{\quad \text{Framed Encrypted } \texttt{KEY\_PROPOSE} \quad} \text{Bob}$$
$$\text{Alice} \xleftarrow{\quad \text{Framed Encrypted } \texttt{KEY\_ACK} \quad} \text{Bob}$$

---

## 2. Item-by-Item Security Audit Matrix

| Security / Systems Property | Implementation Mechanism | Verdict | Detailed Findings |
| :--- | :--- | :---: | :--- |
| **Bootstrap Key Provisioning** | Static symmetric secret (`DEFAULT_CONTROL_SECRET`) | **PARTIAL** | Key distribution relies on a pre-shared 256-bit symmetric key (`b"QRES-CONTROL-PLANE-AUTHENTICATION-SECRET-V1-256BITS!"[:32]`). While configurable via `__init__(shared_secret=...)`, the default fallback is hardcoded in source code. It lacks an automated key agreement ceremony or asymmetric certificate chain (e.g., TLS / X.509). |
| **Client Authentication** | Symmetric AEAD Tag Verification (AES-256-GCM) | **PASS** | Bob decrypts proposals using `AESGCM(self.shared_secret)` with associated data `b"QRES-KEY-PROPOSAL-V1"`. Any unauthorized client lacking the exact symmetric secret fails authentication (`total_auth_failures` increments; `AUTH_FAILED` error returned). |
| **AES-GCM Nonce Uniqueness** | CSPRNG 96-bit random nonce (`secrets.token_bytes(12)`) | **PASS** | Every request and response generates a fresh 12-byte nonce via `secrets.token_bytes(12)`. Per NIST SP 800-38D Section 8.2.2, random 96-bit nonces are collision-resistant for up to $2^{32}$ transactions under the same key ($P < 10^{-20}$ for operational key distribution volumes). |
| **Message Framing** | 4-byte big-endian length prefix + `[Nonce: 12B][Tag: 16B][Ciphertext]` | **PASS** | Explicit length framing prevents TCP stream fragmentation vulnerabilities. Big-endian `int.from_bytes(len_prefix, "big")` properly parses complete chunks up to `resp_len`. |
| **Authentication of Acknowledgements** | AEAD Encrypted ACK with distinct AAD | **PASS** | Bob encrypts `KEY_ACK` payloads using AES-256-GCM bound to AAD `b"QRES-KEY-RESPONSE-V1"`. Alice decrypts and validates the tag before releasing the key into her reservoir, preventing spoofed installation confirmations. |
| **Duplicate Key Installation** | Server memory tracking vs AKS overwrite | **PARTIAL** | The server maintains `self._installed_keys: set = set()`, but passes proposals directly to `self.aks.register_key(...)`. In `cloud_receiver/aks.py`, `register_key` overwrites existing entries for `(epoch, key_id)` rather than rejecting duplicates (unless previously revoked). Alice's `QuantumKeyReservoir` strictly rejects duplicate `key_id`, creating an asymmetry in duplicate handling between Alice and Bob. |
| **Lost Acknowledgement Handling** | Client-side retry loop with backoff | **PASS** | `AuthenticatedKeyDistributionClient.distribute_key()` implements a 3-attempt retry loop with exponential sleep (`0.05 * attempt`). If an ACK is lost, Alice retransmits. If all retries fail, Alice returns `False`, and the key is safely withheld from active consumption. |
| **Replay Protection** | Timestamp check vs. Sequence window | **FAIL** | **Vulnerability Identified:** The decrypted JSON payload contains `"timestamp": time.time()`, but the server executes NO sliding window, nonce cache, or monotonic counter check on control-plane frames. An eavesdropper who captures an encrypted TCP frame can replay it across a newly opened TCP connection, causing Bob to re-register an older key without triggering an auth failure. |
| **Connection Interruption Handling** | Socket timeout (`socket.settimeout(0.5)`) | **PASS** | Both server and client set explicit socket timeouts (`timeout_seconds = 3.0` on client, `0.5` on server accept loop). Socket failures do not cause unhandled process hangs. |
| **Recovery After Reconnection** | Ephemeral per-transaction connection | **PASS** | Each key proposal creates a fresh connection via `with socket.create_connection(...)`. Intermittent broker or network resets do not leave persistent half-open TCP connections. |
| **Network Deployment Scope** | Loopback binding (`127.0.0.1`) | **PARTIAL** | The architecture uses genuine OS-level TCP network sockets (`AF_INET, SOCK_STREAM`), successfully eliminating in-memory Python callbacks. However, default configurations and all integration tests run on `127.0.0.1`. It is an **in-host networked architecture**, not yet an empirically validated multi-host physical LAN/WAN deployment. |

---

## 3. Distributed Key Management vs. Local TCP Communication Verdict

### Verdict: **Encrypted Local TCP Control-Plane Prototype (PARTIAL)**

The implementation genuinely satisfies the requirement of **process independence**:
- Alice and Bob execute as separate processes.
- Memory is strictly unshared; zero object pointers or Python callbacks bridge the processes.
- All key material is encrypted in transit using authenticated AES-256-GCM.

However, calling this a "complete distributed key management system" in a journal submission would be an overclaim:
1. **No Mutual Public-Key Identity (mTLS):** Authentication relies on a single pre-shared symmetric key, which provides node authentication only if strictly two parties hold the key.
2. **Missing Anti-Replay on Control Channel:** Unlike the telemetry data path (which has RFC 4303 sliding window protection), the TCP key distribution path lacks sequence-based anti-replay verification.
3. **Localhost Testing Boundary:** All evaluation occurs on `127.0.0.1`. Network jitter, packet loss, and WAN routing delays are not evaluated.

**Publication Guidance:** Characterize this accurately as an *"authenticated socket-based out-of-band key distribution protocol"* and explicitly note the transition from local socket evaluation to multi-node mTLS in future work.
