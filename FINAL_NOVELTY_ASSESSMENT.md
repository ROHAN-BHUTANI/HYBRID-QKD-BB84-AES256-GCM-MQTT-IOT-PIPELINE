# Systematic Literature Review and Novelty Assessment

**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Project ID:** `MP2026CSE205`  
**Assessment Date:** November 22, 2026  
**Search Cutoff Date:** November 2026  

---

## 1. Review Methodology & Search Strategy

To establish a defensible, evidence-based academic novelty position, a systematic literature investigation was conducted across primary peer-reviewed indexing databases:
- **IEEE Xplore Digital Library**
- **ACM Digital Library**
- **SpringerLink / Nature**
- **arXiv Preprint Repository (quant-ph, cs.CR)**
- **IETF RFC & NIST Cryptographic Standards (FIPS 203/204, SP 800-38D)**
- **Google Scholar**

### Search Queries Executed
1. `"BB84" AND "MQTT" AND "IoT"`
2. `"Quantum Key Distribution" AND "MQTT" AND "telemetry"`
3. `"QKD" AND "AES-GCM" AND ("rekeying" OR "key rotation")`
4. `"Qiskit" AND "BB84" AND "MQTT"`
5. `"Quantum Key Distribution" AND "smart grid" AND "MQTT"`
6. `"Post-Quantum Cryptography" AND "MQTT" AND "Kyber" OR "ML-KEM"`

### Inclusion & Exclusion Criteria
- **Inclusion Criteria:**
  - Peer-reviewed conference proceedings, journal articles, and authoritative standards.
  - Studies proposing or benchmarking QKD key integration with classical transport protocols (MQTT, CoAP, HTTP).
  - Research addressing key lifecycle management, rekeying dynamics, and authenticated encryption for IoT telemetry.
- **Exclusion Criteria:**
  - Theoretical quantum physics papers lacking software, networking, or application-layer integration.
  - Patents, marketing whitepapers, and unverified commercial blogs.
  - Generic classical IoT security papers with no post-quantum or quantum considerations.

---

## 2. Synthesis of Prior Related Work

The systematic review identified eight closely related research works (detailed in `FINAL_LITERATURE_MATRIX.csv`):

```
+----------------------------------------------------------------------------------------------------+
|                                    LITERATURE COMPARISON SPECTRUM                                  |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Dimension                | Farooq et al. (2024)  | Alshowkan et al. (22) | Proposed Hybrid System  |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Quantum Implementation   | Qiskit Simulation     | Hardware Fiber Link   | Qiskit Aer Statevector  |
| Transport Protocol       | MQTT (Standard TCP)   | MQTT (SCADA Network)  | Native Mosquitto TCP/TLS|
| Error Reconciliation     | Basic Sifting         | Optical HW Controller | 4-Pass Modified Cascade |
| Privacy Amplification    | Unspecified           | Hardware Pool         | 2-Universal Toeplitz GF2|
| Finite-Key Derivation    | Not Addressed         | HW Key Rate           | Leftover Hash Lemma     |
| Active Rekeying          | Static / Manual       | Key Pool Pull         | Autonomous (M=3 frames) |
| Plaintext Protection     | AES-CBC / CTR         | AES-GMAC Auth Only    | AES-256-GCM (AEAD)      |
| Telemetry Interruption   | One-shot batch        | Continuous SCADA      | Unbroken (Zero Drops)   |
| Code Reproducibility     | Proprietary / Closed  | Utility Hardware Test | Open Source (59 Tests)  |
+--------------------------+-----------------------+-----------------------+-------------------------+
```

### Key Prior Approaches & Limitations
1. **Simulation-Only Studies (e.g., Maurya et al., 2022; Farooq et al., 2024):** Prior Qiskit-based BB84 models focus on quantum statevector evolution and QBER tracking in isolation. They either terminate once raw keys are sifted or connect to a simulated broker without implementing full classical post-processing (Cascade reconciliation and Toeplitz Leftover Hash Lemma privacy amplification). Crucially, they do not manage dynamic in-stream key lifecycle transitions during ongoing telemetry transmission.
2. **Hardware QKD Utility Deployments (e.g., Alshowkan et al., 2022; Sun et al., 2023):** Groundbreaking field trials have demonstrated QKD-authenticated MQTT communications over operational electrical utility fiber networks. However, these systems rely on multi-thousand-dollar commercial optical QKD hardware racks, dedicated dark fiber, and pre-generated key buffers (key pools). They do not provide a lightweight, accessible software architecture that resource-constrained IoT researchers can simulate, benchmark, and deploy without specialized hardware.
3. **Classical Dynamic Rekeying (e.g., Razzaq et al., 2021):** Classical IoT telemetry systems have explored message-count-driven key rotation over MQTT. However, their security rests on Diffie-Hellman or ECDH key exchanges, leaving them completely vulnerable to retrospective quantum decryption via Shor's algorithm.
4. **Post-Quantum Lattice KEMs (e.g., de Oliveira et al., 2024; Kaganurmath, 2023):** Lattice-based KEMs (e.g., ML-KEM / Kyber) protect against Shor's algorithm, but introduce significant wire overhead ($768\text{ to }1568\text{ bytes}$ per handshake) and require heavy polynomial arithmetic that challenges low-power microcontrollers during high-frequency handshakes.

