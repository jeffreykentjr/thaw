"""Unit tests for tools/baselines/_latency_gate.py and _dispatch_reward.py.

Locks in the contract that:
- K=None / K<=1 disables the gate.
- cv=0 produces gap = K deterministically.
- cv>0 produces a Gaussian distribution around K, clamped >= 1.
- Same seed -> same gap sequence (reproducible).
- on_dispatch updates next boundary; on_missed_boundary advances when
  cur_tick is at-or-past boundary.
- Tick-aligned dispatches at K=10 cv=0 land on {1, 11, 21, ...}.
- emit_dispatch_events fires per-action rewards consistent with what
  openreward.server.step() emits at dispatch time.
"""

import os
import statistics
import sys
import unittest

# Ensure tools/baselines/ and the project root are on the path so
# `from openreward.reward import ...` works (used transitively by
# _dispatch_reward).
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
sys.path.insert(0, _ROOT)
sys.path.insert(0, _HERE)

from _latency_gate import LatencyGate, PerAgentLatencyGate
from _dispatch_reward import emit_dispatch_events
from openreward.reward import (
    GATHER_REWARD,
    PROCESS_REWARD,
    DEPOSIT_REWARD,
    ACTION_FAILURE_PENALTY,
    INTERRUPT_PENALTY,
)


class GateInactiveTest(unittest.TestCase):
    def test_K_none_disables_gate(self):
        gate = LatencyGate(interval_K=None, jitter_cv=0.0, seed=0)
        self.assertFalse(gate.is_active())
        self.assertFalse(gate.is_gated(0))
        self.assertFalse(gate.is_gated(100))
        self.assertEqual(gate.draw_gap(), 1)

    def test_K_zero_disables_gate(self):
        gate = LatencyGate(interval_K=0, jitter_cv=0.0, seed=0)
        self.assertFalse(gate.is_active())
        self.assertFalse(gate.is_gated(0))

    def test_K_one_disables_gate(self):
        gate = LatencyGate(interval_K=1, jitter_cv=0.0, seed=0)
        self.assertFalse(gate.is_active())

    def test_inactive_callbacks_are_noops(self):
        gate = LatencyGate(interval_K=None, jitter_cv=0.0, seed=0)
        gate.on_dispatch(5)
        gate.on_missed_boundary(10)
        self.assertEqual(gate.next_dispatch_tick, 0)


class DeterministicGapTest(unittest.TestCase):
    def test_cv_zero_gives_exact_K(self):
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        for _ in range(50):
            self.assertEqual(gate.draw_gap(), 10)

    def test_cv_zero_dispatch_aligned_to_K(self):
        # At K=10 cv=0, dispatches at ticks 1, 11, 21, ... should result
        # in next_dispatch_tick = (1+10), (11+10), (21+10), ...
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        gate.on_dispatch(1)
        self.assertEqual(gate.next_dispatch_tick, 11)
        gate.on_dispatch(11)
        self.assertEqual(gate.next_dispatch_tick, 21)
        gate.on_dispatch(21)
        self.assertEqual(gate.next_dispatch_tick, 31)


class JitterTest(unittest.TestCase):
    def test_cv_positive_samples_around_K(self):
        K = 20
        cv = 0.25
        gate = LatencyGate(interval_K=K, jitter_cv=cv, seed=42)
        samples = [gate.draw_gap() for _ in range(2000)]
        # All clamped >= 1.
        self.assertTrue(all(g >= 1 for g in samples))
        # Mean within 1 tick of K (large sample so SE on mean is small).
        self.assertAlmostEqual(statistics.mean(samples), K, delta=1.0)
        # std close to cv*K (allow 20% slack for clamping + rounding).
        expected_std = cv * K
        actual_std = statistics.stdev(samples)
        self.assertAlmostEqual(actual_std, expected_std, delta=expected_std * 0.2)

    def test_cv_high_clamps_to_one(self):
        # cv=2.0 with K=5 means N(5, 100) -> ~30% of samples land below
        # 0 and get clamped to 1. Verify the clamp fires.
        gate = LatencyGate(interval_K=5, jitter_cv=2.0, seed=0)
        samples = [gate.draw_gap() for _ in range(500)]
        clamped = sum(1 for g in samples if g == 1)
        self.assertGreater(clamped, 50, "clamp should fire on substantial fraction")


class ReproducibilityTest(unittest.TestCase):
    def test_same_seed_same_sequence(self):
        a = LatencyGate(interval_K=10, jitter_cv=0.5, seed=7)
        b = LatencyGate(interval_K=10, jitter_cv=0.5, seed=7)
        for _ in range(100):
            self.assertEqual(a.draw_gap(), b.draw_gap())

    def test_different_seeds_different_sequence(self):
        a = LatencyGate(interval_K=10, jitter_cv=0.5, seed=0)
        b = LatencyGate(interval_K=10, jitter_cv=0.5, seed=1)
        a_samples = [a.draw_gap() for _ in range(20)]
        b_samples = [b.draw_gap() for _ in range(20)]
        self.assertNotEqual(a_samples, b_samples)


