# SYSTEM ARCHITECTURE BLUEPRINT: THE Q-RES ENGINE
## Decoupled Asynchronous Quantum Key Reservoir with In-Band Epoch Dispatch and Graceful Degradation

**Document ID:** QRES-ARCH-BLUEPRINT-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Target Venues:** IEEE Internet of Things Journal / IEEE Transactions on Network and Service Management  
**Investigator Role:** Principal Distributed-Systems Researcher & IoT Security Architect  
**Status:** Planning & Feasibility Deliverable 5  

---

## 1. Architectural Principles and Design Invariants

The Q-Res architecture is governed by five strict engineering invariants designed to eliminate the fatal flaws of prior academic prototypes:

1. **Strict Process Isolation (Zero Shared-Memory Callbacks):** Alice (IoT Edge Node) and Bob (Cloud Ingestion Node) run in physically distinct operating system processes (and separate physical or containerized hosts). Key agreement occurs exclusively through the simulated quantum/classical channel. Alice **never** invokes a Python method on Bob's object.
2. **Decoupled Telemetry Plane:** The telemetry publishing thread **never** invokes QKD circuit execution or classical post-processing synchronously. Telemetry encryption draws ready keys from an asynchronous reservoir in $O(1)$ time ($t_{\text{pop}} < 5\,\mu\text{s}$).
3. **Associative $O(1)$ Key Lookup (Zero Trial Decryption):** Every MQTT ciphertext envelope carries an explicit 64-bit Epoch and 12-byte Key ID: `(epoch, key_id)`. The receiver indexes active keys in a hash map, achieving deterministic $O(1)$ key lookup and eliminating trial decryption.
4. **Watermarked Asynchronous Replenishment:** A dedicated background worker thread replenishes the reservoir based on high/low watermarks ($B_{\text{low}}, B_{\text{high}}$), preventing both key starvation and memory over-allocation.
5. **Deterministic In-Band Degraded Mode (IBDM):** If active eavesdropping ($p_{\text{eve}} > 0.8$) or noise surges cause complete reservoir exhaustion ($B(t) = 0$), the pipeline transitions to a formally marked ephemeral ratchet (HKDF-Expand from the last valid quantum root). Telemetry delivery continues with zero packet drops, and the degradation is signaled explicitly in the header to prevent false security claims.

---

## 2. Complete System Component Decomposition

```
+-----------------------------------------------------------------------------------------------------------------------+
|                                              Q-RES DISTRIBUTED SYSTEM TOPOLOGY                                        |
+-----------------------------------------------------------------------------------------------------------------------+

       +======================================================+          +============================================+
       |             IOT EDGE NODE (ALICE)                    |          |          CLOUD GATEWAY (BOB)               |
       |  (Process ID: OS-PID-1001, Edge Host)                |          |  (Process ID: OS-PID-2002, Cloud Host)     |
       |                                                      |          |                                            |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |  | Background QKD Producer Worker (Thread 1)       |  |          |  | Background QKD Consumer Worker       |  |
       |  | - Qiskit Aer Statevector Simulation            |  |          |  | - Measures Qubits in Random Bases    |  |
       |  | - Prepares Random Bases (Z/X) & Qubits         |  |          |  | - Classical Sifting & QBER Check     |  |
       |  | - Cascade 4-Pass Parity Exchange (Classical)   |  |          |  | - Cascade 4-Pass Parity Correction   |  |
       |  | - 2-Universal Toeplitz Hashing over GF(2)      |  |          |  | - 2-Universal Toeplitz Hashing       |  |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |                         | Pushes Key (epoch, key_id) |          |                     | Pushes Key           |
       |                         v                            |          |                     v                      |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |  | Quantum Key Reservoir (QKR)                    |  |          |  | Associative Key Store (AKS)          |  |
       |  | - Thread-Safe Ring Buffer / Deque (B_max = 20) |  |          |  | - Hash Map: { (epoch, key_id) -> key}|  |
       |  | - High/Low Watermarks: B_low=3, B_high=15      |  |          |  | - Multi-Epoch Window (e, e-1, e-2)   |  |
       |  | - Atomic Pop for Encryption                    |  |          |  | - Auto-Prunes Expired Epochs         |  |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |                         | Pops Key                   |          |                     ^ Resolves Key in O(1) |
       |                         v                            |          |                     |                      |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |  | Telemetry Publisher Loop (Thread 2)            |  |          |  | MQTT Ingestion Dispatcher            |  |
       |  | - BME280 Environmental Telemetry Reader        |  |          |  | - Paho-MQTT Thread Network Loop      |  |
       |  | - Invocation Counter (c / M frames)            |  |          |  | - Parses (epoch, key_id, nonce, tag) |  |
       |  | - AES-256-GCM AEAD Encryptor                   |  |          |  | - Fetches Key from AKS in O(1)       |  |
       |  | - Sets Envelope Header (epoch, key_id, mode)   |  |          |  | - AES-256-GCM Decryptor & Tag Verify |  |
       |  | - Starvation Ratchet: HKDF-Expand if B(t) == 0 |  |          |  | - RFC 4303 64-Packet Anti-Replay     |  |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |                         | Publishes Encrypted JSON   |          |                     | Dispatches           |
       |                         v                            |          |                     v                      |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       |  | Paho-MQTT Publisher Client (OS Network Socket) |  |          |  | SQLite 3 Persistent Storage (WAL)    |  |
       |  +------------------------------------------------+  |          |  +--------------------------------------+  |
       +=========================|============================+          +=====================^======================+
                                 |                                                             |
                                 | TCP Port 1883 (Plain) / Port 8883 (TLS v1.3)                |
                                 v                                                             |
                 +=============================================================================|==+
                 |                         ECLIPSE MOSQUITTO MQTT BROKER                          |
                 |                         (Process ID: OS-PID-500, Daemon)                       |
                 |  - Standalone C-based Broker Daemon executing on OS network interface          |
                 |  - Topic: 'iot/telemetry/encrypted' (QoS 1 with PUBACK delivery confirmations) |
                 |  - Zero visibility into plaintext; forwards opaque authenticated envelopes    |
                 +================================================================================+
```

