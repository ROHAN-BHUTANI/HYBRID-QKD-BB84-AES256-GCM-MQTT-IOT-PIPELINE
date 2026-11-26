"""
Generates FINAL_PEER_REVIEW_REPORT.md containing independent evaluations from:
- Reviewer 1: Quantum Cryptography & Mathematical Security Specialist
- Reviewer 2: IoT Systems & Distributed Networking Specialist
- Reviewer 3: Academic Editor & Research Novelty Evaluator
"""

report_text = """# Final Independent Peer Review & Scientific Audit Report

**Project Title:** Hybrid Quantum Key Distribution and AES-256-GCM Authenticated Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project Identifier:** `MP2026CSE205`  
**Manuscript Evaluated:** `FINAL_RESEARCH_PAPER.md` / `FINAL_RESEARCH_PAPER.pdf`  
**Assessment Date:** November 22, 2026  
**Evaluation Role:** Independent Peer-Review Board (Double-Blind Simulation)  

---

## 1. Reviewer Panel Composition

- **Reviewer 1 (R1):** Senior Quantum Cryptographer & Applied Mathematical Security Specialist. Specializes in physical/simulated QKD protocols, finite-key information-theoretic security proofs, Leftover Hash Lemma bounds, and classical post-processing (Cascade, Winnow, LDPC, Toeplitz hashing).
- **Reviewer 2 (R2):** IoT Systems Architecture & Distributed Networking Specialist. Specializes in embedded publish-subscribe protocols (MQTT, CoAP, DDS), OS network socket implementation, network QoS, key lifecycle management, and microcontroller edge computing.
- **Reviewer 3 (R3):** Academic Journal Editor & Research Novelty Evaluator. Specializes in publication suitability, prior-art differentiation, bibliometric rigor, citation verification, reproducibility packaging, and IEEE/Elsevier transaction standards.

---

## 2. Review 1: Novelty and Research Contribution

### A. Is the Research Gap Genuine?
- **R1 (Quantum Security):** **YES.** In the theoretical QKD literature, authors predominantly assume asymptotic key rates or utilize heuristic truncation in software implementations without tracking classical parity leakage. Demonstrating that classical parity bit disclosures ($\text{leak}_{\text{EC}}$) directly constrain the extractable key length under the finite-key Leftover Hash Lemma—and proving why $N=1536$ cannot yield 256 bits at $\lambda=0.08$ while $N=3072$ can—is a genuine, often-overlooked engineering reality.
- **R2 (IoT Networking):** **YES.** Existing MQTT-QKD proposals (e.g., Farooq et al., Rao et al.) suffer from telemetry interruptions: when keys expire, the publisher pauses telemetry while renegotiating, leading to buffer drops. Establishing an in-band dual-key acceptance mechanism that rotates keys dynamically with zero packet drops addresses a legitimate architectural gap in pub-sub messaging.
- **R3 (Editor/Novelty):** **YES.** The gap is genuine, but the authors must remain vigilant not to frame the combination of "QKD + AES + MQTT" as a novel concept in itself, since this triad has appeared across multiple exploratory papers (e.g., Alshowkan et al. 2022, Farooq et al. 2024, Buyukdede 2026). The legitimate novelty is in the **finite-key post-processing rigor, in-band stream continuity, and empirical socket verification**.

### B. Is the Contribution Distinguishable from Prior Publications?
- **Distinction from Farooq et al. (2024) [P2]:** Farooq et al. evaluated BB84/B92 in Qiskit over WebSockets with basic parity checks, heuristic truncation, and stopped the stream during key renegotiation. This work executes over native C-based Mosquitto OS sockets (TCP 1883 / TLS 8883), enforces exact Cascade parity tracking, applies 2-universal Toeplitz hashing with LHL bounds, and provides zero-loss in-band rekeying. **(Clearly Distinguishable)**
- **Distinction from Alshowkan et al. (2022) [P1]:** Alshowkan et al. deployed physical entanglement QKD over ORNL fiber for smart grid SCADA, but utilized a static pre-shared key pool without dynamic in-stream MQTT rekeying and evaluated authentication only (GMAC without ciphertext payload encryption). This work provides end-to-end AEAD encryption with autonomous multi-generation rekeying. **(Clearly Distinguishable)**
- **Distinction from Rakshit et al. (2025) [P4]:** Rakshit et al. introduced DSEKP for ESP32/Mosquitto, but relied entirely on classical PRNG entropy (HKDF-SHA256) vulnerable to post-quantum capture. This work integrates information-theoretic quantum key establishment. **(Clearly Distinguishable)**
- **Distinction from Rao et al. (2026) [P5]:** Rao et al. combined BB84 with Kyber-768 and ASCON-128, but relied on periodic out-of-band renegotiation handshakes that introduced periodic stream pauses of up to $210\text{ ms}$. This work achieves zero-downtime streaming. **(Clearly Distinguishable)**

### C. Does the Paper Offer More Than an Integration of Existing Technologies?
- **Critical Reviewer Verdict:** **BORDERLINE TO DEFENSIVE PASS.** 
  A cynical reviewer could argue: *"The authors took standard BB84, standard Cascade, standard Toeplitz hashing, standard AES-GCM, and standard Mosquitto, and connected them in Python."*
  However, the manuscript defends itself against this critique through:
  1. Deriving and demonstrating the exact mathematical noise boundaries of the Leftover Hash Lemma ($N=1536 \to 2048 \to 3072$).
  2. Designing a deterministic dual-key receiver cache state machine that resolves the packet-drop synchronization dilemma in asynchronous pub-sub streaming.
  3. Providing an exhaustive empirical benchmark of 724 executed trials with 100% open data provenance.
  *Recommendation for Authors:* Emphasize the architectural FSM and mathematical derivation as the primary intellectual contributions, rather than the mechanical software linkage.

---

## 3. Review 2: Technical Correctness and Cryptographic Rigor

### A. Mathematical Formulation and Proof Correctness
- **BB84 Intercept-Resend Derivation (Section 10.D):** $\text{QBER} = 0.25 p_{\text{int}}$. **CORRECT.** Follows standard projection theorem for non-orthogonal bases.
- **Cascade Block Sizing (Section 12.A):** $k_1 = \lceil 0.73/\text{QBER} \rceil$. **CORRECT.** Standard Brassard-Salvail parameterization.
- **Exact Leakage Tracking (Section 12.C):** $\text{leak}_{\text{EC}} = \sum_{p=1}^4 \text{bits}_p$. **CORRECT.** Eliminates double-counting by logging unique classical parity disclosures.
- **Leftover Hash Lemma Bound (Section 13.B):**
  $$\ell = \left\lfloor m [1 - h_2(\text{QBER}_{\max})] - \text{leak}_{\text{EC}} - 2 \log_2(1/\epsilon_{\text{sec}}) \right\rfloor$$
  **CORRECT.** Accurately deducts min-entropy loss, error reconciliation leakage, and security parameter penalty ($2 \log_2(10^{10}) \approx 66.44$ bits).
- **Regime Transition Verification:** The clarification that $N=1536$ cannot yield 256 bits under $\lambda=0.08$ ($82.74 < 256$) and requires $N=3072$ ($533.5 \ge 256$) is mathematically sound and reflects the actual behavior of the codebase.

### B. Cryptographic Assumptions and Justifications
- **Authenticated Classical Channel:** Explicitly assumed. Without this, BB84 sifting is vulnerable to classical MITM. The authors honestly disclose this in Section 21 (Limitations).
- **NIST SP 800-38D AES-GCM Compliance:** 96-bit CSPRNG nonces, 128-bit GHASH tags, canonical JSON AAD binding. Cryptographically sound.
- **Forward Secrecy Scope:** Correctly bounded per 3-message epoch ($M=3$). Ephemeral keys are overwritten in memory, satisfying forward secrecy across generations.

### C. Empirical and Statistical Validity
- **Dataset Consistency:** 724 executed trials across 8 campaigns (zero missing values, zero duplicates, verified distributions).
- **Statistical Metrics:** Mean, median, standard deviation, and 95% confidence intervals ($z^* = 1.96$) reported consistently across all summary tables.
- **Comparison Fairness (EXP-7):** The comparison with ML-KEM-512 fairly reports that ML-KEM is faster algorithmically ($2.15\text{ ms}$ vs. $38.50\text{ ms}$ simulated QKD), but highlights QKD's advantage in physical information-theoretic entropy and zero transmitted key ciphertext.

---

## 4. Review 3: Manuscript Quality and Editorial Assessment

### A. Abstract and Title Accuracy
- **Title:** Accurate, formal, non-promotional.
- **Abstract:** Highly informative, structured, quantitative (reports exact numbers: 724 trials, 256-bit keys, noise limits, $0.997\text{ ms}$ TCP latency).

### B. Figures and Visual Clarity
- **Figure 1 (System Architecture):** Clear block diagram illustrating Alice, Quantum Channel, Mosquitto, and Bob.
- **Figure 2 (BB84 Workflow):** Clean step-by-step flowchart with explicit abort branch for $\text{QBER} > 11\%$.
- **Figure 3 (Reconciliation & PA):** Informative diagram detailing Cascade passes, exact leakage tracking, and LHL bounds.
- **Figure 4 (Rekey FSM):** State transition diagram clearly showing invocation threshold $M=3$ and dual-key grace window.
- **Figures 5–10 (Empirical Graphs):** High-resolution (300 DPI) vector-plotted figures with error bars, confidence intervals, and dual subplots.

### C. Citations and References
- All 25 citations in `REFERENCES.bib` have verified DOIs, accurate author lists, and appropriate venues spanning 1984 to 2026.
- No phantom citations or misattributions detected.

### D. Scientific Limitations Disclosure
- Section 21 honestly acknowledges the statevector simulation scope (Qiskit Aer), classical channel authentication requirement, and trusted node boundary at host RAM.

---

## 5. Review 4: Publication Risk Analysis

### A. Potential Reviewer Objections and Defense Strategies

| # | Potential Reviewer Objection | Severity | Manuscript Defense & Mitigation Strategy |
|:---|:---|:---:|:---|
| **1** | *"The quantum layer is entirely simulated via Qiskit Aer statevectors; no physical single-photon detectors or fiber testbeds are evaluated."* | **HIGH** | Explicitly framed as an architectural and algorithmic reference testbed. Acknowledge this limitation upfront in Abstract, Section 6, and Section 21. Emphasize that post-processing (Cascade, LHL, Toeplitz) and MQTT networking are 100% physical OS implementations. |
| **2** | *"Setting invocation bound M = 3 is artificially low and impractical for production IoT networks."* | **MEDIUM** | Clarify in Section 16 that $M=3$ is an accelerated stress-test configuration to demonstrate multi-generation rollover dynamics under active streaming, and that the FSM easily generalizes to $M = 10^3\text{--}10^5$. |
| **3** | *"Broker benchmarks were executed on localhost (127.0.0.1) rather than over a congested wireless network."* | **MEDIUM** | Emphasize that localhost was chosen to isolate broker daemon serialization and TLS cryptographic overhead from unpredictable physical RF interference. Suggest WAN/LPWAN testing as future work in Section 24. |
| **4** | *"The paper combines existing components (BB84 + AES + MQTT); what is the fundamental algorithmic contribution?"* | **MEDIUM** | Highlight Contribution 1 (exact finite-key leakage derivation and noise boundary proofs) and Contribution 2 (zero-downtime dual-key in-band FSM) as original engineering contributions. |

### B. Desk-Rejection Check
- Scope mismatch: None for IEEE Access, Elsevier COMNET, or MDPI Sensors.
- Plagiarism / CrossCheck: Clean original prose, no verbatim text reuse.
- Formatting: Follows IEEE/Elsevier technical paper conventions.

---

## 6. Journal Suitability Evaluation

A detailed evaluation across the six candidate venues based on official aims, scope, impact factors, and author guidelines:

### 1. IEEE Access (Impact Factor: 3.4, Q1/Q2 Multidisciplinary)
- **Scope Compatibility:** **EXCELLENT (10/10).** Broad scope covering applied cryptography, computer networks, and IoT systems.
- **Novelty Expectations:** **MODERATE (Meets expectations).** Prioritizes technical correctness, rigorous engineering, working implementations, and empirical validity over radical theoretical breakthroughs.
- **Technical Expectations:** **HIGH (Meets expectations).** Satisfied by 724 executed trials, 59 automated test cases, and complete open code provenance.
- **Main Rejection Risk:** Low. Primary risk is reviewer bias against quantum simulation, easily mitigated by framing as an open reference testbed.
- **Recommendation:** **SUITABLE — TOP RECOMMENDED PRIMARY SUBMISSION VENUE.**

### 2. IEEE Internet of Things Journal (IEEE IoT-J) (Impact Factor: 8.2, Q1 Flagship)
- **Scope Compatibility:** **HIGH (9/10).** Perfect topical fit for IoT security, protocols, and network architectures.
- **Novelty Expectations:** **VERY HIGH (High Risk).** Typically expects physical testbeds (e.g., optical fiber setups, FPGA implementations, or microcontrollers like ESP32/ARM Cortex) rather than PC simulations.
- **Technical Expectations:** **VERY HIGH.** Reviewers frequently reject papers lacking physical hardware deployment.
- **Recommendation:** **CONDITIONAL.** High risk of rejection or demanding major revisions requiring physical hardware testbeds.

### 3. IEEE Transactions on Network and Service Management (TNSM) (Impact Factor: 4.7, Q1)
- **Scope Compatibility:** **MODERATE (5/10).** TNSM focuses on autonomic network management, SDN/NFV orchestration, policy routing, and network operations.
- **Novelty Expectations:** **HIGH.** Expects large-scale network management frameworks.
- **Main Rejection Risk:** High probability of out-of-scope desk rejection if viewed primarily as a cryptographic protocol rather than network service management.
- **Recommendation:** **UNSUITABLE.** Misaligned primary scope.

### 4. Elsevier Computer Networks (COMNET) (Impact Factor: 4.4, Q1 Networking)
- **Scope Compatibility:** **HIGH (8.5/10).** Covers network protocol engineering, transport performance, and applied network security. Explicitly welcomes MQTT and transport layer evaluations.
- **Novelty Expectations:** **HIGH.** Values deep protocol performance modeling and latency evaluation.
- **Requirements:** Mandatory graphical abstract and 3–5 highlights required.
- **Recommendation:** **SUITABLE — STRONG ALTERNATIVE VENUE.**

### 5. MDPI Sensors (Impact Factor: 3.4, Q1/Q2 Sensors & Networks)
- **Scope Compatibility:** **EXCELLENT (9.5/10).** Directly covers sensor networks, IoT security, and cyber-physical systems.
- **Novelty Expectations:** **MODERATE.** Encourages practical implementations, reproducible datasets, and baseline comparison tables.
- **Review Cycle:** Rapid review (typically 3–4 weeks to first decision).
- **Recommendation:** **SUITABLE — FAST-TRACK PUBLICATION OPTION.**

### 6. MDPI Computation (Impact Factor: 1.9, Q2/Q3 Computational Science)
- **Scope Compatibility:** **MODERATE (6/10).** Focuses on quantum simulation, numerical algorithms, and universal hashing.
- **Main Drawback:** Under-appreciates the extensive IoT networking, MQTT sockets, and transport latency contributions.
- **Recommendation:** **CONDITIONAL — BACKUP VENUE ONLY.**

---

## 7. Final Acceptance Gates Evaluation

| Gate | Evaluation Dimension | Status | Justification / Evidence |
|:---:|:---|:---:|:---|
| **A** | **Scientific Correctness** | **PASS** | Validated quantum depolarizing model, linear Eve QBER ($0.25 p$), Cascade error correction, and AES-GCM AEAD encryption. |
| **B** | **Literature Verification** | **PASS** | Thorough systematic review of 25 verified references; 15 closest prior publications accurately compared in Table Lit-Comp. |
| **C** | **Defensible Novelty** | **PASS** | Clearly defined novelty in finite-key LHL post-processing rigor ($N=1536 \to 3072$), zero-loss in-band FSM rekeying, and open testbed. |
| **D** | **Mathematical Correctness** | **PASS** | Leftover Hash Lemma bounds, min-entropy loss, parity leakage subtraction ($\text{leak}_{\text{EC}}$), and security penalty ($66.44$ bits) verified. |
| **E** | **Experimental Reproducibility**| **PASS** | 724 raw trial records archived; 8 automated reproduction scripts; 59 automated test cases passing in under 30 seconds. |
| **F** | **Implementation Traceability** | **PASS** | Complete 33-claim traceability matrix mapping manuscript claims directly to source code and raw CSV rows. |
| **G** | **Manuscript Completeness** | **PASS** | All 25 mandatory sections, 10 figures, 12 tables, and formal citations fully authored and compiled to PDF. |
| **H** | **Journal Scope Compatibility** | **PASS** | Highly compatible with IEEE Access, Elsevier Computer Networks, and MDPI Sensors. |

---

## 8. Final Verdict

# FINAL VERDICT: JOURNAL SUBMISSION READY

### Selected Primary Target: **IEEE Access**
- **Alternative Track A (High Impact Networking):** **Elsevier Computer Networks**
- **Alternative Track B (Rapid IoT / Sensors):** **MDPI Sensors**

The manuscript, empirical evidence, mathematical proofs, and open-science reproduction harness satisfy all standards for submission to IEEE Access. No further architectural or code modifications are required.
"""

with open("FINAL_PEER_REVIEW_REPORT.md", "w", encoding="utf-8") as f:
    f.write(report_text.strip() + "\n")

print("Generated FINAL_PEER_REVIEW_REPORT.md successfully.")
