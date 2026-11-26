# -*- coding: utf-8 -*-
"""
Independent Publication Figure Generator.
Reads raw data directly from experiments/raw_results/
Generates high-resolution publication figures into REPRODUCED_FIGURES/
"""
import os
import csv
import math
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "experiments", "raw_results")
OUT_DIR = os.path.join(BASE_DIR, "REPRODUCED_FIGURES")
os.makedirs(OUT_DIR, exist_ok=True)

def set_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 12,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "lines.linewidth": 1.5,
        "lines.markersize": 6,
        "grid.linestyle": "--",
        "grid.alpha": 0.6,
    })

def read_csv(fname):
    with open(os.path.join(RAW_DIR, fname), "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def plot_fig1():
    rows = read_csv("exp1_qkd_scaling.csv")
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["num_qubits"])].append(r)
    qubits = sorted(grouped.keys())
    times_m, times_s, sifted_m, rec_m = [], [], [], []
    for q in qubits:
        items = grouped[q]
        t = [float(x["exec_time_ms"]) for x in items]
        s = [float(x["sifted_bits"]) for x in items]
        rec = [float(x["reconciled_bits"]) for x in items]
        tm = sum(t) / len(t)
        ts = math.sqrt(sum((x - tm)**2 for x in t) / (len(t) - 1)) if len(t) > 1 else 0
        times_m.append(tm)
        times_s.append(ts)
        sifted_m.append(sum(s) / len(s))
        rec_m.append(sum(rec) / len(rec))

    fig, ax1 = plt.subplots(figsize=(6, 4))
    ax2 = ax1.twinx()
    p1 = ax1.plot(qubits, sifted_m, 'o-', color='#1f77b4', label='Sifted Key (bits)')
    p2 = ax1.plot(qubits, rec_m, 's--', color='#2ca02c', label='Reconciled Key (bits)')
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
    plt.savefig(os.path.join(OUT_DIR, "fig1_qkd_scaling.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig1_qkd_scaling.pdf"))
    plt.close()
    print("  -> Generated fig1_qkd_scaling")

def plot_fig2():
    rows = read_csv("exp2_eve_density.csv")
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["p_eve"])].append(r)
    probs = sorted(grouped.keys())
    qber_m, qber_s = [], []
    theo = [p * 0.25 for p in probs]
    for p in probs:
        items = grouped[p]
        q = [float(x["qber"]) for x in items]
        qm = sum(q) / len(q)
        qs = math.sqrt(sum((x - qm)**2 for x in q) / (len(q) - 1)) if len(q) > 1 else 0
        qber_m.append(qm)
        qber_s.append(qs)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.errorbar(probs, qber_m, yerr=qber_s, fmt='o-', color='#1f77b4', capsize=4, label=r'Empirical QBER ($\mu \pm \sigma$)')
    ax.plot(probs, theo, 'r--', label='Theoretical QBER ($p_{\\text{eve}}/4$)')
    ax.axhline(0.11, color='orange', linestyle=':', linewidth=2, label='Security Threshold (11%)')
    ax.set_xlabel("Eve Interception Probability ($p_{\\text{eve}}$)")
    ax.set_ylabel("Quantum Bit Error Rate (QBER)")
    ax.set_ylim(-0.02, 0.32)
    ax.grid(True)
    ax.legend(loc="upper left")
    plt.title("QBER Response to Intercept-Resend Attack")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_eve_qber.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig2_eve_qber.pdf"))
    plt.close()
    print("  -> Generated fig2_eve_qber")

def plot_fig3():
    rows = read_csv("exp3_channel_noise.csv")
    grouped = defaultdict(list)
    for r in rows:
        grouped[float(r["noise_param"])].append(r)
    params = sorted(grouped.keys())
    qber_m, leak_m = [], []
    for p in params:
        items = grouped[p]
        q = [float(x["qber"]) for x in items]
        l = [float(x["ec_leakage_bits"]) for x in items]
        qber_m.append(sum(q) / len(q))
        leak_m.append(sum(l) / len(l))

    fig, ax1 = plt.subplots(figsize=(6, 4))
    ax2 = ax1.twinx()
    p1 = ax1.plot(params, [q * 100 for q in qber_m], 'o-', color='#1f77b4', label='Sample QBER (%)')
    ax1.axhline(11.0, color='orange', linestyle=':', label='Threshold (11%)')
    p2 = ax2.plot(params, leak_m, 's--', color='#d62728', label='Parity Leakage (bits)')
    ax1.set_xlabel("Depolarizing Noise Parameter ($\\lambda$)")
    ax1.set_ylabel("QBER (%)", color='#1f77b4')
    ax2.set_ylabel("Cascade Parity Leakage (bits)", color='#d62728')
    ax1.grid(True)
    lines = p1 + p2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="upper left")
    plt.title("Channel Noise vs. Cascade Parity Leakage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_channel_noise.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig3_channel_noise.pdf"))
    plt.close()
    print("  -> Generated fig3_channel_noise")

