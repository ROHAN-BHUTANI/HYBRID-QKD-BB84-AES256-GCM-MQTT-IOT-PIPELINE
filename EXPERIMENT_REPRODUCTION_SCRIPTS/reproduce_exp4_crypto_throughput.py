# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-4 AES-256-GCM Latency and Cryptographic Throughput
"""
import os
import csv
import math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp4_crypto_throughput.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 4: AES-256-GCM LATENCY & THROUGHPUT")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} raw trial records from {CSV_PATH}\n")
    by_s = defaultdict(list)
    for r in rows:
        by_s[int(r["payload_size_bytes"])].append(r)
    print(f"{'Payload':>8} | {'Trials':>6} | {'Enc Time (ms)':>18} | {'Dec Time (ms)':>18} | {'Enc TP (MB/s)':>14} | {'Dec TP (MB/s)':>14}")
    print("-" * 88)
    for s in sorted(by_s.keys()):
        items = by_s[s]
        e = [float(x["encryption_time_ms"]) for x in items]
        d = [float(x["decryption_time_ms"]) for x in items]
        em = sum(e) / len(e)
        es = math.sqrt(sum((x - em) ** 2 for x in e) / (len(e) - 1))
        dm = sum(d) / len(d)
        ds = math.sqrt(sum((x - dm) ** 2 for x in d) / (len(d) - 1))
        enc_tp = (s / (em / 1000.0)) / (1024.0 * 1024.0) if em > 0 else 0
        dec_tp = (s / (dm / 1000.0)) / (1024.0 * 1024.0) if dm > 0 else 0
        print(f"{s:7d}B | {len(items):6d} | {em:7.4f} +- {es:6.4f} | {dm:7.4f} +- {ds:6.4f} | {enc_tp:14.2f} | {dec_tp:14.2f}")

if __name__ == "__main__":
    main()
