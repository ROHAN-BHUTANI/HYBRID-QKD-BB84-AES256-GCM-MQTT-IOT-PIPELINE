# Known Issues and Open Architectural Decisions

## 1. Known Technical Issues & Edge Cases

### 1.1 In-Process Queue vs. Live Mosquitto Integration
- **Current State:** The repository supports both `broker/broker_bridge.py` (in-process thread-safe simulated broker) and live Mosquitto daemon.
- **Issue:** In environments without a running Mosquitto service, 4 integration tests in `tests/integration/test_key_lifecycle.py` are skipped (`@pytest.mark.skipif`).
- **Impact:** Not a test failure; tests pass completely in CI/CD when Mosquitto is active. However, automated benchmarks run on the in-process bridge for total determinism.

### 1.2 Qiskit Aer Simulation Overhead
- **Current State:** Generating quantum keys involves full state vector and unitary circuit simulations in Qiskit Aer (`AerSimulator`).
- **Issue:** Running multiple concurrent QKD sessions introduces CPU load, scaling with qubit count ($N=1536$ or $N=3072$).
- **Mitigation:** The background worker (`AsyncQKDWorker`) offloads circuit execution to a dedicated thread with a replenishment throttle to prevent core starvation.

### 1.3 Windows OpenMP / DLL Handling
- **Current State:** On Windows environments with Python 3.12, rapid subshell relaunching can occasionally trigger OpenMP runtime conflicts (`controller_wrappers`).
- **Mitigation:** Subprocesses must be spawned cleanly; pytest runs in a single process without conflict.

---

## 2. Open Architectural & Engineering Decisions

### 2.1 Multi-Stream Architecture Transition
- **Context:** The current Q-Res prototype implements a single unified sensor publisher (`sensor_qres.py`) with a single deadline queue.
- **Decision Needed:** How should the multi-stream extension be structured?
  - *Option A:* Extend `sensor_qres.py` to maintain multiple priority queues internally and expose a multi-topic MQTT interface.
  - *Option B:* Deploy multiple independent sensor client instances communicating with a shared local reservoir service over IPC/Unix domain sockets.
  - *Recommendation:* Option A is significantly cleaner, more deterministic, and avoids IPC latency in experimental testbeds.

### 2.2 Formal Policy Enforcement: Strict vs. Degraded
- **Context:** Applications have diverging security-availability requirements.
- **Decision Needed:** Should stream security policy be statically defined at deployment or dynamically renegotiable?
  - *Current Status:* Policy is statically configured per controller instance (`SystemPolicy.STRICT_QUANTUM` vs `SystemPolicy.AVAILABILITY_ORIENTED`).
  - *Recommendation:* Keep static per stream to avoid complex meta-policy attack vectors.

### 2.3 Publication Target Selection
- **Context:** Deciding the most appropriate journal/conference venue for the final paper.
- **Candidate Venues:**
  - *IEEE Internet of Things Journal (IoT-J):* Focus on systems implementation, network latency, packet delivery, and IoT constraints. Highly suitable.
  - *IEEE Transactions on Information Forensics and Security (TIFS):* Requires heavy cryptographic proofs; less suitable given simulation nature of quantum layer.
  - *IEEE Transactions on Dependable and Secure Computing (TDSC):* Excellent fit for resilience against jamming/eavesdropping and systems security.
  - *Recommendation:* Target IEEE IoT-J or IEEE Access with a sharp systems focus on scarce entropy management.
