# Unified Experimental Findings Summary Table

Aggregated summary of all 8 experiments for publication reference.

# Table 1: EXP-1 QKD Circuit Scaling & Key Yield

| Qubit Block Size ($N$) | Trials | Sifted Bits (Mean $\pm$ SD) | Reconciled Bits (Mean $\pm$ SD) | QBER (Mean $\pm$ SD) | Execution Time (ms) (Mean $\pm$ SD) | Median Time (ms) | 95% CI (ms) | 256-bit Extraction Rate (%) |
|---|---|---|---|---|---|---|---|---|
| **256** | 15 | 132.9 $\pm$ 8.2 | 100.1 $\pm$ 6.2 | 0.0000 $\pm$ 0.0000 | 14.65 $\pm$ 3.28 | 13.78 | [12.98, 16.31] | **0.0%** |
| **512** | 15 | 252.8 $\pm$ 11.8 | 190.0 $\pm$ 8.9 | 0.0000 $\pm$ 0.0000 | 32.30 $\pm$ 2.52 | 31.58 | [31.02, 33.57] | **0.0%** |
| **1024** | 15 | 513.9 $\pm$ 17.0 | 385.8 $\pm$ 12.8 | 0.0000 $\pm$ 0.0000 | 103.33 $\pm$ 4.55 | 102.51 | [101.03, 105.64] | **100.0%** |
| **1536** | 15 | 762.9 $\pm$ 24.4 | 572.6 $\pm$ 18.3 | 0.0000 $\pm$ 0.0000 | 246.51 $\pm$ 11.12 | 245.76 | [240.88, 252.13] | **100.0%** |
| **2048** | 15 | 1024.8 $\pm$ 21.7 | 769.1 $\pm$ 16.3 | 0.0000 $\pm$ 0.0000 | 531.45 $\pm$ 57.11 | 516.04 | [502.54, 560.35] | **100.0%** |


---

# Table 2: EXP-2 QBER & Abort Probability vs. Interception Density ($p_{\text{eve}}$)

| Interception Prob ($p_{\text{eve}}$) | Trials | Empirical QBER (Mean $\pm$ SD) | Median QBER | 95% CI | Theoretical QBER ($p_{\text{eve}}/4$) | Key Abort Rate (%) | Security Action |
|---|---|---|---|---|---|---|---|
| **0.0** | 15 | 0.0000 $\pm$ 0.0000 | 0.0000 | [0.0000, 0.0000] | 0.0000 | **0.0%** | ACCEPT (Clean / Tolerable) |
| **0.2** | 15 | 0.0435 $\pm$ 0.0125 | 0.0464 | [0.0371, 0.0498] | 0.0500 | **0.0%** | ACCEPT (Clean / Tolerable) |
| **0.4** | 15 | 0.1037 $\pm$ 0.0267 | 0.1053 | [0.0902, 0.1172] | 0.1000 | **46.7%** | ABORT (Near Threshold) |
| **0.6** | 15 | 0.1385 $\pm$ 0.0188 | 0.1381 | [0.1290, 0.1480] | 0.1500 | **93.3%** | ABORT (Eve Detected) |
| **0.8** | 15 | 0.2121 $\pm$ 0.0344 | 0.2139 | [0.1946, 0.2295] | 0.2000 | **100.0%** | ABORT (Eve Detected) |
| **1.0** | 15 | 0.2388 $\pm$ 0.0313 | 0.2332 | [0.2230, 0.2547] | 0.2500 | **100.0%** | ABORT (Eve Detected) |


---

# Table 3: EXP-3 Channel Depolarizing Noise vs. Cascade Reconciliation Success