class GatingTest(unittest.TestCase):
    def test_is_gated_before_boundary(self):
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        gate.on_dispatch(1)  # next_dispatch = 11
        self.assertTrue(gate.is_gated(2))
        self.assertTrue(gate.is_gated(10))
        self.assertFalse(gate.is_gated(11))
        self.assertFalse(gate.is_gated(15))

    def test_advance_n_for_skip(self):
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        gate.on_dispatch(1)
        # cur_tick=2, next=11 -> skip 9
        self.assertEqual(gate.advance_n_for_skip(2), 9)
        self.assertEqual(gate.advance_n_for_skip(10), 1)
        # already past -> max(1, ...)
        self.assertEqual(gate.advance_n_for_skip(11), 1)

    def test_missed_boundary_bumps(self):
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        gate.on_dispatch(1)  # next=11
        # cur_tick=11 with no dispatch -> bump to 21
        gate.on_missed_boundary(11)
        self.assertEqual(gate.next_dispatch_tick, 21)
        # before boundary -> no-op
        gate.on_missed_boundary(15)
        self.assertEqual(gate.next_dispatch_tick, 21)
        gate.on_missed_boundary(21)
        self.assertEqual(gate.next_dispatch_tick, 31)


class TickAlignmentScenarioTest(unittest.TestCase):
    """End-to-end: simulate dispatching every K ticks deterministically."""

    def test_K_10_dispatch_sequence(self):
        gate = LatencyGate(interval_K=10, jitter_cv=0.0, seed=0)
        dispatches = []
        cur = 1
        for _ in range(5):
            self.assertFalse(gate.is_gated(cur))
            dispatches.append(cur)
            gate.on_dispatch(cur)
            cur = gate.next_dispatch_tick
        self.assertEqual(dispatches, [1, 11, 21, 31, 41])

    def test_K_2_dispatch_sequence(self):
        gate = LatencyGate(interval_K=2, jitter_cv=0.0, seed=0)
        dispatches = []
        cur = 1
        for _ in range(6):
            dispatches.append(cur)
            gate.on_dispatch(cur)
            cur = gate.next_dispatch_tick
        self.assertEqual(dispatches, [1, 3, 5, 7, 9, 11])


class PerAgentGateTest(unittest.TestCase):
    def test_each_agent_has_an_independent_k_budget(self):
        gate = PerAgentLatencyGate(10, 0.0, seed=7, agent_count=2)
        gate.on_dispatch(1, 0)
        self.assertTrue(gate.is_gated(2, 0))
        self.assertFalse(gate.is_gated(2, 1))
        gate.on_dispatch(2, 1)
        self.assertTrue(gate.all_gated(3, [0, 1]))
        self.assertEqual(gate.advance_n_for_skip(3, [0, 1]), 8)

    def test_metadata_reports_per_agent_realized_gaps(self):
        gate = PerAgentLatencyGate(5, 0.0, seed=3, agent_count=2)
        gate.on_dispatch(1, 0)
        gate.on_dispatch(2, 1)
        gate.on_dispatch(6, 0)
        gate.on_dispatch(7, 1)
        metadata = gate.result_metadata()
        self.assertEqual(metadata["scope"], "per_agent")
        self.assertEqual(metadata["realized_mean_gap"], 5.0)
        self.assertEqual(metadata["per_agent"]["0"]["realized_mean_gap"], 5.0)
        self.assertEqual(metadata["per_agent"]["1"]["realized_mean_gap"], 5.0)
        self.assertNotEqual(
            metadata["per_agent"]["0"]["jitter_seed"],
            metadata["per_agent"]["1"]["jitter_seed"],
        )


def _bs(thermal=50.0, power=50.0, biofilter=50.0):
    return {
        "thermal": {"buffer": thermal, "buffer_max": 100.0},
        "power": {"buffer": power, "buffer_max": 100.0},
        "biofilter": {"buffer": biofilter, "buffer_max": 100.0},
    }


def _slot(item_type, qty):
    return {"item_type": item_type, "quantity": qty}


def _obs(inventory=None, base_status=None, lao_action=None, lao_result=None):
    """Minimal observation dict that the dispatch-reward helpers consume."""
    if inventory is None:
        inventory = []
    if base_status is None:
        base_status = _bs()
    lao = None
    if lao_action is not None:
        lao = {
            "action_executed": {"action_type": lao_action},
            "result": lao_result,
        }
    return {
        "self_state": {"inventory": inventory},
        "base_status": base_status,
        "last_action_outcome": lao,
    }


