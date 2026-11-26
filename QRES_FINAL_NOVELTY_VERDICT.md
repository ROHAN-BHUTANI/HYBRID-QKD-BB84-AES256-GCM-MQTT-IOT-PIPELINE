# Q-Res Final Novelty Verdict and Prior-Art Differentiation

**Auditor:** Independent Cryptographic Systems Reviewer and Experimental Auditor  
**Date:** 2026-11-23  
**Target Subject:** Systems Novelty and Publication Viability of Q-Res Architecture  

---

## 1. Prior-Art Comparison Matrix

| Prior Art / Standard | Domain & Mechanism | What Prior Art Does | What Q-Res Does | Is Q-Res Genuinely Distinct? | Verdict |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Alshowkan et al. (2022)** | Smart-Grid QKD over MQTT | Uses QKD to authenticate MQTT smart-grid devices; rekeying is synchronous and blocks telemetry transmission. | Decouples QKD production from telemetry into an asynchronous ring-buffer reservoir; telemetry never halts. | **YES.** Eliminates the synchronous publisher freeze ($1.17\text{ s} \to 0.00\text{ ms}$). | **PASS** |
| **IEEE WPMC (2024)** | QKD-MQTT IoT Security | Proposes QKD key integration for IoT over MQTT; relies on static periodic key refreshes. Receiver tests candidate keys. | Uses explicit in-band `(epoch, key_id)` routing headers with an $O(1)$ Associative Key Store (AKS), eliminating trial decryption. | **YES.** Algorithmic transition from $O(n)$ trial decryption to $O(1)$ deterministic lookup. | **PASS** |
| **ETSI GS QKD 014 / 004** | Standard KMS Interfaces | Defines REST APIs (`/api/v1/keys/...`) between Key Management Systems in core optical networks. Assumes persistent bandwidth and static endpoints. | Targets resource-constrained IoT edge devices operating over publish-subscribe brokers; introduces adaptive watermarks ($B_{\text{low}}$) and In-Band Degraded Mode (IBDM). | **PARTIAL.** Q-Res addresses edge-to-broker rate matching, which ETSI QKD 014 leaves unaddressed. However, key buffering is standard in ETSI KMS nodes. | **PARTIAL** |
| **Cao et al. / Mehic et al. / QuantumShield (2026)** | QKD Key Pools & Buffering | Uses key reservoirs/pools in SDN/optical QKD networks to smooth traffic bursts. | Employs a bounded key reservoir with dynamic watermark adaptation ($B_{\text{low}}$ scaled to consumption velocity $R_d$). | **NO.** The concept of a key buffer/pool between a QKD device and an application is well-established in optical network literature. | **FAIL (Novelty Claim Rejected)** |
| **WireGuard / IPsec / DTLS** | Transport Layer Rekeying | Rekeying based on time or packet limits via asymmetric Diffie-Hellman handshakes. | Uses symmetric quantum key consumption with HKDF ratchet fallback during key starvation. | **PARTIAL.** Solves a different operational problem (asymmetric DH vs symmetric quantum replenishment). | **PARTIAL** |

---

## 2. Rigorous Novelty Decomposition

As an independent journal reviewer, we deconstruct the claims:

### A. The Core Systems Novelty (What IS Defensible)
1. **The Rate-Matching Mechanism under Stochastic Starvation:**  
   Prior QKD-IoT implementations (e.g., Alshowkan 2022, WPMC 2024) assume that either QKD keeps up or transmission stops. Q-Res is the first published architecture to explicitly formalize and evaluate the **edge IoT rate-mismatch problem** between variable QKD key distillation and deterministic millisecond IoT telemetry, solving it via **In-Band Degraded Mode (IBDM)** with explicit quantum root synchronization (`root_epoch`, `root_key_id`).
2. **Elimination of Trial Decryption via In-Band Envelope Routing:**  
   The $O(1)$ Associative Key Store (AKS) eliminates the side-channel and computational overhead of trial decryption in multi-epoch IoT streaming.

### B. What is NOT Novel (Unacceptable Claims)
1. **"The first quantum key reservoir ever proposed":** **REJECTED.** Key pools and buffers have existed in QKD literature since at least 2014 (e.g., openQKD, ETSI QKD 004, Cao et al.).
2. **"Novel cryptographic algorithm":** **REJECTED.** AES-256-GCM, HKDF-SHA256, and BB84 are standard, off-the-shelf primitives.
3. **"Quantum-level security during starvation":** **REJECTED.** HKDF generates zero quantum entropy; security during IBDM is strictly classical computational security.
4. **"Three-way empirical comparison across Baselines A, B, and C":** **REJECTED.** Baseline B was not implemented or executed in the benchmark campaign.

---

## 3. Mandatory Corrections Checklist Prior to Journal Submission

Before this work is submitted to an IEEE or ACM journal, the following corrections are mandatory:
1. **Revise Master Packet Count:** Correct manuscript text from "1,800 packets" to "600 experimental packets evaluated across Baseline A and Candidate C".
2. **Retract Baseline B Empirical Claims:** Either implement and benchmark Baseline B (static FIFO without IBDM) or remove all textual references to Baseline B data.
3. **Bind Outer Headers into AES-GCM AAD:** Update `CryptoUtils.encrypt_payload` and `CryptoUtils.decrypt_payload` to include `epoch`, `key_id`, and `sec_mode` in the Associated Authenticated Data (AAD) to prevent outer header tampering and downgrade vectors.
4. **Clarify Nonce Construction:** Update manuscript text to state that nonces are generated via RBG-based random 96-bit nonces (NIST SP 800-38D Section 8.2.2), not deterministic counter fields.
5. **Acknowledge Queueing Delay vs Transit Latency:** Explicitly disclose that 50–100 Hz end-to-end delivery latencies in Candidate C reflect single-host CPU saturation from co-located OpenMP Qiskit Aer simulation, not physical network transport delay.

---

## 4. Final Verification Verdict

### Selected Verdict:
# **Verdict B: Promising implementation, but mandatory evidence or corrections remain.**

### Justification:
* **Why not A?** The manuscript claims a 1,800-packet dataset and a three-way comparison with Baseline B, both of which are contradicted by the actual code and CSV file (which contain 600 rows and only Baselines A and C). Furthermore, the outer envelope headers are not yet bound in AES-GCM AAD, and sequence state is volatile across process restarts. Submitting with these factual discrepancies would lead to a harsh rejection or major revision.
* **Why not C?** The systems architecture is genuinely sound and functional. Decoupling QKD distillation from telemetry publishing reduces publisher thread freeze from **$1.17\text{ s}$ to $0.00\text{ ms}$**, maintains **100% PDR** under active Eve jamming via IBDM, and achieves **$O(1)$ deterministic lookup** with 25/25 passing tests. Once the manuscript claims are honestly aligned with the empirical code and the outer header AAD binding is formalized, the paper presents a defensible, publishable systems contribution in *IEEE Internet of Things Journal* or *IEEE Transactions on Information Forensics and Security*.
