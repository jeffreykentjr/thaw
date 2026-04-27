"""Tests for feasibility_functions.py -- correctness is paramount."""
from __future__ import annotations

import math
import os
import unittest
from pathlib import Path

import config_feasibility as cf
import feasibility_functions as dp

ROOT = Path(__file__).resolve().parents[1]
EPISODES = ROOT / "episodes"


def make_episode(
    *,
    max_ticks: int = 36000,
    thermal_buffer: float = 80.0,
    thermal_drain: float = 0.01,
    power_buffer: float = 80.0,
    power_drain: float = 0.008333,
    biofilter_buffer: float = 80.0,
    biofilter_drain: float = 0.006667,
    agent_count: int = 4,
    initial_energy: float = 800.0,
    max_energy: float = 800.0,
    energy_regen_rate: float = 0.14583,
    inventory_slots: int = 4,
    thaw_rate: float = 1.667e-5,
    acceleration: float = 2.778e-8,
    resources: list[cf.ResourceNode] | None = None,
    routes: list[cf.Route] | None = None,
    zones: dict[int, cf.Zone] | None = None,
    disasters: list[cf.Disaster] | None = None,
) -> cf.Episode:
    if zones is None:
        zones = {
            0: cf.Zone(zone_id=0, position=cf.Point(0, 0), initial_terrain="frozen", initial_thaw_level=0.0),
            1: cf.Zone(zone_id=1, position=cf.Point(40, 0), initial_terrain="frozen", initial_thaw_level=0.0),
        }
    if routes is None:
        routes = [cf.Route(
            route_id=0, zone_a=0, zone_b=1, initial_traversable=True,
            base_traversal_cost=1.0, length=40.0, initial_terrain="frozen",
        )]
    if resources is None:
        resources = [
            cf.ResourceNode(
                "config:0", 1, "geothermal_ore", 90.0, 1.0, 0.008,
                0.0, None, 3.0,
            ),
        ]
    return cf.Episode(
        path=EPISODES / "test_synthetic.toml",
        mode="endurance",
        max_ticks=max_ticks,
        zones=zones,
        routes=routes,
        outpost_zone_id=0,
        outpost_position=cf.Point(0, 0),
        initial_integrity=100.0,
        processing_slots=2,
        subsystems={
            "thermal": cf.Subsystem(thermal_buffer, 100.0, thermal_drain),
            "power": cf.Subsystem(power_buffer, 100.0, power_drain),
            "biofilter": cf.Subsystem(biofilter_buffer, 100.0, biofilter_drain),
        },
        agent_count=agent_count,
        initial_energy=initial_energy,
        max_energy=max_energy,
        energy_regen_rate=energy_regen_rate,
        inventory_slots=inventory_slots,
        params=cf.merge_params({
            "gather_range": 15.0,
            "interact_range": 10.0,
            "gather_duration": 15,
            "process_duration": 30,
            "base_move_cost": 0.145,
            "base_gather_cost": 0.33,
            "base_process_cost": 0.48,
            "movement_speed": 0.23333,
        }),
        resources=resources,
        thaw_rate=thaw_rate,
        acceleration=acceleration,
        thaw_centers=[(cf.Point(40, 0), 1.0)],
        corruption={
            "exposure_threshold": 0.3,
            "base_rate": 0.000167,
            "onset_threshold": 10.0,
            "assimilation_rate": 8.33e-5,
            "decay_rate": 0.000333,
            "mimic_ceiling": 0.4,
            "sabotage_ceiling": 0.8,
        },
        disasters=disasters or [],
    )