---

## 3. Protocol Message Schema

All encrypted telemetry envelopes transmitted across MQTT topic `iot/telemetry/encrypted` adhere to the canonical schema:

```json
{
  "version": 1,
  "epoch": 104,
  "key_id": "KID-7A39B1E402F8",
  "sec_mode": "QUANTUM_SECURE",
  "seq": 312,
  "device_id": "IOT-SENSOR-NODE-01",
  "nonce": "9a1f4b8c2d0e7f1a3b5c7e9d",
  "ciphertext": "e8a2b5c7...f4",
  "tag": "a1b2c3d4e5f60718293a4b5c6d7e8f90",
  "timestamp_ns": 1732314592481000000
}
```

### Header Fields:
- `epoch` (uint64): Monotonically increasing key generation counter.
- `key_id` (string): Unique 12-byte hex identifier of the quantum key.
- `sec_mode` (enum): 
  - `"QUANTUM_SECURE"`: Encrypted under a 2-universal Toeplitz hashed BB84 key ($H_{\min} \ge 256$).
  - `"DEGRADED_CLASSICAL"`: Encrypted under an ephemeral HKDF ratchet due to reservoir starvation ($B(t) = 0$).
- `seq` (uint64): Monotonic packet sequence number (RFC 4303 anti-replay protection).
- `nonce` (hex string): 96-bit CSPRNG initialization vector (`secrets.token_bytes(12)`).
- `ciphertext` (hex string): AES-256 counter mode payload.
- `tag` (hex string): 128-bit GHASH authentication tag over $AAD \parallel Ciphertext$.

---

## 4. Architectural Sequence Diagrams

### 4.1 Sequence 1: Normal Ingestion with Healthy Reservoir ($B(t) > 0$)

```mermaid
sequenceDiagram
    autonumber
    participant Sensor as BME280 Sensor
    participant Pub as Telemetry Publisher
    participant QKR as Quantum Key Reservoir
    participant Broker as Mosquitto Broker
    participant AKS as Associative Key Store
    participant Sub as Cloud Ingestion Node
    participant DB as SQLite Storage

    Note over Sensor, Pub: Regular Telemetry Sampling Loop (50 Hz)
    Sensor->>Pub: Read (Temp, Humidity, Pressure)
    Pub->>Pub: Increment Invocation Counter (c = c + 1)
    
    alt Invocation Threshold Reached (c >= M)
        Pub->>QKR: pop_key()
        QKR-->>Pub: Return Key (epoch: 104, key_id: KID-7A39, key_bytes)
        Pub->>Pub: Reset Invocation Counter (c = 1)
    else Key Valid (c < M)
        Pub->>Pub: Retain Current Active Key
    end

    Pub->>Pub: AES-256-GCM Encrypt(key, nonce, AAD, payload)
    Pub->>Broker: MQTT PUBLISH QoS 1 [epoch: 104, key_id: KID-7A39, ct, tag]
    Broker-->>Pub: MQTT PUBACK (Packet Delivered)
    
    Broker->>Sub: MQTT Delivery [epoch: 104, key_id: KID-7A39, ct, tag]
    Sub->>AKS: lookup_key(epoch=104, key_id="KID-7A39")
    AKS-->>Sub: Return key_bytes in O(1) time
    
    Sub->>Sub: AES-256-GCM Verify Tag & Decrypt (0.028 ms)
    Sub->>Sub: Check RFC 4303 Sliding Window Anti-Replay (seq=312)
    Sub->>DB: Persist Authenticated Telemetry (WAL)
```

