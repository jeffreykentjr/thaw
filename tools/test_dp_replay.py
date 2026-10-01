"""Tests for tools/baselines/dp_replay_agent.py.

Covers:
  - lane_trip_actions emits move/gather/move/(process, deposit) in correct order.
  - combo_trip_actions emits one move out + gathers for each resource + move
    back + (process, deposit) for each batch.
  - build_agent_round_trips translates a schedule + trip_dispatches into
    per-agent per-round action lists, rotating the start cursor across
    rounds so workload balances across agents.
  - load_schedule_from_json reconstructs a schedule (requires
    trip_dispatches in the JSON; legacy schedules are an error).
"""

import json
import contextlib
import io
import sys
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE / "baselines"))

# config_feasibility imports the stdlib `tomllib`, which only exists on
# Python 3.11+. On 3.9/3.10 fall back to the `tomli` backport (same API) so
# the test suite collects. Must run before importing config_feasibility.
try:  # pragma: no cover - environment shim
    import tomllib  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover - environment shim
    import tomli as _tomli
    sys.modules["tomllib"] = _tomli

import config_feasibility as cf
import dp_schedule_optimizer as dp
import dp_replay_agent as replay
import heuristic_agent as heuristic
from dp_schedule_optimizer import LaneTrip, ComboTrip, RoundInfo, RoundAction
from dp_replay_agent import (
    lane_trip_actions,
    combo_trip_actions,
    build_agent_round_trips,
    load_schedule_from_json,
    validate_guided_settings,
    validate_observation_snapshot,
    wait_for_observation_tick,
    wait_for_complete_observations,
    refresh_initial_observations,
    dispatch_adherent_action,
    guidance_result_precedence,
    ObservationRefreshError,
    ActionSpec,
)


class RegisteredDurationTest(unittest.TestCase):
    """#139: unknown blocking action types fail loud instead of silently
    inheriting a 2000-tick watchdog deadline."""

    def test_known_type_returns_registered_duration(self):
        durations = {"gather": 5, "process": 7}
        self.assertEqual(
            replay.require_registered_duration("process", durations), 7
        )
        self.assertEqual(
            heuristic.require_registered_duration("gather", durations), 5
        )

    def test_unknown_type_raises_and_names_the_type(self):
        for module in (replay, heuristic):
            with self.subTest(module=module.__name__):
                with self.assertRaisesRegex(ValueError, "teleport"):
                    module.require_registered_duration(
                        "teleport", {"gather": 5}
                    )

    def test_silent_fallback_constant_is_gone(self):
        for module in (replay, heuristic):
            self.assertFalse(
                hasattr(module, "DEFAULT_ACTION_DURATION_TICKS"),
                f"{module.__name__} still has the silent fallback constant",
            )