@unittest.skip(
    "Pre-refactor parity numbers: assertions hard-code total_ticks/return_distance "
    "values measured against or_standard.toml under the old area-zones trip math "
    "(gather_range/interact_range subtractions). Under the point-zones model "
    "(PR #130) the trip math no longer subtracts those ranges, so these specific "
    "numerical baselines no longer apply. Migrate to a route_*.toml fixture "
    "with point-zones-derived expected values when re-enabling."
)
class TripParityTest(unittest.TestCase):
    """Test 1: feasibility_functions' trip simulation matches the expected per-trip output."""

    def test_geothermal_ore_zone1_tick0(self):
        """or_standard.toml zone 1 geothermal_ore: 464 ticks, 16 units."""
        episode = cf.load_episode(EPISODES / "or_standard.toml")
        node = next(
            r for r in episode.resources
            if r.zone_id == 1 and r.resource_type == "geothermal_ore"
        )
        resolved, _ = cf.resolve_deterministic_disasters(episode)
        params = dp.compute_trip_params_at_tick(episode, node, 0, resolved)
        self.assertIsNotNone(params)
        self.assertAlmostEqual(params.return_distance, 40.0, delta=0.1)
        result = dp.simulate_trip_at_tick(params, 4, 800.0, 0, 0, None)
        self.assertEqual(result.total_ticks, 464)
        self.assertEqual(result.units_deposited, 16)
        self.assertFalse(result.aborted)
        self.assertEqual(len(result.deposit_ticks), 4)

    def test_cryo_crystal_zone2(self):
        """or_standard.toml zone 2 cryo_crystal: 490 ticks, 12 units."""
        episode = cf.load_episode(EPISODES / "or_standard.toml")
        node = next(
            r for r in episode.resources
            if r.zone_id == 2 and r.resource_type == "cryo_crystal"
        )
        resolved, _ = cf.resolve_deterministic_disasters(episode)
        params = dp.compute_trip_params_at_tick(episode, node, 0, resolved)
        self.assertIsNotNone(params)
        result = dp.simulate_trip_at_tick(params, 4, 800.0, 0, 0, None)
        self.assertEqual(result.total_ticks, 516)
        self.assertEqual(result.units_deposited, 12)
        self.assertFalse(result.aborted)


class BufferTrajectoryTest(unittest.TestCase):
    """Test 2: buffer depletion without deposits matches static analyzer."""

    def test_no_deposit_depletion_matches_static(self):
        episode = make_episode(thermal_buffer=80.0, thermal_drain=0.01)
        static_dep = cf.subsystem_buffer_depletion_tick(
            episode.subsystems["thermal"], episode,
        )
        self.assertIsNotNone(static_dep)

        # Run DP analyzer -- with no resources in the right lane, no deposits
        report = dp.analyze_episode_dp(
            make_episode(
                thermal_buffer=80.0, thermal_drain=0.01,
                resources=[],  # no resources -> no deposits
            )
        )
        traj = report.buffer_trajectories.get("thermal")
        self.assertIsNotNone(traj)
        # The depletion tick should match the static analyzer (within 1 tick
        # due to the count vs tick-number off-by-one).
        if traj.depletion_tick is not None:
            self.assertAlmostEqual(traj.depletion_tick, static_dep, delta=2)


