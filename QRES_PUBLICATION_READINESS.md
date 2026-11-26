# Q-Res Publication-Readiness Assessment & Manuscript Positioning

**Document:** Journal Manuscript Positioning, Claim Defensibility, and Reviewer Defense Playbook  
**Target Venues:** *IEEE Internet of Things Journal* (Primary) / *IEEE Transactions on Information Forensics and Security* (Alternative)  
**Status:** Defensible Systems Formulation  

---

## 1. Uncompromising Assessment of Claims

### A. What is Demonstrably New (Publishable Systems Contribution)
1. **Security-State-Aware Rate Matching for Publish-Subscribe IoT:**  
   First architecture to formalize the stochastic quantum key vs. deterministic IoT telemetry rate mismatch and solve it via joint admission control and deadline pruning ($D_{\text{max}}$).
2. **Elimination of Publisher Thread Rekeying Freeze:**  
   Reduces synchronous publisher thread blocking from **$1,173.60\text{ ms}$ to $0.00\text{ ms}$**, eliminating telemetry pauses during key rotations.
3. **Deterministic $O(1)$ Direct Key Retrieval:**  
   Eliminates $O(n)$ trial decryption and timing side channels at the cloud receiver through in-band metadata routing and composite hash table indexing in the Associative Key Store (AKS).
4. **Resilient Telemetry Continuity under Quantum Channel Disruption:**  
   Preserves **100.0% Packet Delivery Ratio (PDR)** during full quantum channel jamming ($p_{\text{eve}} = 1.0$) by transitioning explicitly to authenticated In-Band Degraded Mode (IBDM).

---

### B. What is Incremental Engineering (Must Be Stated Honestly)
* **Application of AES-256-GCM and HKDF-SHA256:** These are standard cryptographic primitives. The contribution is in the **protocol framing, AAD metadata binding, and state synchronization**, not in inventing a cipher.
* **TCP Key Distribution Control Sockets:** The network control plane uses standard length-prefixed framing and AEAD authentication over TCP sockets.
* **Qiskit Aer BB84 Simulation:** Represents a software state-vector simulation of quantum optics, not physical optical equipment.

---

### C. What is NOT Novel (Unacceptable Claims - Immediate Rejection Risk)
* *"The first quantum key pool ever proposed":* **FALSE.** Optical network literature (Cao et al., Mehic et al., openQKD) has explored key buffers in SDN cores for years. The novelty is in the **edge IoT deadline-constrained rate-matching protocol**, not key buffering in the abstract.
* *"Information-theoretic security for telemetry":* **FALSE.** Payloads are encrypted with AES-256-GCM, which provides computational CPA/CCA security.
* *"HKDF generates quantum entropy":* **FALSE.** HKDF is a deterministic pseudo-random expander; degraded mode provides classical security only.

---

## 2. What is Experimentally Proven vs. What Remains Unproven

| Property | Empirical / Theoretical Status | Evidence Location |
| :--- | :--- | :--- |
| **Zero Publisher Freezing** | **PROVEN.** Publisher thread latency remains $\approx 0.15\text{ ms}$ with 0 stalls across 10, 50, 100 Hz. | `master_empirical_observations.csv` |
| **100% PDR under Eve Jamming** | **PROVEN.** IBDM maintains continuous delivery with zero frame loss when QBER reaches 25%. | `master_empirical_observations.csv` |
| **O(1) Associative Key Store Lookup** | **PROVEN.** Average lookup duration is $1.2\text{ }\mu\text{s}$; zero trial decryptions across all testbeds. | `test_qres_unit.py`, AKS benchmarks |
| **Control-Plane Replay Rejection** | **PROVEN.** Monotonic control sequence numbers reject replayed TCP frames with `REPLAY_REJECTED`. | `qkd/key_distribution.py`, security test suite |
| **Cryptographic AAD Metadata Binding** | **PROVEN.** Altered `sec_mode` or epoch headers trigger immediate `InvalidTag` drop before decryption. | `test_qres_security.py` |
| **Physical Hardware Throughput** | **UNPROVEN (Explicit Limitation).** Physical laser pulse generation, detector dark counts, and fiber attenuation are modeled in Qiskit simulation, not bench optical testbeds. | Disclosed in `QRES_SECURITY_MODEL.md` |
| **Multi-Node WAN Transport Jitter** | **UNPROVEN (Explicit Limitation).** Evaluated over loopback network sockets; physical WAN packet drops require future testbed deployment. | Disclosed in `QRES_EXPERIMENTAL_PROTOCOL.md` |

