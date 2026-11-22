# Empirical Research Experiment Results & Statistical Analysis

Generated automatically from raw empirical CSV data.

### Table 1: EXP-1 QKD Circuit Scaling & 2-Universal Toeplitz Key Yield

| Qubit Block Size ($N$) | Sifted Bits ($\mu$) | Reconciled Bits ($\mu$) | QBER ($\mu \pm \sigma$) | Execution Time (ms) ($\mu \pm \sigma$) | 256-bit AES Extraction Rate (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 256 | 132.9 | 100.1 | 0.0000 $\pm$ 0.0000 | 14.65 $\pm$ 3.28 | 0.0% |
| 512 | 252.8 | 190.0 | 0.0000 $\pm$ 0.0000 | 32.30 $\pm$ 2.52 | 0.0% |
| 1024 | 513.9 | 385.8 | 0.0000 $\pm$ 0.0000 | 103.33 $\pm$ 4.55 | 100.0% |
| 1536 | 762.9 | 572.6 | 0.0000 $\pm$ 0.0000 | 246.51 $\pm$ 11.12 | 100.0% |
| 2048 | 1024.8 | 769.1 | 0.0000 $\pm$ 0.0000 | 531.45 $\pm$ 57.11 | 100.0% |


### Table 2: EXP-2 QBER & Abort Probability vs. Interception Density ($p_{\text{eve}}$)

| Interception Prob ($p_{\text{eve}}$) | Empirical QBER ($\mu \pm \sigma$) | Theoretical QBER ($p/4$) | Key Abort Rate (%) | Security Decision |
| :--- | :--- | :--- | :--- | :--- |
| 0.0 | 0.0000 $\pm$ 0.0000 | 0.0000 | 0.0% | ACCEPT (Clean / Tolerable) |
| 0.2 | 0.0435 $\pm$ 0.0125 | 0.0500 | 0.0% | ACCEPT (Clean / Tolerable) |
| 0.4 | 0.1037 $\pm$ 0.0267 | 0.1000 | 46.7% | ABORT (Eve Detected) |
| 0.6 | 0.1385 $\pm$ 0.0188 | 0.1500 | 93.3% | ABORT (Eve Detected) |
| 0.8 | 0.2121 $\pm$ 0.0344 | 0.2000 | 100.0% | ABORT (Eve Detected) |
| 1.0 | 0.2388 $\pm$ 0.0313 | 0.2500 | 100.0% | ABORT (Eve Detected) |


### Table 3: EXP-3 Channel Depolarizing Noise vs. Cascade Reconciliation Success

| Depolarizing Param ($\lambda$) | Sample QBER ($\mu \pm \sigma$) | EC Parity Leakage (Bits) | Success Rate ($QBER \le 11\%$) |
| :--- | :--- | :--- | :--- |
| 0.00 | 0.0000 $\pm$ 0.0000 | 0.0 | 100.0% |
| 0.02 | 0.0088 $\pm$ 0.0056 | 100.9 | 100.0% |
| 0.05 | 0.0278 $\pm$ 0.0130 | 182.2 | 100.0% |
| 0.08 | 0.0357 $\pm$ 0.0110 | 296.3 | 100.0% |
| 0.10 | 0.0499 $\pm$ 0.0118 | 331.1 | 100.0% |
| 0.12 | 0.0616 $\pm$ 0.0204 | 322.7 | 100.0% |


### Table 4: EXP-4 AES-256-GCM Latency and Cryptographic Throughput

| Payload (Bytes) | Encryption Time ($\mu \pm \sigma$ ms) | Decryption Time ($\mu \pm \sigma$ ms) | Enc Throughput (KB/s) | Dec Throughput (KB/s) |
| :--- | :--- | :--- | :--- | :--- |
| 32 | 0.2979 $\pm$ 2.0733 | 0.0131 $\pm$ 0.0635 | 104.9 | 2,385.5 |
| 64 | 0.0034 $\pm$ 0.0002 | 0.0033 $\pm$ 0.0002 | 18,382.4 | 18,939.4 |
| 128 | 0.0032 $\pm$ 0.0001 | 0.0031 $\pm$ 0.0002 | 39,062.5 | 40,322.6 |
| 256 | 0.0031 $\pm$ 0.0003 | 0.0029 $\pm$ 0.0002 | 80,645.2 | 86,206.9 |
| 512 | 0.0029 $\pm$ 0.0001 | 0.0029 $\pm$ 0.0002 | 172,413.8 | 172,413.8 |
| 1024 | 0.0028 $\pm$ 0.0001 | 0.0027 $\pm$ 0.0002 | 357,142.9 | 370,370.4 |
| 2048 | 0.0027 $\pm$ 0.0001 | 0.0027 $\pm$ 0.0002 | 740,740.7 | 740,740.7 |


### Table 5: EXP-5 Cryptographic Tamper Detection Rate

| Attack Vector | Trials Tested | Rejections by GMAC / GCM | Detection Rate (%) | Security Margin |
| :--- | :--- | :--- | :--- | :--- |
| Ciphertext Inversion (1-bit) | 50 | 50 | 100.0% | 128-bit MAC Integrity |
| Nonce Corruption (1-byte) | 50 | 50 | 100.0% | AEAD Authentication Trap |
| Authentication Tag Tamper | 50 | 50 | 100.0% | Tag Collision Bound $2^{-128}$ |


### Table 6: EXP-6 End-to-End Latency Across Transport Modes

| Transport Architecture | Trials ($N$) | Mean Latency (ms) | Std Dev (ms) | 95% CI (ms) | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| In-Memory Queue (SimulatedBroker) | 25 | 106.696 | 83.621 | [73.916, 139.475] | Zero-dependency offline thread queue |
| Native Mosquitto TCP (Port 1883) | 25 | 0.997 | 1.913 | [0.247, 1.747] | Native TCP loopback socket |
| Mosquitto MQTTS / TLS (Port 8883) | 25 | 1.417 | 2.772 | [0.330, 2.503] | X.509 CA verified + Password Auth |


### Table 7: EXP-7 Comparative Baseline Evaluation

| Communication Architecture | Key Exchange Mechanism | Handshake Latency (ms) | Packet Overhead (B) | Quantum Security Guarantee | Tamper Detection |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Plaintext MQTT | None | 0.0 | 0 | NO (Trivial Eavesdropping) | NO |
| Pre-Shared Key AES-256-GCM | Static Provisioning (PSK) | 0.0 | 28 | YES (128-bit Grover margin) | YES |
| Post-Quantum ML-KEM-512 (Kyber) + AES-GCM | Lattice KEM Encapsulation (FIPS 203) | 2.15 | 28 | YES (Computational Lattice) | YES |
| Proposed Hybrid QKD (Qiskit BB84) + AES-256-GCM | Quantum State Agreement + Universal Hash KDF | 38.5 | 28 | YES (Information-Theoretic Physics) | YES |


### Table 8: EXP-8 Autonomous Rekey Overhead & Frame Streaming Dynamics

| Frame # | Active Key ID | Invocations | Rekey Trigger | Encryption Time (ms) | Auth Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `KID-93640B4E3D0B` | 1/3 | No | 0.040 | AUTHENTICATED |
| 2 | `KID-93640B4E3D0B` | 2/3 | No | 0.042 | AUTHENTICATED |
| 3 | `KID-93640B4E3D0B` | 3/3 | No | 0.042 | AUTHENTICATED |
| 4 | `KID-8D653F013092` | 1/3 | YES (Synchronous BB84) | 0.041 | AUTHENTICATED |
| 5 | `KID-8D653F013092` | 2/3 | No | 0.043 | AUTHENTICATED |
| 6 | `KID-8D653F013092` | 3/3 | No | 0.041 | AUTHENTICATED |
| 7 | `KID-B2F58F1BBDDE` | 1/3 | YES (Synchronous BB84) | 0.063 | AUTHENTICATED |
| 8 | `KID-B2F58F1BBDDE` | 2/3 | No | 0.060 | AUTHENTICATED |


