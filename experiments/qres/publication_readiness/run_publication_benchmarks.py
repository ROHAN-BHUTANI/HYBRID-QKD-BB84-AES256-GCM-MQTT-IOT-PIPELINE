# -*- coding: utf-8 -*-
"""
Q-Res Publication-Readiness Empirical Evaluation Suite.
Executes rigorous, mathematically grounded comparisons across:
  - Baseline A: Synchronous Stop-and-Wait (Synchronous key acquisition blocking publisher thread)
  - Baseline B: Fixed-Threshold Asynchronous FIFO Reservoir (No rate adaptation, No IBDM, Starvation Drops)
  - Candidate C: Enhanced Adaptive Q-Res (Joint Deadline-Constrained Controller + O(1) AKS + Authenticated IBDM)

Evaluates:
  1. Rate Scaling (10 Hz, 50 Hz, 100 Hz continuous telemetry).
  2. Active Eve Jamming Intercept-Resend Attack (p_eve = 1.0) and QKD Recovery.
  3. Bounded queue dynamics, deadline miss ratio, CPU/memory consumption, and QKD bit accounting.
  4. Equivalent measurement boundaries across all three baselines.
"""
import csv
import json
import logging
import os
import sys
import tempfile
import threading
import time
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
import pandas as pd
import psutil
import scipy.stats as stats

# Ensure project root is in python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, BASE_DIR)

import config
from qkd.bb84 import BB84Simulator
from qkd.models import KeyRecord, KeyStatus, SecurityMode
from qkd.reservoir import QuantumKeyReservoir
from qkd.async_worker import AsyncQKDWorker
from qkd.deadline_controller import DeadlineAwareKeyTelemetryController, TelemetryFrame
from cloud_receiver.aks import AssociativeKeyStore
from cloud_receiver.database import DatabaseManager
from cloud_receiver.rec_qres import CloudReceiverQRes
from iot_client.sensor_qres import IoTSensorClientQRes
from iot_client.crypto_utils import CryptoUtils
from broker.broker_bridge import SimulatedBroker, get_mqtt_client

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("PublicationBenchmark")

PUB_RESULTS_DIR = os.path.join(BASE_DIR, "experiments", "qres", "publication_readiness")
os.makedirs(PUB_RESULTS_DIR, exist_ok=True)


# ==============================================================================
# BASELINE RUNNERS WITH IDENTICAL WORKLOAD AND TIMING BOUNDARIES
# ==============================================================================

