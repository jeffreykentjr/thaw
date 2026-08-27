"""Offline tests for the Bedrock frontier-band harness (Workstream C1)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.rebuttal import run_frontier_band as band
from tools.rebuttal import run_frontier_matrix as frontier


class ConditionMatrixTest(unittest.TestCase):
    def test_eight_conditions_ten_seeds(self):
        specs = band.band_matrix(band.DEFAULT_MAX_STEPS)
        self.assertEqual(len(specs), 80)
        keys = {(s["condition_id"], s["seed"]) for s in specs}
        self.assertEqual(len(keys), 80)

    def test_condition_ids_are_model_by_rate(self):
        self.assertEqual(
            band.band_condition_ids(),
            (
                "terra_16hz",
                "terra_24hz",
                "terra_32hz",
                "terra_40hz",
                "luna_16hz",
                "luna_24hz",
                "luna_32hz",
                "luna_40hz",
            ),
        )

    def test_every_spec_is_realtime_async_default_prompt(self):
        for spec in band.band_matrix(band.DEFAULT_MAX_STEPS):
            self.assertIs(spec["realtime"], True)
            self.assertIs(spec["synchronous"], False)
            self.assertEqual(spec["prompt_variant"], "default")
            self.assertEqual(spec["provider"], "mantle")
            self.assertEqual(spec["config"], "route_phased")
            self.assertEqual(spec["context_limit"], band.CONTEXT_LIMIT)

    def test_tick_rate_tracks_condition(self):
        for spec in band.band_matrix(band.DEFAULT_MAX_STEPS):
            expected = int(spec["condition_id"].split("_")[1].removesuffix("hz"))
            self.assertEqual(spec["tick_rate"], expected)
            self.assertEqual(spec["rate"], expected)

    def test_max_steps_flows_into_specs(self):
        specs = band.band_matrix(777)
        self.assertTrue(all(s["max_steps"] == 777 for s in specs))

    def test_import_does_not_mutate_reused_runner(self):
        # Importing the band must not reconfigure run_frontier_matrix globals.
        self.assertEqual(frontier.BATCH_ID, "frontier-n10-v1")
        self.assertEqual(frontier.MAX_STEPS, 300)


class OutputLayoutTest(unittest.TestCase):
    def test_condition_output_paths_and_run_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            # resolve() so the expectation matches output_paths on platforms
            # where the tempdir is a symlink (macOS /var -> /private/var).
            out_dir = Path(tmp).resolve() / "frontier_band_v1"
            condition_dir = out_dir / "terra_24hz"
            spec = band.condition_specs("terra_24hz", band.DEFAULT_MAX_STEPS)[3]
            self.assertEqual(spec["seed"], 3)
            paths = frontier.output_paths(condition_dir, spec, 0)
            self.assertEqual(
                paths["trace"],
                condition_dir / "traces" / "terra_24hz_s3_a0.jsonl",
            )
            self.assertEqual(
                paths["log"], condition_dir / "logs" / "terra_24hz_s3_a0.log"
            )
            self.assertEqual(
                band.run_id_for(spec), "frontier-band-v1/terra_24hz/seed-3"
            )

    def test_summary_path_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            condition_dir = out_dir / "luna_16hz"
            self.assertEqual(
                condition_dir / "summary.jsonl",
                out_dir / "luna_16hz" / "summary.jsonl",
            )

    def test_band_command_uses_two_retries_and_no_sync_flag(self):
        spec = band.condition_specs("luna_40hz", band.DEFAULT_MAX_STEPS)[0]
        paths = {"trace": Path("/tmp/x.jsonl")}
        cmd = band.band_command(spec, paths)
        self.assertIn("--request-retries", cmd)
        self.assertEqual(cmd[cmd.index("--request-retries") + 1], "2")
        self.assertNotIn("--synchronous", cmd)
        self.assertNotIn("--no-realtime", cmd)
        self.assertEqual(cmd[cmd.index("--tick-rate") + 1], "40")
        self.assertEqual(
            cmd[cmd.index("--run-id") + 1],
            "frontier-band-v1/luna_40hz/seed-0",
        )

    def test_paused_matrix_is_synchronous_not_realtime(self):
        specs = band.band_matrix(band.DEFAULT_MAX_STEPS, paused=True)
        self.assertEqual(len(specs), 80)
        for spec in specs:
            self.assertIs(spec["synchronous"], True)
            self.assertIs(spec["realtime"], False)
            self.assertEqual(spec["injected_delay"], 0.0)

    def test_paused_command_emits_sync_and_no_realtime(self):
        spec = band.condition_specs(
            "terra_24hz", band.DEFAULT_MAX_STEPS, paused=True
        )[0]
        cmd = band.band_command(spec, {"trace": Path("/tmp/x.jsonl")})
        self.assertIn("--synchronous", cmd)
        self.assertIn("--no-realtime", cmd)
        self.assertNotIn("--injected-delay", cmd)
        # tick rate and identity still track the condition/seed.
        self.assertEqual(cmd[cmd.index("--tick-rate") + 1], "24")
        self.assertEqual(
            cmd[cmd.index("--run-id") + 1],
            "frontier-band-v1/terra_24hz/seed-0",
        )

    def test_injected_delay_command_is_realtime_with_delay_flag(self):
        spec = band.condition_specs(
            "terra_24hz", band.DEFAULT_MAX_STEPS, injected_delay=0.854
        )[0]
        self.assertIs(spec["synchronous"], False)
        self.assertIs(spec["realtime"], True)
        self.assertEqual(spec["injected_delay"], 0.854)
        cmd = band.band_command(spec, {"trace": Path("/tmp/x.jsonl")})
        self.assertNotIn("--synchronous", cmd)
        self.assertNotIn("--no-realtime", cmd)
        self.assertIn("--injected-delay", cmd)
        self.assertEqual(
            float(cmd[cmd.index("--injected-delay") + 1]), 0.854
        )

    def test_default_matrix_command_unchanged(self):
        # Continuous default still emits neither mode flag nor a delay.
        spec = band.condition_specs("luna_40hz", band.DEFAULT_MAX_STEPS)[0]
        self.assertEqual(spec["injected_delay"], 0.0)
        cmd = band.band_command(spec, {"trace": Path("/tmp/x.jsonl")})
        self.assertNotIn("--synchronous", cmd)
        self.assertNotIn("--no-realtime", cmd)
        self.assertNotIn("--injected-delay", cmd)

    def test_injected_delay_rejected_when_paused(self):
        # A paused spec must never carry a realtime-only injected delay.
        spec = band.band_matrix(
            band.DEFAULT_MAX_STEPS, paused=True
        )[0]
        spec = {**spec, "injected_delay": 0.5}
        with self.assertRaises(AssertionError):
            band.band_command(spec, {"trace": Path("/tmp/x.jsonl")})

    def test_select_conditions_and_seeds(self):
        self.assertEqual(len(band.select_conditions("all")), 8)
        self.assertEqual(
            band.select_conditions("terra_24hz,luna_16hz"),
            ["terra_24hz", "luna_16hz"],
        )
        self.assertEqual(band.select_seeds("0"), [0])
        self.assertEqual(band.select_seeds("0-2"), [0, 1, 2])
        self.assertEqual(band.select_seeds("7,3,3"), [3, 7])
        self.assertEqual(band.select_seeds("all"), list(range(10)))
        with self.assertRaises(SystemExit):
            band.select_conditions("nope_99hz")
        with self.assertRaises(SystemExit):
            band.select_seeds("42")


class SpendAccountingTest(unittest.TestCase):
    def test_row_cost_from_synthetic_tokens(self):
        row = {"tokens_prompt": 1_000_000, "tokens_completion": 0}
        self.assertAlmostEqual(band.row_cost_usd(row, 2.5, 10.0), 2.5)
        row = {"tokens_prompt": 0, "tokens_completion": 1_000_000}
        self.assertAlmostEqual(band.row_cost_usd(row, 2.5, 10.0), 10.0)
        row = {"tokens_prompt": 2_000_000, "tokens_completion": 500_000}
        self.assertAlmostEqual(band.row_cost_usd(row, 2.5, 10.0), 5.0 + 5.0)

    def test_row_cost_tolerates_missing_and_null_fields(self):
        self.assertEqual(band.row_cost_usd({}, 2.5, 10.0), 0.0)
        self.assertEqual(
            band.row_cost_usd(
                {"tokens_prompt": None, "tokens_completion": None}, 2.5, 10.0
            ),
            0.0,
        )

    def test_trace_rows_and_file_cost(self):
        rows = [
            {"tokens_prompt": 100_000, "tokens_completion": 10_000}
            for _ in range(4)
        ]
        # per row: 0.25 + 0.10 = 0.35 ; x4 = 1.40
        self.assertAlmostEqual(
            band.trace_rows_cost_usd(rows, 2.5, 10.0), 1.40, places=6
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text(
                "".join(json.dumps(r) + "\n" for r in rows)
            )
            self.assertAlmostEqual(
                band.trace_file_cost_usd(path, 2.5, 10.0), 1.40, places=6
            )

    def _write_trace(self, out_dir, condition_id, slug, n_rows, prompt, comp):
        traces = out_dir / condition_id / "traces"
        traces.mkdir(parents=True, exist_ok=True)
        rows = [
            {"tokens_prompt": prompt, "tokens_completion": comp}
            for _ in range(n_rows)
        ]
        (traces / f"{slug}.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows)
        )

    def test_cumulative_and_observed_max_over_out_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            # episode A: 100 rows x (1M prompt, 0) at $2.5 -> $250
            self._write_trace(out_dir, "terra_24hz", "s0_a0", 100, 1_000_000, 0)
            # episode B: 50 rows x (1M prompt, 0) -> $125
            self._write_trace(out_dir, "luna_16hz", "s1_a0", 50, 1_000_000, 0)
            cumulative = band.cumulative_spend_usd(out_dir, 2.5, 10.0)
            self.assertAlmostEqual(cumulative, 375.0, places=4)
            self.assertAlmostEqual(
                band.observed_max_episode_cost_usd(out_dir, 2.5, 10.0),
                250.0,
                places=4,
            )

    def test_next_estimate_is_conservative(self):
        # never below floor, never below observed max
        self.assertEqual(band.next_episode_estimate_usd([], 30.0), 30.0)
        self.assertEqual(band.next_episode_estimate_usd([12.0, 40.0], 30.0), 40.0)
        self.assertEqual(band.next_episode_estimate_usd([5.0, 9.0], 30.0), 30.0)

    def test_projected_would_exceed_cap(self):
        self.assertFalse(band.projected_would_exceed_cap(0.0, 30.0, None))
        self.assertFalse(band.projected_would_exceed_cap(10.0, 20.0, 30.0))
        self.assertTrue(band.projected_would_exceed_cap(10.0, 20.01, 30.0))

    def test_gate_triggers_at_the_right_point(self):
        # 10 episodes of $10; floor $10; cap $35.
        # launch when current + max(floor, observed_max) <= cap:
        #   seed0: 0+10=10  seed1: 10+10=20  seed2: 20+10=30  (all launch)
        #   seed3: 30+10=40 > 35 -> STOP. 3 launched, $30 realised.
        launched, spent = band.simulate_spend_gate([10.0] * 10, cap=35.0, floor=10.0)
        self.assertEqual(launched, 3)
        self.assertEqual(spent, 30.0)

    def test_gate_never_exceeds_cap_with_variable_costs(self):
        costs = [8.0, 8.0, 8.0, 8.0, 8.0]
        for cap in (0.0, 8.0, 15.9, 16.0, 24.0, 100.0):
            launched, spent = band.simulate_spend_gate(costs, cap=cap, floor=8.0)
            self.assertLessEqual(spent, cap + 1e-9)
            self.assertLessEqual(launched, len(costs))

    def test_gate_disabled_without_cap(self):
        launched, spent = band.simulate_spend_gate([10.0] * 10, cap=None, floor=10.0)
        self.assertEqual(launched, 10)
        self.assertEqual(spent, 100.0)


class AccountingRuleTest(unittest.TestCase):
    def _rec(self, seed, outcome, status="complete", attempt=0):
        return {
            "condition_id": "terra_24hz",
            "seed": seed,
            "attempt": attempt,
            "status": status,
            "primary_outcome": outcome,
        }

    def test_provider_failure_excluded_from_denominator(self):
        specs = [
            {"condition_id": "terra_24hz", "seed": i} for i in range(6)
        ]
        records = [
            self._rec(0, "win"),
            self._rec(1, "win"),
            self._rec(2, "loss"),
            self._rec(3, "provider_failure"),
            self._rec(
                4, "infrastructure_failure", status="infrastructure_failure"
            ),
            self._rec(5, "wall_budget_exhausted"),
        ]
        acc = band.compute_accounting(records, specs)
        # denominator = win(2) + loss(1) + wall_budget(1) = 4
        self.assertEqual(acc["denominator"], 4)
        self.assertEqual(acc["wins"], 2)
        self.assertAlmostEqual(acc["win_rate"], 0.5)
        self.assertEqual(acc["provider_failure"], 1)
        self.assertEqual(acc["infrastructure_failure"], 1)
        self.assertIn("provider_failure", acc["denominator_excludes"])

    def test_latest_attempt_wins_over_earlier_infra_failure(self):
        specs = [{"condition_id": "terra_24hz", "seed": 0}]
        records = [
            self._rec(
                0, "infrastructure_failure",
                status="infrastructure_failure", attempt=0,
            ),
            self._rec(0, "win", attempt=1),
        ]
        acc = band.compute_accounting(records, specs)
        self.assertEqual(acc["wins"], 1)
        self.assertEqual(acc["denominator"], 1)
        self.assertAlmostEqual(acc["win_rate"], 1.0)

    def test_not_run_seeds_excluded_from_denominator(self):
        specs = [{"condition_id": "terra_24hz", "seed": i} for i in range(4)]
        records = [self._rec(0, "win"), self._rec(1, "loss")]
        acc = band.compute_accounting(records, specs)
        self.assertEqual(acc["not_run"], 2)
        self.assertEqual(acc["denominator"], 2)
        self.assertAlmostEqual(acc["win_rate"], 0.5)

    def test_all_provider_failure_yields_no_denominator(self):
        specs = [{"condition_id": "terra_24hz", "seed": i} for i in range(3)]
        records = [self._rec(i, "provider_failure") for i in range(3)]
        acc = band.compute_accounting(records, specs)
        self.assertEqual(acc["denominator"], 0)
        self.assertIsNone(acc["win_rate"])


if __name__ == "__main__":
    unittest.main()