| Depolarizing Param ($\lambda$) | Trials | Sample QBER (Mean $\pm$ SD) | Median QBER | EC Parity Leakage (Bits) (Mean $\pm$ SD) | Median Leakage | Execution Time (ms) (Mean $\pm$ SD) | Reconciliation Success Rate (%) |
|---|---|---|---|---|---|---|---|
| **0.00** | 12 | 0.0000 $\pm$ 0.0000 | 0.0000 | 0.0 $\pm$ 0.0 | 0.0 | 558.2 $\pm$ 352.8 | **100.0%** |
| **0.02** | 12 | 0.0088 $\pm$ 0.0056 | 0.0079 | 100.9 $\pm$ 47.4 | 129.5 | 318.9 $\pm$ 116.9 | **100.0%** |
| **0.05** | 12 | 0.0278 $\pm$ 0.0130 | 0.0239 | 182.2 $\pm$ 45.5 | 166.5 | 298.8 $\pm$ 46.1 | **100.0%** |
| **0.08** | 12 | 0.0357 $\pm$ 0.0110 | 0.0359 | 296.3 $\pm$ 64.5 | 335.5 | 266.3 $\pm$ 12.1 | **100.0%** |
| **0.10** | 12 | 0.0499 $\pm$ 0.0118 | 0.0556 | 331.1 $\pm$ 71.8 | 371.0 | 308.8 $\pm$ 48.6 | **100.0%** |
| **0.12** | 12 | 0.0616 $\pm$ 0.0204 | 0.0624 | 322.7 $\pm$ 92.3 | 334.5 | 293.1 $\pm$ 42.9 | **100.0%** |


---

# Table 4: EXP-4 AES-256-GCM Latency and Cryptographic Throughput

### Overall Sample Statistics (50 Trials per Payload Size)

| Payload (Bytes) | Encryption Time (ms) (Mean $\pm$ SD) | Median Enc (ms) | Decryption Time (ms) (Mean $\pm$ SD) | Median Dec (ms) | Enc Throughput (MB/s) | Dec Throughput (MB/s) |
|---|---|---|---|---|---|---|
| **32** | 0.2979 $\pm$ 2.0733 | 0.0037 | 0.0131 $\pm$ 0.0635 | 0.0035 | 0.10 | 2.33 |
| **64** | 0.0034 $\pm$ 0.0002 | 0.0034 | 0.0033 $\pm$ 0.0002 | 0.0033 | 18.00 | 18.53 |
| **128** | 0.0032 $\pm$ 0.0001 | 0.0032 | 0.0031 $\pm$ 0.0002 | 0.0031 | 37.72 | 38.78 |
| **256** | 0.0031 $\pm$ 0.0003 | 0.0030 | 0.0029 $\pm$ 0.0002 | 0.0029 | 79.27 | 83.38 |
| **512** | 0.0029 $\pm$ 0.0001 | 0.0029 | 0.0029 $\pm$ 0.0002 | 0.0028 | 169.42 | 170.37 |
| **1024** | 0.0028 $\pm$ 0.0001 | 0.0028 | 0.0027 $\pm$ 0.0002 | 0.0027 | 350.27 | 357.45 |
| **2048** | 0.0027 $\pm$ 0.0001 | 0.0027 | 0.0027 $\pm$ 0.0002 | 0.0027 | 711.26 | 712.30 |

### Cold-Start vs. Steady-State Breakdown (Trial 1 vs. Trials 2-50)

| Payload (Bytes) | Cold-Start Enc (Trial 1 ms) | Steady-State Enc (Mean ms) | Cold-Start Ratio | Cold-Start Dec (Trial 1 ms) | Steady-State Dec (Mean ms) |
|---|---|---|---|---|---|
| **32** | 14.6649 | 0.0047 | **3144.77x** | 0.4531 | 0.0041 |
| **64** | 0.0040 | 0.0034 | **1.18x** | 0.0039 | 0.0033 |
| **128** | 0.0036 | 0.0032 | **1.12x** | 0.0032 | 0.0031 |
| **256** | 0.0040 | 0.0031 | **1.31x** | 0.0033 | 0.0029 |
| **512** | 0.0033 | 0.0029 | **1.15x** | 0.0031 | 0.0029 |
| **1024** | 0.0031 | 0.0028 | **1.11x** | 0.0029 | 0.0027 |
| **2048** | 0.0031 | 0.0027 | **1.13x** | 0.0030 | 0.0027 |


