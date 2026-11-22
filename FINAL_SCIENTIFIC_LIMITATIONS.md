# Final Scientific Limitations and Cryptographic Assumptions

**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Institution:** Graphic Era (Deemed to be University), Dehradun  
**Project ID:** `MP2026CSE205`  
**Date:** November 22, 2026  

---

## 1. Purpose of this Disclosure

To uphold academic integrity, align the research manuscript with actual software implementation, and prevent misinterpretation by academic evaluators or peer reviewers, this document provides a comprehensive, rigorous disclosure of the foundational assumptions, scientific constraints, and operational limitations of the prototype.

---

## 2. Quantum Layer Constraints: Simulation vs. Physical Photonics

### A. Simulated Statevector vs. Physical Optics
- **Actual Implementation:** The quantum key distribution layer is executed in software using **IBM Qiskit Aer 0.18.2** (`qiskit_aer.AerSimulator`). State preparation, basis rotations, and measurements are evaluated via numerical linear algebra on statevector representations.
- **Physical Reality:** The prototype **does not** utilize physical optical hardware. It does not employ:
  - Attenuated pulsed laser single-photon sources;
  - Avalanche photodiode (APD) or Superconducting Nanowire Single-Photon Detectors (SNSPDs);
  - Optical polarization/phase modulators;
  - Direct optical fiber or free-space optical channels.
- **Scientific Implication:** Physical channel phenomena—such as optical fiber chromatic dispersion, polarization drift, multi-photon emission, dark counts, and dead-time detector saturation—are modeled phenomenologically via depolarizing noise ($\lambda$) and intercept-resend probability ($p_{\text{eve}}$), rather than physical optical propagation.

### B. Photon-Number-Splitting (PNS) Vulnerability
- **Constraint:** The prototype implements standard 4-state BB84. In physical implementations using weak coherent pulses (WCP), multi-photon pulses are vulnerable to Photon-Number-Splitting (PNS) attacks.
- **Limitation:** The current software simulation does not implement the Decoy-State BB84 protocol (e.g., vacuum + weak decoy states). Consequently, the security analysis assumes ideal single-photon emission.

---

## 3. Cryptographic Bounds: Extraction vs. Formal Composable Security

### A. Leftover Hash Lemma as an Engineering Extraction Bound
- **Actual Implementation:** Privacy amplification is performed using **2-Universal Toeplitz Matrix Multiplication over $\text{GF}(2)$**.
- **Theoretical Formulation:** The extracted key length $l=256\text{ bits}$ satisfies the Leftover Hash Lemma bound:
  $$l \le H_{\min}(X|E) - \text{leak}_{\text{EC}} - 2\log_2\left(\frac{1}{\epsilon_s}\right)$$
  with security parameter $\epsilon_s = 2^{-32}$ ($2\log_2(1/\epsilon_s) = 64\text{ bits}$).
- **Scientific Boundary:** The Leftover Hash Lemma is applied as an **engineering extraction threshold** under collective attack assumptions. The system **does not claim** certified composable security against general coherent attacks, which would require rigorous evaluation of smooth min-entropy, phase error rate estimation under finite-sample Hoeffding/Chernoff bounds, and epsilon-security composition proofs.
- **Entropy Source:** The random seeds used for basis selection, state preparation, and Toeplitz matrices are generated via Python's standard `secrets` module (System CSPRNG). They are not derived from a physical Quantum Random Number Generator (QRNG).

### B. Classical Authenticated Channel Assumption
- **Constraint:** The BB84 protocol requires an authenticated classical channel for basis reconciliation and error estimation to prevent active classical Man-in-the-Middle (MitM) attacks during key exchange.
- **Limitation:** In this software prototype, Alice and Bob reconcile bases through direct function calls in memory. Physical deployment requires establishing an initial pre-shared authentication key (e.g., utilizing Wegman-Carter MACs or information-theoretic polynomial hashing), which is incrementally replenished from previously established QKD keys.

---

## 4. Symmetric Cryptography & Nonce Management Boundaries

### A. Nonce Uniqueness and Counter Scope
- **Implementation:** AES-256-GCM employs 96-bit deterministic counter nonces adhering to NIST SP 800-38D Section 8.2.1.
- **Boundaries:**
  - Nonces are monotonic within the lifecycle of a specific `KeyID`.
  - Process restart behavior resets the counter unless persistent state is loaded from SQLite.
  - While counter increments prevent nonce collisions during normal sequential execution, multi-threaded concurrent publishing under the same key without centralized synchronization could risk nonce reuse. The autonomous rekey mechanism enforces strict synchronization to mitigate this risk.
- **Plaintext Quarantine:** The implementation strictly enforces the verify-then-decrypt paradigm. If GMAC tag validation fails, ciphertext is discarded and zero plaintext is released to application memory.

### B. Memory Zeroization
- **Limitation:** Because the prototype is implemented in standard Python (CPython 3.12), memory management is governed by the Python garbage collector and reference counting. The framework **does not claim** cryptographically verified hardware memory zeroization (e.g., `secure_memzero()` in C), as object memory may persist in process address space until reclaimed.

---

## 5. Transport Protocol & Network Semantics

### A. MQTT QoS 1 Semantics
- **Clarification:** MQTT Quality of Service 1 (QoS 1) guarantees **at-least-once delivery**, NOT exactly-once delivery.
- **Operational Reality:**
  - Network retries may produce duplicate delivery of the same packet.
  - The receiver's replay protection window successfully traps and drops duplicate nonces, ensuring application idempotence.
  - A broker `PUBACK` confirmation proves only that the Mosquitto broker received and queued the packet; it **does not prove** that the cloud receiver application has successfully decrypted or committed the record to the SQLite database.

### B. Host Network Loopback Conditions
- **Limitation:** All reported network transit latencies (TCP: $0.997\text{ ms}$; TLS: $1.417\text{ ms}$) were measured over local loopback (`127.0.0.1`) on a high-performance host CPU. Real-world WAN, cellular (NB-IoT / LTE-M), or satellite links will introduce significantly higher propagation delays, jitter, and packet loss that are outside the scope of this local prototype benchmark.

---

## 6. Forward Secrecy & Compromise Model

### A. Bounded Key Usage vs. Asymptotic Forward Secrecy
- **Implementation:** The client enforces an autonomous key invocation threshold ($M=3$).
- **Defensible Claim:** Key rotation provides **bounded operational exposure**. If an active symmetric key $K_i$ is compromised, the adversary can decipher at most $M=3$ historical frames encrypted under $K_i$.
- **Boundary:** This mechanism does not constitute asymptotic information-theoretic forward secrecy across the entire physical lifetime of the device unless past key material is demonstrably unrecoverable from device memory and the initial authentication seeds remain uncompromised.
