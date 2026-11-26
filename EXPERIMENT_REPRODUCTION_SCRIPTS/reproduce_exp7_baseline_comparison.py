# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-7 Comparative Baseline Evaluation
"""
import os
import csv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp7_baseline_comparison.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 7: COMPARATIVE BASELINE EVALUATION")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"{'Scheme':>28} | {'Handshake (ms)':>15} | {'Packet Over (B)':>15} | {'Quantum-Safe':>13}")
    print("-" * 78)
    for r in rows:
        print(f"{r['scheme']:>28} | {float(r['handshake_time_ms']):15.2f} | {r['per_packet_overhead_bytes']:>15} | {r['quantum_safe']:>13}")

if __name__ == "__main__":
    main()
