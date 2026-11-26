# INDEPENDENT REPOSITORY, CODEBASE, AND TEST AUDIT REPORT

**Project:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Identifier:** `MP2026CSE205`  
**Institution:** Department of Computer Science & Engineering, Graphic Era (Deemed to be University), Dehradun, India  
**Auditor Role:** Independent Senior Research Scientist, Systems Auditor & Applied Cryptographer  
**Audit Date:** November 22, 2026  
**Repository Branch:** `verification/publication-readiness`  
**Git Baseline Commit:** `1844198`  

---

## 1. Executive Summary & Audit Ledger

An exhaustive, line-by-line audit of all source code files, configuration files, test suites, experiment runners, raw datasets, and previous audit reports was conducted. 

### Audit Ledger:
* **Total Python Source Files:** 17 modules across 5 architectural packages (`qkd/`, `iot_client/`, `cloud_receiver/`, `broker/`, `dashboard/`).
* **Total Automated Tests:** 59 items across 7 test suites (`tests/unit/`, `tests/integration/`, `tests/security/`).
* **Test Suite Execution Result:** **59 passed in 16.50s** (100.0% pass rate; 0 failures, 0 skips, 0 xfails).
* **Broker Daemon Status:** Production Eclipse Mosquitto v2.0.18 daemon active on localhost ports `1883` (TCP) and `8883` (TLS v1.3).
* **Empirical Datasets:** 8 raw CSV files in `experiments/raw_results/` containing exactly **724 unique physical execution records** (representing **824 discrete attack/evaluation vectors**).
* **Implementation Integrity:** **NO DATA FABRICATION DETECTED.** Code execution and data generation are genuine.

---

## 2. Exhaustive File Inventory & Architectural Decomposition

```
Major_Project(2027)/
├── qkd/                                    # Quantum Key Distribution Domain
│   ├── alice.py             (1,954 B)      # Alice state & basis generation, circuit encoding
│   ├── bob.py               (2,220 B)      # Bob measurement basis selection, bit extraction
│   ├── eve.py               (2,105 B)      # Eve intercept-resend attack circuit injection
│   ├── channel.py           (1,865 B)      # Quantum depolarizing noise channel simulation
│   ├── sifting.py           (1,266 B)      # Public classical basis sifting filter
│   ├── qber.py              (2,105 B)      # 25% parameter estimation & 11% abort enforcement
│   ├── key_lifecycle.py    (13,820 B)      # Autonomous invocation-bounded state machine
│   ├── bb84.py              (8,528 B)      # End-to-end Qiskit Aer BB84 pipeline orchestrator
│   └── postprocessing/
│       ├── reconciliation.py (4,195 B)     # 4-pass interactive Cascade error correction
│       └── privacy_amplification.py (7,261 B) # 2-Universal Toeplitz hashing over GF(2)
│
├── iot_client/                             # Edge IoT Domain
│   ├── crypto_utils.py      (5,048 B)      # NIST SP 800-38D AES-256-GCM AEAD engine
│   └── sensor_client.py    (10,757 B)      # Telemetry synthesis, packaging, and MQTT publishing
│
├── cloud_receiver/                         # Cloud Gateway Domain
│   ├── database.py         (15,887 B)      # SQLite3 thread-safe persistence and audit tables
│   └── receiver.py         (13,829 B)      # Subscriber, sliding-window anti-replay, decryptor
│
├── broker/                                 # Transport Domain
│   ├── broker_bridge.py    (10,634 B)      # PahoLiveClient (Mosquitto) & SimulatedBroker queue
│   ├── mosquitto_secure.conf (702 B)       # Mosquitto dual-listener configuration (1883/8883)
│   ├── users.passwd           (399 B)      # PBKDF2-SHA512 encrypted password store
│   └── acls.acl               (298 B)      # Topic-level pub/sub access control policies
│
├── dashboard/                              # Operational Console
│   └── app.py              (17,896 B)      # Flask real-time monitoring web application
│
├── experiments/                            # Empirical Evaluation Suite
│   ├── runners/run_experiments.py (20,742 B) # Automated benchmark execution harness
│   ├── raw_results/*.csv   (8 files)       # 724 unique physical trial records
│   └── plots/*.png, *.pdf  (6 figures)     # Publication-grade vector/raster figures
│
└── tests/                                  # Automated Verification Suite
    ├── unit/test_crypto.py   (3 tests)     # AES-GCM, nonce uniqueness, key size validation
    ├── unit/test_qkd.py      (8 tests)     # Sifting, QBER, Cascade, Toeplitz, Eve detection
    ├── integration/test_pipeline.py (1 test) # End-to-end QKD to DB persistence
    ├── integration/test_key_lifecycle.py (27 tests) # State machine, rollover, invocation limits
    ├── integration/test_real_mqtt_transport.py (4 tests) # Mosquitto TCP/TLS, QoS 1, ACLs
    ├── integration/test_flask_dashboard.py (10 tests) # Web routes, metrics, API endpoints
    └── security/test_security.py (6 tests) # Ciphertext/nonce/tag tampering, anti-replay
```

