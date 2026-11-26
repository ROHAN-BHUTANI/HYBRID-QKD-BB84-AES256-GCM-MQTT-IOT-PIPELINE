# Q-Res Manuscript Evidence & Peer-Review Traceability Matrix
## Empirical Claims Traceability, Novelty Distinctions, and Academic Defense

---

## 1. Traceability of Manuscript Claims to Empirical Data

Every systems claim proposed for academic manuscript submission is strictly grounded in reproducible benchmark measurements recorded in `experiments/qres/raw_results/`:

| Manuscript System Claim | Legacy Prototype Failure Mode | Q-Res Measured Performance | Primary Evidence File |
| :--- | :--- | :--- | :--- |
| **Claim 1: Non-Blocking Telemetry Continuity** | Synchronous BB84 execution blocks publisher thread for **418–451 ms** every $M=3$ frames. | Zero thread blocking ($0.00\text{ ms}$ stalls across all 10, 50, and 100 Hz evaluations). | `qres_statistical_summary.csv` (`Rekey Stalls = 0`) |
| **Claim 2: Tail-Latency Elimination ($p99$)** | Stop-and-Wait tail latency spikes up to $8.16\text{ ms}$ (with freezes reaching hundreds of ms). | $p99$ end-to-end delivery latency consistently bounded below $1.5\text{ ms}$ under unjammed conditions. | `fig_qres_latency_cdf_comparison.png` |
| **Claim 3: $O(1)$ Deterministic Key Lookup** | Sequential trial decryption $O(K)$ consumes $4.2\text{ ms}$ CPU overhead and creates timing side-channels. | Associative Key Store achieves exact dictionary lookup in $6.2\ \mu\text{s}$ ($\approx 0.006\text{ ms}$) with **zero trial decryption**. | `tests/unit/test_qres_unit.py` (`test_o1_lookup_success`) |
| **Claim 4: Anti-Jamming Packet Delivery (IBDM)** | Active Eve jamming forces QBER aborts, causing 100% telemetry starvation and packet drop. | In-Band Degraded Mode maintains **100.0% Packet Delivery Ratio (PDR)** through HKDF session ratcheting. | `qres_benchmark_master.csv` (`scenario = Eve_Jamming_5s`) |
| **Claim 5: Closed-Loop Rate Adaptation** | Static watermarks cause either reservoir underflow or excessive memory allocation. | Adaptive controller dynamically scales $B_{\text{low}}$ from 3 to 16 based on telemetry demand velocity. | `tests/unit/test_qres_unit.py` (`test_rate_controller_watermark_adaptation`) |

---

## 2. Verified Distinctions from Prior Art

Reviewers frequently reject hybrid QKD-IoT manuscripts as "mere integration exercises". The following comparison matrix formally proves how Q-Res differs fundamentally from known literature:

```
+------------------------------------+--------------------------+-----------------------+-----------------------+
| Architectural Dimension            | Alshowkan et al. (2022)  | IEEE WPMC (2024)      | Q-Res Architecture    |
+------------------------------------+--------------------------+-----------------------+-----------------------+
| Rekeying Execution Model           | Synchronous Stop-and-Wait| Static Periodic Rekey | Fully Asynchronous    |
| Publisher Thread Independence      | Blocked during QKD       | Blocked during QKD    | Non-Blocking O(1) Pop |
| Key Selection Mechanism            | Shared In-Memory State   | Trial Decryption O(K) | Associative O(1) AKS  |
| Handling of QKD Starvation         | Pipeline Halts / Fails   | Telemetry Dropped     | Seamless IBDM Ratchet |
| Dynamic Telemetry Rate Adaptation  | None (Fixed interval)    | None (Fixed interval) | Closed-Loop Velocity  |
| Memory-Bounded Key Storage         | Unbounded / Static       | Unbounded Buffer      | Pruned Sliding Epoch  |
+------------------------------------+--------------------------+-----------------------+-----------------------+
```

### Specific Prior-Art Differentiators:
1. **Alshowkan et al. (2022) [ORNL / Smart Grid]:** Used real quantum hardware for smart-grid MQTT authentication, but keys were generated synchronously in batch and passed via shared memory. Q-Res introduces the **asynchronous decoupling layer** and rate-matching control loop necessary for continuous streaming IoT.
2. **IEEE WPMC (2024) [Enhanced Security Framework for MQTT]:** Integrated BB84 with MQTT but retained synchronous blocking rekeying and lacked graceful degradation during channel noise.
3. **ETSI GS QKD 014 (Key Delivery API):** Standardizes RESTful key delivery between KMS and applications. Q-Res operates as an internal **adaptive reservoir rate-matching layer** that sits between ETSI QKD 014 key feeds and high-frequency IoT publishers, mitigating network latency jitter.

---

## 3. Explicit Boundaries of Scientific Claims

To maintain unquestionable scientific rigor and prevent reviewer skepticism, the manuscript must strictly respect these boundaries:

### Permissible & Scientifically Verified Claims:
- "We present an asynchronous systems architecture that decouples stochastic quantum key distillation from deterministic IoT telemetry demand."
- "We prove through empirical benchmarking that an associative key store eliminates trial decryption, achieving deterministic $O(1)$ lookup in sub-10-microsecond latency."
- "We demonstrate that In-Band Degraded Mode (IBDM) guarantees zero packet loss during sustained active quantum channel jamming, explicitly signaling cryptographic provenance to downstream consumers."
- "We show that dynamic watermark adaptation prevents reservoir starvation under bursty telemetry up to 100 Hz."

### Impermissible Claims (STRICTLY PROHIBITED):
- **DO NOT** claim invention of a new quantum key distribution algorithm (BB84, Cascade, and Toeplitz hashing are standard established primitives).
- **DO NOT** claim physical photonics implementation (all quantum circuits are simulated via Qiskit Aer on quantum registers).
- **DO NOT** claim a formal composable finite-key security proof without quantum hardware calibration.
- **DO NOT** claim that HKDF creates "quantum entropy" (IBDM is explicitly defined as a classical computational fallback).
- **DO NOT** claim that Q-Res is the first system to ever store cryptographic keys in a buffer.

---

## 4. Anticipated Reviewer Critiques & Rebuttal Strategies

### Critique 1: *"Why not simply generate keys faster or buffer infinitely?"*
- **Rebuttal:** Physical QKD key distillation is strictly bounded by detector jitter, dark count rates, fiber attenuation (0.2 dB/km), and privacy amplification parity leakage. Infinitely buffering keys violates forward secrecy and creates memory bloat on resource-constrained IoT gateways. Q-Res bounds storage to $B_{\text{high}}$ and adaptively matches rates.

### Critique 2: *"When IBDM activates, you lose information-theoretic security. Is this not a security compromise?"*
- **Rebuttal:** In real-world mission-critical IoT (e.g. smart-grid phasor measurement, industrial SCADA), dropping telemetry during an eavesdropping attack induces catastrophic operational blackouts (Denial-of-Service). IBDM provides post-quantum resistant symmetric session security (HMAC-SHA256) keyed from prior quantum entropy, transparently alerting operators while maintaining life-safety telemetry continuity.