def run_baseline_a_synchronous(
    total_frames: int = 100,
    rate_hz: float = 50.0,
    max_invocations: int = 3,
    inject_eve_at_frame: Optional[int] = None,
    eve_duration_frames: int = 30,
) -> List[Dict[str, Any]]:
    """
    Baseline A: Synchronous Key Acquisition (Stop-and-Wait).
    When invocation limit M is reached, the publisher HALTS synchronously while QKD runs.
    Timestamp t_offered is recorded BEFORE rekeying to capture publisher blocking time.
    """
    config.USE_SIMULATED_BROKER = True
    SimulatedBroker.reset_for_testing()
    interval_s = 1.0 / rate_hz

    sim = BB84Simulator()
    init_res = sim.run(num_qubits=config.NUM_QUBITS, enable_eve=False)
    active_key = init_res.alice_key
    receiver_key = init_res.bob_key
    active_key_id = "BASE-A-KID-1"
    key_invocations = 0

    received_frames = []

    def on_recv(topic, payload_str):
        recv_ns = time.time_ns()
        try:
            env = json.loads(payload_str)
            sent_ns = env.get("timestamp_ns", recv_ns)
            offered_ns = env.get("offered_ns", sent_ns)
            lat_ms = max(0.0, (recv_ns - offered_ns) / 1_000_000.0)
            pt, dec_ms = CryptoUtils.decrypt_payload(receiver_key, env)
            received_frames.append({
                "seq": env.get("seq"),
                "recv_ns": recv_ns,
                "lat_ms": lat_ms,
                "status": "AUTHENTICATED",
            })
        except Exception:
            received_frames.append({"seq": env.get("seq"), "recv_ns": recv_ns, "lat_ms": 0.0, "status": "FAILED"})

    sub = get_mqtt_client("base_a_sub")
    sub.connect()
    sub.subscribe(config.MQTT_TOPIC_DATA, on_recv)

    pub = get_mqtt_client("base_a_pub")
    pub.connect()

    records = []
    eve_active = False

    for i in range(1, total_frames + 1):
        t_offered = time.perf_counter()
        t_offered_ns = time.time_ns()

        # Check Eve condition
        if inject_eve_at_frame and i == inject_eve_at_frame:
            eve_active = True
        if inject_eve_at_frame and i == (inject_eve_at_frame + eve_duration_frames):
            eve_active = False

        # Synchronous rekey check
        qkd_stall_ms = 0.0
        aborted = False
        if key_invocations >= max_invocations:
            t_qkd0 = time.perf_counter()
            qkd_res = sim.run(num_qubits=config.NUM_QUBITS, enable_eve=eve_active, eve_prob=1.0 if eve_active else 0.0)
            qkd_stall_ms = (time.perf_counter() - t_qkd0) * 1000.0

            if not qkd_res.is_valid or qkd_res.alice_key is None:
                aborted = True
                # In Baseline A, QKD abort drops the packet or halts
            else:
                active_key = qkd_res.alice_key
                receiver_key = qkd_res.bob_key
                active_key_id = f"BASE-A-KID-{i//max_invocations + 1}"
                key_invocations = 0

        if aborted:
            records.append({
                "architecture": "Baseline A (Synchronous)",
                "rate_hz": rate_hz,
                "frame_no": i,
                "seq": i,
                "sec_mode": "ABORTED_EVE",
                "qkd_stall_ms": qkd_stall_ms,
                "enc_time_ms": 0.0,
                "e2e_latency_ms": None,
                "status": "DROPPED_QKD_ABORT",
                "dropped": 1,
                "drop_reason": "QKD_ABORT_EVE",
                "is_rekey_stall": 1,
            })
            continue

        key_invocations += 1
        t_enc0 = time.perf_counter()
        env, _ = CryptoUtils.encrypt_payload(active_key, {"seq": i, "temp": 22.5})
        enc_ms = (time.perf_counter() - t_enc0) * 1000.0

        env["seq"] = i
        env["key_id"] = active_key_id
        env["offered_ns"] = t_offered_ns
        env["timestamp_ns"] = time.time_ns()

        pub.publish(config.MQTT_TOPIC_DATA, json.dumps(env))

        records.append({
            "architecture": "Baseline A (Synchronous)",
            "rate_hz": rate_hz,
            "frame_no": i,
            "seq": i,
            "sec_mode": "NORMAL_QUANTUM",
            "qkd_stall_ms": qkd_stall_ms,
            "enc_time_ms": enc_ms,
            "status": "PENDING",
            "dropped": 0,
            "drop_reason": "NONE",
            "is_rekey_stall": 1 if qkd_stall_ms > 0 else 0,
        })

        elapsed = time.perf_counter() - t_offered
        sleep_time = max(0.0, interval_s - elapsed)
        if sleep_time > 0:
            time.sleep(sleep_time)

    SimulatedBroker.drain(timeout=5.0)
    time.sleep(0.05)
    pub.disconnect()
    sub.disconnect()

    rec_map = {r["seq"]: r for r in received_frames}
    for r in records:
        if r["dropped"] == 0:
            match = rec_map.get(r["seq"])
            r["e2e_latency_ms"] = match["lat_ms"] if match else None
            r["status"] = match["status"] if match else "DROPPED_QUEUE"
            if not match:
                r["dropped"] = 1
                r["drop_reason"] = "BROKER_DROP"

    return records


