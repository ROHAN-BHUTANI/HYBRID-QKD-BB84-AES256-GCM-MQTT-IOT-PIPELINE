# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-2 Eavesdropping Interception Density vs. QBER
"""
import os
import csv
import math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp2_eve_density.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 2: EVE INTERCEPTION DENSITY VS QBER")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} raw trial records from {CSV_PATH}\n")
    by_p = defaultdict(list)
    for r in rows:
        by_p[float(r["p_eve"])].append(r)
    print(f"{'p_eve':>6} | {'Trials':>6} | {'Empirical QBER':>18} | {'Theo QBER':>10} | {'Abort Rate':>12} | {'Decision':>25}")
    print("-" * 88)
    for p in sorted(by_p.keys()):
        items = by_p[p]
        q = [float(x["qber"]) for x in items]
        aborts = [int(x["key_aborted"]) for x in items]
        qm = sum(q) / len(q)
        qs = math.sqrt(sum((x - qm) ** 2 for x in q) / (len(q) - 1)) if len(q) > 1 else 0.0
        rate = (sum(aborts) / len(aborts)) * 100.0
        dec = "ACCEPT (Tolerable)" if rate == 0 else ("ABORT (Eve Detected)" if rate >= 90 else "ABORT (Near Threshold)")
        print(f"{p:6.1f} | {len(items):6d} | {qm:6.4f} +- {qs:6.4f} | {p * 0.25:10.4f} | {rate:11.1f}% | {dec:>25}")

if __name__ == "__main__":
    main()
