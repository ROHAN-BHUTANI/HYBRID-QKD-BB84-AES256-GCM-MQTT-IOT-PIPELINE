# SCIENTIFIC AND TECHNICAL RESEARCH BASELINE

**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Department of Computer Science & Engineering, Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Supervision:** Dr. Bhasker Pant, Professor & Dean (Research)  
**Lead Student Researcher:** Rohan Bhutani (GE-232023571)  
**Repository:** `ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Active Branch:** `verification/publication-readiness`  
**Baseline Commit:** `1844198`  
**Document Classification:** Ground-Truth Scientific Systems Baseline  
**Date of Independent Audit:** November 22, 2026  

---

## 1. System Specification & Architectural Scope

The repository implements a software prototype demonstrating the integration of a simulated Quantum Key Distribution (QKD) protocol with authenticated symmetric encryption for Internet of Things (IoT) telemetry transmitted over Message Queuing Telemetry Transport (MQTT).

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                SYSTEM ARCHITECTURAL WORKFLOW                                    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

   +-----------------------------------------------------------------------------------------+
   | DOMAIN 1: QUANTUM SIMULATION (IBM Qiskit Aer 0.18.2)                                    |
   |                                                                                         |
   |   Alice (Tx)                                                          Bob (Rx)          |
   |   [Random Bit String] ─────── Simulated Quantum Channel ────────► [Random Bases]       |
   |   [Random Bases (+/x)]        (Uniform Depolarizing Noise /         [Projective Meas.]  |
   |                                Optional Intercept-Resend)                               |
   |             │                                                              │            |
   |             └──────── Classical Basis Sifting (Expected ~50% Yield) ───────┘            |
   |                                            │                                            |
   |                              Parameter Estimation (25% Sample)                          |
   |                              Threshold Check: QBER > 11.0%? ──► [ABORT]                 |
   |                                            │                                            |
   |                              Cascade Reconciliation (4-Pass)                            |
   |                              Parity Disclosure Accounting: leak_EC                      |
   |                                            │                                            |
   |                              2-Universal Toeplitz Hashing (GF(2))                       |
   |                              Leftover Hash Lemma Extraction (eps = 2^-32)               |
   |                                            │                                            |
   |                               Derived 256-bit AES Session Key                           |
   +--------------------------------------------│--------------------------------------------+
                                                │ (In-Process Callback on_key_rotated)
                                                ▼
   +--------------------------------------------+--------------------------------------------+
   | DOMAIN 2: EDGE IOT CLIENT                  | DOMAIN 3: CLOUD RECEIVER GATEWAY           |
   |                                            |                                            |
   | - KeyLifecycleManager                      | - Paho MQTT 2.1.0 Subscriber               |
   |   * Invocation Counter (Limit M=3)         | - Sliding-Window Anti-Replay (RFC 4303)    |
   |   * In-Band key_id Header Injection        | - Inbound Key Rollover Grace Window        |
   | - AES-256-GCM Encryption (NIST SP 800-38D) | - AES-256-GCM Decryption & GMAC Verify     |
   |   * 96-bit Random Nonce                    | - SQLite3 Telemetry & Event Persistence    |
   |   * 128-bit Authentication Tag             |                                            |
   | - Paho MQTT 2.1.0 Publisher (QoS 1)        |                                            |
   +--------------------------------------------+--------------------------------------------+
                        \                                              ^
                         \                                            /
                          \────── Encrypted MQTT Telemetry ──────────/
                                  (Port 1883 TCP / Port 8883 TLS)
                                                │
                                                ▼
                        +-----------------------------------------------+
                        | DOMAIN 4: BROKER INFRASTRUCTURE               |
                        |                                               |
                        | - Native Eclipse Mosquitto v2.0.18            |
                        |   * Listener 1: 127.0.0.1:1883 (TCP / Auth)   |
                        |   * Listener 2: 127.0.0.1:8883 (TLS v1.3)     |
                        |   * Access Control: users.passwd, acls.acl    |
                        |   * Delivery Semantics: At-least-once (QoS 1) |
                        +-----------------------------------------------+
```

---

## 2. Component-by-Component Baseline Description

