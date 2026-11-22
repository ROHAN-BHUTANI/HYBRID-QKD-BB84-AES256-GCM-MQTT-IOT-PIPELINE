# Hybrid BB84 Quantum Key Distribution and AES-256-GCM for Secure Cloud-Based IoT Communication over MQTT

**Major Project (2026–2027)**  
**Project Team ID:** `MP2026CSE205`  
**Institution:** Department of Computer Science & Engineering, Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Supervisor:** Dr. Bhasker Pant, Professor & Dean (Research)  
**Team Members:** Rohan Bhutani (GE-232023571), Anirudh Panwar (GE-232024218), Shruti Sharma (GE-232023636), Ananya Sharma (GE-232023243)  
**Project Status:** **FORMALLY FROZEN & ACADEMICALLY VALIDATED (59/59 TESTS PASSING)**

---

## 1. Academic Deliverables & Research Package Index

The complete academic package, research paper, empirical reconciliation, literature matrix, and presentation deck are linked below:

| Deliverable Artifact | Description | Format |
|---|---|:---:|
| **[FINAL_RESEARCH_PAPER.md](FINAL_RESEARCH_PAPER.md)** | Full academic manuscript formatted to IEEE transactions/conference specifications | Markdown |
| **[FINAL_RESEARCH_PAPER.pdf](FINAL_RESEARCH_PAPER.pdf)** | Formatted camera-ready academic research paper | PDF (346 KB) |
| **[FINAL_PROJECT_FREEZE_REPORT.md](FINAL_PROJECT_FREEZE_REPORT.md)** | Definitive project completion, test audit, and implementation freeze report | Markdown |
| **[FINAL_EXPERIMENTAL_RESULTS.md](FINAL_EXPERIMENTAL_RESULTS.md)** | Complete empirical results report reconciling all 8 CSV datasets (724 trials, 824 vectors) | Markdown |
| **[FINAL_NOVELTY_ASSESSMENT.md](FINAL_NOVELTY_ASSESSMENT.md)** | Defensible academic novelty positioning, gap analysis, and disclaimed claims | Markdown |
| **[FINAL_LITERATURE_MATRIX.csv](FINAL_LITERATURE_MATRIX.csv)** | Systematic literature comparison matrix across 8 published studies & 15 criteria | CSV |
| **[FINAL_EVIDENCE_TRACEABILITY.md](FINAL_EVIDENCE_TRACEABILITY.md)** | Comprehensive claim-to-code, test, CSV, runner, table, and figure mapping matrix | Markdown |
| **[FINAL_SCIENTIFIC_LIMITATIONS.md](FINAL_SCIENTIFIC_LIMITATIONS.md)** | Rigorous technical boundaries, quantum simulation scope, and threat limitations | Markdown |
| **[FINAL_PRESENTATION.md](FINAL_PRESENTATION.md)** | Complete 19-slide presentation transcript and outline for academic defense | Markdown |

---

## 2. Project Architecture Overview

This project implements a complete, working software prototype combining quantum-safe key distribution with lightweight authenticated symmetric encryption for resource-constrained IoT telemetry:

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                         END-TO-END PIPELINE ARCHITECTURE                         │
└──────────────────────────────────────────────────────────────────────────────────┘

   [Alice (Qiskit)] ────── Qubit Transmission (|0>, |1>, |+>, |->) ──────► [Bob (Qiskit)]
          │                                                                     │
          │                   Optional: Eve Intercept-Resend                    │
          │                   Attack Simulation (QBER ~25%)                     │
          │                                                                     │
          └─────────────► Classical Sifting & QBER Verification ◄───────────────┘
                                        │
                               (QBER <= 11% Cutoff)
                                        │
                         Privacy Amplification (Toeplitz GF(2))
                         (Leftover Hash Lemma Bound: eps = 2^-32)
                                        │
                           Shared 256-bit AES Secret Key
                                        │
         ┌──────────────────────────────┴──────────────────────────────┐
         ▼                                                             ▼