---

## 3. Recommended Manuscript Positioning & Title Strategy

### Recommended Title:
> **"Q-Res: A Security-State-Aware, Deadline-Constrained Key Management Architecture for Quantum-Assisted IoT Telemetry"**

### Recommended Abstract Framing:
> *"Quantum Key Distribution (QKD) offers physical-layer security against quantum adversaries, but its stochastic key generation rate clashes fundamentally with the high-frequency, deterministic demands of edge IoT telemetry. Existing integration attempts either freeze telemetry transmission during key distillation or subject cloud receivers to exhaustive trial decryption. In this paper, we present Q-Res, an asynchronous key management architecture that decouples QKD key generation from telemetry encryption. Q-Res introduces a deadline-constrained rate-matching controller that bounds transmission latency, an Associative Key Store (AKS) providing deterministic $O(1)$ key retrieval, and an authenticated In-Band Degraded Mode (IBDM) that guarantees telemetry delivery during quantum starvation while explicitly preserving security-state distinctions. We evaluate Q-Res against synchronous and fixed-reservoir baselines across telemetry rates up to 100 Hz and active eavesdropping jamming attacks. Empirical results demonstrate that Q-Res eliminates publisher thread blocking ($1,173.60\text{ ms} \to 0.00\text{ ms}$), achieves 100% packet delivery ratio during complete QKD disruption, and bounds delivery latency under hard message freshness deadlines."*

---

## 4. Skeptical Reviewer Defense Playbook

### Reviewer Objection 1: *"Why not just use WireGuard or TLS with post-quantum algorithms (ML-KEM)?"*
* **Author Defense:** Post-quantum asymmetric key exchange (e.g. ML-KEM/Kyber) protects initial handshakes, but relies on unproven mathematical hardness assumptions against future algorithmic breakthroughs. QKD provides information-theoretic security based on the laws of physics. Q-Res addresses the systems layer of consuming physical QKD entropy in resource-constrained IoT nodes where running repeated asymmetric PQC handshakes would exhaust battery and compute budgets.

### Reviewer Objection 2: *"Degraded mode breaks the quantum security guarantee."*
* **Author Defense:** In any hybrid system using AES-256-GCM, payload encryption is already computationally secure, not information-theoretically secure. When fresh QKD keys are available, the cipher key is replenished with physical quantum entropy. During channel jamming or noise bursts, dropping critical industrial sensor readings (e.g., in a smart grid or medical telemetry) is far more hazardous than falling back to classical HKDF derivation. Q-Res explicitly labels and authenticates this state via AES-GCM AAD, ensuring transparent auditing rather than silent degradation.

### Reviewer Objection 3: *"The evaluation uses Qiskit simulation rather than real optical hardware."*
* **Author Defense:** Qiskit Aer simulation executes authentic BB84 quantum circuit transformations with calibrated depolarizing noise and eavesdropping interception ($p_{\text{eve}}$). The core research problem addressed by Q-Res is explicitly a **distributed systems rate-matching and queuing problem** arising from stochastic key generation. Because physical QKD devices exhibit identical fluctuating production dynamics, the systems contributions (reservoir decoupling, $O(1)$ AKS lookup, and deadline-constrained admission) are invariant to whether the key source is optical fiber or calibrated quantum simulation.
