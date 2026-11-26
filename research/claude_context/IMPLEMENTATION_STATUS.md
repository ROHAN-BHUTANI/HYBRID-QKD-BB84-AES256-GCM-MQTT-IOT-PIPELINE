# Implementation Status & Component Inventory

## 1. Executive Status Summary

| Subsystem / Component | Implementation Type | Status | Verified By |
| :--- | :--- | :--- | :--- |
| **BB84 Quantum Simulation** | Software Simulation (Qiskit Aer) | Production Ready | `tests/unit/test_qkd.py` |
| **Cascade Reconciliation** | Exact Algorithm (4-Pass Modified) | Production Ready | `tests/unit/test_qkd.py` |
| **Privacy Amplification** | Toeplitz Matrix Hash ($256$ bits) | Production Ready | `tests/unit/test_qkd.py` |
| **AES-256-GCM + AAD** | Real Cryptography (PyCryptodome) | Production Ready | `tests/unit/test_crypto.py` |
| **Quantum Key Reservoir** | Real Python In-Memory Thread-Safe | Production Ready | `tests/unit/test_qres_unit.py` |
| **Associative Key Store (AKS)**| Real In-Memory $O(1)$ Hash Table | Production Ready | `tests/unit/test_qres_unit.py` |
| **Deadline Controller** | Real Scheduling Engine | Production Ready | `tests/unit/test_qres_unit.py` |
| **Async QKD Worker** | Real Threading / Background Worker| Production Ready | `tests/integration/test_qres_integration.py` |
| **Key Distribution Control Plane**| Authenticated Mutual Exchange | Production Ready | `tests/security/test_qres_security.py` |
| **MQTT Transport** | Dual (Simulated In-Process + Mosquitto)| Production Ready | `tests/integration/` |
| **Flask Dashboard & API** | Real Flask + SQLite Backend | Production Ready | `tests/integration/test_flask_dashboard.py` |
| **Empirical Benchmark Testbed**| Real Automated Pipeline | Production Ready | `experiments/qres/final_validated_experiments/` |

---

## 2. Detailed Component Breakdown

### 2.1 Layer 1: Simulation & Cryptographic Core
- **`qkd/bb84.py`**: Simulates Alice state preparation ($|0\rangle, |1\rangle, |+\rangle, |-\rangle$), transmission across a noisy quantum channel, Bob random basis measurement, and public basis sifting.
  - *Simulation Parameters:* Number of qubits $N = 1536$ (default for clean channels) or $N = 3072$ (under high noise). Sifting yield $\approx 50\%$.
  - *Status:* Fully verified. Test `test_bb84_simulator_clean` reliably yields $> 256$ sifted bits after sifting and error correction.
- **`qkd/cascade.py`**: Executes four iterative passes of block parity checks and binary search error correction. Block size adjusts per pass ($k_1 \approx 0.79/e_{\text{est}}$).
  - *Status:* Verified. Corrects bit errors up to $e \le 11\%$ threshold.
- **`qkd/privacy_amplification.py`**: Generates a pseudo-random Toeplitz matrix of dimensions $256 \times M$ (where $M$ is the reconciled bitstring length). Computes $\mathbf{k} = \mathbf{T} \cdot \mathbf{x} \pmod 2$.
  - *Status:* Verified. Yields cryptographically uniform 256-bit symmetric keys.
- **`iot_client/crypto_utils.py`**: PyCryptodome `AES.new(key, AES.MODE_GCM, nonce=nonce)`. Explicitly constructs AAD bytes binding `key_id`, `epoch_id`, `seq_no`, and `telemetry_ts`.
  - *Status:* Verified. Tampered ciphertext or AAD raises `ValueError` cleanly.

### 2.2 Layer 2: Q-Res Subsystem
- **`qkd/reservoir.py` (`QuantumKeyReservoir`)**:
  - Capacity: bounded (default 64 keys).
  - Watermarks: Low Watermark ($W_{\text{low}} = 10$), High Watermark ($W_{\text{high}} = 50$).
  - Storage: Thread-safe FIFO queue + key metadata map. Purges expired keys automatically on pop.
  - *Status:* Verified.
- **`cloud_receiver/aks.py` (`AssociativeKeyStore`)**:
  - Receiver-side key lookup table indexing keys by `key_id`.
  - Provides instant $O(1)$ lookup for out-of-order frame arrival, eliminating receiver-side synchronization blocking.
  - Features bounded epoch pruning: maintains active epochs while retiring stale epochs without memory leaks.
  - *Status:* Verified.
- **`qkd/deadline_controller.py` (`DeadlineAwareAdaptiveRateController`)**:
  - Controls transmission rate $\mu(t)$ and key consumption based on reservoir level $R(t)$ and packet deadline $D_{\text{max}}$.
  - Implements two operational modes:
    1. `STRICT_QUANTUM`: Disallows classical key degradation. When $R(t) = 0$, frames that cannot be served within $D_{\text{max}}$ are dropped or queued until quantum keys arrive.
    2. `AVAILABILITY_ORIENTED`: Allows Identity-Based / Key Derivation degradation (IBDM) when $R(t) = 0$ and queue delay exceeds deadline threshold.
  - *Status:* Verified. Defect regarding double key-popping was identified and fixed.

### 2.3 Layer 3: Endpoints & Transport
- **`iot_client/sensor_qres.py` (`QResSensorPublisher`)**:
  - Integrates sensor data generation, deadline controller scheduling, and AES-GCM encryption.
  - Consumes keys exclusively through the controller allocation interface.
  - *Status:* Verified.
- **`cloud_receiver/rec_qres.py` (`QResCloudReceiver`)**:
  - Receives MQTT messages, inspects `key_id`, retrieves key material from `AssociativeKeyStore`, and verifies AAD and authentication tag.
  - Evaluates deadline delivery ratio: records whether $t_{\text{recv}} - t_{\text{gen}} \le D_{\text{max}}$.
  - *Status:* Verified.
- **`broker/broker_bridge.py`**:
  - Provides thread-safe `SimulatedBroker` with asynchronous background dispatching and reliable queue draining.
  - Fallback wrapper for external Mosquitto daemon on `localhost:1883`.
  - *Status:* Verified.

---

## 3. What is Real vs. What is Simulated

To ensure total transparency in all publications and handoffs:

| Aspect | Reality Level | Technical Implementation |
| :--- | :--- | :--- |
| **QKD Optical Transmission** | Simulated | Qiskit Aer state vectors and unitary Pauli error channels |
| **Photodetectors & Fibers** | Simulated | Statistical error injection and Poisson noise sampling |
| **QKD Post-Processing** | Real Code | True Cascade parity trees and Toeplitz matrix multiplication |
| **Symmetric Encryption** | Real Code | True AES-256-GCM via C-accelerated PyCryptodome |
| **Key Reservoir & Locks** | Real Code | True Python `threading.Lock`, `Condition`, and `Queue` |
| **Associative Key Store** | Real Code | True Python hash table with epoch eviction policies |
| **MQTT Network Broker** | Mixed | In-process asynchronous queue (default) + Mosquitto daemon support |
| **Database & Metrics** | Real Code | Real SQLite database on disk (`database/qkd_iot.db`) |
| **Web Dashboard** | Real Code | Real Flask web server with live charts and REST endpoints |