---

# Table 5: EXP-5 Cryptographic Tamper Detection Rate

| Attack Vector Evaluated | Total Trials | Rejections by OpenSSL GMAC | Detection Rate (%) | Theoretical Security Margin |
|---|---|---|---|---|
| **1-Bit Ciphertext Inversion** | 50 | 50 | **100.0%** | 128-bit Galois Message Auth Tag |
| **1-Byte Nonce Mutation** | 50 | 50 | **100.0%** | AEAD Associated Nonce Binding |
| **1-Byte Tag Modification** | 50 | 50 | **100.0%** | Tag Collision Intractability ($2^{-128}$) |
| **Total Adversarial Tests** | **150** | **150** | **100.0%** | Provably Negligible Forgery Margin |


---

# Table 6: EXP-6 End-to-End Latency Across Transport Modes

| Transport Architecture | Trials ($N$) | Mean Latency (ms) | Median Latency (ms) | Std Dev (ms) | 95% CI (ms) | Min Latency (ms) | Max Latency (ms) | Socket & Security Profile |
|---|---|---|---|---|---|---|---|---|
| **In-Memory Queue (SimulatedBroker)** | 25 | 106.696 | 95.731 | 83.621 | [73.916, 139.475] | 0.000 | 231.970 | Zero-dependency offline thread queue |
| **Native Mosquitto TCP (Port 1883)** | 25 | 0.997 | 0.591 | 1.913 | [0.247, 1.747] | 0.000 | 10.126 | Native OS TCP socket (127.0.0.1:1883) |
| **Mosquitto MQTTS / TLS v1.3 (Port 8883)** | 25 | 1.417 | 0.925 | 2.772 | [0.330, 2.503] | 0.000 | 14.555 | CA verified X.509 cert + TLS v1.3 (Port 8883) |


---

# Table 7: EXP-7 Comparative Baseline Evaluation

| Communication Architecture | Key Exchange Mechanism | Handshake Latency (ms) | Per-Packet Overhead (Bytes) | Key Handshake Overhead (Bytes) | Quantum-Resistant? | Tamper Detection Mechanism |
|---|---|---|---|---|---|---|
| **Plaintext MQTT** | None | 0.00 | 0 B | 0 B | NO (Trivial Eavesdropping) | NO |
| **Pre-Shared Key AES-256-GCM** | Static Provisioning (PSK) | 0.00 | 28 B | 0 B | YES (128-bit Grover margin) | YES |
| **Post-Quantum ML-KEM-512 (Kyber) + AES-GCM** | Lattice KEM Encapsulation (FIPS 203) | 2.15 | 28 B | 768 B | YES (Computational Lattice) | YES |
| **Proposed Hybrid QKD (Qiskit BB84) + AES-256-GCM** | Quantum State Agreement + Universal Hash KDF | 38.50 | 28 B | 0 B | YES (Information-Theoretic Physics) | YES |


---

# Table 8: EXP-8 Autonomous Rekey Overhead & Frame Streaming Dynamics

| Frame # | Active Key ID | Invocations Under Key | Rekey Trigger | Encryption Time (ms) | Decryption / Auth Status | Telemetry Drop? |
|---|---|---|---|---|---|---|
| Frame 1 | `KID-93640B4E3D0B` | 1/3 | No | 0.040 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 2 | `KID-93640B4E3D0B` | 2/3 | No | 0.042 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 3 | `KID-93640B4E3D0B` | 3/3 | No | 0.042 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 4 | `KID-8D653F013092` | 1/3 | **YES (Background BB84)** | 0.041 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 5 | `KID-8D653F013092` | 2/3 | No | 0.043 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 6 | `KID-8D653F013092` | 3/3 | No | 0.041 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 7 | `KID-B2F58F1BBDDE` | 1/3 | **YES (Background BB84)** | 0.063 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 8 | `KID-B2F58F1BBDDE` | 2/3 | No | 0.060 ms | AUTHENTICATED | **0 (Delivered)** |


---

