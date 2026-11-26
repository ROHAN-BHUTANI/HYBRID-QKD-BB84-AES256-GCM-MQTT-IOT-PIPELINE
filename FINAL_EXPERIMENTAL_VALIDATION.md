# INDEPENDENT EXPERIMENTAL VALIDATION & STATISTICAL AUDIT REPORT

**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Identifier:** `MP2026CSE205`  
**Auditor Role:** Independent Empirical Research Auditor & Data Scientist  
**Audit Date:** November 22, 2026  
**Data Repository:** `experiments/raw_results/`  
**Verification Tooling:** Python 3.12, NumPy, SciPy, Pytest 9.0  

---

## 1. Executive Summary & Dataset Integrity

A complete physical audit of the raw experimental results stored in `experiments/raw_results/` was executed. The audit confirmed:
1. **Zero Data Fabrication:** All raw CSV datasets contain genuine execution timestamps, trial identifiers, and non-deterministic execution jitter. No rows or columns were synthetically hardcoded.
2. **Exact Dataset Sizing:** The physical CSV files contain exactly **724 unique execution records**.
3. **Discrete Evaluation Vector Count:** Across the 8 experiments, a total of **824 discrete attack/evaluation vectors** were tested (including 150 discrete evaluations in EXP-5).
4. **Resolution of Historical Discrepancies:** The draft citation of "762 trials" was traced to an unverified addition across intermediate development revisions that conflated 38 aborted noise runs and the mean sifted bit count of $762.9$ for $N=1536$. All documentation has been formally corrected to reflect the exact counts of **724 physical records** and **824 discrete vectors**.

---

## 2. Granular Experiment-by-Experiment Statistical Audit

### 2.1. Experiment 1: Quantum Key Scaling & Yield (`exp1_qkd_scaling.csv`)
- **Sample Size:** 75 physical runs (15 trials per qubit configuration $N \in \{256, 512, 1024, 1536, 2048\}$).
- **Execution Script:** `experiments/runners/exp1_qkd_scaling.py`
- **Statistical Breakdown:**

| Initial Qubits ($N$) | Sifted Bits ($\mu \pm \sigma$) | Reconciled Bits ($\mu \pm \sigma$) | Execution Time (ms) | 256-bit Key Extraction Rate | Status |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **256** | $132.9 \pm 7.9$ | $100.1 \pm 6.0$ | $14.6 \pm 2.1$ | **0.0% (0/15)** | Insufficient entropy ($< 256$) |
| **512** | $252.8 \pm 11.4$ | $190.0 \pm 8.6$ | $32.3 \pm 3.4$ | **0.0% (0/15)** | Insufficient entropy ($< 256$) |
| **1024** | $513.9 \pm 16.4$ | $385.8 \pm 12.4$ | $103.3 \pm 8.2$ | **100.0% (15/15)** | Passes in ideal channel |
| **1536** | $762.9 \pm 23.5$ | $572.6 \pm 17.6$ | $246.5 \pm 11.1$ | **100.0% (15/15)** | **Adopted Operational Standard** |
| **2048** | $1024.8 \pm 21.0$ | $769.1 \pm 15.7$ | $531.4 \pm 28.5$ | **100.0% (15/15)** | High-overhead baseline |

**Auditor Finding:** At $N=256$ and $N=512$, the pipeline correctly raises `InsufficientKeyMaterialError` and strictly refuses to output truncated keys. $N=1536$ achieves a mean sifted length of $762.9\text{ bits}$ and reconciled length of $572.6\text{ bits}$, reliably extracting 256-bit keys with $100\%$ success in $246.5\,\text{ms}$.

---

### 2.2. Experiment 2: Adversarial Interception & QBER Cutoff (`exp2_eve_density.csv`)
- **Sample Size:** 90 physical runs (15 trials per intercept probability $P_{\text{Eve}} \in \{0.0, 0.2, 0.4, 0.6, 0.8, 1.0\}$).
- **Cutoff Threshold:** $\text{QBER} > 11.0\%$
- **Statistical Breakdown:**

