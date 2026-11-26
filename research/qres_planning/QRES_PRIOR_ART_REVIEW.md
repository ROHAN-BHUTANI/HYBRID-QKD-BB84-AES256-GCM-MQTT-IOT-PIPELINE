# PRIOR-ART REVIEW AND SYSTEMS LANDSCAPE ANALYSIS
## Quantum Key Distribution (QKD) Key Pools, Asynchronous Rekeying, and IoT Telemetry Rate Matching

**Document ID:** QRES-LIT-REV-2026-v1  
**Project:** Hybrid BB84 QKD + AES-256-GCM Telemetry over MQTT  
**Investigation Scope:** Literature, Standards, and Industrial Prior Art through November 2026  
**Investigator Role:** Principal Distributed-Systems Researcher, Quantum Cryptography Specialist, and Journal Peer Reviewer  
**Status:** Planning & Feasibility Deliverable 1  

---

## 1. Executive Summary and Problem Context

The core challenge under investigation is the **stochastic supply versus deterministic demand impedance mismatch** in quantum-assisted IoT networks:

$$\text{Supply: } R_k(t) \sim \mathcal{F}(\lambda(t), p_{\text{eve}}(t), \text{leak}_{\text{EC}}, \epsilon_{\text{sec}}) \quad \longleftrightarrow \quad \text{Demand: } R_d(t) \sim \lambda_{\text{telemetry}}(t) \cdot \frac{1}{M}$$

- **Stochastic Key Supply ($R_k$):** Physical and simulated QKD generation is fundamentally discrete, bursty, and stochastic. Usable secret key generation fluctuates with optical channel attenuation, environmental depolarizing noise $\lambda(t)$, classical post-processing overhead (Cascade error reconciliation rounds and parity leakage $\text{leak}_{\text{EC}}$), and drops to zero whenever eavesdropping ($p_{\text{eve}}$) drives the Quantum Bit Error Rate (QBER) above the abort threshold ($QBER > 11\%$).
- **Deterministic/Bursty IoT Telemetry Demand ($R_d$):** Industrial IoT sensors, smart grids, and cyber-physical systems generate telemetry at fixed rates (e.g., 10 Hz, 50 Hz, 100 Hz) or in operational bursts. To comply with NIST SP 800-38D and prevent GMAC authentication tag forgery via nonce collision, symmetric keys must be retired after an invocation bound $M$ (where $M \ll 2^{32}$ in high-security configurations).

When sustained consumption exceeds quantum key generation ($R_d(t) > R_k(t)$), the system faces **Key Pool Starvation**. 

Existing literature predominantly bifurcates into:
1. **Theoretical/Mathematical Queuing Formulations:** Formulate Markovian key-pool depletion equations without executing real network sockets or verifying end-to-end cryptographic protocols (e.g., Sun et al., *IEEE IoT-J* 2023).
2. **Synchronous Stop-and-Wait Demonstrators:** Halt the application telemetry thread whenever a key expires to run an in-band or out-of-band QKD handshake, introducing severe latency spikes and dropping continuous telemetry (e.g., Farooq et al., 2024; existing prototype in this repository).
3. **Static Pre-Negotiated Key Pools:** Load pre-generated key arrays into memory and iterate through them, deferring the continuous generation problem entirely (e.g., Alshowkan et al., *Sci. Rep.* 2022).
4. **Periodic Timers with Hard Stalls:** Trigger rekeying every $T$ seconds, suspending the transmission pipeline during negotiation (e.g., Rao et al. / QuantumShield 2026; Perez-Pena et al. 2024).

This document presents a comprehensive, unvarnished investigation across 13 core technical areas and 8 key reference works to establish whether an asynchronous key reservoir with adaptive rate matching constitutes a publishable systems contribution or standard distributed systems engineering.

---

## 2. Granular Investigation across Mandated Technical Areas

