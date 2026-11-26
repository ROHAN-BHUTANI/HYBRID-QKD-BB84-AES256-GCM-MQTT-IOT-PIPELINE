# RESEARCH GAP ANALYSIS: THE STOCHASTIC-DETERMINISTIC IMPEDANCE MISMATCH
## Formulating the Systems Problem at the Intersection of QKD Key Generation and IoT Streaming

**Document ID:** QRES-GAP-ANALYSIS-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Target Venues:** IEEE Internet of Things Journal / IEEE Transactions on Network and Service Management  
**Investigator Role:** Principal Distributed-Systems Researcher, Quantum Cryptography Specialist, and Peer Reviewer  
**Status:** Planning & Feasibility Deliverable 3  

---

## 1. Precise Formulation of the Systems Problem

In quantum-assisted Internet of Things (IoT) systems, an unavoidable architectural impedance mismatch exists between the **entropy production engine** (Quantum Key Distribution) and the **entropy consumption engine** (Lightweight Authenticated Telemetry Encryption).

```
                      STOCHASTIC PRODUCTION                      DETERMINISTIC CONSUMPTION
                      
  [ Quantum Optics / ]  Qubit Stream     [ Post-Processing:  ]   Keys     [ Bounded Key ]   Key   [ AES-256-GCM ]  Ciphertext  [ Mosquitto ]
  [ Qiskit Simulator ] --------------->  [ Cascade + Toeplitz] ---------> [  Reservoir  ] ------> [  Encryptor  ] -----------> [   Broker  ]
           |                                       |           R_k(t)     [    B(t)     ]  M pkts [  Publisher  ]   R_d(t)    [  Network  ]
           | Channel Noise: \lambda(t)             | Leakage: leak_EC(p)           |                     ^
           | Eavesdropping: p_eve(t)               | LHL Bound: \ell(p)            | Watermarks:         | Telemetry Rate:
           v                                       v                               v B_low, B_high       | \lambda_d (10-100 Hz)
      QBER Spike                             Protocol Abort                  Starvation Alert       Continuous Stream
    (QBER > 11.0%)                         (Output Key = None)                  (B(t) = 0)         (Latency Deadline L_max)
```

### 1.1 The Stochastic Production Side: $R_k(t)$
The production of information-theoretically secure 256-bit symmetric keys via BB84 QKD is not deterministic. For a raw block size $N$, the key generation rate $R_k(t)$ (keys per second) is given by:

$$R_k(t) = \frac{1}{T_{\text{qkd}}(N)} \cdot \mathbb{I}\left(QBER(t) \le QBER_{\text{abort}}\right) \cdot \mathbb{I}\left(\ell(QBER, \text{leak}_{\text{EC}}) \ge 256\right)$$

Where:
- $T_{\text{qkd}}(N)$ is the end-to-end execution time of state transmission, sifting, Cascade reconciliation, and Toeplitz matrix multiplication ($T_{\text{qkd}} \approx 35\text{--}80\text{ ms}$ in Qiskit simulation; hundreds of milliseconds to seconds in physical low-rate fibers).
- $\mathbb{I}(\cdot)$ is the indicator function. If channel noise $\lambda(t)$ or eavesdropping $p_{\text{eve}}(t)$ pushes $QBER > 11.0\%$, the protocol immediately aborts, yielding $R_k(t) = 0$.
- Under the Leftover Hash Lemma with security parameter $\epsilon_{\text{sec}} = 10^{-10}$, if the net extractable secret length $\ell < 256$ bits, privacy amplification refuses to emit an insecure key, yielding $R_k(t) = 0$.

### 1.2 The Deterministic Consumption Side: $R_d(t)$
An industrial or environmental IoT sensor measures physical phenomena and publishes telemetry frames at an application-mandated frequency $\lambda_d$ (e.g., 10 Hz, 50 Hz, 100 Hz), imposing a hard per-packet delivery deadline $L_{\max}$ (e.g., $L_{\max} \le 50\text{ ms}$):

$$R_{\text{telemetry}}(t) = \lambda_d(t) \quad [\text{packets/sec}]$$