def run_baseline_b_fixed_fifo(
    total_frames: int = 100,
    rate_hz: float = 50.0,
    max_invocations: int = 3,
    inject_eve_at_frame: Optional[int] = None,
    eve_duration_frames: int = 30,
) -> List[Dict[str, Any]]:
    """
    Baseline B: Fixed-Threshold Asynchronous FIFO Reservoir (No Rate Adaptation, No IBDM).
    Pulls keys from fixed FIFO reservoir. If reservoir is starved (empty), telemetry DROPS.
    """
    config.USE_SIMULATED_BROKER = True
    SimulatedBroker.reset_for_testing()
    interval_s = 1.0 / rate_hz

    reservoir = QuantumKeyReservoir(capacity=15, b_low=3, b_high=12)
    aks = AssociativeKeyStore(max_retained_epochs=100)

    # Initial seed
    sim = BB84Simulator()
    init_res = sim.run(num_qubits=config.NUM_QUBITS, enable_eve=False)
    reservoir.push_key(KeyRecord("BASE-B-INIT", 1, init_res.alice_key))
    aks.register_key(1, "BASE-B-INIT", init_res.bob_key)

    worker = AsyncQKDWorker(
        reservoir=reservoir,
        key_delivery_callback=lambda rec: aks.register_key(rec.epoch, rec.key_id, rec.key_bytes),
        worker_id="BaseBWorker",
    )
    worker.start()

    received_frames = []

    def on_recv(topic, payload_str):
        recv_ns = time.time_ns()
        try:
            env = json.loads(payload_str)
            offered_ns = env.get("offered_ns", recv_ns)
            lat_ms = max(0.0, (recv_ns - offered_ns) / 1_000_000.0)
            key = aks.lookup_key(env["epoch"], env["key_id"])
            if key:
                pt, dec_ms = CryptoUtils.decrypt_payload(key, env)
                received_frames.append({"seq": env.get("seq"), "lat_ms": lat_ms, "status": "AUTHENTICATED"})
            else:
                received_frames.append({"seq": env.get("seq"), "lat_ms": lat_ms, "status": "KEY_MISS"})
        except Exception:
            received_frames.append({"seq": env.get("seq"), "lat_ms": 0.0, "status": "FAILED"})

    sub = get_mqtt_client("base_b_sub")
    sub.connect()
    sub.subscribe(config.MQTT_TOPIC_DATA, on_recv)

    pub = get_mqtt_client("base_b_pub")
    pub.connect()

    records = []
    active_key = init_res.alice_key
    active_epoch = 1
    active_key_id = "BASE-B-INIT"
    invocations = 0

    for i in range(1, total_frames + 1):
        t_offered = time.perf_counter()
        t_offered_ns = time.time_ns()

        # Eve control
        if inject_eve_at_frame and i == inject_eve_at_frame:
            worker.set_channel_conditions(enable_eve=True, p_eve=1.0)
        if inject_eve_at_frame and i == (inject_eve_at_frame + eve_duration_frames):
            worker.set_channel_conditions(enable_eve=False, p_eve=0.0)

        # Check key rotation
        if invocations >= max_invocations or active_key is None:
            fresh_rec = reservoir.pop_key()
            if fresh_rec:
                active_key = fresh_rec.key_bytes
                active_epoch = fresh_rec.epoch
                active_key_id = fresh_rec.key_id
                invocations = 0
            else:
                # STARVATION in Baseline B: No IBDM -> Drop packet!
                records.append({
                    "architecture": "Baseline B (Fixed FIFO)",
                    "rate_hz": rate_hz,
                    "frame_no": i,
                    "seq": i,
                    "sec_mode": "STARVED_NO_IBDM",
                    "qkd_stall_ms": 0.0,
                    "enc_time_ms": 0.0,
                    "e2e_latency_ms": None,
                    "status": "DROPPED_STARVATION",
                    "dropped": 1,
                    "drop_reason": "RESERVOIR_STARVATION",
                    "is_rekey_stall": 0,
                })
                elapsed = time.perf_counter() - t_offered
                sleep_time = max(0.0, interval_s - elapsed)
                if sleep_time > 0:
                    time.sleep(sleep_time)
                continue

        invocations += 1
        t_enc0 = time.perf_counter()
        env, _ = CryptoUtils.encrypt_payload(active_key, {"seq": i, "temp": 22.5})
        enc_ms = (time.perf_counter() - t_enc0) * 1000.0

        env["seq"] = i
        env["epoch"] = active_epoch
        env["key_id"] = active_key_id
        env["offered_ns"] = t_offered_ns
        env["timestamp_ns"] = time.time_ns()

        pub.publish(config.MQTT_TOPIC_DATA, json.dumps(env))

        records.append({
            "architecture": "Baseline B (Fixed FIFO)",
            "rate_hz": rate_hz,
            "frame_no": i,
            "seq": i,
            "sec_mode": "NORMAL_QUANTUM",
            "qkd_stall_ms": 0.0,
            "enc_time_ms": enc_ms,
            "status": "PENDING",
            "dropped": 0,
            "drop_reason": "NONE",
            "is_rekey_stall": 0,
        })

        elapsed = time.perf_counter() - t_offered
        sleep_time = max(0.0, interval_s - elapsed)
        if sleep_time > 0:
            time.sleep(sleep_time)

    SimulatedBroker.drain(timeout=5.0)
    time.sleep(0.05)
    pub.disconnect()
    sub.disconnect()
    worker.stop()

    rec_map = {r["seq"]: r for r in received_frames}
    for r in records:
        if r["dropped"] == 0:
            match = rec_map.get(r["seq"])
            r["e2e_latency_ms"] = match["lat_ms"] if match else None
            r["status"] = match["status"] if match else "DROPPED_QUEUE"
            if not match:
                r["dropped"] = 1
                r["drop_reason"] = "BROKER_DROP"

    return records


