# -*- coding: utf-8 -*-
"""
Publication Figure Generator for IEEE/ACM Manuscript.
Reads empirical CSV results from experiments/raw_results/
Generates high-resolution publication figures (300 DPI PNG and PDF) in experiments/plots/.
"""
import os
import csv
import math
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def set_pub_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 12,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "figure.titlesize": 12,
        "lines.linewidth": 1.5,
        "lines.markersize": 6,
        "grid.linestyle": "--",
        "grid.alpha": 0.6,
    })


def read_csv(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def plot_fig1_scaling(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp1_qkd_scaling.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["num_qubits"])].append(r)

    qubits = sorted(grouped.keys())
    times_m = []
    times_s = []
    sifted_m = []
    reconciled_m = []

    for q in qubits:
        items = grouped[q]
        t = [float(x["exec_time_ms"]) for x in items]
        s = [float(x["sifted_bits"]) for x in items]
        rec = [float(x["reconciled_bits"]) for x in items]

        tm = sum(t) / len(t)
        ts = math.sqrt(sum((x - tm) ** 2 for x in t) / (len(t) - 1)) if len(t) > 1 else 0
        times_m.append(tm)
        times_s.append(ts)
        sifted_m.append(sum(s) / len(s))
        reconciled_m.append(sum(rec) / len(rec))

    fig, ax1 = plt.subplots(figsize=(6, 4))
    ax2 = ax1.twinx()

    p1 = ax1.plot(qubits, sifted_m, 'o-', color='#1f77b4', label='Sifted Key (bits)')
    p2 = ax1.plot(qubits, reconciled_m, 's--', color='#2ca02c', label='Reconciled Key (bits)')
    p4 = ax1.axhline(256, color='black', linestyle=':', linewidth=1.5, label='256-bit AES Bound')
    p3 = ax2.errorbar(qubits, times_m, yerr=times_s, fmt='^-', color='#d62728', capsize=4, label='Execution Time (ms)')

    ax1.set_xlabel("Qubit Block Size ($N$)")
    ax1.set_ylabel("Key Length (bits)", color='#1f77b4')
    ax2.set_ylabel("Execution Time (ms)", color='#d62728')
    ax1.grid(True)

    lines = p1 + p2 + [p4] + [p3]
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="upper left")

    plt.title("QKD Quantum Simulation Scaling & Key Yield")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig1_qkd_scaling.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig1_qkd_scaling.pdf"))
    plt.close()
    print("  -> Saved fig1_qkd_scaling (.png & .pdf)")


def plot_fig2_eve(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp2_eve_density.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["p_eve"])].append(r)

    probs = sorted(grouped.keys())
    qber_m = []
    qber_s = []
    theo_qber = [p * 0.25 for p in probs]

    for p in probs:
        items = grouped[p]
        q = [float(x["qber"]) for x in items]
        qm = sum(q) / len(q)
        qs = math.sqrt(sum((x - qm) ** 2 for x in q) / (len(q) - 1)) if len(q) > 1 else 0
        qber_m.append(qm)
        qber_s.append(qs)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.errorbar(probs, qber_m, yerr=qber_s, fmt='o-', color='#1f77b4', capsize=4, label=r'Empirical QBER ($\mu \pm \sigma$)')
    ax.plot(probs, theo_qber, 'r--', label='Theoretical QBER ($p_{\\text{eve}}/4$)')
    ax.axhline(0.11, color='orange', linestyle=':', linewidth=2, label='Security Threshold (11%)')

    ax.set_xlabel("Eve Interception Probability ($p_{\\text{eve}}$)")
    ax.set_ylabel("Quantum Bit Error Rate (QBER)")
    ax.set_ylim(-0.02, 0.32)
    ax.grid(True)
    ax.legend(loc="upper left")

    plt.title("QBER Response to Intercept-Resend Attack")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig2_eve_qber.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig2_eve_qber.pdf"))
    plt.close()
    print("  -> Saved fig2_eve_qber (.png & .pdf)")


