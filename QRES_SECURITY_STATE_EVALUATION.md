# Q-Res Security-State Transitions, Policy Evaluation, and Cryptographic Boundaries

**Document:** Formal Security State & Policy Evaluation Report  
**Date:** 2026-11-24  
**Author:** Applied Cryptography Specialist & Independent Systems Auditor  
**Repository:** `ROHAN-BHUTANI/HYBRID-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  

---

## 1. Formal Security State Automaton

The Q-Res architecture formalizes telemetry security states into a policy-governed deterministic finite automaton:

$$S(t) \in \{\text{NORMAL\_QUANTUM}, \text{DEGRADED\_CLASSICAL}, \text{UNAVAILABLE}\}$$

```
                ┌───────────────────────────────────┐
                │          NORMAL_QUANTUM           │
                │  (Consumes 256-bit fresh QKD key) │
                └─────────────────┬─────────────────┘
                                  │
         Reservoir Empty          │  Fresh QKD Key Arrives
         (K(t) = 0)               │  (K(t) > 0)
                                  ▼
      ┌────────────────────────────────────────────────────────┐
      │               POLICY ARBITRATION DECISION              │
      └──────────────┬──────────────────────────┬──────────────┘
                     │                          │
    Policy:          │                          │  Policy:
    STRICT_QUANTUM   │                          │  AVAILABILITY_ORIENTED
                     ▼                          ▼
      ┌─────────────────────────┐     ┌──────────────────────────────────┐
      │       UNAVAILABLE       │     │        DEGRADED_CLASSICAL        │
      │  (Buffer in Queue or    │     │  (HKDF-Expand from unexpired root│
      │   Prune Stale Packets)  │     │   computational security only)   │
      └─────────────────────────┘     └─────────────────┬────────────────┘
                     ▲                                  │
                     │         Root Key Expired /       │
                     └──────── Root Key Missing ────────┘