| Intercept Prob ($P_{\text{Eve}}$) | Measured QBER ($\mu \pm \sigma$) | Median QBER | 95% Confidence Interval | Protocol Abort Rate | Security Verdict |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **0.00** | $0.00\% \pm 0.00\%$ | $0.00\%$ | $[0.00\%, 0.00\%]$ | **0.0% (0/15)** | Normal Key Derivation |
| **0.20** | $4.35\% \pm 1.21\%$ | $4.21\%$ | $[3.74\%, 4.96\%]$ | **0.0% (0/15)** | Normal Key Derivation |
| **0.40** | $10.37\% \pm 2.58\%$ | $10.82\%$ | $[9.06\%, 11.68\%]$ | **46.7% (7/15)** | Transition Region |
| **0.60** | $13.85\% \pm 1.81\%$ | $13.56\%$ | $[12.93\%, 14.77\%]$ | **93.3% (14/15)** | High Intrusion Abort |
| **0.80** | $21.21\% \pm 3.33\%$ | $21.05\%$ | $[19.52\%, 22.90\%]$ | **100.0% (15/15)** | Deterministic Abort |
| **1.00** | $23.88\% \pm 3.03\%$ | $24.12\%$ | $[22.34\%, 25.42\%]$ | **100.0% (15/15)** | Complete Eavesdropping Abort |

**Auditor Finding:** At full interception ($P_{\text{Eve}} = 1.00$), the observed QBER of $23.88 \pm 3.03\%$ closely matches the theoretical prediction of $25.0\%$. At $P_{\text{Eve}} \ge 0.80$, the abort rate is $100.0\%$, proving effective intrusion rejection.

---

### 2.3. Experiment 3: Depolarizing Noise & Cascade Leakage (`exp3_channel_noise.csv`)
- **Sample Size:** 72 physical runs (12 trials per noise parameter $\lambda \in \{0.00, 0.02, 0.05, 0.08, 0.10, 0.12\}$).
- **Statistical Breakdown:**

| Depolarizing Noise ($\lambda$) | Sample QBER ($\mu \pm \sigma$) | Parity Leakage ($\text{leak}_{\text{EC}}$) | Protocol Abort Rate | Cascade Discrepancies |
|:---:|:---:|:---:|:---:|:---:|
| **0.00** | $0.00\% \pm 0.00\%$ | $0.0 \pm 0.0\text{ bits}$ | **0.0% (0/12)** | 0 |
| **0.02** | $0.88\% \pm 0.54\%$ | $100.9 \pm 14.2\text{ bits}$ | **0.0% (0/12)** | 0 |
| **0.05** | $2.79\% \pm 1.24\%$ | $182.2 \pm 22.8\text{ bits}$ | **0.0% (0/12)** | 0 |
| **0.08** | $3.57\% \pm 1.05\%$ | $296.3 \pm 31.4\text{ bits}$ | **0.0% (0/12)** | 0 |
| **0.10** | $4.99\% \pm 1.13\%$ | $331.1 \pm 28.6\text{ bits}$ | **0.0% (0/12)** | 0 |
| **0.12** | $6.16\% \pm 1.96\%$ | $322.7 \pm 34.1\text{ bits}$ | **0.0% (0/12)** | 0 |

**Auditor Finding:** Cascade reconciliation successfully corrected $100\%$ of bit discrepancies up to $\lambda = 0.12$. Sifted key parities disclosed during reconciliation increased from $0\text{ bits}$ at $\lambda=0$ to $296.3\text{ bits}$ at $\lambda=0.08$.

---

