# Q-Res System Architecture
## Asynchronous Quantum Key Reservoir with Adaptive Rate Matching for Secure MQTT Telemetry

---

## 1. Executive Summary

**Q-Res** is an asynchronous key-management architecture engineered to resolve the fundamental rate-mismatch between stochastic quantum key distribution (QKD) distillation rates and deterministic IoT telemetry traffic.

Prior prototypes interleave QKD simulations directly into the IoT telemetry publishing loop ("Stop-and-Wait"), causing repetitive thread-blocking freezes (418–451 ms) upon key exhaustion. In contrast, Q-Res completely decouples key production from telemetry encryption through an asynchronous producer-consumer reservoir, deterministic $O(1)$ associative key indexing, and a cryptographically bounded In-Band Degraded Mode (IBDM) fallback ratchet.

```
+--------------------------------------------------------------------------------------------------+
|                                    Q-RES ARCHITECTURE OVERVIEW                                   |
+--------------------------------------------------------------------------------------------------+

   [ Alice / Quantum Node ]                                           [ Bob / Cloud Edge Node ]
+----------------------------+                                     +-------------------------------+
|     AsyncQKDWorker         |                                     |    Authenticated Distribution |
|  - Qiskit Aer BB84 Sim     |                                     |    Socket Server (TLS/AEAD)   |
|  - Cascade Reconciliation  |--- Out-of-Band Key Distribution --->|  - Port 8443                  |
|  - Toeplitz Hash (PA)      |    (Frame-Length Prefixed AES-GCM)  |  - Mutual Auth Verification   |
+--------------+-------------+                                     +---------------+---------------+
               | KeyRecord                                                         | KeyRecord
               v (push_key)                                                        v (register_key)
+----------------------------+                                     +-------------------------------+
|    QuantumKeyReservoir     |                                     |   AssociativeKeyStore (AKS)   |
|  - Capacity = 20 keys      |                                     |  - Primary: (epoch, key_id)   |
|  - Dynamic B_low, B_high   |                                     |  - O(1) Exact Dict Retrieval  |
|  - Atomic FIFO Pop         |                                     |  - Zero Trial Decryption      |
+--------------+-------------+                                     +---------------+---------------+
               | pop_key() [O(1)]                                                  ^
               v                                                                   | key bytes [O(1)]
+----------------------------+                                     +---------------+---------------+
|    IoTSensorClientQRes     |                                     |       CloudReceiverQRes       |
|  - Non-blocking Encrypt    |==== In-Band MQTT Encrypted Telemetry ==>|  - Strict O(1) AKS Lookup |
|  - In-Band Protocol Header |     (Topic: iot/secure/data, QoS 1) |  - AES-256-GCM + GMAC Verify  |
|  - IBDM HKDF Ratchet       |                                     |  - Anti-Replay Sliding Window |
+----------------------------+                                     +-------------------------------+
```

---

## 2. Process and Network Boundaries

In strict compliance with distributed systems security principles, **no key material is transferred via in-process Python callbacks or shared-memory references between publisher and receiver**.

1. **IoT Sensor Node (Publisher Process):**
   - Owns local `QuantumKeyReservoir`.
   - Consumes keys atomically in $O(1)$.
   - Connects as an MQTT client to Eclipse Mosquitto (port 1883/8883).
   - Never shares memory with the cloud receiver.

2. **QKD Generation Node:**
   - Runs `AsyncQKDWorker` in an independent background thread/process.
   - Distills keys using Qiskit Aer, modified 4-pass Cascade error correction, and Toeplitz matrix hashing.
   - Pushes validated keys into the local reservoir.
   - Dispatches keys to the remote Cloud Receiver over an authenticated TCP socket (`AuthenticatedKeyDistributionServer` / `AuthenticatedKeyDistributionClient`) using AES-256-GCM framing.