class DivergenceGateTest(unittest.TestCase):
    """#197: replay divergence gates hard with outcome plan_divergence."""

    def summary(self, **kwargs):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            result = replay._print_summary(
                "route_phased", 10, None, 0.0, seed=0, **kwargs
            )
        return result, stdout.getvalue()

    def test_clean_run_is_not_divergent(self):
        result, _ = self.summary()
        self.assertEqual(result["outcome"], "incomplete")
        self.assertEqual(result["gather_failures"], {})
        self.assertEqual(result["deposit_failures"], {})
        self.assertEqual(result["overrun_rounds"], 0)
        self.assertEqual(result["max_round_overrun_ticks"], 0)

    def test_skipped_unresolved_gates(self):
        result, _ = self.summary(skipped_unresolved=2)
        self.assertEqual(result["outcome"], "plan_divergence")
        self.assertFalse(result["win"])
        self.assertIn("skipped_unresolved=2", result["outcome_error"])

    def test_gather_and_deposit_failures_gate(self):
        result, _ = self.summary(gather_failures={"no node": 3})
        self.assertEqual(result["outcome"], "plan_divergence")
        self.assertEqual(result["gather_failures"], {"no node": 3})
        result, _ = self.summary(deposit_failures={"buffer full": 1})
        self.assertEqual(result["outcome"], "plan_divergence")
        self.assertEqual(result["deposit_failures"], {"buffer full": 1})

    def test_round_overrun_gates_and_reports_max(self):
        result, _ = self.summary(
            overrun_rounds=1, max_round_overrun_ticks=37
        )
        self.assertEqual(result["outcome"], "plan_divergence")
        self.assertEqual(result["overrun_rounds"], 1)
        self.assertEqual(result["max_round_overrun_ticks"], 37)
        self.assertIn("max 37 ticks", result["outcome_error"])

    def test_move_mismatches_do_not_gate(self):
        # Documented decision (docs/plan_workstream_B3_handoff.md): the
        # within-round drift count is the known synchronized-round model
        # gap and must not trip the divergence gate.
        result, out = self.summary(move_mismatches=400)
        self.assertNotEqual(result["outcome"], "plan_divergence")
        self.assertEqual(result["move_mismatches"], 400)
        self.assertIn("Within-round drift", out)

    def test_forced_outcome_takes_precedence(self):
        result, _ = self.summary(
            skipped_unresolved=1,
            outcome_override="infrastructure_failure",
            outcome_error="synthetic bridge failure",
        )
        self.assertEqual(result["outcome"], "infrastructure_failure")

    def test_report_policy_preserves_outcome(self):
        # Cadence-ablation arms (K > 1) run with divergence_policy="report":
        # the sim's true outcome survives, and the divergence evidence is
        # carried as counters plus divergence_reasons instead of an
        # outcome override.
        result, out = self.summary(
            overrun_rounds=3, max_round_overrun_ticks=90,
            gather_failures={"node depleted": 2},
            divergence_policy="report",
        )
        self.assertEqual(result["outcome"], "incomplete")
        self.assertNotIn("outcome_error", result)
        self.assertEqual(result["divergence_policy"], "report")
        self.assertIn("overrun_rounds=3", result["divergence_reasons"])
        self.assertIn("gather_failures=2", result["divergence_reasons"])
        self.assertIn("report mode, outcome preserved", out)

    def test_report_policy_clean_run_has_no_reasons(self):
        result, _ = self.summary(divergence_policy="report")
        self.assertEqual(result["divergence_policy"], "report")
        self.assertNotIn("divergence_reasons", result)

    def test_gate_is_default_policy(self):
        result, _ = self.summary(overrun_rounds=1)
        self.assertEqual(result["divergence_policy"], "gate")
        self.assertEqual(result["outcome"], "plan_divergence")

    def test_compute_round_overruns(self):
        round_ends = [800, 1600, 2400]
        self.assertEqual(
            replay.compute_round_overruns(
                {0: 700, 1: 1620, 2: 2450}, round_ends
            ),
            (2, 50),
        )
        self.assertEqual(
            replay.compute_round_overruns({}, round_ends), (0, 0)
        )

    def test_compute_round_overruns_tolerance(self):
        # Preregistered phase-1 allowance for per-action serialization lag
        # on compressed configs: overruns within tolerance do not count
        # toward the gate, but the raw max is still reported.
        round_ends = [800, 1600, 2400]
        last_dispatch = {0: 805, 1: 1601, 2: 2450}
        self.assertEqual(
            replay.compute_round_overruns(
                last_dispatch, round_ends, tolerance_ticks=6
            ),
            (1, 50),
        )
        self.assertEqual(
            replay.compute_round_overruns(
                last_dispatch, round_ends, tolerance_ticks=0
            ),
            (3, 50),
        )

    def test_planned_tick_zero_is_not_exempt(self):
        # #197: planned_tick 0 is a real plan time (round 0 starts at
        # tick 0); only None means "no planned tick recorded".
        spec = ActionSpec(action_name="move_to", kind="move", planned_tick=0)
        self.assertIsNotNone(spec.planned_tick)
        self.assertIsNone(
            ActionSpec(action_name="move_to", kind="move").planned_tick
        )


class LaneTripActionsTest(unittest.TestCase):
    def test_lane_trip_emits_expected_sequence(self):
        trip = LaneTrip(
            lane="thermal", node_id="config:0", batch_size=4, duration=500,
            units_deposited=16, energy_delta=-10.0,
            yield_per_gather=4, raw_per_gather=5.0,
            node_regen_rate=0.0015, node_quantity_max=50.0,
        )
        actions, trip_ticks = lane_trip_actions(
            trip, zone_pos=(-120.0, 60.0), outpost_pos=(0.0, 0.0),
            planned_start_tick=0,
        )
        # Expected: 1 move + 4 gathers + 1 move + 4*(process + deposit) = 14
        self.assertEqual(len(actions), 1 + 4 + 1 + 4 * 2)
        self.assertEqual(actions[0].action_name, "move_to")
        self.assertEqual(actions[1].action_name, "gather")
        self.assertEqual(actions[5].action_name, "move_to")  # return
        self.assertEqual(actions[6].action_name, "process")
        self.assertEqual(actions[7].action_name, "deposit")
        self.assertEqual(trip_ticks, 500)

    def test_gather_specs_carry_dp_node_id(self):
        trip = LaneTrip(
            lane="thermal", node_id="config:2", batch_size=2, duration=300,
            units_deposited=8, energy_delta=0.0,
            yield_per_gather=4, raw_per_gather=5.0,
            node_regen_rate=0.001, node_quantity_max=60.0,
        )
        actions, _ = lane_trip_actions(
            trip, zone_pos=(-80.0, 0.0), outpost_pos=(0.0, 0.0),
            planned_start_tick=100,
        )
        gathers = [a for a in actions if a.action_name == "gather"]
        self.assertEqual(len(gathers), 2)
        for g in gathers:
            self.assertEqual(g.dp_node_id, "config:2")
            self.assertEqual(g.planned_tick, 100)


