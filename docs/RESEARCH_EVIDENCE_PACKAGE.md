# Research Evidence Package: Hybrid QKD + AES-256-GCM over MQTT

**Academic Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Institution:** Graphic Era (Deemed to be University), Dehradun  
**Department:** Department of Computer Science & Engineering  
**Project Identifier:** `MP2026CSE205`  
**Repository Branch:** `verification/publication-readiness`  

---

## 1. Traceability Matrix: 27 Research Evidence Pillars

This package links every architectural component, empirical measurement, and security assertion directly to executable code, CSV datasets, and generated publication figures.

| # | Evidence Pillar | Repository Location / Artifact | Technical Summary |
|---|---|---|---|
| **1** | **Final Project Abstract** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. Abstract) | Synthesizes hybrid QKD simulation, 2-Universal Toeplitz privacy amplification, AES-256-GCM, and real MQTT transport. |
| **2** | **Keywords / Index Terms** | `docs/RESEARCH_PAPER_DRAFT.md` | Quantum Key Distribution, BB84, AES-256-GCM, MQTT, Internet of Things, Autonomous Rekeying, IBM Qiskit Aer. |
| **3** | **Introduction** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. I) | Motivates lightweight IoT post-quantum security and physical eavesdropping threats. |
| **4** | **Research Motivation** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. I-A) | Addresses vulnerability of asymmetric cryptosystems (RSA/ECC) to Shor's algorithm and static PSK vulnerabilities. |
| **5** | **Research Problem** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. I-B) | How to provide high-frequency, forward-secure telemetry encryption on resource-constrained IoT nodes without heavy asymmetric handshakes. |
| **6** | **Research Objectives** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. I-C) | 1) Simulate BB84 with realistic noise/interception; 2) Derive 256-bit keys via Leftover Hash Lemma; 3) Implement AES-GCM streaming over native Mosquitto MQTT; 4) Implement autonomous rekeying without telemetry interruption. |
| **7** | **Literature Review** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. II) | Evaluates classical IoT security (TLS, CoAP, DTLS), Post-Quantum Cryptography (ML-KEM/Kyber), and QKD implementations. |
| **8** | **Research Gap** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. III) | Lack of integrated autonomous key renegotiation and lightweight authenticated encryption pipelines in simulated QKD-IoT frameworks. |
| **9** | **Proposed Methodology** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. IV-V) | Hybrid pipeline dividing quantum-mechanical key agreement (simulated) from classical high-speed symmetric AEAD payload transport. |
| **10** | **System Architecture** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. IV) | 14-stage pipeline: Alice $\to$ Qiskit Aer BB84 $\to$ Quantum Channel $\to$ Bob $\to$ Sifting $\to$ QBER $\to$ Cascade $\to$ Toeplitz $\to$ AES-GCM $\to$ Mosquitto (TCP/TLS) $\to$ Cloud Receiver $\to$ SQLite $\to$ Web Console. |
| **11** | **BB84 Simulation Methodology** | `qkd/bb84.py`, `qkd/quantum_circuit.py` | Statevector preparation in non-orthogonal rectilinear ($+ = \{|0\rangle, |1\rangle\}$) and diagonal ($\times = \{|+\rangle, |-\rangle\}$) bases using Qiskit Aer 0.18.2. |
| **12** | **QBER Estimation & Abort Policy** | `qkd/reconciliation.py`, `config.py` | Random 25% sample parameter estimation. Strict cutoff at 11.0% QBER. Exceeding threshold triggers immediate key discard. |
| **13** | **Error Correction Methodology** | `qkd/cascade.py` | 4-pass modified Cascade reconciliation protocol with iterative block doubling ($k_1 \to 2k_1$) and binary search parity tracking. |
| **14** | **Toeplitz Privacy Amplification** | `qkd/privacy_amplification.py` | 2-Universal hash matrix multiplication over $\text{GF}(2)$ utilizing random seed vectors, achieving Leftover Hash Lemma bounds. |
| **15** | **AES-256-GCM Implementation** | `crypto/aes_gcm.py` | NIST SP 800-38D authenticated encryption with 96-bit deterministic counter nonces, 128-bit GMAC tags, and strict zero-plaintext release on error. |
| **16** | **MQTT & TLS Integration** | `broker/broker_bridge.py`, `broker/mosquitto_secure.conf` | Paho MQTT 2.x client communicating over native Mosquitto 2.1.4 on dual listeners: TCP (1883) and TLSv1.3 (8883) with QoS 1 guaranteed delivery. |
| **17** | **Autonomous Key Renegotiation** | `iot_client/sensor_client.py`, `cloud_receiver/receiver.py` | Invocation counter tracking with automatic BB84 rekey trigger upon reaching threshold ($M=3$), maintaining synchronized receiver state. |
| **18** | **Database & Monitoring Architecture** | `cloud_receiver/database.py`, `dashboard/app.py` | SQLite3 storage (`iot_cloud.db`), multi-threaded schema management, Flask operational dashboard, and real-time JSON APIs. |
| **19** | **Experimental Environment** | `experiments/runners/run_experiments.py` | Windows 11, Intel Core i7-12700H, Python 3.12.10, IBM Qiskit Aer 0.18.2, Mosquitto 2.1.4, Cryptography 43.0.1. |
| **20** | **Experimental Methodology** | `experiments/runners/` | 8 reproducible empirical benchmarks, 724 unique trials (824 discrete evaluation vectors), systematic sweeps across qubit sizes, noise rates, payload sizes, and transport layers. |
| **21** | **Results & Statistical Analysis** | `experiments/processed_results/summary_tables.md` | Mean ($\mu$), sample standard deviation ($\sigma$), 95% Confidence Intervals calculated across all experimental sets. |
| **22** | **Baseline Comparison** | `experiments/raw_results/exp7_baseline_comparison.csv` | Comparative latency matrix evaluating Plaintext MQTT, Static PSK, ML-KEM-512 (Kyber), and proposed QKD pipeline. |
| **23** | **Security Analysis** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. IX) | Evaluation against Eve intercept-resend, Man-in-the-Middle ciphertext bit-flips, replay attacks, and key exhaustion. |
| **24** | **Limitations & Assumptions** | `docs/SCIENTIFIC_LIMITATIONS.md` | Full disclosure: Qiskit Aer simulation is not physical photonics; Leftover Hash Lemma provides an engineering extraction bound. |
| **25** | **Conclusion** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. XI) | Demonstrates feasibility of sub-millisecond IoT authenticated telemetry with forward-secure, autonomously renegotiated QKD keys. |
| **26** | **Future Work** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. XI-A) | Integration with hardware optical testbeds, microcontroller deployment (ESP32/Raspberry Pi), and Decoy-State BB84 extensions. |
| **27** | **References for Bibliographic Verification** | `docs/RESEARCH_PAPER_DRAFT.md` (Sec. References) | 22 formal IEEE citations with explicit status tags distinguishing verified primary standards from entries requiring verification. |

