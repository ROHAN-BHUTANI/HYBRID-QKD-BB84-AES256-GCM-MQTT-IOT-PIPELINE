# -*- coding: utf-8 -*-
"""
Statistical Analyzer for Scientific Experiments.
Computes summary statistics (mean, std, 95% confidence intervals) across all 7 experiments
and outputs LaTeX and Markdown formatted tables in experiments/processed_results/summary_tables.md.
"""
import os
import csv
import math
from collections import defaultdict
from typing import List, Dict, Any


def mean_std(values: List[float]):
    if not values:
        return 0.0, 0.0, 0.0
    n = len(values)
    m = sum(values) / n
    if n > 1:
        variance = sum((x - m) ** 2 for x in values) / (n - 1)
        std = math.sqrt(variance)
        ci95 = 1.96 * (std / math.sqrt(n))
    else:
        std = 0.0
        ci95 = 0.0
    return round(m, 4), round(std, 4), round(ci95, 4)


def read_csv(filepath: str) -> List[Dict[str, str]]:
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def analyze_exp1(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp1_qkd_scaling.csv")
    if not os.path.exists(path):
        return "EXP-1 results not found."
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["num_qubits"])].append(r)

    md = "### Table 1: EXP-1 QKD Circuit Scaling & 2-Universal Toeplitz Key Yield\n\n"
    md += r"| Qubit Block Size ($N$) | Sifted Bits ($\mu$) | Reconciled Bits ($\mu$) | QBER ($\mu \pm \sigma$) | Execution Time (ms) ($\mu \pm \sigma$) | 256-bit AES Extraction Rate (%) |" + "\n"
    md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"

    for n in sorted(grouped.keys()):
        items = grouped[n]
        sifted = [float(x["sifted_bits"]) for x in items]
        reconciled = [float(x["reconciled_bits"]) for x in items]
        qber = [float(x["qber"]) for x in items]
        exec_t = [float(x["exec_time_ms"]) for x in items]
        has_256 = [int(x.get("key_derived_256bit", x.get("is_valid", 1))) for x in items]

        s_m, _, _ = mean_std(sifted)
        r_m, _, _ = mean_std(reconciled)
        q_m, q_s, _ = mean_std(qber)
        t_m, t_s, _ = mean_std(exec_t)
        key_rate = (sum(has_256) / len(has_256)) * 100.0

        md += f"| {n} | {s_m:.1f} | {r_m:.1f} | {q_m:.4f} $\\pm$ {q_s:.4f} | {t_m:.2f} $\\pm$ {t_s:.2f} | {key_rate:.1f}% |\n"

    return md


def analyze_exp2(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp2_eve_density.csv")
    if not os.path.exists(path):
        return "EXP-2 results not found."
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["p_eve"])].append(r)

    md = "### Table 2: EXP-2 QBER & Abort Probability vs. Interception Density ($p_{\\text{eve}}$)\n\n"
    md += r"| Interception Prob ($p_{\text{eve}}$) | Empirical QBER ($\mu \pm \sigma$) | Theoretical QBER ($p/4$) | Key Abort Rate (%) | Security Decision |" + "\n"
    md += "| :--- | :--- | :--- | :--- | :--- |\n"

    for p in sorted(grouped.keys()):
        items = grouped[p]
        qber = [float(x["qber"]) for x in items]
        aborts = [int(x["key_aborted"]) for x in items]
        q_m, q_s, _ = mean_std(qber)
        p_theo = p * 0.25
        abort_rate = (sum(aborts) / len(aborts)) * 100.0
        decision = "ACCEPT (Clean / Tolerable)" if abort_rate == 0 else "ABORT (Eve Detected)"

        md += f"| {p:.1f} | {q_m:.4f} $\\pm$ {q_s:.4f} | {p_theo:.4f} | {abort_rate:.1f}% | {decision} |\n"

    return md