class EmitDispatchEventsTest(unittest.TestCase):
    """End-to-end sanity for tools/baselines/_dispatch_reward.py.

    Mirrors the K-parity smoke check (heuristic / dp_replay reward goes from
    "dropping process events" pre-migration to "all events credited" post-
    migration) but at unit-test granularity. Catches regressions in
    emit_dispatch_events without spinning up a sim subprocess.
    """

    def test_gather_dispatch_with_started_emits_gather_reward(self):
        prev = _obs()
        curr = _obs(lao_action="gather", lao_result="started")
        total, events = emit_dispatch_events(
            requested="gather",
            agent_id=0,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, GATHER_REWARD)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["kind"], "gather")
        self.assertEqual(events[0]["agent_id"], 0)

    def test_process_dispatch_with_started_emits_process_reward(self):
        prev = _obs()
        curr = _obs(lao_action="process", lao_result="started")
        total, events = emit_dispatch_events(
            requested="process",
            agent_id=1,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, PROCESS_REWARD)
        self.assertEqual(events[0]["kind"], "process")
        self.assertEqual(events[0]["agent_id"], 1)

    def test_failed_precondition_emits_action_failure_penalty(self):
        prev = _obs()
        curr = _obs(lao_action="gather", lao_result="failed_precondition")
        total, events = emit_dispatch_events(
            requested="gather",
            agent_id=0,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, ACTION_FAILURE_PENALTY)
        self.assertEqual(events[0]["kind"], "action_failure")

    def test_deposit_success_with_buffer_increase_emits_deposit_reward(self):
        # Agent deposits 10 HeatCells; thermal buffer goes 50 -> 60. Full
        # fraction (10 landed / 10 intended) -> DEPOSIT_REWARD per agent.
        prev = _obs(
            inventory=[_slot("HeatCell", 10), None],
            base_status=_bs(thermal=50.0),
        )
        curr = _obs(
            inventory=[None, None],
            base_status=_bs(thermal=60.0),
            lao_action="deposit",
            lao_result="success",
        )
        total, events = emit_dispatch_events(
            requested="deposit",
            agent_id=2,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, DEPOSIT_REWARD, places=6)
        self.assertEqual(events[0]["kind"], "deposit")

    def test_deposit_success_with_no_buffer_increase_credits_zero(self):
        # Buffer didn't move (full or rejected). Should land 0 reward.
        prev = _obs(
            inventory=[_slot("HeatCell", 10), None],
            base_status=_bs(thermal=100.0),
        )
        curr = _obs(
            inventory=[None, None],
            base_status=_bs(thermal=100.0),
            lao_action="deposit",
            lao_result="success",
        )
        total, _ = emit_dispatch_events(
            requested="deposit",
            agent_id=0,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertEqual(total, 0.0)

    def test_pending_continuation_returns_zero(self):
        # `pending` means a multi-tick continuation tick. Per
        # emit_dispatch_reward semantics this fires no event.
        curr = _obs(lao_action="gather", lao_result="pending")
        total, events = emit_dispatch_events(
            requested="gather",
            agent_id=0,
            agent_prev_obs=_obs(),
            agent_curr_obs=curr,
        )
        self.assertEqual(total, 0.0)
        self.assertEqual(events, [])

    def test_interrupt_fires_when_prev_was_in_flight(self):
        # Agent had a started gather; the new dispatch cancels it. The sim now
        # reports the cancellation authoritatively via an "interrupted"
        # ActionResult on this tick (openreward keys the penalty off that
        # signal, not the previous new_result == "started" heuristic). On the
        # interrupt tick only the interrupt penalty fires; the interrupting
        # action's own reward credits on the later tick it actually starts.
        prev = _obs(lao_action="gather", lao_result="started")
        curr = _obs(lao_action="process", lao_result="interrupted")
        total, events = emit_dispatch_events(
            requested="process",
            agent_id=0,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, INTERRUPT_PENALTY)
        kinds = [e["kind"] for e in events]
        self.assertIn("interrupt", kinds)

    def test_started_dispatch_after_inflight_is_not_an_interrupt(self):
        # A fresh "started" result while a gather was in flight is NOT treated
        # as an interrupt under the authoritative-signal model -- the sim would
        # have reported "interrupted" if it cancelled productive work. So the
        # dispatch just credits its own action reward.
        prev = _obs(lao_action="gather", lao_result="started")
        curr = _obs(lao_action="process", lao_result="started")
        total, events = emit_dispatch_events(
            requested="process",
            agent_id=0,
            agent_prev_obs=prev,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, PROCESS_REWARD)
        kinds = [e["kind"] for e in events]
        self.assertNotIn("interrupt", kinds)
        self.assertIn("process", kinds)

    def test_first_dispatch_with_no_prev_obs(self):
        # agent_prev_obs=None should not crash and should not fire interrupt.
        curr = _obs(lao_action="gather", lao_result="started")
        total, events = emit_dispatch_events(
            requested="gather",
            agent_id=0,
            agent_prev_obs=None,
            agent_curr_obs=curr,
        )
        self.assertAlmostEqual(total, GATHER_REWARD)
        kinds = [e["kind"] for e in events]
        self.assertNotIn("interrupt", kinds)


if __name__ == "__main__":
    unittest.main()
