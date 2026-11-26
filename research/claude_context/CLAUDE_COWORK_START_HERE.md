# Claude Co-Work: Start Here & Onboarding Guide

## 1. Welcome & Immediate Context

Welcome to the **Q-Res** research and engineering repository!
This document is designed to get you productive immediately in a Claude Co-work or remote research session.

### Repository Coordinates:
- **Repository:** `ROHAN-BHUTANI/HYBRID-BB84-AES256-GCM-MQTT-IOT-PIPELINE`
- **Active Branch:** `verification/publication-readiness`
- **Language / Runtime:** Python 3.12.10 (AMD64)
- **Primary Dependencies:** `qiskit`, `qiskit-aer`, `pycryptodome`, `paho-mqtt`, `flask`, `pytest`, `pandas`, `matplotlib`, `scipy`

---

## 2. Where Things Stand Right Now

1. **Working & Verified Base:**
   - 89 of 93 tests are passing (`4` skipped when external Mosquitto daemon is offline).
   - Zero test failures, zero test errors.
   - Run verification command:
     ```powershell
     python -m pytest tests/ -v
     ```
2. **Audited & Validated Experimental Testbed:**
   - A 72-run empirical benchmark campaign has been executed and preserved in:
     `experiments/qres/final_validated_experiments/`
   - Generated dataset: `master_empirical_observations.csv` (2,160 rows $\times$ 23 columns).
   - Statistical summary: `statistical_summary.csv` (36 rows $\times$ 20 columns).
   - Verified plots: Latency CDF, PDR vs. DDR, and Eve jamming recovery curves.
3. **Resolved Defects:**
   - Fixed the critical key double-popping defect where the deadline controller consumed a key and discarded it before telemetry encryption.
   - Added 3 regression tests in `tests/unit/test_qres_unit.py`.
   - Hardened `SimulatedBroker` against race conditions during queue draining.

---

## 3. Recommended Workflow for Claude Co-Work

### Phase 1: Literature Validation (Do First!)
- **Goal:** Independently verify whether the proposed research direction is genuinely novel.
- **Reference:** Read `research/claude_context/RESEARCH_DIRECTION_PROVISIONAL.md`.
- **Search Queries:**
  - "scarce quantum key distribution allocation IoT"
  - "Age of Information QKD reservoir"
  - "deadline-constrained key management MQTT"
- **Expected Deliverable:** A prior-art matrix confirming whether the multi-stream AoI/quota allocation formulation is publishable.

### Phase 2: Mathematical Formulation
- If the literature survey confirms novelty, formally specify:
  - Multi-stream priority queuing model.
  - Lyapunov drift-plus-penalty or CMDP key allocation policy.
  - Proof of queue stability and bounded AoI.

### Phase 3: Minimal Testbed Extension
- Extend `iot_client/sensor_qres.py` to support multi-stream packet generation ($S_{\text{crit}}, S_{\text{rout}}, S_{\text{bulk}}$).
- Implement the multi-stream scheduler in `qkd/deadline_controller.py`.
- Run automated benchmarks to measure AoI reduction and PDR under key starvation.

---

## 4. Key Rules of Engagement

- **Do NOT manufacture novelty claims.**
- **Do NOT claim that Qiskit Aer simulation is real optical hardware.**
- **Do NOT weaken cryptographic safeguards or bypass AAD verification.**
- **Do NOT delete backups or force-push to git.**
- Maintain clean, reproducible code and test coverage for every new module.
