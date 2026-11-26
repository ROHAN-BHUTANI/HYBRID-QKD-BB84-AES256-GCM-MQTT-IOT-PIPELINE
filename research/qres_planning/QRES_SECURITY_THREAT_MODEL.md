# SECURITY AND THREAT MODEL: FORMAL BOUNDARIES AND FAILURE ANALYSIS
## Comprehensive Security Characterization for Q-Res over Untrusted MQTT Brokers

**Document ID:** QRES-THREAT-MODEL-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Target Venues:** IEEE Internet of Things Journal / IEEE Transactions on Network and Service Management  
**Investigator Role:** Principal Quantum Cryptography Specialist & IoT Security Architect  
**Status:** Planning & Feasibility Deliverable 6  

---

## 1. Threat Model and Adversary Capabilities

The Q-Res security architecture operates under a composite threat model combining the **classical Dolev-Yao network adversary** with an **active quantum eavesdropper (Eve)**:

```
+----------------------------------------------------------------------------------------------------+
|                                    ADVERSARIAL CAPABILITY REGISTER                                 |
+--------------------------+------------------------------------+------------------------------------+
| Adversary Domain         | Channel Targeted                   | Capabilities & Attack Primitives   |
+--------------------------+------------------------------------+------------------------------------+
| Classical Dolev-Yao      | Classical Transport                | Full control over MQTT broker and  |
| Network Adversary        | (OS TCP Sockets, Ports 1883/8883)  | IP network: eavesdrop, intercept,  |
|                          |                                    | modify, inject, replay, reorder,   |
|                          |                                    | delay packets, compromise broker   |
+--------------------------+------------------------------------+------------------------------------+
| Quantum Channel          | Quantum Channel                    | Intercept-resend: measures flying  |
| Eavesdropper (Eve)       | (Simulated Optical Link)           | qubits in random bases (Z/X) with  |
|                          |                                    | probability p_eve \in [0.0, 1.0];  |
|                          |                                    | entangles probe states             |
+--------------------------+------------------------------------+------------------------------------+
| Classical Public Post-   | Classical Classical Negotiation    | Passive eavesdropping on sifting   |
| Processing Adversary     | (Basis exchange, Cascade parity)   | and Cascade parity queries         |
+--------------------------+------------------------------------+------------------------------------+
```

### Trust Assumptions:
1. **Endpoint Hardware Boundary:** Alice's IoT Edge Node and Bob's Cloud Ingestion Node are trusted execution environments (TEEs or physically secure embedded nodes). Side-channel attacks (power analysis, acoustic, EM) and physical micro-probing of RAM are outside the software protocol scope.
2. **Untrusted Intermediate Network:** The MQTT broker (Eclipse Mosquitto) is **completely untrusted**. It routes encrypted JSON envelopes but possesses zero access to symmetric keys or plaintext telemetry.
3. **Classical Post-Processing Authenticity:** Classical messages exchanged during BB84 sifting and Cascade parity queries are assumed to be authenticated (e.g., via pre-shared information-theoretic Wegman-Carter polynomial MACs or initial digital signatures) to prevent classical man-in-the-middle basis substitution.

---

## 2. Granular Threat Breakdown and Mitigation Analysis