### Area A: QKD Key Pools and Key Reservoirs
* **State of the Art:** The concept of buffering quantum keys in local memory or secure hardware buffers prior to application consumption is standard in production QKD networks (e.g., Toshiba QKD Network, ID Quantique Cerberis, Quantum Xchange Phio TX). Keys derived from quantum post-processing are queued in a FIFO buffer. Upper-layer ciphers pop keys as needed.
* **Key Findings:** Storing keys in a pool is **not novel**. However, existing hardware implementations treat the pool as a passive storage buffer. When the pool empties, client requests simply fail with error codes (e.g., `STATUS_NO_KEY`), throwing the failure handling onto the application.
* **Relevance to Q-Res:** A simple FIFO key pool has zero novelty. Any contribution must reside in *active reservoir management*—dynamic watermark-driven generation control, predictive allocation, and continuous telemetry rate-matching under depletion.

### Area B: Asynchronous QKD Key Generation
* **State of the Art:** In production metropolitan QKD networks (e.g., Tokyo QKD Network, Cambridge Quantum Network, UK Quantum Network), key generation runs asynchronously as a background daemon decoupled from data traffic. Sifting, error reconciliation, and privacy amplification execute over dedicated classical channels independently of payload transmission.
* **Key Findings:** Coupling QKD generation synchronously to message publishing (as seen in toy academic prototypes like our current `_do_rekey()` blocking call) is an architectural anti-pattern. Decoupling QKD into an asynchronous background producer is standard best practice, not an algorithmic invention.
* **Relevance to Q-Res:** Background worker generation is a prerequisite for a credible systems paper, but cannot be claimed as the primary intellectual contribution.

### Area C: QKD Key Management Systems (KMS)
* **State of the Art:** Modern QKD Key Management Systems (KMS/KME) act as trusted middleboxes that sit between physical QKD nodes and secure application entities (SAEs). A KMS aggregates keys from multiple physical links, stores them in key databases, routes keys across multi-hop trusted relays, and serves keys via standardized APIs.
* **Key Findings:** Key management architectures in wide-area networks focus heavily on routing and multi-hop key agreement (e.g., Dijkstra routing with key-availability weights). However, **edge-to-cloud IoT architectures cannot host full-scale KMS middleboxes** due to extreme compute and memory constraints on edge devices.
* **Relevance to Q-Res:** Designing a lightweight, embedded-friendly Key Reservoir Engine directly integrated into the IoT client/gateway—without requiring an external enterprise KMS server—addresses an authentic edge-systems constraint.

### Area D: ETSI GS QKD 014 and QKD 004 Interfaces
* **State of the Art:** 
  - **ETSI GS QKD 004:** Specifies the Application Interface for QKD nodes (REST/JSON and C APIs for point-to-point links).
  - **ETSI GS QKD 014:** Specifies the Key Delivery API from KMS to Secure Application Entities. The API defines endpoints such as `/api/v1/keys/{slave_sae_id}/enc_keys` (where the master application requests keys and receives `(key_ID, key_bytes)`) and `/api/v1/keys/{master_sae_id}/dec_keys?key_ID=...` (where the slave application retrieves key material by ID).
  - **ETSI GS QKD 015 & 018:** Specify orchestration and multi-tenant security architecture.
* **Key Findings:** ETSI 014 mandates that once a key is delivered to an application, it must be purged from the active KMS pool. Furthermore, ETSI 014 relies on heavy HTTP/REST semantics (TCP handshakes, JSON parsing, TLS overhead), which are prohibitive for sub-millisecond, low-power IoT sensor loops.
* **Relevance to Q-Res:** Q-Res can adopt ETSI key-state semantics (Key IDs, atomic consumption, status returns), but must adapt them to an in-process / lightweight IPC mechanism or lightweight in-band MQTT framing suitable for IoT constraints.

### Area E: Quantum Key Supply-Demand Dynamics
* **State of the Art:** Classical network queueing treats buffer arrivals as data packets and server capacity as transmission bandwidth. In QKD key management, this is inverted: **arrivals are cryptographic keys** (produced by quantum post-processing), and **services are data packets** (which consume key material to achieve encryption).
* **Key Findings:** While the inverted queueing concept has been studied mathematically (e.g., Sun et al. 2023, Mehic et al. 2020), empirical systems papers measuring queue dynamics, buffer backpressure, and socket-level telemetry latency under real broker queue contention are nearly non-existent.
* **Relevance to Q-Res:** Bridging the queueing theory with real OS socket empirical measurements (inter-departure time, jitter CDF, queue bloat) provides empirical validity.

