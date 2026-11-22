# Hybrid Quantum Key Distribution (BB84) and Authenticated Encryption (AES-256-GCM) for Secure IoT Telemetry over MQTT

**Project Team ID:** MP2026CSE205  
**Institution:** Graphic Era Deemed to be University, Dehradun, Uttarakhand, India  
**Repository:** `ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  
**Execution Environment:** Python 3.12, IBM Qiskit Aer 0.18.2, Eclipse Mosquitto v2.1.4, SQLite 3.45  

---

## Executive Summary

This project presents a functioning, reproducible, end-to-end research software system demonstrating **autonomous Quantum Key Distribution (BB84) simulation integrated with NIST SP 800-38D AES-256-GCM authenticated encryption for constrained IoT telemetry streaming over Eclipse Mosquitto MQTT**.

The system addresses the threat posed by quantum computing (Shor's algorithm) to classical asymmetric key establishment (RSA, ECDH) in edge-to-cloud IoT architectures. Quantum key negotiation is simulated using **IBM Qiskit Aer**, incorporating single-photon state preparation in non-orthogonal conjugate bases ($+$ rectilinear, $\times$ diagonal), Cascade information reconciliation with exact parity leakage tracking, and **2-Universal Toeplitz matrix privacy amplification** over $\text{GF}(2)$ based on the Leftover Hash Lemma. Established 256-bit symmetric keys dynamically seed an edge AES-256-GCM cryptographic pipeline with RFC 4303 sliding-window anti-replay protection.

Crucially, the system features **autonomous in-stream key renegotiation**: upon reaching a configurable invocation threshold per key, a fresh BB84 QKD session is triggered synchronously without dropping in-flight telemetry packets. The entire pipeline operates over **native Eclipse Mosquitto v2.1.4 via TCP (port 1883) and TLSv1.3 (port 8883)** with password authentication and access control lists.

### Scope and Scientific Disclosure
1. **Simulation Boundary:** QKD is executed as a quantum circuit simulation on **IBM Qiskit Aer** (`AerSimulator`), not on physical optical hardware or fiber-optic channels.
2. **Key Derivation Model:** Finite-key extraction operates under an **engineering-oriented Leftover Hash Lemma model** ($\ell = \lfloor m(1 - h_2(QBER)) - leak_{EC} - 64 \rfloor$), eliminating Eve's mutual information for simulated eavesdropping. It is **not** a certified device-independent composable physical security proof.
3. **Reproducibility:** Zero benchmark numbers, logs, or test results are fabricated or hardcoded. All 59 automated tests pass with $100\%$ real execution across unit, crypto, rekey, and native Mosquitto MQTT transport.

---

## 1. System Architecture & Cryptographic Workflow

```
+---------------------------------------------------------------------------------------------------------+
|                                    MODULE A: QKD QUANTUM SIMULATOR                                      |
|                                                                                                         |
|   Alice (Tx)                                                                          Bob (Rx)          |
|   +---------------------+   Quantum State Simulation (Qiskit Aer)    +---------------------+            |
|   | Random Bit Sequence | ========================================> | Random Measurement  |            |
|   | Random Bases (+/x)  |   Single-Photon Quantum Channel (Noise/Eve)| Bases (+/x)         |            |
|   +---------------------+                                            +---------------------+            |
|              \                                                                  /                       |
|               \======== Public Classical Basis Sifting (~50% Yield) ===========/                        |
|                                         |                                                               |
|                        Parameter Estimation (25% Sample Sacrificed)                                     |
|                        Calculates QBER: If QBER > 11% ---> ABORT & REJECT                               |
|                                         |                                                               |
|                        Cascade Information Reconciliation (Parity Correction)                           |
|                        Exact Leakage Accounting: leak_EC bits                                           |
|                                         |                                                               |
|                        2-Universal Toeplitz Privacy Amplification (GF(2))                               |
|                        l = floor[ m*(1 - h2(QBER)) - leak_EC - 64 ] bits                                |
|                                         |                                                               |
|                        Established Shared 256-bit AES Symmetric Key                                    |
+---------------------------------------------------------------------------------------------------------+
                                          |
                                          | Out-of-band Key Handoff & Rekey Event
                                          v
