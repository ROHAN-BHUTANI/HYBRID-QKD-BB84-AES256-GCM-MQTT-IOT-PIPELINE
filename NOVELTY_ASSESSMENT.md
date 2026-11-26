# RIGOROUS ACADEMIC NOVELTY ASSESSMENT
## Categorical Contribution Audit and Defensibility Evaluation

**Document ID:** NA-MP2026CSE205-REV1  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Independent Senior Research Scientist, Applied Cryptographer, and Systems Auditor  
**Evaluation Standard:** IEEE / ACM Peer-Review Novelty Criteria  
**Assessment Date:** November 22, 2026  

---

## 1. Objective and Evaluation Methodology

A common fatal flaw in applied quantum cryptography research is the conflation of **standard software integration** with **scientific novelty**. Claiming that "combining QKD, AES, and MQTT is novel" is factually false and leads to immediate desk rejection, as this high-level combination has appeared in peer-reviewed literature since at least 2021 (e.g., Razzaq et al. 2021, Alshowkan et al. 2022, Kaganurmath 2023, Farooq et al. 2024).

To establish an unassailable novelty position that survives aggressive academic peer review, every technical component of project `MP2026CSE205` is audited under a strict **Five-Tier Categorical Classification Framework**:

* **Category A — Already Established:** Standard algorithmic or architectural techniques widely published in prior art. No novelty claimed.
* **Category B — Known Technique Applied in Context:** Existing cryptographic or mathematical techniques implemented to correct common deficiencies in prior IoT simulations.
* **Category C — Potentially Distinctive Engineering Integration:** A novel architectural refinement, state-machine synchronization, or optimization addressing an unresolved practical challenge.
* **Category D — Potentially Novel Contribution:** An original theoretical formulation, cryptographic protocol, or algorithmic invention not found in prior literature.
* **Category E — Unsupported Novelty Claim:** Scientifically flawed, empirically unverified, or mathematically invalid claims. Must be rigorously disclaimed and purged.

---

## 2. Categorical Audit of System Components

```
+----------------------------------------------------------------------------------------------------+
|                                    COMPONENT NOVELTY AUDIT MATRIX                                  |
+----+-----------------------------------------------+-----------+-----------------------------------+
| ID | System Component / Subsystem                  | Category  | Novelty Verdict & Classification  |
+----+-----------------------------------------------+-----------+-----------------------------------+
| C1 | BB84 Protocol Simulation via Qiskit Aer       | Cat A     | Already Established (No Novelty)  |
| C2 | AES-256-GCM Payload Encryption (NIST SP800-38D)| Cat A     | Already Established (No Novelty)  |
| C3 | 4-Pass Cascade Error Reconciliation           | Cat A / B | Established Algorithmic Technique |
| C4 | 2-Universal Toeplitz Privacy Amplification    | Cat B     | Known Technique Applied in Context|
| C5 | Finite-Key Leftover Hash Lemma Sizing (N=1536)| Cat B / C | Mathematically Grounded Sizing    |
| C6 | Native Mosquitto Broker over TCP/TLS v1.3     | Cat B     | Systems Transport Integration     |
| C7 | Invocation-Bounded (M=3) In-Band Rekeying     | Cat C     | Distinctive Engineering Refinement|
| C8 | Multi-Dimensional Reproducible Benchmark Suite| Cat C     | Distinctive Empirical Rigor       |
+----+-----------------------------------------------+-----------+-----------------------------------+
```

---

### Component C1: BB84 Protocol Simulation via IBM Qiskit Aer
* **Description:** Implementation of the 4-state Bennett-Brassard 1984 protocol using single-qubit gates ($X, Z, H$) and statevector measurements on IBM Qiskit Aer.
* **Prior Art:** Widely implemented across dozens of publications, notably Kaganurmath (*IEEE Access*, 2023) and Farooq et al. (*IEEE WPMC*, 2024).
* **Novelty Tier:** **Category A (Already Established)**
* **Verdict:** **Zero Novelty.** Simulating BB84 in Qiskit is a standard textbook exercise. It serves solely as a foundational entropy and key generation substrate for our upper-layer pipeline.

---