### 2.1. Quantum Simulation Subsystem (`qkd/`)
* **Underlying Engine:** IBM Qiskit Aer (`qiskit-aer==0.18.2`) running on standard Python CPython 3.12 / 3.11 runtimes using the `AerSimulator` statevector backend.
* **Qubit Encoding:** Single-qubit states encoded in two non-orthogonal conjugate bases:
  - Rectilinear Basis ($\mathcal{Z}$): $\{|0\rangle, |1\rangle\}$
  - Diagonal Basis ($\mathcal{X}$): $\{|+\rangle, |-\rangle\}$ where $|\pm\rangle = \frac{1}{\sqrt{2}}(|0\rangle \pm |1\rangle)$
* **Channel Models:**
  - *Ideal Channel:* Single-shot projective measurement without loss ($\text{QBER} = 0.0\%$).
  - *Depolarizing Channel:* Uniform single-qubit depolarizing error channel parameterized by error rate $\lambda \in [0.0, 0.20]$.
  - *Adversarial Intercept-Resend Channel:* Modeled by an explicit Eve interceptor measuring in random bases with interception probability $P_{\text{Eve}} \in [0.0, 1.0]$.
* **Sifting & Parameter Estimation:**
  - Basis reconciliation discards measurements where Alice's preparation basis $\mathcal{B}_A$ does not match Bob's measurement basis $\mathcal{B}_B$. Sifting yield converges to $n_{\text{sift}} \approx 0.5 N$.
  - Parameter estimation randomly samples $f = 25\%$ of sifted bits ($k_{\text{sample}} = \lfloor 0.25 \cdot n_{\text{sift}} \rfloor$) to compute the sample Quantum Bit Error Rate ($e_{\text{bit}}$).
  - **Abort Policy:** If $e_{\text{bit}} > 0.11$ ($11.0\%$), the session immediately terminates; no key material is derived.
* **Classical Information Reconciliation:**
  - Multi-pass interactive Cascade error correction (Brassard & Salvail, 1993) executing across $4$ passes.
  - Pass 0 partitions the remaining key into blocks of adaptive size $k_0 = \max(4, \min(32, \lfloor 0.73/e_{\text{bit}} \rfloor))$.
  - Subsequent passes apply deterministic pseudo-random permutations and bisect parity discrepancies.
  - **Parity Disclosure Tracking:** Accumulates the total number of block parities publicly revealed ($\text{leak}_{\text{EC}}$).
* **Privacy Amplification:**
  - Multiplies the reconciled bit vector by a 2-Universal Toeplitz matrix $T \in \text{GF}(2)^{\ell \times m}$.
  - The matrix is defined by a public seed expanded via SHA-256 counter mode.
  - **Extraction Bound:** Computes the maximum safe extractable key length using an asymptotic Leftover Hash Lemma engineering formulation:
    $$\ell_{\text{engineering}} = \left\lfloor m \cdot [1 - h_2(e_{\text{bit}})] - \text{leak}_{\text{EC}} - 64 \right\rfloor$$
    where $64\text{ bits}$ represents the security deduction for failure probability $\epsilon_s = 2^{-32}$.
  - If $\ell_{\text{engineering}} < 256\text{ bits}$, the amplifier strictly aborts without generating a key.

### 2.2. Classical Cryptographic Engine (`iot_client/crypto_utils.py`)
* **Cipher Specification:** AES-256 in Galois/Counter Mode (GCM) compliant with NIST SP 800-38D.
* **Key Size:** Exact 256 bits (32 bytes) supplied directly by the quantum post-processing engine.
* **Nonce Construction:** 96-bit (12-byte) cryptographically secure random bytes generated via `os.urandom(12)`.
* **Integrity Tag:** 128-bit (16-byte) Galois Message Authentication Code (GMAC) tag appended to ciphertext.
* **Associated Data (AAD):** Telemetry metadata, device identifiers, timestamps, and sequence numbers bound into the GMAC computation.
* **Tamper Reaction:** Decryption raises `cryptography.exceptions.InvalidTag` upon single-bit alteration of ciphertext, nonce, or tag, releasing zero plaintext to the application layer.

### 2.3. Transport & Broker Infrastructure (`broker/`, `broker/mosquitto_bin/`)
* **Broker Binary:** Eclipse Mosquitto v2.0.18 compiled for Windows x86_64.
* **Network Interfaces:**
  - *TCP Listener:* `127.0.0.1:1883`, requiring username/password authentication (`users.passwd`, PBKDF2-SHA512).
  - *TLS Listener:* `127.0.0.1:8883`, enforcing TLS v1.3 with X.509 CA certificate verification (`ca.crt`, `server.crt`).