def analyze_exp3(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp3_channel_noise.csv")
    if not os.path.exists(path):
        return "EXP-3 results not found."
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["noise_param"])].append(r)

    md = "### Table 3: EXP-3 Channel Depolarizing Noise vs. Cascade Reconciliation Success\n\n"
    md += r"| Depolarizing Param ($\lambda$) | Sample QBER ($\mu \pm \sigma$) | EC Parity Leakage (Bits) | Success Rate ($QBER \le 11\%$) |" + "\n"
    md += "| :--- | :--- | :--- | :--- |\n"

    for lmb in sorted(grouped.keys()):
        items = grouped[lmb]
        qber = [float(x["qber"]) for x in items]
        leakage = [float(x["ec_leakage_bits"]) for x in items]
        valid = [int(x["is_valid"]) for x in items]

        q_m, q_s, _ = mean_std(qber)
        l_m, _, _ = mean_std(leakage)
        v_rate = (sum(valid) / len(valid)) * 100.0

        md += f"| {lmb:.2f} | {q_m:.4f} $\\pm$ {q_s:.4f} | {l_m:.1f} | {v_rate:.1f}% |\n"

    return md


def analyze_exp4(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp4_crypto_throughput.csv")
    if not os.path.exists(path):
        return "EXP-4 results not found."
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["payload_size_bytes"])].append(r)

    md = "### Table 4: EXP-4 AES-256-GCM Latency and Cryptographic Throughput\n\n"
    md += r"| Payload (Bytes) | Encryption Time ($\mu \pm \sigma$ ms) | Decryption Time ($\mu \pm \sigma$ ms) | Enc Throughput (KB/s) | Dec Throughput (KB/s) |" + "\n"
    md += "| :--- | :--- | :--- | :--- | :--- |\n"

    for sz in sorted(grouped.keys()):
        items = grouped[sz]
        enc = [float(x["encryption_time_ms"]) for x in items]
        dec = [float(x["decryption_time_ms"]) for x in items]

        e_m, e_s, _ = mean_std(enc)
        d_m, d_s, _ = mean_std(dec)

        enc_tp = (sz / (e_m / 1000.0)) / 1024.0 if e_m > 0 else 0
        dec_tp = (sz / (d_m / 1000.0)) / 1024.0 if d_m > 0 else 0

        md += f"| {sz} | {e_m:.4f} $\\pm$ {e_s:.4f} | {d_m:.4f} $\\pm$ {d_s:.4f} | {enc_tp:,.1f} | {dec_tp:,.1f} |\n"

    return md