### Component C2: AES-256-GCM Payload Authenticated Encryption
* **Description:** Symmetric payload encryption with NIST SP 800-38D AES-256-GCM using 96-bit CSPRNG nonces and 128-bit GMAC authentication tags over associated data (AAD).
* **Prior Art:** AES-GCM is an industry standard across TLS, IPsec, and IoT protocols. While an improvement over the vulnerable AES-ECB (Razzaq 2021) and AES-CBC (Kaganurmath 2023, Perez-Pena 2024) modes used in earlier QKD literature, the cipher itself is standard.
* **Novelty Tier:** **Category A (Already Established)**
* **Verdict:** **Zero Novelty.** Applying AES-GCM is standard modern cryptographic engineering practice.

---

### Component C3: 4-Pass Modified Cascade Error Reconciliation
* **Description:** Interactive parity reconciliation executing across four passes with adaptive block sizing $k_1 = \lfloor 0.73/QBER \rfloor$, deterministic key permutations, and recursive binary search error correction.
* **Prior Art:** Invented by Brassard & Salvail (1993). Implemented widely in physical QKD systems and research testbeds.
* **Novelty Tier:** **Category A / B (Established Algorithmic Technique)**
* **Verdict:** **No Algorithmic Novelty.** The algorithm is canonical. However, our explicit programmatic tracking of the exact number of parity bits disclosed on the public channel ($\text{leak}_{EC}$) represents a necessary engineering discipline omitted in prior QKD-IoT simulations.

---

### Component C4: 2-Universal Toeplitz Privacy Amplification over $GF(2)$
* **Description:** Key compression using a random Toeplitz matrix $T \in GF(2)^{\ell \times n}$ generated from a publicly communicated random seed, performing matrix-vector multiplication over Galois Field 2.
* **Prior Art:** Formulated by Bennett et al. (1995); mathematically proven by Broadbent & Schaffner (2016).
* **Novelty Tier:** **Category B (Known Technique Applied in Context)**
* **Verdict:** **Contextual Improvement.** While the mathematical technique is well-known in theoretical quantum information theory, its implementation here directly corrects the widespread, flawed practice in simulated IoT literature of relying on unkeyed SHA-256 hashing (e.g., Kaganurmath 2023), which lacks formal leftover hash guarantees.

---

### Component C5: Finite-Key Leftover Hash Lemma Parameter Sizing ($N = 1536 \to 256$)
* **Description:** Derivation and empirical validation that an initial quantum block of $N=1536$ qubits is required to reliably extract an AES-256 ($\ell = 256$) key under finite-key Leftover Hash Lemma bounds:
$$\ell \le n_{sifted} \cdot [1 - h_2(QBER)] - \text{leak}_{EC} - 2\log_2\left(\frac{1}{\epsilon_s}\right)$$
accounting for 25% parameter estimation sacrifice, Cascade parity leakage under noise up to 5%, and security parameter $\epsilon_s = 2^{-32}$.
* **Prior Art:** Theoretical physics papers calculate finite-key bounds asymptotically. However, applied IoT simulations (Farooq 2024, Razzaq 2021) either completely ignored finite-key effects or arbitrarily initialized $N=256$, leading to negative extractable entropy under noise.
* **Novelty Tier:** **Category B / C (Mathematically Grounded System Parameterization)**
* **Verdict:** **Valuable Engineering Contribution.** While the Leftover Hash Lemma is theoretical prior art, its application to derive concrete, empirically verified operational block sizes ($N=1536$) for an active IoT pipeline is a strong applied contribution.

---

### Component C6: Native Eclipse Mosquitto Broker Integration over TCP and TLS v1.3
* **Description:** Interfacing Paho Python client publishers and subscribers directly with a compiled native Eclipse Mosquitto v2.0.18 daemon over standard operating system sockets, supporting both plain TCP (port 1883) and mutual TLS v1.3 (port 8883) with QoS 1 acknowledgement capture.
* **Prior Art:** Eclipse Mosquitto and Paho are standard open-source tools.
* **Novelty Tier:** **Category B (Systems Transport Integration)**
* **Verdict:** **Systems Engineering Rigor.** While using Mosquitto is standard networking, it sharply differentiates our work from prior QKD-IoT literature that relied on synthetic in-memory queues (Kaganurmath 2023) or browser WebSockets (Farooq 2024). It grounds the evaluation in real OS networking realities.

---

