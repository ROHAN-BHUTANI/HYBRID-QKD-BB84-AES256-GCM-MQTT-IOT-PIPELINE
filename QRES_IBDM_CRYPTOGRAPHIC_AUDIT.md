# Q-Res In-Band Degraded Mode (IBDM) Cryptographic Audit

**Auditor:** Independent Cryptographic Systems Reviewer and Experimental Auditor  
**Date:** 2026-11-23  
**Target Modules:** [`iot_client/sensor_qres.py`](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/iot_client/sensor_qres.py), [`cloud_receiver/aks.py`](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/cloud_receiver/aks.py), [`cloud_receiver/rec_qres.py`](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/cloud_receiver/rec_qres.py)  

---

## 1. IBDM Cryptographic Specification

In-Band Degraded Mode (IBDM) activates when the quantum key reservoir is empty ($B(t) = 0$). Instead of blocking the telemetry publishing loop, the system derives classical session keys using an HMAC-based Key Derivation Function (RFC 5869 HKDF construction):

$$\text{PRK} = \text{HMAC-SHA256}\big(\text{Salt}=\texttt{"QRES-IBDM-SALT-V1"}, \text{IKM}=K_{\text{root}}\big)$$
$$K_{\text{deg}} = \text{HMAC-SHA256}\big(\text{PRK}, \text{Info}=\texttt{"QRES-DEGRADED-EPOCH-"}\,||\,\text{epoch}\,||\,\texttt{"-TAG-"}\,||\,\text{tag} \,||\, \texttt{0x01}\big)[:32]$$

---

## 2. Cryptographic Audit Matrix

| Audit Question | Code Implementation | Rating | Cryptographic Finding |
| :--- | :--- | :---: | :--- |
| **Can the same root derive multiple degraded keys?** | `iot_client/sensor_qres.py:145-155` | **PASS (Verified Property)** | **YES.** During sustained QKD starvation, Alice and Bob retain the identical $K_{\text{root}}$. For each new degraded session, Alice increments `_degraded_epoch_counter` and generates a fresh diversification tag (`DEGR-XXXX`). Each derived key $K_{\text{deg}}$ is distinct due to the diversification parameter in `Info`, but all derive from the exact same master root key. |
| **Can sequence numbers roll back after restart?** | `iot_client/sensor_qres.py:48-72` | **FAIL** | **YES (Vulnerability).** Sensor state is strictly in-memory (`self.seq_num = initial_seq`, `self._degraded_epoch_counter = 900000`). If the IoT publisher crashes or power-cycles, `seq_num` resets to 0 and `_degraded_epoch_counter` resets to 900000. If the cloud receiver continues running, the sliding-window anti-replay filter drops new packets as stale. If both restart, nonces and degraded epochs will repeat under the same root key! |
| **Are roots expired or revoked?** | `cloud_receiver/aks.py:47-49, 134-140` | **PARTIAL** | `AssociativeKeyStore` tracks `_revoked_keys: Set[Tuple[int, str]]` and prunes expired keys during `lookup_key()`. However, `_last_quantum_root` is stored as a raw in-memory `bytes` variable (`self._last_quantum_root = bytes(key_bytes)`). Even if the original quantum root key record expires by TTL, the raw bytes persist in `_last_quantum_root` indefinitely to serve as the IBDM fallback, unless explicitly overwritten by a new quantum key. |
| **Does root compromise expose derived keys?** | HKDF forward-derivation structure | **FAIL (Forward Secrecy Limitation)** | **YES.** IBDM uses symmetric HKDF forward expansion without an asymmetric Diffie-Hellman ratchet (unlike the Signal Double Ratchet). If an attacker extracts $K_{\text{root}}$ from device memory, they can compute $\text{PRK}$ and derive **all** past and future degraded keys derived from that root. IBDM does **NOT** provide backward or forward secrecy against root compromise. |
| **Are degraded-mode keys distinguishable from fresh QKD keys?** | Envelope `sec_mode` header | **PASS** | Transport envelopes explicitly label `sec_mode`: `"NORMAL_QUANTUM"` vs `"DEGRADED_CLASSICAL"`. The receiver parses this field and logs security alerts (`DEGRADED_MODE_TELEMETRY`) into SQLite. |
| **Are security-mode transitions authenticated?** | Envelope headers vs AES-GCM AAD | **FAIL (Security Vulnerability)** | **NO.** In `sensor_qres.py` line 187, `CryptoUtils.encrypt_payload(self._active_key, reading_dict)` is invoked without passing `associated_data`. Header fields (`sec_mode`, `epoch`, `key_id`, `root_epoch`, `root_key_id`) are packed into the outer JSON envelope as unauthenticated plaintext. An adversary can modify `sec_mode` in transit. |
| **Are downgrade attacks possible?** | Outer header tampering | **PARTIAL** | While an attacker cannot forge valid ciphertext under a quantum key without possessing the key, an attacker can alter `sec_mode = "DEGRADED_CLASSICAL"` on a quantum packet. The receiver will attempt HKDF derivation, resulting in an AES-GCM tag verification failure (`InvalidTag`), converting a silent alteration into an unrecoverable packet drop (denial-of-service). |
| **Does receiver enforce key and epoch expiry?** | `cloud_receiver/aks.py:134-140` | **PASS** | In `lookup_key()`, if `now >= entry["expiry"]`, the entry is deleted from the store, `failed_lookups` increments, and `None` is returned immediately. |

---

## 3. The Entropy Generation Question: Definitive Cryptographic Finding

### Critical Research Finding:
> **THE IMPLEMENTATION CANNOT CLAIM FRESH ENTROPY DURING QKD STARVATION.**

* **Mathematical Reason:** HKDF is a deterministic pseudo-random function (PRF). It expands and diversifies existing secret entropy ($K_{\text{root}}$); it produces zero new physical or computational entropy.
* **Information-Theoretic Security Boundary:** While the primary QKD mode refreshes keys with physical quantum entropy (under BB84 assumptions), IBDM operates strictly within classical computational security (under HMAC-SHA256 pseudorandomness and AES-GCM CPA/CCA security).
* **Publication Boundary:** Authors must explicitly disclose that during reservoir starvation, **the quantum secrecy guarantee is suspended**, and the system falls back to standard symmetric key derivation. Any claim that Q-Res "maintains quantum security during starvation" is cryptographically false and will lead to immediate paper rejection.