---

## 3. Technical Differentiation: Standard Engineering vs. Research Novelty

To remain scientifically rigorous and avoid unsupportable claims, we distinguish standard engineering integration from true technical contributions:

### Standard Engineering Integration (What is NOT Claimed as Novel):
- Using standard IBM Qiskit Aer to simulate quantum gates ($X, Z, H$).
- Calling standard OpenSSL / Cryptography C-bindings for AES-256-GCM authenticated encryption.
- Connecting a Paho Python client to an Eclipse Mosquitto broker over TCP port 1883.
- Creating an SQLite database table and a Flask dashboard interface.

### Genuine Research Contributions & Defensible Novelty (What IS Contributed):
1. **End-to-End Coupling of Simulated QKD with Live MQTT:** Unlike prior studies that simulate BB84 in a Jupyter notebook or run MQTT with mock keys, this framework implements a tightly coupled, fully operational pipeline where simulated QKD states directly generate the 256-bit symmetric keys that encrypt real sensor telemetry frames flowing over native Mosquitto sockets.
2. **Mathematically Grounded Finite-Key Parameterization:** Prior simulations frequently assume asymptotic key rates ($N \to \infty$) or arbitrarily set $N=256$. We mathematically derive and empirically demonstrate why an initial block of $N=1536$ qubits is strictly necessary to reliably yield 256 extractable bits under realistic finite-key conditions (25% parameter estimation sacrifice, $\epsilon_s = 2^{-32}$ Leftover Hash Lemma security deduction, and Cascade error reconciliation parity leakage under noise up to $\lambda = 0.08$).
3. **Autonomous In-Stream Key Lifecycle State Machine:** We engineer a zero-downtime, synchronized client-receiver state machine that tracks per-key encryption invocations, initiates background BB84 renegotiation upon reaching threshold $M=3$, updates the receiver with new Key IDs, retires exhausted keys, and maintains continuous 100% telemetry delivery without a single dropped packet.
4. **Comprehensive Multi-Dimensional Empirical Benchmarking:** Rather than reporting isolated simulation metrics, we publish an 8-experiment empirical suite (724 unique trial records across 824 evaluation vectors) quantifying QKD scaling, eavesdropping abort curves, depolarizing noise reconciliation limits, microsecond AES-GCM throughput ($740.7\text{ MB/s}$), and network delivery latency across three transport modes (Queue vs. TCP vs. TLS).

---

## 4. Defensible Novelty Statement

The formal novelty claim for academic submission is formulated as follows:

> **Defensible Novelty Position:**  
> "This work designs, parameterizes, and empirically validates a fully reproducible, end-to-end software architecture that integrates simulated BB84 quantum key distribution (IBM Qiskit Aer) with 4-pass Cascade error reconciliation, 2-Universal Toeplitz hash privacy amplification adhering to Leftover Hash Lemma bounds, and lightweight AES-256-GCM authenticated encryption transported over native Eclipse Mosquitto MQTT (TCP/TLS, QoS 1). The primary technical contribution is the implementation of an autonomous, invocation-bounded ($M=3$) in-stream key lifecycle manager that executes synchronized key renegotiation without telemetry packet drops, accompanied by empirical benchmarks evaluating cryptographic throughput, eavesdropping abort thresholds, and network latency across 724 experimental trials."

---

## 5. Explicitly Disclaimed Claims

To uphold academic integrity and prevent reviewer rejection:
- **No Claim of Physical Quantum Hardware:** The quantum channel is explicitly disclosed as an IBM Qiskit Aer software statevector simulation.
- **No Claim of Certified Composable Quantum Security:** The Leftover Hash Lemma is implemented as an engineering extraction threshold, not as an unassailable mathematical proof of composable security under general coherent attacks.
- **No Claim of Exclusivity ("First Ever"):** Prior works have examined QKD with MQTT in smart grids; this project claims a distinct, reproducible software pipeline with autonomous in-stream rekeying and finite-key parameterization.