To prevent GMAC forgery and ciphertext difference recovery under AES-256-GCM, NIST SP 800-38D mandates strict limits on key invocation. In high-security IoT settings, an operational invocation bound $M$ (e.g., $M = 3$ to $M = 100$ ciphertexts per key) is enforced:

$$R_d(t) = \frac{\lambda_d(t)}{M} \quad [\text{keys/sec demanded}]$$

### 1.3 The Starvation Condition
Whenever cumulative key consumption over a time window $\Delta t$ exceeds cumulative key distillation:

$$\int_{t}^{t+\Delta t} R_d(\tau) d\tau > \int_{t}^{t+\Delta t} R_k(\tau) d\tau + B(t)$$

The available key reservoir $B(t)$ drops to zero: $B(t) \to 0$.

At this exact instant, the communication system faces an unavoidable **cryptographic and systems trilemma**:
1. **The Latency/Stall Penalty:** Block the telemetry publisher until a new QKD session completes successfully ($T_{\text{qkd}} \ge 40\text{ ms}$). This induces severe jitter, buffer bloat, and queue drops, violating IoT service-level agreements (SLAs).
2. **The Telemetry Loss Penalty:** Discard incoming sensor observations until fresh keys arrive, causing unrecoverable data loss in critical monitoring networks.
3. **The Cryptographic Compromise:** Continue encrypting under the expired key beyond invocation bound $M$ (violating NIST SP 800-38D and risking GMAC catastrophic failure) or silently fall back to an unauthenticated mode.

---

## 2. Why Prior Art Fails to Address the End-to-End Systems Challenge

Our systematic review through November 2026 reveals four distinct architectural failures across published literature:

### Gap 1: The Pure-Theory / Non-Executable Disconnection
- **Representative Work:** Sun, Zhang, & He (*IEEE Internet of Things Journal*, 2023).
- **Failure Analysis:** Sun et al. formulated sophisticated Markovian queueing equations for dynamic key updating over CoAP and MQTT. However, their paper **did not execute a single line of network code or measure real operating system socket I/O**. 
- **Practical Unaddressed Issues:** Pure mathematical models ignore TCP socket framing, broker message queuing, OS thread context-switching overhead, and packet reordering across MQTT QoS 1 acknowledgements. Mathematical queuing guarantees collapse when exposed to real network latency jitter and broker thread contention.

### Gap 2: The Synchronous Blocking Anti-Pattern
- **Representative Works:** Farooq et al. (*IEEE WPMC*, 2024); existing prototype in this repository (`MP2026CSE205`).
- **Failure Analysis:** When key invocation limit $M$ is reached, the publisher invokes QKD **synchronously within the encryption loop**.
- **Practical Unaddressed Issues:** In Farooq et al., the stream pauses over WebSockets. In our repository's existing code, `pre_encrypt_check()` invokes `_do_rekey()` synchronously, halting the thread for ~38 ms while Qiskit executes. In both works, the claim of "zero packet loss" is an experimental illusion created by artificially low-frequency test scripts that sleep between packets. Under continuous 50 Hz or 100 Hz streams, synchronous blocking causes instantaneous queue overflow.

### Gap 3: The Static / Unreplenished Key Pool Scaffold
- **Representative Work:** Alshowkan et al. (*Scientific Reports*, 2022).
- **Failure Analysis:** Alshowkan et al. demonstrated QKD authentication on a real utility fiber grid at Oak Ridge National Laboratory (ORNL). However, their system loaded a **pre-shared static key pool** into controller memory prior to test execution.
- **Practical Unaddressed Issues:** Once the static pool depleted, the system could not replenish keys dynamically online. Telemetry payloads were transmitted in plaintext (only authenticated via GMAC tags), failing to provide end-to-end payload confidentiality.

### Gap 4: The Periodic Timer Stream Stalling Gap
- **Representative Works:** Rao et al. / QuantumShield (2026); Perez-Pena et al. (*MDPI Sensors*, 2024).
- **Failure Analysis:** Both systems trigger rekeying via periodic wall-clock timers (e.g., refresh every 60 seconds).
- **Practical Unaddressed Issues:** Periodic timers are unsuited for event-driven IoT traffic. During low traffic, quantum keys expire unused (entropy waste). During burst traffic, the invocation limit $M$ is exceeded long before the timer fires (cryptographic vulnerability). Furthermore, when the timer fires, the negotiation handshake introduces a periodic stream pause of up to $210\text{ ms}$, dropping burst packets.