### Area F: Adaptive Key Allocation under Channel Degradation
* **State of the Art:** When fiber attenuation increases or optical alignment drifts, QKD key rates drop. In wide-area networks, adaptive allocation re-routes traffic to alternative paths with higher key reserves (QuIKS, TU Delft / TU Eindhoven frameworks).
* **Key Findings:** In single-link edge IoT topologies (one sensor node communicating with an ingestion gateway via an untrusted broker), spatial re-routing is impossible. Adaptive mechanisms must operate in the **temporal and algorithmic domains** (e.g., adjusting invocation bounds, throttling non-critical telemetry, or transitioning cryptographic modes).
* **Relevance to Q-Res:** Formulating an elastic temporal rate-matching policy for edge IoT nodes is a viable candidate mechanism.

### Area G: IoT Telemetry Continuity during Key Exhaustion
* **State of the Art:** When keys run out, existing systems either:
  1. *Block the sender:* Halts transmission until QKD replenishes the pool (violates hard real-time deadlines in SCADA/industrial IoT).
  2. *Drop packets:* Discards readings until new keys arrive (unacceptable for mission-critical environmental or telemetry monitoring).
  3. *Unsafe fallback:* Continues encrypting under the exhausted key with fresh nonces (violates NIST invocation limits; risks catastrophic plaintext XOR leakage under nonce collisions).
* **Key Findings:** Prior literature lacks a formal, safe, and transparent continuity protocol that preserves uninterrupted telemetry delivery without violating cryptographic boundaries.
* **Relevance to Q-Res:** Developing a formally verified **In-Band Degraded Mode (IBDM)** with explicit epoch signaling represents a critical systems problem.

### Area H: MQTT Key Rotation and Epoch-Based Key Management
* **State of the Art:** MQTT 3.1.1 and 5.0 do not natively support payload-level key rotation. When payload encryption is applied, authors typically stamp an application header. Most implementations use static pre-shared keys or periodic timer renegotiation.
* **Key Findings:** In asynchronous pub-sub messaging, messages may be delayed in broker queues or arrive out-of-order across QoS 1 retransmissions. If key rotation purges the old key instantly, in-flight messages fail authentication.
* **Relevance to Q-Res:** A dual-epoch associative key cache indexed by `(epoch, key_id)` is strictly necessary to guarantee zero packet drops during network reordering.

### Area I: DTLS 1.3, IPsec ESP, and WireGuard Rekeying Mechanisms
* **State of the Art:**
  - **IPsec ESP (RFC 4303):** Uses a Security Parameter Index (SPI) in every packet header to look up Security Associations (SAs) in $O(1)$ time. Rekeying establishes a new SA before deleting the old SA (overlapping lifetime window).
  - **DTLS 1.3 (RFC 9147):** Uses an explicit 2-bit or full `epoch` field in the record header. Handshakes negotiate epoch $e+1$ in the background while data continues flowing on epoch $e$. The receiver accepts packets from both epochs during a bounded transition window.
  - **WireGuard (Donenfeld, NDSS 2017):** Implements 1-RTT NoiseIK handshakes. Rekeying is timer-driven and message-counter-driven ($2^{64}$ limit, rekey at $2^{60}$ or 120 seconds). Packets carry a 32-bit `receiver_index` identifying the exact key session. WireGuard maintains current, previous, and next sessions concurrently.
* **Key Findings:** Trial decryption (as used in our existing prototype) is completely absent in production protocols. All standard protocols use explicit in-band indices (SPI, Epoch, Receiver Index) for $O(1)$ associative lookup.
* **Relevance to Q-Res:** Q-Res must align with RFC 4303 / RFC 9147 epoch architectures. Stamping `(epoch, key_id)` is standard systems engineering; claiming it as a "novel invention" would be rejected by reviewers.

