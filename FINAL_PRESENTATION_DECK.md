# Hybrid BB84 QKD + AES-256-GCM Secure IoT Communication over MQTT
## Final Research Presentation & Technical Defense Deck

**Project Team ID:** MP2026CSE205  
**Institution:** Department of Computer Science & Engineering, Graphic Era Deemed to be University, Dehradun, India  
**System Architecture:** IBM Qiskit Aer BB84 Simulator + Cascade Reconciliation + Toeplitz PA + AES-256-GCM + Eclipse Mosquitto MQTT  

---

<!-- slide -->

# Slide 1: Problem Statement & Motivation

### The Quantum Threat to Constrained IoT Ecosystems
- **Vulnerability of Asymmetric Cryptography:** Shor's algorithm renders classical public-key infrastructure (RSA, ECC, ECDH) obsolete once cryptographically relevant quantum computers (CRQC) emerge.
- **IoT Constraints:** Edge sensor microcontrollers (e.g., ESP32, ARM Cortex-M) have severe RAM, battery, and computing limits, preventing frequent heavy post-quantum lattice calculations (e.g., Kyber, Dilithium).
- **The Eavesdropping Blindspot:** Classical channels cannot detect passive eavesdropping during key exchange.
- **Core Research Objective:** Design, implement, and rigorously verify an end-to-end hybrid architecture that combines:
  1. **Simulated BB84 Quantum Key Distribution** for quantum-state eavesdropping detection.
  2. **NIST SP 800-38D AES-256-GCM** for hardware-accelerated symmetric authenticated encryption.
  3. **Autonomous In-Stream Rekeying** to prevent cryptographic key exhaustion.
  4. **Eclipse Mosquitto MQTT** for lightweight, low-overhead edge telemetry transmission.

> **Scientific Disclosure:** In this work, quantum key negotiation is simulated on **IBM Qiskit Aer**, incorporating simulated single-photon state preparation, public sifting, Cascade reconciliation, and Leftover Hash Lemma Toeplitz universal hashing.

---

<!-- slide -->

# Slide 2: End-to-End System Architecture

```
[ Edge Sensor Node (Alice) ]                          [ Cloud IoT Gateway (Bob) ]
            |                                                      |
            |--- 1. Simulated BB84 Quantum State Exchange -------->|
            |<-- 2. Classical Sifting & Parameter Estimation ----->| (QBER <= 11%)
            |<-- 3. Cascade Parity Reconciliation & Toeplitz PA -->| (Leftover Hash Lemma)
            |                                                      |
    [ Shared 256-bit Key ]                                 [ Shared 256-bit Key ]
            |                                                      |
            |=== 4. AES-256-GCM Telemetry (96b Nonce + 128b Tag) ==>| (Over Real Mosquitto)
            |       QoS 1 PUBACK Confirmation                      | Anti-Replay Sliding Window
            |                                                      | SQLite Cloud DB
            |                                                      |
   (Invocation Counter >= 3)                                       |
            |--- 5. Synchronous BB84 Renegotiation --------------->| (Inbound Rollover Window)
            |=== 6. Resumes Streaming with Fresh 256-bit Key ======>| (Zero Packet Loss)
```

### Key Modules:
- **Module A (Quantum Simulation):** BB84 simulator with rectilinear ($+$) and diagonal ($\times$) bases, Eve intercept-resend modeling, and noise injection.
- **Module B (Edge IoT Client):** Generates BME280 telemetry, tracks monotonic sequences, enforces invocation limits, and encrypts with AES-256-GCM.
- **Module C (Cloud Receiver):** Decrypts, verifies 128-bit authentication tags, enforces RFC 4303 64-packet anti-replay sliding window, and persists records into SQLite.
- **Module D (MQTT Transport):** Native Eclipse Mosquitto v2.1.4 supporting both plain TCP (port 1883) and TLSv1.3 with X.509 CA verification (port 8883).

---

<!-- slide -->

# Slide 3: Mathematical & Theoretical Foundation

### 1. Quantum Bit Error Rate (QBER)
Parameter estimation sacrifices a sample fraction ($f = 0.25$) of sifted bits:
$$QBER = \frac{\text{Bit Errors}}{\text{Sample Size}}$$
- Clean channel: $QBER \approx 0.00$
- Intercept-resend attack with interception probability $p_{\text{eve}}$:
  $$E[QBER] = \frac{p_{\text{eve}}}{4}$$
- Abort threshold: $QBER > 0.11$ ($11\%$) triggers immediate protocol cancellation.

### 2. Leftover Hash Lemma & Privacy Amplification
After revealing $leak_{EC}$ bits during Cascade parity verification, the extractable secret key length $\ell$ is calculated via 2-universal Toeplitz hashing over $\text{GF}(2)$:
$$\ell_{\text{engineering}} = \left\lfloor m \cdot [1 - h_2(QBER)] - leak_{EC} - 2\log_2(1/\varepsilon_{PA}) \right\rfloor$$
where $m = n_{\text{sift}} - n_{\text{sample}}$, $h_2(p)$ is the binary Shannon entropy, and $\varepsilon_{PA} = 2^{-32}$ ($64$ bits security deduction).

---

<!-- slide -->

# Slide 4: Empirical Results: QKD Scaling & Eve Detection

### EXP-1: QKD Circuit Scaling ($N = 256$ to $2048$)
- **$N = 256, 512$:** Sifted bits ($132.9, 252.8$) are strictly insufficient for 256-bit key derivation after sample sacrifice ($0\%$ yield).
- **$N = 1024$:** Sifted $513.9$ bits, yields 256-bit key in $103.3\,\text{ms}$ ($100\%$ yield).
- **$N = 1536$:** Sifted $762.9$ bits, yields 256-bit key in $246.5\,\text{ms}$ ($100\%$ yield) — **Adopted Project Standard**.
- **$N = 2048$:** Sifted $1024.8$ bits, yields 256-bit key in $531.5\,\text{ms}$ ($100\%$ yield).

