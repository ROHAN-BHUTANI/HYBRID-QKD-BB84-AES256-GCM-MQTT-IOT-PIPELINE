# -*- coding: utf-8 -*-
"""
Module E: Flask Web Dashboard.
Provides a real-time web interface for monitoring:
- Live IoT sensor telemetry
- QKD key agreement status and QBER levels
- MitM tampering alerts and AES-256-GCM verification
- Interactive buttons to trigger BB84 simulation and IoT transmissions
- Dedicated landing page and security operations console
"""
import sys
import os
import time

# Ensure UTF-8 output encoding on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from datetime import datetime, timezone
from flask import Flask, render_template, jsonify, request, send_from_directory, redirect

# Ensure project root is in python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from qkd.bb84 import BB84Simulator
from iot_client.sensor_client import IoTSensorClient
from cloud_receiver.database import DatabaseManager
from cloud_receiver.receiver import CloudReceiver

app = Flask(__name__)
db = DatabaseManager()
qkd_sim = BB84Simulator()

# Global pipeline state
active_key = None
active_receiver = None
active_client = None


def init_pipeline():
    """Initializes the active key and background receiver."""
    global active_key, active_receiver, active_client
    if active_key is None:
        # Run an initial clean BB84 session to establish the shared key
        res = qkd_sim.run(num_qubits=config.NUM_QUBITS, enable_eve=False)
        if res.is_valid and res.alice_key:
            active_key = res.alice_key
            db.log_qkd_session(
                timestamp=datetime.now(timezone.utc).isoformat(),
                num_qubits=res.num_qubits,
                sifted_len=res.sifted_length,
                qber=res.qber,
                threshold=config.QBER_THRESHOLD,
                is_valid=res.is_valid,
                eve_present=res.eve_present,
                exec_ms=res.execution_time_ms,
                key_preview=active_key.hex()[:16] + "..."
            )

    if active_receiver is None:
        active_receiver = CloudReceiver(aes_key=active_key, db_manager=db)
        active_receiver.start()

    if active_client is None:
        active_client = IoTSensorClient(aes_key=active_key)
        active_client.connect()


@app.route("/")
def index():
    """Serves the research landing page introducing the project architecture."""
    init_pipeline()
    return render_template("landing.html")


@app.route("/dashboard")
def live_dashboard():
    """Serves the live cybersecurity operations console and telemetry feed."""
    init_pipeline()
    return render_template("index.html")


@app.route("/index")
@app.route("/index.html")
def redirect_to_dashboard():
    """Maintains backward compatibility with legacy index references."""
    return redirect("/dashboard")


