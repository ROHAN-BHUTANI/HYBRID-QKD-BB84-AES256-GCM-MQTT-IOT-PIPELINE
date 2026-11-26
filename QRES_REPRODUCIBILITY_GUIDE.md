# Q-Res Reproducibility & Artifact Verification Guide

---

## 1. System Requirements & Environment

The Q-Res research implementation is verified and reproducible under the following experimental environment:

- **Host Operating System:** Windows 11 Enterprise / Pro (x86_64) (Also compatible with Ubuntu 22.04 LTS / macOS 14)
- **Python Runtime:** Python 3.12.10 (AMD64)
- **Quantum Simulation Engine:** Qiskit Aer `v0.18.2` (utilizing Qiskit C++ AerSimulator)
- **Cryptographic Library:** `cryptography` (OpenSSL 3.x backend, AES-GCM NIST SP 800-38D compliant)
- **Messaging Transport:** `paho-mqtt` (`v2.1.0`), Eclipse Mosquitto `v2.0.18` (or built-in `SimulatedBroker`)
- **Web Dashboard:** Flask `v3.0.x`
- **Data & Plotting:** Pandas `v2.2.x`, NumPy `v1.26.x`, Matplotlib `v3.8.x`, Pytest `v9.0.x`

---

## 2. Directory Layout & Key Modules

All Q-Res modules operate side-by-side with the original baseline implementation, preserving full backwards compatibility:

```
ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE/
├── qkd/
│   ├── models.py                  # Explicit KeyRecord, KeyStatus, SecurityMode lifecycles
│   ├── reservoir.py               # QuantumKeyReservoir bounded concurrent ring buffer
│   ├── async_worker.py            # AsyncQKDWorker background BB84 distillation thread
│   ├── rate_controller.py         # AdaptiveRateController velocity tracker & watermark scaling
│   ├── key_distribution.py        # Authenticated Key Distribution TCP client/server daemon
│   └── bb84.py                    # Original Qiskit BB84 + Cascade + Toeplitz engine
├── iot_client/
│   ├── sensor_qres.py             # IoTSensorClientQRes non-blocking publisher with IBDM ratchet
│   ├── crypto_utils.py            # AES-256-GCM authenticated encryption & decryption
│   └── sensor_client.py           # Legacy baseline synchronous client (retained untouched)
├── cloud_receiver/
│   ├── aks.py                     # AssociativeKeyStore O(1) key indexing & IBDM derivation
│   ├── rec_qres.py                # CloudReceiverQRes subscriber with RFC 4303 anti-replay
│   ├── database.py                # SQLite database manager (WAL mode)
│   └── receiver.py                # Legacy receiver with trial decryption (retained untouched)
├── broker/
│   └── broker_bridge.py           # Thread-safe in-memory broker & Paho live client
├── dashboard/
│   ├── app.py                     # Flask web app with /api/qres/metrics endpoint
│   └── templates/
│       ├── index.html             # Live security operations console with Q-Res reservoir panel
│       └── landing.html           # Architecture overview landing page
├── experiments/
│   └── qres/
│       ├── run_qres_benchmarks.py # Multi-baseline empirical evaluation campaign
│       ├── raw_results/
│       │   ├── qres_benchmark_master.csv
│       │   └── qres_statistical_summary.csv
│       └── plots/
│           └── fig_qres_latency_cdf_comparison.png
└── tests/
    ├── unit/test_qres_unit.py         # 17 unit tests (reservoir, AKS, lifecycles, rate controller)
    ├── integration/test_qres_integration.py # 3 integration tests (streaming, distribution, starvation)
    └── security/test_qres_security.py # 5 adversarial security tests (tamper, replay, forged ID, auth)
```

---

## 3. Step-by-Step Reproduction Instructions

### Step 1: Verify Python Environment
Ensure Python 3.12+ is active on the system PATH:
```bash
python --version
# Expected: Python 3.12.x
```

### Step 2: Run Full Automated Test Suite
Execute the 25 Q-Res unit, integration, and security tests:
```bash
python -m pytest tests/unit/test_qres_unit.py tests/integration/test_qres_integration.py tests/security/test_qres_security.py -v
```
**Expected Outcome:** `25 passed in ~2.5s` (100% pass rate).

### Step 3: Execute Empirical Benchmark Campaign
Run the end-to-end multi-baseline benchmark suite comparing Baseline A (Synchronous Stop-and-Wait) against Candidate C (Q-Res Architecture):
```bash
python experiments/qres/run_qres_benchmarks.py
```
**Execution Time:** Approximately 15–25 seconds.
**Generated Artifacts:**
1. Master observation log: `experiments/qres/raw_results/qres_benchmark_master.csv`
2. Statistical summary table: `experiments/qres/raw_results/qres_statistical_summary.csv`
3. Latency CDF comparison figure: `experiments/qres/plots/fig_qres_latency_cdf_comparison.png`

### Step 4: Launch Interactive Web Dashboard
Start the live security operations console:
```bash
python dashboard/app.py
```
Navigate in browser to:
- **Landing Page:** `http://127.0.0.1:5000/`
- **Live Security Console & Q-Res Panel:** `http://127.0.0.1:5000/dashboard`
- **Q-Res Live Telemetry API:** `http://127.0.0.1:5000/api/qres/metrics`

---

## 4. Verification of Backwards Compatibility

To prove that Q-Res was added side-by-side without modifying legacy files or breaking pre-existing code, run the original regression tests:
```bash
python -m pytest tests/unit/ tests/security/ -v
```
All pre-existing unit and cryptographic tests pass without regressions.
