from __future__ import annotations

import unittest
from pathlib import Path

import config_feasibility as cf


ROOT = Path(__file__).resolve().parents[1]
# `episodes/old/` holds the pre-route-refactor configs (validation_*,
# or_*, baseline.toml, etc.). They were retired alongside the route
# refactor (they used the now-rejected overlapping-zone model in the
# sim, but the analyzer remains permissive and still loads them) but
# kept around so the legacy-suite tests below still have something to
# anchor against.
CANONICAL_EPISODES = ROOT / "episodes" / "old"


class ConfigFeasibilityTest(unittest.TestCase):
    def make_episode(
        self,
        *,
        max_ticks: int = 120,
        thermal_buffer: float = 10.0,
        power_buffer: float = 10.0,
        biofilter_buffer: float = 10.0,
        thaw_level: float = 1.0,
        thaw_rate: float = 0.0,
        acceleration: float = 0.0,
        energy_regen_rate: float = 1.0,
        initial_energy: float = 50.0,
        max_energy: float = 50.0,
    ) -> cf.Episode:
        return cf.Episode(
            path=ROOT / "episodes" / "baseline.toml",
            mode="endurance",
            max_ticks=max_ticks,
            zones={
                0: cf.Zone(
                    zone_id=0,
                    position=cf.Point(0.0, 0.0),
                    initial_terrain="thawed" if thaw_level >= 0.7 else "frozen",
                    initial_thaw_level=thaw_level,
                ),
                1: cf.Zone(
                    zone_id=1,
                    position=cf.Point(100.0, 0.0),
                    initial_terrain="thawed" if thaw_level >= 0.7 else "frozen",
                    initial_thaw_level=thaw_level,
                ),
            },
            routes=[
                cf.Route(
                    route_id=0,
                    zone_a=0,
                    zone_b=1,
                    initial_traversable=True,
                    base_traversal_cost=1.0,
                    # Route length kept at 40 so the per-trip energy cost
                    # under default params stays under the test's
                    # max_energy (50) -- matches the effective distance
                    # the pre-refactor area-zones fixture exposed (100
                    # center-to-center minus the two zone radii).
                    length=40.0,
                    initial_terrain="frozen",
                )
            ],
            outpost_zone_id=0,
            outpost_position=cf.Point(0.0, 0.0),
            initial_integrity=100.0,
            processing_slots=1,
            subsystems={
                "thermal": cf.Subsystem(initial_buffer=thermal_buffer, buffer_max=100.0, drain_rate=1.0),
                "power": cf.Subsystem(initial_buffer=power_buffer, buffer_max=100.0, drain_rate=1.0),
                "biofilter": cf.Subsystem(initial_buffer=biofilter_buffer, buffer_max=100.0, drain_rate=1.0),
            },
            agent_count=1,
            initial_energy=initial_energy,
            max_energy=max_energy,
            energy_regen_rate=energy_regen_rate,
            inventory_slots=4,
            params=cf.merge_params(None),
            resources=[],
            thaw_rate=thaw_rate,
            acceleration=acceleration,
            thaw_centers=[(cf.Point(0.0, 0.0), 1.0)],
            corruption={
                "exposure_threshold": 0.3,
                "base_rate": 0.1,
                "onset_threshold": 1.0,
                "assimilation_rate": 0.0,
                "decay_rate": 0.05,
                "mimic_ceiling": 0.0,
                "sabotage_ceiling": 0.0,
            },
            disasters=[],
            extraction=None,
            scenario_criteria=[],
        )

    def make_candidate(
        self,
        *,
        node_id: str = "node",
        lane: str = "thermal",
        resource_type: str = "geothermal_ore",
        first_access_tick: int = 0,
        access_end_tick: int | None = 100,
        first_deposit_tick: int = 10,
        cycle_ticks_effective: int = 20,
        yield_units_per_cycle: int = 2,
        supply_upper: float = 20.0,
    ) -> cf.CandidateAnalysis:
        return cf.CandidateAnalysis(
            node_id=node_id,
            zone_id=1,
            source="config",
            resource_type=resource_type,
            lane=lane,
            first_access_tick=first_access_tick,
            access_end_tick=access_end_tick,
            first_deposit_tick=first_deposit_tick,
            round_trip_distance=10.0,
            travel_ticks_round_trip=10,
            service_ticks=46,
            cycle_ticks_nominal=56,
            startup_recharge_ticks=0,
            recharge_ticks=max(0, cycle_ticks_effective - 56),
            cycle_ticks_effective=cycle_ticks_effective,
            yield_units_per_cycle=yield_units_per_cycle,
            move_energy=10.0,
            cycle_energy_cost=12.0,
            cycle_energy_regen=2.0,
            energy_feasible=True,
            optimistic_processed_supply_upper=supply_upper,
            notes=[],
        )

    def test_static_candidate_analysis_uses_distance_and_durations(self) -> None:
        episode = self.make_episode()
        node = cf.ResourceNode(
            node_id="ore",
            zone_id=1,
            resource_type="geothermal_ore",
            quantity_max=50.0,
            quality=0.8,
            regen_rate=0.0,
            requires_thaw_level=0.0,
            degrade_at_thaw_level=None,
            harvest_noise=1.0,
        )

        candidate = cf.static_candidate_analysis(episode, node, [])

        # ISSUE-001 fix: agents fill all inventory_slots per round trip.
        # With inventory_slots=4, per-trip gather and process/deposit work
        # multiplies by 4, and so does the per-cycle yield.
        # Numbers reflect the fixture's route.length=40 round trip (=80 units
        # at default movement_speed=0.0333 = 2400 ticks) and per-batch
        # service ticks of 49, including one visibility tick per action.
        batch_size = episode.inventory_slots  # 4 via make_episode default
        self.assertEqual(candidate.travel_ticks_round_trip, 2402)
        self.assertEqual(candidate.service_ticks, 49 * batch_size)
        self.assertEqual(candidate.cycle_ticks_nominal, 2402 + 49 * batch_size)
        self.assertEqual(candidate.yield_units_per_cycle, 3 * batch_size)

    def test_thaw_threshold_tick_matches_direct_iteration(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "or_standard.toml")
        zone = episode.zones[1]
        threshold = 0.1

        closed_form_tick = cf.ticks_to_reach_thaw(zone, episode, threshold)
        self.assertIsNotNone(closed_form_tick)

        direct_tick = None
        for tick in range(episode.horizon_ticks + 1):
            if cf.thaw_level_after_ticks(zone, episode, tick) >= threshold:
                direct_tick = tick
                break

        self.assertEqual(closed_form_tick, direct_tick)

    def test_subsystem_required_units_include_thaw_scaled_drain(self) -> None:
        episode = self.make_episode(max_ticks=10, thaw_level=1.0)
        subsystem = episode.subsystems["thermal"]

        required = cf.subsystem_required_units(episode, subsystem, 10)
        raw = max(0.0, subsystem.drain_rate * 10 - subsystem.initial_buffer)

        self.assertGreater(required, raw)

    def test_allocate_lane_horizon_blends_multiple_candidates(self) -> None:
        fast = self.make_candidate(
            node_id="fast",
            first_deposit_tick=10,
            cycle_ticks_effective=10,
            yield_units_per_cycle=1,
            supply_upper=6.0,
        )
        slow = self.make_candidate(
            node_id="slow",
            first_deposit_tick=20,
            cycle_ticks_effective=20,
            yield_units_per_cycle=1,
            supply_upper=10.0,
        )

        agents, allocation, unmet = cf.allocate_lane_horizon(
            required_units=10.0,
            candidates=[fast, slow],
            process_duration=30,
            horizon_ticks=100,
        )

        self.assertAlmostEqual(agents or 0.0, 1.6666666666666665)
        self.assertEqual([entry["node_id"] for entry in allocation], ["fast", "slow"])
        self.assertAlmostEqual(allocation[0]["units"], 6.0)
        self.assertAlmostEqual(allocation[1]["units"], 4.0)
        self.assertAlmostEqual(unmet, 0.0)

    def test_energy_bound_marks_candidate_infeasible_when_cost_exceeds_max(self) -> None:
        episode = self.make_episode(initial_energy=5.0, max_energy=5.0, energy_regen_rate=0.1)
        node = cf.ResourceNode(
            node_id="ore",
            zone_id=1,
            resource_type="geothermal_ore",
            quantity_max=50.0,
            quality=0.8,
            regen_rate=0.0,
            requires_thaw_level=0.0,
            degrade_at_thaw_level=None,
            harvest_noise=4.0,
        )

        candidate = cf.static_candidate_analysis(episode, node, [])

        self.assertFalse(candidate.energy_feasible)
        self.assertIsNone(candidate.cycle_ticks_effective)

    def test_power_offline_blocks_processing_before_first_cycle(self) -> None:
        episode = self.make_episode(power_buffer=0.0, initial_energy=200.0, max_energy=200.0)
        node = cf.ResourceNode(
            node_id="ore",
            zone_id=1,
            resource_type="geothermal_ore",
            quantity_max=50.0,
            quality=0.8,
            regen_rate=0.0,
            requires_thaw_level=0.0,
            degrade_at_thaw_level=None,
            harvest_noise=1.0,
        )

        candidate = cf.static_candidate_analysis(episode, node, [])

        self.assertFalse(candidate.energy_feasible)
        self.assertIn("processing station is offline", " ".join(candidate.notes))

    def test_thermal_offline_blocks_startup_recharge(self) -> None:
        episode = self.make_episode(
            thermal_buffer=0.0,
            initial_energy=10.0,
            max_energy=200.0,
            energy_regen_rate=1.0,
        )
        node = cf.ResourceNode(
            node_id="ore",
            zone_id=1,
            resource_type="geothermal_ore",
            quantity_max=50.0,
            quality=0.8,
            regen_rate=0.0,
            requires_thaw_level=0.0,
            degrade_at_thaw_level=None,
            harvest_noise=1.0,
        )

        candidate = cf.static_candidate_analysis(episode, node, [])

        self.assertFalse(candidate.energy_feasible)
        self.assertIn("startup recharge", " ".join(candidate.notes))

    def test_deterministic_plague_can_spawn_xenoflora(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "or_single_plague.toml")
        resolved, _unsupported = cf.resolve_deterministic_disasters(episode)
        nodes = cf.expand_resource_instances(episode, resolved)

        self.assertTrue(any(node.source.startswith("plague_xenoflora") for node in nodes))

    def test_corruption_budget_structural_timer(self) -> None:
        episode = self.make_episode()
        candidate = self.make_candidate(
            lane="biofilter",
            resource_type="xenoflora_sample",
            cycle_ticks_effective=50,
            yield_units_per_cycle=1,
        )
        lane_report = cf.LaneReport(
            lane="biofilter",
            subsystem_demand_units=0.0,
            extraction_required_units=0,
            output_required_units=10.0,
            buffer_depletion_tick=None,
            optimistic_processed_supply_upper=20.0,
            earliest_first_deposit_tick=10,
            steady_state_agents_required_max=1.0,
            horizon_agents_required=1.0,
            processing_slots_required_max=1.0,
            selected_candidate=candidate,
            candidates=[candidate],
            snapshots=[],
            horizon_allocation=[
                {
                    "node_id": candidate.node_id,
                    "zone_id": candidate.zone_id,
                    "units": 10.0,
                    "agent_equivalents": 1.0,
                    "processing_slots": 1.0,
                }
            ],
            failures=[],
            notes=[],
        )

        budget = cf.analyze_corruption_budget(episode, lane_report, [])

        self.assertIsNotNone(budget)
        assert budget is not None
        self.assertTrue(budget.structural_timer)

    def test_validation_drain_is_feasible_boundary(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "validation_drain.toml")
        report = cf.analyze_episode(episode)

        self.assertEqual(report.verdict, "feasible")
        self.assertLess(report.max_total_steady_state_agents_required, episode.agent_count)
        self.assertIsNotNone(report.corruption_budget)
        assert report.corruption_budget is not None
        self.assertFalse(report.corruption_budget.structural_timer)

    def test_validation_extraction_headline_includes_extraction_load(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "validation_extraction.toml")
        report = cf.analyze_episode(episode)

        self.assertIsNotNone(report.extraction_report)
        assert report.extraction_report is not None
        self.assertGreater(report.extraction_report.total_agent_equivalents, 0.0)
        self.assertGreater(report.max_total_steady_state_agents_required or 0.0, 0.0)
        self.assertGreater(report.max_total_processing_slots_required or 0.0, 0.0)

    def test_or_human_is_feasible_in_repo(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "or_human.toml")
        report = cf.analyze_episode(episode)

        self.assertEqual(report.verdict, "feasible")

    def test_unsupported_disaster_makes_report_marginal(self) -> None:
        episode = self.make_episode(
            max_ticks=1,
            thermal_buffer=100.0,
            power_buffer=100.0,
            biofilter_buffer=100.0,
        )
        episode.disasters = [
            cf.Disaster(
                disaster_id=0,
                trigger={"type": "random", "probability_per_tick": 0.1},
                effect={"type": "resource_boom", "zones": [1], "resource_type": "geothermal_ore"},
            )
        ]

        report = cf.analyze_episode(episode)

        self.assertEqual(report.verdict, "marginal")
        self.assertTrue(report.unsupported_disasters)

    def test_extraction_requires_joint_agent_allocation(self) -> None:
        episode = cf.load_episode(CANONICAL_EPISODES / "validation_extraction.toml")
        episode.agent_count = 1
        episode.extraction = {
            "extraction_tick": 500,
            "required_heat_cells": 20,
            "required_fuel_rods": 20,
            "required_filter_compound": 20,
        }

        report = cf.analyze_episode(episode)

        self.assertEqual(report.verdict, "infeasible")
        self.assertIsNotNone(report.extraction_report)
        assert report.extraction_report is not None
        self.assertIn(
            "joint extraction allocation exceeds available agents",
            report.extraction_report.failures,
        )

    def test_extraction_registry_goods_are_reported_as_not_modeled(self) -> None:
        # The goods table loads apart from the three built-in counts.
        custom = cf.load_episode(ROOT / "episodes" / "custom_material_extraction_dev.toml")
        self.assertEqual(custom.extraction_required_goods, {"ceramic": 1})
        self.assertNotIn("required_goods", custom.extraction)

        episode = cf.load_episode(CANONICAL_EPISODES / "validation_extraction.toml")
        self.assertEqual(episode.extraction_required_goods, {})
        self.assertEqual(cf.analyze_episode(episode).verdict, "feasible")
        episode.extraction_required_goods = {"ceramic": 1}

        report = cf.analyze_episode(episode)

        self.assertEqual(report.verdict, "marginal")
        self.assertEqual(
            report.binding_constraint,
            "extraction required_goods not included in the verdict: ceramic",
        )

    def test_canonical_episodes_are_feasible(self) -> None:
        failures: list[tuple[str, str]] = []

        for path in sorted(CANONICAL_EPISODES.glob("*.toml")):
            episode = cf.load_episode(path)
            report = cf.analyze_episode(episode)
            if report.verdict != "feasible" or report.unsupported_disasters:
                failures.append((path.name, report.binding_constraint))

        self.assertEqual(failures, [])

    def test_canonical_episodes_have_positive_demand(self) -> None:
        zero_demand: list[str] = []

        # Configs intentionally exempt from the positive-demand assertion:
        # - test_*.toml: horizon-ladder clones of or_standard with shortened
        #   max_ticks for cross-horizon seeding. Short horizons don't deplete
        #   initial buffers, so demand really is zero.
        # - route_minimal.toml: 2-zone smoke-test config used by
        #   smoke_test_route_refactor.py. Buffers/drain are tuned for "the
        #   sim runs end-to-end without crashing", not for non-trivial
        #   resource demand.
        zero_demand_exempt = {"route_minimal"}

        for path in sorted(CANONICAL_EPISODES.glob("*.toml")):
            if path.stem.startswith("test_") or path.stem in zero_demand_exempt:
                continue
            episode = cf.load_episode(path)
            report = cf.analyze_episode(episode)
            if report.verdict == "feasible" and not cf.has_positive_demand(report):
                zero_demand.append(path.name)

        self.assertEqual(zero_demand, [])