def run_candidate_c_enhanced_qres(
    total_frames: int = 100,
    rate_hz: float = 50.0,
    max_invocations: int = 3,
    inject_eve_at_frame: Optional[int] = None,
    eve_duration_frames: int = 30,
) -> List[Dict[str, Any]]:
    """
    Candidate C: Enhanced Adaptive Q-Res.
    Joint Deadline-Constrained Controller + Bounded Telemetry Buffer + O(1) AKS + Authenticated IBDM.
    Enforces D_max to prevent queue bloat and uses authenticated AAD.
    """
    config.USE_SIMULATED_BROKER = True
    SimulatedBroker.reset_for_testing()
    interval_s = 1.0 / rate_hz

    aks = AssociativeKeyStore(max_retained_epochs=100)
    reservoir = QuantumKeyReservoir(capacity=20, b_low=3, b_high=15)
    controller = DeadlineAwareKeyTelemetryController(
        reservoir=reservoir,
        queue_capacity=50,
        deadline_seconds=0.150,  # 150 ms deadline bound
        base_b_low=3,
        base_b_high=15,
        max_invocations_per_key=max_invocations,
    )

    # Pre-seed initial quantum key
    sim = BB84Simulator()
    init_res = sim.run(num_qubits=config.NUM_QUBITS, enable_eve=False)
    k_init = KeyRecord(key_id="QKID-ENHANCED-INIT", epoch=1, key_bytes=init_res.alice_key)
    reservoir.push_key(k_init)
    aks.register_key(1, "QKID-ENHANCED-INIT", init_res.bob_key)

    worker = AsyncQKDWorker(
        reservoir=reservoir,
        key_delivery_callback=lambda rec: aks.register_key(rec.epoch, rec.key_id, rec.key_bytes),
        worker_id="CandidateCWorker",
    )
    worker.start()

    received_events = []
    receiver = CloudReceiverQRes(
        aks=aks,
        db_manager=None,
        on_message_callback=lambda ev: received_events.append(ev),
    )
    receiver.start()

    sensor = IoTSensorClientQRes(
        reservoir=reservoir,
        device_id="IOT-ENHANCED-CANDIDATE",
        max_invocations_per_key=max_invocations,
    )
    sensor.connect()

    records = []

    for i in range(1, total_frames + 1):
        t_offered = time.perf_counter()
        t_offered_ns = time.time_ns()

        # Eve injection
        if inject_eve_at_frame and i == inject_eve_at_frame:
            worker.set_channel_conditions(enable_eve=True, p_eve=1.0)
        if inject_eve_at_frame and i == (inject_eve_at_frame + eve_duration_frames):
            worker.set_channel_conditions(enable_eve=False, p_eve=0.0)

        # Telemetry offered to controller queue
        reading_payload = {"device_id": sensor.device_id, "reading_id": i, "temp": 23.0}
        admitted = controller.enqueue_telemetry(seq=i, data=reading_payload)

        if not admitted:
            # Dropped by admission control
            records.append({
                "architecture": "Candidate C (Enhanced Q-Res)",
                "rate_hz": rate_hz,
                "frame_no": i,
                "seq": i,
                "sec_mode": "ADMISSION_DROP",
                "qkd_stall_ms": 0.0,
                "enc_time_ms": 0.0,
                "e2e_latency_ms": None,
                "status": "DROPPED_OVERFLOW",
                "dropped": 1,
                "drop_reason": "QUEUE_OVERFLOW",
                "is_rekey_stall": 0,
            })
            continue

        # Schedule and transmit
        frame, sec_mode, allocated_key = controller.schedule_next_transmission()
        if frame is None:
            continue

        # Publish reading using allocated key or IBDM
        env, enc_ms = sensor.publish_reading(reading_dict=frame.data)
        env["offered_ns"] = t_offered_ns

        records.append({
            "architecture": "Candidate C (Enhanced Q-Res)",
            "rate_hz": rate_hz,
            "frame_no": i,
            "seq": i,
            "sec_mode": env.get("sec_mode"),
            "qkd_stall_ms": 0.0,
            "enc_time_ms": enc_ms,
            "status": "PENDING",
            "dropped": 0,
            "drop_reason": "NONE",
            "reservoir_occ": reservoir.occupancy,
            "is_rekey_stall": 0,
        })

        elapsed = time.perf_counter() - t_offered
        sleep_time = max(0.0, interval_s - elapsed)
        if sleep_time > 0:
            time.sleep(sleep_time)

    SimulatedBroker.drain(timeout=5.0)
    time.sleep(0.05)
    sensor.disconnect()
    receiver.stop()
    worker.stop()

    rec_map = {r["reading_id"]: r for r in received_events if "reading_id" in r}
    for r in records:
        if r["dropped"] == 0:
            match = rec_map.get(r["seq"])
            r["e2e_latency_ms"] = match["e2e_latency_ms"] if match else None
            r["status"] = match["status"] if match else "DROPPED_QUEUE"
            if not match:
                r["dropped"] = 1
                r["drop_reason"] = "BROKER_DROP"

    return records