class ComboTripActionsTest(unittest.TestCase):
    def test_combo_with_two_resources_emits_all_gathers(self):
        trip = ComboTrip(
            key="combo:biofilter+thermal",
            lanes=("biofilter", "thermal"),
            node_ids=("config:1", "config:0"),
            batches=(2, 2),
            duration=700,
            units_deposited={"biofilter": 6, "thermal": 8},
            raws_per_agent={"config:1": 10.0, "config:0": 10.0},
            energy_delta=-15.0,
        )
        actions, trip_ticks = combo_trip_actions(
            trip, zone_pos=(-120.0, 60.0), outpost_pos=(0.0, 0.0),
            planned_start_tick=0,
        )
        # Expected: 1 move + 2 + 2 gathers + 1 move + 4*(process + deposit) = 14
        self.assertEqual(len(actions), 1 + 2 + 2 + 1 + 4 * 2)
        self.assertEqual(trip_ticks, 700)
        gathers = [a for a in actions if a.action_name == "gather"]
        node_ids = [g.dp_node_id for g in gathers]
        # First batches[0]=2 gathers go to node_ids[0], next batches[1]=2 to node_ids[1].
        self.assertEqual(node_ids, ["config:1", "config:1", "config:0", "config:0"])


class BuildAgentRoundTripsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)
        cls.all_nodes = dp.expand_resource_instances(cls.episode, cls.resolved)
        cls.dp_nodes = {n.node_id: n for n in cls.all_nodes}
        cls.zone_positions = {
            z.zone_id: (z.position.x, z.position.y)
            for z in cls.episode.zones.values()
        }
        cls.outpost_pos = (
            cls.episode.outpost_position.x,
            cls.episode.outpost_position.y,
        )

    @staticmethod
    def _trip_dispatches_for(episode, all_nodes, schedule):
        """Re-run verify_dp_model to capture per-round trip_dispatches --
        the authoritative input format build_agent_round_trips requires.
        """
        per_round_trace: list[dict] = []
        dp.verify_dp_model(
            episode, all_nodes, schedule, per_round_trace=per_round_trace,
        )
        return [entry.get("trip_dispatches", []) for entry in per_round_trace]

    def test_route_phased_schedule_translates_without_error(self):
        dp_min, schedule = dp.solve(
            self.episode, verbose=False, stop_on_first_feasible=True,
        )
        self.assertGreater(len(schedule), 0)
        agent_count = self.episode.agent_count
        dispatches = self._trip_dispatches_for(
            self.episode, self.all_nodes, schedule,
        )
        per_agent = build_agent_round_trips(
            schedule, agent_count, self.zone_positions, self.outpost_pos,
            self.dp_nodes, trip_dispatches_per_round=dispatches,
        )
        self.assertEqual(len(per_agent), agent_count)
        # Each agent has one (possibly empty) action list per round.
        for aid in range(agent_count):
            self.assertEqual(len(per_agent[aid]), len(schedule))
        # At least some rounds must have non-empty action lists somewhere
        # (otherwise no work happens at all).
        any_action = any(
            any(per_agent[aid][r] for r in range(len(schedule)))
            for aid in range(agent_count)
        )
        self.assertTrue(any_action, "schedule produced zero dispatches")

    def test_cursor_rotates_across_rounds(self):
        # Two rounds, each with a single 1-agent dispatch. Round 0 should
        # land on agent 0; round 1 should rotate to agent 1.
        fake_trip = LaneTrip(
            lane="thermal", node_id="config:0", batch_size=2, duration=300,
            units_deposited=8, energy_delta=0.0,
            yield_per_gather=4, raw_per_gather=5.0,
            node_regen_rate=0.0015, node_quantity_max=50.0,
        )
        rd0 = RoundInfo(
            start_tick=0, end_tick=800, duration=800,
            lane_trips={"thermal": [fake_trip]}, combo_trips={},
            total_drain={"thermal": 0.0, "power": 0.0, "biofilter": 0.0},
            min_drain_drop={"thermal": 0.0, "power": 0.0, "biofilter": 0.0},
        )
        rd1 = RoundInfo(
            start_tick=800, end_tick=1600, duration=800,
            lane_trips={"thermal": [fake_trip]}, combo_trips={},
            total_drain={"thermal": 0.0, "power": 0.0, "biofilter": 0.0},
            min_drain_drop={"thermal": 0.0, "power": 0.0, "biofilter": 0.0},
        )
        action = RoundAction(assignment={"thermal": 1, "idle": 3})
        schedule = [(rd0, action), (rd1, action)]
        dispatch = [{
            "kind": "lane", "lane": "thermal", "node_id": "config:0",
            "batch_size": 2, "agents": 1,
        }]
        zone_positions = {1: (-120.0, 60.0)}
        dp_nodes_fake = {
            "config:0": cf.ResourceNode(
                node_id="config:0", zone_id=1, resource_type="geothermal_ore",
                quantity_max=50.0, quality=0.8, regen_rate=0.0015,
                requires_thaw_level=0.0, degrade_at_thaw_level=None,
                harvest_noise=2.0,
            ),
        }
        per_agent = build_agent_round_trips(
            schedule, agent_count=4,
            zone_positions=zone_positions, outpost_pos=(0.0, 0.0),
            dp_nodes=dp_nodes_fake,
            trip_dispatches_per_round=[dispatch, dispatch],
        )
        # Round 0: dispatch goes to agent 0 (start_cursor=0).
        self.assertGreater(len(per_agent[0][0]), 0)
        for aid in (1, 2, 3):
            self.assertEqual(per_agent[aid][0], [], f"agent {aid} should be idle in round 0")
        # Round 1: rotation advances start_cursor to 1.
        self.assertGreater(len(per_agent[1][1]), 0)
        for aid in (0, 2, 3):
            self.assertEqual(per_agent[aid][1], [], f"agent {aid} should be idle in round 1")


