# Security-State-Aware, Deadline-Constrained Adaptive Key–Telemetry Rate Matching for QKD-Assisted IoT Systems

**Document:** Research Contribution Specification  
**Status:** Defensible Systems Formulation  
**Authors:** Research Systems & Applied Cryptography Group  
**Target Venue:** *IEEE Internet of Things Journal* / *IEEE Transactions on Information Forensics and Security*  

---

## 1. Primary Research Question

> **How can a quantum-assisted IoT communication system maintain predictable, deadline-bounded telemetry delivery over publish-subscribe transport when the rate of stochastic quantum key distribution (QKD) is insufficient to satisfy deterministic encryption demand, without introducing unbounded queue latency, silent security downgrades, or trial-decryption side channels?**

### The Fundamental Physics vs. Telemetry Mismatch:
1. **Stochastic Quantum Key Distillation:** In physical QKD (and validated BB84 simulations), key distillation velocity $R_k(t)$ is non-deterministic. It fluctuates or drops to zero due to atmospheric turbulence in free-space links, fiber birefringence, polarization drift, detector dark counts, privacy amplification compression, and eavesdropper interception aborts ($\text{QBER} > e_{\text{thresh}}$).
2. **Deterministic IoT Telemetry Ingestion:** IoT edge telemetry arrives at predictable frequencies (e.g., 10 Hz, 50 Hz, 100 Hz) with hard freshness deadlines ($D_{\text{max}} \in [50, 200]\text{ ms}$). Sensor data queued beyond $D_{\text{max}}$ represents stale state that must not consume network bandwidth or key material.
3. **The Systems Failure of Naive Architectures:**
   - *Synchronous Stop-and-Wait (Alshowkan 2022 / Legacy):* Halts the telemetry publisher thread during key distillation, causing unacceptable latency spikes of $900\text{ ms}$ to $1,200\text{ ms}$.
   - *Unconstrained Asynchronous Buffering:* Moving the wait off the publisher thread without deadline pruning merely converts publisher freeze into multi-second queue delay ($7.8\text{ s} - 9.9\text{ s}$) under traffic bursts or CPU contention.
   - *Trial Decryption (WPMC 2024):* Lacking explicit routing headers forces the receiver to test candidate keys iteratively, introducing $O(n)$ trial decryption and timing side-channels.

---

## 2. Formal Mathematical Problem Formulation

### A. State Variables at Time $t \ge 0$
* $K(t) \in [0, C_{\text{max}}]$: Discrete count of validated, ready 256-bit quantum keys in the local reservoir.
* $Q(t) \in [0, Q_{\text{max}}]$: Discrete count of telemetry frames queued in the bounded transmission buffer.
* $\hat{R}_k(t) \in \mathbb{R}^+$: Exponentially weighted moving average (EWMA) of key generation velocity (keys/sec).
* $\hat{R}_d(t) \in \mathbb{R}^+$: EWMA of telemetry demand velocity (packets/sec).
* $S(t) \in \{\text{NORMAL\_QUANTUM}, \text{DEGRADED\_CLASSICAL}, \text{UNAVAILABLE}\}$: Active cryptographic security state.
* $e(t) \in [0, 1]$: Estimated Quantum Bit Error Rate (QBER) over the latest sifting window.
* $\tau_{\text{starve}}(t) = \frac{K(t)}{\max(\epsilon, \hat{R}_d(t))}$: Estimated time-to-exhaustion of quantum keys.

---

### B. Queue & Inventory Dynamics

#### 1. Telemetry Queue Dynamics:
Incoming telemetry packet $m_i$ arrives at physical time $a_i$ with an inviolable freshness deadline:
$$d_i = a_i + D_{\text{max}}$$
The bounded queue evolves as:
$$Q(t + \Delta t) = \max\Big(0, \; Q(t) + A(t, \Delta t) - D_{\text{serv}}(t, \Delta t) - D_{\text{drop}}(t, \Delta t)\Big)$$
where:
* $A(t, \Delta t)$ is the count of newly admitted arrivals.
* $D_{\text{serv}}(t, \Delta t)$ is the count of serviced (encrypted and published) frames.
* $D_{\text{drop}}(t, \Delta t) = D_{\text{overflow}}(t, \Delta t) + D_{\text{deadline}}(t, \Delta t)$ is the count of dropped packets.

#### 2. Quantum Key Reservoir Dynamics:
$$K(t + \Delta t) = \min\Big(C_{\text{max}}, \; \max\big(0, \; K(t) + G_{\text{qkd}}(t, \Delta t) - U_{\text{cons}}(t, \Delta t) - E_{\text{purge}}(t, \Delta t)\big)\Big)$$
where:
* $G_{\text{qkd}}$ is freshly distilled keys inserted into the reservoir upon mutual TCP proposal/ACK.
* $U_{\text{cons}}$ is keys popped by the telemetry engine (each key serves up to $M$ frames).
* $E_{\text{purge}}$ is keys purged due to TTL expiration: $\text{now} > t_{\text{gen}} + \text{TTL}$.

---

### C. Joint Admission, Allocation, and Security-State Rules

For each candidate telemetry frame $m_i$ offered at time $t$:

