# SECURITY ASSUMPTIONS, TRUST BOUNDARIES, AND SYSTEM LIMITATIONS
## Formal Security Perimeter Analysis for the Hybrid BB84 QKD + AES-256-GCM + MQTT IoT Pipeline

**Document ID:** SAL-MP2026CSE205-FINAL  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Senior Applied Cryptographer & Systems Security Auditor  
**Date:** November 22, 2026  
**Git Baseline:** `1844198` (Branch: `verification/publication-readiness`)  

---

## 1. Purpose and Security Philosophy

In applied quantum cryptography, research claims are frequently undermined by failing to state **cryptographic assumptions** and **trust perimeters**. A protocol that is secure under idealized theoretical models may collapse in practice if underlying environmental, physical, or algorithmic assumptions are violated.

This document formalizes:
1. **Core Cryptographic Assumptions:** The foundational prerequisites required for the mathematical security models to hold.
2. **System Boundaries & Trust Perimeters:** The explicit demarcation between trusted and untrusted entities.
3. **Known Technical Limitations:** The practical, engineering, and hardware constraints of this software prototype.
4. **Explicitly Disclaimed Security Properties:** Theoretical claims that this implementation does *not* establish.

---

## 2. Core Cryptographic Assumptions

```
+----------------------------------------------------------------------------------------------------+
|                                    CRYPTOGRAPHIC ASSUMPTIONS MATRIX                                |
+----+------------------------------------+-----------------------+----------------------------------+
| ID | Assumption                         | Formal Notation       | Engineering Justification        |
+----+------------------------------------+-----------------------+----------------------------------+
| A1 | Classical Channel Authentication   | Auth(Classical) = 1   | Wegman-Carter polynomial MAC     |
| A2 | Symmetric Channel Noise Model      | e_phase = e_bit       | Depolarizing noise invariance    |
| A3 | Local Endpoint Host Memory Trust   | Mem(Alice, Bob) = Safe| Operating system process boundary|
| A4 | Honest-but-Curious MQTT Broker     | Broker != Trusted KDC | End-to-end payload encryption    |
| A5 | CSPRNG State Entropy               | H_min(RNG) >= 256     | OS kernel entropy source         |
+----+------------------------------------+-----------------------+----------------------------------+
```

### Assumption A1: Authenticated Classical Communication Channel
* **Description:** The classical public channel used for BB84 basis sifting, parameter estimation, and Cascade error reconciliation is assumed to be **authenticated**.
* **Rationale:** QKD protocols solve the key distribution problem, but do *not* eliminate the need for initial authentication. An unauthenticated classical channel allows an active adversary to execute a Man-in-the-Middle (MITM) attack by impersonating Bob to Alice and Alice to Bob.
* **Standard Resolution:** In accordance with standard QKD literature (Lo, Curty, & Tamaki, *Nature Photonics*, 2014), we assume an initial pre-shared key seeds Carter-Wegman polynomial authentication ($GF(2^{128})$). Carter-Wegman MACs consume only logarithmic key bits ($\mathcal{O}(\log_2 m)$), which is replenished from the extracted QKD key pool.

### Assumption A2: Symmetric Depolarizing Channel Error ($e_{\text{phase}} = e_{\text{bit}}$)
* **Description:** In the privacy amplification extraction bound:
$$\ell = \lfloor m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 64 \rfloor$$
it is assumed that the phase error rate ($e_{\text{phase}}$) is statistically equal to the bit error rate ($e_{\text{bit}}$).
* **Rationale:** A single-qubit depolarizing channel applies Pauli errors $\{X, Y, Z\}$ with equal probability $p/3$. Under this isotropic error model, bit-flip errors ($X$) and phase-flip errors ($Z$) occur symmetrically:
$$\mathbb{E}[e_{\text{phase}}] = \mathbb{E}[e_{\text{bit}}] = \frac{2}{3} p$$
* **Boundary:** In physical free-space or optical fiber systems, channel birefringence and thermal drift can break this symmetry ($e_{\text{phase}} \neq e_{\text{bit}}$). In a physical deployment, separate conjugate basis sampling would be required to bound $e_{\text{phase}}$ independently.

### Assumption A3: Trusted Local Endpoint Execution Environment
* **Description:** The host operating system running Alice (IoT sensor) and Bob (Cloud receiver) is assumed to be uncompromised by root-level malware, side-channel snooping, or cold-boot physical attacks.
* **Rationale:** Cryptographic security models protect data *in transit*. If an adversary gains root execution privilege on the host, keys can be read directly from memory before encryption.

### Assumption A4: Untrusted or Honest-but-Curious MQTT Broker
* **Description:** The MQTT broker (Eclipse Mosquitto) is considered untrusted regarding application data.
* **Rationale:** End-to-end AES-256-GCM encryption ensures that the broker observes only ciphertext, nonces, and GMAC authentication tags. Even if the cloud broker is compromised, payload confidentiality and authenticity remain cryptographically protected.

### Assumption A5: CSPRNG Entropy Source Integrity
* **Description:** Cryptographic random numbers generated via Python's `secrets.SystemRandom()` and `os.urandom()` are assumed to possess full entropy ($H_{\text{min}} \ge 256\text{ bits}$).
* **Rationale:** These APIs interface directly with the kernel CSPRNG (`/dev/urandom` on POSIX, `BCryptGenRandom` on Windows), which is seeded by hardware interrupts and CPU jitter.

