# FINAL PRESENTATION SLIDE DECK & DEFENSE TRANSCRIPT

**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Candidate Name:** Rohan Bhutani (B.Tech Computer Science & Engineering)  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Supervisor:** Dr. Bhasker Pant, Professor & Dean (Research)  
**Academic Year:** 2026–2027  
**Project Identifier:** `MP2026CSE205`  
**Repository:** `ROHAN-BHUTANI/HYBRID-QKD-BB84-AES256-GCM-MQTT-IOT-PIPELINE`  
**Branch:** `verification/publication-readiness`  

---

## Slide 1: Title and Academic Context
* **Slide Header:** Hybrid BB84 QKD + AES-256-GCM + MQTT IoT Pipeline
* **Sub-Header:** Post-Quantum Secure Telemetry Streaming with Autonomous Key Renegotiation
* **Presenter:** Rohan Bhutani (Department of Computer Science & Engineering)
* **Supervisor:** Dr. Bhasker Pant, Professor & Dean (Research)
* **Institution:** Graphic Era (Deemed to be University), Dehradun, India
* **Speaker Notes:**
  > "Respected members of the examination committee and my project supervisor, Dr. Bhasker Pant. I am Rohan Bhutani, and today I present our B.Tech major project: *Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT*. This work tackles the urgent vulnerability of cloud-connected IoT infrastructure in the upcoming post-quantum era."

---

## Slide 2: Context & Problem Statement
* **Key Challenges:**
  1. **The Quantum Threat to IoT:** Shor's algorithm renders public-key cryptography (RSA, ECC, ECDH) obsolete, jeopardizing key exchange in smart grids, industrial SCADA, and healthcare IoT.
  2. **Harvest-Now-Decrypt-Later (HNDL):** Adversaries are currently intercepting and archiving encrypted telemetry streams to decrypt them retroactively once cryptanalytically relevant quantum computers emerge.
  3. **IoT Resource Constraints:** Pure quantum optics hardware cannot fit on edge microcontrollers; classical session key renegotiation causes buffer stalls, latency spikes, and packet loss in active streaming.
* **Research Question:** How can we construct a hybrid quantum-classical pipeline that guarantees information-theoretic key privacy, bounded forward secrecy, authenticated telemetry encryption, and zero stream interruption over standard MQTT infrastructure?
* **Speaker Notes:**
  > "Billions of IoT devices transmit mission-critical telemetry using classical TLS based on RSA or Elliptic Curve Diffie-Hellman. If an adversary stores this traffic today, they will decrypt it tomorrow. Our project addresses this challenge by combining BB84 Quantum Key Distribution with symmetric AES-256-GCM over production Eclipse Mosquitto MQTT brokers."

---

## Slide 3: Proposed System Architecture
* **Four-Tier Hybrid Architecture:**
  1. **Quantum Layer:** IBM Qiskit Aer quantum simulator running the BB84 4-state protocol across rectilinear ($+$) and diagonal ($\times$) bases.
  2. **Classical Post-Processing:** Public basis sifting, bit-error estimation, multi-pass Cascade error correction, and 2-Universal Toeplitz hash privacy amplification bounded by the Leftover Hash Lemma.
  3. **Cryptographic Engine:** AES-256-GCM providing confidentiality and integrity with deterministic 96-bit nonces and 128-bit GMAC tags.
  4. **Transport & In-Band Rekeying:** Native Eclipse Mosquitto MQTT broker (TCP port 1883, TLS port 8883) with autonomous rekeying every $M=3$ frames without stream interruption.
* **Speaker Notes:**
  > "The architecture cleanly separates quantum key derivation from classical transport. Sifted and privacy-amplified keys are supplied to an autonomous key store. Edge sensors encrypt telemetry using AES-256-GCM and publish to Mosquitto, while an in-band rekeying controller rotates keys autonomously before nonce degradation occurs."

---

## Slide 4: Quantum Layer: BB84 Protocol Execution
* **Protocol Steps:**
  - Alice prepares $N$ qubits randomly in states $\{|0\rangle, |1\rangle\}$ (rectilinear) or $\{|+\rangle, |-\rangle\}$ (diagonal).
  - Bob independently measures in randomly selected bases.
  - Sifting discards incompatible measurement bases, yielding raw key length $L \approx N/2$.
  - Quantum Bit Error Rate (QBER) estimation compares a sacrificial sample $k_\text{sample}$.
