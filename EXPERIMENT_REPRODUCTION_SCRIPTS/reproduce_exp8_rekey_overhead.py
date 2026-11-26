# -*- coding: utf-8 -*-
"""
Single-Experiment Reproducer: EXP-8 Autonomous Rekey Overhead & Frame Streaming Dynamics
"""
import os
import csv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "experiments", "raw_results", "exp8_rekey_overhead.csv")

def main():
    print("=" * 80)
    print("REPRODUCING EXPERIMENT 8: AUTONOMOUS REKEY OVERHEAD")
    print("=" * 80)
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"{'Frame':>6} | {'Key ID':>20} | {'Invocations':>12} | {'Rekey Trigger':>15} | {'Enc Time (ms)':>14} | {'Status':>14}")
    print("-" * 90)
    for r in rows:
        trig = "YES (BB84)" if int(r["is_rekey_trigger_frame"]) == 1 else "No"
        st = "AUTHENTICATED" if int(r["authenticated"]) == 1 else "FAILED"
        print(f"{r['frame_no']:>6} | {r['key_id']:>20} | {r['invocations']:>12} | {trig:>15} | {float(r['encryption_time_ms']):14.3f} | {st:>14}")

if __name__ == "__main__":
    main()
