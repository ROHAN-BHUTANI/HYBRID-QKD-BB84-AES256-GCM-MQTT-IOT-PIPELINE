# IMPLEMENTATION BLUEPRINT: Q-RES ENGINE SPECIFICATIONS
## Granular Software Architecture, Module Interfaces, Test Specifications, and Execution Milestones

**Document ID:** QRES-IMPL-PLAN-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Target Venues:** IEEE Internet of Things Journal / IEEE Transactions on Network and Service Management  
**Investigator Role:** Principal Systems Software Architect & Cryptographic Engineer  
**Status:** Planning & Feasibility Deliverable 8  

---

## 1. Architectural Preservation and Codebase Partitioning

To maintain 100% backward compatibility and prevent regression in the existing passing test suite (59 passing tests), the Q-Res implementation strictly adheres to a **modular side-by-side expansion strategy**:

```
+----------------------------------------------------------------------------------------------------+
|                                    CODEBASE ARTIFACT CLASSIFICATION                                |
+----------------------------------+-----------------------------+-----------------------------------+
| Component Group                  | Target Files                | Action / Status                   |
+----------------------------------+-----------------------------+-----------------------------------+
| Core Quantum Algorithms          | qkd/bb84.py                 | PRESERVE 100% UNTOUCHED           |
| (Qiskit Circuit Simulation)      | qkd/channel.py              | (Reused by async QKD worker)      |
+----------------------------------+-----------------------------+-----------------------------------+
| Quantum Post-Processing          | qkd/postprocessing/         | PRESERVE 100% UNTOUCHED           |
| (Cascade & Toeplitz Hashing)     | reconciliation.py           | (Reused by async QKD worker)      |
|                                  | privacy_amplification.py    |                                   |
+----------------------------------+-----------------------------+-----------------------------------+
| Symmetric Cryptography Core      | iot_client/crypto_utils.py  | PRESERVE 100% UNTOUCHED           |
| (AES-256-GCM AEAD Engine)        |                             | (Reused for packet encryption)    |
+----------------------------------+-----------------------------+-----------------------------------+
| MQTT Transport Infrastructure    | broker/broker_bridge.py     | PRESERVE 100% UNTOUCHED           |
| (Paho-MQTT Socket Client)        |                             | (Reused for live Mosquitto I/O)   |
+----------------------------------+-----------------------------+-----------------------------------+
| Asynchronous Key Reservoir       | qkd/reservoir.py            | COMPLETELY NEW MODULE             |
| (Thread-safe buffer + watermarks)|                             | (Implements Q-Res Reservoir Engine|
+----------------------------------+-----------------------------+-----------------------------------+
| Asynchronous QKD Worker Daemon   | qkd/async_worker.py         | COMPLETELY NEW MODULE             |
| (Background producer thread)     |                             | (Decoupled background generation) |
+----------------------------------+-----------------------------+-----------------------------------+
| In-Band Epoch Dispatch & AKS     | cloud_receiver/aks.py       | COMPLETELY NEW MODULE             |
| (Associative O(1) Key Store)     |                             | (Eliminates trial decryption)     |
+----------------------------------+-----------------------------+-----------------------------------+
| Refactored Key Lifecycle Manager | qkd/key_lifecycle_qres.py   | PARALLEL NEW MODULE               |
| (Non-blocking IBDM state machine)|                             | (Does not overwrite legacy file)  |
+----------------------------------+-----------------------------+-----------------------------------+
| Refactored Sensor Publisher      | iot_client/sensor_qres.py   | PARALLEL NEW MODULE               |
| (Continuous streaming client)    |                             | (Does not overwrite legacy file)  |
+----------------------------------+-----------------------------+-----------------------------------+
| Refactored Cloud Ingestion Node  | cloud_receiver/rec_qres.py  | PARALLEL NEW MODULE               |
| (O(1) lookup & IBDM receiver)    |                             | (Does not overwrite legacy file)  |
+----------------------------------+-----------------------------+-----------------------------------+
```

---

## 2. Granular Module Specifications

### Module 1: `qkd/reservoir.py` (Quantum Key Reservoir)
- **Responsibility:** Thread-safe bounded buffer holding ready QKD keys; enforces high/low watermarks; provides non-blocking atomic key extraction; tracks key expiration.
- **Inputs:**
  - `push_key(epoch: int, key_id: str, key_bytes: bytes, metadata: dict) -> bool`
  - `pop_key() -> Tuple[int, str, bytes, bool]` (returns `(epoch, key_id, key_bytes, is_degraded)`)
