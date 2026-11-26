# EXPERIMENTAL DESIGN AND BENCHMARK PROTOCOL: EVALUATING Q-RES
## Multi-Baseline Comparative Validation under Continuous Telemetry Streaming and Adversarial Jamming

**Document ID:** QRES-EXP-DESIGN-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Target Venues:** IEEE Internet of Things Journal / IEEE Transactions on Network and Service Management  
**Investigator Role:** Principal Distributed-Systems Researcher & Benchmark Architect  
**Status:** Planning & Feasibility Deliverable 7  

---

## 1. Experimental Objectives and Research Hypotheses

The experimental campaign is designed to test three explicit, falsifiable systems hypotheses:

- **Hypothesis 1 (Jitter Elimination):** Decoupling QKD generation from the telemetry publishing path into an asynchronous reservoir (Q-Res) reduces the 99th percentile end-to-end packet latency ($p99$) by at least $85\%$ compared to the synchronous stop-and-wait baseline under continuous 50 Hz streaming.
- **Hypothesis 2 (Zero-Loss Telemetry Continuity):** Under an active 5-second quantum jamming attack ($p_{\text{eve}} = 1.0$), Q-Res with In-Band Degraded Mode (IBDM) achieves a **100.0% Packet Delivery Ratio (0 frames dropped)**, whereas Baseline A and Baseline B drop or stall at least $40\%$ of sensor readings.
- **Hypothesis 3 (Lookup Efficiency):** In-band associative key indexing eliminates trial decryption, bounding receiver key resolution latency to $O(1)$ ($t_{\text{resolve}} \le 10\,\mu\text{s}$) regardless of the number of historical keys retained in memory.

---

## 2. Architectural Comparison Baselines

```
+-------------------------------------------------------------------------------------------------------------------------------+
|                                    COMPARATIVE ARCHITECTURAL BASELINE MATRIX                                                  |
+--------------------------+-----------------------+-----------------------+--------------------+-------------------------------+
| Feature / Characteristic | Baseline A            | Baseline B            | Baseline C (Prior) | Candidate System (Q-Res)      |
|                          | (Stop-and-Wait)       | (Async FIFO Reservoir)| (Periodic Timer)   | (Adaptive Reservoir + IBDM)   |
+--------------------------+-----------------------+-----------------------+--------------------+-------------------------------+
| Telemetry Thread Model   | Synchronous blocking  | Non-blocking pop      | Non-blocking pop   | Non-blocking pop ($O(1)$ deque)|
| QKD Execution Trigger    | On-demand at $c = M$  | Low watermark trigger | Periodic wall timer| Watermarked hysteresis worker |
| Starvation Handling      | Halts publisher thread| Drops telemetry /     | Pauses stream for  | In-Band Degraded Mode (IBDM)  |
|                          | while Qiskit executes | blocks on empty queue | 210 ms handshake   | ratchet (100% non-blocking)   |
| Receiver Key Resolution  | Trial decryption list | Trial decryption list | Single active key  | Associative map lookup $O(1)$ |
| Out-of-Order Tolerance   | Weak (trial decrypt)  | Weak (trial decrypt)  | Zero (desync drop) | Dual-epoch cache window (e, e-1)|
| In-Band Security Header  | Generic `key_id`      | Generic `key_id`      | None (static topic)| Explicit `(epoch, kid, mode)` |
+--------------------------+-----------------------+-----------------------+--------------------+-------------------------------+
```

---

## 3. Matrix of Independent Variables and Environmental Stress Scenarios

The experimental harness evaluates all baselines across a 3-dimensional factorial matrix:

### Dimension 1: Telemetry Stream Frequency ($\lambda_d$)
1. **Low Frequency ($\lambda_d = 10\text{ Hz}$):** 1 reading every $100\text{ ms}$ (typical environmental weather station).
2. **Medium Frequency ($\lambda_d = 50\text{ Hz}$):** 1 reading every $20\text{ ms}$ (industrial vibration / robotics sensor).
3. **High Frequency ($\lambda_d = 100\text{ Hz}$):** 1 reading every $10\text{ ms}$ (smart grid synchrophasor / PMU stream).