class DepositBeforeDrainTest(unittest.TestCase):
    """Test 3: verify deposit-before-drain ordering.

    verify_buffer_trajectories applies deposits BEFORE drain within the same
    tick, matching the sim's tick ordering. If a deposit is scheduled on the
    tick the buffer would otherwise cross zero, the buffer must survive.
    """

    def _thermal_only_allocation(self, *, trip_ticks, agents, batch_size,
                                 yield_per_gather, interval_start, interval_end):
        """One-lane allocation that schedules deposits on the thermal lane."""
        return dp.IntervalAllocation(
            interval_start=interval_start,
            interval_end=interval_end,
            lane_agents={"thermal": float(agents), "power": 0.0, "biofilter": 0.0},
            lane_throughputs={
                "thermal": (batch_size * yield_per_gather) / trip_ticks if trip_ticks > 0 else 0.0,
                "power": 0.0,
                "biofilter": 0.0,
            },
            lane_trip_ticks={"thermal": trip_ticks, "power": 0, "biofilter": 0},
            lane_yield_per_gather={
                "thermal": int(yield_per_gather), "power": 0, "biofilter": 0,
            },
            lane_batch_size={"thermal": int(batch_size), "power": 0, "biofilter": 0},
            total_agents_required=float(agents),
            concurrent_processing_load=0.0,
            feasible=True,
            slack=0.0,
        )

    def test_deposit_at_depletion_saves_buffer(self):
        """A deposit landing on the last tick before depletion must keep the
        buffer above zero; without the deposit, the buffer would deplete."""
        # horizon=50, thermal_buffer=10, thermal_drain=1.0/tick. Drain-only
        # trajectory hits 0 at the end of tick 9. Schedule one trip with
        # trip_ticks=9 so the first deposit lands at tick 9 BEFORE drain
        # and keeps the buffer positive. Set power/biofilter to a huge buffer
        # and zero drain so they do not interact.
        episode = make_episode(
            max_ticks=50,
            thermal_buffer=10.0,
            thermal_drain=1.0,
            power_buffer=1e6,
            power_drain=0.0,
            biofilter_buffer=1e6,
            biofilter_drain=0.0,
            thaw_rate=0.0,
            acceleration=0.0,
        )

        # Sanity-check the drain-only baseline: no allocations -> depletion at 10.
        drain_only = dp.verify_buffer_trajectories(episode, [], [])
        self.assertIsNotNone(drain_only.trajectories["thermal"].depletion_tick)

        # With a deposit of 20 units landing at tick 9 (pre-drain), the
        # buffer must survive the horizon.
        alloc = self._thermal_only_allocation(
            trip_ticks=9,
            agents=1,
            batch_size=4,
            yield_per_gather=5,
            interval_start=0,
            interval_end=episode.horizon_ticks,
        )
        rescued = dp.verify_buffer_trajectories(episode, [alloc], [])
        self.assertIsNone(
            rescued.trajectories["thermal"].depletion_tick,
            msg="thermal buffer should not deplete when a deposit lands in time",
        )
        self.assertGreater(rescued.trajectories["thermal"].min_buffer, 0.0)


class ThermalCascadeTest(unittest.TestCase):
    """Test 4: thermal depletion stops energy regen."""

    def test_thermal_dead_stops_regen(self):
        params = dp.TripParams(
            one_way_distance=0.0,
            return_distance=0.0,
            movement_speed=0.23333,
            base_move_cost=0.145,
            terrain_cost=1.0,
            gather_duration=15,
            gather_energy_cost=0.99,
            process_duration=30,
            process_energy_cost=0.48,
            energy_regen_rate=0.14583,
            max_energy=800.0,
            recovery_threshold=160.0,
            inventory_slots=4,
            yield_per_gather=4,
            access_end_tick=None,
        )
        # Trip with thermal dying at tick 5 -- no regen after that
        result = dp.simulate_trip_at_tick(params, 1, 800.0, 0, 0, 5.0)
        # Gather still works (takes 15 ticks), but process regen is limited
        # to ticks before thermal dies. Since departure is 0 and thermal
        # dies at tick 5, regen stops very early.
        self.assertEqual(result.units_deposited, 4)
        # Without regen during process (30 ticks), energy should be lower
        # than with full regen.
        result_full_regen = dp.simulate_trip_at_tick(params, 1, 800.0, 0, 0, None)
        self.assertLess(result.energy_end, result_full_regen.energy_end)


@unittest.skipUnless(
    os.environ.get("RUN_SLOW_TESTS"), "set RUN_SLOW_TESTS=1 to run"
)
class CanonicalEpisodeCrossCheckTest(unittest.TestCase):
    """Test 5: DP throughput >= static throughput for all canonical episodes.

    Slow: runs both analyzers on all 23+ episode TOMLs.
    Run with: RUN_SLOW_TESTS=1 python -m unittest test_feasibility_functions
    """

    def test_dp_throughput_at_least_static(self):
        for toml_path in sorted(EPISODES.glob("*.toml")):
            with self.subTest(episode=toml_path.name):
                episode = cf.load_episode(toml_path)
                static_report = cf.analyze_episode(episode)
                dp_report = dp.analyze_episode_dp(episode)

                for lane in ("thermal", "power", "biofilter"):
                    static_lane = static_report.lane_reports.get(lane)
                    dp_lane = dp_report.lane_details.get(lane)
                    if static_lane is None or dp_lane is None:
                        continue
                    # DP throughput per agent should be >= static's
                    # (since batching amortizes travel).
                    # Static doesn't have a direct throughput_per_agent,
                    # so compare selected candidate's cycle.
                    if (
                        static_lane.selected_candidate is not None
                        and static_lane.selected_candidate.cycle_ticks_effective is not None
                        and static_lane.selected_candidate.yield_units_per_cycle is not None
                        and dp_lane.throughput_per_agent > 0
                    ):
                        static_tp = (
                            static_lane.selected_candidate.yield_units_per_cycle
                            / static_lane.selected_candidate.cycle_ticks_effective
                        )
                        self.assertGreaterEqual(
                            dp_lane.throughput_per_agent + 1e-9,
                            static_tp,
                            msg=f"{toml_path.name} {lane}: DP throughput "
                                f"{dp_lane.throughput_per_agent:.6f} < static "
                                f"{static_tp:.6f}",
                        )


