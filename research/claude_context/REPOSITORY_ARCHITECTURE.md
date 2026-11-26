# Repository Architecture & Component Map

## 1. Directory Structure

```text
├── broker/
│   ├── broker_bridge.py          # Simulated in-process broker queue & Mosquitto client wrapper
│   └── mosquitto.conf            # Mosquitto broker daemon configuration
├── cloud_receiver/
│   ├── aks.py                    # Associative Key Store (O(1) receiver key lookup & bounded epoch pruning)
│   ├── database.py               # SQLite storage for decrypted telemetry and key lifecycle events
│   ├── rec_qres.py               # Q-Res asynchronous receiver & deadline verifier
│   └── receiver.py               # Baseline synchronous receiver
├── dashboard/
│   ├── app.py                    # Flask monitoring console & REST API
│   ├── templates/                # Jinja2 HTML templates (dashboard, landing page)
│   └── static/                   # CSS styling and front-end scripts
├── experiments/
│   └── qres/
│       └── final_validated_experiments/
│           ├── run_final_validated_benchmarks.py  # End-to-end benchmark suite (72 runs)
│           ├── master_empirical_observations.csv # 2,160 empirical observation records
│           ├── statistical_summary.csv           # 36 grouped scenario/candidate metrics
│           ├── latency_cdf_plots.png             # Empirical latency CDF visualizations
│           ├── pdr_vs_ddr_comparison.png         # Packet vs Deadline delivery ratio plots
│           └── eve_jamming_recovery_comparison.png # Intercept-resend resilience plots
├── iot_client/
│   ├── crypto_utils.py           # AES-256-GCM encryption/decryption with AAD binding
│   ├── sensor.py                 # Baseline synchronous sensor publisher
│   └── sensor_qres.py            # Q-Res asynchronous sensor with adaptive rate controller
├── qkd/
│   ├── async_worker.py           # Background threading worker for autonomous QKD rounds
│   ├── bb84.py                   # BB84 protocol simulation (Qiskit Aer), basis reconciliation, sifting
│   ├── cascade.py                # 4-pass modified Cascade error reconciliation algorithm
│   ├── deadline_controller.py    # DeadlineAwareAdaptiveRateController & queue manager
│   ├── key_distribution.py      # Authenticated classical control-plane key exchange
│   ├── models.py                 # Enums, KeyRecord, SystemPolicy, KeyState data models
│   ├── privacy_amplification.py  # Toeplitz hash matrix construction and compression
│   ├── qber.py                   # Sample-based Quantum Bit Error Rate estimation
│   ├── rate_controller.py        # Watermark-based adaptive key generation rate controller
│   └── reservoir.py              # Thread-safe FIFO QuantumKeyReservoir with watermark tracking
├── research/
│   ├── claude_context/           # Authoritative context package for Claude Co-work
│   └── qres_planning/            # Architecture specifications and planning notes
└── tests/
    ├── integration/
    │   ├── test_flask_dashboard.py      # Dashboard REST endpoints & UI tests (10 tests)
    │   ├── test_key_lifecycle.py        # Baseline key rotation & Mosquitto tests (26 tests)
    │   └── test_qres_integration.py     # Q-Res async end-to-end pipeline tests (9 tests)
    ├── security/
    │   ├── test_qres_security.py        # Adversarial attack tests (tampering, replay, Eve) (11 tests)
    │   └── test_security.py             # Baseline crypto security tests (6 tests)
    └── unit/
        ├── test_crypto.py               # AES-GCM primitive unit tests (3 tests)
        ├── test_qkd.py                  # BB84, Cascade, and Toeplitz unit tests (8 tests)
        └── test_qres_unit.py            # Reservoir, AKS, and Controller unit tests (20 tests)
```

---

## 2. Four-Layer Architectural Decomposition

```
+-----------------------------------------------------------------------------------+
| LAYER 4: MONITORING, DASHBOARD & EMPIRICAL BENCHMARKING                          |
| - Flask Web Application (dashboard/app.py) & REST API                             |
| - SQLite Lifecycle & Telemetry Persistence (cloud_receiver/database.py)          |
| - Empirical Benchmark Suite (experiments/qres/final_validated_experiments/)       |
+-----------------------------------------------------------------------------------+
                                       ^
                                       | Decrypted records, key lifecycle metrics
+-----------------------------------------------------------------------------------+
| LAYER 3: TRANSPORT & DISTRIBUTED ENDPOINTS                                        |
| - IoT Sensor Publisher (iot_client/sensor_qres.py)                                |
| - Cloud Receiver Daemon (cloud_receiver/rec_qres.py)                              |
| - Associative Key Store / AKS (cloud_receiver/aks.py)                             |
| - MQTT Transport / In-Process Simulated Broker (broker/broker_bridge.py)          |
+-----------------------------------------------------------------------------------+
                   ^                                            ^
                   | Local FIFO Key Consumption                 | Associative O(1) Key Lookup
+-----------------------------------------------------------------------------------+
| LAYER 2: ASYNCHRONOUS QUANTUM KEY RESERVOIR SUBSYSTEM                             |
| - Quantum Key Reservoir (qkd/reservoir.py) [Thread-Safe, Capacity & Watermarks]  |
| - Asynchronous QKD Worker (qkd/async_worker.py) [Continuous Background Pipeline]   |
| - Deadline Controller (qkd/deadline_controller.py) [Adaptive Rate & AoI Control] |
| - Control Plane Key Distribution (qkd/key_distribution.py) [Mutual Auth & Sync]  |
+-----------------------------------------------------------------------------------+
                                       ^
                                       | Raw Sifted, Reconciled & Amplified Bits
+-----------------------------------------------------------------------------------+
| LAYER 1: QUANTUM SIMULATION & CRYPTOGRAPHIC CORE                                 |
| - BB84 Qiskit Aer Simulator (qkd/bb84.py)                                         |
| - Error Reconciliation: 4-Pass Cascade (qkd/cascade.py)                          |
| - Privacy Amplification: Toeplitz Hashing (qkd/privacy_amplification.py)          |
| - QBER Estimation Engine (qkd/qber.py)                                            |
| - Symmetric Encryption: AES-256-GCM + AAD Binding (iot_client/crypto_utils.py)    |
+-----------------------------------------------------------------------------------+
```

---

## 3. Data Flow and Message Wire Framing

### Wire Format (JSON over MQTT)

Every telemetry packet published by the IoT sensor to the MQTT topic (`iot/telemetry/qres`) is packaged as a JSON object containing Base64-encoded binary fields:

```json
{
  "key_id": "k-qkd-9f4a12c8b0e1",
  "epoch_id": 4,
  "seq_no": 1042,
  "telemetry_ts": 1732549200.125,
  "nonce": "kM3+xL91nP4=",
  "ciphertext": "8zB+X...w==",
  "auth_tag": "qZ4r+1v...g==",
  "fallback_flag": false
}
```

### Additional Authenticated Data (AAD) Construction

To prevent replay, sequence manipulation, epoch mismatch, and key-substitution attacks, the AES-256-GCM cipher explicitly authenticates non-secret metadata in the AAD:

$$\text{AAD} = \text{key\_id} \,\|\, \text{epoch\_id} \,\|\, \text{seq\_no} \,\|\, \text{telemetry\_ts} \,\|\, \text{fallback\_flag}$$

If an adversary tampers with any metadata field (even a single bit in `seq_no` or `key_id`), PyCryptodome's GCM verification raises `ValueError("MAC check failed")`, causing the cloud receiver to drop the frame immediately without attempting payload processing.