---

## 3. Detailed Investigation of Three Candidate Contribution Directions

To transform this repository into a defensible research contribution, we investigate three distinct research directions:

```
+-------------------------------------------------------------------------------------------------------------------------------+
|                                    COMPARATIVE AUDIT OF THREE CANDIDATE RESEARCH DIRECTIONS                                   |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Dimension                            | Direction A: Adaptive Reservoir | Direction B: Failure-Aware      | Direction C:       |
|                                      | Management (Q-Res)              | Asynchronous Continuity         | Predictive Matching|
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Primary Mechanism                    | Watermarked asynchronous buffer | Multi-epoch associative cache   | Online Kalman/EWMA |
|                                      | with dynamic worker throttling  | + in-band degraded mode (IBDM)  | traffic-rate estimator |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Solves Which Problem?                | Rate mismatch between QKD and   | Stream stall and packet loss    | Buffer over-allocation / |
|                                      | continuous telemetry            | during QKD aborts/Eve attacks   | latency optimization |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Novelty vs. Prior Art                | Moderate-High (bridges Sun 2023 | High (first verified in-band    | Moderate (risk of  |
|                                      | theory to native Mosquitto)     | graceful degradation for QKD)   | being incremental) |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Technical Implementation Difficulty  | Moderate (threading, locks,     | Moderate-High (cryptographic    | High (convergence, |
|                                      | queue watermarks, MQTT sockets) | binding, epoch transitions, DB) | tuning parameter)  |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Cryptographic Soundness              | Absolute (pure QKD entropy      | Absolute (explicitly labeled    | Dependent on KDF   |
|                                      | under Leftover Hash Lemma)      | degraded mode; zero false claims| assumptions        |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Reviewer Vulnerability               | "Key pools are standard in      | "Is ratcheting truly novel      | "Complex heuristic |
|                                      | ETSI 014 enterprise networks"   | outside of Signal protocol?"    | with fragile tuning"|
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Feasibility within Existing Codebase | VERY HIGH (retains Qiskit Aer,  | HIGH (refactors lifecycle,      | MODERATE (requires |
|                                      | Cascade, Toeplitz, Mosquitto)   | receiver associative lookup)    | estimator engine)  |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
| Target Venue Receptivity             | High in IEEE IoT-J / Access     | Very High in IEEE TNSM / IoT-J  | Moderate in Access |
+--------------------------------------+---------------------------------+---------------------------------+--------------------+
```

---

## 4. Deep-Dive Assessment of Each Candidate Direction

### Direction A: Adaptive Quantum Key Reservoir Management (Q-Res Engine)
- **Concept:** Implement a thread-safe, decoupled Key Reservoir Engine. An asynchronous worker continuously runs Qiskit BB84 + Cascade + Toeplitz post-processing to maintain reservoir depth $B(t)$ between a low watermark ($B_{\text{low}}$) and high watermark ($B_{\text{high}}$). The telemetry publishing path draws keys in $O(1)$ time without ever invoking Qiskit synchronously.
- **Novelty Assessment:** Moderately novel. While enterprise KMS implementations (ETSI 014) use buffers, establishing an embedded-friendly, multi-threaded reservoir integrated directly with native MQTT client sockets—and characterizing its performance under continuous 100 Hz streams—bridges an authentic gap left open by Sun et al. (2023).
- **Risk:** Reviewers may argue that a producer-consumer queue with watermarks is standard systems programming rather than a fundamental scientific advance.

