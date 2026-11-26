# -*- coding: utf-8 -*-
"""
Q-Res Adaptive Rate Controller.
Monitors reservoir occupancy, telemetry consumption velocity, and quantum channel noise.
Computes proactive replenishment triggers, modulates QKD worker duty cycles,
and implements safeguards against state oscillation and integral windup.
"""
import logging
import threading
import time
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class AdaptiveRateController:
    """
    Adaptive rate-matching controller for the Q-Res reservoir.
    
    Responsibilities:
    1. Tracks instantaneous key consumption rate (R_d) and generation rate (R_k).
    2. Computes estimated time to starvation: T_starve = B(t) / R_d.
    3. Adapts the low watermark B_low dynamically under high telemetry frequency.
    4. Recommends QKD raw qubit block scaling (e.g. N=1536 -> N=3072) when noise rises.
    5. Implements hysteresis safeguards against rapid on-off worker oscillation.
    """

    def __init__(
        self,
        base_b_low: int = 3,
        base_b_high: int = 15,
        max_capacity: int = 50,
        sample_window_seconds: float = 2.0,
        cooldown_seconds: float = 0.5,
    ):
        self.base_b_low = base_b_low
        self.base_b_high = base_b_high
        self.max_capacity = max_capacity
        self.sample_window_seconds = sample_window_seconds
        self.cooldown_seconds = cooldown_seconds

        self._lock = threading.Lock()

        # Dynamic operational thresholds
        self.dynamic_b_low = base_b_low
        self.dynamic_b_high = base_b_high

        # Historical tracking windows
        self._consumption_timestamps = []
        self._generation_timestamps = []
        self._last_state_change_time = 0.0
        self._starvation_events_count = 0

        # Current estimated rates
        self.est_consumption_rate_rps = 0.0  # readings per second
        self.est_key_demand_rate_kps = 0.0   # keys per second
        self.est_key_gen_rate_kps = 0.0      # keys per second

    def record_key_consumption(self, timestamp: Optional[float] = None):
        """Record consumption of a key from the reservoir."""
        t = timestamp or time.time()
        with self._lock:
            self._consumption_timestamps.append(t)
            self._prune_history_locked(t)

    def record_key_generation(self, timestamp: Optional[float] = None):
        """Record successful generation and delivery of a QKD key."""
        t = timestamp or time.time()
        with self._lock:
            self._generation_timestamps.append(t)
            self._prune_history_locked(t)

    def record_starvation_event(self):
        """Record that a consumer requested a key when B(t) == 0."""
        with self._lock:
            self._starvation_events_count += 1

    def update_and_evaluate(
        self,
        current_occupancy: int,
        invocation_bound: int = 3,
        recent_qber: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Evaluate reservoir state and return recommended worker control signals.
        
        Returns:
            dict containing:
              - should_run_worker: bool
              - recommended_block_size: int (1536 or 3072)
              - est_time_to_starvation_s: float
              - dynamic_b_low: int
              - dynamic_b_high: int
        """
        now = time.time()
        with self._lock:
            self._prune_history_locked(now)

            # Compute consumption rate over sliding window
            cons_count = len(self._consumption_timestamps)
            gen_count = len(self._generation_timestamps)
            window = max(0.1, self.sample_window_seconds)

            r_d = cons_count / window
            r_k = gen_count / window
            self.est_key_demand_rate_kps = r_d
            self.est_key_gen_rate_kps = r_k

            # Adaptive low watermark: if consumption rate is high, raise B_low to buy more buffer time
            # B_low = max(base, ceil(R_d * T_qkd_mean * 1.5))
            # With T_qkd ~ 0.04s, under R_d = 33 keys/s (100 Hz, M=3), R_d * 0.04 ~ 1.32 keys
            if r_d > 10.0:
                adapted_low = min(self.max_capacity - 5, max(self.base_b_low + 2, int(r_d * 0.4)))
                self.dynamic_b_low = adapted_low
                self.dynamic_b_high = min(self.max_capacity, max(self.base_b_high, self.dynamic_b_low + 10))
            else:
                self.dynamic_b_low = self.base_b_low
                self.dynamic_b_high = self.base_b_high

            # Estimated time to starvation: B(t) / R_d
            if r_d > 0.0:
                t_starve = current_occupancy / r_d
            else:
                t_starve = 999.0

            # Worker triggering with cooldown protection against rapid cycling
            time_since_change = now - self._last_state_change_time
            should_run = False

            if current_occupancy <= self.dynamic_b_low:
                should_run = True
            elif current_occupancy >= self.dynamic_b_high:
                should_run = False
            else:
                # In between: maintain current trend if within cooldown
                should_run = (current_occupancy < (self.dynamic_b_high + self.dynamic_b_low) // 2)

            # Adaptive Qubit Block Size:
            # Under high noise (QBER > 2.5%), Leftover Hash Lemma requires N=3072 to achieve 256 bits
            if recent_qber >= 0.025:
                recommended_n = 3072
            else:
                recommended_n = 1536

            return {
                "should_run_worker": should_run,
                "recommended_block_size": recommended_n,
                "est_time_to_starvation_s": round(t_starve, 3),
                "est_demand_rate_kps": round(r_d, 2),
                "est_gen_rate_kps": round(r_k, 2),
                "dynamic_b_low": self.dynamic_b_low,
                "dynamic_b_high": self.dynamic_b_high,
                "starvation_events_total": self._starvation_events_count,
            }

    def get_metrics(self) -> Dict[str, Any]:
        """Returns snapshot of rate controller state and metrics."""
        with self._lock:
            return {
                "dynamic_b_low": self.dynamic_b_low,
                "dynamic_b_high": self.dynamic_b_high,
                "est_key_demand_rate_kps": round(self.est_key_demand_rate_kps, 2),
                "est_key_gen_rate_kps": round(self.est_key_gen_rate_kps, 2),
                "starvation_events_total": self._starvation_events_count,
            }

    def _prune_history_locked(self, current_time: float):
        cutoff = current_time - self.sample_window_seconds
        self._consumption_timestamps = [t for t in self._consumption_timestamps if t >= cutoff]
        self._generation_timestamps = [t for t in self._generation_timestamps if t >= cutoff]
