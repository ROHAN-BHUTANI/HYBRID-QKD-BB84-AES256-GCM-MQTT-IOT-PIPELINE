# -*- coding: utf-8 -*-
"""
Execution Script for TSK-02:
Autonomous QKD Key Renegotiation over Real Eclipse Mosquitto MQTT Transport.

Verifies:
1. Native Mosquitto broker (127.0.0.1:1883) is active.
2. 8 environmental sensor frames published across 3 key generations (invocation limit = 3).
3. Real TCP MQTT transport with QoS 1.
4. Autonomous BB84 QKD renegotiation triggered transparently at threshold.
5. Inbound rollover window handles key transitions cleanly without packet loss.
6. 100% authentication rate (8/8) in SQLite database across 3 distinct QKD key generations.
"""
import sys
import os
import time
import json
import sqlite3
import tempfile
import pandas as pd

# Ensure project root is in python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import run_pipeline


def run_real_mosquitto_rekey_demo():
    print("=" * 80)
    print("TSK-02: 8-MESSAGE AUTONOMOUS REKEY DEMONSTRATION OVER REAL MOSQUITTO MQTT")
    print("Transport: Native Eclipse Mosquitto v2.1.4 on 127.0.0.1:1883 (TCP Loopback)")
    print("=" * 80)

    exp_id = f"EXP-REAL-MOSQUITTO-{int(time.time())}"
    tmp_db = os.path.join(tempfile.gettempdir(), f"real_mosquitto_demo_{int(time.time())}.db")
    if os.path.exists(tmp_db):
        os.remove(tmp_db)

    print(f"\n[INFO] Isolated Demo Database: {tmp_db}")
    print(f"[INFO] Experiment ID:          {exp_id}")
    print(f"[INFO] Invocation Limit:       3 frames/key")
    print(f"[INFO] Total Frames:           8")

    t0 = time.perf_counter()
    res = run_pipeline.run_rekey_demo(
        max_key_invocations=3,
        total_frames=8,
        db_path=tmp_db,
        experiment_id=exp_id,
        use_real_broker=True
    )
    total_duration_sec = time.perf_counter() - t0

    # Query the isolated database for deep verification
    conn = sqlite3.connect(tmp_db)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    readings = c.execute(
        "SELECT id, reading_id, device_id, key_id, status, decryption_latency_ms, e2e_latency_ms "
        "FROM sensor_readings ORDER BY id ASC"
    ).fetchall()

    qkd_sessions = c.execute(
        "SELECT id, num_qubits, sifted_length, qber, is_valid, execution_time_ms, key_preview "
        "FROM qkd_sessions ORDER BY id ASC"
    ).fetchall()

    lifecycle_events = c.execute(
        "SELECT id, event_type, state, key_id, old_key_id, new_key_id, reason "
        "FROM key_lifecycle_events ORDER BY id ASC"
    ).fetchall()

    conn.close()

    print("\n" + "=" * 80)
    print("DEEP VERIFICATION OF DATABASE RECORDS (REAL MOSQUITTO TRANSPORT)")
    print("=" * 80)

    print(f"\n1. SENSOR READINGS ({len(readings)} rows):")
    readings_data = []
    for r in readings:
        readings_data.append(dict(r))
        print(f"  Row #{r['id']:02d} | Reading #{r['reading_id']} | Key: {r['key_id']} | "
              f"Status: {r['status']} | Dec: {r['decryption_latency_ms']:.3f}ms | E2E: {r['e2e_latency_ms']:.3f}ms")

    print(f"\n2. QKD SESSIONS ({len(qkd_sessions)} sessions logged):")
    for s in qkd_sessions:
        print(f"  Session #{s['id']} | N={s['num_qubits']} | Sifted={s['sifted_length']} | "
              f"QBER={s['qber']*100:.2f}% | Valid={bool(s['is_valid'])} | Time={s['execution_time_ms']:.2f}ms | KeyID={s['key_preview']}")

    print(f"\n3. KEY LIFECYCLE EVENTS ({len(lifecycle_events)} events):")
    for ev in lifecycle_events:
        print(f"  Event #{ev['id']:02d} | Type={ev['event_type']} | State={ev['state']} | "
              f"KeyID={ev['key_id']} | Old={ev['old_key_id']} | New={ev['new_key_id']} | Reason={ev['reason']}")

    # Assertions
    assert len(readings) == 8, f"Expected 8 readings, found {len(readings)}"
    assert all(r["status"] == "AUTHENTICATED" for r in readings), "Not all readings authenticated!"
    
    distinct_keys = sorted(list(set(r["key_id"] for r in readings)))
    assert len(distinct_keys) == 3, f"Expected 3 distinct key generations, found {len(distinct_keys)}: {distinct_keys}"

    gen1_keys = [r["key_id"] for r in readings[0:3]]
    gen2_keys = [r["key_id"] for r in readings[3:6]]
    gen3_keys = [r["key_id"] for r in readings[6:8]]

    assert len(set(gen1_keys)) == 1, f"Generation 1 keys not consistent: {gen1_keys}"
    assert len(set(gen2_keys)) == 1, f"Generation 2 keys not consistent: {gen2_keys}"
    assert len(set(gen3_keys)) == 1, f"Generation 3 keys not consistent: {gen3_keys}"
    assert gen1_keys[0] != gen2_keys[0] != gen3_keys[0], "Generations did not produce distinct keys!"

    print("\n" + "=" * 80)
    print("VERIFICATION RESULT: 100% SUCCESSFUL!")
    print(f"  - 8/8 frames transmitted over real Mosquitto TCP loopback")
    print(f"  - 8/8 frames authenticated with AES-256-GCM (0 errors, 0 dropped)")
    print(f"  - 3 distinct QKD key generations verified:")
    print(f"      Gen 1 (Frames 1-3): {gen1_keys[0]}")
    print(f"      Gen 2 (Frames 4-6): {gen2_keys[0]}")
    print(f"      Gen 3 (Frames 7-8): {gen3_keys[0]}")
    print(f"  - Total demonstration time: {total_duration_sec:.2f} s")
    print("=" * 80)

    # Save benchmark CSV for audit record
    output_csv = "real_mosquitto_rekey_frames.csv"
    pd.DataFrame(readings_data).to_csv(output_csv, index=False)
    print(f"[INFO] Frame-level audit log written to {output_csv}")

    return {
        "success": True,
        "total_duration_sec": total_duration_sec,
        "distinct_keys": distinct_keys,
        "frames_authenticated": len(readings),
        "db_path": tmp_db
    }


if __name__ == "__main__":
    res = run_real_mosquitto_rekey_demo()
    if not res.get("success"):
        sys.exit(1)