### Dimension 2: Quantum Channel Physical Condition ($\lambda, p_{\text{eve}}$)
1. **Scenario 1 (Nominal / Clean Channel):** Depolarizing noise $\lambda = 0.00$, Eve inactive ($p_{\text{eve}} = 0.0$).
2. **Scenario 2 (Moderate Noise):** $\lambda = 0.05$, Eve inactive ($p_{\text{eve}} = 0.0$). $QBER \approx 1.7\%$, Cascade leakage $\approx 180\text{ bits}$, LHL key yield valid.
3. **Scenario 3 (Near-Threshold Noise):** $\lambda = 0.085$, Eve inactive ($p_{\text{eve}} = 0.0$). $QBER \approx 2.8\%$, Cascade leakage $\approx 310\text{ bits}$, $N=1536$ aborts, requires dynamic scaling to $N=3072$.
4. **Scenario 4 (Active Quantum Jamming Attack):** A continuous **5.0-second eavesdropping burst** ($p_{\text{eve}} = 1.0$) injected at $t = 10.0\text{ s}$, forcing $QBER \approx 25.0\% > 11.0\%$ and completely shutting off fresh quantum key production for 5 seconds.

### Dimension 3: Transport & Fault Injection
1. **Plain TCP (Port 1883) vs. TLS v1.3 (Port 8883)** with mutual CA certificates.
2. **Delayed & Reordered Packets:** Injected 20 ms network jitter with 10% packet reordering via local proxy filter.
3. **Publisher Crash & Restart:** Process terminated via `SIGKILL` at $t = 15.0\text{ s}$ and revived at $t = 17.0\text{ s}$ to evaluate sequence watermark recovery from SQLite.

---

## 4. Dependent Variables and Metrics Register

```
+----------------------------------------------------------------------------------------------------+
|                                    MEASURED SYSTEMS METRICS REGISTER                               |
+--------------------------+------------------+------------------------------------------------------+
| Metric Name              | Unit of Measure  | Technical Measurement Method                         |
+--------------------------+------------------+------------------------------------------------------+
| Latency p50 (Median)     | Milliseconds (ms)| Timestamp delta (t_recv - t_sent) at 50th percentile |
| Latency p95              | Milliseconds (ms)| Timestamp delta at 95th percentile                   |
| Latency p99              | Milliseconds (ms)| Timestamp delta at 99th percentile (tail latency)    |
| Inter-Arrival Jitter     | Milliseconds (ms)| Standard deviation of inter-arrival time (\Delta t)  |
| Packet Delivery Ratio    | Percentage (%)   | (Authenticated Packets Received / Packets Sent) * 100|
| Packet Loss Count        | Integer          | Total sensor observations discarded or timed out     |
| Queue Bloat / Depth      | Packet Count     | Number of backlog readings queued in publisher buffer|
| Starvation Duration      | Seconds (s)      | Continuous time where reservoir depth B(t) == 0      |
| Degraded Packet Count    | Integer          | Total packets delivered under `DEGRADED_CLASSICAL`   |
| Key Resolution Latency   | Microseconds (us)| Time spent by receiver finding candidate AES key     |
| Memory Footprint         | Megabytes (MB)   | Resident Set Size (RSS) measured via `psutil`        |
| CPU Utilization          | Percentage (%)   | Process CPU percent across publisher and worker      |
+--------------------------+------------------+------------------------------------------------------+
```

---

## 5. Statistical Rigor and Sample Size Determination

To eliminate single-trial bias and satisfy the strict empirical standards of *IEEE Transactions on Network and Service Management* and *IEEE IoT Journal*:

