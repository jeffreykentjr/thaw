#!/usr/bin/env python3
"""Tests for the realized-cadence instrumentation on tools/baselines/_latency_gate.py
and the shared terminal-reward wrapper in _dispatch_reward.py (A2 / A4, issue #184).

Focus:
  - realized inter-dispatch gap recording: at cv=0 the realized mean gap
    equals K exactly (and realized cv == 0);
  - the NOOP_SKIP idle-advance cap: when a finite gate is active the idle
    skip never exceeds the requested gap, so small-K cadence is not floored
    at NOOP_SKIP_TICKS (this de-contaminates the K=10 sweep column);
  - at high cv the realized mean gap EXCEEDS K (left-tail clamp bias) and is
    reported in result_metadata;
  - missed_boundary_redraws counting;
  - K in {None, 0, 1} identical-by-design metadata;
  - terminal_reward_for is guarded and, when the openreward helper is
    available, monotonic in survival_ticks.
"""

from __future__ import annotations

import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
_BASELINES = os.path.join(_HERE, "baselines")
sys.path.insert(0, _ROOT)
sys.path.insert(0, _BASELINES)

from _latency_gate import LatencyGate  # noqa: E402
from _dispatch_reward import (  # noqa: E402
    terminal_reward_for,
    terminal_reward_available,
)

# Mirror the agents' NOOP_SKIP_TICKS constant. Both heuristic_agent.py and
# dp_replay_agent.py use 12; if that changes, these tests should track it.
NOOP_SKIP_TICKS = 12


def _drive_boundary_loop(K, cv=0.0, seed=0, iters=40, idle_indices=None):
    """Emulate the agents' outer loop against the gate.

    Each iteration advances to the next dispatch boundary (honoring the
    gate), then either dispatches (default) or, for iterations in
    `idle_indices`, takes the idle path: on_missed_boundary + advance by the
    CAPPED NOOP skip (min(NOOP_SKIP_TICKS, advance_n_for_skip)). Returns the
    gate plus the list of ticks a dispatch actually landed on.
    """
    idle_indices = set(idle_indices or ())
    gate = LatencyGate(K, cv, seed)
    cur = 0
    dispatch_ticks = []
    for i in range(iters):
        # Walk to the next allowed boundary.
        guard = 0
        while gate.is_gated(cur):
            cur += gate.advance_n_for_skip(cur)
            guard += 1
            assert guard < 10000, "gate failed to release"
        if i in idle_indices:
            gate.on_missed_boundary(cur)
            skip = NOOP_SKIP_TICKS
            if gate.is_active():
                skip = min(skip, gate.advance_n_for_skip(cur))
            cur += max(1, skip)
        else:
            gate.on_dispatch(cur)
            dispatch_ticks.append(cur)
            cur += 1
    return gate, dispatch_ticks


class RealizedGapCv0Test(unittest.TestCase):
    def test_realized_mean_gap_equals_K_for_small_K(self):
        # The headline A2 property: at cv=0 the realized inter-dispatch gap
        # is exactly K for K < NOOP_SKIP_TICKS as well as larger K.
        for K in (2, 5, 10, 20):
            gate, ticks = _drive_boundary_loop(K, cv=0.0, iters=30)
            self.assertGreater(len(ticks), 5)
            self.assertEqual(
                gate.realized_mean_gap(), float(K),
                f"K={K}: realized mean gap should equal K exactly at cv=0",
            )
            self.assertEqual(
                gate.realized_cv(), 0.0,
                f"K={K}: realized cv should be 0 at cv=0",
            )
            # Every recorded gap is exactly K.
            self.assertTrue(all(g == K for g in gate._realized_gaps))


class NoopSkipCapTest(unittest.TestCase):
    """Prove the NOOP_SKIP floor cannot inflate small-K cadence."""

    def test_idle_skip_never_exceeds_requested_gap(self):
        # At an idle boundary, the capped skip equals K (not NOOP_SKIP_TICKS)
        # whenever K < NOOP_SKIP_TICKS. This is the fix that de-contaminates
        # the K=10 column.
        for K in (2, 5, 10):
            gate = LatencyGate(K, 0.0, 0)
            gate.on_dispatch(0)  # next_dispatch_tick = K
            cur = K  # reach the boundary
            gate.on_missed_boundary(cur)  # redraws next = 2K
            capped = min(NOOP_SKIP_TICKS, gate.advance_n_for_skip(cur))
            self.assertEqual(capped, K, f"K={K}: idle skip must be capped to K")

    def test_uncapped_skip_would_miss_the_K_grid(self):
        # Documents the bug the cap fixes: WITHOUT the cap, an idle boundary
        # advances NOOP_SKIP_TICKS=12 and (for K=10) lands a subsequent
        # dispatch off the K grid.
        K = 10
        gate = LatencyGate(K, 0.0, 0)
        gate.on_dispatch(0)  # next = 10
        cur = 10
        gate.on_missed_boundary(cur)  # next = 20
        uncapped_next = cur + NOOP_SKIP_TICKS  # 22 -- past the 20 boundary
        self.assertFalse(gate.is_gated(uncapped_next))
        self.assertNotEqual((uncapped_next - 0) % K, 0)
        # The capped path lands exactly on the grid.
        capped_next = cur + min(NOOP_SKIP_TICKS, gate.advance_n_for_skip(cur))
        self.assertEqual((capped_next - 0) % K, 0)

    def test_realized_gaps_stay_on_K_grid_with_idle_boundaries(self):
        # With the capped idle path mixed into the loop, every realized gap
        # is a multiple of K (missed boundaries stretch by whole K units;
        # nothing is floored to 12).
        K = 10
        gate, ticks = _drive_boundary_loop(
            K, cv=0.0, iters=40, idle_indices={3, 4, 9, 15},
        )
        self.assertGreater(len(ticks), 5)
        for g in gate._realized_gaps:
            self.assertEqual(g % K, 0, f"gap {g} is not a multiple of K={K}")