### Direction B: Failure-Aware Asynchronous Rekeying and Telemetry Continuity
- **Concept:** Address the critical failure mode when the reservoir starves ($B(t) = 0$) due to active eavesdropping ($p_{\text{eve}} > 0.8$) or noise surges ($\lambda > 0.08$). Instead of blocking or dropping packets, the system transitions to an **In-Band Degraded Mode (IBDM)**:
  1. The publisher computes an ephemeral session key using HKDF-Expand keyed by the last authenticated quantum root key: $K_{\text{ephem}} = \text{HKDF-Expand}(K_{\text{quantum}}, \text{info}=\text{epoch} \parallel \text{seq})$.
  2. The packet header sets an explicit security flag `mode: "DEGRADED_CLASSICAL"` alongside `(epoch, key_id)`.
  3. The receiver verifies GMAC authenticity, logs a security alert, and accepts the telemetry without dropping frames.
  4. The background QKD worker continues attempting negotiations. The instant a valid quantum key is distilled ($QBER \le 0.11$), the system seamlessly transitions back to `mode: "QUANTUM_SECURE"`.
- **Novelty Assessment:** **High.** Prior art either drops packets or freezes the stream. Providing a formally verified, continuous, and transparent fallback protocol that explicitly avoids claiming false quantum entropy addresses an unsolved operational problem in applied quantum networks.
- **Risk:** Reviewers will scrutinize whether HKDF provides adequate forward secrecy during the degraded window. The paper must rigorously prove that the degraded mode provides post-quantum symmetric security (128-bit security against Grover's algorithm) while candidly stating that information-theoretic security is suspended during the starvation event.

### Direction C: Predictive Rate Matching between Quantum Key Supply and IoT Traffic Demand
- **Concept:** Implement an adaptive rate-matching controller that dynamically adjusts the invocation limit $M(t)$ and QKD block size $N(t)$ based on real-time estimates of telemetry arrival rate $\lambda_d(t)$ and quantum channel noise $\lambda_q(t)$. Under high channel noise, the controller increases $N$ from 1536 to 3072 to maintain key yield, while adjusting $M$ to conserve keys.
- **Novelty Assessment:** Moderate. While theoretically appealing, predictive controllers often introduce non-deterministic edge cases, parameter oscillation, and complex tuning requirements that invite reviewer skepticism.
- **Risk:** Reviewers will demand comparison against dozens of control heuristics (PID, Reinforcement Learning, Fuzzy Logic), shifting the review away from networking and cybersecurity toward control engineering.

---

## 5. Strategic Ranking and Recommendation

```
+----------------------------------------------------------------------------------------------------+
|                                    RESEARCH DIRECTION RANKING                                      |
+------+-----------------------+-------------------+--------------------+----------------------------+
| Rank | Direction             | Scientific Merit  | Systems Feasibility| Recommendation             |
+------+-----------------------+-------------------+--------------------+----------------------------+
|  1   | DIRECTION B + A       | HIGHEST           | VERY HIGH          | ADOPT AS UNIFIED Q-RES     |
|      | (Integrated Q-Res:    |                   |                    | ARCHITECTURE               |
|      | Reservoir + Continuity|                   |                    |                            |
|      | under Starvation)     |                   |                    |                            |
+------+-----------------------+-------------------+--------------------+----------------------------+
|  2   | DIRECTION A ONLY      | MODERATE          | HIGHEST            | Viable for IEEE Access     |
|      | (Passive Reservoir)   |                   |                    | (Incremental Systems Eng.) |
+------+-----------------------+-------------------+--------------------+----------------------------+
|  3   | DIRECTION C           | MODERATE-LOW      | LOW                | REJECT (Over-engineered,   |
|      | (Predictive Control)  |                   |                    | fragile heuristic)         |
+------+-----------------------+-------------------+--------------------+----------------------------+
```

### Definitive Recommendation
Combine **Direction A (Decoupled Asynchronous Reservoir)** and **Direction B (Failure-Aware Telemetry Continuity & Safe Degradation)** into a unified systems architecture:

> **Q-Res: An Asynchronous Quantum-Key Reservoir with Safe In-Band Telemetry Continuity for MQTT IoT Networks.**

This unified contribution directly resolves the primary research question:
1. It decouples stochastic key generation ($R_k$) from deterministic IoT streaming ($R_d$).
2. It eliminates the fatal shared-memory shortcut and trial decryption of the existing prototype.
3. It establishes the first rigorous empirical evaluation of telemetry continuity, jitter CDFs, and buffer bloat under active quantum denial-of-service (Eve jamming) over native Mosquitto TCP/TLS sockets.

---
*Deliverable 3 complete. Mathematical modeling and formal queueing derivation follow in Deliverable 4.*