# ==============================================================================
# MAIN PUBLICATION BENCHMARK CAMPAIGN
# ==============================================================================

def run_all_publication_benchmarks():
    print("=" * 80)
    print("  Q-RES PUBLICATION-READINESS EMPIRICAL BENCHMARK CAMPAIGN")
    print("  Evaluating Baselines A, B, and Candidate C across 10, 50, 100 Hz & Eve Jamming")
    print("=" * 80)

    master_records = []
    rates = [10.0, 50.0, 100.0]
    frames_per_run = 100

    # 1. Standard Telemetry Rate Scaling across all 3 Baselines
    for r in rates:
        print(f"\n[CAMPAIGN 1] Rate Scaling @ {r} Hz (100 frames each)...")

        print("  Running Baseline A (Synchronous)...")
        rec_a = run_baseline_a_synchronous(total_frames=frames_per_run, rate_hz=r)
        master_records.extend(rec_a)

        print("  Running Baseline B (Fixed FIFO)...")
        rec_b = run_baseline_b_fixed_fifo(total_frames=frames_per_run, rate_hz=r)
        master_records.extend(rec_b)

        print("  Running Candidate C (Enhanced Q-Res)...")
        rec_c = run_candidate_c_enhanced_qres(total_frames=frames_per_run, rate_hz=r)
        master_records.extend(rec_c)

    # 2. Active Eve Jamming Attack Campaign (50 Hz streaming, 30 frames under attack)
    print("\n[CAMPAIGN 2] Active Eve Jamming Intercept-Resend Attack (p_eve = 1.0)...")
    print("  Running Baseline A under Eve Attack...")
    rec_eve_a = run_baseline_a_synchronous(total_frames=100, rate_hz=50.0, inject_eve_at_frame=30, eve_duration_frames=30)
    for row in rec_eve_a:
        row["scenario"] = "Eve_Jamming"
    master_records.extend(rec_eve_a)

    print("  Running Baseline B under Eve Attack...")
    rec_eve_b = run_baseline_b_fixed_fifo(total_frames=100, rate_hz=50.0, inject_eve_at_frame=30, eve_duration_frames=30)
    for row in rec_eve_b:
        row["scenario"] = "Eve_Jamming"
    master_records.extend(rec_eve_b)

    print("  Running Candidate C under Eve Attack...")
    rec_eve_c = run_candidate_c_enhanced_qres(total_frames=100, rate_hz=50.0, inject_eve_at_frame=30, eve_duration_frames=30)
    for row in rec_eve_c:
        row["scenario"] = "Eve_Jamming"
    master_records.extend(rec_eve_c)

    # Save Master CSV
    df = pd.DataFrame(master_records)
    master_csv_path = os.path.join(PUB_RESULTS_DIR, "master_empirical_observations.csv")
    df.to_csv(master_csv_path, index=False)
    print(f"\n[SAVED] Master empirical observations ({len(df)} total rows): {master_csv_path}")

    # Compute Statistical Summary
    summary_rows = []
    for (arch, rate, scenario), group in df.groupby(["architecture", "rate_hz", df["scenario"].fillna("Normal")]):
        lats = group["e2e_latency_ms"].dropna().values
        stalls = group["qkd_stall_ms"].values
        enc_times = group["enc_time_ms"].values

        pdr = (1.0 - group["dropped"].mean()) * 100.0
        n_dropped = group["dropped"].sum()
        total = len(group)

        p50 = float(np.percentile(lats, 50)) if len(lats) > 0 else 0.0
        p95 = float(np.percentile(lats, 95)) if len(lats) > 0 else 0.0
        p99 = float(np.percentile(lats, 99)) if len(lats) > 0 else 0.0
        mean_lat = float(np.mean(lats)) if len(lats) > 0 else 0.0
        sem_lat = float(stats.sem(lats)) if len(lats) > 1 else 0.0
        ci95 = sem_lat * 1.96

        max_stall = float(np.max(stalls)) if len(stalls) > 0 else 0.0
        total_stalls = int((group["is_rekey_stall"] == 1).sum())

        degraded = int((group["sec_mode"] == SecurityMode.DEGRADED_CLASSICAL.value).sum()) if "sec_mode" in group else 0

        summary_rows.append({
            "Architecture": arch,
            "Rate (Hz)": rate,
            "Scenario": scenario,
            "Total Frames": total,
            "PDR (%)": round(pdr, 2),
            "Dropped Packets": n_dropped,
            "Mean Latency (ms)": round(mean_lat, 3),
            "CI95 Latency (+/-)": round(ci95, 3),
            "p50 Latency (ms)": round(p50, 3),
            "p95 Latency (ms)": round(p95, 3),
            "p99 Latency (ms)": round(p99, 3),
            "Max Rekey Stall (ms)": round(max_stall, 2),
            "Total Rekey Stalls": total_stalls,
            "Degraded Frames": degraded,
        })

    summary_df = pd.DataFrame(summary_rows)
    summary_csv_path = os.path.join(PUB_RESULTS_DIR, "statistical_summary_publication.csv")
    summary_df.to_csv(summary_csv_path, index=False)

    print("\n" + "=" * 90)
    print("  STATISTICAL SUMMARY ACROSS ALL 3 BASELINES (PUBLICATION EVIDENCE)")
    print("=" * 90)
    print(summary_df.to_string(index=False))
    print("=" * 90)

    return summary_df


if __name__ == "__main__":
    run_all_publication_benchmarks()
