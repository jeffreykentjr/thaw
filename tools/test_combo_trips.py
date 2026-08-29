"""Tests for the DP scheduler's combo-trip extension.

Combo trips let one agent dispatch to a single zone, gather multiple
resource types in one trip, and deposit each to its own lane. This file
covers:
  - ComboTripParams construction (eligibility, paths, terrain).
  - simulate_combo_trip_at_tick (per-resource phase iteration, deposits).
  - compute_combo_trips (per-zone enumeration, batch splits, sorting).
  - End-to-end: route_phased exposes both combo:biofilter+thermal (zone 1)
    and combo:biofilter+power (zone 5 once thaw-gated zone opens).
"""

import math
import unittest
from pathlib import Path

import config_feasibility as cf
import dp_schedule_optimizer as dp
import feasibility_functions as ff


class ComboTripParamsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)

    def test_zone_with_two_lanes_returns_params(self):
        # Zone 1 has thermal (geothermal_ore) + biofilter (xenoflora_sample).
        zone1 = [n for n in self.episode.resources if n.zone_id == 1]
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone1, 0, self.resolved,
        )
        self.assertIsNotNone(params)
        self.assertEqual(set(params.lanes), {"thermal", "biofilter"})
        self.assertEqual(len(params.node_ids), 2)
        self.assertEqual(params.one_way_distance, params.return_distance)
        self.assertGreater(params.one_way_distance, 0.0)

    def test_zone_with_one_lane_returns_none(self):
        # Zone 2 only has thermal.
        zone2 = [n for n in self.episode.resources if n.zone_id == 2]
        self.assertEqual(len(zone2), 1)
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone2, 0, self.resolved,
        )
        self.assertIsNone(params)

    def test_thaw_gated_combo_blocked_pre_thaw(self):
        # Zone 5 (bio + power) is gated on thaw_level >= 0.5.
        zone5 = [n for n in self.episode.resources if n.zone_id == 5]
        # At tick 0 thaw is 0; access window starts later.
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone5, 0, self.resolved,
        )
        self.assertIsNone(params)

    def test_thaw_gated_combo_opens_after_thaw(self):
        # By tick 12000 zone 5 thaw passes 0.5; combo becomes available.
        zone5 = [n for n in self.episode.resources if n.zone_id == 5]
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone5, 12000, self.resolved,
        )
        self.assertIsNotNone(params)
        self.assertEqual(set(params.lanes), {"power", "biofilter"})


class ComboSimulationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)

    def test_combo_total_ticks_matches_phase_breakdown(self):
        zone1 = [n for n in self.episode.resources if n.zone_id == 1]
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone1, 0, self.resolved,
        )
        batches = (2, 2)
        result = ff.simulate_combo_trip_at_tick(
            params, batches, self.episode.max_energy, 0, 0, None,
        )
        # Include one dispatch-to-visible tick for every move, gather,
        # process, and deposit action.
        travel = math.ceil(params.one_way_distance / params.movement_speed)
        gather = sum(
            (params.gather_durations[i] + ff.ACTION_VISIBILITY_TICKS) * batches[i]
            for i in range(2)
        )
        proc_dep = sum(
            (
                params.process_durations[i]
                + ff.ACTION_VISIBILITY_TICKS
                + ff.DEPOSIT_DURATION_TICKS
                + ff.ACTION_VISIBILITY_TICKS
            ) * batches[i]
            for i in range(2)
        )
        expected = 2 * (travel + ff.ACTION_VISIBILITY_TICKS) + gather + proc_dep
        self.assertEqual(result.total_ticks, expected)

    def test_combo_deposits_each_lane_independently(self):
        zone1 = [n for n in self.episode.resources if n.zone_id == 1]
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone1, 0, self.resolved,
        )
        batches = (3, 1)  # 3 thermal gathers, 1 bio gather (or vice versa)
        result = ff.simulate_combo_trip_at_tick(
            params, batches, self.episode.max_energy, 0, 0, None,
        )
        self.assertFalse(result.aborted)
        # All resources gathered yield positive units to their lane.
        self.assertEqual(set(result.units_deposited_per_lane.keys()), {"thermal", "biofilter"})
        for ln, units in result.units_deposited_per_lane.items():
            self.assertGreater(units, 0, f"{ln} should have positive deposits")
        # Raw consumed = batch * raw_per_gather per node.
        for i, nid in enumerate(params.node_ids):
            self.assertAlmostEqual(
                result.raw_consumed_per_node[nid],
                batches[i] * params.raws_per_gather[i],
            )

    def test_combo_saves_travel_vs_two_separate_trips(self):
        # Combo (2,2) at zone 1 should take fewer ticks than 2-thermal trip + 2-bio trip
        # because we save one round-trip travel.
        zone1 = [n for n in self.episode.resources if n.zone_id == 1]
        params = ff.compute_combo_trip_params_at_tick(
            self.episode, zone1, 0, self.resolved,
        )
        combo = ff.simulate_combo_trip_at_tick(
            params, (2, 2), self.episode.max_energy, 0, 0, None,
        )

        thermal_node = [n for n in zone1 if n.resource_type == "geothermal_ore"][0]
        bio_node = [n for n in zone1 if n.resource_type == "xenoflora_sample"][0]
        t_params = ff.compute_trip_params_at_tick(self.episode, thermal_node, 0, self.resolved)
        b_params = ff.compute_trip_params_at_tick(self.episode, bio_node, 0, self.resolved)
        t = ff.simulate_trip_at_tick(t_params, 2, self.episode.max_energy, 0, 0, None)
        b = ff.simulate_trip_at_tick(b_params, 2, self.episode.max_energy, 0, 0, None)

        self.assertLess(combo.total_ticks, t.total_ticks + b.total_ticks)
        # The savings should be ~one round trip (zero-tick padding for rounding).
        savings = (t.total_ticks + b.total_ticks) - combo.total_ticks
        round_trip_ticks = math.ceil(2 * params.one_way_distance / params.movement_speed)
        self.assertGreater(savings, round_trip_ticks - 5)


class ComputeComboTripsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(
            Path(__file__).parent.parent / "episodes" / "route_phased.toml"
        )
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)

    def test_route_phased_at_tick_0_only_zone1_combo(self):
        combos = dp.compute_combo_trips(
            self.episode, self.episode.resources, 0, self.resolved,
        )
        # Zone 1 is the only multi-lane zone open at tick 0.
        self.assertIn("combo:biofilter+thermal", combos)
        self.assertNotIn("combo:biofilter+power", combos)

    def test_route_phased_at_tick_12000_zone5_combo_opens(self):
        combos = dp.compute_combo_trips(
            self.episode, self.episode.resources, 12000, self.resolved,
        )
        self.assertIn("combo:biofilter+thermal", combos)
        self.assertIn("combo:biofilter+power", combos)

    def test_combo_candidates_sorted_by_throughput(self):
        combos = dp.compute_combo_trips(
            self.episode, self.episode.resources, 0, self.resolved,
        )
        candidates = combos["combo:biofilter+thermal"]
        self.assertGreater(len(candidates), 0)
        throughputs = [
            sum(c.units_deposited.values()) / c.duration for c in candidates
        ]
        self.assertEqual(throughputs, sorted(throughputs, reverse=True))

    def test_combo_keys_canonical_alphabetical(self):
        combos = dp.compute_combo_trips(
            self.episode, self.episode.resources, 12000, self.resolved,
        )
        for key in combos.keys():
            self.assertTrue(key.startswith("combo:"))
            lanes = key[len("combo:"):].split("+")
            self.assertEqual(lanes, sorted(lanes))


class BatchSplitEnumeration(unittest.TestCase):
    def test_two_resources_4_slots(self):
        splits = dp._enumerate_batch_splits(2, 4)
        # All (b1, b2) with b_i >= 1 and sum <= 4.
        expected = {(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (3, 1)}
        self.assertEqual(set(splits), expected)

    def test_three_resources_4_slots(self):
        splits = dp._enumerate_batch_splits(3, 4)
        # All (b1, b2, b3) with b_i >= 1 and sum <= 4.
        expected = {(1, 1, 1), (1, 1, 2), (1, 2, 1), (2, 1, 1)}
        self.assertEqual(set(splits), expected)

    def test_insufficient_slots_returns_empty(self):
        # 2 resources need at least 2 slots; with 1 slot, no valid splits.
        splits = dp._enumerate_batch_splits(2, 1)
        self.assertEqual(splits, [])


if __name__ == "__main__":
    unittest.main()