### 5.1 Power Analysis and Trial Sizing
For continuous telemetry streaming, tail latency ($p99$) exhibits heavy-tailed non-Gaussian characteristics. To achieve a margin of error $E \le 1.5\text{ ms}$ on tail latency with $95\%$ confidence ($\alpha = 0.05, Z_{\alpha/2} = 1.96$) under an estimated standard deviation $\sigma \approx 15.0\text{ ms}$:

$$n_{\text{packets}} \ge \left(\frac{Z_{\alpha/2} \cdot \sigma}{E}\right)^2 = \left(\frac{1.96 \cdot 15.0}{1.5}\right)^2 = (19.6)^2 \approx 384.16\text{ packets}$$

We mandate a minimum sample size of **$1,000$ telemetry frames per experimental run**.

### 5.2 Independent Trial Repetitions
Every experimental condition is executed across **$10$ independent randomized trials** with fresh random seeds:
- Total packet observations per condition: $10 \times 1,000 = 10,000\text{ packets}$.
- All reported metrics must display mean values accompanied by **$95\%$ Student's $t$ confidence intervals**:
  $$\overline{X} \pm t_{n-1, 0.975} \cdot \frac{s}{\sqrt{n}}$$
- Latency and jitter results must be visualized as **Cumulative Distribution Functions (CDFs)** rather than simple bar charts.

---

## 6. Detailed Step-by-Step Benchmark Protocol Execution Script

### Protocol Phase 1: Clean Baseline Benchmark (No Attacks)
1. Initialize native Mosquitto daemon on `127.0.0.1:1883`.
2. Clear isolated SQLite benchmark database (`benchmark_results.db`).
3. Instantiate Baseline A (Stop-and-Wait): Stream 1,000 frames @ 50 Hz ($M=3$). Log frame timestamps, latency, and CPU.
4. Instantiate Baseline B (FIFO Reservoir, $B_{\max}=20$): Stream 1,000 frames @ 50 Hz.
5. Instantiate Candidate C (Q-Res, $B_{\text{low}}=3, B_{\text{high}}=15$): Stream 1,000 frames @ 50 Hz.
6. Verify and output CDF plots of end-to-end latency.

### Protocol Phase 2: High-Frequency Saturation Benchmark (100 Hz Stress)
1. Configure sensor publisher to stream @ 100 Hz ($R_d = 33.3\text{ keys/s}$).
2. Execute 2,000 consecutive frames across all three systems.
3. Observe key reservoir depletion rates and measure the exact second when Baseline B starves.
4. Measure queue bloat on publisher and record packet drop counts.

### Protocol Phase 3: The 5-Second Active Eavesdropping Jamming Attack
1. Launch 50 Hz continuous telemetry stream under Candidate C (Q-Res).
2. At $t = 5.0\text{ s}$, simulate Eve eavesdropping burst ($p_{\text{eve}} = 1.0$) for exactly $5.0\text{ seconds}$ ($t \in [5.0, 10.0]\text{ s}$).
3. Verify that background QKD worker detects $QBER \ge 22.0\%$ and aborts $100\%$ of negotiations during the burst.
4. Verify that reservoir depth drops to $B(t) = 0$ at approximately $t = 6.2\text{ s}$.
5. Verify that Q-Res transitions seamlessly to `sec_mode: "DEGRADED_CLASSICAL"`:
   - Zero telemetry frames dropped.
   - Zero latency spikes observed.
   - Security alerts logged in SQLite.
6. At $t = 10.0\text{ s}$, terminate Eve attack ($p_{\text{eve}} = 0.0$).
7. Observe QKD recovery time: background worker distills valid key ($QBER \le 0.015$), restocks reservoir, and rolls epoch back to `QUANTUM_SECURE` at $t \approx 10.2\text{ s}$.
8. Repeat across Baseline A and Baseline B to measure dropped packets and stream freeze duration.

---
*Deliverable 7 complete. Ordered implementation blueprint follows in Deliverable 8.*