$$\text{Decision}(m_i) = \begin{cases}
\text{DISCARD (Deadline Miss)}, & \text{if } t > a_i + D_{\text{max}} \\
\text{DISCARD (Buffer Overflow)}, & \text{if } Q(t) \ge Q_{\text{max}} \\
\text{ENCRYPT}(K_{\text{quantum}}, S=\text{NORMAL\_QUANTUM}), & \text{if } K(t) > 0 \\
\text{ENCRYPT}(K_{\text{deg}}, S=\text{DEGRADED\_CLASSICAL}), & \text{if } K(t) = 0 \land \text{Valid}(K_{\text{root}}) \\
\text{DISCARD / SUSPEND}(S=\text{UNAVAILABLE}), & \text{if } K(t) = 0 \land \neg\text{Valid}(K_{\text{root}})
\end{cases}$$

#### In-Band Degraded Mode (IBDM) Derivation:
When $K(t) = 0$, an ephemeral session key $K_{\text{deg}}$ is derived via RFC 5869 HKDF:
$$\text{PRK} = \text{HMAC-SHA256}(\text{Salt}=\texttt{"QRES-IBDM-SALT-V2"}, \text{IKM}=K_{\text{root}})$$
$$K_{\text{deg}} = \text{HMAC-SHA256}(\text{PRK}, \text{Info}\,||\,\texttt{0x01})[:32]$$
$$\text{Info} = \texttt{"QRES-IBDM-V2|DEV="}\,||\,\text{dev\_id}\,||\,\texttt{"|ROOT\_EP="}\,||\,\text{root\_ep}\,||\,\texttt{"|EP="}\,||\,\text{epoch}\,||\,\texttt{"|SEQ="}\,||\,\text{seq}$$

#### Cryptographic AAD Binding (NIST SP 800-38D):
The unencrypted outer routing metadata is bound into the AES-GCM GHASH tag via canonical length-prefixed Associated Authenticated Data:
$$\text{AAD} = \text{CanonicalPrefix}\big(\text{version}, \text{dev\_id}, \text{epoch}, \text{key\_id}, \text{sec\_mode}, \text{seq}, \text{root\_epoch}, \text{root\_key\_id}\big)$$
Any in-transit alteration of $\text{sec\_mode}$ or routing tags triggers an immediate `InvalidTag` rejection.

---

### D. Dynamic Watermark & Qubit Scaling Law

The low watermark $B_{\text{low}}(t)$ is dynamically modulated by telemetry demand velocity $\hat{R}_d(t)$ and channel noise $e(t)$:
$$B_{\text{low}}(t) = \min\Big(C_{\text{max}} - 2, \; \max\Big(B_{\text{base}}, \; \big\lceil \hat{R}_d(t) \cdot \overline{T}_{\text{qkd}} \cdot (1 + \alpha \cdot e(t)) \big\rceil\Big)\Big)$$
* When $K(t) \le B_{\text{low}}(t)$, background distillation is signaled.
* When $e(t) \ge 2.5\%$, raw block size expands from $N=1536$ to $N=3072$ to ensure post-Cascade privacy amplification satisfies the Leftover Hash Lemma.

---

### E. Optimization Objective and Stability Conditions

The controller minimizes the multi-objective loss function:
$$\min_{\pi} \quad \mathcal{J} = \mathbb{E}\Bigg[ \sum_{i=1}^N \Big( \omega_1 \cdot \mathbb{I}_{(\text{drop}_i)} + \omega_2 \cdot \mathbb{I}_{(\text{deadline\_miss}_i)} + \omega_3 \cdot \text{Delay}_i + \omega_4 \cdot \mathbb{I}_{(S_i = \text{DEGRADED})} \Big) \Bigg]$$
subject to:
$$\mathbb{P}(\text{Nonce Collision}) \le 2^{-96} \cdot \frac{M^2}{2} < 10^{-25}$$
$$\text{Memory Overhead } Q(t) \le Q_{\text{max}} < \infty \quad \forall t$$
$$K(t) \le C_{\text{max}} < \infty \quad \forall t$$

#### Boundedness & Stability:
Because the queue enforces $Q_{\text{max}} < \infty$ and prunes packets exceeding $D_{\text{max}}$, queue residence delay is strictly bounded:
$$\text{QueueDelay}(m_i) \le D_{\text{max}} < \infty$$
Eliminating the unbounded queue bloat observed in unconstrained FIFO buffering.

---

## 3. Assumptions and Novelty Boundaries

### Permissible Claims (What is Demonstrated):
1. **Decoupled Rate Matching:** Asynchronous reservoir and deadline controller eliminate publisher thread freezing ($1,173.60\text{ ms} \to 0.00\text{ ms}$).
2. **Deterministic $O(1)$ Lookup:** AKS eliminates trial decryption side-channels and computational overhead.
3. **Cryptographically Bound Routing Metadata:** Canonical AAD binds security modes and epoch tags into the AES-GCM tag.
4. **Continuity Under Starvation:** IBDM preserves 100% PDR under active eavesdropping by transitioning explicitly to classical HKDF session keys.

### Explicit Non-Claims (What Must NEVER Be Claimed):
1. *No Information-Theoretic Security for Telemetry:* AES-256-GCM is computationally secure.
2. *No Fresh Entropy in IBDM:* HKDF generates zero quantum entropy during starvation; security is strictly classical.
3. *No Physical Optical Hardware:* Evaluation is conducted on Qiskit Aer OpenMP simulation.
4. *No Novel Cipher:* Uses standard NIST primitives (AES-GCM, HKDF-SHA256, BB84).