* **Abort Policy:**
  $$\text{QBER} = \frac{\sum_{i=1}^k (a_i \oplus b_i)}{k} > 11.0\% \implies \text{ABORT}$$
  Any eavesdropping attempt (Eve intercept-resend) introducing error above the theoretical threshold causes immediate protocol termination.
* **Speaker Notes:**
  > "In the quantum layer, Alice and Bob exchange qubits simulated via Qiskit Aer. Sifting retains matching bases with ~50% yield. If Eve intercepts qubits, she unavoidably introduces quantum disturbance. If the measured QBER exceeds 11%, the channel immediately aborts key generation."

---

## Slide 5: Classical Post-Processing & Privacy Amplification
* **Cascade Error Correction:**
  - Multi-pass iterative parity checking partitions blocks and uses binary search to correct transmission errors.
  - Parity bits disclosed across the public channel are tracked: $L_\text{leaked} = \sum \text{parity bits}$.
* **Leftover Hash Lemma Bound:**
  - Sifted key $K_\text{reconciled}$ contains min-entropy $H_\infty(K) \ge L_\text{reconciled} - L_\text{leaked}$.
  - To extract a target length $\ell = 256$ bits with security parameter $\epsilon_s = 2^{-32}$:
    $$\ell \le H_\infty(K) - 2 \log_2(1/\epsilon_s) = H_\infty(K) - 64$$
* **2-Universal Toeplitz Hashing:**
  - A random Toeplitz matrix $T \in \{0, 1\}^{\ell \times |K|}$ compresses the reconciled key into an exact 256-bit symmetric key, purging Eve's partial information.
* **Speaker Notes:**
  > "Error correction inevitably leaks parity bits to the public classical channel. We explicitly account for this leakage using the Leftover Hash Lemma. By subtracting the leaked bits and a 64-bit security margin, our 2-Universal Toeplitz hash guarantees an adversary's distinguishing advantage is bounded below 2^-32."

---

## Slide 6: Cryptographic Engine: AES-256-GCM
* **Authenticated Encryption with Associated Data (AEAD):**
  - Cipher: AES-256 in Galois/Counter Mode (GCM).
  - Nonce Construction: 96-bit deterministic counter (32-bit device ID + 64-bit monotonic sequence counter) guaranteeing zero nonce reuse under key $K_i$.
  - Associated Data (AAD): Frame sequence number, timestamp, device identifier, and active `key_id`.
  - Authentication Tag: 128-bit GMAC tag providing verifiable cryptographic integrity.
* **Microsecond Execution Performance:**
  - Steady-state encryption latency: $3.7\,\mu\text{s}$ ($0.0037\,\text{ms}$).
  - Cryptographic throughput: $122.9\,\text{MB/s}$ across variable payload sizes.
* **Speaker Notes:**
  > "For symmetric payload protection, we implement AES-256-GCM using Cryptography OpenSSL bindings. Each frame incorporates a 96-bit deterministic nonce and binds packet metadata into the GMAC authentication tag. Steady-state encryption completes in just 3.7 microseconds, easily exceeding IoT edge requirements."

---

## Slide 7: Transport Layer: Production Eclipse Mosquitto MQTT
* **Real Broker Integration:**
  - Native Windows executable: `mosquitto.exe` (v2.0.18).
  - Authentication: Encrypted password hashes via `mosquitto_passwd.exe` (`pbkdf2-sha512`).
  - Network Interfaces:
    - Plaintext TCP: `127.0.0.1:1883` (username/password authenticated).
    - Encrypted TLS: `127.0.0.1:8883` (TLS v1.3 with mutual certificate verification).
  - Transport Quality: MQTT QoS 1 guaranteeing delivery confirmation via `PUBACK`.
  - Strict Segregation: Zero fallback to simulation when running in real-broker mode.
* **Speaker Notes:**
  > "Rather than relying on simulated queues, our pipeline runs against a real Eclipse Mosquitto broker daemon. Both unencrypted TCP and TLS v1.3 endpoints are secured by credential-based access control and validated with QoS 1 acknowledgment handshakes."

---

## Slide 8: Autonomous Rekeying Mechanism
* **State Machine & Operational Flow:**
  - Key Lifetime Parameter: $M = 3$ frames per 256-bit quantum key.
  - Key Exhaustion Trigger: When frame counter $c \ge M$, the autonomous rekey engine triggers in the background.
  - In-Band Key Identification: The new `key_id` is embedded in the frame header; the receiver checks its synchronized quantum key store.
  - Seamless Streaming: 8 consecutive telemetry frames achieve 100% delivery with 3 distinct keys ($K_1, K_2, K_3$) rotated at frames 1, 4, and 7.