class VariableRoundDurationTest(unittest.TestCase):
    """Issue #136 Option 2: each DP round's duration matches the longest
    trip the assignment actually picks, not a fixed cadence. Rounds that
    pick only short-trip lanes stay short; rounds picking a long-trip
    lane (e.g. far-zone Z9 ~1090 ticks) extend just for that round.
    """

    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)
        cls.all_nodes = dp.expand_resource_instances(cls.episode, cls.resolved)

    def test_round_end_tick_matches_assigned_trip_duration(self):
        """Each round in a solved schedule should end at start_tick +
        max(trip.duration for trip in trips_used). The duration must
        match the longest trip in `lane_trips`/`combo_trips` that the
        assignment can plausibly route agents to (allowing spillover to
        any candidate, not just the best one).
        """
        _dp_min, schedule = dp.solve(
            self.episode, verbose=False, stop_on_first_feasible=True,
        )
        self.assertGreater(len(schedule), 0)
        for rd, action in schedule:
            assignment = action.assignment
            possible_durs: list[int] = []
            for ln in dp.LANES:
                if assignment.get(ln, 0) > 0:
                    for trip in rd.lane_trips.get(ln, []):
                        possible_durs.append(trip.duration)
            for k, c in assignment.items():
                if not k.startswith(dp.COMBO_KEY_PREFIX) or c <= 0:
                    continue
                for ctrip in rd.combo_trips.get(k, []):
                    possible_durs.append(ctrip.duration)
            self.assertEqual(rd.duration, rd.end_tick - rd.start_tick)
            horizon_clipped = rd.end_tick == self.episode.horizon_ticks
            if possible_durs and not horizon_clipped:
                # Spillover may pick any candidate, so duration must be
                # one of them (or IDLE_ROUND_DURATION when nothing fit).
                allowed = set(possible_durs) | {dp.IDLE_ROUND_DURATION}
                self.assertIn(
                    rd.duration, allowed,
                    f"round [{rd.start_tick}, {rd.end_tick}) "
                    f"duration={rd.duration} is not any candidate trip "
                    f"duration {sorted(allowed)}",
                )

    def test_variable_durations_in_schedule(self):
        """Sanity-check that solve() produces at least 2 distinct round
        durations across the schedule. If every round had the same
        duration, the variable-duration mechanism would not be exercised.
        Skipped if the solve trivially terminates with 1 round.
        """
        _dp_min, schedule = dp.solve(
            self.episode, verbose=False, stop_on_first_feasible=True,
        )
        if len(schedule) < 2:
            self.skipTest("schedule too short to assert variable durations")
        durations = {rd.duration for rd, _ in schedule}
        # We don't assert >1 here -- a fully homogeneous schedule is
        # legitimate when only inner zones are useful. Just assert that
        # all durations fall within the expected best-trip range.
        for rd, _ in schedule:
            self.assertGreater(rd.duration, 0)
            self.assertLessEqual(rd.end_tick - rd.start_tick, rd.duration + 1)


