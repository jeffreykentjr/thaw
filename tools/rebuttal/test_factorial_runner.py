"""Focused tests for the strict local factorial runner."""

from __future__ import annotations

import json
import math
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tools.rebuttal import run_factorial_matrix as runner
from tools.rebuttal.package_factorial_artifacts import resolve_batch_artifact


class FactorialRunnerTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.out_dir = Path(self.temporary_directory.name)
        for child in ("logs", "actions", "attempts"):
            (self.out_dir / child).mkdir()
        self.spec = runner.matrix()[0]

    def test_packaged_absolute_path_rebinds_to_supplied_batch(self):
        artifact = self.out_dir / "actions" / "run.jsonl.gz"
        artifact.write_bytes(b"fixture")
        persisted = (
            f"/old/checkout/rebuttal/runs/{self.out_dir.name}/"
            "actions/run.jsonl.gz"
        )
        self.assertEqual(
            resolve_batch_artifact(persisted, self.out_dir),
            artifact.resolve(),
        )

    def valid_result(self, spec=None, **overrides):
        spec = spec or self.spec
        result = {
            "agent": "heuristic",
            "config": spec["config"],
            "seed": spec["seed"],
            "steps": 1,
            "total_reward": 1.25,
            "synchronous": True,
            "action_interval_ticks": spec["k"] if spec["k"] else None,
            "action_interval_jitter_cv": 0.5,
            "reward_attribution": runner.REWARD_ATTRIBUTION,
            "outcome": "loss",
            "mode": "endurance",
            "prompt_variant": "default",
            "survival_ticks": 100,
            "tick_rate": 60.0,
        }
        result.update(overrides)
        return result

    def action_row(self, spec=None, **overrides):
        spec = spec or self.spec
        row = {
            "step": 1,
            "agent_id": 0,
            "tick": 10,
            "action_name": "deposit",
            "config": spec["config"],
            "seed": spec["seed"],
            "synchronous": True,
            "throttle_hz": None,
            "action_interval_ticks": spec["k"] if spec["k"] else None,
            "action_interval_jitter_cv": 0.5,
            "reward": 0.3,
            "corruption_phase": "clean",
        }
        row.update(overrides)
        return row

    def complete_record(self, spec=None, **result_overrides):
        spec = spec or self.spec
        result = self.valid_result(spec, **result_overrides)
        return {
            "batch_id": runner.BATCH_ID,
            **spec,
            "attempt": 0,
            "status": "complete",
            "result": result,
            "credited_deposits": 1,
        }

    def test_matrix_is_exactly_four_by_two_by_thirty(self):
        matrix = runner.matrix()
        self.assertEqual(len(matrix), 240)
        self.assertEqual(runner.OBSERVATION_COUNT, 240)
        self.assertEqual(runner.CELL_COUNT, 8)
        self.assertEqual(len({row["run_id"] for row in matrix}), 240)
        self.assertEqual(len({runner.observation_key(row) for row in matrix}), 240)
        self.assertEqual({row["seed"] for row in matrix}, set(range(30)))
        self.assertEqual({row["k"] for row in matrix}, {0, 10})
        self.assertEqual({row["synchronous"] for row in matrix}, {True})
        self.assertEqual({row["no_realtime"] for row in matrix}, {True})
        self.assertEqual(
            {row["action_interval_jitter_cv"] for row in matrix}, {0.5}
        )
        self.assertEqual(len({row["config"] for row in matrix}), 4)
        # The dropped graph factor must not reappear anywhere in the matrix.
        self.assertNotIn("graph", runner.FACTOR_NAMES)
        self.assertTrue(all("graph" not in row for row in matrix))

    def test_command_pins_synchronous_fast_forward_cv_and_k(self):
        for k in runner.K_LEVELS:
            with self.subTest(k=k):
                spec = next(row for row in runner.matrix() if row["k"] == k)
                paths = runner.output_paths(self.out_dir, spec, 0)
                command = runner.command(spec, paths)
                self.assertIn("--no-realtime", command)
                self.assertIn("--synchronous", command)
                cv_index = command.index("--action-interval-jitter-cv")
                self.assertEqual(command[cv_index + 1], "0.5")
                if k == 0:
                    self.assertNotIn("--action-interval-ticks", command)
                else:
                    k_index = command.index("--action-interval-ticks")
                    self.assertEqual(command[k_index + 1], "10")

    def test_result_parser_rejects_duplicates_multiple_and_nonfinite(self):
        valid = json.dumps(self.valid_result())
        cases = (
            f"RESULT_JSON: {valid}\nRESULT_JSON: {valid}\n",
            'RESULT_JSON: {"agent":"heuristic","agent":"other"}\n',
            'RESULT_JSON: {"total_reward":NaN}\n',
        )
        for output in cases:
            with self.subTest(output=output):
                result, error = runner.parse_result(output)
                self.assertIsNone(result)
                self.assertIsNotNone(error)

    def test_result_validation_rejects_identity_and_type_confounds(self):
        valid = self.valid_result()
        for field, value in (
            ("agent", "dp_replay"),
            ("config", "route_phased"),
            ("seed", False),
            ("synchronous", 1),
            ("action_interval_jitter_cv", "0.5"),
            ("reward_attribution", "dispatch_time_v1"),
            ("steps", 1.0),
            ("total_reward", True),
            ("outcome", "incomplete"),
            ("survival_ticks", 100.0),
            ("tick_rate", 30),
        ):
            with self.subTest(field=field):
                result = {**valid, field: value}
                self.assertIsNotNone(
                    runner.result_validation_error(result, self.spec)
                )

    def test_action_log_is_strict_and_counts_only_credited_deposits(self):
        path = self.out_dir / "actions.jsonl"
        rows = [
            self.action_row(step=1, reward=0.3),
            self.action_row(step=2, reward=-0.1),
            self.action_row(
                step=3, action_name="gather", reward=0.05
            ),
        ]
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows),
            encoding="utf-8",
        )
        result = self.valid_result(steps=3)
        deposits, error = runner.validate_action_log(
            path, result, self.spec
        )
        self.assertIsNone(error)
        self.assertEqual(deposits, 1)

        rows[1]["seed"] = 29
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows),
            encoding="utf-8",
        )
        deposits, error = runner.validate_action_log(
            path, result, self.spec
        )
        self.assertIsNone(deposits)
        self.assertIn("seed", error)

    def test_attempt_journal_and_summary_are_append_safe(self):
        paths = runner.output_paths(self.out_dir, self.spec, 0)
        record = runner.running_record(
            self.spec, 0, paths, runner.command(self.spec, paths)
        )
        runner.persist_journal(self.out_dir, self.spec, 0, record)
        recovered = runner.recover_records(self.out_dir, [])
        self.assertEqual(recovered, [record])

        summary = self.out_dir / "summary.jsonl"
        known = set()
        runner.append_summary_records(summary, known, [record])
        runner.append_summary_records(summary, known, [record])
        self.assertEqual(len(runner.load_jsonl(summary)), 1)

    def test_retry_policy_retains_two_attempts_and_never_replaces_valid(self):
        infrastructure = {
            **self.complete_record(),
            "status": "infrastructure_failure",
            "result": None,
        }
        complete = self.complete_record()
        with mock.patch.object(
            runner,
            "run_attempt",
            side_effect=[infrastructure, complete],
        ) as run_attempt:
            records = runner.run_observation(
                self.out_dir, self.spec, [], 10.0
            )
        self.assertEqual(len(records), 2)
        self.assertEqual(run_attempt.call_count, 2)

        with mock.patch.object(runner, "run_attempt") as run_attempt:
            records = runner.run_observation(
                self.out_dir, self.spec, [complete], 10.0
            )
        self.assertEqual(records, [])
        run_attempt.assert_not_called()

        with mock.patch.object(runner, "run_attempt") as run_attempt:
            records = runner.run_observation(
                self.out_dir,
                self.spec,
                [
                    {**infrastructure, "attempt": 0},
                    {**infrastructure, "attempt": 1},
                ],
                10.0,
            )
        self.assertEqual(records, [])
        run_attempt.assert_not_called()

    def test_manifest_distinguishes_observations_from_attempts(self):
        manifest = runner.make_manifest(
            {
                "commit": "abc",
                "upstream_commit": "abc",
                "clean_status": "",
            },
            {"runner_sha256": "hash"},
            300.0,
        )
        self.assertEqual(manifest["expected_observation_count"], 240)
        self.assertEqual(len(manifest["observation_inventory"]), 240)
        self.assertEqual(manifest["attempt_count"], 0)
        self.assertEqual(manifest["valid_observation_count"], 0)
        self.assertIn("not additional observations", manifest["attempt_policy"])

    def test_analysis_requires_exact_complete_inventory(self):
        with self.assertRaisesRegex(RuntimeError, "all 240"):
            runner.compute_analysis([self.complete_record()])

    def _factorial_records(self, reward_offsets=None):
        """Synthetic complete records over the full 3-factor matrix.

        reward_offsets, when given, maps seed -> additive reward offset so
        a cell gains a controllable within-cell variance for testing the
        contrast standard errors. Every cell receives the same offsets, so
        the cell means are unchanged and each cell shares one variance.
        """
        records = []
        for spec in runner.matrix():
            s_code = -1 if spec["scientists"] == 2 else 1
            d_code = -1 if spec["drains"] == "asymmetric" else 1
            k_code = -1 if spec["k"] == 0 else 1
            win = s_code == 1
            survival = 1000 + 2 * d_code
            reward = 10 + 4 * k_code
            if reward_offsets is not None:
                reward = reward + reward_offsets[spec["seed"]]
            deposits = 20 + 5 * s_code * d_code * k_code
            result = self.valid_result(
                spec,
                steps=0,
                outcome="win" if win else "loss",
                survival_ticks=survival,
                total_reward=reward,
            )
            records.append(
                {
                    "batch_id": runner.BATCH_ID,
                    **spec,
                    "attempt": 0,
                    "status": "complete",
                    "result": result,
                    "credited_deposits": deposits,
                }
            )
        return records

    def test_analysis_reports_all_cells_and_seven_contrasts(self):
        analysis = runner.compute_analysis(self._factorial_records())
        self.assertEqual(len(analysis["cells"]), 8)
        self.assertEqual(len(analysis["contrasts"]), 7)
        self.assertEqual(analysis["observation_count"], 240)
        self.assertEqual(analysis["cell_count"], 8)
        self.assertEqual(analysis["jitter_cv"], 0.5)
        serialized = json.dumps(analysis)
        self.assertNotIn("p_value", serialized)
        self.assertNotIn("graph", serialized)
        # This synthetic set is constant within each cell, so every cell is
        # zero-variance and reports std/sem of 0.
        for cell in analysis["cells"]:
            self.assertEqual(cell["n"], 30)
            for metric in runner.METRIC_NAMES:
                self.assertEqual(cell["metrics"][metric]["std"], 0.0)
                self.assertEqual(cell["metrics"][metric]["sem"], 0.0)
                self.assertEqual(
                    cell["metrics"][metric]["range"][0],
                    cell["metrics"][metric]["range"][1],
                )
        self.assertEqual(analysis["cells_with_within_cell_variance"], 0)

        contrasts = {
            tuple(row["factors"]): row["metrics"]
            for row in analysis["contrasts"]
        }
        self.assertEqual(contrasts[("scientists",)]["outcome"]["estimate"], 1.0)
        self.assertEqual(contrasts[("drains",)]["survival"]["estimate"], 4.0)
        self.assertEqual(contrasts[("k",)]["reward"]["estimate"], 8.0)
        self.assertEqual(
            contrasts[("scientists", "drains", "k")]["deposits"]["estimate"],
            10.0,
        )
        # Zero within-cell variance implies zero-width intervals.
        for row in analysis["contrasts"]:
            for metric in runner.METRIC_NAMES:
                cell = row["metrics"][metric]
                self.assertEqual(cell["standard_error"], 0.0)
                self.assertEqual(cell["ci95"], [cell["estimate"], cell["estimate"]])

    def test_analysis_contrast_standard_errors_use_within_cell_variance(self):
        offsets = {seed: float(seed) - 14.5 for seed in range(30)}
        _, _, sem = runner._sample_moments(list(offsets.values()))
        self.assertGreater(sem, 0.0)
        analysis = runner.compute_analysis(
            self._factorial_records(reward_offsets=offsets)
        )
        self.assertEqual(analysis["cells_with_within_cell_variance"], 8)
        for cell in analysis["cells"]:
            self.assertAlmostEqual(cell["metrics"]["reward"]["sem"], sem)
        # Contrast SE = (2/CELL_COUNT) * sqrt(sum_i sem_i^2) over 8 cells.
        expected_se = (2.0 / runner.CELL_COUNT) * math.sqrt(
            runner.CELL_COUNT * sem * sem
        )
        for row in analysis["contrasts"]:
            reward = row["metrics"]["reward"]
            self.assertAlmostEqual(reward["standard_error"], expected_se)
            lo, hi = reward["ci95"]
            self.assertAlmostEqual(
                hi - lo, 2 * runner.Z95 * expected_se
            )
            self.assertLess(lo, reward["estimate"])
            self.assertGreater(hi, reward["estimate"])

    def test_finalize_attempt_classifies_bad_result_as_infrastructure(self):
        paths = runner.output_paths(self.out_dir, self.spec, 0)
        running = runner.running_record(
            self.spec, 0, paths, runner.command(self.spec, paths)
        )
        running["_monotonic_started"] = time.monotonic()
        record = runner.finalize_attempt(
            out_dir=self.out_dir,
            spec=self.spec,
            attempt=0,
            running=running,
            output="no result\n",
            returncode=0,
            timed_out=False,
        )
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertIn("exactly one", record["result_validation_error"])
        self.assertTrue(paths["log"].is_file())
        self.assertTrue(
            runner.journal_path(self.out_dir, self.spec, 0).is_file()
        )

    def test_recovery_reparses_retained_result_log(self):
        paths = runner.output_paths(self.out_dir, self.spec, 0)
        paths["actions"].write_text(
            json.dumps(self.action_row()) + "\n", encoding="utf-8"
        )
        running = runner.running_record(
            self.spec, 0, paths, runner.command(self.spec, paths)
        )
        running["_monotonic_started"] = time.monotonic()
        result = self.valid_result()
        record = runner.finalize_attempt(
            out_dir=self.out_dir,
            spec=self.spec,
            attempt=0,
            running=running,
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=0,
            timed_out=False,
        )
        self.assertEqual(record["status"], "complete")
        runner.validate_records(
            self.out_dir, [record], [self.spec]
        )

        changed = {
            **record,
            "result": {**record["result"], "total_reward": 9.0},
        }
        with self.assertRaisesRegex(RuntimeError, "log mismatch"):
            runner.validate_records(
                self.out_dir, [changed], [self.spec]
            )


if __name__ == "__main__":
    unittest.main()
