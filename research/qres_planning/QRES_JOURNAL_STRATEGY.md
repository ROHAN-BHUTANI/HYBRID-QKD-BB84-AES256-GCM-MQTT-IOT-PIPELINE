# JOURNAL TARGET EVALUATION AND SUBMISSION STRATEGY: Q-RES
## Rigorous Venue Audit, Reviewer Expectations, Scope Alignment, and Desk-Rejection Triggers

**Document ID:** QRES-JOURNAL-STRAT-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Investigator Role:** Independent Journal Reviewer & Academic Publishing Strategist  
**Status:** Planning & Feasibility Deliverable 9  

---

## 1. Executive Editorial Assessment

The greatest strategic risk for this manuscript is a **scope-venue mismatch**:
- Submitting a software-simulated QKD pipeline to a **pure physics or optical engineering journal** (e.g., *Physical Review Applied*, *Optica*, *IEEE JSTQE*) will trigger an immediate **desk rejection within 48 hours** because it lacks physical photonics hardware (lasers, single-photon avalanche diodes, fiber spools).
- Submitting to a **pure theoretical cryptography venue** (e.g., *CRYPTO*, *EUROCRYPT*, *IEEE Transactions on Information Theory*) will trigger rejection because BB84, Cascade, and the Leftover Hash Lemma are established theoretical constructs; no new mathematical theorem is proven.
- Therefore, this manuscript **must be targeted at applied computer networks, IoT communications, and cyber-physical systems security journals**. In these venues, the manuscript is evaluated on its **systems architecture, network transport performance, empirical rigor over real OS sockets, and protocol resilience under realistic traffic and attack conditions**.

---

## 2. Granular Venue-by-Venue Audit

```
+-------------------------------------------------------------------------------------------------------------------------------+
|                                    JOURNAL TARGET COMPARATIVE AUDIT MATRIX                                                    |
+--------------------------+---------------------+-------------------+------------------+-------------------+-------------------+
| Metric / Attribute       | IEEE IoT-J          | IEEE TNSM         | IEEE Access      | Elsevier COMNET   | ACM TCPS          |
+--------------------------+---------------------+-------------------+------------------+-------------------+-------------------+
| Impact Factor (Approx.)  | 8.2 (Clarivate)     | 4.7 (Clarivate)   | 3.4 (Clarivate)  | 4.4 (Clarivate)   | 2.8 (Clarivate)   |
| Format                   | Hybrid (Sub/OA)     | Hybrid (Sub/OA)   | Gold Open Access | Hybrid (Sub/OA)   | Hybrid (Sub/OA)   |
| Publishing Cost (APC)    | $0 (Traditional Sub)| $0 (Traditional)  | ~$1,995 USD      | $0 (Traditional)  | $0 (Traditional)  |
| Review Timeline (1st dec)| 3 - 5 months        | 3 - 6 months      | 4 - 6 weeks      | 2 - 4 months      | 3 - 5 months      |
| Receptivity to Sim QKD   | Moderate            | Moderate-High     | VERY HIGH        | High              | Moderate-High     |
| Reviewer Rigor Demanded  | Extremely High      | Very High         | Moderate         | High              | High              |
| Desk-Reject Risk         | HIGH (if baseline   | MODERATE (requires| LOW (if fully    | MODERATE (requires| MODERATE (requires|
|                          | comparison is weak) | network metrics)  | reproducible)    | IoT testbed data) | real-time models) |
| Feasibility Score (1-10) | 6.5 / 10            | 7.5 / 10          | 9.0 / 10         | 8.0 / 10          | 7.0 / 10          |
+--------------------------+---------------------+-------------------+------------------+-------------------+-------------------+
```

---

## 3. In-Depth Venue Analysis

### 3.1 Venue 1: IEEE Internet of Things Journal (IEEE IoT-J)
* **Publisher:** IEEE  
* **Focus & Scope:** Premier journal dedicated to IoT system architecture, communication protocols, sensor networks, and IoT cybersecurity.
* **Why It Fits:** IoT-J published the foundational paper on Markovian QKD key pools by *Sun, Zhang, & He (2023)*. Our work directly addresses the empirical systems implementation gap left open by Sun et al.
* **Reviewer Profile:** Senior IoT network researchers, sensor protocol designers, applied cryptographers.
* **Reviewer Expectations:**
  - Strict empirical comparison against classical and post-quantum baselines (e.g., PSK, ML-KEM-512, DSEKP).
  - High-frequency traffic characterization (50–100 Hz streams).
  - Demonstration over native operating system sockets connected to production brokers (Eclipse Mosquitto).
* **Fatal Desk-Rejection Triggers:**
  - Lack of hardware deployment: Reviewers may ask, *"Why was this not executed on an embedded Raspberry Pi or ESP32 client?"*
  - Presenting the work as a "novel quantum cipher" rather than a network protocol systems contribution.
