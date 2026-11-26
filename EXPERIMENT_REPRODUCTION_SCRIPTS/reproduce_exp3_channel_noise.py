# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-3 Channel Depolarizing Noise vs. Cascade Reconciliation
"""
import os
import csv
import math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp3_channel_noise.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 3: CHANNEL NOISE VS CASCADE RECONCILIATION")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} raw trial records from {CSV_PATH}\n")
    by_l = defaultdict(list)
    for r in rows:
        by_l[float(r["noise_param"])].append(r)
    print(f"{'Noise (lambda)':>14} | {'Trials':>6} | {'Sample QBER':>18} | {'Leakage (bits)':>18} | {'Success Rate':>14}")
    print("-" * 80)
    for l in sorted(by_l.keys()):
        items = by_l[l]
        q = [float(x["qber"]) for x in items]
        leak = [float(x["ec_leakage_bits"]) for x in items]
        valid = [int(x["is_valid"]) for x in items]
        qm = sum(q) / len(q)
        qs = math.sqrt(sum((x - qm) ** 2 for x in q) / (len(q) - 1)) if len(q) > 1 else 0.0
        lm = sum(leak) / len(leak)
        ls = math.sqrt(sum((x - lm) ** 2 for x in leak) / (len(leak) - 1)) if len(leak) > 1 else 0.0
        rate = (sum(valid) / len(valid)) * 100.0
        print(f"{l:14.2f} | {len(items):6d} | {qm:6.4f} +- {qs:6.4f} | {lm:7.1f} +- {ls:5.1f} | {rate:13.1f}%")

if __name__ == "__main__":
    main()
