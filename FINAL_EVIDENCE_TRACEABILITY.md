# Final Master Evidence Traceability Matrix

**Project Identifier:** `MP2026CSE205`  
**Repository:** `ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  
**Commit:** `9ff79bd`  

---

## 1. Master Traceability Matrix

This document maps every primary scientific claim, cryptographic parameter, architectural mechanism, and empirical metric to its exact source-code implementation, automated test, raw dataset, experiment runner, table, and publication figure.

```
+----------------------------------------------------------------------------------------------------------------------------------------+
|                                                      MASTER TRACEABILITY MATRIX                                                        |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| Scientific / System Claim| Source Code Location  | Automated Test Suite  | Raw Data Artifact   | Runner Function   | Visual Artifact   |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **1. BB84 Qiskit Aer**   | `qkd/bb84.py`         | `tests/unit/`         | `exp1_qkd_scaling`  | `run_exp1_qkd_`   | `fig1_qkd_scaling`|
| 1536 Qubits Statevector  | `quantum_circuit.py`  | `test_qkd.py`         | `.csv`              | `scaling()`       | `.png` / `.pdf`   |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **2. Basis Reconciliation| `qkd/bb84.py:75-110`  | `test_qkd.py:`        | `exp1_qkd_scaling`  | `run_exp1_qkd_`   | Table I in        |
| Sifting Efficiency ~50%  |                       | `test_sifting()`      | `.csv`              | `scaling()`       | Manuscript        |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **3. QBER Abort Policy** | `qkd/reconciliation`  | `test_security.py:`   | `exp2_eve_density`  | `run_exp2_eve_`   | `fig2_eve_qber`   |
| Cutoff <= 11.0% Threshold| `.py:45-80`           | `test_eve_abort()`    | `.csv`              | `density()`       | `.png` / `.pdf`   |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **4. Cascade EC**        | `qkd/cascade.py:`     | `test_qkd.py:`        | `exp3_channel_noise`| `run_exp3_channel`| `fig3_channel_`   |
| 4-Pass Binary Search     | `CascadeReconciler`   | `test_cascade()`      | `.csv`              | `_noise()`        | `noise.png/.pdf`  |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **5. Toeplitz Hash PA**  | `qkd/privacy_`        | `test_qkd.py:`        | `exp1_qkd_scaling`  | `run_exp1_qkd_`   | Table I &         |
| 2-Universal GF(2) Matrix | `amplification.py`    | `test_toeplitz()`     | `.csv`              | `scaling()`       | Section V-D       |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **6. Leftover Hash Lemma**| `experiments/runners/`| `test_qkd.py:`        | `exp1_qkd_scaling`  | `finite_key_`     | Section V-D &     |
| Bound: N=1536 Minimum    | `finite_key_derivation`| `test_finite_bounds()`| `.csv`              | `derivation.py`   | Table I           |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **7. AES-256-GCM AEAD**  | `crypto/aes_gcm.py:`  | `tests/unit/`         | `exp4_crypto_`      | `run_exp4_crypto_`| `fig4_crypto_`    |
| 96b Nonce, 128b Tag      | `AESGCMCipher`        | `test_crypto.py`      | `throughput.csv`    | `throughput()`    | `throughput.png`  |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **8. Nonce Anti-Replay** | `cloud_receiver/`     | `test_security.py:`   | `exp5_tamper_`      | `run_exp5_tamper_`| Table V in        |
| Counter Monotonicity     | `receiver.py:120-155` | `test_replay_attack()`| `detection.csv`     | `detection()`     | Manuscript        |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **9. Tamper Detection**  | `crypto/aes_gcm.py`   | `test_security.py:`   | `exp5_tamper_`      | `run_exp5_tamper_`| Table V &         |
| 100% GMAC Trap (150/150) | `receiver.py:160-190` | `test_tamper()`       | `detection.csv`     | `detection()`     | Section VIII-E    |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **10. Native Mosquitto** | `broker/`             | `tests/integration/`  | `exp6_e2e_`         | `run_exp6_e2e_`   | `fig5_mqtt_`      |
| TCP (1883) & TLS (8883)  | `broker_bridge.py`    | `test_real_mqtt_`     | `latency.csv`       | `latency()`       | `transport_lat.`  |
| QoS 1 Guaranteed Delivery| `mosquitto_secure.conf`| `transport.py`        |                     |                   | `.png` / `.pdf`   |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **11. Autonomous Rekey** | `iot_client/`         | `test_key_lifecycle`  | `exp8_rekey_`       | `run_exp8_rekey_` | `fig6_rekey_`     |
| Limit M=3 Invocations    | `sensor_client.py`    | `.py` (27 tests)      | `overhead.csv`      | `overhead()`      | `dynamics_over.`  |
| Synchronized Receiver    | `receiver.py:210-260` |                       |                     |                   | `.png` / `.pdf`   |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **12. Zero Frame Loss**  | `run_real_mqtt_`      | `test_real_mqtt_`     | `exp8_rekey_`       | `run_real_mqtt_`  | Table VIII &      |
| 8/8 Telemetry Delivered  | `rekey_demo.py`       | `transport.py`        | `overhead.csv`      | `rekey_demo.py`   | `fig6_rekey`      |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **13. SQLite Logging**   | `cloud_receiver/`     | `test_pipeline.py`    | `exp8_rekey_demo`   | `database.py`     | Console &         |
| Schema & Lifecycle Audit | `database.py`         | `test_lifecycle.py`   | `.db`               |                   | Table VIII        |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
| **14. Web Console & APIs**| `dashboard/app.py`   | `test_flask_`         | `iot_cloud.db`      | `dashboard/`      | `dashboard/`      |
| 59 Passing Tests Baseline| `templates/index.html`| `dashboard.py` (10 t) | (Live Queries)      | `app.py`          | UI Console        |
+--------------------------+-----------------------+-----------------------+---------------------+-------------------+-------------------+
```

---

## 2. Experimental Dataset Traceability Details

### EXP-1: QKD Circuit Scaling
- **Claim:** $N=1536$ is the required engineering baseline; $N=256$ and $N=512$ fail 256-bit extraction.
- **Source Code:** `qkd/bb84.py`, `qkd/privacy_amplification.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp1_qkd_scaling()`
- **Raw File:** `experiments/raw_results/exp1_qkd_scaling.csv` (75 rows)
- **Figure:** `experiments/plots/fig1_qkd_scaling.png` & `.pdf`
- **Manuscript:** Section VIII-A, Table I

### EXP-2: Eavesdropping Interception
- **Claim:** $\mathbb{E}[\text{QBER}] = p_{\text{eve}}/4$; aborts when QBER exceeds 11.0%.
- **Source Code:** `qkd/bb84.py::simulate_eve_intercept_resend()`
- **Runner:** `experiments/runners/run_experiments.py::run_exp2_eve_density()`
- **Raw File:** `experiments/raw_results/exp2_eve_density.csv` (90 rows)
- **Figure:** `experiments/plots/fig2_eve_qber.png` & `.pdf`
- **Manuscript:** Section VIII-B, Table II

### EXP-3: Depolarizing Channel Noise
- **Claim:** Cascade reconciles up to $\lambda = 0.12$; parity leakage limits 256-bit extraction to $\lambda \le 0.08$.
- **Source Code:** `qkd/quantum_circuit.py`, `qkd/cascade.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp3_channel_noise()`
- **Raw File:** `experiments/raw_results/exp3_channel_noise.csv` (72 rows)
- **Figure:** `experiments/plots/fig3_channel_noise.png` & `.pdf`
- **Manuscript:** Section VIII-C, Table III

### EXP-4: AES-256-GCM Throughput & Latency
- **Claim:** Steady-state encryption takes $2.7$ to $3.7\,\mu\text{s}$, achieving $712.7\text{ MB/s}$; initial 32B cold-start registers $14.66\text{ ms}$.
- **Source Code:** `crypto/aes_gcm.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp4_crypto_throughput()`
- **Raw File:** `experiments/raw_results/exp4_crypto_throughput.csv` (350 rows)
- **Figure:** `experiments/plots/fig4_crypto_throughput.png` & `.pdf`
- **Manuscript:** Section VIII-D, Table IV

### EXP-5: Cryptographic Tamper Detection
- **Claim:** 100% GMAC integrity detection across 150 evaluations (50 trials $\times$ 3 vectors).
- **Source Code:** `crypto/aes_gcm.py`, `cloud_receiver/receiver.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp5_tamper_detection()`
- **Raw File:** `experiments/raw_results/exp5_tamper_detection.csv` (50 rows, 150 evaluations)
- **Manuscript:** Section VIII-E, Table V

### EXP-6: End-to-End Transport Latency
- **Claim:** Native Mosquitto TCP achieves $0.997\text{ ms}$; TLS achieves $1.417\text{ ms}$; Queue mode averages $106.7\text{ ms}$ due to polling sleep.
- **Source Code:** `broker/broker_bridge.py`, `cloud_receiver/receiver.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp6_e2e_latency()`
- **Raw File:** `experiments/raw_results/exp6_e2e_latency.csv` (75 rows)
- **Figure:** `experiments/plots/fig5_mqtt_transport_latency.png` & `.pdf`
- **Manuscript:** Section VIII-F, Table VI

### EXP-7: Baseline Comparative Evaluation
- **Claim:** Proposed QKD pipeline maintains 28-byte wire overhead on classical IoT frames; ML-KEM-512 introduces 768-byte encapsulation overhead.
- **Source Code:** `run_pipeline.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp7_baseline_comparison()`
- **Raw File:** `experiments/raw_results/exp7_baseline_comparison.csv` (4 rows)
- **Manuscript:** Section VIII-G, Table VII

### EXP-8: Autonomous Rekey Dynamics
- **Claim:** 8 frames transmitted across 3 distinct key IDs with invocation limit $M=3$, 100% authentication, and zero frame drops.
- **Source Code:** `iot_client/sensor_client.py`, `run_real_mqtt_rekey_demo.py`
- **Runner:** `experiments/runners/run_experiments.py::run_exp8_rekey_overhead()`
- **Raw File:** `experiments/raw_results/exp8_rekey_overhead.csv` (8 rows)
- **Figure:** `experiments/plots/fig6_rekey_dynamics_overhead.png` & `.pdf`
- **Manuscript:** Section VIII-H, Table VIII