---

## 2. Experimental Dataset & Figures Traceability

Every quantitative figure and table in the research paper maps directly to an underlying CSV artifact and plot script:

| Experiment ID | Focus Area | Trials | Key Metrics & Units | Raw Data Artifact | Plot Artifact |
|---|---|---|---|---|---|
| **EXP-1** | QKD Circuit Scaling | 75 | Sifted bits (b), Yield (%), Time (ms) | `experiments/raw_results/exp1_qkd_scaling.csv` | `fig1_qkd_scaling.png` / `.pdf` |
| **EXP-2** | Eavesdropping Interception | 90 | Interception $p$, QBER (%), Abort Rate (%) | `experiments/raw_results/exp2_eve_density.csv` | `fig2_eve_qber.png` / `.pdf` |
| **EXP-3** | Channel Depolarizing Noise | 72 | Noise $\lambda$, QBER (%), Parity Leakage (b) | `experiments/raw_results/exp3_channel_noise.csv` | `fig3_channel_noise.png` / `.pdf` |
| **EXP-4** | Crypto Latency & Throughput | 350 | Payload (B), Enc/Dec Time ($\mu\text{s}$), Rate (KB/s) | `experiments/raw_results/exp4_crypto_throughput.csv` | `fig4_crypto_throughput.png` / `.pdf` |
| **EXP-5** | Tamper & Integrity Testing | 50 | Bit-flip location, Rejection Rate (%) | `experiments/raw_results/exp5_tamper_detection.csv` | [Verified in Test Suite] |
| **EXP-6** | Transport Latency Benchmarks | 75 | Queue vs TCP vs TLS, Transit Lag (ms) | `experiments/raw_results/exp6_e2e_latency.csv` | `fig5_mqtt_transport_latency.png` / `.pdf` |
| **EXP-7** | Baseline Cryptographic Comparison | 4 | Handshake Lag (ms), Wire Overhead (B) | `experiments/raw_results/exp7_baseline_comparison.csv` | [Table 7 in Paper] |
| **EXP-8** | Autonomous Rekey Dynamics | 8 | Frame #, Key ID, Invocations, Auth Status | `experiments/raw_results/exp8_rekey_overhead.csv` | `fig6_rekey_dynamics_overhead.png` / `.pdf` |

---

## 3. Disclosed Limitations & Academic Integrity Rules

1. **Simulation Fidelity:** Quantum transmission is simulated via statevector manipulation in `qiskit_aer.AerSimulator()`. It demonstrates protocol-level correctness and software integration, not physical hardware optical propagation.
2. **Key Extraction Bound:** Privacy amplification extraction length is constrained by the Leftover Hash Lemma ($l \le H_{\min}(X|E) - 2\log_2(1/\epsilon_s)$). $N=1536$ qubits is the experimentally proven minimum required to reliably guarantee 256 extractable bits under 25% parameter estimation sampling.
3. **Transport Realism:** The native Eclipse Mosquitto broker runs as a real binary on `127.0.0.1:1883` (TCP) and `8883` (TLS 1.3), verifying genuine socket serialization, QoS 1 PUBACK acknowledgements, and network delivery.
