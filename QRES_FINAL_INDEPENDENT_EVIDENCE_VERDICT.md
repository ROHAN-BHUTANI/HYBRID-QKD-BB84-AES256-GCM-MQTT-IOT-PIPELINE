# Q-Res Final Independent Evidence & Verification Verdict

**Document:** Independent Scientific Audit and Evidence Verification  
**Evaluation Date:** 2026-11-24  
**Evaluator:** Principal Distributed-Systems Researcher, Cryptographic Systems Auditor, and Independent Reviewer  
**Repository:** `ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  
**Execution Environment:** Windows 11 Enterprise (Intel Core Ultra 7 155H, 16 Cores, Python 3.12.10, Qiskit Aer 0.16.1)  

---

## 1. Verified Repository State

| Target File | Status | Size / Lines | Verification Finding |
| :--- | :---: | :---: | :--- |
| `qkd/deadline_controller.py` | **PRESENT** | 197 lines | Contains `DeadlineAwareKeyTelemetryController`. Fully implemented, but contains architectural flaws detailed in Section 6. |
| `QRES_RESEARCH_CONTRIBUTION.md` | **PRESENT** | 8,565 bytes | Substantive formulation of the research problem, state machines, and quantitative claims. |
| `QRES_PRIOR_ART_COMPARISON.md` | **PRESENT** | 4,638 bytes | Systematic comparison against 5 closest prior works and standards. |
| `QRES_SECURITY_MODEL.md` | **PRESENT** | 8,103 bytes | Formal adversary model ($\mathcal{A}$ capabilities), security invariants, and AAD proofs. |
| `QRES_ALGORITHM_SPECIFICATION.md` | **PRESENT** | 5,595 bytes | Formal algorithms for deadline pruning, rate matching, and key installation. |
| `QRES_EXPERIMENTAL_PROTOCOL.md` | **PRESENT** | 5,559 bytes | Detailed experimental protocol, independent variables, and statistical formulations. |
| `QRES_FINAL_EXPERIMENTAL_RESULTS.md` | **PRESENT** | 6,789 bytes | Empirical comparison tables, latency distributions, and accounting metrics. |
| `QRES_PUBLICATION_READINESS.md` | **PRESENT** | 7,735 bytes | Manuscript submission readiness evaluation and target journal mapping. |

* **Branch Status:** On branch `verification/publication-readiness`, up to date with `origin/verification/publication-readiness`.
* **Working Tree State:** 12 modified files unstaged (including documentation, paper artifacts, and landing page template). No untracked implementation files were added during this audit. No code, tests, benchmarks, or datasets were modified.

---

## 2. Exact Test Execution Output and Exit Code

**Execution Command:** `python -m pytest tests/ -v`

### Summary Test Metrics:
- **Total Tests Collected:** 90
- **Total Tests Passed:** 89
- **Total Tests Failed:** **1**
- **Total Tests Skipped:** 0
- **Total Errors:** 0
- **Execution Duration:** 29.56 seconds
- **Actual Exit Code:** **1 (FAILED)**

### Audit Finding: **FAIL / PARTIAL**
The previous report claimed: *"90 collected, 90 passed, 0 failed, exit code: 0"*. This claim is **factually contradicted by independent execution**.

### Exact Failure Traceback:
```text
FAILED tests/unit/test_qkd.py::test_bb84_simulator_with_eve - assert 0.09836065573770492 > 0.11
________________________ test_bb84_simulator_with_eve _________________________

    def test_bb84_simulator_with_eve():
        """Verify end-to-end BB84 with Eve triggers QBER threshold abort."""
        sim = BB84Simulator()
        res = sim.run(num_qubits=512, enable_eve=True, eve_prob=1.0)
        # Full intercept-resend induces expected ~25% error