- **Internal State:**
  - `_queue: collections.deque` (bounded capacity `B_max = 20`)
  - `_lock: threading.Lock`
  - `_not_empty: threading.Condition`
  - `B_low: int = 3`, `B_high: int = 15`
  - `_last_valid_quantum_key: Optional[bytes]` (cached for IBDM derivation)
- **Failure Handling:**
  - When queue is empty (`len(_queue) == 0`), `pop_key()` **does not block**. It derives an ephemeral key via HKDF-Expand from `_last_valid_quantum_key`, increments the degraded epoch counter, and sets `is_degraded = True`.
- **Unit Tests (`tests/unit/test_reservoir.py`):**
  - `test_reservoir_push_pop_fifo()`: Verifies FIFO order and atomic count.
  - `test_reservoir_high_watermark_rejection()`: Verifies bounded storage.
  - `test_reservoir_starvation_ibdm_fallback()`: Verifies non-blocking HKDF fallback when empty.
  - `test_thread_safety_concurrent_producer_consumer()`: 10 concurrent threads pushing/popping.

---

### Module 2: `qkd/async_worker.py` (Background QKD Producer Daemon)
- **Responsibility:** Dedicated background thread that continuously inspects reservoir depth $B(t)$ and executes BB84 + Cascade + Toeplitz post-processing to keep the reservoir replenished.
- **Inputs:**
  - `reservoir: QuantumKeyReservoir`
  - `channel_noise_lambda: float = 0.00`
  - `enable_eve: bool = False`, `p_eve: float = 0.0`
- **Outputs:** Pushes distilled 256-bit keys into `reservoir` with metadata.
- **Execution Loop:**
  ```python
  while not self._stop_event.is_set():
      if self.reservoir.occupancy < self.reservoir.B_high:
          # Run BB84 in background thread
          result = self._bb84_sim.run(num_qubits=config.NUM_QUBITS, ...)
          if result.is_valid and result.alice_key:
              self.reservoir.push_key(self._next_epoch(), result.key_id, result.alice_key, result.meta)
          else:
              # Aborted: sleep briefly to prevent CPU spinning during sustained attack
              time.sleep(0.02)
      else:
          # Reservoir full: wait on condition variable or sleep 50 ms
          self._pause_event.wait(timeout=0.05)
  ```
- **Failure Handling:** Catches simulation exceptions; logs QBER aborts; backs off exponentially if channel error is sustained.
- **Unit Tests (`tests/unit/test_async_worker.py`):**
  - `test_worker_replenishment_to_bhigh()`: Verifies worker halts generation when $B(t) = B_{\text{high}}$.
  - `test_worker_handles_qber_abort_gracefully()`: Verifies zero unhandled exceptions when $p_{\text{eve}} = 1.0$.

---

### Module 3: `cloud_receiver/aks.py` (Associative Key Store)
- **Responsibility:** Cloud receiver's thread-safe hash map indexing active and retiring key epochs; provides deterministic $O(1)$ key lookup and eliminates trial decryption.
- **Inputs:**
  - `register_key(epoch: int, key_id: str, key_bytes: bytes)`
  - `lookup_key(epoch: int, key_id: str) -> Optional[bytes]`
  - `derive_degraded_key(epoch: int, seq: int) -> bytes`
- **Internal State:**
  - `_store: Dict[Tuple[int, str], bytes]`
  - `_last_root_key: Optional[bytes]`
  - `_window_size: int = 5` (maintains current epoch $e$ and previous 4 epochs for in-flight reordering)
- **Failure Handling:**
  - If `(epoch, key_id)` is not found, checks if `epoch` matches an IBDM sequence; derives key via HKDF if authenticated; otherwise returns `None` (triggering tag rejection).
- **Unit Tests (`tests/unit/test_aks.py`):**
  - `test_aks_o1_lookup()`: Measures lookup time across 10,000 keys ($t < 5\,\mu\text{s}$).
  - `test_aks_epoch_pruning()`: Verifies that epochs older than $e - 5$ are purged.

---