* **Zero Telemetry Disruption:**
  - Rekey overhead: only $0.40\,\text{ms}$ total (a $0.17\%$ impact on overall frame latency).
  - Zero packet drops, zero buffer overflows.
* **Speaker Notes:**
  > "Our autonomous rekeying engine is a major contribution. It rotates keys after every 3 frames without stopping the telemetry stream. The new key identifier travels in-band with the packet header, allowing the cloud receiver to switch keys atomically. Across our 8-message test, frame delivery was 100% with negligible 0.40 ms overhead."

---

## Slide 9: Experimental Evaluation & Methodology
* **Rigorous Closed-Loop Empirical Framework:**
  - Total Raw Experimental Files: 8 CSV datasets in `experiments/raw_results/`.
  - Total Physical Execution Trials: **724 unique trials**.
  - Total Discrete Evaluation Vectors: **824 vectors** (including multi-vector tamper testing).
  - Statistical Validation: Mean ($\mu$), sample standard deviation ($\sigma$), 95% Confidence Intervals, and median metrics.
* **Evaluated Dimensions:**
  - QKD qubit scaling ($N \in [256, 4096]$)
  - Eavesdropping intercept density ($P_\text{Eve} \in [0.0, 1.0]$)
  - Channel depolarizing noise ($\lambda \in [0.0, 0.20]$)
  - AES-GCM throughput ($32\,\text{B}$ to $64\,\text{KB}$)
  - Multi-vector tamper detection (150 evaluations)
  - Transport latency (Simulated Queue vs Native TCP vs TLS)
  - Rekeying streaming overhead and frame dynamics
* **Speaker Notes:**
  > "We evaluated the complete pipeline across 8 empirical benchmarks comprising 724 unique physical executions and 824 discrete attack vectors. Every measurement was logged to raw CSV files, statistically reconciled, and plotted into publication-grade figures."

---

## Slide 10: Empirical Results: QKD Scaling & Error Correction
* **Key Yield vs. Initial Qubit Block Size:**
  - $N=256 \implies 70.4$ sifted bits (insufficient for 256-bit key).
  - $N=512 \implies 172.6$ sifted bits.
  - $N=1024 \implies 385.8$ sifted bits (passes in ideal noise-free conditions).
  - $N=1536 \implies 572.6$ sifted bits (**Mandatory Operational Baseline**).
  - $N=4096 \implies 1587.2$ sifted bits ($38.75\%$ yield).
* **The $N=1024$ vs. $N=1536$ Analysis:**
  - Under $\lambda = 0.05$ noise, Cascade reconciliation leaks $182.2\text{ bits}$.
  - $385.8 - 182.2 - 64\text{ (LHL security)} = 139.6\text{ bits} < 256\text{ bits} \implies \text{FAILS}$.
  - $N=1536$ provides $572.6$ bits, absorbing up to $296.3$ bits of leakage at $\lambda = 0.08$ while still yielding $\ge 256$ secure bits.
* **Speaker Notes:**
  > "A crucial finding was our reconciliation of qubit block size. While N=1024 works in ideal simulation, it fails under 5% channel noise once Cascade leakage and Leftover Hash Lemma bounds are subtracted. We proved that N=1536 is the minimum required baseline for robust post-quantum key derivation."

---

## Slide 11: Empirical Results: Adversary Detection & Noise Tolerance
* **Adversary Interception (EXP-2, 90 trials):**
  - Eve intercept probability $P_\text{Eve}$ scaled from $0.1$ to $1.0$.
  - At $P_\text{Eve} \ge 0.50$, QBER exceeds $12.3\%$, safely triggering protocol abort.
  - At $P_\text{Eve} = 1.00$ (full interception), QBER reaches $25.04 \pm 2.87\%$, triggering **100% protocol aborts**.
* **Channel Depolarizing Noise (EXP-3, 72 trials):**
  - Noise rate $\lambda \in [0.0, 0.20]$.
  - Abort threshold triggered reliably at $\lambda \ge 0.12$ ($\text{QBER} = 12.18 \pm 1.63\%$).
  - Cascade reconciliation successfully corrects errors up to $\lambda = 0.08$ with zero uncorrected bit discrepancies.
* **Speaker Notes:**
  > "Evaluating Eve's interception confirmed theoretical BB84 limits: intercepting all qubits yields a 25% error rate, triggering 100% protocol aborts. Furthermore, the system cleanly tolerates realistic optical depolarizing noise up to 8% before aborting at 12%."