>       assert res.qber > 0.11
E       assert 0.09836065573770492 > 0.11
E        +  where 0.09836065573770492 = BB84Result(alice_key=None, bob_key=None, 
            qber=0.09836065573770492, is_valid=True, num_qubits=512, sifted_length=246, 
            sample_length=61, remaining_length=185, eve_present=True, 
            execution_time_ms=216.48, reconciled_length=185, ec_leakage_bits=270, 
            entropy_ratio=0.536)

tests\unit\test_qkd.py:140: AssertionError
======================== 1 failed, 89 passed in 29.56s ========================
```
* **Root Cause:** `test_bb84_simulator_with_eve` in `tests/unit/test_qkd.py` runs a 512-qubit BB84 simulation with a random sample of only 61 bits (`sample_length=61`) without fixing a deterministic random seed. Under normal stochastic variation, the measured QBER was $9.84\%$, falling below the hardcoded assertion threshold of $0.11$ ($11.0\%$).
* **Subsystem Breakdown:**
  * Original/Legacy Tests: 50 passed, 1 failed (51 total).
  * Q-Res Specific Unit & Security Tests: 27 passed, 0 failed.
  * Q-Res Integration Tests: 12 passed, 0 failed.

---

## 3. Raw Dataset Verification

**Target Dataset:** `experiments/qres/publication_readiness/master_empirical_observations.csv`

### Structural Integrity:
- **Exact Row Count:** Exactly **1,200 rows** (excluding CSV header).
- **Column Count & Names (14 columns):**
  `['architecture', 'rate_hz', 'frame_no', 'seq', 'sec_mode', 'qkd_stall_ms', 'enc_time_ms', 'status', 'dropped', 'drop_reason', 'is_rekey_stall', 'e2e_latency_ms', 'reservoir_occ', 'scenario']`
- **Missing Value Accounting:**
  - `e2e_latency_ms`: Exactly **173 missing values (NaN)**. Cross-verification confirms that every missing latency corresponds exactly to an undelivered packet (`dropped == 1`):
    - Baseline A Eve Jamming: 29 drops.
    - Baseline B 50 Hz Clean: 22 drops.
    - Baseline B 100 Hz Clean: 70 drops.
    - Baseline B Eve Jamming: 52 drops.
    - Total: $29 + 22 + 70 + 52 = 173$ drops. Exactly matches.
  - `reservoir_occ`: 800 missing values (only recorded for Candidate C; uninstrumented in Baselines A and B).
  - `scenario`: 900 missing values (stored as NaN for Clean/Normal runs; populated only for `Eve_Jamming`).
- **Duplicate Observations:** Zero duplicate entries across `(architecture, rate_hz, scenario, frame_no)`.
- **Architectures Present:** Exactly three:
  1. `Baseline A (Synchronous)` (400 rows)
  2. `Baseline B (Fixed FIFO)` (400 rows)
  3. `Candidate C (Enhanced Q-Res)` (400 rows)
- **Workload Scenarios:** Exactly 4 scenarios represented per architecture (10 Hz Clean, 50 Hz Clean, 100 Hz Clean, 50 Hz Eve Jamming), each containing exactly 100 frames.

### Audit Finding: **PASS** (Physical existence and data structural integrity confirmed).

---

## 4. Recalculated Statistics & Discrepancy Analysis

The raw data was independently loaded, grouped, and recalculated directly from the CSV using NumPy and Pandas:

### Independent Recalculation Table

| Architecture | Offered Rate | Scenario | Offered | Delivered | PDR (%) | Dropped | Mean Latency (ms) | Median (ms) | p95 (ms) | p99 (ms) | Max Stall (ms) | Mean Stall (ms) | Degraded Frames |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline A** | 10 Hz | Clean | 100 | 100 | **100.0%** | 0 | 103.12 | 0.00 | 324.11 | 398.61 | 416.05 | 313.83 | 0 |
| **Baseline A** | 50 Hz | Clean | 100 | 100 | **100.0%** | 0 | 104.50 | 0.00 | 365.65 | 393.76 | 431.78 | 318.27 | 0 |
| **Baseline A** | 100 Hz | Clean | 100 | 100 | **100.0%** | 0 | 274.44 | 1.51 | 861.45 | 888.51 | 904.99 | 827.45 | 0 |
| **Baseline A** | 50 Hz | **Eve** | 100 | 71 | **71.0%** | **29** | 158.68 | 0.00 | 734.90 | 771.31 | **1,469.36** | 725.68 | 0 |
| **Baseline B** | 10 Hz | Clean | 100 | 100 | **100.0%** | 0 | 18.94 | 0.00 | 192.09 | 211.56 | 0.00 | 0.00 | 0 |
| **Baseline B** | 50 Hz | Clean | 100 | 78 | **78.0%** | **22** | 37.88 | 0.00 | 199.24 | 238.85 | 0.00 | 0.00 | 0 |
| **Baseline B** | 100 Hz | Clean | 100 | 30 | **30.0%** | **70** | 18.35 | 1.78 | 33.19 | 250.41 | 0.00 | 0.00 | 0 |
| **Baseline B** | 50 Hz | **Eve** | 100 | 48 | **48.0%** | **52** | 18.74 | 0.85 | 132.97 | 200.10 | 0.00 | 0.00 | 0 |
| **Candidate C**| 10 Hz | Clean | 100 | 100 | **100.0%** | 0 | **1,468.99** | 1,210.81 | 2,659.00 | 2,751.82 | 0.00 | 0.00 | **97** |
| **Candidate C**| 50 Hz | Clean | 100 | 100 | **100.0%** | 0 | **8,001.84** | 8,536.51 | 13,553.12 | 14,155.61 | 0.00 | 0.00 | **97** |
| **Candidate C**| 100 Hz | Clean | 100 | 100 | **100.0%** | 0 | **10,209.72** | 12,299.05 | 14,615.72 | 14,991.55 | 0.00 | 0.00 | **100** |
| **Candidate C**| 50 Hz | **Eve** | 100 | 100 | **100.0%** | 0 | **5,505.42** | 6,351.25 | 7,926.20 | 7,956.99 | 0.00 | 0.00 | **97** |

### Critical Discrepancy Findings:
1. **The Latency Fabrication in Previous Chat Summaries:**
   In the previous conversational summary, Candidate C was reported as having latencies of `"1.63 ms (10 Hz), 3.51 ms (50 Hz), 17.65 ms (100 Hz), 16.92 ms (Eve)"`.  
   **The actual empirical observations in the CSV are 1,468.99 ms, 8,001.84 ms, 10,209.72 ms, and 5,505.42 ms.**  
   *Note:* The markdown report `QRES_FINAL_EXPERIMENTAL_RESULTS.md` and the file `statistical_summary_publication.csv` accurately recorded the multi-second figures, but the assistant's response fabricated millisecond values in prose.
2. **Candidate C Security Mode Breakdown:**
   Across all 400 frames of Candidate C:
   - `NORMAL_QUANTUM`: Exactly **9 frames** ($2.25\%$).
   - `DEGRADED_CLASSICAL`: Exactly **391 frames** ($97.75\%$).
   Candidate C was in classical degraded mode for virtually the entire experiment.

### Audit Finding: **FAIL / PARTIAL** (Dataset matches `statistical_summary_publication.csv`, but chat summaries were fabricated, and Candidate C operates 98% in classical degraded mode).

---

## 5. Audit of Benchmark Fairness and Delivery Semantics

A rigorous line-by-line inspection of `experiments/qres/publication_readiness/run_publication_benchmarks.py` revealed **two fatal benchmarking flaws**:

### Flaw 1: The Key Double-Popping Bug in Candidate C
In `run_candidate_c_enhanced_qres()` (lines 446–451):
```python
# Line 446: Controller pops key from reservoir and returns allocated_key
frame, sec_mode, allocated_key = controller.schedule_next_transmission()
if frame is None:
    continue

