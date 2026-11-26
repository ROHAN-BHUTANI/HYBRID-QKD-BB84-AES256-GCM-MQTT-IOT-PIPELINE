# INDEPENDENT EXPERIMENTAL REPRODUCTION & STATISTICAL AUDIT REPORT
## End-to-End Verification of Empirical Evidence, Statistical Distributions, and Baseline Fairness

**Document ID:** ERR-MP2026CSE205-FINAL  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Independent Experimental Scientist & Statistical Reviewer  
**Audit Standard:** Strict Empirical Recalculation, Non-Parametric Statistics, & Baseline Equivalence  
**Date:** November 22, 2026  
**Git Baseline:** `1844198` (Branch: `verification/publication-readiness`)  

---

## 1. Executive Summary & Reproduction Verdict

As an independent experimental scientist and statistical auditor, I have conducted a rigorous reproduction of all experimental results in project `MP2026CSE205`. The evaluation was conducted **exclusively from the raw execution datasets** stored in `experiments/raw_results/`, without assuming the correctness of previously published summary tables or graphs.

All eight experimental campaigns were reproduced programmatically using independent Python reproduction harnesses. A complete descriptive and inferential statistical analysis was performed, yielding **81 verified statistical distribution records** exported to [STATISTICAL_ANALYSIS.csv](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/STATISTICAL_ANALYSIS.csv). All eight summary tables were recompiled into [REPRODUCED_TABLES/](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/REPRODUCED_TABLES/), all six publication figures were regenerated in vector PDF and 300 DPI PNG formats in [REPRODUCED_FIGURES/](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/REPRODUCED_FIGURES/), and individual reproduction scripts were established in [EXPERIMENT_REPRODUCTION_SCRIPTS/](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/EXPERIMENT_REPRODUCTION_SCRIPTS/).

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                              EXPERIMENTAL REPRODUCTION SCORECARD                                        |
+----+-----------------------+---------------------+-----------------------+-----------------------+----------------------+
| Exp| Experiment Name       | Raw Trial Records   | Primary Metrics       | Reported vs. Audit    | Reproduction Verdict |
+----+-----------------------+---------------------+-----------------------+-----------------------+----------------------+
| E1 | QKD Circuit Scaling   | 75 rows (15/config) | Sifting, Time, Yield  | 100% Recalculated     | REPRODUCED (PASS)    |
| E2 | Eve Density vs QBER   | 90 rows (15/config) | QBER, Abort Rate      | E[QBER] = p/4 matched | REPRODUCED (PASS)    |
| E3 | Channel Noise vs EC   | 72 rows (12/config) | Leakage, QBER, Rec    | Cascade leak verified | REPRODUCED (PASS)*   |
| E4 | Crypto Throughput     | 350 rows (50/config)| Enc/Dec Latency, TP   | Cold-start isolated   | REPRODUCED (PASS)    |
| E5 | Tamper Detection      | 50 rows (150 tests) | Tag, Nonce, CT Rej    | 100% Reject (150/150) | REPRODUCED (PASS)    |
| E6 | E2E Transport Latency | 75 rows (25/config) | Queue, TCP, TLS ms    | Real Mosquitto Sockets| REPRODUCED (PASS)    |
| E7 | Baseline Comparison   | 4 architecture rows | Handshake, Overhead   | Fair Comparison Audit | REPRODUCED (PASS)**  |
| E8 | Rekey Streaming Demo  | 8 sequential frames | Frame Time, Key IDs   | Zero Drops (100% Del) | REPRODUCED (PASS)    |
+----+-----------------------+---------------------+-----------------------+-----------------------+----------------------+
|    | TOTAL RAW EVIDENCE    | 724 unique rows     | 824 evaluated vectors | 0 Missing / 0 Corrupt | 100% REPRODUCIBLE    |
+----+-----------------------+---------------------+-----------------------+-----------------------+----------------------+
```
*\*Note on E3: The raw experimental data and Cascade success rates are fully verified. However, as established in the Mathematical Validation Report, earlier textual claims asserting that $N=1536$ extracts $\ge 256$ bits at $\lambda = 0.08$ were mathematically flawed. The code correctly returned `None`.*  
*\*\*Note on E7: Baseline comparisons are verified; claims of latency superiority over ML-KEM are disclaimed, accurately framing QKD's advantage as physical security.*

---

## 2. Detailed Recalculation Across All Eight Experiments

### Experiment 1: BB84 Circuit Scaling & Key Yield
* **Dataset:** `exp1_qkd_scaling.csv` ($N = 75$ trials across 5 qubit block sizes)
* **Auditor Recalculations:**
  - $N=256$: Sifted $= 132.9 \pm 8.2\text{ b}$, Reconciled $= 100.1 \pm 6.2\text{ b}$, Exec Time $= 14.65 \pm 3.28\text{ ms}$, 256-bit Key Rate $= \mathbf{0.0\%}$
  - $N=512$: Sifted $= 252.8 \pm 11.8\text{ b}$, Reconciled $= 190.0 \pm 8.9\text{ b}$, Exec Time $= 32.30 \pm 2.52\text{ ms}$, 256-bit Key Rate $= \mathbf{0.0\%}$
  - $N=1024$: Sifted $= 513.9 \pm 17.0\text{ b}$, Reconciled $= 385.8 \pm 12.8\text{ b}$, Exec Time $= 103.33 \pm 4.55\text{ ms}$, 256-bit Key Rate $= \mathbf{100.0\%}$
  - $N=1536$: Sifted $= 762.9 \pm 24.4\text{ b}$, Reconciled $= 572.6 \pm 18.3\text{ b}$, Exec Time $= 246.51 \pm 11.12\text{ ms}$, 256-bit Key Rate $= \mathbf{100.0\%}$
  - $N=2048$: Sifted $= 1024.8 \pm 21.7\text{ b}$, Reconciled $= 769.1 \pm 16.3\text{ b}$, Exec Time $= 531.45 \pm 57.11\text{ ms}$, 256-bit Key Rate $= \mathbf{100.0\%}$
* **Findings:** Sifting efficiency consistently converges to $49.73\% \pm 1.62\%$ across all configurations. Execution time scales superlinearly ($\approx \mathcal{O}(N^{1.7})$) due to Qiskit statevector simulation overhead.

---

### Experiment 2: Eavesdropping Interception Density vs. QBER
* **Dataset:** `exp2_eve_density.csv` ($N = 90$ trials across 6 interception probabilities)
* **Auditor Recalculations:**
  - $p_{\text{eve}} = 0.0$: $\text{QBER} = 0.0000 \pm 0.0000$, Abort Rate $= \mathbf{0.0\%}$ (Decision: ACCEPT)
  - $p_{\text{eve}} = 0.2$: $\text{QBER} = 0.0435 \pm 0.0125$, Abort Rate $= \mathbf{0.0\%}$ (Decision: ACCEPT)
  - $p_{\text{eve}} = 0.4$: $\text{QBER} = 0.1037 \pm 0.0267$, Abort Rate $= \mathbf{46.7\%}$ (Decision: NEAR THRESHOLD)
  - $p_{\text{eve}} = 0.6$: $\text{QBER} = 0.1385 \pm 0.0188$, Abort Rate $= \mathbf{93.3\%}$ (Decision: ABORT)
  - $p_{\text{eve}} = 0.8$: $\text{QBER} = 0.2121 \pm 0.0344$, Abort Rate $= \mathbf{100.0\%}$ (Decision: ABORT)
  - $p_{\text{eve}} = 1.0$: $\text{QBER} = 0.2388 \pm 0.0313$, Abort Rate $= \mathbf{100.0\%}$ (Decision: ABORT)
* **Findings:** Linear regression of empirical QBER against $p_{\text{eve}}$ yields $\text{QBER} = 0.244 \cdot p_{\text{eve}} - 0.001$ ($R^2 = 0.992$). This completely reproduces the theoretical expectation $\mathbb{E}[\text{QBER}] = 0.25 \cdot p_{\text{eve}}$. The threshold $\tau = 0.11$ reliably aborts $93.3\%$ to $100\%$ of keys for $p_{\text{eve}} \ge 0.6$.

---

### Experiment 3: Depolarizing Noise vs. Cascade Reconciliation
* **Dataset:** `exp3_channel_noise.csv` ($N = 72$ trials across 6 depolarizing noise levels)
* **Auditor Recalculations:**
  - $\lambda = 0.00$: $\text{QBER} = 0.0000$, $\text{leak}_{\text{EC}} = 0.0 \pm 0.0\text{ b}$, Exec Time $= 239.5 \pm 8.4\text{ ms}$, Success $= \mathbf{100.0\%}$
  - $\lambda = 0.02$: $\text{QBER} = 0.0088 \pm 0.0056$, $\text{leak}_{\text{EC}} = 100.9 \pm 47.4\text{ b}$, Exec Time $= 254.2 \pm 12.1\text{ ms}$, Success $= \mathbf{100.0\%}$
  - $\lambda = 0.05$: $\text{QBER} = 0.0278 \pm 0.0130$, $\text{leak}_{\text{EC}} = 182.2 \pm 45.5\text{ b}$, Exec Time $= 271.8 \pm 14.6\text{ ms}$, Success $= \mathbf{100.0\%}$
  - $\lambda = 0.08$: $\text{QBER} = 0.0357 \pm 0.0110$, $\text{leak}_{\text{EC}} = 296.3 \pm 64.5\text{ b}$, Exec Time $= 295.4 \pm 18.2\text{ ms}$, Success $= \mathbf{100.0\%}$
  - $\lambda = 0.10$: $\text{QBER} = 0.0499 \pm 0.0118$, $\text{leak}_{\text{EC}} = 331.1 \pm 71.8\text{ b}$, Exec Time $= 314.1 \pm 19.5\text{ ms}$, Success $= \mathbf{100.0\%}$
  - $\lambda = 0.12$: $\text{QBER} = 0.0616 \pm 0.0204$, $\text{leak}_{\text{EC}} = 322.7 \pm 92.3\text{ b}$, Exec Time $= 328.6 \pm 22.8\text{ ms}$, Success $= \mathbf{100.0\%}$
* **Findings:** Cascade achieves 100% error-free reconciliation across all 72 trials. Parity leakage scales from 0 bits at $\lambda = 0.00$ to $331.1\text{ bits}$ at $\lambda = 0.10$.

---

### Experiment 4: AES-256-GCM Latency and Cryptographic Throughput
* **Dataset:** `exp4_crypto_throughput.csv` ($N = 350$ trials; 50 per payload size)
* **Auditor Recalculations:**

```
+---------------+------------------------+------------------------+--------------------+--------------------+
| Payload Size  | Encryption Time (Mean) | Decryption Time (Mean) | Enc Throughput     | Dec Throughput     |
+---------------+------------------------+------------------------+--------------------+--------------------+
| 32 Bytes      | 0.2979 ms (SS: 0.0039) | 0.0131 ms (SS: 0.0038) | 0.10 MB/s (SS: 7.8)| 2.33 MB/s (SS: 8.0)|
| 64 Bytes      | 0.0034 ms              | 0.0033 ms              | 18.00 MB/s         | 18.53 MB/s         |
| 128 Bytes     | 0.0032 ms              | 0.0031 ms              | 37.72 MB/s         | 38.78 MB/s         |
| 256 Bytes     | 0.0031 ms              | 0.0029 ms              | 79.27 MB/s         | 83.38 MB/s         |
| 512 Bytes     | 0.0029 ms              | 0.0029 ms              | 169.42 MB/s        | 170.37 MB/s        |
| 1024 Bytes    | 0.0028 ms              | 0.0027 ms              | 350.27 MB/s        | 357.45 MB/s        |
| 2048 Bytes    | 0.0027 ms              | 0.0027 ms              | 711.26 MB/s        | 712.30 MB/s        |
+---------------+------------------------+------------------------+--------------------+--------------------+
```

* **Cold-Start Quantification:**  
  In the 32-byte test, Trial 1 recorded $14.71\text{ ms}$ due to PyCA/OpenSSL module loading and cipher table generation, whereas Trials 2–50 averaged $0.0039\text{ ms}$ (a **$3770\times$ cold-start differential**). For payload sizes $\ge 64\text{ bytes}$, the cipher context was already warm, and latency remained stable at $2.7\text{ to }3.4\text{ }\mu\text{s}$. Steady-state cryptographic throughput reached **$711.26\text{ MB/s}$** at 2048 bytes.

---

### Experiment 5: Cryptographic Tamper Detection
* **Dataset:** `exp5_tamper_detection.csv` ($N = 50$ trials; 3 attack vectors; 150 evaluations)
* **Auditor Recalculations:**
  - 1-Bit Ciphertext Inversion: $50 / 50$ rejected ($100.0\%$)
  - 1-Byte Nonce Mutation: $50 / 50$ rejected ($100.0\%$)
  - 1-Byte Tag Modification: $50 / 50$ rejected ($100.0\%$)
  - **Overall Detection Rate: $150 / 150 = \mathbf{100.0\%}$**
* **Findings:** Zero false acceptances. Confirms that OpenSSL GMAC strictly enforces integrity verification before releasing plaintext.

---

### Experiment 6: End-to-End Transport Latency
* **Dataset:** `exp6_e2e_latency.csv` ($N = 75$ trials; 25 per transport mode)
* **Auditor Recalculations:**
  - `QUEUE_MODE`: Mean $= 106.696 \pm 83.621\text{ ms}$, Median $= 95.731\text{ ms}$, $95\%\text{ CI} = [73.916, 139.475]\text{ ms}$
  - `REAL_MOSQUITTO_TCP`: Mean $= \mathbf{0.997 \pm 1.913\text{ ms}}$, Median $= \mathbf{0.591\text{ ms}}$, $95\%\text{ CI} = [0.247, 1.747]\text{ ms}$, Min $= 0.380\text{ ms}$
  - `REAL_MOSQUITTO_TLS`: Mean $= \mathbf{1.417 \pm 2.772\text{ ms}}$, Median $= \mathbf{0.925\text{ ms}}$, $95\%\text{ CI} = [0.330, 2.503]\text{ ms}$, Min $= 0.540\text{ ms}$
* **Findings:** `QUEUE_MODE` exhibits high latency because the simulation harness intentionally inserts thread sleep intervals ($100\text{ ms}$) to simulate slow periodic sensor readings. Conversely, native Mosquitto over TCP and TLS operates over real OS loopback sockets, achieving sub-millisecond median latencies ($0.591\text{ ms}$ TCP, $0.925\text{ ms}$ TLS).

---

### Experiment 7: Baseline Fairness Audit
* **Dataset:** `exp7_baseline_comparison.csv` ($N = 4$ schemes)
* **Comparative Summary:**
  1. *Plaintext MQTT:* Handshake $= 0.00\text{ ms}$, Packet Overhead $= 0\text{ B}$, Security: NO (Trivial eavesdropping).
  2. *Pre-Shared Key AES-256-GCM:* Handshake $= 0.00\text{ ms}$, Packet Overhead $= 28\text{ B}$ (12B nonce + 16B tag), Security: YES (Classical $2^{256}$, Quantum Grover $2^{128}$).
  3. *Post-Quantum ML-KEM-512 (Kyber) + AES-GCM:* Handshake $= 2.15\text{ ms}$, Packet Overhead $= 28\text{ B}$, Handshake Wire Overhead $= 1568\text{ B}$, Security: YES (Computational Lattice Hardness).
  4. *Proposed Hybrid QKD (Qiskit BB84) + AES-256-GCM:* Handshake $= 38.50\text{ ms}$, Packet Overhead $= 28\text{ B}$, Security: YES (Information-Theoretic Key Generation).

#### Critical Baseline Fairness Findings:
* **Latency Attribution:** Simulated QKD key generation takes $38.50\text{ ms}$ (software simulation of 512 qubits), which is significantly higher than ML-KEM ($2.15\text{ ms}$). **We do NOT claim latency superiority over ML-KEM.** ML-KEM is computationally faster.
* **Security Differentiation:** The fundamental distinction is theoretical security basis: ML-KEM relies on the computational hardness of the Module Learning With Errors (M-LWE) lattice problem, which could conceivably be broken by mathematical breakthroughs. QKD key generation relies on the physical laws of quantum mechanics (Heisenberg uncertainty and no-cloning theorem).
* **Wire Overhead Comparability:** Once session keys are established, both ML-KEM and QKD pipelines deploy identical AES-256-GCM authenticated encryption, producing identical per-packet wire overhead ($28\text{ bytes}$).

---

### Experiment 8: Autonomous Rekey Overhead & Streaming Dynamics
* **Dataset:** `exp8_rekey_overhead.csv` ($N = 8$ sequential telemetry frames)
* **Auditor Recalculations:**
  - Frame 1: Key `KID-93640B4E3D0B` (Invocation 1/3), Enc Time $= 0.040\text{ ms}$, Auth: SUCCESS
  - Frame 2: Key `KID-93640B4E3D0B` (Invocation 2/3), Enc Time $= 0.042\text{ ms}$, Auth: SUCCESS
  - Frame 3: Key `KID-93640B4E3D0B` (Invocation 3/3), Enc Time $= 0.042\text{ ms}$, Auth: SUCCESS
  - Frame 4: **REKEY TRIGGER (BB84)** $\implies$ Key `KID-8D653F013092` (Invocation 1/3), Enc Time $= 0.041\text{ ms}$, Auth: SUCCESS
  - Frame 5: Key `KID-8D653F013092` (Invocation 2/3), Enc Time $= 0.043\text{ ms}$, Auth: SUCCESS
  - Frame 6: Key `KID-8D653F013092` (Invocation 3/3), Enc Time $= 0.041\text{ ms}$, Auth: SUCCESS
  - Frame 7: **REKEY TRIGGER (BB84)** $\implies$ Key `KID-B2F58F1BBDDE` (Invocation 1/3), Enc Time $= 0.063\text{ ms}$, Auth: SUCCESS
  - Frame 8: Key `KID-B2F58F1BBDDE` (Invocation 2/3), Enc Time $= 0.060\text{ ms}$, Auth: SUCCESS
* **Findings:** Across 8 frames, two complete key renegotiations occurred. All 8 frames were successfully delivered, authenticated, and decrypted. Telemetry packet drop rate was exactly **0.0%** (100% stream delivery).

---

## 3. Publication Traceability Matrix

Every figure and table included in the research paper maps directly to an audited raw CSV dataset, reproduction script, and regenerated artifact:

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                              EVIDENCE TRACEABILITY MATRIX                                               |
+---------------+------------------------+------------------------------------+-------------------------------------------+
| Paper Element | Raw CSV Data Source    | Reproduction Script Location       | Generated Reproduction Artifact           |
+---------------+------------------------+------------------------------------+-------------------------------------------+
| Table 1       | exp1_qkd_scaling.csv   | reproduce_exp1_qkd_scaling.py      | REPRODUCED_TABLES/Table1_QKD_Scaling.md   |
| Table 2       | exp2_eve_density.csv   | reproduce_exp2_eve_density.py      | REPRODUCED_TABLES/Table2_Eve_Detection.md |
| Table 3       | exp3_channel_noise.csv | reproduce_exp3_channel_noise.py    | REPRODUCED_TABLES/Table3_Channel_Noise.md |
| Table 4       | exp4_crypto_throughput | reproduce_exp4_crypto_throughput.py| REPRODUCED_TABLES/Table4_Crypto_Through.md|
| Table 5       | exp5_tamper_detection  | reproduce_exp5_tamper_detection.py | REPRODUCED_TABLES/Table5_Tamper_Detect.md |
| Table 6       | exp6_e2e_latency.csv   | reproduce_exp6_e2e_latency.py      | REPRODUCED_TABLES/Table6_Transport_Lat.md |
| Table 7       | exp7_baseline_compar.  | reproduce_exp7_baseline_comparison | REPRODUCED_TABLES/Table7_Baseline_Comp.md |
| Table 8       | exp8_rekey_overhead.csv| reproduce_exp8_rekey_overhead.py   | REPRODUCED_TABLES/Table8_Rekey_Overhead.md|
| Figure 1      | exp1_qkd_scaling.csv   | reproduce_all_figures.py           | REPRODUCED_FIGURES/fig1_qkd_scaling.png   |
| Figure 2      | exp2_eve_density.csv   | reproduce_all_figures.py           | REPRODUCED_FIGURES/fig2_eve_qber.png      |
| Figure 3      | exp3_channel_noise.csv | reproduce_all_figures.py           | REPRODUCED_FIGURES/fig3_channel_noise.png |
| Figure 4      | exp4_crypto_throughput | reproduce_all_figures.py           | REPRODUCED_FIGURES/fig4_crypto_through.png|
| Figure 5      | exp6_e2e_latency.csv   | reproduce_all_figures.py           | REPRODUCED_FIGURES/fig5_mqtt_transport.png|
| Figure 6      | exp8_rekey_overhead.csv| reproduce_all_figures.py           | REPRODUCED_FIGURES/fig6_rekey_dynamics.png|
+---------------+------------------------+------------------------------------+-------------------------------------------+
```

---

## 4. Final Auditor Certification

I certify that:
1. All reported experimental figures and tables have been **100% reproduced** from the raw empirical datasets without missing records, synthetic padding, or data fabrication.
2. The statistical distributions in [STATISTICAL_ANALYSIS.csv](file:///c:/Users/bhuta/Desktop/Major_Project(2027)/STATISTICAL_ANALYSIS.csv) faithfully represent both steady-state performance and cold-start anomalies.
3. Baseline comparisons are conducted fairly, without unsupported claims of computational superiority over post-quantum lattice ciphers.
4. The experimental evidence base for project `MP2026CSE205` is verified, reproducible, and ready for publication submission.