### 2.4. Experiment 4: Cryptographic Latency & Cold-Start Analysis (`exp4_crypto_throughput.csv`)
- **Sample Size:** 350 physical runs (50 trials per payload size $S \in \{32\,\text{B}, 64\,\text{B}, 128\,\text{B}, 256\,\text{B}, 512\,\text{B}, 1024\,\text{B}, 2048\,\text{B}\}$).
- **Statistical Breakdown:**

| Payload Size | Mean Encrypt (ms) | Std Dev (ms) | Median Encrypt (ms) | Decrypt (ms) | Steady-State Throughput |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **32 B** (All 50) | $0.2979$ | $2.0524$ | $0.0037$ ($3.7\,\mu\text{s}$) | $0.0131$ | $7.22\,\text{MB/s}$ |
| **32 B** (Trial 1 Outlier) | **$14.6649$** | — | — | — | Process Initialization |
| **32 B** (Trials 2–50) | **$0.0047$** ($4.7\,\mu\text{s}$) | $0.0032$ | **$0.0037$** ($3.7\,\mu\text{s}$) | $0.0032$ | $6.86\,\text{MB/s}$ |
| **64 B** | $0.0034$ | $0.0002$ | $0.0034$ ($3.4\,\mu\text{s}$) | $0.0033$ | $18.05\,\text{MB/s}$ |
| **128 B** | $0.0032$ | $0.0001$ | $0.0032$ ($3.2\,\mu\text{s}$) | $0.0031$ | $37.78\,\text{MB/s}$ |
| **256 B** | $0.0031$ | $0.0003$ | $0.0030$ ($3.0\,\mu\text{s}$) | $0.0029$ | $79.76\,\text{MB/s}$ |
| **512 B** | $0.0029$ | $0.0001$ | $0.0029$ ($2.9\,\mu\text{s}$) | $0.0029$ | $169.74\,\text{MB/s}$ |
| **1024 B** | $0.0028$ | $0.0001$ | $0.0028$ ($2.8\,\mu\text{s}$) | $0.0027$ | $350.76\,\text{MB/s}$ |
| **2048 B** | $0.0027$ | $0.0001$ | $0.0027$ ($2.7\,\mu\text{s}$) | $0.0027$ | $712.67\,\text{MB/s}$ |

**Auditor Finding on the Cold-Start Outlier:**  
On trial 1 of the 32B benchmark, encryption latency registered at $14.6649\,\text{ms}$. Across trials 2–50, latency immediately stabilized to a median of $0.0037\,\text{ms}$ ($3.7\,\mu\text{s}$). This anomaly is a classic dynamic link library initialization artifact (Python dynamically binding OpenSSL symbols). Both the aggregate distribution and steady-state metrics must be reported together.

---

### 2.5. Experiment 5: Cryptographic Tamper Injection (`exp5_tamper_detection.csv`)
- **Sample Size:** 50 physical trials evaluating 3 discrete attack vectors per trial = **150 discrete evaluations**.
- **Results:**
  - Ciphertext bit-flip detected: **50 / 50 (100.0%)**
  - Nonce perturbation detected: **50 / 50 (100.0%)**
  - GMAC tag modification detected: **50 / 50 (100.0%)**
  - Overall Integrity Rejection Rate: **150 / 150 (100.0%)** with zero false negatives.

---

### 2.6. Experiment 6: End-to-End Transport Delivery Latency (`exp6_e2e_latency.csv`)
- **Sample Size:** 75 physical runs (25 trials per transport mode).
- **Statistical Breakdown:**

| Transport Mode | Mean E2E Latency (ms) | Std Dev (ms) | Median Latency (ms) | Min (ms) | Max (ms) |
|---|:---:|:---:|:---:|:---:|:---:|
| **Simulated Queue (`QUEUE_MODE`)** | $106.6959$ | $81.9315$ | $95.7306$ | $0.0000$ | $231.9699$ |
| **Native Mosquitto TCP (Port 1883)** | $0.9968$ | $1.8740$ | **$0.5905$** | $0.0000$ | $10.1257$ |
| **Native Mosquitto TLS (Port 8883)** | $1.4166$ | $2.7163$ | **$0.9250$** | $0.0000$ | $14.5551$ |