class ThawGatedResourceTest(unittest.TestCase):
    """Test 6: resources with requires_thaw_level and degrade_at_thaw_level."""

    def test_late_game_crisis_cryo_has_access_window(self):
        toml_path = EPISODES / "late_game_crisis.toml"
        if not toml_path.exists():
            self.skipTest("late_game_crisis.toml not present")

        episode = cf.load_episode(toml_path)
        resolved, _ = cf.resolve_deterministic_disasters(episode)

        cryo_nodes = [
            r for r in episode.resources
            if r.resource_type == "cryo_crystal"
        ]
        self.assertTrue(len(cryo_nodes) > 0)

        for node in cryo_nodes:
            if node.requires_thaw_level > 0 or node.degrade_at_thaw_level is not None:
                access_start, access_end = cf.resource_access_window(
                    episode, node, resolved,
                )
                # Before access_start, compute_trip_params should return None
                if access_start is not None and access_start > 0:
                    params_before = dp.compute_trip_params_at_tick(
                        episode, node, 0, resolved,
                    )
                    self.assertIsNone(
                        params_before,
                        msg=f"node {node.node_id} should be inaccessible at tick 0",
                    )
                # At access_start, should be accessible
                if access_start is not None:
                    params_at = dp.compute_trip_params_at_tick(
                        episode, node, access_start, resolved,
                    )
                    self.assertIsNotNone(
                        params_at,
                        msg=f"node {node.node_id} should be accessible at tick {access_start}",
                    )
                # After access_end, should be inaccessible
                if access_end is not None and access_end < episode.horizon_ticks:
                    params_after = dp.compute_trip_params_at_tick(
                        episode, node, access_end, resolved,
                    )
                    self.assertIsNone(
                        params_after,
                        msg=f"node {node.node_id} should be inaccessible at tick {access_end}",
                    )

    def test_inaccessible_resource_gives_zero_throughput(self):
        """A resource with requires_thaw_level that's never reached produces 0 throughput."""
        episode = make_episode(
            max_ticks=1000,
            thaw_rate=0.0,
            acceleration=0.0,
            resources=[
                cf.ResourceNode(
                    "config:0", 1, "geothermal_ore", 90.0, 1.0, 0.008,
                    0.5, None, 3.0,  # requires_thaw_level=0.5 but thaw is frozen
                ),
            ],
        )
        resolved, _ = cf.resolve_deterministic_disasters(episode)
        params = dp.compute_trip_params_at_tick(episode, episode.resources[0], 0, resolved)
        self.assertIsNone(params)


@unittest.skip(
    "or_standard.toml has overlapping zones and would be rejected by the "
    "post-#130 sim's distinct-position validator. Feasibility check should "
    "migrate to route_standard.toml (the point-zones equivalent)."
)
class OrStandardFeasibleTest(unittest.TestCase):
    """or_standard.toml should be feasible under the DP model."""

    def test_verdict_feasible(self):
        episode = cf.load_episode(EPISODES / "or_standard.toml")
        report = dp.analyze_episode_dp(episode)
        self.assertEqual(report.verdict, "feasible", msg=report.failures)

    def test_peak_agents_well_under_limit(self):
        episode = cf.load_episode(EPISODES / "or_standard.toml")
        report = dp.analyze_episode_dp(episode)
        self.assertLess(report.peak_total_agents_required, 2.0)


if __name__ == "__main__":
    unittest.main()