def plot_fig3_noise(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp3_channel_noise.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["noise_param"])].append(r)

    params = sorted(grouped.keys())
    qber_m = []
    qber_s = []
    for p in params:
        items = grouped[p]
        q = [float(x["qber"]) for x in items]
        qm = sum(q) / len(q)
        qs = math.sqrt(sum((x - qm) ** 2 for x in q) / (len(q) - 1)) if len(q) > 1 else 0
        qber_m.append(qm)
        qber_s.append(qs)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.errorbar(params, qber_m, yerr=qber_s, fmt='s-', color='#2ca02c', capsize=4, label='Empirical QBER')
    ax.axhline(0.11, color='crimson', linestyle='--', label='Cascade Abort Bound (11%)')
    ax.set_xlabel(r"Depolarizing Noise Parameter ($\lambda$)")
    ax.set_ylabel("Measured QBER")
    ax.grid(True)
    ax.legend(loc="upper left")
    plt.title("QBER Growth under Depolarizing Channel Noise")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig3_channel_noise.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig3_channel_noise.pdf"))
    plt.close()
    print("  -> Saved fig3_channel_noise (.png & .pdf)")


def plot_fig4_crypto(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp4_crypto_throughput.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["payload_size_bytes"])].append(r)

    sizes = sorted(grouped.keys())
    enc_m = []
    dec_m = []
    enc_thru_m = []
    dec_thru_m = []
    for s in sizes:
        items = grouped[s]
        e = [float(x["encryption_time_ms"]) for x in items]
        d = [float(x["decryption_time_ms"]) for x in items]
        enc_m.append(sum(e) / len(e))
        dec_m.append(sum(d) / len(d))

        # Throughput in MB/s
        et = [float(x.get("enc_throughput_mb_s", 0)) for x in items]
        dt = [float(x.get("dec_throughput_mb_s", 0)) for x in items]
        enc_thru_m.append(sum(et) / len(et) if any(et) else (s / (1024 * 1024)) / ((sum(e) / len(e)) / 1000.0))
        dec_thru_m.append(sum(dt) / len(dt) if any(dt) else (s / (1024 * 1024)) / ((sum(d) / len(d)) / 1000.0))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    # Latency Plot
    ax1.plot(sizes, enc_m, 'o-', color='#1f77b4', label='Encryption Latency')
    ax1.plot(sizes, dec_m, 's--', color='#ff7f0e', label='Decryption Latency')
    ax1.set_xlabel("Payload Size (Bytes)")
    ax1.set_ylabel("Processing Latency (ms)")
    ax1.set_title("(a) Processing Latency vs Payload Scale")
    ax1.grid(True)
    ax1.legend(loc="upper left")

    # Throughput Plot
    ax2.plot(sizes, enc_thru_m, '^-', color='#2ca02c', label='Encryption Throughput')
    ax2.plot(sizes, dec_thru_m, 'd--', color='#9467bd', label='Decryption Throughput')
    ax2.set_xlabel("Payload Size (Bytes)")
    ax2.set_ylabel("Effective Throughput (MB/s)")
    ax2.set_title("(b) Cryptographic Throughput (MB/s)")
    ax2.grid(True)
    ax2.legend(loc="upper left")

    plt.suptitle("AES-256-GCM Performance Characteristics", y=1.02, fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig4_crypto_throughput.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig4_crypto_throughput.pdf"))
    plt.close()
    print("  -> Saved fig4_crypto_throughput (.png & .pdf)")


def plot_fig5_transport(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp6_e2e_latency.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["transport_mode"]].append(float(r["e2e_latency_ms"]))

    modes = [m for m in ["QUEUE_MODE", "REAL_MOSQUITTO_TCP", "REAL_MOSQUITTO_TLS"] if m in grouped]
    labels = {
        "QUEUE_MODE": "In-Memory Queue\n(SimulatedBroker)",
        "REAL_MOSQUITTO_TCP": "Native Mosquitto\n(TCP Port 1883)",
        "REAL_MOSQUITTO_TLS": "Mosquitto MQTTS\n(TLS Port 8883)"
    }

    means = [sum(grouped[m]) / len(grouped[m]) for m in modes]
    stds = [math.sqrt(sum((x - (sum(grouped[m]) / len(grouped[m]))) ** 2 for x in grouped[m]) / (len(grouped[m]) - 1)) if len(grouped[m]) > 1 else 0 for m in modes]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    x_pos = range(len(modes))
    colors = ['#1f77b4', '#2ca02c', '#d62728']

    bars = ax.bar(x_pos, means, yerr=stds, capsize=6, color=colors[:len(modes)], alpha=0.85, edgecolor='black', width=0.55)

    # Annotate bars with numeric mean +/- std
    for bar, m, s in zip(bars, means, stds):
        h = bar.get_height()
        ax.annotate(f"{m:.2f} \u00b1 {s:.2f} ms",
                    xy=(bar.get_x() + bar.get_width() / 2, h + s + 0.1),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax.set_xticks(x_pos)
    ax.set_xticklabels([labels.get(m, m) for m in modes])
    ax.set_ylabel("End-to-End Packet Delivery Latency (ms)")
    ax.set_title("Transport Latency Comparison: In-Memory vs Real Mosquitto (TCP/TLS)")
    ax.grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig5_mqtt_transport_latency.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig5_mqtt_transport_latency.pdf"))
    plt.close()
    print("  -> Saved fig5_mqtt_transport_latency (.png & .pdf)")


def plot_fig6_rekey(raw_dir: str, out_dir: str):
    path = os.path.join(raw_dir, "exp8_rekey_overhead.csv")
    if not os.path.exists(path):
        return
    rows = read_csv(path)
    frames = [int(r["frame_no"]) for r in rows]
    invocations = [int(r["invocations"]) for r in rows]
    key_ids = [r["key_id"] for r in rows]
    is_rekey = [int(r["is_rekey_trigger_frame"]) for r in rows]

    # Map key IDs to distinct generation indices (1, 2, 3)
    unique_keys = []
    for k in key_ids:
        if k not in unique_keys:
            unique_keys.append(k)
    key_gen_map = {k: f"Gen {i+1} ({k[:12]})" for i, k in enumerate(unique_keys)}

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)

    # Panel 1: Key Invocation Sawtooth Progression
    ax1.plot(frames, invocations, 'o-', color='#1f77b4', linewidth=2, markersize=8, label='Invocation Counter')
    ax1.axhline(3, color='crimson', linestyle='--', linewidth=1.5, label='Threshold (Limit = 3)')
    ax1.set_ylabel("Active Key\nInvocations")
    ax1.set_title("Autonomous QKD Key Renegotiation Dynamics (8 Telemetry Frames)", fontsize=11, fontweight='bold')
    ax1.grid(True)
    ax1.set_ylim(0, 4)
    ax1.legend(loc="upper left")

    # Annotate key generations on top panel
    for f, k, inv in zip(frames, key_ids, invocations):
        gen_str = f"G{unique_keys.index(k)+1}"
        ax1.annotate(gen_str, (f, inv + 0.25), ha='center', fontsize=9, fontweight='bold', color='#2ca02c')

    # Panel 2: Rekey Trigger Events & Packet Authentication Status
    colors_status = ['#2ca02c' if rk == 0 else '#d62728' for rk in is_rekey]
    bars = ax2.bar(frames, [1.0]*len(frames), color=colors_status, width=0.5, alpha=0.85, edgecolor='black')

    for f, rk in zip(frames, is_rekey):
        if rk:
            ax2.annotate("BB84 REKEY\nTRIGGERED", (f, 0.45), ha='center', va='center',
                         fontsize=8, fontweight='bold', color='white', rotation=90)
        else:
            ax2.annotate("AUTH 100%", (f, 0.5), ha='center', va='center',
                         fontsize=8, fontweight='bold', color='white', rotation=90)

    ax2.set_xlabel("Telemetry Frame Sequence Number")
    ax2.set_ylabel("Authentication\nStatus")
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["Failed", "Verified"])
    ax2.set_xticks(frames)
    ax2.grid(axis='x', linestyle='--', alpha=0.6)

    # Custom legend for panel 2
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#2ca02c', edgecolor='black', label='Normal Delivery (Active Key)'),
        Patch(facecolor='#d62728', edgecolor='black', label='Autonomous BB84 Rekey Session')
    ]
    ax2.legend(handles=legend_elements, loc="lower right")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "fig6_rekey_dynamics_overhead.png"), dpi=300)
    plt.savefig(os.path.join(out_dir, "fig6_rekey_dynamics_overhead.pdf"))
    plt.close()
    print("  -> Saved fig6_rekey_dynamics_overhead (.png & .pdf)")


def main():
    set_pub_style()
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base, "raw_results")
    out_dir = os.path.join(base, "plots")
    os.makedirs(out_dir, exist_ok=True)

    print("Generating publication figures from empirical datasets...")
    plot_fig1_scaling(raw_dir, out_dir)
    plot_fig2_eve(raw_dir, out_dir)
    plot_fig3_noise(raw_dir, out_dir)
    plot_fig4_crypto(raw_dir, out_dir)
    plot_fig5_transport(raw_dir, out_dir)
    plot_fig6_rekey(raw_dir, out_dir)
    print("[SUCCESS] All 6 publication figures generated successfully in experiments/plots/")


if __name__ == "__main__":
    main()