### EXP-2: Intercept-Resend Attack Detection ($N = 1536$)
- $p_{\text{eve}} = 0.0 \implies QBER = 0.0000 \implies 0\%$ aborts (Clean channel accepted).
- $p_{\text{eve}} = 0.2 \implies QBER = 0.0435 \implies 0\%$ aborts (Within Cascade correction capability).
- $p_{\text{eve}} = 0.4 \implies QBER = 0.1037 \implies 46.7\%$ aborts (Threshold boundary).
- $p_{\text{eve}} = 0.6 \implies QBER = 0.1385 \implies 93.3\%$ aborts (Active attack detected).
- $p_{\text{eve}} \ge 0.8 \implies QBER \ge 0.2121 \implies 100.0\%$ aborts (Compromised keys rejected).

---

<!-- slide -->

# Slide 5: Empirical Results: Crypto Throughput & Transport Latency

### EXP-4: AES-256-GCM Cryptographic Performance
- Hardware-accelerated symmetric encryption and tag generation operate in **$0.0027 - 0.0034\,\text{ms}$** ($< 4\,\mu\text{s}$) per packet.
- Effective cryptographic throughput scales from **$18.0\,\text{MB/s}$** at 64B to **$723.4\,\text{MB/s}$** at 2048B.
- AES processing represents less than **$0.3\%$** of total end-to-end packet delivery time.

### EXP-6: End-to-End Transport Delivery Latency Comparison ($25$ Trials Each)
1. **In-Memory Queue (`SimulatedBroker`):** $106.696 \pm 83.621\,\text{ms}$ (limited by thread polling intervals).
2. **Native Mosquitto TCP (Port 1883):** **$0.997 \pm 1.913\,\text{ms}$** (sub-millisecond local loopback delivery).
3. **Mosquitto MQTTS / TLSv1.3 (Port 8883):** **$1.417 \pm 2.772\,\text{ms}$** (secure transport adds only $0.42\,\text{ms}$ overhead).

---

<!-- slide -->

# Slide 6: Autonomous Rekeying & Pipeline Integrity

### EXP-8: 8-Message Rekey Streaming Demonstration
- **Invocation Threshold:** 3 packets per key.
- **Total Published Frames:** 8 telemetry packets.
- **Key Generations Verified in SQLite Database:**
  - **Generation 1 (Frames 1–3):** `KID-93640B4E3D0B` (Invocations: 1/3, 2/3, 3/3)
  - *Trigger:* Pre-encrypt threshold check triggers synchronous Qiskit Aer BB84 session ($1.8\,\text{s}$).
  - **Generation 2 (Frames 4–6):** `KID-8D653F013092` (Invocations: 1/3, 2/3, 3/3)
  - *Trigger:* Threshold check triggers second Qiskit Aer BB84 session.
  - **Generation 3 (Frames 7–8):** `KID-B2F58F1BBDDE` (Invocations: 1/3, 2/3)
- **Authentication Rate:** **$8 / 8$ packets ($100.0\%$)** authenticated; $0$ packets dropped; $0$ replay errors.

### EXP-5: Cryptographic Tamper & Attack Defense
- **Ciphertext 1-bit Inversion:** $100\%$ detected and rejected by GMAC tag verification.
- **Nonce 1-byte Tamper:** $100\%$ detected and rejected.
- **Replay Attack:** $100\%$ rejected by RFC 4303 64-packet sliding window filter.

---

<!-- slide -->

# Slide 7: Real-Time Web Dashboard & Diagnostics

### Real-Time Monitoring Interface (`dashboard/app.py`):
- **Live Visual KPI Tiles:**
  - Total Authenticated Messages ($159+$ in live database)
  - Total Tampering / Replay Attacks Detected ($17+$ alerts logged)
  - Average Decryption Latency ($0.061\,\text{ms}$)
  - Latest BB84 QBER ($0.00\%$) & Channel Integrity Status
- **Interactive Cryptographic Console:**
  - Single-click BB84 execution (clean vs Eve attack)
  - Live sensor telemetry transmission
  - Live MitM ciphertext corruption injection
- **Live Telemetry & Rekey Feed:**
  - Displays Sequence #, Device ID, Active Key ID, Sensor Data, Authentication Status, and E2E Latency.
  - Live security alert audit table.

---

<!-- slide -->

# Slide 8: Technical Defense Summary & Conclusion

### Summary of Deliverables:
1. **Full Verification Suite:** 59 automated tests passing with zero errors ($100\%$ real execution across unit, crypto, rekey, and native Mosquitto MQTT transport).
2. **6 High-Resolution Publication Figures:** Generated in both vector PDF and 300 DPI PNG (`experiments/plots/`).
3. **8 Empirical Datasets:** Exported into CSV/JSON format (`experiments/raw_results/`).
4. **Production Transport:** Native Eclipse Mosquitto v2.1.4 running over TCP and TLSv1.3 with full access controls.
5. **Rigorous Scientific Integrity:** Clear boundaries differentiating simulated Qiskit Aer execution from physical hardware QKD; Leftover Hash Lemma engineering extraction accurately disclosed.

### Demonstration Command:
```powershell
python run_pipeline.py --rekey --real-broker
```
*Executes the complete autonomous quantum key distribution and authenticated IoT telemetry streaming pipeline over real Mosquitto MQTT.*