### Component C7: Autonomous Invocation-Bounded ($M=3$) In-Band Rekeying State Machine
* **Description:** An autonomous, zero-downtime key lifecycle state machine that deterministically rotates session keys after exactly $M = 3$ message encryptions. The active `Key_ID` is transmitted in-band within the authenticated JSON frame header. The subscriber dynamically caches active keys, allowing instantaneous, non-blocking decryption transitions with zero telemetry packet drops.
* **Prior Art:** Prior QKD-IoT literature either deployed static keys (Razzaq 2021, Kaganurmath 2023) or periodic timers (Rao 2026, Perez-Pena 2024). Timer-based rekeying pauses the transmission channel, causing buffer overflow and packet loss. Classical DSEKP (Rakshit 2025) used invocation counters, but lacked a QKD layer.
* **Novelty Tier:** **Category C (Potentially Distinctive Engineering Integration)**
* **Verdict:** **Primary Technical Contribution.** Implementing a synchronized, invocation-bounded, in-band signaled key rotation mechanism that maintains unbroken telemetry continuity across real MQTT sockets is the core architectural innovation of this project.

---

### Component C8: Multi-Dimensional Reproducible Benchmark Suite
* **Description:** A comprehensive experimental campaign spanning 8 discrete evaluation dimensions, generating **724 unique empirical trial records** across 824 parameter vectors, backed by 59 automated unit, integration, and security tests. Includes negative-path security verification (QBER abort curves, ciphertext tampering, credential rejection).
* **Prior Art:** Almost all prior QKD-IoT papers report only ideal positive-path graphs, omit raw CSV datasets, and do not publish automated test suites.
* **Novelty Tier:** **Category C (Distinctive Empirical and Reproducibility Rigor)**
* **Verdict:** **Major Practical Contribution.** The transparency, reproducibility, and rigorous negative-path validation represent an exemplary standard rarely seen in applied undergraduate or master's research.

---

## 3. Definitive Defensible Novelty Position

Based on the categorical audit, the manuscript's novelty claim must be articulated precisely to survive peer review:

> ### Defensible Novelty Statement:
> "We design, implement, and empirically evaluate a fully reproducible, end-to-end software architecture integrating simulated BB84 quantum key distribution with lightweight AES-256-GCM authenticated encryption over native Eclipse Mosquitto MQTT (TCP/TLS, QoS 1). 
> 
> The primary technical contribution is an **autonomous, invocation-bounded ($M=3$) in-band key lifecycle state machine** that executes synchronized session key renegotiation directly within the telemetry stream, maintaining continuous 100% message delivery without pausing the transport or dropping packets. 
> 
> The system grounds its quantum post-processing in a **4-pass modified Cascade reconciliation protocol with exact parity leakage tracking** and **2-Universal Toeplitz privacy amplification adhering to Leftover Hash Lemma finite-key bounds**, establishing why an initial block of $N=1536$ qubits is strictly required to reliably extract 256-bit keys under channel noise up to 5%. 
> 
> The architecture is validated through an open-source, automated 59-test suite and an empirical benchmark campaign comprising 724 unique execution trials across eight operational dimensions."

---

## 4. Explicitly Disclaimed Claims (What is NOT Claimed as Novel)

To protect the authors from aggressive reviewer pushback and maintain academic integrity, the following claims are **explicitly disclaimed**:

1. **NO Claim of Inventing the Combination:** We do NOT claim that combining QKD, symmetric encryption, and MQTT is novel.
2. **NO Claim of Information-Theoretic Security (ITS):** We do NOT claim the end-to-end pipeline is information-theoretically secure. While BB84 raw key exchange possesses theoretical ITS in idealized physics, the deployment of AES-256-GCM limits end-to-end security to standard computational hardness ($2^{256}$ symmetric security against classical attacks, $2^{128}$ against quantum Grover search).
3. **NO Claim of Physical QKD Hardware Demonstration:** We do NOT claim to have deployed physical single-photon sources, dark fiber, or optical avalanche photodiodes. The quantum layer is a computational simulation executed on IBM Qiskit Aer.
4. **NO Claim of Classical Channel Unconditional Security:** We do NOT claim unconditional authentication of the classical public channel. We explicitly assume a pre-established classical authenticated channel for basis sifting and parity exchange.
5. **NO Claim of Broker Immunity:** We do NOT claim that MQTT brokers are rendered trustworthy. While payload confidentiality and authenticity are cryptographically guaranteed end-to-end, traffic flow analysis and metadata leakage remain inherent to standard MQTT architectures.
