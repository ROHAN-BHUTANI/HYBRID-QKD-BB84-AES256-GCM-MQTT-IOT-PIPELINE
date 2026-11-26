# Table Exp-Config: Hardware, Software, and Protocol Parameter Configuration

| Parameter Category | Configuration Attribute | Specification / Value |
|:---|:---|:---|
| **Host Environment** | Operating System / Kernel | Windows 11 Education 64-bit (OS Build 26100.3194) |
| | Processor / Microarchitecture | AMD Ryzen / x86_64 @ 3.20 GHz, Multi-core |
| | Physical Memory | 16.0 GB DDR4 RAM |
| | Python Runtime | Python 3.12.3 (CPython 64-bit) |
| **Quantum Simulation** | Simulator Backend | IBM Qiskit Aer 0.14.2 (Statevector Simulator) |
| | Quantum Protocol | 4-State BB84 (Polarization / Phase Bases: Z, X) |
| | Circuit Block Sizes (N) | 512, 1024, 1536, 2048, 3072, 4096 qubits |
| | Channel Noise Model | Depolarizing channel with bit/phase flip parameter lambda in [0.00, 0.08] |
| | Adversary Model | Intercept-resend eavesdropper with interception probability p in [0.0, 1.0] |
| | Abort Threshold | QBER_abort = 11.00% (0.11) |
| **Post-Processing** | Error Reconciliation | Modified 4-Pass Cascade Algorithm with block size k_1 = ceil(0.73 / QBER) |
| | Parity Tracking | Exact classical bit accounting: leak_EC = sum of revealed bits across passes 1-4 |
| | Universal Hashing | 2-Universal Toeplitz matrix multiplication over GF(2) |
| | Security Parameter | eps_sec = 10^-10 (2 * log_2(1 / eps_sec) ~ 66.44 bits) |
| | Derived Key Length | 256 bits (32 bytes) |
| **Cryptography** | Cipher Specification | AES-256 in Galois/Counter Mode (NIST SP 800-38D) |
| | Cryptographic Backend | `cryptography` Python library (OpenSSL 3.0+ engine) |
| | Nonce (IV) Construction | 96-bit (12-byte) Cryptographically Secure Pseudo-Random Number Generator (CSPRNG) |
| | Authentication Tag | 128-bit (16-byte) GHASH GMAC Tag over GF(2^128) |
| | Associated Data (AAD) | Canonical JSON: {"device_id": ..., "timestamp": ..., "seq": ..., "key_id": ...} |
| **MQTT Transport** | Broker Software | Native Eclipse Mosquitto v2.0.18 Daemon (C binary) |
| | Transport Protocols | Plain TCP (Port 1883) & TLS v1.3 with Mutual Certificate Auth (Port 8883) |
| | Client Library | Eclipse Paho-MQTT 2.1.0 (Python) |
| | Quality of Service (QoS) | QoS 1 (At least once with PUBACK handshake) |
| | Telemetry Payload Sizes | 64, 128, 256, 512, 1024, 2048 bytes |
| **Key Lifecycle** | Invocation Threshold | Deterministic rollover at M = 3 encrypted transmissions |
| | Grace Window | Dual-key receiver cache (K_i, K_i+1) for in-flight packet deduplication |
| | Storage Persistence | SQLite 3 (iot_telemetry.db) with WAL mode; zeroization in RAM |
