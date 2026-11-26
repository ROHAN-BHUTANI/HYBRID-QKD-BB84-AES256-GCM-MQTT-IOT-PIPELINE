# PROVISIONAL — REQUIRES INDEPENDENT LITERATURE VERIFICATION

# Research Direction: Security-Constrained, Deadline- and Freshness-Aware Allocation of Scarce QKD-Derived Key Material for Multi-Stream MQTT IoT Telemetry

> **IMPORTANT NOTICE FOR RESEARCHERS & REVIEWERS:**
> This document outlines a *provisional research hypothesis*. It has NOT yet been claimed as novel or submitted for publication.
> The primary mission of the Claude Co-work phase is to conduct an exhaustive literature search (IEEE Xplore, ACM Digital Library) to establish whether this exact problem formulation has been solved before.
> **DO NOT BEGIN CODING OR FABRICATING CLAIMS UNTIL PRIOR ART IS RIGOROUSLY AUDITED.**

---

## 1. Problem Formulation and Mathematical Motivation

In modern cyber-physical and mission-critical IoT systems (e.g., smart grids, medical telemetry, industrial automation), an IoT edge gateway or sensor cluster does not transmit a single homogeneous data stream. Instead, it concurrently manages multiple heterogeneous telemetry streams $\mathcal{S} = \{S_1, S_2, \dots, S_M\}$ sharing a single communications uplink:

1. **Stream 1: Safety-Critical Telemetry ($S_{\text{crit}}$):** Ultra-low latency, strict freshness requirement (Age of Information $\Delta_i(t) \le D_{\text{crit}}$), zero tolerance for packet loss, mandatory information-theoretic quantum forward secrecy.
2. **Stream 2: Routine Periodic Monitoring ($S_{\text{rout}}$):** Moderate arrival rate, relaxed deadline $D_{\text{rout}}$, moderate delay tolerance, can temporarily buffer during key starvation.
3. **Stream 3: High-Volume Diagnostic / Bulk Telemetry ($S_{\text{bulk}}$):** High throughput, elastic delay bounds, can tolerate computational fallback (IBDM) or delayed encryption.

### The Scarce Entropy Bottleneck
The local key reservoir $R(t)$ is replenished by the background QKD worker at a stochastic rate $\Lambda_{\text{qkd}}(t)$, which drops to zero during optical channel degradation or eavesdropping attacks ($e \ge 11\%$).

If keys are allocated using naive FIFO, greedy consumption, or round-robin:
- High-frequency bulk telemetry rapidly depletes the reservoir.
- When a safety-critical event occurs, the reservoir is empty ($R(t) = 0$).
- The safety-critical packet either misses its strict deadline $D_{\text{crit}}$ or is forced to degrade to a classical key, violating security policy.

---

## 2. Proposed Research Formulation: Constrained Key Scheduling

Let each stream $S_i$ have:
- Packet arrival process with rate $\lambda_i(t)$.
- Freshness deadline $D_i$ and maximum Age of Information (AoI) bound $\Delta_i^{\text{max}}$.
- Security tier $\sigma_i \in \{\text{STRICT\_QUANTUM}, \text{COMPUTATIONAL\_FALLBACK\_ALLOWED}, \text{CLEAR\_ALLOWED}\}$.
- Penalty weight $w_i$ for deadline violation.

### Optimization Objective
Develop a dynamic online scheduling policy $\pi^*$ that determines at each transmission epoch $t$:
1. Which queue $i \in \mathcal{S}$ is granted the next transmission slot.
2. Whether an available quantum key $k \in R(t)$ is allocated, or whether the packet is deferred, dropped, or served via computational fallback.

The formal objective is to minimize long-term average delay penalty and AoI under reservoir stability constraints:

$$\min_{\pi} \limsup_{T \to \infty} \frac{1}{T} \sum_{t=1}^T \sum_{i=1}^M \left[ w_i \cdot \mathbb{I}(\text{delay}_i(t) > D_i) + \alpha_i \Delta_i(t) \right]$$

subject to:
$$R(t+1) = \min\left(C, \; R(t) - \sum_{i=1}^M a_i(t) + \Lambda_{\text{qkd}}(t)\right) \ge 0$$
$$\sum_{i=1}^M a_i(t) \le R(t)$$
$$a_i(t) \in \{0, 1\}, \quad \text{where } a_i(t) = 1 \text{ if key allocated to stream } i$$
$$\sigma_i = \text{STRICT\_QUANTUM} \implies \text{fallback}_i(t) = 0, \quad \forall t$$

---

## 3. Candidate Theoretical Frameworks

To solve this constrained scheduling problem without requiring a priori knowledge of channel noise or burst arrivals, consider two candidate distributed-systems frameworks:

1. **Lyapunov Drift-Plus-Penalty Optimization:**
   - Define virtual queues for deadline violation and reservoir deficit.
   - Design a dynamic $V$-parameter trade-off between key preservation and immediate packet delivery.
   - Provides provable $O(1/V, V)$ performance bounds.
2. **Constrained Markov Decision Process (CMDP):**
   - States: $(R(t), Q_1(t), \dots, Q_M(t), \Delta_1(t), \dots, \Delta_M(t))$.
   - Actions: Allocations $a_i(t)$ and transmission decisions.
   - Solvable via linear programming or lightweight dual-decomposition heuristic suitable for low-power IoT microcontrollers.

---

## 4. Work Plan for Claude Co-work Phase

Before writing a single line of implementation:
1. **Literature Audit (Crucial):** Search IEEE Xplore, ACM Digital Library, and arXiv for:
   - "QKD key allocation IoT"
   - "Age of Information quantum key distribution"
   - "Scarce key scheduling wireless sensor networks"
   - "Multi-stream QKD buffer management"
2. **Identify Differentiation:** Confirm whether existing QKD networking literature (e.g., QKD mesh networks, trusted relay key management) addresses end-device multi-stream AoI scheduling, or if prior art is confined to core network routing.
3. **Formal Specification:** If verified distinct, draft the formal algorithm and state transition proofs before extending the Q-Res testbed.
