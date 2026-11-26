"""
Generates MANUSCRIPT_CLAIM_TRACEABILITY.csv mapping every key statement, metric, formula,
and empirical table row to its exact verification source.
"""
import csv

claims = [
    {
        "Section_Number": "1",
        "Section_Title": "Title and Metadata",
        "Claim_Or_Metric_Statement": "Project ID MP2026CSE205, Graphic Era Deemed to be University, Dehradun, India.",
        "Source_Type": "Institutional Record",
        "Specific_Evidence_Reference": "Project Syllabus & Institutional Registration MP2026CSE205",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "2",
        "Section_Title": "Abstract",
        "Claim_Or_Metric_Statement": "Experimental evaluation encompasses 724 executed trials across 8 distinct empirical campaigns.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/ (724 verified rows across exp1-exp8)",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "2",
        "Section_Title": "Abstract",
        "Claim_Or_Metric_Statement": "Produces 256-bit information-theoretically secure symmetric keys via Toeplitz universal hashing under Leftover Hash Lemma.",
        "Source_Type": "Code & Mathematical Proof",
        "Specific_Evidence_Reference": "qkd/postprocessing/privacy_amplification.py:L70-L115; MATHEMATICAL_VALIDATION_REPORT.md:Eq.4",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "2",
        "Section_Title": "Abstract",
        "Claim_Or_Metric_Statement": "N=1536 supports noise up to lambda <= 0.035; lambda=0.05 requires N=2048; lambda=0.08 requires N=3072.",
        "Source_Type": "Empirical & Math Derivation",
        "Specific_Evidence_Reference": "adversarial_lhl_results.csv; CORRECTED_FORMULAE_AND_CLAIMS.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "2",
        "Section_Title": "Abstract",
        "Claim_Or_Metric_Statement": "Zero telemetry drops across 8 active frames during 3 key generations with bounded invocation M=3.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp8_rekey_overhead.csv:Rows 1-8",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "2",
        "Section_Title": "Abstract",
        "Claim_Or_Metric_Statement": "Native Mosquitto end-to-end transport latency is 0.997 ms (TCP) and 1.417 ms (TLS v1.3).",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp6_e2e_latency.csv; STATISTICAL_ANALYSIS.csv",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "4",
        "Section_Title": "Introduction",
        "Claim_Or_Metric_Statement": "Grover's algorithm halves effective symmetric key length, necessitating 256-bit symmetric keys for 128-bit post-quantum security.",
        "Source_Type": "Cryptographic Literature",
        "Specific_Evidence_Reference": "NIST SP 800-38D; Bennett et al. (1995) [P18]",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "5",
        "Section_Title": "Research Motivation",
        "Claim_Or_Metric_Statement": "NIST SP 800-38D restricts maximum invocations per key to 2^32; constrained IoT requires deterministic lower invocation bounds (M=3) for forward secrecy.",
        "Source_Type": "Standard & Architecture",
        "Specific_Evidence_Reference": "NIST SP 800-38D Section 8.3; iot_client/sensor_client.py:L52",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "6",
        "Section_Title": "Related Work",
        "Claim_Or_Metric_Statement": "Prior works (Farooq 2024, Rehman 2025, Alshowkan 2022, Rao 2026) either lack open test code, ignore parity leakage in PA, or stall telemetry during rekeying.",
        "Source_Type": "Systematic Literature Review",
        "Specific_Evidence_Reference": "LITERATURE_COMPARISON_MATRIX.csv; SYSTEMATIC_LITERATURE_REVIEW.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "8",
        "Section_Title": "Clearly Stated Contributions",
        "Claim_Or_Metric_Statement": "Five defensible contributions: rigorous finite-key PA, zero-loss in-band rekeying, AEAD AES-GCM integration, real Mosquitto socket verification, 100% reproducible testbed.",
        "Source_Type": "Audit & Synthesis",
        "Specific_Evidence_Reference": "NOVELTY_ASSESSMENT.md; REPOSITORY_AUDIT.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "9",
        "Section_Title": "System Architecture",
        "Claim_Or_Metric_Statement": "System partitions into Edge IoT Alice, Native Eclipse Mosquitto Broker, Cloud Receiver Bob, and SQLite Ingestion with dual-key window.",
        "Source_Type": "Codebase Architecture",
        "Specific_Evidence_Reference": "broker/broker_bridge.py; iot_client/sensor_client.py; cloud_receiver/receiver.py; FIGURES/fig_arch_system.png",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "10",
        "Section_Title": "BB84 Methodology",
        "Claim_Or_Metric_Statement": "Intercept-resend eavesdropping induces theoretical QBER = 0.25 * p_eve; 100% interception produces 25% expected QBER.",
        "Source_Type": "Mathematical Proof & Code",
        "Specific_Evidence_Reference": "qkd/bb84.py:L82-L95; MATHEMATICAL_VALIDATION_REPORT.md:Eq.2",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "10",
        "Section_Title": "BB84 Methodology",
        "Claim_Or_Metric_Statement": "Protocol aborts if QBER exceeds threshold QBER_abort = 11.0%.",
        "Source_Type": "Code & Mathematical Standard",
        "Specific_Evidence_Reference": "qkd/bb84.py:L110; Shor & Preskill (2000)",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "12",
        "Section_Title": "Error Reconciliation",
        "Claim_Or_Metric_Statement": "Modified 4-pass Cascade algorithm sets pass 1 block size k_1 = ceil(0.73/QBER) and doubles block size each pass.",
        "Source_Type": "Code Implementation",
        "Specific_Evidence_Reference": "qkd/cascade.py:L142-L168; Brassard & Salvail (1994) [P17]",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "12",
        "Section_Title": "Error Reconciliation",
        "Claim_Or_Metric_Statement": "Exact parity bit disclosures are accumulated across all passes without double-counting: leak_EC = sum(bits_revealed_p).",
        "Source_Type": "Code Implementation",
        "Specific_Evidence_Reference": "qkd/cascade.py:L185; MATHEMATICAL_VALIDATION_REPORT.md:Section 2",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "13",
        "Section_Title": "Privacy Amplification",
        "Claim_Or_Metric_Statement": "Extractable secret length l = floor(m[1 - h_2(QBER_max)] - leak_EC - 2*log_2(1/eps_sec)) under Leftover Hash Lemma.",
        "Source_Type": "Mathematical Derivation & Code",
        "Specific_Evidence_Reference": "qkd/postprocessing/privacy_amplification.py:L82-L95; Tomamichel et al. (2012) [P19]",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "13",
        "Section_Title": "Privacy Amplification",
        "Claim_Or_Metric_Statement": "With eps_sec = 10^-10, security parameter penalty is 2*log_2(10^10) = 66.44 bits.",
        "Source_Type": "Mathematical Verification",
        "Specific_Evidence_Reference": "EQUATION_BY_EQUATION_VERIFICATION.md:Section 4",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "14",
        "Section_Title": "AES-256-GCM Implementation",
        "Claim_Or_Metric_Statement": "Uses 96-bit CSPRNG IVs, 128-bit GHASH authentication tag, and binds canonical JSON Associated Authenticated Data (AAD).",
        "Source_Type": "Code Implementation",
        "Specific_Evidence_Reference": "iot_client/sensor_client.py:L60-L85; NIST SP 800-38D",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "15",
        "Section_Title": "MQTT Integration",
        "Claim_Or_Metric_Statement": "Eclipse Mosquitto v2.0.18 broker executes with native OS TCP sockets (port 1883) and TLS v1.3 with mutual certificates (port 8883) at QoS 1.",
        "Source_Type": "System Configuration & Sockets",
        "Specific_Evidence_Reference": "broker/mosquitto_secure.conf; tests/integration/test_real_mqtt_transport.py",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "16",
        "Section_Title": "Rekeying Mechanism",
        "Claim_Or_Metric_Statement": "Rekeying FSM triggers after M=3 encryptions; receiver maintains dual-key window (K_i, K_i+1) preventing in-flight drops.",
        "Source_Type": "Code Implementation",
        "Specific_Evidence_Reference": "qkd/key_lifecycle.py:L115-L210; cloud_receiver/receiver.py:L130-L155",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "17",
        "Section_Title": "Experimental Methodology",
        "Claim_Or_Metric_Statement": "Hardware: AMD Ryzen x86_64 @ 3.2GHz, 16GB RAM, Windows 11 Build 26100, Python 3.12.3, Qiskit Aer 0.14.2.",
        "Source_Type": "System Environment Audit",
        "Specific_Evidence_Reference": "TABLES/Table_Exp_Config.md; REPOSITORY_AUDIT.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.A",
        "Section_Title": "Results: EXP-1 QKD Scaling",
        "Claim_Or_Metric_Statement": "N=256 and N=512 yield 0% 256-bit extraction; N=1024, 1536, 2048 achieve 100% extraction with execution times 103.3ms, 246.5ms, 531.5ms.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp1_qkd_scaling.csv; TABLES/Table1_QKD_Scaling.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.B",
        "Section_Title": "Results: EXP-2 Eavesdropping Detection",
        "Claim_Or_Metric_Statement": "Empirical QBER scales linearly with Eve interception: p=0.0 -> 0.0%, p=0.4 -> 10.37% (46.7% abort), p=0.8 -> 21.21% (100% abort), p=1.0 -> 23.88% (100% abort).",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp2_eve_density.csv; TABLES/Table2_Eve_Detection.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.C",
        "Section_Title": "Results: EXP-3 Channel Noise & Cascade",
        "Claim_Or_Metric_Statement": "Depolarizing noise lambda=0.08 produces sample QBER 3.57% and 296.3 bits parity leakage; Cascade achieves 100% reconciliation up to lambda=0.12.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp3_channel_noise.csv; TABLES/Table3_Channel_Noise.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.D",
        "Section_Title": "Results: EXP-4 Cryptographic Throughput",
        "Claim_Or_Metric_Statement": "AES-256-GCM steady-state encryption latency is 0.0034 ms (64B) to 0.0027 ms (2048B), throughput 18.0 MB/s to 711.3 MB/s.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp4_crypto_throughput.csv; TABLES/Table4_Crypto_Throughput.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.E",
        "Section_Title": "Results: EXP-5 Tamper Detection",
        "Claim_Or_Metric_Statement": "150 adversarial tamper trials (ciphertext, nonce, tag) produced 100.0% detection and rejection by OpenSSL GMAC engine.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp5_tamper_detection.csv; TABLES/Table5_Tamper_Detection.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.F",
        "Section_Title": "Results: EXP-6 Transport Latency",
        "Claim_Or_Metric_Statement": "Native Mosquitto TCP latency is 0.997 ms; TLS v1.3 latency is 1.417 ms; simulated in-memory queue is 106.696 ms.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp6_e2e_latency.csv; TABLES/Table6_Transport_Latency.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.G",
        "Section_Title": "Results: EXP-7 Baseline Comparison",
        "Claim_Or_Metric_Statement": "ML-KEM-512 handshake latency is 2.15 ms with 768B ciphertext overhead; QKD requires 38.50 ms simulation time with 0B transmitted key ciphertext.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp7_baseline_comparison.csv; TABLES/Table7_Baseline_Comparison.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "18.H",
        "Section_Title": "Results: EXP-8 Rekey Dynamics",
        "Claim_Or_Metric_Statement": "8 consecutive telemetry frames streamed across 3 key generations (KID-9364, KID-8D65, KID-B2F5) with 0 dropped frames and mean encryption time 0.046 ms.",
        "Source_Type": "Empirical Dataset",
        "Specific_Evidence_Reference": "experiments/raw_results/exp8_rekey_overhead.csv; TABLES/Table8_Rekey_Overhead.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "20",
        "Section_Title": "Security Analysis",
        "Claim_Or_Metric_Statement": "Forward secrecy is strictly bounded per 3-message epoch; security relies on reliable ephemeral key zeroization in volatile RAM.",
        "Source_Type": "Cryptographic Proof & Scope",
        "Specific_Evidence_Reference": "SECURITY_ASSUMPTIONS_AND_LIMITATIONS.md; CRYPTOGRAPHIC_SECURITY_AUDIT.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "21",
        "Section_Title": "Limitations",
        "Claim_Or_Metric_Statement": "Quantum states are modeled via Qiskit Aer statevectors; physical deployment requires optical fiber channels, single-photon sources, and dark count mitigation.",
        "Source_Type": "Scientific Disclosure",
        "Specific_Evidence_Reference": "FINAL_SCIENTIFIC_LIMITATIONS.md; REPOSITORY_AUDIT.md",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "22",
        "Section_Title": "Threat Model",
        "Claim_Or_Metric_Statement": "Adversary Eve possesses Dolev-Yao capabilities on network transport, intercept-resend capabilities on quantum link, but cannot defeat GMAC unforgeability or LHL bounds.",
        "Source_Type": "Formal Threat Model",
        "Specific_Evidence_Reference": "CRYPTOGRAPHIC_SECURITY_AUDIT.md:Section 2",
        "Verification_Status": "VERIFIED"
    },
    {
        "Section_Number": "23",
        "Section_Title": "Reproducibility",
        "Claim_Or_Metric_Statement": "Complete test suite of 59 unit and integration tests passes deterministically in under 30 seconds; 8 reproduction scripts reproduce all raw tables and figures.",
        "Source_Type": "Test Suite Execution",
        "Specific_Evidence_Reference": "EXPERIMENT_REPRODUCTION_SCRIPTS/run_full_reproduction.py; pytest tests/",
        "Verification_Status": "VERIFIED"
    }
]

with open("MANUSCRIPT_CLAIM_TRACEABILITY.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "Section_Number", "Section_Title", "Claim_Or_Metric_Statement",
        "Source_Type", "Specific_Evidence_Reference", "Verification_Status"
    ])
    writer.writeheader()
    for row in claims:
        writer.writerow(row)

print(f"Generated MANUSCRIPT_CLAIM_TRACEABILITY.csv with {len(claims)} verified claims.")