class DoNothingSimulationTest(unittest.TestCase):
    SIMULATION_RS = ROOT / "thaw-sim" / "src" / "systems" / "simulation.rs"

    def make_episode(
        self,
        *,
        max_ticks: int = 10000,
        initial_integrity: float = 100.0,
        thermal_buffer: float = 10.0,
        thermal_drain: float = 0.0,
        power_buffer: float = 10.0,
        power_drain: float = 0.0,
        biofilter_buffer: float = 10.0,
        biofilter_drain: float = 0.0,
    ) -> cf.Episode:
        # thaw_level=0.0 + thaw_rate=0.0 -> thaw_progress stays at 0,
        # so drain_multiplier_at_tick is exactly 1.0 every tick. This
        # makes the closed-form depletion arithmetic exact.
        return cf.Episode(
            path=ROOT / "episodes" / "baseline.toml",
            mode="endurance",
            max_ticks=max_ticks,
            zones={
                0: cf.Zone(
                    zone_id=0,
                    position=cf.Point(0.0, 0.0),
                    initial_terrain="frozen",
                    initial_thaw_level=0.0,
                ),
            },
            routes=[],
            outpost_zone_id=0,
            outpost_position=cf.Point(0.0, 0.0),
            initial_integrity=initial_integrity,
            processing_slots=1,
            subsystems={
                "thermal": cf.Subsystem(
                    initial_buffer=thermal_buffer, buffer_max=100.0,
                    drain_rate=thermal_drain,
                ),
                "power": cf.Subsystem(
                    initial_buffer=power_buffer, buffer_max=100.0,
                    drain_rate=power_drain,
                ),
                "biofilter": cf.Subsystem(
                    initial_buffer=biofilter_buffer, buffer_max=100.0,
                    drain_rate=biofilter_drain,
                ),
            },
            agent_count=1,
            initial_energy=50.0,
            max_energy=50.0,
            energy_regen_rate=1.0,
            inventory_slots=4,
            params=cf.merge_params(None),
            resources=[],
            thaw_rate=0.0,
            acceleration=0.0,
            thaw_centers=[(cf.Point(0.0, 0.0), 1.0)],
            corruption={
                "exposure_threshold": 0.3,
                "base_rate": 0.1,
                "onset_threshold": 1.0,
                "assimilation_rate": 0.0,
                "decay_rate": 0.05,
                "mimic_ceiling": 0.0,
                "sabotage_ceiling": 0.0,
            },
            disasters=[],
            extraction=None,
            scenario_criteria=[],
        )

    def test_constants_match_rust_sim(self) -> None:
        # Drift guard: parse simulation.rs and assert each Python constant
        # matches the corresponding Rust constant. Catches the case where
        # someone tunes a value in Rust but forgets to update Python.
        if not self.SIMULATION_RS.exists():
            self.skipTest(f"{self.SIMULATION_RS} not found")
        text = self.SIMULATION_RS.read_text()

        import re
        pattern = re.compile(
            r"const\s+(\w+):\s*f32\s*=\s*([0-9.]+)\s*/\s*([0-9.]+)\s*;",
        )
        rust_constants: dict[str, float] = {}
        for match in pattern.finditer(text):
            name, num, den = match.groups()
            rust_constants[name] = float(num) / float(den)

        # BASE_INTEGRITY_DRAIN is `= 0.0;` in Rust (no NUM/DEN form), so the
        # regex above doesn't capture it. Asserted separately below.
        expected = {
            "OFFLINE_INTEGRITY_DRAIN_UNIT":
                cf.OFFLINE_INTEGRITY_DRAIN_UNIT_PER_TICK,
            "COLD_DAMAGE_RATE": cf.COLD_DAMAGE_RATE_PER_TICK,
            "CONTAMINATION_INTEGRITY_RATE":
                cf.CONTAMINATION_INTEGRITY_RATE_PER_TICK,
            "CONTAMINATION_ACCUMULATE_RATE":
                cf.CONTAMINATION_ACCUMULATE_RATE_PER_TICK,
            "CONTAMINATION_SCRUB_RATE":
                cf.CONTAMINATION_SCRUB_RATE_PER_TICK,
        }
        self.assertIn("const BASE_INTEGRITY_DRAIN: f32 = 0.0", text)
        self.assertEqual(cf.BASE_INTEGRITY_DRAIN_PER_TICK, 0.0)
        for rust_name, py_value in expected.items():
            self.assertIn(
                rust_name, rust_constants,
                f"{rust_name} not found in simulation.rs",
            )
            self.assertAlmostEqual(
                rust_constants[rust_name], py_value, places=10,
                msg=(
                    f"{rust_name}: rust={rust_constants[rust_name]} "
                    f"python={py_value} -- update tools/config_feasibility.py"
                ),
            )

    def test_zero_drain_no_depletion(self) -> None:
        # All drain rates 0 -> no buffer ever depletes; n_offline stays 0,
        # BASE is 0, so integrity stays at its initial value.
        episode = self.make_episode(max_ticks=1000, initial_integrity=100.0)
        report = cf.simulate_do_nothing(episode, [])
        self.assertIsNone(report.thermal_depletion_tick)
        self.assertIsNone(report.power_depletion_tick)
        self.assertIsNone(report.biofilter_depletion_tick)
        self.assertIsNone(report.time_to_loss_tick)
        self.assertTrue(report.survives_horizon)
        self.assertAlmostEqual(report.final_integrity, 100.0, places=10)

    def test_closed_form_depletion_tick(self) -> None:
        # Binary-exact drain (0.25 = 2^-2) so floating-point doesn't shift
        # the depletion tick by 1. initial=10, drain=0.25, dm=1.0 ->
        # buffer hits 0 at tick 39 (10 - 40 * 0.25 == 0 after the tick=39
        # iteration).
        episode = self.make_episode(
            max_ticks=200, thermal_drain=0.25,
        )
        report = cf.simulate_do_nothing(episode, [])
        self.assertEqual(report.thermal_depletion_tick, 39)
        self.assertIsNone(report.power_depletion_tick)
        self.assertIsNone(report.biofilter_depletion_tick)

    def test_zero_drain_rate_does_not_record_depletion(self) -> None:
        # `drain_rate = 0` with `initial_buffer = 0` would technically
        # satisfy `buffer <= 0.0` immediately, but the function guards
        # against false-positive depletion reports for zero-drain lanes.
        episode = self.make_episode(
            max_ticks=100, thermal_buffer=0.0, thermal_drain=0.0,
        )
        report = cf.simulate_do_nothing(episode, [])
        self.assertIsNone(report.thermal_depletion_tick)

    def test_depletion_order_recorded_correctly(self) -> None:
        # Binary-exact drains so depletion ticks are deterministic:
        # power 0.5 -> tick 19, thermal 0.25 -> tick 39, biofilter 0.125
        # -> tick 79.
        episode = self.make_episode(
            max_ticks=200,
            thermal_drain=0.25, power_drain=0.5, biofilter_drain=0.125,
        )
        report = cf.simulate_do_nothing(episode, [])
        self.assertEqual(report.power_depletion_tick, 19)
        self.assertEqual(report.thermal_depletion_tick, 39)
        self.assertEqual(report.biofilter_depletion_tick, 79)

    def test_loss_tick_consistency(self) -> None:
        # When integrity reaches 0, `time_to_loss_tick` is set and
        # `survives_horizon` is False. With all three buffers starting at
        # 0, n_offline=3 -> quadratic drain: per-tick integrity drain =
        # BASE + OFFLINE_UNIT * 9 + COLD = 0 + 27/60 + 0.02/60 ≈ 0.450.
        # Loss in ~12 ticks for initial_integrity=5.0; max_ticks=5000 is
        # plenty.
        episode = self.make_episode(
            max_ticks=5000, initial_integrity=5.0,
            thermal_buffer=0.0, thermal_drain=0.01,
            power_buffer=0.0, power_drain=0.01,
            biofilter_buffer=0.0, biofilter_drain=0.01,
        )
        report = cf.simulate_do_nothing(episode, [])
        self.assertIsNotNone(report.time_to_loss_tick)
        self.assertFalse(report.survives_horizon)
        self.assertEqual(report.final_integrity, 0.0)
        # Sanity: with the drain_rate > 0 guard, depletion ticks are 0
        # (buffer starts at 0 and the first drain step keeps it at 0).
        self.assertEqual(report.thermal_depletion_tick, 0)
        self.assertEqual(report.power_depletion_tick, 0)
        self.assertEqual(report.biofilter_depletion_tick, 0)

    def test_survives_horizon_implies_no_loss_tick(self) -> None:
        # Invariant: survives_horizon and time_to_loss_tick are mutually
        # exclusive views of the same outcome.
        for drain in (0.0, 0.001, 0.01):
            episode = self.make_episode(
                max_ticks=500, thermal_drain=drain,
                power_drain=drain, biofilter_drain=drain,
            )
            report = cf.simulate_do_nothing(episode, [])
            self.assertEqual(
                report.survives_horizon,
                report.time_to_loss_tick is None,
                f"inconsistent for drain={drain}: "
                f"survives={report.survives_horizon}, "
                f"loss_tick={report.time_to_loss_tick}",
            )


if __name__ == "__main__":
    unittest.main()