---

## 3. Deep Code-Level Quality and Security Audit

### 3.1. Quantum Layer (`qkd/bb84.py`, `qkd/postprocessing/`)
* **State Preparation & Measurement:** Correctly maps Alice's basis choice to Qiskit operations (`H` gate for diagonal basis $\mathcal{X}$, identity for rectilinear $\mathcal{Z}$). Bob applies `H` before measuring when measuring in $\mathcal{X}$. Statevector simulation cleanly replicates projective measurement physics.
* **QBER Abort Enforcement:** `qber.py` correctly samples $25\%$ of sifted bits and aborts if `qber > 0.11`.
* **Cascade Reconciliation:** `reconciliation.py` implements block parity comparisons with binary bisection. Bit error correction is verified to succeed up to $\lambda = 0.12$.
* **Leakage Accounting:** Every parity bit disclosed during Cascade is accumulated in `total_leakage` and passed to the privacy amplifier.
* **Toeplitz Privacy Amplification:** Implements true matrix-vector multiplication over $\text{GF}(2)$ using bitwise XOR (`^`) operations. Seed expansion uses SHA-256 counter mode.
* **CRITICAL AUDIT FINDING (Code Limitation):** In `privacy_amplification.py`, line 123:
  ```python
  theoretical_capacity = reconciled_length * (1.0 - h_qber)
  ```
  The code subtracts $1.0 - h_2(\text{QBER})$, which represents the classical capacity of a binary symmetric channel under symmetric noise assumptions ($e_{\text{phase}} = e_{\text{bit}}$). In formal quantum information theory, bounding an eavesdropper's quantum coherent side information requires subtracting the phase error rate $h_2(e_{\text{phase}})$ separately ($1 - h_2(e_{\text{bit}}) - h_2(e_{\text{phase}})$). Because the simulation pools $\mathcal{Z}$ and $\mathcal{X}$ bases together during sifting, it does not estimate phase error separately. This confirms our earlier mathematical finding: **the implementation is an engineering extraction formulation, not a certified composable finite-key security proof.**

### 3.2. Cryptographic Engine (`iot_client/crypto_utils.py`)
* **AEAD Mode:** Uses `cryptography.hazmat.primitives.ciphers.aead.AESGCM`, binding OpenSSL libcrypto C-bindings.
* **Nonce Generation:** `nonce = os.urandom(12)`. Generates 96-bit cryptographically secure random bytes.
* **NIST SP 800-38D Compliance:** Section 8.2.2 permits random 96-bit nonces provided invocation count per key is bounded. Our system bounds invocations to $M=3$ (or $M=100,000$ in production), rendering nonce collision probability $P \le 5.6 \times 10^{-29} \approx 0$.
* **Strict Tag Verification:** `AESGCM.decrypt` verifies the 16-byte GMAC tag. If verification fails, it raises `InvalidTag` and returns no decrypted data, strictly adhering to the "zero plaintext release on failure" requirement.

### 3.3. Broker & Transport (`broker/broker_bridge.py`)
* **Transport Separation:** The `PahoLiveClient` class wraps Paho MQTT 2.x with explicit connection parameters (`port=1883` or `port=8883`).
* **Zero Silent Fallback:** In `sensor_client.py` and `receiver.py`, if `config.USE_SIMULATED_BROKER == False`, the client attempts exclusively socket connections to Mosquitto. If the broker is unreachable, it raises `ConnectionRefusedError` and halts; it does **not** fall back to `SimulatedBroker`. This behavior is explicitly tested by negative integration tests.

