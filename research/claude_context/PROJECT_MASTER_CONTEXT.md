# Project Master Context

## 1. Project Identification & High-Level Mission

- **Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT (Project Codename: **Q-Res**)
- **Academic Context:** B.Tech Computer Science & Engineering Major Project (Capstone 2027)
- **Repository:** `ROHAN-BHUTANI/HYBRID-BB84-AES256-GCM-MQTT-IOT-PIPELINE`
- **Primary Working Branch:** `verification/publication-readiness`
- **Base Upstream Remote:** `origin/verification/publication-readiness`

---

## 2. Core Problem Statement

Modern Internet-of-Things (IoT) architectures generate telemetry at variable, bursty, or real-time rates (sub-second sampling), transmitting over lightweight publish-subscribe protocols such as MQTT. While post-quantum cryptography (PQC) and Quantum Key Distribution (QKD) provide long-term security guarantees against quantum computational threats, integrating QKD directly into IoT telemetry faces a severe physical mismatch:

1. **Throughput & Latency Asymmetry:** QKD key generation rates are constrained by quantum channel attenuation, dark counts, detector dead times, and post-processing latency (sifting, Cascade error reconciliation, and Toeplitz hashing for privacy amplification). Under typical optical/fiber simulation or real links, secret key rates (SKR) range from tens of bits/sec to tens of kilobits/sec, whereas IoT sensor fleets demand rapid, continuous key consumption.
2. **Channel Instability & Eavesdropping Interruption:** Optical channels are vulnerable to atmospheric turbulence, fiber degradation, and active eavesdropping (Eve). Whenever the Quantum Bit Error Rate (QBER) exceeds the theoretical threshold ($e_{\text{abort}} = 11\%$), the protocol aborts unconditionally, collapsing secret key generation to zero.
3. **Synchronization & Head-of-Line Blocking:** Naive synchronous QKD-IoT integration blocks telemetry transmission whenever key exchange is in progress, causing transmission deadline misses, high Age of Information (AoI), and buffer overflow.

---

## 3. Project Evolution: From Pipeline to Q-Res

The project has evolved through four major architectural phases:

1. **Phase 1 — Baseline Sequential Pipeline:**
   - Implemented simulated BB84 protocol on IBM Qiskit Aer (`AerSimulator`) with basis reconciliation, QBER estimation, 4-pass Cascade error correction, and Toeplitz matrix privacy amplification.
   - Tied key generation directly to periodic rekey triggers (every $N$ telemetry frames) over an Eclipse Mosquitto MQTT broker.
   - *Limitation:* Rekeying induced synchronous transmission freezes, packet stalls, and race conditions during key rotation.

2. **Phase 2 — Asynchronous Reservoir (Q-Res Inception):**
   - Decoupled key generation from telemetry publication via an asynchronous, thread-safe key reservoir (`QuantumKeyReservoir`) running a background worker (`AsyncQKDWorker`).
   - Implemented Receiver-Side Associative Key Storage (`AssociativeKeyStore` / AKS) using deterministic key identifiers (`key_id`) bound in Additional Authenticated Data (AAD), eliminating lockstep synchronization.

3. **Phase 3 — Deadline-Constrained Rate Matching & Experimental Audit:**
   - Designed the `DeadlineAwareAdaptiveRateController` to dynamically match sensor telemetry rates with key reservoir watermarks and transmission freshness deadlines ($D_{\text{max}}$).
   - Subjected the system to rigorous independent audits, resolving a critical key double-popping defect and establishing an end-to-end validated benchmark testbed (72 runs, 2,160 observation windows).

4. **Phase 4 — Provisional Multi-Stream Allocation (Claude Co-work Target):**
   - Formulating a mathematically rigorous resource allocation mechanism for heterogeneous IoT telemetry streams (e.g., safety-critical vs. periodic periodic vs. bulk logs) competing for scarce QKD key tokens.

---

## 4. Absolute Non-Negotiables & Scientific Integrity

All researchers, contributors, and AI assistants working on this codebase must adhere strictly to these non-negotiables:

1. **No Manufactured Novelty:** Do not claim that Q-Res is the first system to buffer cryptographic keys or combine QKD with MQTT. Precedents exist in optical key management (ETSI GS QKD 014, key management agents). Novelty must be rigorously grounded in specific systems-level scheduling and allocation mechanisms under scarce entropy.
2. **Physical Simulation vs. Hardware Reality:** The quantum layer in this project is implemented via software simulation using Qiskit Aer (`AerSimulator`), channel noise modeling, and error reconciliation algorithms. Never describe this software simulation as physical optical bench experimentation.
3. **Cryptographic Reality of Fallback Mechanisms:** When the key reservoir is depleted under the `AVAILABILITY_ORIENTED` policy, the system falls back to an Identity-Based / Key-Derivation mechanism (IBDM via HKDF-Expand). This fallback provides **purely computational security ($2^{128}$ or $2^{256}$ symmetric bound)** and **zero information-theoretic security**. It must never be represented as quantum security.
4. **Preserve Codebase Integrity:** Do not make cosmetic changes to working code, do not break passing tests, and do not commit secrets, private tokens, or ephemeral backup directories to git.