---

## 3. Trust Perimeters & Attack Surface

```
      +─────────────────────────────────────────────────────────+
      │                UNTRUSTED NETWORK ZONE                   │
      │                                                         │
      │   [Public Classical Channel]     [Public IP / MQTT Broker]
      │   - Basis announcements          - Ciphertext envelopes │
      │   - Cascade parity bits          - Topic metadata       │
      │   - Error correction leakage     - Message timing       │
      │                                                         │
      +─────────────────────────────────────────────────────────+
                                   ▲
                         Firewall / Socket I/O
                                   ▼
      +─────────────────────────────────────────────────────────+
      │                 TRUSTED ENDPOINT ZONE                   │
      │                                                         │
      │   [IoT Sensor Client]            [Cloud Receiver Gateway]
      │   - Alice QKD state prep         - Bob QKD measurement  │
      │   - Reconciled bitstrings        - Reconciled bitstrings│
      │   - Ephemeral AES-256 keys       - Ephemeral AES-256 keys
      │   - Raw sensor readings          - Decrypted SQLite DB  │
      │                                                         │
      +─────────────────────────────────────────────────────────+
```

---

## 4. Technical and System Limitations

### Limitation L1: Software Statevector Simulation of QKD
* **Description:** The quantum layer is simulated using IBM Qiskit Aer statevectors on a classical x86-64 CPU, rather than single-photon physical optics.
* **Impact:** Physical optical effects—such as chromatic dispersion, dead time in avalanche photodiodes (APDs), multi-photon pulses from attenuated lasers, and beam-splitter imperfections—are not modeled.
* **Context:** This project is designed and evaluated as an **applied software architecture and network protocol integration**, not an experimental physics trial.

### Limitation L2: Host Hardware Evaluation Environment
* **Description:** All benchmarks were gathered on an Intel Core i7 host running 64-bit Windows 11 and Python 3.11, rather than physical low-power microcontrollers (e.g., ESP32, ARM Cortex-M4).
* **Impact:** While native operating system TCP/TLS socket dynamics are faithfully measured, CPU execution latencies on microcontrollers will be higher. (Rakshit et al., arXiv 2025, demonstrated AES-GCM on ESP32 executes in $\approx 1.1\text{ ms}$, confirming operational feasibility).

### Limitation L3: Multi-Round Communication Overhead of Cascade
* **Description:** The 4-pass modified Cascade error reconciliation protocol requires interactive parity exchanges between Alice and Bob.
* **Impact:** On high-latency or high-RTT network links (such as satellite-to-IoT channels), Cascade's interactive round-trips induce latency delays. For high-RTT environments, one-way forward error correction (e.g., Low-Density Parity-Check [LDPC] codes) would be preferred.

### Limitation L4: Finite-Key Security Parameter Margin ($\epsilon_s = 2^{-32}$)
* **Description:** The smoothing security parameter in the Leftover Hash Lemma is configured to $\epsilon_s = 2^{-32}$, deducting $\Delta = 64\text{ bits}$.
* **Impact:** While $\epsilon_s = 2^{-32}$ ($1\text{ in }4.29\text{ billion}$) is an appropriate engineering margin for IoT systems, theoretical quantum physics benchmarks typically require $\epsilon \le 10^{-10}$ ($2\log_2(1/\epsilon) \approx 66.4\text{ bits}$). The 2.4-bit difference is easily accommodated by our $N=1536$ margin.

### Limitation L5: Broker Metadata and Traffic Analysis Leakage
* **Description:** While payload data is fully encrypted, the MQTT broker has visibility into MQTT packet headers, topic names (`iot/sensor/data`), and packet transmission intervals.
* **Impact:** An adversary observing the broker can deduce sensor reporting frequency and network activity patterns. This is an inherent property of the OASIS MQTT standard.

---

## 5. Explicitly Disclaimed Security Claims

To uphold academic integrity, the following claims are **explicitly disclaimed**:

1. **NO Claim of Information-Theoretic Security (ITS):**  
   The end-to-end pipeline is **not** information-theoretically secure. Symmetric AES-256-GCM is computationally secure ($2^{256}$ classical, $2^{128}$ quantum Grover security), not an unconditional One-Time Pad.
2. **NO Claim of Device-Independent Security (DI-QKD):**  
   The system does not execute Bell tests or CHSH inequality evaluations. It assumes trusted, well-characterized state preparation and measurement operators.
3. **NO Claim of Composable Finite-Key Proof:**  
   The Leftover Hash Lemma formulation $\ell = \lfloor m [1 - h_2(e)] - \text{leak}_{\text{EC}} - 64 \rfloor$ is an **applied engineering approximation**. It does not claim a formal composable finite-key security proof against general coherent attacks (which requires separate conjugate phase-error estimation and $\epsilon_{\text{PE}}, \epsilon_{\text{hash}}$ deductions).
4. **NO Claim of Classical Channel Self-Authentication:**  
   The protocol does not bootstrap authentication out of nothing; it requires an initial pre-shared secret for classical channel integrity.
5. **NO Claim of Physical Photon Generation:**  
   Qubits are simulated via Qiskit Aer statevectors, not physical single photons over dark fiber.