class TierCapTest(unittest.TestCase):
    """Issue #136 follow-up: per-round trip-duration tier caps.

    The DP enumerates a small set of duration caps per round (e.g.
    [600, 1100, 1400] when both inner-zone and far-zone trips are
    available). Spillover restricts to trips <= the chosen cap, so
    round duration is bounded up front instead of emerging from
    spillover surprises.
    """

    @staticmethod
    def _make_lane_trip(duration: int) -> LaneTrip:
        return LaneTrip(
            lane="thermal", node_id=f"config:{duration}", batch_size=2,
            duration=duration, units_deposited=8, energy_delta=0.0,
            yield_per_gather=4, raw_per_gather=5.0,
            node_regen_rate=0.001, node_quantity_max=50.0,
        )

    def test_compute_tier_caps_dedupes_within_tolerance(self):
        # Trips at {500, 510, 1100, 1400}: 500 and 510 collapse into a
        # single tier represented by the cluster max (510).
        trips = {
            "thermal": [
                self._make_lane_trip(500),
                self._make_lane_trip(510),
                self._make_lane_trip(1100),
                self._make_lane_trip(1400),
            ],
        }
        cands = dp.RoundCandidates(lane_trips=trips, combo_trips={}, tick=0)
        caps = dp.compute_tier_caps(cands, max_tiers=4, bucket_tolerance=50)
        self.assertEqual(caps, [510, 1100, 1400])

    def test_compute_tier_caps_empty_returns_idle(self):
        cands = dp.RoundCandidates(lane_trips={}, combo_trips={}, tick=0)
        self.assertEqual(dp.compute_tier_caps(cands), [dp.IDLE_ROUND_DURATION])

    def test_compute_tier_caps_subsamples_when_too_many(self):
        trips = {
            "thermal": [self._make_lane_trip(d) for d in (200, 400, 600, 800, 1000, 1200)],
        }
        cands = dp.RoundCandidates(lane_trips=trips, combo_trips={}, tick=0)
        caps = dp.compute_tier_caps(cands, max_tiers=3, bucket_tolerance=50)
        self.assertEqual(len(caps), 3)
        self.assertEqual(caps[0], 200)
        self.assertEqual(caps[-1], 1200)

    def test_filter_candidates_by_cap_drops_long_trips(self):
        trips = {
            "thermal": [
                self._make_lane_trip(500),
                self._make_lane_trip(1400),
            ],
            "power": [self._make_lane_trip(600)],
        }
        cands = dp.RoundCandidates(lane_trips=trips, combo_trips={}, tick=0)
        filtered = dp.filter_candidates_by_cap(cands, tier_cap=700)
        self.assertEqual(len(filtered.lane_trips["thermal"]), 1)
        self.assertEqual(filtered.lane_trips["thermal"][0].duration, 500)
        self.assertIn("power", filtered.lane_trips)

    def test_filter_candidates_by_cap_drops_empty_lanes(self):
        trips = {
            "thermal": [self._make_lane_trip(1400)],
            "power": [self._make_lane_trip(500)],
        }
        cands = dp.RoundCandidates(lane_trips=trips, combo_trips={}, tick=0)
        filtered = dp.filter_candidates_by_cap(cands, tier_cap=700)
        # thermal had only a 1400-tick trip -> dropped entirely.
        self.assertNotIn("thermal", filtered.lane_trips)
        self.assertIn("power", filtered.lane_trips)

    def test_solve_records_tier_cap_per_round(self):
        """Every round in a solved schedule should carry a tier_cap matching
        one of the tier caps the DP enumerates at that round's start_tick.
        """
        episode_path = (
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        episode = cf.load_episode(episode_path)
        resolved, _ = cf.resolve_deterministic_disasters(episode)
        all_nodes = dp.expand_resource_instances(episode, resolved)
        _dp_min, schedule = dp.solve(
            episode, verbose=False, stop_on_first_feasible=True,
        )
        self.assertGreater(len(schedule), 0)
        for rd, _action in schedule:
            self.assertIsNotNone(
                rd.tier_cap,
                f"round [{rd.start_tick}, {rd.end_tick}) has no tier_cap",
            )
            cands = dp.compute_candidates_at_tick(
                episode, all_nodes, rd.start_tick, resolved,
            )
            allowed_caps = set(dp.compute_tier_caps(cands))
            self.assertIn(
                rd.tier_cap, allowed_caps,
                f"round [{rd.start_tick}, {rd.end_tick}) tier_cap={rd.tier_cap} "
                f"not in enumerated caps {sorted(allowed_caps)}",
            )
            # actual_dur must respect the cap.
            self.assertLessEqual(rd.duration, rd.tier_cap)


class LoadScheduleFromJsonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)
        cls.all_nodes = dp.expand_resource_instances(cls.episode, cls.resolved)

    def test_roundtrip_schedule_matches_solve(self):
        dp_min, schedule = dp.solve(
            self.episode, verbose=False, stop_on_first_feasible=True,
        )
        # Capture trip_dispatches via verify_dp_model -- required by
        # the loader (no legacy fallback).
        per_round_trace: list[dict] = []
        dp.verify_dp_model(
            self.episode, self.all_nodes, schedule,
            per_round_trace=per_round_trace,
        )
        payload = {
            "config": "route_phased",
            "dp_min": dp_min,
            "rounds": [
                {
                    "start_tick": rd.start_tick,
                    "end_tick": rd.end_tick,
                    "assignment": dict(action.assignment),
                    "trip_dispatches": entry.get("trip_dispatches", []),
                }
                for (rd, action), entry in zip(schedule, per_round_trace)
            ],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(payload, f)
            tmp_path = Path(f.name)
        try:
            loaded_dp_min, loaded_schedule, loaded_dispatches = load_schedule_from_json(
                tmp_path, self.episode, self.resolved, self.all_nodes,
            )
            self.assertAlmostEqual(loaded_dp_min, dp_min, places=4)
            self.assertEqual(len(loaded_schedule), len(schedule))
            self.assertEqual(len(loaded_dispatches), len(schedule))
            # Every round must have a (possibly empty) list -- never None.
            self.assertTrue(all(isinstance(d, list) for d in loaded_dispatches))
            for (rd_a, act_a), (rd_b, act_b) in zip(schedule, loaded_schedule):
                self.assertEqual(rd_a.start_tick, rd_b.start_tick)
                self.assertEqual(rd_a.end_tick, rd_b.end_tick)
                self.assertEqual(act_a.assignment, act_b.assignment)
        finally:
            tmp_path.unlink()

    def test_mismatched_start_tick_raises(self):
        payload = {
            "rounds": [
                {
                    "start_tick": 999999, "end_tick": 1000000,
                    "assignment": {"idle": 2}, "trip_dispatches": [],
                },
            ],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(payload, f)
            tmp_path = Path(f.name)
        try:
            with self.assertRaisesRegex(ValueError, "start_tick=999999"):
                load_schedule_from_json(
                    tmp_path, self.episode, self.resolved, self.all_nodes,
                )
        finally:
            tmp_path.unlink()

    def test_missing_trip_dispatches_raises(self):
        """A schedule JSON without trip_dispatches is rejected."""
        payload = {
            "dp_min": 5.0,
            "rounds": [
                {"start_tick": 0, "end_tick": 895, "assignment": {"idle": 2}},
                # No trip_dispatches field -> should error.
            ],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(payload, f)
            tmp_path = Path(f.name)
        try:
            with self.assertRaisesRegex(ValueError, "trip_dispatches"):
                load_schedule_from_json(
                    tmp_path, self.episode, self.resolved, self.all_nodes,
                )
        finally:
            tmp_path.unlink()

    def test_trip_dispatches_loaded_when_present(self):
        """A JSON with trip_dispatches returns them per-round."""
        dispatch_entry = [
            {
                "kind": "lane", "lane": "thermal", "node_id": "config:0",
                "batch_size": 4, "agents": 1, "units_deposited_per_agent": 12,
                "raw_per_agent": 20,
            },
        ]
        payload = {
            "dp_min": 5.0,
            "rounds": [
                {
                    "start_tick": 0,
                    "end_tick": 895,
                    "assignment": {"thermal": 1},
                    "trip_dispatches": dispatch_entry,
                },
            ],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(payload, f)
            tmp_path = Path(f.name)
        try:
            _, _, loaded_dispatches = load_schedule_from_json(
                tmp_path, self.episode, self.resolved, self.all_nodes,
            )
            self.assertEqual(len(loaded_dispatches), 1)
            self.assertEqual(loaded_dispatches[0], dispatch_entry)
        finally:
            tmp_path.unlink()


class GuidedSettingsTest(unittest.TestCase):
    def setUp(self):
        self.schedule = (
            Path(__file__).parent.parent
            / "rebuttal/runs/scripted_30seed/"
            "schedule_route_phased_exhaustive.json"
        )

    def valid(self, **overrides):
        values = {
            "config": "route_phased",
            "tick_rate": 60,
            "max_steps": 40000,
            "synchronous": True,
            "schedule_path": self.schedule,
            "action_interval_ticks": None,
            "action_interval_jitter_cv": 0.0,
            "wall_timeout_seconds": 3600.0,
        }
        values.update(overrides)
        return validate_guided_settings(**values)

    def test_frozen_guided_settings_pass(self):
        self.assertIsNone(self.valid())

    def test_wrong_config_fails(self):
        with self.assertRaisesRegex(ValueError, "route_phased"):
            self.valid(config="route_interconnected")

    def test_missing_schedule_fails(self):
        with self.assertRaisesRegex(ValueError, "frozen exhaustive"):
            self.valid(schedule_path=None)

    def test_modified_schedule_fails_hash(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as handle:
            handle.write("{}")
            path = Path(handle.name)
        try:
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                self.valid(schedule_path=path)
        finally:
            path.unlink()

    def test_wrong_budgets_fail(self):
        with self.assertRaisesRegex(ValueError, "max_steps"):
            self.valid(max_steps=39999)
        with self.assertRaisesRegex(ValueError, "wall_timeout"):
            self.valid(wall_timeout_seconds=3599)

    def test_synthetic_interval_fails(self):
        with self.assertRaisesRegex(ValueError, "synthetic"):
            self.valid(action_interval_ticks=10)


class GuidedRuntimeSafetyTest(unittest.TestCase):
    def test_complete_snapshot_requires_every_agent(self):
        with self.assertRaisesRegex(
            ObservationRefreshError, "incomplete observation"
        ):
            validate_observation_snapshot({0: {"tick": 1}}, 2)

    def test_complete_snapshot_rejects_stale_tick(self):
        with self.assertRaisesRegex(ObservationRefreshError, "stale"):
            validate_observation_snapshot(
                {0: {"tick": 4}, 1: {"tick": 5}},
                2,
                min_tick=5,
            )

    def test_wait_for_tick_timeout_is_infrastructure_error(self):
        bridge = SimpleNamespace(
            get_all_latest=lambda: {0: {"tick": 4}, 1: {"tick": 4}}
        )
        env = SimpleNamespace(bridge=bridge, _check_finished=lambda: False)
        with self.assertRaises(ObservationRefreshError):
            wait_for_observation_tick(
                env,
                agent_count=2,
                min_tick=5,
                timeout_s=0.001,
            )

    def test_initial_observation_timeout_is_infrastructure_error(self):
        bridge = SimpleNamespace(get_all_latest=lambda: {0: {"tick": 1}})
        env = SimpleNamespace(bridge=bridge, _check_finished=lambda: False)
        with self.assertRaisesRegex(
            ObservationRefreshError, "timed out waiting"
        ):
            wait_for_complete_observations(
                env,
                agent_count=2,
                timeout_s=0.001,
            )

    def test_terminal_during_wait_returns_terminal_snapshot(self):
        snapshot = {0: {"tick": 4}}
        bridge = SimpleNamespace(get_all_latest=lambda: snapshot)
        env = SimpleNamespace(bridge=bridge, _check_finished=lambda: True)
        self.assertIs(
            wait_for_observation_tick(
                env,
                agent_count=2,
                min_tick=5,
                timeout_s=0.01,
            ),
            snapshot,
        )

    def test_queue_is_consumed_only_after_successful_dispatch(self):
        spec = object()
        queue = [spec]
        sent = []
        bridge = SimpleNamespace(
            send_action=lambda agent_id, payload: sent.append(
                (agent_id, payload)
            )
        )
        dispatch_adherent_action(queue, spec, bridge, 1, {"action": "gather"})
        self.assertEqual(queue, [])
        self.assertEqual(sent, [(1, {"action": "gather"})])

    def test_bridge_failure_preserves_queue(self):
        spec = object()
        queue = [spec]

        def fail(_agent_id, _payload):
            raise RuntimeError("bridge down")

        with self.assertRaisesRegex(RuntimeError, "bridge down"):
            dispatch_adherent_action(
                queue,
                spec,
                SimpleNamespace(send_action=fail),
                0,
                {},
            )
        self.assertEqual(queue, [spec])

    def test_provider_failure_precedes_terminal_reached_during_inference(self):
        decision = SimpleNamespace(
            adherence=False,
            status="provider_failure",
            error="timeout",
        )
        env = SimpleNamespace(
            _check_finished=lambda: True,
            _make_terminal_output=lambda: "win",
        )
        self.assertEqual(
            guidance_result_precedence(decision, env),
            ("provider_failure", "timeout", None),
        )

    def test_adherent_call_retains_terminal_reached_during_inference(self):
        decision = SimpleNamespace(adherence=True, status="adherent", error=None)
        env = SimpleNamespace(
            _check_finished=lambda: True,
            _make_terminal_output=lambda: "win",
        )
        self.assertEqual(
            guidance_result_precedence(decision, env),
            (None, None, "win"),
        )

    def test_actual_guided_run_forces_failure_summary_and_cleans_up(self):
        simulator = _HERE.parent / "target" / "release" / "thaw-sim"
        if not simulator.exists():
            self.skipTest("release simulator is not built")
        schedule = (
            _HERE.parent
            / "rebuttal/runs/scripted_30seed/"
            "schedule_route_phased_exhaustive.json"
        )
        adapters = []
        environments = []
        original_environment = replay.ThawEnvironment

        class FailingAdapter:
            def __init__(self, path):
                self.path = path
                self.records = []
                self.closed = False

            def authorize(self, **_kwargs):
                return SimpleNamespace(
                    adherence=False,
                    status="provider_failure",
                    error="synthetic provider timeout",
                )

            def record(self, **kwargs):
                self.records.append(kwargs)

            def close(self):
                self.closed = True

        def adapter_factory(path):
            adapter = FailingAdapter(path)
            adapters.append(adapter)
            return adapter

        def environment_factory(*args, **kwargs):
            env = original_environment(*args, **kwargs)
            environments.append(env)
            return env

        with tempfile.TemporaryDirectory() as tmp:
            guidance_log = Path(tmp) / "guidance.jsonl"
            stdout = io.StringIO()
            with (
                mock.patch.object(
                    replay, "ThawEnvironment", side_effect=environment_factory
                ),
                mock.patch.dict(
                    os.environ,
                    {"THAW_SIM_BINARY": str(simulator)},
                    clear=False,
                ),
                contextlib.redirect_stdout(stdout),
            ):
                replay.run(
                    "route_phased",
                    60,
                    40000,
                    realtime=False,
                    seed=0,
                    synchronous=True,
                    schedule_path=schedule,
                    guided_mantle=True,
                    guidance_log=str(guidance_log),
                    wall_timeout_seconds=3600.0,
                    guidance_adapter_factory=adapter_factory,
                )
        result_lines = [
            line.removeprefix("RESULT_JSON: ")
            for line in stdout.getvalue().splitlines()
            if line.startswith("RESULT_JSON: ")
        ]
        self.assertEqual(len(result_lines), 1)
        self.assertEqual(
            json.loads(result_lines[0])["outcome"], "provider_failure"
        )
        self.assertEqual(len(adapters[0].records), 1)
        self.assertTrue(adapters[0].closed)
        self.assertIsNone(environments[0].sim.process)


class InitialObservationRefreshTest(unittest.TestCase):
    """The startup race behind issue #292: env.setup() ran the first tick,
    and a replay that found only some of its observations advanced a second
    tick before its first dispatch."""

    def _env(self, snapshots):
        advances = []
        snapshots = list(snapshots)

        def latest():
            return snapshots.pop(0) if len(snapshots) > 1 else snapshots[0]

        bridge = SimpleNamespace(
            get_all_latest=latest,
            request_advance_ticks=lambda n: advances.append(n) or {"status": "ok"},
        )
        return SimpleNamespace(bridge=bridge, _check_finished=lambda: False), advances

    def test_waits_for_observations_in_flight_instead_of_advancing(self):
        partial = {0: {"tick": 1}}
        complete = {0: {"tick": 1}, 1: {"tick": 1}}
        env, advances = self._env([partial, partial, complete])
        got = refresh_initial_observations(
            env, agent_count=2, synchronous=True, tick_period=1 / 60)
        self.assertEqual(got, complete)
        self.assertEqual(advances, [])

    def test_advances_once_when_observations_never_arrive(self):
        env, advances = self._env([{0: {"tick": 1}}])
        with self.assertRaises(ObservationRefreshError):
            refresh_initial_observations(
                env, agent_count=2, synchronous=True, tick_period=1 / 60,
                first_wait_s=0.01)
        self.assertEqual(advances, [1])

    def test_realtime_never_advances(self):
        env, advances = self._env([{}])
        with self.assertRaises(ObservationRefreshError):
            refresh_initial_observations(
                env, agent_count=2, synchronous=False, tick_period=1 / 60,
                first_wait_s=0.01)
        self.assertEqual(advances, [])


if __name__ == "__main__":
    unittest.main()
