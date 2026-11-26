# PRIORITIZED REGISTER OF UNRESOLVED SCIENTIFIC & PUBLICATION ISSUES

**Project:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Identifier:** `MP2026CSE205`  
**Auditor Role:** Independent Senior Research Scientist & Academic Publication Editor  
**Audit Date:** November 22, 2026  
**Document Purpose:** Definitive Action Plan for Supervisor Review and Journal Submission Preparation  

---

## 1. Issue Prioritization Matrix

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   ISSUE SEVERITY BREAKDOWN                                       │
├───────────┬────────────────────────────────────────┬─────────────┬───────────────────────────────┤
│ Severity  │ Issue Title                            │ Category    │ Journal Reviewer Risk         │
├───────────┼────────────────────────────────────────┼─────────────┼───────────────────────────────┤
│ LEVEL 1   │ 1. In-Process Key Handoff Callback     │ Architecture│ Fatal Flaw if not disclosed   │
│ LEVEL 1   │ 2. Heterogeneous PQC Baseline (EXP-7)  │ Methodology │ Desk Reject / Method Flaw     │
│ LEVEL 2   │ 3. Asymptotic vs Composable PA Bound   │ Cryptography│ Theoretical Rejection         │
│ LEVEL 2   │ 4. Loopback Network Measurement Scope  │ Empirical   │ Empirical Validity Objection  │
│ LEVEL 3   │ 5. Memory Zeroization in CPython       │ Security    │ Technical Inaccuracy          │
│ LEVEL 3   │ 6. Venue Mismatch (IoTJ vs. Access)    │ Strategy    │ Editor Desk Rejection         │
│ LEVEL 4   │ 7. Classical Channel Precondition      │ Theory      │ Clarification Request         │
│ LEVEL 4   │ 8. Bibliographic DOI Completeness      │ Editorial   │ Minor Revision                │
└───────────┴────────────────────────────────────────┴─────────────┴───────────────────────────────┘
```

---

## 2. Granular Issue Profiles & Concrete Remediation

### Issue 1: In-Process Key Handoff Callback (`on_key_rotated`)
* **Severity:** **LEVEL 1 — CRITICAL (FATAL ARCHITECTURAL FLAW IF UNDISCLOSED)**
* **Technical Detail:**  
  In `run_pipeline.py` (lines 101–109) and `sensor_client.py` (lines 80–120), when a key renegotiation occurs at invocation limit $M=3$, Alice's client calls `self._on_key_rotated(new_key_id, new_key_bytes, session_metadata)`. This callback directly executes:
  ```python
  receiver.rotate_key(new_key_id, new_key_bytes, session_meta)
  ```
  While the sensor telemetry packets travel across real Mosquitto network sockets over TCP/TLS, the **key handoff** between Alice and the Cloud Receiver occurs via an **in-process Python callback** in shared process memory.
* **Reviewer Vulnerability:**  
  A cynical reviewer will argue: *"The authors claim an end-to-end distributed system, but the key agreement handoff relies on a local Python memory pointer. How does the receiver get the key if it runs on a remote cloud server?"*
* **Concrete Remediation:**  
  1. The manuscript must explicitly describe this in Section IV (System Architecture) as an architectural boundary of the software prototype.
  2. Clearly state that in a physical field deployment, Alice and Bob each possess local QKD hardware nodes and retrieve symmetric keys via standardized REST APIs (e.g., **ETSI GS QKD 014 / 004**).
  3. Frame the current prototype as validating the **application-layer synchronization state machine and in-band transport protocol**, while abstracting the physical QKD key delivery channel.

---

### Issue 2: Heterogeneous Baseline Comparison in Table 7 (EXP-7)
* **Severity:** **LEVEL 1 — CRITICAL (METHODOLOGICAL COMPARISON FLAW)**
* **Technical Detail:**  
  In `exp7_baseline_comparison.csv` and Table 7 of the manuscript:
  - The handshake latency for **ML-KEM-512** ($2.15\,\text{ms}$) is taken from published literature (*Shehzadi et al., 2025*), measured on an embedded **ARM Cortex-M4 microcontroller running optimized hand-tuned assembly**.
  - The handshake latency for the **Proposed Hybrid QKD** ($38.5\,\text{ms}$) represents **IBM Qiskit Aer statevector circuit simulation running on a desktop Intel Core i7 CPU in CPython**.
* **Reviewer Vulnerability:**  
  Reviewers will immediately criticize comparing an embedded assembly benchmark against a desktop CPython simulation, noting that these evaluate fundamentally different execution paradigms, clock rates, and hardware architectures.
* **Concrete Remediation:**  
  1. In Table 7 and Section VIII-B, explicitly label the provenance of both figures.
  2. Add an explicit methodological caveat: *"The ML-KEM-512 figure reflects physical microcontroller assembly execution from literature, whereas the QKD figure reflects software quantum circuit simulation overhead on desktop CPython. These figures illustrate architectural trade-offs rather than direct hardware-equivalent clock cycles."*
  3. Remove any claims that the software simulation is "comparable in efficiency" to compiled PQC assembly.

---

### Issue 3: Asymptotic Engineering Extraction vs. Composable Finite-Key Proofs
* **Severity:** **LEVEL 2 — HIGH PRIORITY (CRYPTOGRAPHIC ACCURACY)**
* **Technical Detail:**  
  The codebase implements privacy amplification via:
  $$\ell_{\text{engineering}} = \left\lfloor m \cdot [1 - h_2(e_{\text{bit}})] - \text{leak}_{\text{EC}} - 64 \right\rfloor$$
  This formula assumes channel symmetry ($e_{\text{phase}} = e_{\text{bit}}$). In formal composable quantum cryptography (Tomamichel et al., 2012; Renner, 2005), bounding an eavesdropper's smooth min-entropy $H_{\text{min}}^{\epsilon}(X|E)$ against general coherent attacks requires bounding the **phase error rate** ($e_{\text{phase}}$) on the conjugate basis. Because the simulation pools $\mathcal{Z}$ and $\mathcal{X}$ bases during sifting, it measures only the bit error rate.
* **Reviewer Vulnerability:**  
  A quantum cryptography theorist will reject the paper if it claims "composable finite-key security" or "information-theoretically certified keys".
* **Concrete Remediation:**  
  1. Permanently ban the phrases "composable security proof", "certified quantum key", and "unconditional security".
  2. Formally classify the implementation as an **"asymptotic Leftover Hash Lemma engineering formulation under symmetric channel assumptions"**.
  3. Explicitly explain that full composable security requires asymmetric basis segregation ($\mathcal{Z}$ for key derivation, $\mathcal{X}$ for phase error estimation) and decoy-state intensity modulation, which are designated for future hardware testbeds.

---

### Issue 4: Loopback Network Measurement Scope
* **Severity:** **LEVEL 2 — HIGH PRIORITY (EMPIRICAL ACCURACY)**
* **Technical Detail:**  
  All Mosquitto TCP ($0.997\,\text{ms}$) and TLS ($1.417\,\text{ms}$) measurements in EXP-6 were collected over the local operating system loopback interface (`127.0.0.1`).
* **Reviewer Vulnerability:**  
  Reviewers will note: *"Real-world IoT telemetry travels over lossy wireless links (Wi-Fi, 4G/5G, LoRaWAN) subject to jitter, packet retransmissions, and multi-hop routing. Loopback measurements do not reflect real IoT deployment latency."*
* **Concrete Remediation:**  
  1. Clearly state in Section VIII-D that the reported figures represent **baseline socket serialization and local broker processing overhead**, providing a theoretical lower bound.
  2. Frame the comparison between simulated queue ($106.7\,\text{ms}$) and Mosquitto ($0.997\,\text{ms}$) as demonstrating that socket multiplexing avoids thread polling sleeps, rather than claiming a metropolitan-area WAN benchmark.

---

### Issue 5: Physical Memory Key Zeroization in CPython
* **Severity:** **LEVEL 3 — MEDIUM PRIORITY (SYSTEM IMPLEMENTATION LIMITATION)**
* **Technical Detail:**  
  The paper claims "expired keys are expunged from memory". In Python, `bytes` objects are immutable and allocated on the heap. When `sensor.aes_key` is updated, the old `bytes` object remains in memory until garbage collected, and CPython does not zeroize released heap memory blocks.
* **Reviewer Vulnerability:**  
  An embedded systems reviewer will point out that Python cannot guarantee physical memory sanitization against cold-boot or memory-dump attacks.
* **Concrete Remediation:**  
  1. Clarify in Section IX-D that key retirement is enforced **logically** by the state machine and lookup tables (blocking further encryption invocations and rejecting expired key IDs).
  2. Acknowledge that physical memory zeroization (e.g. `sodium_memzero`) requires low-level C firmware on microcontrollers.

---

### Issue 6: Strategic Target Venue Alignment
* **Severity:** **LEVEL 3 — MEDIUM PRIORITY (PUBLICATION STRATEGY)**
* **Technical Detail:**  
  Submitting this manuscript to flagship theoretical transaction journals (*IEEE Internet of Things Journal* or *IEEE Transactions on Network and Service Management*) will almost certainly trigger immediate desk rejection due to the software simulation of QKD and the existence of prior QKD+MQTT papers.
* **Reviewer Vulnerability:**  
  Senior editors will view the paper as an engineering demonstration rather than a fundamental scientific advance in IoT theory.
* **Concrete Remediation:**  
  1. Submit primarily to **IEEE Access** (Open Access, Impact Factor ~3.4), which explicitly prioritizes practical engineering architectures, reproducible open-source software, and comprehensive benchmark data.
  2. Alternatively, target *Elsevier Computer Networks*, *MDPI Sensors*, or premier applied conferences (*IEEE WF-IoT* / *IEEE GLOBECOM*).

---

### Issue 7: Classical Channel Authentication Precondition
* **Severity:** **LEVEL 4 — LOW PRIORITY (THEORETICAL CLARIFICATION)**
* **Technical Detail:**  
  BB84 requires classical channel authentication to prevent basis spoofing. The software simulation assumes channel authenticity implicitly.
* **Concrete Remediation:**  
  Add a concise one-sentence statement in Section IV-A: *"In accordance with standard QKD assumptions, the classical channel for basis reconciliation is assumed to be authenticated; in physical deployments, this is achieved via information-theoretic Wegman-Carter MACs."*

---

### Issue 8: Bibliographic Verification & DOI Completeness
* **Severity:** **LEVEL 4 — LOW PRIORITY (EDITORIAL POLISH)**
* **Technical Detail:**  
  All 26 references in `FINAL_RESEARCH_PAPER.md` must adhere to exact IEEE citation standards with complete author initials, volume/issue numbers, and verified DOIs.
* **Concrete Remediation:**  
  Completed and verified in `FINAL_RESEARCH_PAPER.md` and `FINAL_VERIFIED_LITERATURE_MATRIX.csv`.