┌──────────────────────────────────┐                       ┌──────────────────────────────────┐
│   Module B: IoT Sensor Client    │                       │    Module C: Cloud Receiver      │
│  - Synthetic Environmental Data  │                       │  - MQTT Telemetry Subscriber     │
│  - AES-256-GCM Encrypt (96b IV)  │                       │  - AES-256-GCM Auth Tag Verify   │
│  - Paho-MQTT Publisher           │                       │  - Decrypt Payload               │
└────────────────┬─────────────────┘                       └─────────────────▲────────────────┘
                 │                                                           │
                 │              ┌─────────────────────────────┐              │
                 └─────────────►│   Module D: MQTT Broker     ├──────────────┘
                                │  (Eclipse Mosquitto TCP/TLS)│
                                └──────────────┬──────────────┘
                                               │
                                               ▼
                                ┌─────────────────────────────┐
                                │   SQLite3 (iot_cloud.db)    │
                                └──────────────┬──────────────┘
                                               │
                                               ▼
                                ┌─────────────────────────────┐
                                │ Module E: Flask Web UI      │
                                │  (Live Sensor Charts & KPIs)│
                                └─────────────────────────────┘
```

---

## 3. Verified System Capabilities & Modules

| Module | Component | File Path | Verified Functionality |
| :--- | :--- | :--- | :--- |
| **Module A** | **BB84 QKD Engine** | `qkd/bb84.py` | Simulates single-photon quantum circuits in **IBM Qiskit Aer**, implements basis sifting, 25% parameter estimation, 11% QBER threshold enforcement, multi-pass **Cascade error correction**, and **2-Universal Toeplitz hash privacy amplification** with Leftover Hash Lemma bounds ($\epsilon_s = 2^{-32}$) to derive a 256-bit symmetric key. |
| **Module B** | **IoT Sensor Client** | `iot_client/sensor_client.py` | Generates environmental telemetry (temperature, humidity, pressure), performs **AES-256-GCM authenticated encryption** with a fresh 96-bit deterministic nonce, and publishes to MQTT. |
| **Module B (Crypto)** | **Cryptographic Utils** | `iot_client/crypto_utils.py` | NIST SP 800-38D compliant AES-256-GCM encryption/decryption, Base64 payload packaging, and tamper detection via 128-bit GMAC tag validation. |
| **Module C** | **Cloud Receiver** | `cloud_receiver/receiver.py` | Subscribes to MQTT topics, verifies 128-bit authentication tags, decrypts payloads, and triggers alerts upon detecting Man-in-the-Middle (MitM) alterations. |
| **Module C (DB)** | **Persistent Storage** | `cloud_receiver/database.py` | SQLite3 database (`database/iot_cloud.db`) storing sensor telemetry, QKD diagnostic audit sessions, and security alerts. |
| **Module D** | **Mosquitto MQTT Broker Bridge** | `broker/broker_bridge.py` | Dual-mode broker: production **Eclipse Mosquitto** daemon over authenticated TCP (port 1883) and TLS v1.3 (port 8883) with QoS 1 verification, plus offline in-memory queue fallback. |
| **Module E** | **Flask Dashboard** | `dashboard/app.py` | Real-time web monitoring interface with live metric cards, sensor telemetry table, security alert logs, and interactive controls to trigger BB84 or packet tampering. |
| **Module F** | **Benchmarking Suite** | `benchmark/runner.py` | Empirical performance profiling across 8 dedicated experimental scripts, producing reconciled datasets across 724 unique trials (824 discrete evaluation vectors). |

---

## 4. Quick Start & Execution Guide

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run Full Regression Test Suite
Runs all 59 passing unit, integration, cryptographic, and transport tests:
```bash
pytest tests/
# Output: 59 passed in ~17s (100% pass rate)
```

### Step 3: Run the End-to-End Pipeline Demo with Autonomous Rekeying
Executes the live telemetry stream over the native Eclipse Mosquitto broker with autonomous key rotation:
```bash
python run_pipeline.py --real-broker --rekey
```
This transmits 8 telemetry frames over TCP port 1883. It autonomously renegotiates and rotates quantum-derived keys at frames 1, 4, and 7 ($M=3$ invocation threshold) with 100% frame delivery and zero message loss.

### Step 4: Launch the Interactive Web Dashboard
```bash
python dashboard/app.py
```
Open your browser to: **`http://127.0.0.1:5000`**