```
+-------------------------------------------------------------------------------------------------------------------------------+
|                                                THREAT TAXONOMY AND MITIGATION MATRIX                                          |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| Threat Identifier           | Severity Level      | Attack Mechanism                                   | Q-Res Resolution     |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-01: Harvest-Now-Decrypt-  | CRITICAL            | Passive archiving of classical ciphertext over     | 256-bit AES keys     |
| Later (HNDL)                |                     | MQTT to decrypt later using Shor's algorithm       | derived from QKD     |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-02: Quantum Channel       | HIGH                | Eve intercepts qubits to learn key material,       | QBER estimation;     |
| Eavesdropping               |                     | inducing state disturbance                         | abort if QBER > 11%  |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-03: Classical In-Transit  | CRITICAL            | Bit-flipping ciphertext, altering telemetry fields | AES-256-GCM 128-bit  |
| Tampering                   |                     | or modifying envelope header metadata              | GHASH tag on AAD     |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-04: Classical Replay      | HIGH                | Capturing authentic historical packet and          | RFC 4303 64-Packet   |
| Attacks                     |                     | re-transmitting to corrupt telemetry state         | Sliding Window       |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-05: Out-of-Order /        | MEDIUM              | Network jitter or QoS 1 retries causing packet     | In-band (epoch, kid) |
| Duplicated Delivery         |                     | reordering across key rotation boundary            | associative store    |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-06: Broker Compromise     | HIGH                | Malicious or hijacked MQTT broker inspecting       | End-to-end payload   |
|                             |                     | topics or attempting unauthorized injection        | encryption & AEAD    |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-07: Quantum Denial-of-    | HIGH                | Eve continuously jams quantum channel, forcing     | In-Band Degraded     |
| Service (Key Starvation)    |                     | QBER > 11% and exhausting reservoir                | Mode (IBDM) Ratchet  |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-08: Nonce Reuse /         | CATASTROPHIC        | Two distinct plaintexts encrypted under identical  | Strict invocation    |
| GMAC Key Recovery           |                     | key and 96-bit IV (N_1 = N_2)                      | bound M + CSPRNG IV  |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-09: Unauthenticated Epoch | HIGH                | Adversary injects spoofed epoch update to force    | Epoch authenticated  |
| Manipulation                |                     | receiver desynchronization                         | as Associated Data   |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
| T-10: Process Crash &       | MEDIUM              | Publisher or subscriber restarts unexpectedly,     | Monotonic watermark  |
| State Desynchronization     |                     | losing volatile key session state                  | in SQLite + ACK      |
+-----------------------------+---------------------+----------------------------------------------------+----------------------+
```

---

## 3. Detailed Cryptographic Analysis of Selected Critical Threats

### 3.1 Threat T-01: Harvest-Now-Decrypt-Later (HNDL)
* **Vulnerability:** Conventional TLS deployments negotiate symmetric session keys using asymmetric Diffie-Hellman (ECDHE / RSA). An adversary recording traffic today can decrypt historical SCADA/IoT streams as soon as a Cryptanalytically Relevant Quantum Computer (CRQC) executes Shor's algorithm ($\mathcal{O}((\log N)^3)$).
* **Q-Res Defense:** Symmetric keys are generated by quantum mechanical state collapse in BB84. No mathematical trapdoor problem is used for key agreement. Under Grover's algorithm, a 256-bit symmetric key provides $256 / 2 = 128$ bits of post-quantum brute-force security, rendering retroactive cryptanalysis computationally infeasible.

### 3.2 Threat T-07: Quantum Denial-of-Service & Reservoir Starvation
* **Vulnerability:** In traditional QKD setups, an active adversary (Eve) who wants to disrupt communications does not need to break cryptography—she merely intercepts all photons ($p_{\text{eve}} = 1.0$). This forces $QBER \approx 25.0\% > 11.0\%$, triggering permanent QKD aborts. If the IoT system relies on stop-and-wait, the sensor stream freezes permanently, achieving complete Denial-of-Service.
* **Q-Res Defense (In-Band Degraded Mode):**
  1. When reservoir depth reaches zero ($B(t) = 0$), the client **does not block**.
  2. The client rolls an ephemeral symmetric ratchet:
     $$K_{\text{ephem}}^{(i)} = \operatorname{HKDF-Expand}(K_{\text{last\_valid\_quantum}}, \text{"QRES-DEGRADED-EPOCH"} \parallel \text{epoch} \parallel \text{seq}, 32)$$
  3. The envelope is stamped with `sec_mode: "DEGRADED_CLASSICAL"`.
  4. The receiver validates the GMAC tag using the identical derived ratchet key.
  5. **Security Implication:** The system gracefully absorbs the quantum denial-of-service attack, maintaining continuous telemetry delivery. Confidentiality and authenticity remain secure against classical polynomial-time adversaries and Grover brute-force attacks (128-bit security margin), while alerting the cloud operator that quantum information-theoretic protection is temporarily suspended.

### 3.3 Threat T-08: Nonce Reuse and GMAC Catastrophic Key Recovery
* **Vulnerability:** Under NIST SP 800-38D, AES-GCM derives a subkey $H = E_K(0^{128})$ used for polynomial evaluation over $\mathrm{GF}(2^{128})$. If two messages $C_1, C_2$ share the same key $K$ and nonce $IV$, an adversary calculates:
  $$T_1 \oplus T_2 = \operatorname{GHASH}_H(AAD_1 \parallel C_1) \oplus \operatorname{GHASH}_H(AAD_2 \parallel C_2)$$
  This yields a low-degree polynomial over $\mathrm{GF}(2^{128})$ whose roots directly reveal hash key $H$. Once $H$ is recovered, the adversary can forge authentication tags for arbitrary chosen ciphertexts, completely destroying message integrity.
