# NOVELTY RISK REGISTER & REVIEWER DEFENSE MATRIX
## Systematic Academic Risk Mitigation and Peer-Review Defense Strategies

**Document ID:** NRR-MP2026CSE205-REV1  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Senior Peer-Review Auditor & Applied Cryptographic Reviewer  
**Date:** November 22, 2026  

---

## 1. Purpose and Risk Management Framework

Submitting applied quantum cryptography research to competitive peer-reviewed journals (e.g., *IEEE Access*, *Elsevier Computer Networks*, *MDPI Sensors*) exposes authors to rigorous scrutiny from two distinct communities: **theoretical quantum physicists** (who demand rigorous proof of security) and **network systems engineers** (who demand practical performance, scalability, and code reproducibility).

This register identifies the **ten most probable peer-reviewer objections**, assesses their potential severity, and provides concrete, evidence-backed rebuttal strategies grounded directly in the verified codebase and empirical datasets.

```
+----------------------------------------------------------------------------------------------------+
|                                    REVIEWER RISK SUMMARY MATRIX                                    |
+----+-----------------------------------------------+----------+------------------------------------+
| ID | Anticipated Reviewer Objection                | Severity | Primary Defense Strategy           |
+----+-----------------------------------------------+----------+------------------------------------+
| R1 | "Combination of QKD+AES+MQTT is not novel"    | CRITICAL | Re-frame novelty on M=3 state mach.|
| R2 | "Pure Qiskit simulation; no optical hardware" | MAJOR    | Position as applied software arch. |
| R3 | "Classical authenticated channel assumed"     | MODERATE | Explicitly scope classical limits  |
| R4 | "Rekeying every M=3 introduces high overhead" | MAJOR    | Present latency data & burst model |
| R5 | "Broker can inspect metadata / traffic"       | MODERATE | Disclaim broker traffic analysis   |
| R6 | "Security parameter eps_s=2^-32 is too loose" | MODERATE | Justify finite-sample IoT trade-off|
| R7 | "Cascade requires excessive round-trips"      | MODERATE | Acknowledge LDPC; defend Cascade   |
| R8 | "Tested on x86-64 host, not physical MCU"     | MAJOR    | Cite socket realism; future work   |
| R9 | "Grover's algorithm halves AES-256 security"  | MINOR    | Show 128-bit post-quantum margin   |
| R10| "Qiskit does not model physical dark counts"  | MINOR    | Clarify depolarizing channel model |
+----+-----------------------------------------------+----------+------------------------------------+
```

---

## 2. Exhaustive Risk Register and Defensive Rebuttal Protocols

### Risk R1: "The combination of QKD, symmetric encryption, and MQTT is already well-known; this paper is purely incremental."
* **Severity:** **CRITICAL** (Potential Desk Rejection if mismanaged)
* **Anticipated Reviewer Critique:**  
  *"The authors combine BB84, AES-GCM, and MQTT. This architecture has already been published in multiple papers (e.g., Alshowkan et al. 2022, Farooq et al. 2024, Razzaq et al. 2021). Merely implementing existing algorithms in a pipeline lacks the necessary novelty for a peer-reviewed journal."*
* **Root Vulnerability:** Broad, promotional statements claiming that "integrating QKD with IoT" is the novelty.
* **Concrete Defensive Rebuttal:**  
  1. **Concede Upfront:** Explicitly cite Alshowkan et al. (2022) and Farooq et al. (2024) in the Introduction and Literature Review, stating clearly that the high-level combination is established.
  2. **Differentiate Technical Architecture:** Pivot the novelty to the specific unsolved problem: **stream continuity during key rotation**. Show that prior art either uses static keys (Razzaq 2021), manual session pauses (Farooq 2024), or coarse timers that stall sensor data (Rao 2026, Perez-Pena 2024).
  3. **Provide Empirical Proof:** Cite `repeatable_rekey_benchmarks.csv` and `experiments/raw_results/exp7_rekeying_overhead.csv`. Our autonomous invocation-bounded state machine ($M=3$) achieves **100% telemetry delivery** (0 packet drops across 40 evaluation frames) with in-band `Key_ID` switching over native Mosquitto sockets.

---

### Risk R2: "The quantum layer is entirely simulated in software; there is no real quantum hardware or physical optical fiber demonstration."
* **Severity:** **MAJOR**
* **Anticipated Reviewer Critique:**  
  *"The entire QKD protocol is executed using Qiskit Aer statevectors on a classical CPU. Without a physical single-photon source, optical fiber attenuation, and avalanche photodiode detectors, this work cannot claim to validate real-world QKD."*