### Area J: HKDF-Based Key Derivation and Ratcheting
* **State of the Art:**
  - **Signal Protocol (Double Ratchet):** Combines asymmetric Diffie-Hellman ratcheting with symmetric KDF ratcheting (HKDF-SHA256). Every message advances the symmetric ratchet, guaranteeing forward secrecy and break-in recovery.
  - **DSEKP (Rakshit et al., 2025):** Dynamic Session-Key Rekeying Protocol for ESP32 microcontrollers over Mosquitto using HKDF-SHA256. Derives per-packet keys from sequence numbers and timestamps.
  - **MQTT-HS (2026):** Proxy-mediated hybrid protocol using ECDH and HKDF for ephemeral key refreshing.
* **Key Findings:** HKDF is purely classical. If a QKD system runs out of keys and uses HKDF-Expand on the last quantum key, **it does not generate new quantum entropy**. It creates an ephemeral classical symmetric chain. If the root key was quantum-secure, the chain retains 128-bit post-quantum security against Grover's algorithm (under AES-256), but loses information-theoretic security.
* **Relevance to Q-Res:** If HKDF ratcheting is used during QKD starvation, the paper **must explicitly acknowledge that the system enters a degraded classical/post-quantum security mode**. Falsely claiming "quantum security" for HKDF-derived keys is academic fraud.

### Area K: Secure Fallback Strategies during QKD Unavailability
* **State of the Art:** In telecommunication QKD networks, fallback strategies include switching to Post-Quantum Cryptography (e.g., ML-KEM / Kyber-768 encapsulation) or falling back to pre-shared symmetric master keys.
* **Key Findings:** Aloun et al. (*Computation* 2026) modeled switching between QKD-OTP, QKD-AES, and PQC fallback based on QBER. However, their model was purely a discrete-event SimPy script without real network sockets or packet-level verification.
* **Relevance to Q-Res:** Realizing a concrete, socket-level graceful degradation policy that maintains MQTT payload throughput under active Eve jamming is a valuable systems demonstration.

### Area L: QKD / Post-Quantum Cryptography (PQC) Hybrid Architectures
* **State of the Art:** Standards bodies (NIST, BSI, ANSSI, ETSI) strongly advocate for **hybrid key exchange** ($K = \text{KDF}(K_{\text{QKD}} \parallel K_{\text{PQC}})$ or Dual-PRF). If either the quantum channel or the PQC computational hardness assumption fails, the session remains secure.
* **Key Findings:** Combining QKD with PQC on resource-constrained IoT nodes faces the severe memory and computational footprint of lattice cryptography (e.g., ML-KEM public keys of 800–1184 bytes and CPU-heavy polynomial multiplication).
* **Relevance to Q-Res:** Q-Res focuses on edge nodes where local PQC key generation may be too costly, making an efficient, QKD-backed reservoir with lightweight symmetric ratcheting highly relevant.

### Area M: Rate Matching between Stochastic Key Supply and Deterministic Demand
* **State of the Art:** In industrial engineering, rate-matching uses leaky-bucket or token-bucket flow control, watermarked buffers, and feedback throttling. In QKD, rate matching has only been analyzed at the macro optical routing layer, not at the edge MQTT application layer.
* **Key Findings:** This is the **most defensible research niche**. How an edge IoT client balances stochastic quantum key generation rates ($R_k$) against deterministic telemetry rates ($R_d$) under varying noise and attack conditions without stalling or dropping frames has never been empirically evaluated on native MQTT sockets.

---

## 3. Deep-Dive Audit of Specific Key Prior-Art Systems

