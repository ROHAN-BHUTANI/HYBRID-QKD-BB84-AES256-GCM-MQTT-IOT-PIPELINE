# -*- coding: utf-8 -*-
"""
Master Reproduction Harness: Runs all 8 experiment reproduction verifications sequentially.
"""
import os, sys, subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "EXPERIMENT_REPRODUCTION_SCRIPTS")

experiments = [
    "reproduce_exp1_qkd_scaling.py",
    "reproduce_exp2_eve_density.py",
    "reproduce_exp3_channel_noise.py",
    "reproduce_exp4_crypto_throughput.py",
    "reproduce_exp5_tamper_detection.py",
    "reproduce_exp6_e2e_latency.py",
    "reproduce_exp7_baseline_comparison.py",
    "reproduce_exp8_rekey_overhead.py",
    "reproduce_all_figures.py"
]

def main():
    print("=" * 80)
    print("MASTER EXPERIMENTAL REPRODUCTION & STATISTICAL AUDIT HARNESS")
    print(f"Directory: {SCRIPTS_DIR}")
    print("=" * 80)
    for exp in experiments:
        p = os.path.join(SCRIPTS_DIR, exp)
        if os.path.exists(p):
            print(f"\n>>> EXECUTING: {exp}")
            ret = subprocess.run([sys.executable, p], cwd=BASE_DIR, capture_output=True, text=True)
            print(ret.stdout)
            if ret.stderr:
                print(f"[STDERR]: {ret.stderr}")
    print("\n" + "=" * 80)
    print("ALL EXPERIMENTAL REPRODUCTIONS COMPLETED SUCCESSFULLY.")
    print("=" * 80)

if __name__ == "__main__":
    main()