def plot_fig4():
    rows = read_csv("exp4_crypto_throughput.csv")
    grouped = defaultdict(list)
    for r in rows:
        grouped[int(r["payload_size_bytes"])].append(r)
    sizes = sorted(grouped.keys())
    enc_m, dec_m = [], []
    for s in sizes:
        items = grouped[s]
        e = [float(x["encryption_time_ms"]) for x in items]
        d = [float(x["decryption_time_ms"]) for x in items]
        em = sum(e) / len(e)
        dm = sum(d) / len(d)
        enc_tp = (s / (em / 1000.0)) / (1024.0 * 1024.0) if em > 0 else 0
        dec_tp = (s / (dm / 1000.0)) / (1024.0 * 1024.0) if dm > 0 else 0
        enc_m.append(enc_tp)
        dec_m.append(dec_tp)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(sizes, enc_m, 'o-', color='#1f77b4', label='AES-256-GCM Enc Throughput (MB/s)')
    ax.plot(sizes, dec_m, 's--', color='#2ca02c', label='AES-256-GCM Dec Throughput (MB/s)')
    ax.set_xlabel("Payload Size (Bytes)")
    ax.set_ylabel("Throughput (MB/s)")
    ax.grid(True)
    ax.legend(loc="upper left")
    plt.title("Cryptographic Throughput Scaling (MB/s)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig4_crypto_throughput.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig4_crypto_throughput.pdf"))
    plt.close()
    print("  -> Generated fig4_crypto_throughput")

def plot_fig5():
    rows = read_csv("exp6_e2e_latency.csv")
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["transport_mode"]].append(float(r["e2e_latency_ms"]))
    modes = ["QUEUE_MODE", "REAL_MOSQUITTO_TCP", "REAL_MOSQUITTO_TLS"]
    labels = ["In-Memory Queue", "Mosquitto TCP (1883)", "Mosquitto TLS (8883)"]
    data = [grouped[m] for m in modes if m in grouped]
    fig, ax = plt.subplots(figsize=(6, 4))
    bp = ax.boxplot(data, tick_labels=labels[:len(data)], patch_artist=True)
    colors = ['#aec7e8', '#98df8a', '#ff9896']
    for patch, c in zip(bp['boxes'], colors):
        patch.set_facecolor(c)
    ax.set_ylabel("End-to-End Latency (ms)")
    ax.grid(True, axis='y')
    plt.title("End-to-End Latency Across Transport Architectures")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig5_mqtt_transport_latency.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig5_mqtt_transport_latency.pdf"))
    plt.close()
    print("  -> Generated fig5_mqtt_transport_latency")

def plot_fig6():
    rows = read_csv("exp8_rekey_overhead.csv")
    frames = [int(r["frame_no"]) for r in rows]
    enc_times = [float(r["encryption_time_ms"]) for r in rows]
    is_rekey = [int(r["is_rekey_trigger_frame"]) for r in rows]
    colors = ['#d62728' if r == 1 else '#1f77b4' for r in is_rekey]

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(frames, enc_times, color=colors, width=0.6)
    ax.set_xlabel("Telemetry Frame Number")
    ax.set_ylabel("Encryption Time (ms)")
    ax.grid(True, axis='y')
    ax.set_xticks(frames)
    custom_lines = [
        plt.Line2D([0], [0], color='#1f77b4', lw=4, label='Steady-State Frame (M < 3)'),
        plt.Line2D([0], [0], color='#d62728', lw=4, label='Rekey Trigger Frame (M = 3)')
    ]
    ax.legend(handles=custom_lines, loc="upper right")
    plt.title("Autonomous Rekey Dynamics across Telemetry Stream")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig6_rekey_dynamics_overhead.png"), dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "fig6_rekey_dynamics_overhead.pdf"))
    plt.close()
    print("  -> Generated fig6_rekey_dynamics_overhead")

if __name__ == "__main__":
    set_style()
    plot_fig1()
    plot_fig2()
    plot_fig3()
    plot_fig4()
    plot_fig5()
    plot_fig6()
    print("[SUCCESS] All publication figures regenerated into REPRODUCED_FIGURES/")
