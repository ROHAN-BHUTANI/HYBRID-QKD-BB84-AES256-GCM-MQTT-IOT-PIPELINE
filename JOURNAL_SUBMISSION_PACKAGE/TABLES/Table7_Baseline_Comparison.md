# Table 7: EXP-7 Comparative Baseline Evaluation

| Communication Architecture | Key Exchange Mechanism | Handshake Latency (ms) | Per-Packet Overhead (Bytes) | Key Handshake Overhead (Bytes) | Quantum-Resistant? | Tamper Detection Mechanism |
|---|---|---|---|---|---|---|
| **Plaintext MQTT** | None | 0.00 | 0 B | 0 B | NO (Trivial Eavesdropping) | NO |
| **Pre-Shared Key AES-256-GCM** | Static Provisioning (PSK) | 0.00 | 28 B | 0 B | YES (128-bit Grover margin) | YES |
| **Post-Quantum ML-KEM-512 (Kyber) + AES-GCM** | Lattice KEM Encapsulation (FIPS 203) | 2.15 | 28 B | 768 B | YES (Computational Lattice) | YES |
| **Proposed Hybrid QKD (Qiskit BB84) + AES-256-GCM** | Quantum State Agreement + Universal Hash KDF | 38.50 | 28 B | 0 B | YES (Information-Theoretic Physics) | YES |