3. **Cloud Receiver Node (Subscriber Process):**
   - Owns the `AssociativeKeyStore` (AKS).
   - Receives out-of-band key distributions and registers them into AKS indexed by `(epoch, key_id)`.
   - Listens to MQTT topic `iot/secure/data`.
   - Performs deterministic $O(1)$ key lookup without trial decryption.
   - Verifies 128-bit GMAC authentication tags and enforces RFC 4303 sliding window anti-replay filtering.

---

## 3. End-to-End Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant QKD as AsyncQKDWorker
    participant Res as QuantumKeyReservoir
    participant Sensor as IoTSensorClientQRes
    participant Broker as Mosquitto MQTT Broker
    participant Recv as CloudReceiverQRes
    participant AKS as AssociativeKeyStore

    Note over QKD,AKS: Asynchronous Key Distillation Phase
    loop Continuous Background Simulation
        QKD->>QKD: Execute BB84 (1536 qubits) + Cascade + Toeplitz
        alt QBER <= 11.0%
            QKD->>Res: push_key(KeyRecord[epoch, key_id, key_bytes])
            QKD-->>AKS: Authenticated Key Distribution (Socket / Callback)
            AKS->>AKS: register_key(epoch, key_id, key_bytes)
        else QBER > 11.0% (Eve Detected)
            QKD->>QKD: Abort session, zeroize buffers, sleep backoff
        end
    end

    Note over Sensor,Recv: High-Frequency Telemetry Transmission
    loop Continuous IoT Telemetry Stream (10-100 Hz)
        Sensor->>Sensor: Check active key invocation count (M <= 3)
        alt Key Expired or Limit Reached
            Sensor->>Res: pop_key() [Atomic O(1)]
            alt Reservoir Pop Success
                Res-->>Sensor: KeyRecord (NORMAL_QUANTUM)
                Sensor->>Sensor: Update active key & epoch
            else Reservoir Starvation (Empty)
                Sensor->>Sensor: Enter IBDM: derive degraded key via HKDF
            end
        end

        Sensor->>Sensor: AES-256-GCM Encrypt(reading, nonce, key)
        Sensor->>Broker: MQTT PUBLISH (topic, payload_envelope)
        Broker->>Recv: MQTT DELIVER (topic, payload_envelope)

        Note over Recv,AKS: Deterministic O(1) Decryption & Verification
        alt Normal Quantum Mode
            Recv->>AKS: lookup_key(epoch, key_id)
            AKS-->>Recv: key_bytes [O(1) Exact Match]
        else Degraded Classical Mode
            Recv->>AKS: derive_degraded_key(epoch, key_id, root_epoch, root_key_id)
            AKS-->>Recv: Ephemeral degraded session key [HKDF-Expand]
        end

        Recv->>Recv: AES-256-GCM Authenticated Decrypt & GMAC Verify
        Recv->>Recv: RFC 4303 Sliding Window Anti-Replay Check (Window=64)
        Recv->>Recv: Persist Telemetry
    end