* **Root Vulnerability:** Misrepresenting the work as an experimental physics demonstration.
* **Concrete Defensive Rebuttal:**  
  1. **Positioning:** Frame the paper strictly as an **applied systems and network protocol contribution**, targeting computer science / networking journals rather than physical optics journals.
  2. **Realism of Upper Layers:** Emphasize that while the quantum layer is simulated, the **entire transport layer is 100% physical and native**: real Eclipse Mosquitto v2.0.18 daemon, real OS TCP sockets (port 1883), real TLS v1.3 handshakes (port 8883), and real Paho MQTT 2.x protocol framing.
  3. **Role of Simulation:** Note that simulating the quantum layer allows systematic, repeatable parameter sweeps across noise rates ($\lambda \in [0.00, 0.15]$) and eavesdropping intensities ($p_e \in [0.0, 1.0]$) that are physically difficult to inject deterministically on optical benches.

---

### Risk R3: "The Leftover Hash Lemma derivation assumes an uncompromised classical authenticated channel; in practice, Eve can forge basis sifting."
* **Severity:** **MODERATE**
* **Anticipated Reviewer Critique:**  
  *"QKD post-processing requires an authenticated classical channel to prevent Man-in-the-Middle (MITM) attacks during basis sifting and Cascade error reconciliation. The authors do not describe their classical authentication mechanism or its key consumption."*
* **Root Vulnerability:** Silently assuming classical authentication without stating cryptographic assumptions.
* **Concrete Defensive Rebuttal:**  
  1. **Standard QKD Assumption:** State explicitly in Section III that, in accordance with standard QKD literature (e.g., Lo, Curty, & Tamaki, *Nature Photonics*, 2014), we assume the existence of an initial pre-shared authentication key for Wegman-Carter polynomial hashing on the classical channel.
  2. **Negligible Key Consumption:** Clarify that Wegman-Carter authentication consumes only logarithmic key bits ($\mathcal{O}(\log_2 m)$), which is readily replenished from the generated QKD key pool.

---

### Risk R4: "Rekeying every $M=3$ messages introduces unacceptable computational latency for real-time IoT sensors."
* **Severity:** **MAJOR**
* **Anticipated Reviewer Critique:**  
  *"Executing a full BB84 simulation, 4-pass Cascade reconciliation, and Toeplitz matrix multiplication every 3 messages introduces severe computational latency, making it impractical for high-frequency sensor streams."*
* **Root Vulnerability:** Readers assuming that the sensor generates the QKD key synchronously on the main thread for every message.
* **Concrete Defensive Rebuttal:**  
  1. **Benchmark Evidence:** Cite Table 6 and `experiments/raw_results/exp7_rekeying_overhead.csv`. The mean steady-state encryption latency is $0.052\text{ ms}$, while the background key generation and post-processing takes $14.1\text{ ms}$.
  2. **Asynchronous Architecture:** Clarify that in production architectures, QKD key negotiation occurs in an **asynchronous worker thread** into an ephemeral key buffer. The main telemetry transmission thread experiences zero blocking, simply fetching the next pre-computed key from memory when the invocation counter reaches $M=3$.
  3. **Tunable Parameter:** Explicitly note that $M=3$ was selected as an aggressive benchmark parameter to stress-test rapid key rotation under test conditions; in production sensor deployments, $M$ can be configured to $M = 100\text{ or }1000$ depending on threat requirements.

---

### Risk R5: "The MQTT broker is assumed trusted; an untrusted broker can eavesdrop on traffic metadata or drop packets."
* **Severity:** **MODERATE**
* **Anticipated Reviewer Critique:**  
  *"The authors claim secure cloud communication, but MQTT brokers have full visibility into message topics and packet headers. The broker can perform traffic analysis or maliciously drop messages."*
* **Root Vulnerability:** Conflating payload security with channel-wide anonymity.
* **Concrete Defensive Rebuttal:**  
  1. **End-to-End Threat Model:** Explicitly state the threat model (Section II): the broker is considered **honest-but-curious** or completely untrusted regarding payload data.
  2. **Cryptographic Proof:** AES-256-GCM encrypts the entire JSON sensor payload end-to-end between publisher and subscriber. The broker observes only ciphertext, nonce, and GMAC tag. Even if the broker is compromised, payload confidentiality and authenticity remain intact.
  3. **Traffic Analysis Limitation:** Concede in the Limitations section that topic metadata and message timing are visible to the broker, which is an inherent property of the OASIS MQTT standard.

---

### Risk R6: "The privacy amplification security parameter $\epsilon_s = 2^{-32}$ is too loose compared to theoretical QKD standards ($\epsilon \le 10^{-10}$)."
* **Severity:** **MODERATE**
* **Anticipated Reviewer Critique:**  
  *"Theoretical quantum information theory demands composable security parameters on the order of $\epsilon \le 10^{-10}$. Choosing $\epsilon_s = 2^{-32} \approx 2.3 \times 10^{-10}$ is an engineering shortcut."*