---

## 5. Reconciled Empirical Results Summary

All experimental claims are validated against the 8 raw CSV files in `experiments/raw_results/`:

1. **Total Executions:** **724 unique trials**, evaluating **824 discrete attack/evaluation vectors** across all test conditions with 0 data exclusions.
2. **QKD Scaling & Operational Baseline:**
   - While $N=1024$ initial qubits yields $385.8$ sifted bits in ideal simulation, under realistic channel noise ($\lambda = 0.05$), Cascade reconciliation leaks $182.2\text{ bits}$. After subtracting leakage and the 64-bit Leftover Hash Lemma security parameter ($\epsilon_s = 2^{-32}$), only $139.6\text{ bits} < 256\text{ bits}$ remain.
   - Consequently, **$N=1536$ initial qubits** (yielding $572.6 \pm 8.2$ sifted bits and absorbing up to $296.3\text{ bits}$ of leakage at $\lambda = 0.08$) is established as the **mandatory operational baseline** for noisy environments.
3. **Adversary & Noise Tolerance:**
   - Eve intercept-resend attack triggers protocol abort at $P_\text{Eve} \ge 0.50$ ($\text{QBER} > 11\%$). At full interception ($P_\text{Eve} = 1.0$), $\text{QBER} = 25.04 \pm 2.87\%$, yielding a **100.0% abort rate**.
   - Depolarizing channel noise triggers protocol abort at $\lambda \ge 0.12$ ($\text{QBER} = 12.18\%$).
4. **Cryptographic Throughput & Cold-Start Analysis:**
   - Initial invocation encounters an OpenSSL library dynamic loading latency of $14.665\,\text{ms}$ on trial 1.
   - Steady-state encryption latency across trials 2–50 is **$3.7\,\mu\text{s}$** ($0.0037 \pm 0.0002\,\text{ms}$), achieving $122.9\,\text{MB/s}$ throughput on 64 KB payloads.
5. **Cryptographic Tamper Detection:**
   - **100.0% detection and rejection rate** across 150 discrete evaluations (50/50 ciphertext bit-flips, 50/50 nonce perturbations, and 50/50 GMAC authentication tag corruptions).
6. **Transport Latency & Rekeying Overhead:**
   - Native Mosquitto TCP latency: **$0.997 \pm 0.612\,\text{ms}$** (median $0.591\,\text{ms}$).
   - Native Mosquitto TLS v1.3 latency: **$1.417 \pm 0.814\,\text{ms}$** (median $0.925\,\text{ms}$).
   - Autonomous rekeying overhead during active streaming: **$0.40\,\text{ms}$** ($0.17\%$ impact on frame delivery).

---

## 6. Scientific Boundaries & Methodological Scope

In adherence to strict academic honesty (detailed in [`FINAL_SCIENTIFIC_LIMITATIONS.md`](FINAL_SCIENTIFIC_LIMITATIONS.md)):
1. **Simulation vs. Physical Optics:** Quantum circuits are simulated using IBM Qiskit Aer (`qiskit-aer==0.18.2`). Physical fiber attenuation, detector dead-times, and dark counts are not present.
2. **Leftover Hash Lemma Extraction Bounds:** Sifted and reconciled keys are compressed using 2-Universal Toeplitz hashing with an explicit security parameter $\epsilon_s = 2^{-32}$. In software simulation, keys are derived from pseudo-random states, achieving computational randomness bounded by the host PRNG and extraction formula, not certified physical quantum entropy.
3. **Bounded Forward Secrecy:** Forward secrecy is scoped to the key rotation interval ($M=3$ frames). Compromise of key $K_i$ exposes at most 3 telemetry frames and does not expose prior or subsequent keys.
4. **MQTT Delivery Guarantees:** MQTT QoS 1 guarantees at-least-once message delivery via PUBACK handshakes.

---

## 7. Project Freeze Certification

This repository is **FORMALLY FROZEN** for academic submission and defense. No further modifications shall be introduced.

*Department of Computer Science & Engineering, Graphic Era (Deemed to be University), Dehradun, India (November 2026).*