* **Strategic Verdict:** **High-Reach Target.** Viable only if the proposed Q-Res implementation is fully executed with multi-baseline empirical streaming data.

---

### 3.2 Venue 2: IEEE Transactions on Network and Service Management (IEEE TNSM)
* **Publisher:** IEEE Communications Society  
* **Focus & Scope:** Management, orchestration, protocol design, resource allocation, and fault tolerance in communication networks and distributed systems.
* **Why It Fits:** TNSM is the ideal intellectual home for **resource allocation and rate matching between stochastic supply and deterministic demand**. Managing a bounded quantum key reservoir under network jitter and active denial-of-service fits TNSM's core scope perfectly.
* **Reviewer Profile:** Telecommunication network managers, distributed systems engineers, queueing theorists.
* **Reviewer Expectations:**
  - Rigorous mathematical queueing model accompanied by empirical trace validation.
  - Tail latency distributions ($p95, p99$) and buffer occupancy dynamics.
  - Detailed fault recovery analysis under network disconnection and packet reordering.
* **Fatal Desk-Rejection Triggers:**
  - Oversimplified experimental design (e.g., small 8-message toy scripts).
  - Lack of clear service management or resource orchestration metrics.
* **Strategic Verdict:** **Strongest Systems Transaction Target (7.5 / 10).** TNSM reviewers will appreciate the stochastic queueing formulation and reservoir management far more than physics-oriented reviewers.

---

### 3.3 Venue 3: IEEE Access (Special Section on Applied Security / IoT)
* **Publisher:** IEEE  
* **Focus & Scope:** Broad multidisciplinary engineering journal prioritizing practical systems implementations, reproducible open-source software, and comprehensive benchmark characterization.
* **Why It Fits:** IEEE Access routinely publishes end-to-end software simulation architectures integrating Qiskit with network protocols. It explicitly welcomes open-science reproduction packages with complete CSV datasets.
* **Reviewer Profile:** Applied systems researchers, cybersecurity practitioners.
* **Reviewer Expectations:**
  - Fully accessible code repository and dataset.
  - Clean end-to-end pipeline execution with transparent threat modeling.
  - Honest disclosure of software simulation boundaries.
* **Fatal Desk-Rejection Triggers:**
  - Inflated novelty claims (e.g., claiming to have invented an unconditional cipher).
  - Lack of statistical confidence intervals or insufficient sample sizes.
* **Strategic Verdict:** **Primary High-Certainty Target (9.0 / 10).** Turnaround is extremely fast (4–6 weeks to first decision), acceptance probability is very high with the existing empirical depth, but requires an institutional open-access APC (~$1,995 USD).

---

### 3.4 Venue 4: Elsevier Computer Networks (COMNET)
* **Publisher:** Elsevier  
* **Focus & Scope:** Premier archival journal covering computer network protocols, performance evaluation, cyber-physical systems security, and telemetry transport.
* **Why It Fits:** COMNET published numerous foundational studies on MQTT payload security and publish-subscribe key management. It offers a **$0 publishing cost under traditional subscription mode**.
* **Reviewer Profile:** Computer networking professors, protocol performance analysts.
* **Reviewer Expectations:**
  - Deep network-layer profiling (socket buffers, latency CDFs, throughput vs payload size).
  - Reproducible benchmark scripts.
* **Strategic Verdict:** **Best Zero-Cost Archival Target (8.0 / 10).** Ideal if open-access APC funding is unavailable.

---

## 4. Submission Framing and Reviewer Management Strategy

To ensure positive peer reviews and prevent cynical dismissals:

1. **Permanently Ban Misleading Jargon:**
   - Never use: *"unconditional security"*, *"composable quantum-proof security"*, *"physically certified keys"*, or *"invented a new QKD cipher"*.
   - Always use: *"asymptotic Leftover Hash Lemma engineering formulation under symmetric channel assumptions"*, *"software-simulated QKD reference architecture"*, and *"empirical systems characterization"*.
2. **Preempt the "It's Just a Simulation" Criticism in Section I:**
   - In the Introduction, explicitly state: *"While physical optical QKD testbeds validate single-photon physics over dedicated fibers, they frequently operate as closed, proprietary hardware islands that bypass operating system network stacks. This work addresses the complementary systems engineering challenge: characterizing how stochastic quantum key distillation interfaces with native TCP/TLS OS sockets, broker queues, and continuous publish-subscribe telemetry streams."*
3. **Preempt the "Key Pools are Already in ETSI 014" Criticism:**
   - Explicitly cite ETSI GS QKD 014 and clarify: *"While enterprise KMS architectures utilize passive key pools via heavy HTTP/REST interfaces, resource-constrained edge IoT devices cannot support REST middlebox overhead. Q-Res introduces a lightweight, in-band, non-blocking reservoir engine with explicit graceful degradation under active quantum denial-of-service."*

---
*Deliverable 9 complete. Final recommendation and classification follow in Deliverable 10.*
