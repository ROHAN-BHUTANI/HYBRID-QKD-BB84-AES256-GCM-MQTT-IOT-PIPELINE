# Q-Res Algorithm Specification & Pseudocode

**Document:** Algorithmic Definitions and Complexity Analysis  
**Module Target:** `qkd/deadline_controller.py`, `qkd/reservoir.py`, `cloud_receiver/aks.py`  
**Status:** Defensible Systems Formulation  

---

## 1. Algorithmic Overview

The Q-Res control plane operates via three synchronized algorithms:
1. **Algorithm 1:** Telemetry Admission & Deadline Pruning (`enqueue_telemetry`).
2. **Algorithm 2:** Joint Key Allocation & Security State Decision (`schedule_next_transmission`).
3. **Algorithm 3:** Associative Key Store $O(1)$ Direct Lookup (`lookup_key`).

---

## 2. Formal Pseudocode

### Algorithm 1: Telemetry Admission & Deadline Enforcement
```python
Procedure ENQUEUE_TELEMETRY(seq, payload, deadline_bound D_max, capacity Q_max):
    now <- CURRENT_TIME_SECONDS()
    deadline <- now + D_max
    
    ACQUIRE(controller_lock)
    TRY:
        // Enforce Bounded Transmission Buffer
        if LENGTH(queue) >= Q_max then:
            INCREMENT(total_dropped_overflow)
            LOG_WARNING("Queue overflow: dropping packet", seq)
            return FALSE
        
        frame <- TelemetryFrame(seq, payload, arrival_time=now, deadline=deadline)
        queue.APPEND(frame)
        INCREMENT(total_enqueued)
        return TRUE
    FINALLY:
        RELEASE(controller_lock)
```

---

### Algorithm 2: Joint Key Allocation & State Arbitrator
```python
Procedure SCHEDULE_TRANSMISSION():
    now <- CURRENT_TIME_SECONDS()
    
    ACQUIRE(controller_lock)
    TRY:
        // 1. Head-of-Line Deadline Pruning (Prevent Queue Bloat)
        while queue IS NOT EMPTY:
            head <- queue.PEEK()
            if now > head.deadline then:
                expired <- queue.POP_LEFT()
                INCREMENT(total_dropped_deadline)
                LOG_DEBUG("Dropped stale frame exceeding deadline", expired.seq)
            else:
                break
                
        if queue IS EMPTY then:
            return (NULL, NULL, NULL)
            
        frame <- queue.POP_LEFT()
        INCREMENT(total_serviced)
        
        // 2. Quantum Key Inventory Allocation
        fresh_key <- reservoir.POP_KEY(block=FALSE)
        
        if fresh_key IS NOT NULL then:
            current_sec_mode <- "NORMAL_QUANTUM"
            INCREMENT(total_quantum_allocated)
            RECORD_CONSUMPTION(now)
            ADAPT_WATERMARKS_LOCKED()
            return (frame, "NORMAL_QUANTUM", fresh_key)
            
        // 3. Reservoir Starvation Fallback (IBDM)
        if last_quantum_root IS NOT NULL and NOT IS_EXPIRED(last_quantum_root) then:
            current_sec_mode <- "DEGRADED_CLASSICAL"
            INCREMENT(total_degraded_allocated)
            ADAPT_WATERMARKS_LOCKED()
            return (frame, "DEGRADED_CLASSICAL", NULL)
        else:
            // 4. Halting under Expired Root
            current_sec_mode <- "UNAVAILABLE"
            INCREMENT(total_unavailable_events)
            return (frame, "UNAVAILABLE", NULL)
            
    FINALLY:
        RELEASE(controller_lock)
```

---

### Algorithm 3: Associative Key Store (AKS) Deterministic $O(1)$ Lookup
```python
Procedure AKS_LOOKUP(epoch, key_id, current_time):
    composite_index <- (epoch, key_id)
    now <- current_time or CURRENT_TIME_SECONDS()
    
    ACQUIRE(aks_lock)
    TRY:
        INCREMENT(total_lookups)
        entry <- store.GET(composite_index)
        
        if entry IS NULL then:
            INCREMENT(failed_lookups)
            return NULL  // Immediate rejection; NO trial decryption
            
        if now >= entry.expiry then:
            INCREMENT(failed_lookups)
            DELETE(store, composite_index)
            return NULL  // Expired key dropped
            
        INCREMENT(successful_lookups)
        return entry.key_bytes
    FINALLY:
        RELEASE(aks_lock)
```

---

## 3. Asymptotic Complexity Analysis

| Operation | Target Mechanism | Time Complexity | Space Complexity |
| :--- | :--- | :---: | :---: |
| **Telemetry Enqueue** | Bounded deque insertion (`queue.append`) | $O(1)$ | $O(Q_{\text{max}})$ |
| **Deadline Pruning** | Head-of-line checking (`queue.popleft`) | Amortized $O(1)$ | $O(1)$ |
| **Reservoir Pop** | Double-ended queue pop (`deque.popleft`) | $O(1)$ | $O(C_{\text{max}})$ |
| **AKS Key Lookup** | Composite hash table lookup (`dict.get`) | Average $O(1)$<br>Worst $O(1)$ | $O(N_{\text{active\_epochs}})$ |
| **AEAD AAD Encoding** | Length-prefixed 8-field binary pack | $O(1)$ ($\le 128$ bytes) | $O(1)$ |
| **Replay Check** | RFC 4303 64-bit sliding window bitmask | $O(1)$ bit shift | $O(1)$ (8 bytes) |

---

## 4. Stability and Boundedness Proof

### Theorem 1 (Queue Boundedness):
Let telemetry arrivals follow an arbitrary stochastic or bursty arrival process with rate $\lambda(t)$. Under the deadline-aware admission policy with capacity $Q_{\text{max}}$ and freshness deadline $D_{\text{max}}$, the transmission queue delay $W_i$ for any admitted packet $m_i$ satisfies:
$$W_i \le D_{\text{max}} < \infty \quad \forall i$$
and total queue occupancy satisfies:
$$Q(t) \le Q_{\text{max}} < \infty \quad \forall t \ge 0$$

### Proof:
By definition of Algorithm 1, no frame is admitted when $Q(t) = Q_{\text{max}}$, bounding occupancy to $Q_{\text{max}}$. By definition of Algorithm 2, any queued frame whose residence time exceeds $D_{\text{max}}$ is discarded at the head of the queue prior to encryption. Hence, no serviced frame can ever have queue residence delay exceeding $D_{\text{max}}$. Thus, the queueing delay is strictly bounded. $\blacksquare$
