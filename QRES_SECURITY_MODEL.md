# Q-Res Formal Cryptographic Security Model & Threat Analysis

**Document:** Security Model, Threat Vectors, and Limitations Specification  
**Standard Compliance:** NIST SP 800-38D (AES-GCM), RFC 5869 (HKDF), RFC 4303 (Sliding Window Anti-Replay)  
**Status:** Defensible Applied Security Audit  

---

## 1. Adversarial Threat Model

The security model assumes two distinct communication channels between Alice (IoT Edge Sensor) and Bob (Cloud Ingestion Receiver):

```
+-----------------------------------------------------------------------------------------+
|                                  THREAT MODEL TOPOLOGY                                  |
|                                                                                         |
|       [ Alice: IoT Node ]                                     [ Bob: Cloud Node ]       |
|                |                                                       |                |
|                |========= Quantum Optical Fiber Channel ===============|                |
|                |   Adversary: Active Eve (Intercept-Resend / Noise)    |                |
|                |   Capability: Measure, prepare, intercept qubits      |                |
|                |                                                       |                |
|                |--------- Classical Control Channel (TCP 18835) -------|                |
|                |   Adversary: Dolev-Yao Active Network Eavesdropper    |                |
|                |   Capability: Sniff, replay, inject, modify packets   |                |
|                |                                                       |                |
|                |~~~~~~~~~ Classical Data Channel (MQTT Broker) ~~~~~~~~|                |
|                    Adversary: Untrusted Public Broker / Man-in-the-Middle               |
|                    Capability: Reorder, duplicate, delay, tamper                        |
+-----------------------------------------------------------------------------------------+
```

### Trust Assumptions:
1. **Alice and Bob Endpoints:** Alice's IoT hardware root of trust and Bob's secure cloud container are untampered and free of hardware side-channel leakage.
2. **Authenticated Pre-Shared Bootstrap:** Alice and Bob share an initial 256-bit bootstrap secret for out-of-band TCP socket control-plane authentication.
3. **QKD Physics Assumptions:** Quantum key distribution relies on the validity of quantum mechanics (no-cloning theorem) and accurate parameter estimation ($e \le 5.0\%$).
4. **Untrusted MQTT Broker:** The MQTT broker (Eclipse Mosquitto / Cloud Bridge) is completely untrusted. It may inspect payloads, reorder packets, delay delivery, or attempt replay attacks.

---

## 2. Explicit Operational Security States

The system operates strictly within three unambiguous security states:

```mermaid
stateDiagram-v2
    [*] --> NORMAL_QUANTUM: Valid QKD Key Available
    NORMAL_QUANTUM --> DEGRADED_CLASSICAL: Reservoir Empty (K=0) & Valid Root Exists
    DEGRADED_CLASSICAL --> NORMAL_QUANTUM: Background QKD Replenishes Keys (K > 0)
    DEGRADED_CLASSICAL --> UNAVAILABLE: Root Key TTL Expired or Revoked
    NORMAL_QUANTUM --> UNAVAILABLE: Root Expired & K=0
    UNAVAILABLE --> NORMAL_QUANTUM: Fresh QKD Established
    UNAVAILABLE --> [*]
```

### State Definitions & Permitted Behaviors:

1. `NORMAL_QUANTUM`:
   * **Key Material:** Fresh 256-bit symmetric key derived via BB84 + Cascade Error Correction + Toeplitz Matrix Universal Hashing.
   * **Security Level:** Maximum attainable security. Payload cipher key is refreshed with genuine physical quantum entropy every $M$ frames ($M \le 50$).
   * **Labeling:** Explicitly tagged `sec_mode = "NORMAL_QUANTUM"`, bound in AES-GCM AAD.

2. `DEGRADED_CLASSICAL`:
   * **Key Material:** Ephemeral session key derived via RFC 5869 HKDF-Expand from the last authenticated quantum root key:
     $$K_{\text{deg}} = \text{HKDF-Expand}\big(\text{PRK}, \text{Info}=\texttt{"QRES-IBDM-V2|..."} \,||\, \texttt{0x01}\big)[:32]$$
   * **Security Level:** **Classical Computational Security Only.** Protects against passive eavesdropping and active tampering under standard AES-256-GCM and HMAC-SHA256 hardness assumptions.
   * **Limitation:** Generates **zero fresh entropy**. Does not provide information-theoretic forward secrecy if $K_{\text{root}}$ is compromised.
   * **Labeling:** Explicitly tagged `sec_mode = "DEGRADED_CLASSICAL"`, bound in AES-GCM AAD.