def analyze_exp5(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp5_tamper_detection.csv")
    if not os.path.exists(path):
        return "EXP-5 results not found."
    rows = read_csv(path)
    ct = [int(x["ciphertext_tamper_detected"]) for x in rows]
    nonce = [int(x["nonce_tamper_detected"]) for x in rows]
    tag = [int(x["tag_tamper_detected"]) for x in rows]
    n = len(rows)

    md = "### Table 5: EXP-5 Cryptographic Tamper Detection Rate\n\n"
    md += "| Attack Vector | Trials Tested | Rejections by GMAC / GCM | Detection Rate (%) | Security Margin |\n"
    md += "| :--- | :--- | :--- | :--- | :--- |\n"
    md += f"| Ciphertext Inversion (1-bit) | {n} | {sum(ct)} | {(sum(ct)/n)*100.0:.1f}% | 128-bit MAC Integrity |\n"
    md += f"| Nonce Corruption (1-byte) | {n} | {sum(nonce)} | {(sum(nonce)/n)*100.0:.1f}% | AEAD Authentication Trap |\n"
    md += f"| Authentication Tag Tamper | {n} | {sum(tag)} | {(sum(tag)/n)*100.0:.1f}% | Tag Collision Bound $2^{{-128}}$ |\n"

    return md


def analyze_exp6(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp6_e2e_latency.csv")
    if not os.path.exists(path):
        return "EXP-6 results not found."
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["transport_mode"]].append(float(r["e2e_latency_ms"]))

    md = "### Table 6: EXP-6 End-to-End Latency Across Transport Modes\n\n"
    md += "| Transport Architecture | Trials ($N$) | Mean Latency (ms) | Std Dev (ms) | 95% CI (ms) | Description |\n"
    md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"

    labels = {
        "QUEUE_MODE": "In-Memory Queue (SimulatedBroker)",
        "REAL_MOSQUITTO_TCP": "Native Mosquitto TCP (Port 1883)",
        "REAL_MOSQUITTO_TLS": "Mosquitto MQTTS / TLS (Port 8883)"
    }

    for mode in ["QUEUE_MODE", "REAL_MOSQUITTO_TCP", "REAL_MOSQUITTO_TLS"]:
        if mode in grouped:
            vals = grouped[mode]
            m, s, ci = mean_std(vals)
            desc = "Zero-dependency offline thread queue" if "QUEUE" in mode else ("Native TCP loopback socket" if "TCP" in mode else "X.509 CA verified + Password Auth")
            md += f"| {labels.get(mode, mode)} | {len(vals)} | {m:.3f} | {s:.3f} | [{m-ci:.3f}, {m+ci:.3f}] | {desc} |\n"

    return md


def analyze_exp8(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp8_rekey_overhead.csv")
    if not os.path.exists(path):
        return "EXP-8 results not found."
    rows = read_csv(path)

    md = "### Table 8: EXP-8 Autonomous Rekey Overhead & Frame Streaming Dynamics\n\n"
    md += "| Frame # | Active Key ID | Invocations | Rekey Trigger | Encryption Time (ms) | Auth Status |\n"
    md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"

    for r in rows:
        rekey_str = "YES (Synchronous BB84)" if int(r["is_rekey_trigger_frame"]) == 1 else "No"
        auth_str = "AUTHENTICATED" if int(r["authenticated"]) == 1 else "FAILED"
        md += f"| {r['frame_no']} | `{r['key_id']}` | {r['invocations']}/3 | {rekey_str} | {float(r['encryption_time_ms']):.3f} | {auth_str} |\n"

    return md


def analyze_exp7(raw_dir: str) -> str:
    path = os.path.join(raw_dir, "exp7_baseline_comparison.csv")
    if not os.path.exists(path):
        return "EXP-7 results not found."
    rows = read_csv(path)

    md = "### Table 7: EXP-7 Comparative Baseline Evaluation\n\n"
    md += "| Communication Architecture | Key Exchange Mechanism | Handshake Latency (ms) | Packet Overhead (B) | Quantum Security Guarantee | Tamper Detection |\n"
    md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
    for r in rows:
        md += f"| {r['scheme']} | {r['key_exchange_mechanism']} | {r['handshake_time_ms']} | {r['per_packet_overhead_bytes']} | {r['quantum_safe']} | {r['tamper_proof']} |\n"

    return md


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base, "raw_results")
    proc_dir = os.path.join(base, "processed_results")
    os.makedirs(proc_dir, exist_ok=True)

    full_md = "# Empirical Research Experiment Results & Statistical Analysis\n\n"
    full_md += "Generated automatically from raw empirical CSV data.\n\n"

    full_md += analyze_exp1(raw_dir) + "\n\n"
    full_md += analyze_exp2(raw_dir) + "\n\n"
    full_md += analyze_exp3(raw_dir) + "\n\n"
    full_md += analyze_exp4(raw_dir) + "\n\n"
    full_md += analyze_exp5(raw_dir) + "\n\n"
    full_md += analyze_exp6(raw_dir) + "\n\n"
    full_md += analyze_exp7(raw_dir) + "\n\n"
    full_md += analyze_exp8(raw_dir) + "\n\n"

    out_file = os.path.join(proc_dir, "summary_tables.md")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(full_md)
    print(f"[SUCCESS] Processed summary tables written to: {out_file}")


if __name__ == "__main__":
    main()