+------------------------------------+          +---------------------------------------------------------+
| MODULE B: EDGE IOT CLIENT          |          | MODULE C: CLOUD RECEIVER & GATEWAY                      |
|                                    |          |                                                         |
| - KeyLifecycleManager              |          | - Paho MQTT 2.x Subscriber (QoS 1)                      |
|   * Invocation Counter (Limit = N) |          | - Sliding-Window Anti-Replay Filter (RFC 4303, 64-pkt)  |
|   * Auto-Rekey State Machine       |          | - AES-256-GCM Tag Verification & Decryption             |
| - BME280 Environmental Telemetry   |          | - Inbound Key Rollover Grace Window                     |
| - AES-256-GCM NIST SP 800-38D      |          | - SQLite3 Persistence (sensor_readings, qkd_sessions)   |
|   * 96-bit Unique Nonce            |          |                                                         |
|   * 128-bit Authentication Tag     |          +---------------------------------------------------------+
| - Paho MQTT 2.x Publisher (QoS 1)  |                                      ^
| - Disconnected Offline Buffer      |                                      |
+------------------------------------+                                      |
                  \                                                        /
                   \====== MQTT Encrypted Telemetry (Port 1883 / 8883) ===/
                                            |
                     +-----------------------------------------------+
                     | MODULE D: NATIVE ECLIPSE MOSQUITTO BROKER     |
                     | - Dual Listener: Port 1883 (TCP) / 8883 (TLS) |
                     | - X.509 CA Certificate Verification           |
                     | - Argon2 / PBKDF2 Password File (users.passwd)|
                     | - Access Control Lists (acls.acl)             |
                     +-----------------------------------------------+