class RealizedGapHighCvTest(unittest.TestCase):
    def test_high_cv_realized_mean_exceeds_K_and_is_reported(self):
        # The left-tail clamp biases the realized mean ABOVE K and the
        # realized cv BELOW the nominal cv. Both are surfaced in metadata.
        K, cv = 10, 1.0
        gate, ticks = _drive_boundary_loop(K, cv=cv, seed=123, iters=800)
        mean = gate.realized_mean_gap()
        rcv = gate.realized_cv()
        self.assertIsNotNone(mean)
        self.assertGreater(mean, K, "clamp should push realized mean above K")
        self.assertIsNotNone(rcv)
        self.assertLess(rcv, cv, "realized cv should be below nominal cv (bias)")
        meta = gate.result_metadata()
        self.assertEqual(meta["nominal_interval_k"], K)
        self.assertEqual(meta["nominal_jitter_cv"], cv)
        self.assertEqual(meta["realized_mean_gap"], mean)
        self.assertEqual(meta["realized_cv"], rcv)
        # All iterations dispatched -> no missed-boundary redraws.
        self.assertEqual(meta["missed_boundary_redraws"], 0)
        self.assertEqual(meta["realized_dispatch_count"], len(ticks))


class MissedBoundaryTest(unittest.TestCase):
    def test_redraw_counter_only_increments_on_actual_redraw(self):
        gate = LatencyGate(10, 0.0, 0)
        gate.on_dispatch(1)  # next = 11
        gate.on_missed_boundary(5)  # before boundary -> no redraw
        self.assertEqual(gate.missed_boundary_redraws, 0)
        gate.on_missed_boundary(11)  # at boundary -> redraw
        self.assertEqual(gate.missed_boundary_redraws, 1)
        gate.on_missed_boundary(21)  # next boundary -> redraw
        self.assertEqual(gate.missed_boundary_redraws, 2)

    def test_inactive_gate_never_redraws(self):
        gate = LatencyGate(0, 0.0, 0)  # disabled
        gate.on_missed_boundary(0)
        gate.on_missed_boundary(100)
        self.assertEqual(gate.missed_boundary_redraws, 0)


class MetadataIdentityTest(unittest.TestCase):
    def test_k0_and_k1_both_inactive_and_flagged(self):
        for K in (0, 1):
            gate = LatencyGate(K, 0.0, 0)
            meta = gate.result_metadata()
            self.assertFalse(meta["gate_active"], f"K={K} should disable gate")
            self.assertIsNone(meta["nominal_interval_k"])
            self.assertEqual(meta["requested_interval_k"], K)
            self.assertTrue(meta["k0_k1_identical_by_design"])

    def test_metadata_surfaces_seed_default(self):
        # Unset seed defaults to 0 (deterministic reruns); metadata makes it
        # visible so silently-identical cv>0 reruns are diagnosable.
        gate = LatencyGate(10, 0.5, None)
        self.assertEqual(gate.result_metadata()["jitter_seed"], 0)
        gate2 = LatencyGate(10, 0.5, 7)
        self.assertEqual(gate2.result_metadata()["jitter_seed"], 7)

    def test_metadata_shape(self):
        gate = LatencyGate(10, 0.0, 0)
        meta = gate.result_metadata()
        for key in (
            "gate_active", "requested_interval_k", "nominal_interval_k",
            "nominal_jitter_cv", "jitter_seed", "realized_mean_gap",
            "realized_cv", "realized_dispatch_count", "missed_boundary_redraws",
            "rate_limit_skips", "k0_k1_identical_by_design",
        ):
            self.assertIn(key, meta)
        # No dispatches yet -> None for the realized stats.
        self.assertIsNone(meta["realized_mean_gap"])
        self.assertIsNone(meta["realized_cv"])


class TerminalRewardWrapperTest(unittest.TestCase):
    def test_returns_float_and_is_guarded(self):
        # Always returns a float, never raises, regardless of helper
        # availability or missing inputs.
        self.assertIsInstance(terminal_reward_for(5000, 20000), float)
        self.assertEqual(terminal_reward_for(5000, None), 0.0)
        self.assertEqual(terminal_reward_for(None, 20000), 0.0)
        self.assertEqual(terminal_reward_for(0, 0), 0.0)

    def test_monotonic_in_survival_when_available(self):
        if not terminal_reward_available():
            self.skipTest("openreward.reward.compute_terminal_reward unavailable")
        max_ticks = 20000
        low = terminal_reward_for(1000, max_ticks)
        high = terminal_reward_for(19000, max_ticks)
        self.assertGreater(high, low)
        # Contract range is about [-2.5, +7.5]; full survival should be well
        # above the below-threshold value.
        self.assertLessEqual(terminal_reward_for(max_ticks, max_ticks), 7.5 + 1e-6)
        self.assertGreaterEqual(terminal_reward_for(0, max_ticks), -2.5 - 1e-6)


if __name__ == "__main__":
    unittest.main()