@app.route("/benchmarks/<path:filename>")
def download_benchmark(filename):
    """Securely downloads empirical benchmark CSV datasets."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    benchmarks_dir = os.path.join(project_root, "benchmarks")
    raw_results_dir = os.path.join(project_root, "experiments", "raw_results")

    # Prevent directory traversal attacks
    clean_filename = os.path.basename(filename)
    
    if os.path.isfile(os.path.join(benchmarks_dir, clean_filename)):
        return send_from_directory(benchmarks_dir, clean_filename, as_attachment=True)
    elif os.path.isfile(os.path.join(raw_results_dir, clean_filename)):
        return send_from_directory(raw_results_dir, clean_filename, as_attachment=True)
    else:
        return jsonify({"error": f"Benchmark file '{clean_filename}' not found."}), 404


@app.route("/api/stats")
def get_stats():
    summary = db.get_system_summary()
    latest_qkd = db.get_latest_qkd_session()
    return jsonify({
        "summary": summary,
        "latest_qkd": latest_qkd,
        "active_key_preview": active_key.hex()[:16] + "..." if active_key else "NONE"
    })


@app.route("/api/readings")
def get_readings():
    readings = db.get_recent_readings(limit=25)
    return jsonify(readings)


@app.route("/api/alerts")
def get_alerts():
    alerts = db.get_security_alerts(limit=20)
    return jsonify(alerts)


@app.route("/api/lifecycle")
def get_lifecycle():
    events = db.get_lifecycle_events(limit=25)
    return jsonify(events)


@app.route("/api/qkd_sessions")
def get_qkd_sessions():
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM qkd_sessions ORDER BY id DESC LIMIT 25")
        return jsonify([dict(r) for r in cursor.fetchall()])


@app.route("/api/run_qkd", methods=["POST"])
def run_qkd():
    global active_key
    data = request.get_json() or {}
    enable_eve = bool(data.get("enable_eve", False))
    num_qubits = int(data.get("num_qubits", config.NUM_QUBITS))

    res = qkd_sim.run(num_qubits=num_qubits, enable_eve=enable_eve)
    
    key_preview = ""
    if res.is_valid and res.alice_key:
        active_key = res.alice_key
        if active_receiver:
            active_receiver.set_key(active_key)
        if active_client:
            active_client.set_key(active_key)
        key_preview = active_key.hex()[:16] + "..."

    db.log_qkd_session(
        timestamp=datetime.now(timezone.utc).isoformat(),
        num_qubits=res.num_qubits,
        sifted_len=res.sifted_length,
        qber=res.qber,
        threshold=config.QBER_THRESHOLD,
        is_valid=res.is_valid,
        eve_present=res.eve_present,
        exec_ms=res.execution_time_ms,
        key_preview=key_preview
    )

    return jsonify({
        "success": True,
        "is_valid": res.is_valid,
        "qber": round(res.qber, 4),
        "threshold": config.QBER_THRESHOLD,
        "eve_present": res.eve_present,
        "num_qubits": res.num_qubits,
        "sifted_length": res.sifted_length,
        "remaining_length": res.remaining_length,
        "execution_time_ms": round(res.execution_time_ms, 2),
        "key_preview": key_preview
    })


@app.route("/api/send_reading", methods=["POST"])
def send_reading():
    init_pipeline()
    data = request.get_json() or {}
    tamper = bool(data.get("tamper", False))

    if not active_client or not active_key:
        return jsonify({"success": False, "error": "Pipeline key not established"}), 400

    envelope, enc_ms = active_client.publish_reading(tamper=tamper)
    # Allow simulated queue to dispatch
    time.sleep(0.05)

    return jsonify({
        "success": True,
        "tampered": tamper,
        "encryption_time_ms": round(enc_ms, 4),
        "envelope_preview": {
            "nonce": envelope["nonce"],
            "tag": envelope["tag"],
            "ciphertext_len": len(envelope["ciphertext"])
        }
    })


# ------------------------------------------------------------------------------
# Q-Res Architecture Subsystem Integration (Milestone 8)
# ------------------------------------------------------------------------------
qres_reservoir = None
qres_aks = None
qres_rate_ctrl = None
qres_worker = None
qres_sensor = None


def init_qres_subsystem():
    global qres_reservoir, qres_aks, qres_rate_ctrl, qres_worker, qres_sensor
    if qres_reservoir is None:
        from qkd.reservoir import QuantumKeyReservoir
        from qkd.rate_controller import AdaptiveRateController
        from cloud_receiver.aks import AssociativeKeyStore
        from qkd.async_worker import AsyncQKDWorker
        from iot_client.sensor_qres import IoTSensorClientQRes

        qres_reservoir = QuantumKeyReservoir(capacity=20, b_low=3, b_high=15)
        qres_rate_ctrl = AdaptiveRateController(base_b_low=3, base_b_high=15, max_capacity=20)
        qres_aks = AssociativeKeyStore(max_retained_epochs=50)

        def on_worker_key(rec):
            qres_aks.register_key(rec.epoch, rec.key_id, rec.key_bytes)
            qres_rate_ctrl.record_key_generation()

        qres_worker = AsyncQKDWorker(
            reservoir=qres_reservoir,
            key_delivery_callback=on_worker_key,
            worker_id="DashboardWorker",
        )
        qres_worker.start()

        qres_sensor = IoTSensorClientQRes(
            reservoir=qres_reservoir,
            device_id="IOT-DASHBOARD-QRES",
            rate_controller=qres_rate_ctrl,
        )


@app.route("/api/qres/metrics")
def get_qres_metrics():
    """Exposes real-time Q-Res reservoir, rate controller, and worker telemetry."""
    init_qres_subsystem()
    res_m = qres_reservoir.get_metrics()
    rate_m = qres_rate_ctrl.get_metrics()
    aks_m = qres_aks.get_metrics()
    worker_m = qres_worker.get_metrics()
    sensor_m = qres_sensor.get_metrics() if qres_sensor else {}

    return jsonify({
        "status": "OPERATIONAL",
        "reservoir": res_m,
        "rate_controller": rate_m,
        "aks": aks_m,
        "worker": worker_m,
        "sensor": sensor_m,
    })


if __name__ == "__main__":
    init_pipeline()
    print(f"Starting Flask Dashboard on http://{config.DASHBOARD_HOST}:{config.DASHBOARD_PORT}")
    app.run(host=config.DASHBOARD_HOST, port=config.DASHBOARD_PORT, debug=False)