* **Root Vulnerability:** Physicists evaluating the paper against ultra-strict composability benchmarks.
* **Concrete Defensive Rebuttal:**  
  1. **Mathematical Justification:** $\epsilon_s = 2^{-32}$ corresponds to a failure probability of $1 \text{ in } 4.29 \text{ billion}$ key extractions, which exceeds commercial IoT safety margins.
  2. **Finite-Sample Trade-off:** Show that using $\epsilon_s = 10^{-10}$ would require deducting $2 \log_2(10^{10}) \approx 66$ bits instead of 64 bits—a difference of only 2 bits, which is easily absorbed by our $N=1536$ budget (which yields $\approx 312$ extractable bits, leaving a 56-bit surplus above the 256-bit requirement).

---

### Risk R7: "Cascade error reconciliation requires excessive classical communication rounds; modern QKD uses LDPC codes."
* **Severity:** **MODERATE**
* **Anticipated Reviewer Critique:**  
  *"The Cascade protocol is an interactive, multi-round protocol that suffers from high latency over high-RTT networks. Modern QKD architectures utilize Low-Density Parity-Check (LDPC) codes or Polar codes for one-way forward error correction."*
* **Root Vulnerability:** Cascade is an older (1993) algorithm.
* **Concrete Defensive Rebuttal:**  
  1. **Computational Feasibility:** LDPC codes require high-precision Belief Propagation (BP) or Log-Likelihood Ratio (LLR) decoders running thousands of matrix operations, which overwhelm constrained IoT edge gateways.
  2. **Cascade Efficiency at Low Noise:** At realistic channel error rates ($QBER < 3\%$), 4-pass Cascade achieves near-Shannon efficiency with minimal CPU overhead, making it far better suited for lightweight software implementations.
  3. **Parity Tracking:** We acknowledge LDPC as a promising direction for future high-latency satellite-to-IoT links in Section VII.

---

### Risk R8: "The benchmarks were gathered on an x86-64 desktop host rather than physical IoT microcontrollers (e.g., ESP32 or ARM Cortex)."
* **Severity:** **MAJOR**
* **Anticipated Reviewer Critique:**  
  *"The authors claim an IoT pipeline, but all performance data was collected on an Intel Core i7 host. Real IoT microcontrollers have severe RAM and CPU constraints that would alter these results."*
* **Root Vulnerability:** Disconnect between "IoT" in title and x86-64 testing environment.
* **Concrete Defensive Rebuttal:**  
  1. **Transport Realism:** Emphasize that network socket dynamics, TCP buffering, and broker queuing were measured over live network interfaces.
  2. **Cryptographic Feasibility:** Note that modern IoT edge nodes (Raspberry Pi 4/5, ESP32-S3, STM32MP1) include hardware AES-NI or cryptographic coprocessors capable of executing AES-256-GCM in microseconds.
  3. **Direct Comparison with Rakshit (2025):** Cite Rakshit et al. (arXiv 2025), who ran AES-GCM on ESP32 microcontrollers and demonstrated encryption times under $1.2\text{ ms}$, confirming that our crypto pipeline is well within physical microcontroller operating budgets.

---

### Risk R9: "Claiming 'Quantum-Safe' when using AES-256 is misleading because Grover's algorithm attacks symmetric ciphers."
* **Severity:** **MINOR**
* **Anticipated Reviewer Critique:**  
  *"The authors claim post-quantum resilience, but Grover's algorithm accelerates brute-force key searches on symmetric ciphers."*
* **Root Vulnerability:** Reviewers confusing asymmetric PQC with symmetric key lengths.
* **Concrete Defensive Rebuttal:**  
  1. **Standard NIST Stance:** Cite NIST Post-Quantum Cryptography standards: Grover's algorithm provides a quadratic speedup ($\mathcal{O}(\sqrt{N})$), effectively reducing a cipher's security by half.
  2. **Key Length Margin:** AES-256 possesses a 256-bit key space. Against a quantum adversary executing Grover's search, the effective security is $256 / 2 = 128\text{ bits}$. A 128-bit quantum security level is universally recognized by NIST, NSA CNSA 2.0, and BSI as quantum-secure and computationally intractable.

---

### Risk R10: "IBM Qiskit Aer statevectors do not model physical environmental decoherence, polarization drift, or optical dark counts."
* **Severity:** **MINOR**
* **Anticipated Reviewer Critique:**  
  *"Qiskit Aer simulates idealized quantum statevectors. Physical free-space or optical fiber channels experience phase drift, chromatic dispersion, and dark count noise that cannot be captured by simple gate simulations."*
* **Root Vulnerability:** Conflating simulation with experimental quantum optics.
* **Concrete Defensive Rebuttal:**  
  1. **Depolarizing Error Model:** Clarify that our Qiskit simulation incorporates a **quantum depolarizing channel noise model** ($p_{\text{depol}} \in [0.00, 0.15]$), which mathematically simulates the cumulative effect of optical noise and detector dark counts.
  2. **Empirical Abort Verification:** Cite Experiment 3 and Figure 3: our pipeline demonstrates that whenever noise pushes QBER past the $11\%$ threshold, the post-processing engine aborts, exactly as required by physical QKD theory.