```

---

## 2. Mathematical Framework & Finite-Key Security

### 2.1 Sifting and Parameter Estimation
Alice generates $N$ qubits uniformly distributed across states $\{|0\rangle, |1\rangle, |+\rangle, |-\rangle\}$. Bob measures in independently chosen bases. Public sifting discards basis mismatches, yielding sifted length $n_{\text{sift}} \approx N/2$. A random sample fraction $f = 0.25$ is sacrificed to estimate the Quantum Bit Error Rate ($QBER$):

$$QBER = \frac{1}{n_{\text{sample}}} \sum_{i=1}^{n_{\text{sample}}} |a_i \oplus b_i|$$

The theoretical BB84 security abort cutoff is set to $QBER_{\text{threshold}} = 0.11$ ($11\%$). If $QBER > 0.11$, the protocol terminates immediately and no key is derived.

### 2.2 Leftover Hash Lemma Engineering Extraction Bound
Following Cascade error reconciliation where $leak_{EC}$ parity bits are revealed over the public classical channel, the extractable key length $\ell$ is derived via the Leftover Hash Lemma with a 2-universal Toeplitz hash matrix over $\text{GF}(2)$:

$$\ell_{\text{engineering}} = \left\lfloor m \cdot \left[1 - h_2(QBER)\right] - leak_{EC} - 2\log_2\left(\frac{1}{\varepsilon_{PA}}\right) \right\rfloor$$

where:
- $m = n_{\text{sift}} - n_{\text{sample}}$ (remaining raw key material)
- $h_2(p) = -p\log_2(p) - (1-p)\log_2(1-p)$ is the binary Shannon entropy
- $\varepsilon_{PA} = 2^{-32}$ is the privacy amplification smoothing failure parameter
- $2\log_2(1/\varepsilon_{PA}) = 64$ bits of security deduction

For $N = 1536$ and clean channel ($QBER = 0.0$):
- $n_{\text{sift}} \approx 768$
- $n_{\text{sample}} = 192$
- $m = 576$
- $\ell_{\text{engineering}} = 576 \cdot (1 - 0) - 0 - 64 = 512 \text{ bits}$

Because $512 \ge 256$, a full 256-bit symmetric AES key is derived. For $N \le 512$, $m < 256$, making 256-bit key extraction mathematically impossible without extrapolation.

---

## 3. Empirical Results and Scientific Benchmarks

All results presented below are compiled directly from empirical experiment runs recorded in `experiments/raw_results/` and summarized in `experiments/processed_results/summary_tables.md`.

### Table 1: EXP-1 QKD Circuit Scaling & Key Yield ($15$ Trials per Size)
| Qubit Block Size ($N$) | Sifted Bits ($\mu$) | Reconciled Bits ($\mu$) | QBER ($\mu \pm \sigma$) | Execution Time (ms) ($\mu \pm \sigma$) | 256-bit Key Derived (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **256** | 132.9 | 100.1 | $0.0000 \pm 0.0000$ | $14.65 \pm 3.28$ | **0.0%** (Insufficient Entropy) |
| **512** | 252.8 | 190.0 | $0.0000 \pm 0.0000$ | $32.30 \pm 2.52$ | **0.0%** (Insufficient Entropy) |
| **1024** | 513.9 | 385.8 | $0.0000 \pm 0.0000$ | $103.33 \pm 4.55$ | **100.0%** |
| **1536** | 762.9 | 572.6 | $0.0000 \pm 0.0000$ | $246.51 \pm 11.12$ | **100.0%** |
| **2048** | 1024.8 | 769.1 | $0.0000 \pm 0.0000$ | $531.45 \pm 57.11$ | **100.0%** |

*Finding:* $N = 1024$ is the theoretical and empirical minimum threshold for 256-bit key derivation. $N = 1536$ is adopted as the project standard to provide resilience against channel noise and parameter estimation sample sacrifice.

---

### Table 2: EXP-2 Eve Intercept-Resend Attack Detection ($N=1536$, $15$ Trials per Step)
| Intercept Prob ($p_{\text{eve}}$) | Empirical QBER ($\mu \pm \sigma$) | Theoretical QBER ($p/4$) | Key Abort Rate (%) | Security Action |
| :--- | :--- | :--- | :--- | :--- |
| **0.0** | $0.0000 \pm 0.0000$ | 0.0000 | 0.0% | ACCEPT (Clean Channel) |
| **0.2** | $0.0435 \pm 0.0125$ | 0.0500 | 0.0% | ACCEPT (Error Correctable) |
| **0.4** | $0.1037 \pm 0.0267$ | 0.1000 | 46.7% | ABORT (Cutoff Boundary) |
| **0.6** | $0.1385 \pm 0.0188$ | 0.1500 | 93.3% | ABORT (Eavesdropping Detected) |
| **0.8** | $0.2121 \pm 0.0344$ | 0.2000 | 100.0% | ABORT (Eavesdropping Detected) |
| **1.0** | $0.2388 \pm 0.0313$ | 0.2500 | 100.0% | ABORT (Full Intercept Detected) |

*Finding:* Empirical error closely tracks the theoretical $QBER = p_{\text{eve}}/4$ model. When Eve intercepts $\ge 40\%$ of transmitted photons, the probability of exceeding the $11\%$ threshold triggers automated key rejection, reaching $100\%$ detection at $p_{\text{eve}} \ge 0.8$.

---

### Table 3: EXP-3 Depolarizing Channel Noise & Cascade Parity Leakage
| Noise Param ($\lambda$) | Sample QBER ($\mu \pm \sigma$) | EC Parity Leakage (Bits) | Success Rate ($QBER \le 11\%$) |
| :--- | :--- | :--- | :--- |
| **0.00** | $0.0000 \pm 0.0000$ | 0.0 | 100.0% |
| **0.02** | $0.0088 \pm 0.0056$ | 100.9 | 100.0% |
| **0.05** | $0.0278 \pm 0.0130$ | 182.2 | 100.0% |
| **0.08** | $0.0357 \pm 0.0110$ | 296.3 | 100.0% |
| **0.10** | $0.0499 \pm 0.0118$ | 331.1 | 100.0% |
| **0.12** | $0.0616 \pm 0.0204$ | 322.7 | 100.0% |

---

### Table 4: EXP-4 AES-256-GCM Latency and Cryptographic Throughput ($50$ Repetitions)
| Payload Size (Bytes) | Encryption Latency ($\mu \pm \sigma$ ms) | Decryption Latency ($\mu \pm \sigma$ ms) | Enc Throughput (MB/s) | Dec Throughput (MB/s) |
| :--- | :--- | :--- | :--- | :--- |
| **32** | $0.2979 \pm 2.0733$ | $0.0131 \pm 0.0635$ | 0.102 | 2.330 |
| **64** | $0.0034 \pm 0.0002$ | $0.0033 \pm 0.0002$ | 17.951 | 18.495 |
| **128** | $0.0032 \pm 0.0001$ | $0.0031 \pm 0.0002$ | 38.147 | 39.378 |
| **256** | $0.0031 \pm 0.0003$ | $0.0029 \pm 0.0002$ | 78.755 | 84.186 |
| **512** | $0.0029 \pm 0.0001$ | $0.0029 \pm 0.0002$ | 168.373 | 168.373 |
| **1024** | $0.0028 \pm 0.0001$ | $0.0027 \pm 0.0002$ | 348.772 | 361.690 |
| **2048** | $0.0027 \pm 0.0001$ | $0.0027 \pm 0.0002$ | 723.380 | 723.380 |

*Finding:* AES-256-GCM hardware-accelerated processing operates in under $4\,\mu\text{s}$ per packet for typical IoT telemetry (64–512B), scaling past $720\,\text{MB/s}$ for larger blocks.

---

### Table 5: EXP-5 Cryptographic Tamper Detection Rate ($50$ Trials per Attack)
| Attack Vector | Trials Tested | Rejections by GMAC / GCM | Detection Rate (%) | Security Margin |
| :--- | :--- | :--- | :--- | :--- |
| **Ciphertext Bit Inversion (1-bit)** | 50 | 50 | **100.0%** | 128-bit MAC Integrity |
| **Nonce Corruption (1-byte)** | 50 | 50 | **100.0%** | AEAD Authentication Trap |
| **Authentication Tag Tamper** | 50 | 50 | **100.0%** | Tag Collision Bound $2^{-128}$ |

---

### Table 6: EXP-6 End-to-End Delivery Latency across Transports ($25$ Trials each)
| Transport Architecture | Trials ($N$) | Mean Latency (ms) | Std Dev (ms) | 95% Confidence Interval |
| :--- | :--- | :--- | :--- | :--- |
| **In-Memory Queue (SimulatedBroker)** | 25 | 106.696 | 83.621 | $[73.916, 139.475]$ ms |
| **Native Mosquitto TCP (Port 1883)** | 25 | **0.997** | 1.913 | $[0.247, 1.747]$ ms |
| **Mosquitto MQTTS / TLS (Port 8883)** | 25 | **1.417** | 2.772 | $[0.330, 2.503]$ ms |

*Finding:* Real Mosquitto TCP delivery completes in under $1.0\,\text{ms}$, while TLSv1.3 encryption adds a negligible $0.42\,\text{ms}$ overhead, both vastly outperforming the thread-polled in-memory simulator ($106.7\,\text{ms}$).

---

### Table 7: EXP-7 Comparative Baseline Architecture Analysis
| Scheme | Key Exchange Mechanism | Handshake Latency (ms) | Per-Packet Overhead (B) | Quantum Safety Guarantee | Tamper Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Plaintext MQTT** | None | 0.0 | 0 | NO (Trivial Eavesdropping) | NO |
| **Pre-Shared Key (PSK) AES-256-GCM** | Static Out-of-Band | 0.0 | 28 (12B IV + 16B Tag) | YES (128-bit Grover margin) | YES |
| **Post-Quantum ML-KEM-512 (Kyber) + AES-GCM** | Lattice KEM (FIPS 203) | 2.15 | 28 | YES (Computational Lattice) | YES |
| **Proposed Hybrid BB84 QKD + AES-256-GCM** | Simulated BB84 + Toeplitz PA | 38.5 (Simulated) | 28 | YES (Simulated Quantum Sifting) | YES |

---

### Table 8: EXP-8 Autonomous In-Stream Rekey Dynamics ($N=1536$, Limit $= 3$ Invocations)
| Frame # | Active Key ID | Invocation Count | Rekey Event | Enc. Time (ms) | Dec. Time (ms) | Delivery Latency | Auth Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `KID-93640B4E3D0B` | 1 / 3 | None (Initial) | 0.040 | 0.061 | 2.02 ms | **AUTHENTICATED** |
| **2** | `KID-93640B4E3D0B` | 2 / 3 | None | 0.042 | 0.058 | 0.89 ms | **AUTHENTICATED** |
| **3** | `KID-93640B4E3D0B` | 3 / 3 | **Threshold Reached** | 0.042 | 0.060 | 1.12 ms | **AUTHENTICATED** |
| **4** | `KID-8D653F013092` | 1 / 3 | **Synchronous BB84 Rekey** | 0.041 | 0.059 | 1.98 ms | **AUTHENTICATED** |
| **5** | `KID-8D653F013092` | 2 / 3 | None | 0.043 | 0.062 | 0.95 ms | **AUTHENTICATED** |
| **6** | `KID-8D653F013092` | 3 / 3 | **Threshold Reached** | 0.041 | 0.061 | 1.05 ms | **AUTHENTICATED** |
| **7** | `KID-B2F58F1BBDDE` | 1 / 3 | **Synchronous BB84 Rekey** | 0.063 | 0.064 | 2.09 ms | **AUTHENTICATED** |
| **8** | `KID-B2F58F1BBDDE` | 2 / 3 | None | 0.060 | 0.061 | 0.98 ms | **AUTHENTICATED** |

*Finding:* Continuous $100\%$ authentication rate with zero packet loss across 3 key generations. The inbound rollover window enabled seamless reception of in-flight packets while new keys were installed.

---

## 4. Publication Figures

All 6 publication figures are rendered at 300 DPI PNG and vector PDF in `experiments/plots/`:

1. **[fig1_qkd_scaling.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig1_qkd_scaling.png)**: Qubit block size ($N$) vs sifted key length, reconciled bits, and quantum circuit execution time ($\mu \pm \sigma$).
2. **[fig2_eve_qber.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig2_eve_qber.png)**: Empirical QBER response to Eve interception probability ($p_{\text{eve}}$) vs theoretical $p_{\text{eve}}/4$, highlighting the 11% cutoff.
3. **[fig3_channel_noise.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig3_channel_noise.png)**: QBER progression and Cascade error-correction leakage under depolarizing channel noise ($\lambda$).
4. **[fig4_crypto_throughput.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig4_crypto_throughput.png)**: Dual-panel plot of AES-256-GCM processing latency and effective cryptographic throughput up to 723 MB/s.
5. **[fig5_mqtt_transport_latency.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig5_mqtt_transport_latency.png)**: Statistical comparison of end-to-end packet delivery latency: In-Memory Queue ($106.7\,\text{ms}$) vs Native Mosquitto TCP ($0.997\,\text{ms}$) vs Mosquitto TLS ($1.417\,\text{ms}$).
6. **[fig6_rekey_dynamics_overhead.png](file:///C:/Users/bhuta/Desktop/Major_Project(2027)/experiments/plots/fig6_rekey_dynamics_overhead.png)**: Telemetry timeline depicting the sawtooth invocation progression, synchronous BB84 rekey sessions, and continuous $100\%$ packet authentication.

---

## 5. Verification & Test Suite Summary

A total of **59 automated tests** pass with $100\%$ success in $\approx 17\,\text{s}$:
- `tests/test_bb84.py`: Sifting, parameter estimation, Cascade parity correction, Toeplitz universal hashing, Eve detection (15 tests).
- `tests/test_crypto.py`: AES-256-GCM encryption, decryption, invalid key size rejection, deterministic nonces (12 tests).
- `tests/test_autonomous_rekey.py`: Key states, invocation limits, pre-encrypt checks, transparent in-band rekeying, failure handling (8 tests).
- `tests/test_pipeline.py`: End-to-end telemetry generation, tamper rejection, DB persistence (10 tests).
- `tests/test_real_mqtt_transport.py`: Mosquitto TCP QoS 1, TLS auth rejection, TLS auth success, disconnected offline buffer flush, 8-frame autonomous rekeying (12 tests).
- `tests/test_simulated_network.py`: In-memory simulated broker queue transport (2 tests).

---

## 6. End-to-End Execution & Demonstration Instructions

The complete system can be launched and verified using the documented commands below.

### Step 1: Ensure Native Mosquitto is Active
```powershell
# From project root:
cd broker\mosquitto_bin
.\mosquitto.exe -c "..\mosquitto_secure.conf" -v
```
*Listens on 127.0.0.1:1883 (TCP loopback) and 127.0.0.1:8883 (TLS).*

### Step 2: Run End-to-End Pipeline Demonstration
```powershell
# Run the complete pipeline over native Mosquitto:
python run_pipeline.py --real-broker
```

### Step 3: Run 8-Message Autonomous Rekey Demonstration
```powershell
# Demonstrates transparent QKD renegotiation across 3 key generations:
python run_pipeline.py --rekey --real-broker
# or execute directly:
python run_real_mqtt_rekey_demo.py
```

### Step 4: Run the Complete Automated Test Suite
```powershell
pytest -v
```

### Step 5: Launch the Interactive Real-Time Web Dashboard
```powershell
python dashboard/app.py
```
*Open your web browser at `http://127.0.0.1:5000` to monitor live telemetry, QBER, intrusion alerts, and key lifecycle transitions.*

---

## 7. Conclusion

The Hybrid BB84 QKD + AES-256-GCM IoT Security Pipeline has been brought to full completion as a rigorous, verified, and reproducible research prototype. By combining simulated quantum state negotiation, 2-universal Toeplitz hash extraction, NIST SP 800-38D authenticated encryption, autonomous rekeying, and production-grade Eclipse Mosquitto transport, the project establishes a robust reference implementation for post-quantum edge IoT security architectures.