### Module 4: `cloud_receiver/rec_qres.py` (Refactored Ingestion Engine)
- **Responsibility:** Subscribes to MQTT telemetry topic, parses in-band header `(epoch, key_id, sec_mode, seq)`, performs $O(1)$ key lookup via AKS, executes AES-256-GCM verification, and enforces RFC 4303 anti-replay protection.
- **Inputs:** MQTT topic payload string (JSON).
- **Outputs:** Database telemetry records, security incident alerts.
- **Key Logic:**
  ```python
  def _on_mqtt_message(self, topic, payload_str):
      env = json.loads(payload_str)
      epoch = env["epoch"]
      key_id = env["key_id"]
      sec_mode = env["sec_mode"]
      
      # O(1) Key Retrieval (No trial decryption!)
      if sec_mode == "QUANTUM_SECURE":
          key = self.aks.lookup_key(epoch, key_id)
      else:
          key = self.aks.derive_degraded_key(epoch, env["seq"])
          self.db.log_security_alert("DEGRADED_MODE_PACKET", ...)

      if not key:
          self._reject_packet("UNKNOWN_KEY_EPOCH")
          return

      # Authenticate & Decrypt in 0.028 ms
      plaintext = CryptoUtils.decrypt_payload(key, env)
      self.anti_replay.check_and_update(env["device_id"], env["seq"])
      self.db.log_sensor_reading(...)
  ```
- **Unit & Integration Tests (`tests/integration/test_qres_pipeline.py`):**
  - `test_qres_end_to_end_continuous_streaming()`: 1,000 frames @ 50 Hz with zero dropped frames.
  - `test_qres_zero_trial_decryption()`: Verifies that `InvalidTag` is never caught during normal rollover.

---

## 3. Dependency Graph and Component Interaction Topology

```
                  +--------------------------------+
                  |         qkd/bb84.py            |
                  |  (Quantum State Simulator)     |
                  +---------------+----------------+
                                  |
                                  v
                  +--------------------------------+
                  |      qkd/postprocessing/       |
                  |  - reconciliation.py (Cascade) |
                  |  - privacy_amplification.py    |
                  +---------------+----------------+
                                  |
                                  v
                  +--------------------------------+
                  |      qkd/async_worker.py       | <=== Background Daemon Thread
                  |  (Asynchronous QKD Producer)   |
                  +---------------+----------------+
                                  | push_key()
                                  v
                  +--------------------------------+
                  |       qkd/reservoir.py         | <=== Thread-Safe Key Reservoir
                  |  (Ring Buffer & Watermarks)    |
                  +---------------+----------------+
                                  | pop_key() in O(1)
                                  v
+--------------------------------------------------+
|           iot_client/sensor_qres.py              | <=== Telemetry Publisher Thread
|  - Encrypts payload with AES-256-GCM             |
|  - Stamps (epoch, key_id, sec_mode) in header    |
+-------------------------+------------------------+
                          | MQTT PUBLISH (QoS 1)
                          v
+--------------------------------------------------+
|          Eclipse Mosquitto Broker Daemon         | <=== OS TCP/TLS Network Socket
+-------------------------+------------------------+
                          | MQTT Delivery
                          v
+--------------------------------------------------+
|          cloud_receiver/rec_qres.py              | <=== Ingestion Thread
|  - Looks up key in O(1) from cloud_receiver/aks  |
|  - Verifies GMAC tag and RFC 4303 anti-replay    |
+--------------------------------------------------+
```

---

## 4. Execution Milestones and Work Breakdown Structure (WBS)

```
+----------------------------------------------------------------------------------------------------+
|                                    PROJECT EXECUTION MILESTONES                                    |
+-----------+-----------------------------------+----------+-----------------------------------------+
| Milestone | Description                       | Est. Time| Deliverables / Success Criteria         |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-01     | Reservoir & Async Worker Core     | 1.5 days | `qkd/reservoir.py`, `qkd/async_worker.py`|
|           |                                   |          | 100% passing unit tests on buffer ops   |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-02     | Associative Key Store (AKS)       | 1.0 day  | `cloud_receiver/aks.py`                 |
|           | & In-Band Protocol Dispatch       |          | Benchmarked O(1) lookup < 10 us         |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-03     | Sensor & Receiver Refactoring     | 1.5 days | `iot_client/sensor_qres.py`,            |
|           | (Parallel Modules)                |          | `cloud_receiver/rec_qres.py`            |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-04     | Multi-Baseline Benchmark Harness  | 2.0 days | `benchmark_qres_comparison.py`          |
|           | (10/50/100 Hz + Eve Jamming)      |          | Raw CSVs: 10,000 frames logged          |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-05     | Statistical Analysis & CDF Plots  | 1.0 day  | Jitter CDFs, Latency p95/p99 bar plots, |
|           |                                   |          | Buffer bloat & starvation timeline      |
+-----------+-----------------------------------+----------+-----------------------------------------+
| MS-06     | Paper Integration & Review Package| 1.0 day  | Revised Sections IV, V, VI, VII in      |
|           |                                   |          | FINAL_RESEARCH_PAPER.md                 |
+-----------+-----------------------------------+----------+-----------------------------------------+
```

---
*Deliverable 8 complete. Journal strategy and review venue audit follow in Deliverable 9.*
