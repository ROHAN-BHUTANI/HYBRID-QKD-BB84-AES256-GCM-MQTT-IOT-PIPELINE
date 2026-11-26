# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-1 QKD Circuit Scaling & Key Yield
"""
import os, csv, math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp1_qkd_scaling.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 1: QKD CIRCUIT SCALING & KEY YIELD")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} raw trial records from {CSV_PATH}\n")
    
    by_q = defaultdict(list)
    for r in rows:
        by_q[int(r["num_qubits"])].append(r)
        
    print(f"{'N':>6} | {'Trials':>6} | {'Sifted (bits)':>15} | {'Reconciled (bits)':>18} | {'QBER':>8} | {'Time (ms)':>15} | {'Rate >= 256b':>12}")
    print("-" * 95)
    for q in sorted(by_q.keys()):
        items = by_q[q]
        s = [float(x["sifted_bits"]) for x in items]
        r = [float(x["reconciled_bits"]) for x in items]
        qb = [float(x["qber"]) for x in items]
        t = [float(x["exec_time_ms"]) for x in items]
        has_256 = [int(x.get("key_derived_256bit", x.get("is_valid", 1))) for x in items]
        
        sm, ss = sum(s)/len(s), math.sqrt(sum((x-sum(s)/len(s))**2 for x in s)/(len(s)-1))
        rm, rs = sum(r)/len(r), math.sqrt(sum((x-sum(r)/len(r))**2 for x in r)/(len(r)-1))
        qbm = sum(qb)/len(qb)
        tm, ts = sum(t)/len(t), math.sqrt(sum((x-sum(t)/len(t))**2 for x in t)/(len(t)-1))
        rate = (sum(has_256)/len(has_256)) * 100.0
        print(f"{q:6d} | {len(items):6d} | {sm:6.1f} +- {ss:4.1f} | {rm:7.1f} +- {rs:4.1f} | {qbm:8.4f} | {tm:6.2f} +- {ts:4.2f} | {rate:11.1f}%")

if __name__ == "__main__":
    main()
