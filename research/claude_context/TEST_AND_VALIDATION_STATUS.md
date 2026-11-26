# Test and Validation Status

## 1. Test Suite Overview & Verification Results

The repository features an automated test suite executed via `pytest`.

- **Total Tests Collected:** 93 items
- **Passed:** 89 passed
- **Skipped:** 4 skipped (conditional on external Mosquitto daemon running on `localhost:1883`)
- **Failed:** 0
- **Errors:** 0
- **Process Exit Code:** `0` (Success)
- **Execution Duration:** ~38.36 seconds
- **Command to Reproduce:**
  ```powershell
  python -m pytest tests/ -v
  ```

---

## 2. Granular Breakdown by Test Suite

### 2.1 Unit Tests (31 Collected, 31 Passed)

1. **`tests/unit/test_crypto.py` (3 tests — PASSED):**
   - `test_encrypt_decrypt_roundtrip`: Validates AES-256-GCM symmetric round-trip correctness.
   - `test_nonce_size_and_uniqueness`: Validates 96-bit (12-byte) initialization vectors and strict uniqueness.
   - `test_invalid_key_size`: Verifies that key sizes other than 256 bits (32 bytes) are strictly rejected.

2. **`tests/unit/test_qkd.py` (8 tests — PASSED):**
   - `test_alice_state_prep`: Verifies Alice's qubit state generation across rectilinear and diagonal bases.
   - `test_bob_measurement`: Verifies Bob's randomized measurement operator application.
   - `test_sifting_engine`: Validates basis matching and deterministic bit extraction.
   - `test_qber_estimator`: Confirms error rate sampling and accuracy against known noise injection.
   - `test_information_reconciler`: Validates 4-pass Cascade parity trees and iterative error correction.
   - `test_privacy_amplifier`: Confirms Toeplitz hash output uniformity and length reduction ($256$ bits).
   - `test_bb84_simulator_clean`: Confirms end-to-end simulated QKD execution without Eve (QBER $< 2\%$, key produced).
   - `test_bb84_simulator_with_eve`: Confirms Eve intercept-resend attack triggers QBER $> 11\%$ abort condition.

3. **`tests/unit/test_qres_unit.py` (20 tests — PASSED):**
   - *Data Models & Lifecycle (5 tests):* `test_key_record_initialization`, `test_valid_state_transitions`, `test_invalid_state_transitions_rejected`, `test_consumed_is_terminal`, `test_expiration_check`.
   - *QuantumKeyReservoir (6 tests):* `test_push_and_pop_atomic_fifo`, `test_duplicate_key_id_strictly_rejected`, `test_capacity_bounding`, `test_watermark_flags`, `test_expired_key_purged_on_pop`, `test_concurrent_producers_and_consumers`.
   - *AssociativeKeyStore (4 tests):* `test_o1_lookup_success`, `test_unknown_key_returns_none_instantly`, `test_bounded_epoch_pruning`, `test_ibdm_degraded_key_derivation`.
   - *AdaptiveRateController (2 tests):* `test_rate_controller_watermark_adaptation`, `test_controller_recommends_n3072_under_noise`.
   - *Regression & Policy Tests (3 tests):*
     - `test_key_double_popping_regression`: Verifies that `schedule_next_transmission()` allocates key material without duplicate consumption by subsequent benchmark loops.
     - `test_strict_quantum_policy_rejects_classical_degradation`: Verifies that under `STRICT_QUANTUM` policy, reservoir starvation yields dropped packets rather than unauthorized IBDM fallback.
     - `test_sensor_uses_allocated_key_without_reservoir_pop`: Confirms sensor publisher uses controller-provided key rather than independently popping from the reservoir.

---

### 2.2 Integration Tests (45 Collected, 41 Passed, 4 Skipped)

1. **`tests/integration/test_flask_dashboard.py` (10 tests — PASSED):**
   - Validates web console endpoints, JSON APIs (`/api/stats`, `/api/readings`, `/api/alerts`, `/api/lifecycle`, `/api/qkd_sessions`), and benchmark download routes.

2. **`tests/integration/test_key_lifecycle.py` (26 tests — 22 PASSED, 4 SKIPPED):**
   - Validates baseline rekeying triggers, receiver key synchronization, old key retirement, concurrent publisher handling, persistence to SQLite, and anti-replay across key rollover.
   - *Skipped Tests:* Tests requiring a live TCP Mosquitto daemon on port 1883 skip gracefully with `@pytest.mark.skipif` when no daemon is listening.

3. **`tests/integration/test_qres_integration.py` (9 tests — PASSED):**
   - Tests continuous asynchronous Q-Res pipeline, background QKD worker replenishment, associative receiver out-of-order frame resolution, and continuous telemetry streaming with key rollover under simulated broker transport.

---

### 2.3 Security Tests (17 Collected, 17 Passed)

1. **`tests/security/test_security.py` (6 tests — PASSED):**
   - Validates resistance against ciphertext tampering, nonce tampering, authentication tag bit-flips, wrong key decryption, anti-replay sliding window, and stale sequence number rejection.

2. **`tests/security/test_qres_security.py` (11 tests — PASSED):**
   - `test_tampered_ciphertext_rejected`: AES-GCM MAC verification rejects modified ciphertext.
   - `test_replay_attack_rejected`: Receiver sequence tracker drops replayed frames.
   - `test_forged_or_unknown_key_id_rejected_without_trial_decryption`: Unknown `key_id` drops packet without executing AES decryption routines (prevents timing side-channels).
   - `test_key_distribution_rejects_unauthenticated_client`: Control-plane key distribution rejects handshake without valid HMAC authentication.
   - `test_nonce_uniqueness_across_consecutive_encryptions`: Cryptographic proof of nonce uniqueness.
   - `test_tampered_aad_metadata_rejected`: Tampering with `key_id`, `seq_no`, or `telemetry_ts` in AAD causes immediate MAC failure.
   - `test_control_plane_replay_rejected`: Control-plane rekey messages reject stale timestamps or replayed nonces.
   - `test_duplicate_key_proposal_rejected`: Reservoir rejects already installed key IDs.
   - `test_publisher_restart_sequence_continuity`: Sequence state persists across restarts.
   - `test_expired_root_key_blocks_ibdm`: Expired root key halts classical key derivation.
   - `test_deadline_controller_bounded_queue_and_pruning`: Bounded memory usage under prolonged broker stalls.