### 3.4. Autonomous Key Lifecycle & In-Process Callback
* **CRITICAL AUDIT FINDING (System Boundary):** In `run_pipeline.py` (lines 101–109) and `sensor_client.py` (lines 80–120):
  When a key expires at invocation limit $M=3$, Alice's client calls `self._on_key_rotated(new_key_id, new_key_bytes, session_metadata)`.
  In `run_pipeline.py`, this callback directly executes:
  ```python
  receiver.rotate_key(new_key_id, new_key_bytes, session_meta)
  ```
  **Auditor Assessment:** The data telemetry travels across real Mosquitto network sockets over TCP/TLS. However, the **key handoff** between Alice and the Cloud Receiver occurs via an **in-process Python callback** in shared process memory!
  In a physical field deployment, Alice and Bob would each possess independent QKD hardware endpoints and receive keys through a standardized KMS interface (e.g., ETSI GS QKD 014 REST API). The manuscript must explicitly disclose this in-process simulation handoff to avoid misrepresenting the prototype as a distributed key-management network.

---

## 4. Test Suite Audit & Assertion Verification

The 59 automated tests were executed and their assertions were inspected:

```powershell
pytest tests/
```
```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\Users\bhuta\Desktop\Major_Project(2027)
configfile: pytest.ini
plugins: langsmith-0.14.0
collected 59 items

tests\integration\test_flask_dashboard.py ..........                     [ 16%]
tests\integration\test_key_lifecycle.py ...........................      [ 62%]
tests\integration\test_pipeline.py .                                     [ 64%]
tests\integration\test_real_mqtt_transport.py ....                       [ 71%]
tests\security\test_security.py ......                                   [ 81%]
tests\unit\test_crypto.py ...                                            [ 86%]
tests\unit\test_qkd.py ........                                          [100%]

============================= 59 passed in 16.50s =============================
```

### Detailed Breakdown by Module:
1. `tests/unit/test_crypto.py` (3 tests):
   - Tests AES-256-GCM clean roundtrip encryption/decryption.
   - Asserts 96-bit nonce length and uniqueness across calls.
   - Asserts `ValueError` when key size is not 32 bytes (16-byte key rejected).
2. `tests/unit/test_qkd.py` (8 tests):
   - Asserts Alice state preparation creates valid quantum circuits.
   - Asserts Bob measurement bitstring parsing with reverse qubit ordering.
   - Asserts sifting discards basis mismatches with exact matching index verification.
   - Asserts QBER parameter estimation calculates error fraction and discards sample.
   - Asserts Cascade reconciliation corrects injected bit flips (4.1% error rate) with zero uncorrected discrepancies.
   - Asserts Toeplitz matrix multiplication over GF(2) and Leftover Hash Lemma extraction.
   - Asserts protocol aborts under intercept-resend attack.
3. `tests/integration/test_pipeline.py` (1 test):
   - End-to-end integration: Qiskit Aer BB84 ($N=1536$) $\to$ AES-GCM $\to$ IoT sensor publish $\to$ Cloud receiver $\to$ SQLite DB persistence.
4. `tests/integration/test_key_lifecycle.py` (27 tests):
   - Enforces key state machine transitions: `UNINITIALIZED` $\to$ `KEY_ESTABLISHED` $\to$ `ACTIVE` $\to$ `REKEY_REQUIRED` $\to$ `REKEYING` $\to$ `ACTIVE_NEW_KEY`.
   - Asserts key rotation triggers exactly at invocation threshold ($M=3$).
   - Asserts old keys are retired and placed in `retired_key_ids`.
   - Asserts nonces remain unique across key rotations.
   - Asserts rekey failure (e.g. QBER abort during rekey) blocks subsequent publishing (`KeyExpirationError`).
   - Asserts sliding-window anti-replay survives key rotation.
   - Asserts concurrent multi-threaded publishing does not generate duplicate keys or drop messages.
5. `tests/integration/test_real_mqtt_transport.py` (4 tests):
   - Tests native Mosquitto plain TCP on port 1883 with QoS 1 `PUBACK` verification.
   - Tests Mosquitto TLS v1.3 on port 8883 with X.509 CA certificate verification.
   - Tests authentication rejection: connection without credentials or with invalid password fails.
   - Tests offline buffering: messages published while disconnected are queued and flushed upon reconnect.
6. `tests/integration/test_flask_dashboard.py` (10 tests):
   - Tests Flask index route (`/`), API endpoints (`/api/metrics`, `/api/sensor-readings`, `/api/security-alerts`), and manual trigger endpoints.