```

---

## 4. In-Band Telemetry Packet Framing

Every MQTT message published by `IoTSensorClientQRes` transmits self-describing protocol metadata in the transport envelope:

```json
{
  "device_id": "IOT-QRES-NODE-01",
  "seq": 142,
  "epoch": 12,
  "key_id": "QKID-7A39F1C8402D",
  "sec_mode": "QUANTUM_SECURE",
  "timestamp_ns": 1732354800123456789,
  "nonce": "B64_96BIT_NONCE==",
  "ciphertext": "B64_CIPHERTEXT==",
  "tag": "B64_128BIT_GMAC_TAG==",
  "payload_size_bytes": 112,
  "root_epoch": 12,
  "root_key_id": "QKID-7A39F1C8402D"
}
```

### Header Fields Specification

| Field Name | Type | Description | Security Implication |
| :--- | :--- | :--- | :--- |
| `device_id` | `string` | Unique hardware identifier of the publisher | Binds telemetry stream to authenticated endpoint |
| `seq` | `int64` | Monotonically increasing 64-bit sequence counter | Enforces strict replay protection via RFC 4303 sliding window |
| `epoch` | `int` | Monotonically increasing key rotation epoch | Prevents epoch-desynchronization across client and server |
| `key_id` | `string` | 64-bit cryptographically random key identifier | Enables direct $O(1)$ hash table retrieval in AKS |
| `sec_mode` | `string` | `"QUANTUM_SECURE"` or `"DEGRADED_CLASSICAL"` | Explicit signaling of cryptographic provenance |
| `timestamp_ns` | `int64` | Nanosecond precision transit origin timestamp | Evaluates end-to-end delivery latency and queue delay |
| `nonce` | `string` | Base64-encoded 96-bit AES-GCM IV | Guaranteed unique via combined CSPRNG and sequence counter |
| `ciphertext` | `string` | Base64-encoded AES-256-GCM encrypted payload | Confidentiality protection |
| `tag` | `string` | Base64-encoded 128-bit Galois Message Authentication Code | Cryptographic integrity and authenticity verification |
| `root_epoch` | `int` | Epoch of quantum root key (present in IBDM mode) | Synchronizes sender and receiver HKDF ratchets |
| `root_key_id` | `string` | Identifier of quantum root key (present in IBDM mode) | Eliminates key race conditions during background QKD generation |

---

## 5. Associative Key Store (AKS) Architecture

The `AssociativeKeyStore` completely replaces legacy trial decryption.

### Legacy vs. Q-Res Key Retrieval

```
[ Legacy Prototype: O(K) Trial Decryption ]
Packet Arrives -> Try Key 1 -> Decrypt -> Tag Error -> Try Key 2 -> Decrypt -> Success!
Complexity: O(K) cryptographic decrypt operations. Incurred 4.2 ms CPU waste under K=10.
Vulnerability: Timing side-channel, CPU exhaustion, potential tag collision risk under corrupt payloads.

[ Q-Res Associative Key Store: O(1) Exact Indexing ]
Packet Arrives -> Read (epoch, key_id) from header -> AksStore[(epoch, key_id)] -> Key Bytes Found in 6 us!
Complexity: Exactly 1 dictionary lookup O(1), exactly 1 AES-GCM verification.
Zero trial decryptions. Immediate rejection of unknown or forged key IDs.
```

### Epoch Retention and Memory Bound
To prevent unbounded memory growth on long-running deployments, AKS maintains a sliding epoch window:
$$\text{Cutoff Epoch} = \text{Active Epoch} - \text{Max Retained Epochs}$$
All entries with $\text{Epoch} < \text{Cutoff Epoch}$ are automatically pruned, bounding resident memory to $O(W \cdot K_{\text{epoch}})$.

---

## 6. Adaptive Key Rate Controller

The `AdaptiveRateController` dynamically calculates:
1. **Demand Velocity ($R_d$):**
   $$R_d = \frac{\Delta K_{\text{consumed}}}{\Delta t} \quad [\text{keys/second}]$$
2. **Production Velocity ($R_p$):**
   $$R_p = \frac{\Delta K_{\text{produced}}}{\Delta t} \quad [\text{keys/second}]$$
3. **Time-to-Starvation ($T_{\text{starve}}$):**
   $$T_{\text{starve}} = \frac{N_{\text{current}}}{R_d - R_p} \quad (\text{if } R_d > R_p)$$

When $T_{\text{starve}} < 2.0$ seconds or burst demand is detected, the controller dynamically scales the low watermark:
$$B_{\text{low}}^{\text{dynamic}} = \max\left(B_{\text{low}}^{\text{base}}, \left\lceil 0.4 \cdot R_d \right\rceil\right)$$
Simultaneously, under elevated channel noise ($\text{QBER} > 0.04$), the controller instructs the QKD worker to upscale block sizes from $N=1536$ to $N=3072$ to compensate for Cascade parity leakage and satisfy the Leftover Hash Lemma.