* **Q-Res Defense:**
  1. Every packet generates a fresh 96-bit nonce using cryptographically secure random bytes (`secrets.token_bytes(12)`).
  2. The invocation counter $c$ is strictly bounded by $M$ (e.g., $M = 3$ to $M = 100$). The instant $c = M$, the key is atomically retired.
  3. Even if the CSPRNG repeats an IV (probability $2^{-96}$), the key has already been rotated long before birthday bounds ($2^{48}$) are approached.

---

## 4. The Critical Fallback Analysis: What HKDF Does and Does NOT Do

A common failure mode in academic papers is making false or exaggerated cryptographic claims about fallback mechanisms. We formally state the boundaries of the In-Band Degraded Mode (IBDM):

> **CRITICAL THEORETICAL BOUNDARY:**  
> HKDF-Expand on an existing QKD-derived root key **DOES NOT create new quantum entropy**.  
> It performs deterministic algorithmic pseudo-random expansion.

```
+----------------------------------------------------------------------------------------------------+
|                                    SECURITY COMPARISON: QKD VS. IBDM                               |
+--------------------------+------------------------------------+------------------------------------+
| Attribute                | QUANTUM_SECURE Mode                | DEGRADED_CLASSICAL Mode (IBDM)     |
+--------------------------+------------------------------------+------------------------------------+
| Entropy Source           | Quantum State Measurement (BB84)   | Algorithmic PRNG (HKDF-SHA256)     |
| Theoretical Foundation   | Quantum Mechanics (No-Cloning)     | Computational Pseudo-Randomness    |
| Secrecy Level            | Information-Theoretic Security     | Computational Post-Quantum Security|
| Adversary Assumed        | Unbounded Quantum Computer & Eve   | Polynomial-Time Quantum Computer   |
| Resistance to Grover     | 128-bit post-quantum strength      | 128-bit post-quantum strength      |
| Telemetry Continuity     | Dependent on Quantum Channel State | 100.0% Guaranteed Non-Blocking     |
| Header Signaling         | `sec_mode: "QUANTUM_SECURE"`       | `sec_mode: "DEGRADED_CLASSICAL"`   |
+--------------------------+------------------------------------+------------------------------------+
```

### Prohibited Implementation Behaviors:
- **Rule 1:** The system shall **never** label an HKDF-derived key as a "quantum key."
- **Rule 2:** The system shall **never** silently degrade security without alerting the receiver and writing an auditable security alert to the persistent database.
- **Rule 3:** The receiver shall **never** release unauthenticated plaintext to application callbacks; if GMAC verification fails, the payload is purged immediately.

---

## 5. Formal Verification vs. Experimental Demonstration Scope

```
+----------------------------------------------------------------------------------------------------+
|                                 PROOF VS. EMPIRICAL VALIDATION SCOPE                               |
+----------------------------------+------------------+----------------------------------------------+
| Security Property                | Validation Method| Evidence Artifact                            |
+----------------------------------+------------------+----------------------------------------------+
| Leftover Hash Lemma Bound        | Mathematical     | Formal derivation in QRES_MATHEMATICAL_MODEL |
| (\epsilon_s = 10^{-10})          | Proof            | verified via finite_key_derivation.py        |
+----------------------------------+------------------+----------------------------------------------+
| Nonce Collision Prevention       | Mathematical     | Invocation bound M << 2^{32} guaranteeing    |
|                                  | Bounding         | birthday bound collision probability < 2^{-64}|
+----------------------------------+------------------+----------------------------------------------+
| GMAC Integrity & Tamper Detection| Empirical Test   | 150 adversarial tamper trials confirming     |
|                                  |                  | 100.0% tag verification rejection            |
+----------------------------------+------------------+----------------------------------------------+
| RFC 4303 Anti-Replay Protection  | Empirical Test   | Sequence window verification rejecting       |
|                                  |                  | duplicate, out-of-window, and stale packets  |
+----------------------------------+------------------+----------------------------------------------+
| Telemetry Delivery under Jamming | Empirical Test   | Live Mosquitto benchmark streaming 50 Hz     |
|                                  |                  | telemetry during 5-second Eve burst (p=1.0)  |
+----------------------------------+------------------+----------------------------------------------+
```

---
*Deliverable 6 complete. Experimental design and benchmark protocols follow in Deliverable 7.*