---

### 4.2 Sequence 2: Asynchronous QKD Background Replenishment

```mermaid
sequenceDiagram
    autonumber
    participant Worker as Background QKD Worker
    participant AliceQ as Qiskit BB84 Alice
    participant Quantum as Simulated Quantum Channel
    participant BobQ as Qiskit BB84 Bob
    participant QKR as Alice Key Reservoir
    participant AKS as Bob Associative Key Store

    loop Continuous Watermark Monitor
        Worker->>QKR: get_occupancy()
        QKR-->>Worker: Return B(t)
        
        alt B(t) <= B_low (Threshold Triggered)
            Note over Worker, BobQ: Asynchronous QKD Session Executing in Background
            Worker->>AliceQ: Prepare N=1536 States (Random Bases Z/X)
            AliceQ->>Quantum: Transmit Photons (Depolarizing Noise lambda)
            Quantum->>BobQ: Measure in Random Bases Z/X
            
            AliceQ->>BobQ: Classical Public Basis Sifting
            AliceQ->>BobQ: Parameter Estimation (Sacrifice 25% -> Sample QBER)
            
            alt QBER <= 11% (Pass)
                AliceQ->>BobQ: 4-Pass Cascade Parity Exchange (Track leak_EC)
                AliceQ->>AliceQ: 2-Universal Toeplitz Hash (LHL Bound ell >= 256)
                BobQ->>BobQ: 2-Universal Toeplitz Hash (Derives Identical Key)
                
                AliceQ->>QKR: push_key(epoch=e+1, key_id, key_bytes)
                BobQ->>AKS: register_key(epoch=e+1, key_id, key_bytes)
                Note over QKR, AKS: Both Endpoints Synchronized Asynchronously
            else QBER > 11% (Eve Detected or Noise Surge)
                AliceQ->>AliceQ: Abort Session (Emit Zero Key Material)
                BobQ->>BobQ: Abort Session
            end
        else B(t) >= B_high
            Worker->>Worker: Sleep (Hysteresis Pause 50 ms)
        end
    end
```

---

### 4.3 Sequence 3: QKD Starvation & In-Band Degraded Mode (IBDM)

```mermaid
sequenceDiagram
    autonumber
    participant Pub as Telemetry Publisher
    participant QKR as Key Reservoir (Empty)
    participant Broker as Mosquitto Broker
    participant AKS as Associative Key Store
    participant Sub as Cloud Ingestion Node
    participant DB as SQLite Storage

    Note over Pub, QKR: Reservoir Depleted: B(t) = 0 (Eve Attack or Noise Surge)
    Pub->>Pub: Invocation Limit c = M Reached
    Pub->>QKR: pop_key()
    QKR-->>Pub: STARVATION_ERROR (B(t) == 0)
    
    Note over Pub: Execute In-Band Degraded Mode (IBDM)
    Pub->>Pub: K_ephem = HKDF-Expand(K_last_quantum, info="DEGRADED" || epoch || seq)
    Pub->>Pub: Set sec_mode = "DEGRADED_CLASSICAL"
    Pub->>Pub: AES-256-GCM Encrypt(K_ephem, nonce, AAD, payload)
    
    Pub->>Broker: MQTT PUBLISH QoS 1 [mode: DEGRADED_CLASSICAL, epoch, seq, ct, tag]
    Broker-->>Pub: MQTT PUBACK (Zero Telemetry Stalling!)
    
    Broker->>Sub: Deliver Message
    Sub->>Sub: Detect sec_mode == "DEGRADED_CLASSICAL"
    Sub->>AKS: derive_ephem_key(epoch, seq)
    AKS-->>Sub: Return K_ephem
    
    Sub->>Sub: Verify GMAC Tag & Decrypt Payload
    Sub->>DB: Log Security Alert: "STARVATION_DEGRADED_MODE" (Severity: HIGH)
    Sub->>DB: Persist Telemetry (Marked Status: "DEGRADED_AUTHENTICATED")
    
    Note over Pub, Sub: Telemetry Continues at 50 Hz with ZERO Dropped Packets
```

---