```
+------------------------------------------------------------------------------------------------------------------------------------+
|                                    PRIOR-ART DEEP AUDIT: ARCHITECTURAL & METHODOLOGICAL PROFILES                                   |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Paper / System           | Core Architecture     | Rekeying & Buffer Strategy            | Fatal Flaw / Reviewer Objection         |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Alshowkan et al. (2022)  | Physical QKD hardware | Static pre-shared key pool;           | No dynamic in-stream rekeying;          |
| Scientific Reports       | over ORNL fiber       | sequential consumption per SCADA cmd  | plaintext SCADA payloads (GMAC only)    |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Farooq et al. (2024)     | Qiskit BB84/B92       | Synchronous on-demand rekeying;       | WebSocket simulation (no real sockets); |
| IEEE WPMC                | + ChaCha20/AES + MQTT | halts stream during QKD negotiation   | stream freezes; packet loss under burst |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| QuantumShield (2026)     | Simulated BB84 +      | Periodic timer-based rekeying;        | Fixed timer causes 210 ms stream stall; |
| Rao et al.               | Kyber-768 + ASCON-128 | fixed interval refresh                | no Cascade leakage tracking             |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| MQTT-HS (2026)           | Proxy-mediated ECDH   | Ephemeral session rekeying            | Purely classical; zero quantum entropy; |
| ResearchGate             | + HKDF + AES-GCM      | via formal ProVerif handshake         | proxy creates single point of failure   |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Sun et al. (2023)        | Markovian QKD pool    | Key consumption modeled via           | Pure math/Markov equations;             |
| IEEE IoT-J               | for CoAP/MQTT         | birth-death queueing process          | zero executable code; no OS sockets     |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Aloun et al. (2026)      | Q-SEE simulation      | Adaptive cipher switching             | SimPy/NetworkX event simulator;         |
| MDPI Computation         | (OTP -> AES -> PQC)   | based on QBER and simulated pool      | no real crypto executed; no TCP sockets |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Rakshit et al. (2025)    | DSEKP on ESP32 /      | Invocation-bounded ratcheting via     | Classical PRNG entropy only;            |
| arXiv (Nov 2025)         | Raspberry Pi + Mosq.  | HKDF-SHA256 and sequence watermarks   | no QKD integration                      |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
| Perez-Pena et al. (2024) | QRNG streaming        | Stream pre-recorded QRNG bits;        | Uses unauthenticated AES-CBC;           |
| MDPI Sensors             | + AES-256-CBC + Mosq. | timer-based periodic refresh          | QRNG is not QKD (no channel estimation) |
+--------------------------+-----------------------+---------------------------------------+-----------------------------------------+
```

---

## 4. Critical Synthesis: What is Solved vs. What is Genuinely Open

### What Prior Art Has Already Solved (DO NOT CLAIM AS NOVEL)
1. **Key Pools:** Buffering QKD keys in a local pool is standardized (ETSI GS QKD 014) and commercially deployed. Claiming "we invented a key pool" is instant desk-reject material.
2. **Asynchronous Production:** Decoupling QKD generation from data transmission is standard practice in telecommunication networks.
3. **Epoch-Based In-Band Signaling:** Indexing keys by ID or Epoch to avoid trial decryption has been standard in IPsec (RFC 4303) and DTLS (RFC 9147) for over 15 years.
4. **Invocation Capping:** Enforcing message counters to prevent AES-GCM nonce reuse is a literal mandate of NIST SP 800-38D Section 8.3.
5. **Markovian Depletion Modeling:** Mathematical equations modeling QKD pool starvation were already published in *IEEE IoT-J* by Sun et al. (2023).

### What Remains Genuinely Open (THE VIABLE SYSTEMS RESEARCH NICHE)
1. **Closing the Theory-to-Socket Gap:** Sun et al. (2023) provided Markov models but no running code. Alshowkan et al. (2022) ran real hardware but used static pre-shared key pools without dynamic replenishment. Farooq et al. (2024) ran simulated QKD but stalled the stream on WebSockets. **No published work has designed, formally specified, and empirically measured a live, asynchronous rate-matched key reservoir operating over real OS TCP/TLS sockets connected to a production MQTT broker.**
2. **Predictable Starvation Handling under Active Quantum Denial-of-Service:** When Eve attacks the quantum channel, QBER spikes, causing 100% of QKD negotiations to abort. How an IoT sensor client autonomously detects reservoir starvation, applies elastic rate-matching, safely transitions to an authenticated ephemeral ratchet without dropping telemetry or reusing nonces, and resynchronizes with the cloud gateway once QKD recovers, is an **unresolved systems engineering problem**.
3. **Quantifying the Jitter-Entropy Trade-off:** Providing exact empirical distributions (p50, p95, p99 latency and jitter CDFs) comparing synchronous stop-and-wait, periodic timers, and asynchronous reservoir architectures under continuous 10 Hz, 50 Hz, and 100 Hz telemetry streams.

---
*Deliverable 1 complete. Basis established for Novelty Matrix, Mathematical Modeling, and Architecture Blueprint.*