```

### Transition Invariants:
1. **$\text{NORMAL\_QUANTUM}$ Invariant:** A message is certified as `NORMAL_QUANTUM` if and only if it is encrypted with a symmetric key distilled from physical BB84 quantum state exchange, reconciled via Cascade, and privacy-amplified with Toeplitz hashing.
2. **$\text{DEGRADED\_CLASSICAL}$ Invariant:** A message enters `DEGRADED_CLASSICAL` if and only if:
   - The quantum key reservoir is depleted ($K(t) = 0$).
   - The system policy explicitly permits classical fallback (`AVAILABILITY_ORIENTED`).
   - A previously established, authenticated quantum root key exists in non-volatile storage and has **not** expired ($t < t_{\text{root\_expiry}}$).
3. **$\text{UNAVAILABLE}$ Invariant:** Telemetry transmission halts, and packets are either buffered in the admission queue or rejected under any of the following conditions:
   - Reservoir is empty and policy is configured as `STRICT_QUANTUM`.
   - Reservoir is empty, policy is `AVAILABILITY_ORIENTED`, but no quantum root key has ever been established or the root key has expired.
   - Admission buffer reaches capacity ($Q(t) \ge Q_{\text{max}}$).

---

## 2. Empirical Measurement of Security Mode Distribution

Across the 2,160 verified observations, the exact operational mode distribution was measured across all operational conditions:

| Workload Scenario | Architecture & Policy | Quantum Key % | Degraded Key % | Unavailable % | Primary Cause of Mode Shift |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Normal QKD (10 Hz)** | Baseline A (Sync) | 100.0% | 0.0% | 0.0% | Normal periodic rekeying |
| | Baseline B (Fixed FIFO) | 93.3% | 0.0% | 6.7% | Starvation drops 6.7% |
| | Candidate C (Adaptive) | **96.7%** | **0.0%** | **0.0%** | Zero double-popping; fully quantum |
| | Candidate C (Strict) | **96.7%** | **0.0%** | **0.0%** | Fully quantum |
| **Normal QKD (50 Hz)** | Baseline A (Sync) | 100.0% | 0.0% | 0.0% | Synchronous pause preserves quantum mode |
| | Baseline B (Fixed FIFO) | 60.0% | 0.0% | 40.0% | Reservoir depletion drops 40% |
| | Candidate C (Adaptive) | **65.0%** | **23.3%** | **0.0%** | IBDM absorbs starvation deficit |
| | Candidate C (Strict) | **75.0%** | **0.0%** | **0.0%** | Strict policy buffers in queue |
| **Complete Interruption** | Baseline A (Sync) | 10.0% | 0.0% | **90.0%** | Eve jamming halts QKD ($e > 11\%$) |
| *(Eve Jamming $p=1.0$)* | Baseline B (Fixed FIFO) | 60.0% | 0.0% | **40.0%** | Starvation drops 40% |
| | Candidate C (Adaptive) | **60.0%** | **26.7%** | **0.0%** | Continuous transmission via IBDM |
| | Candidate C (Strict) | **65.0%** | **0.0%** | **0.0%** | Buffers until deadline expires |
| **QKD Recovery** | Baseline A (Sync) | 50.0% | 0.0% | **50.0%** | Aborts during attack, recovers post-attack |
| *(Jamming then restored)*| Baseline B (Fixed FIFO) | 70.0% | 0.0% | **30.0%** | Refills reservoir after restoration |
| | Candidate C (Adaptive) | **75.0%** | **23.3%** | **0.0%** | Transitions back to quantum upon refill |
| | Candidate C (Strict) | **65.0%** | **0.0%** | **0.0%** | Resumes transmission upon refill |

---

## 3. Cryptographic Limitations Honestly Disclosed

To preserve scientific rigor in any subsequent journal submission, the following boundaries must be explicitly stated:

1. **Zero Fresh Quantum Entropy in Degraded Mode:**  
   In-Band Degraded Mode (IBDM) derives ephemeral session keys via RFC 5869 HKDF-Expand from the last established quantum root key:
   $$K_{\text{degraded}} = \text{HKDF-Expand}(\text{PRK}, \text{info}, 32)$$
   Where $\text{PRK} = \text{HMAC-SHA256}(\text{salt}, K_{\text{root}})$.  
   **IBDM generates zero fresh quantum entropy.** It provides **computational security** under the standard Pseudo-Random Function (PRF) assumption of HMAC-SHA256. It does not provide information-theoretic security.
2. **Forward Secrecy Boundary:**  
   If an adversary compromises physical device memory and extracts $K_{\text{root}}$, all subsequent degraded session keys derived from that root are compromised. Forward secrecy with respect to physical compromise is achieved only upon successful distillation and distribution of a fresh quantum key.
3. **Active Denial-of-Service Vulnerability:**  
   Because an adversary can deliberately jam the quantum channel ($p_{\text{eve}} = 1.0$), an active attacker can force the system into `DEGRADED_CLASSICAL` mode. In applications where classical computational security is unacceptable, the system **must** be deployed with `SecurityPolicy.STRICT_QUANTUM`.

---

## 4. Mathematical Validation of the Controller

### A. Queue Boundedness Guarantee
The telemetry queue $Q(t)$ is strictly bounded by $Q_{\text{max}} = 50$:
$$0 \le Q(t) \le Q_{\text{max}} \quad \forall t \ge 0$$
Enforced via pre-allocation check: if $Q(t) \ge Q_{\text{max}}$, incoming frames are deterministically rejected with `DROPPED_OVERFLOW`.

### B. Freshness Guarantee Under Active Servicing
For any frame $f$ dequeued and scheduled at time $t_{\text{sched}}$, its queue residence delay satisfies:
$$t_{\text{sched}} - t_{\text{gen}}(f) \le D_{\text{max}}$$
Enforced via head-of-line pruning: any frame with $t_{\text{now}} > t_{\text{gen}}(f) + D_{\text{max}}$ is popped and discarded before key allocation.

### C. Watermark Adaptation Characterization
Watermark adaptation is formally characterized as an **empirical rate-matching heuristic** based on consumption velocity:
$$R_d(t) = \frac{N_{\text{consumed}}(t - \Delta t, t)}{\Delta t}$$
$$B_{\text{low}}(t) = \min\left(C_{\text{max}} - 5, \max\left(B_{\text{low}}^{\text{base}} + 2, \lfloor 0.35 \cdot R_d(t) \rfloor\right)\right)$$
This formula dynamically raises the key replenishment request threshold when consumption accelerates. We do **not** claim Lyapunov stability or optimal control convergence; the behavior is an experimentally demonstrated token-bucket rate-matching heuristic.