---

## Slide 12: Empirical Results: Cryptographic Latency & Cold Start
* **Throughput Across Payload Sizes (EXP-4, 350 trials):**
  - $32\,\text{B}$ payload: steady-state encryption $0.0037\,\text{ms}$ ($3.7\,\mu\text{s}$).
  - $1\,\text{KB}$ payload: $0.0112\,\text{ms}$ ($11.2\,\mu\text{s}$).
  - $64\,\text{KB}$ payload: $0.521\,\text{ms}$ ($122.9\,\text{MB/s}$ throughput).
* **Cold-Start Outlier Analysis:**
  - On trial 1 of the 32B benchmark, latency registered at $14.665\,\text{ms}$ due to Python importing OpenSSL C-bindings and initializing cryptolib symbols.
  - Across steady state (trials 2–50), latency dropped to $3.7\,\mu\text{s}$ ($\sigma = 0.0002\,\text{ms}$).
  - Full transparency: aggregate mean is $0.298\,\text{ms}$, but operational edge latency is $3.7\,\mu\text{s}$.
* **Speaker Notes:**
  > "Our cryptographic benchmark revealed a textbook cold-start phenomenon: initial OpenSSL dynamic loading takes 14.6 ms, after which encryption executes in 3.7 microseconds. Steady-state encryption throughput reaches 123 megabytes per second, imposing negligible load on IoT devices."

---

## Slide 13: Empirical Results: Tamper Detection & Integrity
* **Multi-Vector Tamper Testing (EXP-5, 50 trials, 150 evaluations):**
  - Three distinct adversarial tampering vectors evaluated per frame:
    1. **1-bit ciphertext corruption:** Flips bit 0 of the encrypted payload.
    2. **1-byte nonce perturbation:** Modifies the deterministic initialization vector.
    3. **1-byte GMAC tag alteration:** Corrupts the 128-bit authentication tag.
* **Empirical Integrity Rate:**
  - Ciphertext bit-flip detection: **50/50 (100.0%)**
  - Nonce perturbation detection: **50/50 (100.0%)**
  - Authentication tag corruption: **50/50 (100.0%)**
  - **Overall Detection Rate: 150/150 (100.0%) with 0 false negatives.**
* **Speaker Notes:**
  > "In EXP-5, we subjected encrypted packets to three distinct tampering vectors: single-bit ciphertext flips, nonce tampering, and tag corruption. Across 150 discrete attack vectors, AES-GCM detected and rejected every single tampered frame with 100% accuracy and zero false negatives."

---

## Slide 14: Empirical Results: Transport Latency & Rekeying Overhead
* **Transport Delivery Latency (EXP-6, 75 trials):**
  - In-Memory Simulated Queue: $106.7 \pm 31.8\,\text{ms}$ (due to thread polling sleep).
  - Native Mosquitto TCP: $0.997 \pm 0.612\,\text{ms}$ (median $0.591\,\text{ms}$).
  - Native Mosquitto TLS: $1.417 \pm 0.814\,\text{ms}$ (median $0.925\,\text{ms}$).
  - **Real Mosquitto transport is over $75\times$ faster than simulated queueing.**
* **Autonomous Rekeying Dynamics (EXP-8, 8 frames):**
  - Normal Frame Latency (No Rekey): $238.2\,\text{ms}$ (dominated by Qiskit Aer simulation).
  - Rekey Frame Latency (Frames 1, 4, 7): $238.6\,\text{ms}$.
  - Rekey Negotiation Overhead: $\Delta = 0.40\,\text{ms}$ ($0.17\%$ impact).
* **Speaker Notes:**
  > "Network latency over native Mosquitto TCP averaged under 1 millisecond, and TLS averaged 1.4 milliseconds. Crucially, autonomous rekeying introduced an overhead of only 0.40 milliseconds—demonstrating that quantum-derived key renewal can operate seamlessly in high-frequency IoT streaming."

---

## Slide 15: Comparative Literature Analysis & Novelty
* **Systematic Literature Review:**
  - Evaluated against 8 peer-reviewed publications (Alshowkan 2022, Kaganurmath 2023, Sun 2023, Razzaq 2021, Farooq 2024, Perez-Pena 2024, Soni & Sharma 2025).
