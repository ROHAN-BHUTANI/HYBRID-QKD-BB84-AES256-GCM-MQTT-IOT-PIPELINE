# Security and Threat Model

## 1. Adversary Model & Attack Surface

The Q-Res architecture adopts a unified threat model combining:
1. **Dolev-Yao Classical Adversary:** Controls the untrusted classical communication network (MQTT public channel and IP transport). The adversary can eavesdrop, intercept, modify, replay, reorder, delay, or inject arbitrary packets on the MQTT wire.
2. **Quantum Channel Eavesdropper (Eve):** Capable of intercepting, measuring, and resending optical quantum states transmitted across the simulated quantum channel during BB84 key generation.
3. **Endpoint Assumptions:** IoT sensor nodes and Cloud Receiver instances are considered trusted endpoints (no physical silicon tampering or memory-dump exploits in scope).

---

## 2. Security Boundaries & Enforced Safeguards

```
+-------------------+                               +--------------------+
|   IoT SENSOR      |                               |   CLOUD RECEIVER   |
| (Trusted Endpoint)|                               | (Trusted Endpoint) |
+---------+---------+                               +---------+----------+
          |                                                   |
          | <======== Simulated Quantum Channel (BB84) =====> |
          |           [Eavesdropping Detection: QBER > 11%]   |
          |                                                   |
          | <======== Classical Control Plane (Rekeying) ===> |
          |           [Mutual Authentication: HMAC-SHA256]    |
          |           [Replay Prevention: Timestamp + Nonce]  |
          |                                                   |
          | <======== Classical Data Plane (MQTT Broker) ===> |
          |           [AES-256-GCM + Nonce Uniqueness]        |
          |           [Full AAD Binding (key_id, seq_no, ts)] |
          v                                                   v
```

### 2.1 Quantum Channel Safeguards
- **QBER Threshold Abort:** During public sifting, Alice and Bob sample a random subset of sifted bits ($m \approx 192$ bits from $N \ge 1536$ qubits). If error rate $e_{\text{est}} \ge 11\%$, the session is immediately aborted. No key material is installed.
- **Privacy Amplification:** Reconciled bitstrings are compressed via Toeplitz matrix hashing down to $256$ bits, reducing Eve's mutual information to exponentially negligible levels ($I(E; K) < 2^{-s}$).

### 2.2 Classical Data Plane Safeguards
- **AES-256-GCM Authenticated Encryption:** Ensures confidentiality and integrity for telemetry payloads.
- **Strict Nonce Uniqueness:** Every frame generates a cryptographically random 96-bit (12-byte) initialization vector using `os.urandom(12)`.
- **Additional Authenticated Data (AAD) Binding:** Every frame explicitly binds:
  $$\text{AAD} = \text{key\_id} \,\|\, \text{epoch\_id} \,\|\, \text{seq\_no} \,\|\, \text{telemetry\_ts} \,\|\, \text{fallback\_flag}$$
  Tampering with headers, sequence numbers, or timestamps causes authentication tag verification to fail immediately.
- **Anti-Replay Protection:** The receiver maintains a monotonic sequence window per epoch. Replayed or backward sequence numbers are discarded prior to payload processing.

---

## 3. Cryptographic Realities & Fallback Distinctions

A critical requirement of scientific honesty is clarifying what cryptographic security guarantees actually exist under different operational states:

### 3.1 Information-Theoretically Secure Mode (Normal Q-Res Operation)
- **Source of Keys:** Continuous background BB84 + Cascade + Toeplitz hashing.
- **Security Guarantee:** Secret keys derived from the quantum channel provide information-theoretic forward secrecy up to the symmetric cipher bound (AES-256 provides $2^{256}$ brute-force resistance against classical adversaries, and $2^{128}$ against Grover's quantum search algorithm).
- **Condition:** Reservoir level $R(t) > 0$.

### 3.2 Computational Fallback Mode (IBDM / HKDF-Expand)
- **Activation:** Occurs ONLY under the `AVAILABILITY_ORIENTED` policy when the reservoir is completely exhausted ($R(t) = 0$), the quantum channel is jammed or undergoing high loss, and packet deadlines would otherwise be missed.
- **Mechanism:** Derived via HKDF-Expand from a pre-shared root key ($K_{\text{root}}$) using current epoch and sequence counters:
  $$K_{\text{derived}} = \text{HKDF-Expand}(K_{\text{root}}, \text{info}=\text{epoch\_id} \,\|\, \text{seq\_no}, \text{length}=32)$$
- **SECURITY REALITY:**
  - **Zero Information-Theoretic Security:** Key material derived from HKDF-Expand is purely computational.
  - **Zero Quantum Forward Secrecy:** If $K_{\text{root}}$ is ever compromised by a future quantum or cryptanalytic adversary, all historical fallback traffic is vulnerable.
  - **Explicit Labeling:** Packets encrypted with derived keys MUST have `fallback_flag = True` bound into the AAD.

### 3.3 Strict Quantum Policy Mode (`STRICT_QUANTUM`)
- **Activation:** Selected when applications demand uncompromised post-quantum forward secrecy.
- **Behavior:** Classical derivation (IBDM) is **STRICTLY FORBIDDEN**.
- **Outcome under Starvation:** When $R(t) = 0$, telemetry transmission is delayed up to $D_{\text{max}}$. If fresh quantum keys are not replenished before $D_{\text{max}}$, packets are dropped.
- **Verification:** Unit test `test_strict_quantum_policy_rejects_classical_degradation` verifies that attempting to derive classical keys under `STRICT_QUANTUM` raises an explicit exception.