### 4.4 Unified Finite State Machine (FSM)

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED
    
    UNINITIALIZED --> INITIALIZING : Boot & Generate Root Key
    INITIALIZING --> HEALTHY : Initial Keys Loaded (B(t) >= B_low)
    
    state HEALTHY {
        [*] --> ACTIVE_STREAMING
        ACTIVE_STREAMING --> POP_KEY : Invocation c >= M
        POP_KEY --> ACTIVE_STREAMING : Key Popped (B(t) > B_low)
    }
    
    HEALTHY --> DEPLETING : B(t) < B_low (Background Worker Triggered)
    
    state DEPLETING {
        [*] --> RUN_BACKGROUND_QKD
        RUN_BACKGROUND_QKD --> REPLENISHED : QKD Success (B(t) reaches B_high)
        RUN_BACKGROUND_QKD --> CRITICAL_DEPLETION : QKD Aborts (QBER > 11%)
    }
    
    DEPLETING --> HEALTHY : REPLENISHED
    DEPLETING --> STARVED : Reservoir Exhausted (B(t) == 0)
    
    state STARVED {
        [*] --> ACTIVATE_IBDM
        ACTIVATE_IBDM --> STREAMING_DEGRADED : HKDF-Expand Ratchet Active
        STREAMING_DEGRADED --> BACKGROUND_RETRY : Continuous QKD Polling
    }
    
    STARVED --> RECOVERING : Valid Quantum Key Distilled
    
    state RECOVERING {
        [*] --> RESTOCK_RESERVOIR
        RESTOCK_RESERVOIR --> SYNC_EPOCH : Push Fresh Quantum Epoch
    }
    
    RECOVERING --> HEALTHY : Epoch Synchronized (Mode -> QUANTUM_SECURE)
```

---

## 5. Component Responsibility & Codebase Mapping Table

```
+--------------------------------------------------------------------------------------------------------------------+
|                                    COMPONENT RESPONSIBILITY & MIGRATION MATRIX                                     |
+--------------------------+-----------------------+--------------------+--------------------------------------------+
| System Component         | Target File Path      | Status             | Technical Responsibility                   |
+--------------------------+-----------------------+--------------------+--------------------------------------------+
| Quantum Simulation Core  | qkd/bb84.py           | RETAIN UNCHANGED   | Qiskit circuit execution, Z/X bases prep   |
| Cascade Reconciliation   | qkd/postprocessing/   | RETAIN UNCHANGED   | 4-pass modified Cascade error correction,  |
|                          | reconciliation.py     |                    | exact parity leakage tracking (leak_EC)    |
| Toeplitz Privacy Amplif. | qkd/postprocessing/   | RETAIN UNCHANGED   | 2-universal Toeplitz hashing over GF(2),   |
|                          | privacy_amplif.py     |                    | Leftover Hash Lemma length derivation      |
| Cryptographic Utilities  | iot_client/crypto.py  | RETAIN UNCHANGED   | AES-256-GCM AEAD encryption & tag verify   |
| SQLite Telemetry Schema  | cloud_receiver/db.py  | MINOR EXTENSION    | Add `epoch` and `sec_mode` schema columns  |
| Decoupled Key Reservoir  | qkd/reservoir.py      | COMPLETELY NEW     | Thread-safe ring buffer, watermarks,       |
|                          |                       |                    | atomic pop, expiration & starvation hooks  |
| Background QKD Worker    | qkd/async_worker.py   | COMPLETELY NEW     | Decoupled thread running QKD loop,         |
|                          |                       |                    | replenishment control, QBER monitoring     |
| Key Lifecycle Manager    | qkd/key_lifecycle.py  | MAJOR REFACTOR     | Remove synchronous `_do_rekey()` blocking; |
|                          |                       |                    | implement non-blocking pop & IBDM ratchet  |
| IoT Sensor Client        | iot_client/sensor.py  | REFACTOR           | Publish with `(epoch, key_id, sec_mode)`;  |
|                          |                       |                    | zero-blocking telemetry streaming          |
| Cloud Receiver Engine    | cloud_receiver/rec.py | MAJOR REFACTOR     | Replace trial decryption with $O(1)$ AKS   |
|                          |                       |                    | hash map lookup; handle IBDM alerts        |
| Multi-Epoch Key Store    | cloud_receiver/aks.py | COMPLETELY NEW     | Associative storage for active & retiring  |
|                          |                       |                    | key epochs; thread-safe O(1) resolution    |
+--------------------------+-----------------------+--------------------+--------------------------------------------+
```

---
*Deliverable 5 complete. Threat modeling and security verification follow in Deliverable 6.*