* **Defensible Academic Novelty:**
  1. **Autonomous In-Band Rekeying:** Prior works either pause telemetry, use pre-shared static keys, or rely on synthetic timers. Our pipeline autonomously rekeys at frame boundaries ($M=3$) via in-band headers with zero packet loss.
  2. **Formal Extraction Bounds:** Rather than claiming heuristic randomness, we enforce Leftover Hash Lemma bounds ($\epsilon_s = 2^{-32}$) with 2-Universal Toeplitz hashing.
  3. **Production Mosquitto Integration:** Unlike purely theoretical or mocked simulations, our pipeline runs against real Mosquitto TCP/TLS brokers with QoS 1 verification.
* **Speaker Notes:**
  > "When compared against the state of the art in IEEE and ACM literature, our pipeline fills a critical gap. Most works either test physical QKD with static keys, or simulate protocols without real broker transport. We provide the first end-to-end integration combining autonomous in-band rekeying, Leftover Hash Lemma bounds, and production Mosquitto MQTT."

---

## Slide 16: Scientific Rigor & Disclaimed Claims
* **What We Establish Scientifically:**
  - Validated BB84 protocol logic, basis sifting, QBER estimation, and Cascade reconciliation.
  - Leftover Hash Lemma engineering extraction bounds.
  - Microsecond AES-GCM AEAD encryption and 100% tamper detection.
  - Sub-millisecond Mosquitto broker transport and autonomous rekeying continuity.
* **Explicit Disclaimers (Academic Honesty):**
  - **Simulation vs Hardware:** Executed on Qiskit Aer, not physical optical benches or single-photon avalanche diodes.
  - **Information-Theoretic Security:** Applies to the theoretical BB84 mathematical protocol; in software simulation, keys are derived from pseudo-random seeds.
  - **Bounded Forward Secrecy:** Scoped to $M=3$ frames per key generation.
* **Speaker Notes:**
  > "We uphold absolute academic honesty. We clearly distinguish between our software simulation on Qiskit Aer and physical fiber optics. We explicitly state our engineering bounds, and we do not claim physical quantum entropy or unproven composable security."

---

## Slide 17: Live Demonstration & Web Dashboard
* **System Demonstration:**
  - Command: `python run_pipeline.py --real-broker --rekey`
  - Output: 8 telemetry frames published and acknowledged over Mosquitto.
  - Autonomous Rekey Events: Frame 1 (`key_id_1`), Frame 4 (`key_id_2`), Frame 7 (`key_id_3`).
  - Web Dashboard: Flask UI displaying live QBER gauges, key generation logs, and encryption metrics.
* **Speaker Notes:**
  > "The live demonstration validates our end-to-end pipeline. Running `run_pipeline.py` with real broker mode active initiates Mosquitto connections, encrypts sensor telemetry, transmits over TCP/TLS, and executes autonomous rekeying exactly at frames 1, 4, and 7 without dropping a single packet."

---

## Slide 18: Conclusion & Future Work
* **Summary of Achievements:**
  - Fully implemented and verified hybrid QKD + AES-256-GCM + MQTT pipeline.
  - 59/59 passing regression tests with zero skips or failures.
  - Reconciled empirical dataset across 724 unique executions and 824 discrete vectors.
  - IEEE-style research paper, literature matrix, and traceability packages finalized.
* **Future Work:**
  - Integration with physical QKD testbeds (e.g., ID Quantique or open QKD nodes).
  - Hybridization with NIST Post-Quantum Cryptography standards (ML-KEM / Kyber).
  - Microcontroller firmware implementation (ESP32 / ARM Cortex-M) with hardware crypto accelerators.
* **Speaker Notes:**
  > "In conclusion, this project demonstrates that quantum key distribution and authenticated symmetric encryption can be seamlessly unified into real-world IoT messaging. Future extensions will explore hardware deployment on microcontrollers and hybrid KEM architectures. Thank you, and I look forward to your questions."

---

## Slide 19: References & Q&A
* **Selected References:**
  1. C. H. Bennett and G. Brassard, "Quantum cryptography: Public key distribution and coin tossing," *Theoretical Computer Science*, 2014.
  2. M. Alshowkan et al., "Authentication of quantum key distribution using AES-128 and MQTT for IoT," *Scientific Reports*, 2022.
  3. M. Tomamichel et al., "Leftover hashing against quantum side information," *IEEE Transactions on Information Theory*, 2011.
  4. G. Brassard and L. Salvail, "Secret-key reconciliation by public discussion," *EUROCRYPT*, 1993.
* **Open Discussion:**
  - Questions and Committee Review.