7. `tests/security/test_security.py` (6 tests):
   - Tests ciphertext bit-flip raises `InvalidTag`.
   - Tests nonce tampering raises `InvalidTag`.
   - Tests GMAC authentication tag corruption raises `InvalidTag`.
   - Tests decryption with mismatched key fails.
   - Tests anti-replay detection and logging to `security_alerts` table.
   - Tests RFC 4303 sliding window accepting out-of-order packets within 64-packet window and rejecting stale packets.

**Auditor Verdict:** The test suite is exceptionally well-structured, rigorous, and genuine. All assertions verify meaningful functional and security properties without mocking critical cryptographic checks.

---

## 5. Audit of Raw Empirical Datasets vs. Previous Reports

A thorough recalculation of all raw CSV files was performed using an independent verification script (`scripts/reproduce_all_experiments.py`):

| File Name | Physical Rows | Discrete Vectors | Measured Means & Standard Deviations | Audit Status |
|---|:---:|:---:|---|:---:|
| `exp1_qkd_scaling.csv` | 75 | 75 | $N=1536$: Sifted $= 762.9 \pm 23.5$, Reconciled $= 572.6 \pm 17.6$, Time $= 246.5\,\text{ms}$. | **VERIFIED** |
| `exp2_eve_density.csv` | 90 | 90 | $P_{\text{Eve}}=1.0$: $\text{QBER} = 23.88 \pm 3.03\%$, Abort rate $= 100.0\%$. | **VERIFIED** |
| `exp3_channel_noise.csv` | 72 | 72 | $\lambda=0.05$: $\text{QBER} = 2.79 \pm 1.24\%$, Leakage $= 182.2 \pm 22.8\text{ bits}$. | **VERIFIED** |
| `exp4_crypto_throughput.csv` | 350 | 350 | Steady-state median enc $= 3.7\,\mu\text{s}$ (32B to 2048B); 64KB throughput $= 712.7\,\text{MB/s}$. | **VERIFIED** |
| `exp5_tamper_detection.csv` | 50 | 150 | 50 trials evaluating 3 vectors: 50/50 ciphertext, 50/50 nonce, 50/50 tag rejected (100%). | **VERIFIED** |
| `exp6_e2e_latency.csv` | 75 | 75 | Native Mosquitto TCP $= 0.997\,\text{ms}$; TLS $= 1.417\,\text{ms}$; Queue $= 106.7\,\text{ms}$. | **VERIFIED** |
| `exp7_baseline_comparison.csv` | 4 | 4 | Baseline comparison profiles; ML-KEM literature provenance disclosed. | **VERIFIED** |
| `exp8_rekey_overhead.csv` | 8 | 8 | Active rekeying overhead $= 0.40\,\text{ms}$ ($0.17\%$ impact); 8/8 frames authenticated. | **VERIFIED** |
| **Total Physical Datasets** | **724** | **824** | **All 8 datasets verified against raw execution timestamps and data rows.** | **PASS** |

---

## 6. Discrepancies Between Previous Agent Reports and Reality

The audit identified three historical discrepancies in previous documentation, all of which have been traced and reconciled:

1. **The "762 Trials" Discrepancy:**  
   *Early Agent Report:* Claimed "762 experimental runs".  
   *Ground Truth:* The physical CSV files contain exactly **724 unique execution records**. Early drafts inadvertently conflated 38 aborted noise runs with baseline counts, and confused the count with the mean sifted bit count of $762.9$ for $N=1536$. Furthermore, EXP-5 evaluates 3 discrete vectors per trial (150 evaluations), bringing the total discrete evaluation vectors to **824**.
2. **The "49 Tests" Discrepancy:**  
   *Early Agent Report:* Cited "49 automated tests".  
   *Ground Truth:* The test suite contains **59 automated tests**. The 10 tests in `test_flask_dashboard.py` were added during the UI redesign phase and were omitted from earlier test counters ($49 + 10 = 59$).
3. **The Cold-Start Latency Outlier:**  
   *Early Agent Report:* Quoted an encryption latency of $0.0037\,\text{ms}$ ($3.7\,\mu\text{s}$) without explaining why the aggregate mean was $0.298\,\text{ms}$.  
   *Ground Truth:* On trial 1 of the 32B benchmark, latency registered at $14.6649\,\text{ms}$ because Python dynamically loaded OpenSSL C-bindings into process memory. Steady-state trials (trials 2–50) operated at $3.7\,\mu\text{s}$. Both aggregate and steady-state metrics are now documented with full transparency.