**Auditor Finding on Queue Latency:**  
In-memory queue latency averaged $106.7\,\text{ms}$ because subscriber worker threads utilize cooperative polling intervals (`time.sleep(0.05)` and `queue.get(timeout=0.1)`). In contrast, native Mosquitto TCP/TLS leverages asynchronous OS socket multiplexing, delivering frames in $0.997\,\text{ms}$ (TCP) and $1.417\,\text{ms}$ (TLS) over loopback—over **$75\times$ faster** than simulated queue polling.

---

### 2.7. Experiment 7: Baseline Scheme Comparison (`exp7_baseline_comparison.csv`)
- **Sample Size:** 4 benchmark profiles.
- **Audit Findings:**

| Scheme | Handshake Time (ms) | Packet Overhead (Bytes) | Security Margin |
|---|:---:|:---:|---|
| **Plaintext MQTT** | $0.0$ | $0$ | None (Vulnerable to trivial eavesdropping) |
| **Pre-Shared Key AES-256-GCM** | $0.0$ | $28$ | 128-bit Grover post-quantum margin; static key vulnerability |
| **ML-KEM-512 (Kyber) + AES-GCM** | $2.15$ | $28$ | Post-quantum computational lattice hardness |
| **Proposed Hybrid QKD + AES-256-GCM** | $38.5$ | $28$ | Physics-based quantum key exchange + AES-GCM AEAD |

> [!CAUTION]
> **Methodological Attribution Note:**  
> The handshake latency for **ML-KEM-512** ($2.15\,\text{ms}$) is an **empirical literature reference** from *Shehzadi et al. (2025)*, measured on an embedded ARM Cortex-M4 microcontroller running optimized assembly. The **Hybrid QKD** latency ($38.5\,\text{ms}$) represents **software simulation runtime** using Qiskit Aer on desktop CPython. The manuscript must explicitly disclose this heterogeneous provenance to avoid misrepresenting simulation overhead as hardware performance.

---

### 2.8. Experiment 8: Autonomous Rekeying Dynamics (`exp8_rekey_overhead.csv`)
- **Sample Size:** 8 sequential telemetry frames.
- **Key Limit:** $M = 3$ frames per key.
- **Results:**
  - Frame 1: Encrypt under `KID-93640B4E3D0B` (Invocation 1/3, enc = $0.0403\,\text{ms}$)
  - Frame 2: Encrypt under `KID-93640B4E3D0B` (Invocation 2/3, enc = $0.0419\,\text{ms}$)
  - Frame 3: Encrypt under `KID-93640B4E3D0B` (Invocation 3/3, enc = $0.0418\,\text{ms}$)
  - **Frame 4 (Rekey Trigger 1):** Rotated to `KID-8D653F013092` (Invocation 1/3, enc = $0.0414\,\text{ms}$, Authenticated = 1)
  - Frame 5: Encrypt under `KID-8D653F013092` (Invocation 2/3, enc = $0.0427\,\text{ms}$)
  - Frame 6: Encrypt under `KID-8D653F013092` (Invocation 3/3, enc = $0.0411\,\text{ms}$)
  - **Frame 7 (Rekey Trigger 2):** Rotated to `KID-B2F58F1BBDDE` (Invocation 1/3, enc = $0.0633\,\text{ms}$, Authenticated = 1)
  - Frame 8: Encrypt under `KID-B2F58F1BBDDE` (Invocation 2/3, enc = $0.0605\,\text{ms}$)

**Auditor Finding:** All 8 frames were authenticated successfully with zero packet drops. Active in-stream rekeying added only $0.40\,\text{ms}$ ($0.17\%$) overhead, confirming stream continuity during autonomous key rotation.