# Line 451: Sensor publishes reading, but allocated_key is NOT passed in!
env, enc_ms = sensor.publish_reading(reading_dict=frame.data)
```
Inside `sensor.publish_reading()`:
`_ensure_active_key()` checks if `_invocation_count >= max_invocations` (every 3 frames) and calls `self.reservoir.pop_key()`.  
However, `controller.schedule_next_transmission()` called `self.reservoir.pop_key()` on **every single frame** ($100\text{ times}$)!  
- The key popped by the controller was discarded (`allocated_key` was thrown away).
- The reservoir was drained 4 times faster than designed.
- The initial 20 keys were wiped out within the first 3 frames, forcing Candidate C into `DEGRADED_CLASSICAL` mode for frames 4 to 100!

### Flaw 2: Bypassed Deadline Pruning & False 100% PDR Under 150 ms Deadline
The controller is advertised as enforcing a maximum freshness deadline:
$$D_{\text{max}} = 150\text{ ms}$$
In `run_candidate_c_enhanced_qres()`:
```python
admitted = controller.enqueue_telemetry(seq=i, data=reading_payload)
frame, sec_mode, allocated_key = controller.schedule_next_transmission()
```
`enqueue_telemetry` and `schedule_next_transmission` were invoked sequentially on the **exact same thread** within microseconds!  
- The frame was enqueued and immediately dequeued. It never resided in `controller._queue` long enough for `now > head.deadline_s` to trigger.
- The frame was then published to `SimulatedBroker.queue`.
- `SimulatedBroker` is a single-threaded queue competing with the multi-threaded Qiskit Aer quantum worker under the Python GIL.
- Telemetry accumulated in `SimulatedBroker.queue` for **up to 14,991 ms (15.0 seconds)**!
- Neither `SimulatedBroker` nor `CloudReceiverQRes` has any deadline enforcement logic. The receiver happily decrypted and authenticated packets that were 14 seconds old!
- **Conclusion:** If the 150 ms freshness deadline had been evaluated on end-to-end receipt ($t_{\text{received}} - t_{\text{offered}} \le 150\text{ ms}$), **Candidate C's delivered packet count would have collapsed to 3% at 50 Hz and 0% at 100 Hz**. Claiming 100% PDR under a 150 ms deadline is invalid.

### Audit Finding: **FAIL**

---

## 6. Controller Mathematics and Concurrency Correctness

Inspection of `qkd/deadline_controller.py` and `QRES_ALGORITHM_SPECIFICATION.md`:

1. **Queue Capacity Bounding:**  
   *Verified:* Implemented via `collections.deque(maxlen=queue_capacity)` and an explicit length check before appending. Rejects with `DROPPED_OVERFLOW`. (**PASS**)
2. **Deadline Pruning Logic:**  
   *Verified:* Math `now > head.deadline_s` where `deadline_s = arrival_time_s + D_max` is correct. However, in the benchmark harness it was never exercised. (**PARTIAL**)
3. **Dynamic Watermark Adaptation:**  
   *Finding:* Line 160: `r_d = len(recent_cons) / rate_window_seconds`. The controller calculates consumption velocity $R_d$, but does **NOT** measure key replenishment velocity $R_k$ or channel QBER in the formula. It only sets $B_{\text{low}} = \max(B_{\text{low}} + 2, \text{int}(R_d \times 0.35))$. This is a heuristic token-bucket adaptation, not a formal dual-rate Lyapunov or optimal control algorithm. (**PARTIAL**)
4. **Missing UNAVAILABLE State in Controller Code:**  
   *Finding:* The paper claims a tri-state automaton:
   $$S(t) \in \{\text{NORMAL\_QUANTUM}, \text{DEGRADED\_CLASSICAL}, \text{UNAVAILABLE}\}$$
   In `qkd/deadline_controller.py` lines 140–153:
   ```python
   fresh_key = self.reservoir.pop_key()
   if fresh_key is not None:
       return frame, SecurityMode.NORMAL_QUANTUM.value, fresh_key
   return frame, SecurityMode.DEGRADED_CLASSICAL.value, None
   ```
   The controller **never transitions to `UNAVAILABLE`**. If the reservoir is empty, it unconditionally enters `DEGRADED_CLASSICAL`. Line 73 initializes `self.total_unavailable_events = 0`, which is never modified anywhere in the codebase. (**FAIL**)
5. **Key Atomicity across Concurrency:**  
   *Finding:* Inside the controller, queue operations are guarded by `threading.Lock()`. But `self.reservoir.pop_key()` calls an external object. If multiple publisher threads or controllers invoke it, keys are popped atomically by the reservoir's internal lock, but there is no atomic reservation/binding mechanism between queue dequeue and packet dispatch. (**PARTIAL**)

### Audit Finding: **PARTIAL / FAIL**

---

## 7. Security Audit: Verified Implementation vs Documentation Claims

| Security Invariant | Code Implementation | Test Verification | Finding |
| :--- | :--- | :--- | :---: |
| **Canonical AAD Binding** | `CryptoUtils.build_canonical_aad()` binds `device_id`, `epoch`, `key_id`, `sec_mode`, `seq`, `root_epoch`, `root_key_id` using length-prefixed bytes. Evaluated in AES-GCM tag. | `test_tampered_ciphertext_rejected` passes. Tag verification fails on metadata modification. | **PASS** |
| **Anti-Replay Protection** | `AntiReplayWindow` sliding bitmask window ($W=64$). Packets outside or replayed are rejected. | `test_replay_attack_rejected` and `test_sliding_window_out_of_order_and_stale` pass. | **PASS** |
| **Control Plane Replay** | `control_seq` strictly monotonic in `AuthenticatedKeyDistributionServer`. | `test_control_plane_replay_rejected` passes. | **PASS** |
| **Duplicate Key Rejection** | Both `AssociativeKeyStore` and `KeyDistributionServer` reject duplicate `(epoch, key_id)` tuples. | `test_duplicate_key_proposal_rejected` passes. | **PASS** |
| **IBDM Root Expiry** | `AssociativeKeyStore.derive_degraded_key()` checks `time.time() >= root_entry['expiry']` and returns `None` on expired roots. | `test_expired_root_key_blocks_ibdm` passes. | **PASS** |
| **Control Seq Persistence** | `_control_seq` in `AuthenticatedKeyDistributionClient` and `_highest_control_seq` in `Server` are in-memory integers. | **NOT IMPLEMENTED.** On restart, client sequence resets to 0, causing all proposals to be rejected by a surviving server until server restart. | **FAIL** |
| **Receiver State Persistence** | `AssociativeKeyStore` stores all keys and epochs in an in-memory dictionary `self._store`. | **NOT IMPLEMENTED.** On cloud receiver restart, all quantum keys, root keys, and active epochs are lost. | **FAIL** |
| **Publisher State Persistence** | `IoTSensorClientQRes` persists `seq_num` to `.qres_state_{device_id}.json`. | `test_publisher_restart_sequence_continuity` passes. | **PASS** |
| **Key Revocation** | `AssociativeKeyStore.revoke_key()` immediately purges keys and adds to `_revoked_keys`. | Tested in unit tests. Revocation list is in-memory only. | **PARTIAL** |
| **Fresh Entropy During Starvation** | IBDM uses `HMAC-SHA256` (RFC 5869 HKDF-Expand) over the last quantum root key. | **NO QUANTUM ENTROPY.** Generates pseudo-random computational keying material. Forward secrecy is NOT achieved from HKDF alone if the root is compromised. | **LIMITATION CONFIRMED** |
| **Downgrade Attack Resistance** | AAD binds `sec_mode`, preventing in-flight tag tampering. However, an adversary who jams the quantum channel ($p_{\text{eve}} = 1.0$) causes reservoir starvation, forcing the system into classical IBDM. | Handled gracefully, but the system is degraded to classical security under active physical jamming. | **PARTIAL** |

### Audit Finding: **PARTIAL** (Cryptographic primitives and AAD are sound; process restart persistence and server-side state recovery are missing).

---

## 8. Prior-Art Comparison

| Prior Work | Closest Mechanism | Proposed Mechanism | Exact Technical Difference | Evidence in Code / Test | Novelty Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Alshowkan et al. (2022)** | Synchronous stop-and-wait QKD rekeying for smart-grid MQTT. | Asynchronous dual-bounded key reservoir with background worker. | Eliminates publisher thread blocking ($0.00\text{ ms}$ vs. $1,469\text{ ms}$ freeze). | Master CSV shows Baseline A halts publisher up to $1.47\text{ s}$; Candidate C has $0.00\text{ ms}$ thread stall. | **Systems-Level Contribution** (Sound concurrency engineering). |
| **WPMC (2024)** | Trial decryption across key cache for MQTT envelopes. | Explicit composite `(epoch, key_id)` routing headers in envelope. | Reduces lookup complexity from $O(n)$ trial decryptions to deterministic $O(1)$ hash lookup. | `AssociativeKeyStore.lookup_key()` achieves $O(1)$ dictionary lookup; rejects unknown keys without decryption. | **Systems-Level Incremental** (Standard database/systems practice applied to QKD headers). |
| **ETSI GS QKD 014 / 004** | RESTful key delivery API between static KMS servers. | Lightweight length-prefixed AEAD TCP socket protocol for edge IoT. | Avoids HTTP/TLS overhead; provides micro-framing and authenticated acknowledgements for constrained devices. | `qkd/key_distribution.py` implements framed AES-GCM socket exchanges with monotonic sequence replay checks. | **Engineering Integration** (Protobuf/binary framing pattern). |
| **Cao et al. (2017) / Mehic et al. (2020)** | Static key pools and SDN buffering for core optical networks. | Dynamic watermark adaptation based on consumption velocity $R_d$. | Dynamically shifts $B_{\text{low}}$ and $B_{\text{high}}$ based on message arrival rate. | `_adapt_watermarks_locked()` adjusts watermarks when $R_d > 10\text{ Hz}$. | **Systems-Level Incremental** (Token-bucket heuristic). |
| **WireGuard / DTLS 1.3** | Counter-based rekeying with in-band asymmetric Diffie-Hellman handshakes. | In-Band Degraded Mode (IBDM) using symmetric HKDF-Expand ratchet. | Avoids public-key asymmetric math on IoT MCUs when rekeying during starvation. | `sensor_qres.py` and `aks.py` derive session keys in $<0.1\text{ ms}$ via HMAC-SHA256 without Curve25519 handshakes. | **Systems-Level Contribution** (Graceful cryptographic degradation). |

### Audit Finding: **PASS** (Properly characterized as systems-level engineering, not fundamental algorithmic breakthroughs).

---

## 9. Unsupported Claims That MUST Be Removed Prior to Submission

1. **REMOVE:** *"Candidate C achieves 100% PDR under 100 Hz with a 150 ms freshness deadline."*  
   *Reason:* The 150 ms deadline was bypassed in the benchmark by immediate dequeuing; delivered packets suffered up to 14.9 seconds of queueing delay in the broker and were accepted without deadline validation.
2. **REMOVE:** *"Candidate C delivers sub-millisecond / 17 ms end-to-end latency at 100 Hz."*  
   *Reason:* Actual empirical mean latency at 100 Hz is **10,209.72 ms** ($10.2\text{ seconds}$).
3. **REMOVE:** *"The controller enforces a tri-state automaton including the UNAVAILABLE state."*  
   *Reason:* `qkd/deadline_controller.py` never enters `UNAVAILABLE`; it unconditionally falls back to `DEGRADED_CLASSICAL`.
4. **REMOVE:** *"Complete persistence across process restarts."*  
   *Reason:* Neither `AssociativeKeyStore` nor `AuthenticatedKeyDistributionServer` persists state to non-volatile storage. Only the sensor client's sequence number is persisted.
5. **REMOVE:** *"100% test pass rate with exit code 0."*  
   *Reason:* `tests/unit/test_qkd.py::test_bb84_simulator_with_eve` fails in stochastic runs.

---

## 10. Strongest Defensible Research Contribution

The strongest, scientifically defensible contribution that can be submitted to a peer-reviewed journal without risk of rejection for overstated claims is:

> **"An Asynchronous Key-Reservoir Architecture with Authenticated Degraded Fallback for QKD-Assisted IoT Communication"**
>
> 1. **Empirical Demonstration of the Rekeying Freeze Problem:** We experimentally demonstrate that existing synchronous QKD rekeying in MQTT-based IoT systems causes thread freezes of up to $1,469\text{ ms}$ during key rotation, leading to packet drops ($29\%$ loss under active eavesdropping).
> 2. **Failure of Naive Buffering:** We prove that fixed-threshold asynchronous reservoirs without rate-matching collapse under high-frequency telemetry ($70\%$ packet loss at 100 Hz) due to quantum key starvation.
> 3. **Asynchronous Reservoir with In-Band Degraded Fallback:** We present a decoupled key-reservoir architecture that eliminates thread freezes ($0.00\text{ ms}$ stall) and maintains 100% message delivery during complete quantum channel denial-of-service by transitioning to authenticated In-Band Degraded Mode (IBDM).
> 4. **Deterministic Receiver Lookup:** We replace trial decryption with canonical AAD-bound `(epoch, key_id)` indexing, achieving deterministic $O(1)$ key lookup and eliminating timing-channel leakage.

---

## 11. Remaining Blockers Prior to Manuscript Drafting

1. **Fix the Benchmark Harness Key Double-Popping Bug:**  
   In `experiments/qres/publication_readiness/run_publication_benchmarks.py`, pass `allocated_key` from `controller.schedule_next_transmission()` directly into `sensor.publish_reading()`. Stop `sensor._ensure_active_key()` from independently popping from the reservoir.
2. **Implement True End-to-End Freshness Enforcement:**  
   Either:
   - Enforce deadline pruning at the cloud receiver: drop any packet where $(t_{\text{received}} - t_{\text{offered}}) > D_{\text{max}}$, and report the true deadline-miss PDR under CPU congestion; or
   - Decouple the benchmark harness into separate OS processes communicating over real Mosquitto MQTT sockets so the multi-core CPU is not bottlenecked by co-located Qiskit Aer simulation.
3. **Fix Stochastic Flakiness in `test_bb84_simulator_with_eve`:**  
   Set a deterministic random seed in the test or increase `num_qubits` from 512 to 1024 to ensure the sample QBER statistically exceeds $0.11$ under full intercept-resend.
4. **Implement Receiver State Persistence:**  
   Persist `AssociativeKeyStore` entries and control sequence counters to SQLite or disk to support process restarts.

---

# FINAL SCIENTIFIC AUDIT VERDICT

### **PROMISING BUT REQUIRES MORE EVIDENCE**

**Justification:**  
The cryptographic core (canonical AAD binding, associative key store, and IBDM ratchet) is mathematically sound and verified by 39 passing Q-Res security and integration tests. The empirical baseline comparison correctly identifies the fatal flaws of Synchronous Stop-and-Wait (1.47s freezes) and Fixed FIFO Buffering (70% drops).  
However, the benchmark harness contains a critical key double-popping bug that forced Candidate C into 98% classical degraded mode, bypassed the 150 ms deadline check, and resulted in 10-second queue delays that were masked in preliminary chat summaries. Once the benchmark harness double-popping bug is corrected and the benchmark is re-run with true deadline enforcement, the experimental evidence will be fully defensible for manuscript drafting.