* **Access Control:** Topic-level Access Control Lists (`acls.acl`) restricting IoT client publishers and cloud subscribers.
* **Transport Semantics:** MQTT QoS 1 (At-least-once delivery) verified via bidirectional `PUBACK` handshakes.
* **Fallback Segregation:** Offline in-memory queue (`SimulatedBroker`) exists solely for unit testing and headless CI. Production pipeline execution with `--real-broker` connects exclusively to the Mosquitto daemon.

### 2.4. Autonomous Key Lifecycle Engine (`qkd/key_lifecycle.py`)
* **State Machine States:** `UNINITIALIZED`, `KEY_ESTABLISHED`, `ACTIVE`, `REKEY_REQUIRED`, `REKEYING`, `ACTIVE_NEW_KEY`, `KEY_EXPIRED`, `SECURITY_ABORT`.
* **Invocation Threshold:** Configurable invocation bound $M$ (default $M=3$ in demonstration; $M=100,000$ in production).
* **Pre-Encryption Guard:** Before encrypting frame $i$, the client inspects its counter. When $i \ge M$, the state transitions to `REKEY_REQUIRED` and triggers a fresh BB84 QKD negotiation.
* **In-Band Signaling:** The new key identifier (`key_id`) is embedded directly in the outer transport header of the first frame encrypted under the new key.
* **Receiver Rollover Window:** Cloud receiver maintains an active key table and an in-flight grace period to decrypt queued packets encrypted under the immediately retired key.

---

## 3. Ground-Truth Capabilities vs. Earlier Agent Claims

To maintain complete scientific integrity, this audit establishes a strict distinction between **experimentally verified capabilities** and **unsupported claims made in previous agent drafts**:

| Architectural Dimension | Verified Ground-Truth Capability | Previous Agent Claim / Misconception | Auditor Verdict |
|---|---|---|---|
| **Quantum Execution** | Software circuit simulation on IBM Qiskit Aer desktop simulator. | "Quantum-secured metropolitan network", "Physical photonics transmission". | **CORRECTED:** Simulation only; optical hardware disclaimed. |
| **Entropy & Security Bounds** | Key length bounded by classical Leftover Hash Lemma engineering formula ($\epsilon_s = 2^{-32}$) under assumed channel symmetry. | "Certified composable finite-key security", "Information-theoretically secure system". | **QUALIFIED:** Engineering bound; composable finite-key proof disclaimed. |
| **QBER Abort Threshold** | 11.0% operational policy threshold based on asymptotic Shor-Preskill collective limits. | "Mathematical proof of zero eavesdropper knowledge under 11% QBER". | **QUALIFIED:** Abort threshold is an operational policy; cannot distinguish noise from Eve. |
| **Key Handoff to Receiver** | Key delivered via an in-process Python callback (`on_key_rotated`) in shared process memory. | "Out-of-band authenticated quantum key distribution network channel". | **QUALIFIED:** Simulation handoff; ETSI GS QKD 014 KMS interface is future work. |
| **Classical Channel** | Sifting basis exchange occurs in Python process memory. | "Authenticated public classical channel". | **QUALIFIED:** Channel authenticity is an assumed precondition. |
| **Forward Secrecy** | Bounded forward secrecy scoped strictly to $M=3$ telemetry frames. | "Unconditional forward secrecy". | **CORRECTED:** Scoped strictly to $M$ frames; historical exposure bounded. |
| **MQTT Delivery** | At-least-once delivery under MQTT QoS 1 (`PUBACK`). | "Guaranteed zero packet loss in all network partitions". | **CORRECTED:** QoS 1 guarantees delivery or retry; deduplication handled by sequence filter. |
| **Qubit Sizing ($N=1536$)** | Operational baseline required to absorb Cascade parity leakage ($182\text{ bits}$) under $5\%$ noise. | "Universal mathematical lower bound for all quantum key distribution". | **CORRECTED:** Empirically validated operational baseline for $5\%$ noise, not an invariant. |
| **PQC Comparison** | Heterogeneous comparison: ML-KEM-512 from ARM Cortex-M4 literature vs. Qiskit Aer on desktop CPU. | "Empirically demonstrated superiority over Post-Quantum Kyber". | **CORRECTED:** Execution paradigms are completely different; literature provenance disclosed. |
