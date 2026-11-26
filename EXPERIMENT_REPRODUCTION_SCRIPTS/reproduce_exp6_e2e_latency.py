# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-6 End-to-End Latency Across Transport Modes
"""
import os
import csv
import math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp6_e2e_latency.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 6: E2E LATENCY ACROSS TRANSPORT MODES")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_m = defaultdict(list)
    for r in rows:
        by_m[r["transport_mode"]].append(float(r["e2e_latency_ms"]))
    print(f"{'Transport Mode':>25} | {'Trials':>6} | {'Mean Latency (ms)':>18} | {'Median (ms)':>12} | {'95% CI (ms)':>18}")
    print("-" * 88)
    for m in ["QUEUE_MODE", "REAL_MOSQUITTO_TCP", "REAL_MOSQUITTO_TLS"]:
        if m in by_m:
            vals = by_m[m]
            mean = sum(vals) / len(vals)
            s_vals = sorted(vals)
            med = s_vals[len(vals) // 2]
            sd = math.sqrt(sum((x - mean) ** 2 for x in vals) / (len(vals) - 1)) if len(vals) > 1 else 0
            ci = 1.96 * (sd / math.sqrt(len(vals)))
            print(f"{m:>25} | {len(vals):6d} | {mean:7.3f} +- {sd:6.3f} | {med:12.3f} | [{mean-ci:6.3f}, {mean+ci:6.3f}]")

if __name__ == "__main__":
    main()
