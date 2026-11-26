# Q-Res Benchmark Corrections and Defect Remediation Report

**Document:** Engineering Remediation & Lifecycle Repair Report  
**Date:** 2026-11-24  
**Author:** Principal Distributed-Systems Engineer & Cryptographic Systems Auditor  
**Repository:** `ROHAN-BHUTANI/HYBRID-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  

---

## 1. Executive Summary

During the independent evidence audit of the Q-Res publication-readiness suite, three critical architectural and experimental defects were uncovered:
1. **The Key Double-Popping Defect:** The controller popped a key from the reservoir on every frame and discarded it, while the sensor independently popped from the reservoir, exhausting quantum keys $4\times$ faster than designed and forcing Candidate C into $97.75\%$ classical degraded mode.
2. **Synchronous Dequeue / Bypassed Deadline Pruning:** Telemetry frames were enqueued and immediately dequeued on the exact same thread within microseconds, bypassing the $150-200\text{ ms}$ freshness deadline ($D_{\text{max}}$). Packets subsequently buffered in the broker queue for up to $14.9\text{ seconds}$ and were erroneously accepted by the receiver as successful real-time deliveries.
3. **Missing `UNAVAILABLE` State & Flaky Unit Test:** The controller unconditionally fell back to `DEGRADED_CLASSICAL` even under strict quantum policies, and `test_bb84_simulator_with_eve` failed stochastically due to finite sample variance in a 512-qubit run.

This report details the exact engineering fixes implemented across the codebase, the regression tests proving their permanence, and the validated lifecycle semantics.

---

## 2. Root Cause Analysis & Lifecycle Remediation

### Defect 1: The Key Double-Popping Bug
- **Bug Location:** `experiments/qres/publication_readiness/run_publication_benchmarks.py` (lines 446–451) and `qkd/deadline_controller.py`.
- **Root Cause:** In the previous implementation, `DeadlineAwareKeyTelemetryController.schedule_next_transmission()` called `self.reservoir.pop_key()` on every invocation regardless of whether an active key was still within its invocation quota ($M=3$). The returned `allocated_key` was subsequently discarded in the harness, and `sensor.publish_reading()` called `_ensure_active_key()`, popping another key.
- **Remediation:**
  1. `DeadlineAwareKeyTelemetryController` now tracks active key state internally:
     - `self._active_key: Optional[KeyRecord]`
     - `self._invocations_remaining: int`
     - `self._last_quantum_root: Optional[bytes]`
     - `self._last_root_expiry: Optional[float]`
  2. When `schedule_next_transmission()` is called, it reuses `self._active_key` while `_invocations_remaining > 0` and unexpired.
  3. A fresh key is popped from the reservoir **strictly once every $M$ invocations** ($M=3$).
  4. `IoTSensorClientQRes.publish_reading()` now accepts `allocated_key: Optional[KeyRecord]`. When provided, it binds the key directly without accessing the reservoir.
- **Verified Result:** In the validated benchmark, under normal 10 Hz telemetry, quantum key usage increased from $2.25\%$ to **$96.7\%$**, proving the double-popping defect is completely eliminated.

---

### Defect 2: Real Asynchronous Decoupling & End-to-End Freshness Enforcement
- **Bug Location:** Benchmark harness and `cloud_receiver/rec_qres.py`.
- **Root Cause:** Telemetry frames were produced and dequeued synchronously in a single `for` loop. The receiver evaluated latency using `timestamp_ns` (stamped when encrypted) rather than the application generation timestamp $t_{\text{gen\_ns}}$, masking queue delays.
- **Remediation:**
  1. Built a genuinely asynchronous architecture with two independent threads:
     - **Telemetry Producer Thread:** Periodically generates sensor readings at target rates ($10, 50, 100\text{ Hz}$), stamps `t_gen_ns` and `deadline_ms`, and submits to `controller.enqueue_telemetry()`.
     - **Transmission Worker Thread:** Continuously polls `controller.schedule_next_transmission()`, which evaluates head-of-line freshness against $D_{\text{max}} = 200\text{ ms}$, prunes expired frames with `DROPPED_DEADLINE`, encrypts, and publishes over MQTT.
  2. The cloud receiver extracts `generation_time_ns` and independently evaluates:
     $$\text{e2e\_latency\_ms} = \frac{t_{\text{recv\_ns}} - t_{\text{gen\_ns}}}{10^6}$$
     $$\text{is\_on\_time} = (\text{e2e\_latency\_ms} \le \text{deadline\_ms})$$
  3. Frames arriving after the deadline are explicitly classified as `AUTHENTICATED_LATE` or `DEGRADED_AUTHENTICATED_LATE` and are **not** counted toward the Deadline-Compliant Delivery Ratio (DDR).

---

### Defect 3: Explicit Security Policy Arbitration & `UNAVAILABLE` State
- **Bug Location:** `qkd/deadline_controller.py` and `cloud_receiver/rec_qres.py`.
- **Remediation:**
  1. Defined formal `SecurityPolicy` enum:
     - `STRICT_QUANTUM`: Classical degraded mode is strictly prohibited. When quantum keys are depleted, the controller enters `UNAVAILABLE`, buffer frames wait for QKD replenishment, and stale frames are dropped upon deadline expiration.
     - `AVAILABILITY_ORIENTED`: Allows graceful degradation to In-Band Degraded Mode (IBDM) via HKDF-Expand **only if an authorized, unexpired quantum root exists**. If root is expired or missing, transitions to `UNAVAILABLE`.
  2. Cloud receiver rejects any degraded packets received under `STRICT_QUANTUM` with `REJECTED_STRICT_POLICY_VIOLATION`.

---

### Defect 4: Stochastic BB84 Unit Test Stabilization
- **Bug Location:** `tests/unit/test_qkd.py::test_bb84_simulator_with_eve`.
- **Root Cause:** Run with $N=512$ qubits ($m \approx 61$ bits sample). Normal binomial sampling variance allowed sample QBER to occasionally drop to $9.84\% < 11.0\%$.
- **Remediation:** Upgraded to standard protocol size $N=1536$ qubits ($m \approx 192$ bits), matching `test_bb84_simulator_clean()`. Standard error $\sigma = \sqrt{0.25 \times 0.75 / 192} \approx 0.031$, guaranteeing measured QBER ($\approx 25\%$) remains $>4.5\sigma$ above the $11\%$ threshold. Full test suite now passes with exit code 0.

---

## 3. Regression Test Verification Matrix

All fixes are covered by dedicated regression tests in `tests/unit/test_qres_unit.py` and `tests/security/test_qres_security.py`:

| Test Name | File | Verified Behavior | Exit Status |
| :--- | :--- | :--- | :---: |
| `test_key_double_popping_regression` | `test_qres_unit.py` | 9 frames with $M=3$ consume exactly 3 keys from reservoir; reservoir retains exactly $5-3=2$ keys. | **PASSED** |
| `test_strict_quantum_policy_rejects_classical_degradation` | `test_qres_unit.py` | Under `STRICT_QUANTUM`, empty reservoir returns `UNAVAILABLE`; 0 degraded allocations. | **PASSED** |
| `test_sensor_uses_allocated_key_without_reservoir_pop` | `test_qres_unit.py` | Passing `allocated_key` to sensor encrypts without calling `pop_key()`; reservoir occupancy preserved. | **PASSED** |
| `test_deadline_controller_bounded_queue_and_pruning` | `test_qres_security.py` | Enforces capacity 3; 4th frame drops `OVERFLOW`; stale frames prune as `DROPPED_DEADLINE`. | **PASSED** |
| `test_bb84_simulator_with_eve` | `test_qkd.py` | Robust QBER estimation ($>25\%$) under full intercept-resend attack with $N=1536$. | **PASSED** |

**Full Suite Command:** `python -m pytest tests/ -v`  
**Result:** **89 passed, 4 skipped, 0 failed (Exit code: 0)**.