3. `UNAVAILABLE`:
   * **Condition:** $K(t) = 0$ AND the last quantum root has expired by TTL ($\text{now} \ge t_{\text{gen}} + \text{TTL}$) or has been revoked.
   * **Security Level:** Transmission is **strictly halted / suspended**. Telemetry is rejected at admission.
   * **Inviolable Invariant:** The system **NEVER** silently falls back to plaintext or unauthenticated transmission.

---

## 3. Comprehensive Attack Analysis Matrix

| Threat Vector | Attack Mechanism | Implemented Defense Mechanism | Formal Security Guarantee |
| :--- | :--- | :--- | :--- |
| **Ciphertext Bit-Flipping** | Adversary alters 1 or more bits of the AES-GCM ciphertext in transit over MQTT. | AES-256-GCM Galois/Counter Mode authenticated decryption. | Decryption fails with `cryptography.exceptions.InvalidTag`. Forgery probability $P \le 2^{-128}$. |
| **Routing Metadata Tampering** | Adversary changes `sec_mode` from `NORMAL_QUANTUM` to `DEGRADED_CLASSICAL` in the outer JSON envelope. | Length-prefixed Canonical AAD: `CryptoUtils.build_canonical_aad()`. | Metadata is cryptographically bound to the GHASH tag. Any modified field causes tag mismatch and packet drop. |
| **Data-Plane Replay Attack** | Adversary records a valid encrypted telemetry frame and replays it over MQTT. | RFC 4303 64-packet Sliding Window Anti-Replay Filter (`SlidingWindowAntiReplay`). | Replayed sequence numbers are detected in $O(1)$ and dropped with `REPLAY_ATTACK` security alert. |
| **Control-Plane TCP Replay** | Adversary replays a recorded encrypted key proposal frame across port 18835. | Monotonic control sequence counter (`control_seq`) and AKS duplicate rejection. | Frames with $\text{seq} \le \text{highest\_seen}$ or duplicate $(epoch, key\_id)$ are rejected with `REPLAY_REJECTED`. |
| **Trial-Decryption Timing Side-Channel** | Adversary observes receiver decryption latency to infer candidate key indices. | Associative Key Store (AKS) composite hash table indexing: $(epoch, key\_id) \to key$. | Key lookup is deterministic $O(1)$. Exactly 1 AES-GCM verification is executed per packet. Zero candidate trials. |
| **Nonce Collision Attack** | Adversary collects ciphertexts seeking repeated $(K, \text{Nonce})$ pairs to recover plaintext XOR. | NIST SP 800-38D Section 8.2.2 RBG random 96-bit nonces with invocation bound $M \le 50$. | Probability of duplicate nonce under a single key is $P \le \frac{50^2}{2 \cdot 2^{96}} \approx 1.57 \times 10^{-26}$. |
| **State Reset / Sequence Rollback** | Adversary reboots or crashes the IoT device to force sequence counter to 0. | Non-volatile state persistence (`.qres_state_{device_id}.json`) with atomic replace. | Restores previous monotonic sequence counter upon process restart, preventing replay filter desynchronization. |

---

## 4. Unvarnished Limitations & Disclosures

1. **Computational Security Boundary of IBDM:**  
   During reservoir starvation, IBDM guarantees operational continuity, but the cryptographic strength reduces to classical 256-bit computational security. If an adversary compromises the physical memory of Alice or Bob to extract $K_{\text{root}}$, all degraded keys derived from that root are exposed.
2. **Symmetric Bootstrap Assumption:**  
   Control-plane authentication on TCP port 18835 relies on a shared symmetric key rather than asymmetric PKI / mutual TLS certificates.
3. **Simulation Boundary:**  
   QKD generation is executed on Qiskit Aer OpenMP circuit simulation with calibrated depolarizing noise and eavesdropping channels. Physical optical components (lasers, single-photon avalanche diodes, beam splitters) are not present.
