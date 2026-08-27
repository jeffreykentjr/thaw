"""Offline tests for the preregistered guided experiment runner."""

from __future__ import annotations

import json
import signal
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tools.rebuttal import run_guided_matrix as runner


class GuidedRunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out_dir = Path(self.tmp.name) / "guided"

    def args(self, phase, rates=None, resume=False):
        return SimpleNamespace(
            phase=phase,
            rates=rates,
            resume=resume,
            out_dir=self.out_dir,
        )

    def record(
        self,
        rate,
        result_outcome,
        *,
        synchronous=False,
        seed=0,
        attempt=0,
        status="complete",
        interrupted_signal=None,
    ):
        condition = runner.condition_id(rate, synchronous)
        return {
            "batch_id": runner.BATCH_ID,
            "condition_id": condition,
            "tick_rate": rate,
            "seed": seed,
            "synchronous": synchronous,
            "attempt": attempt,
            "status": status,
            "interrupted_signal": interrupted_signal,
            "result": {"outcome": result_outcome},
        }

    def valid_result(self, **overrides):
        result = {
            "agent": "dp_replay",
            "config": runner.EPISODE,
            "seed": 0,
            "synchronous": False,
            "guided_mantle": True,
            "steps": 1,
            "outcome": "win",
            "skipped_unresolved": 0,
            "move_mismatches": 0,
            "rate_limit_skips": 0,
            "overrun_rounds": 0,
            "max_round_overrun_ticks": 0,
            "total_reward": 0.0,
            "dp_min": 1.0,
            "action_interval_jitter_cv": 0.0,
            "action_interval_ticks": None,
            "reward_attribution": "dispatch_time_v1",
        }
        result.update(overrides)
        return result

    def write_phase(self, phase, records, **manifest_values):
        phase_dir = self.out_dir / phase
        phase_dir.mkdir(parents=True)
        (phase_dir / "summary.jsonl").write_text(
            "".join(json.dumps(record) + "\n" for record in records)
        )
        manifest = {"status": "complete", **manifest_values}
        (phase_dir / "manifest.json").write_text(json.dumps(manifest))

    def write_winning_smoke(self):
        self.write_phase(
            "smoke",
            [self.record(60, "win", synchronous=True)],
            gate_result="win",
        )

    def test_canonical_condition_ids(self):
        self.assertEqual(
            runner.condition_id(60, True), "terra_dp_guided_60hz_paused"
        )
        # The paused arm is rate-parameterized like the continuous arm
        # (#192); paused condition ids carry the rate.
        self.assertEqual(
            runner.condition_id(24, True), "terra_dp_guided_24hz_paused"
        )
        self.assertEqual(
            runner.condition_id(24, False), "terra_dp_guided_24hz_continuous"
        )

    def test_smoke_is_exactly_one_paused_seed(self):
        self.assertEqual(
            runner.phase_specs(self.args("smoke")), [(60, 0, True)]
        )

    def test_pilot_is_preregistered_seed_zero_grid(self):
        self.assertEqual(
            runner.phase_specs(self.args("pilot")),
            [
                (16, 0, False),
                (24, 0, False),
                (32, 0, False),
                (40, 0, False),
            ],
        )

    def test_paused_matches_continuous_rates_and_holdout_seeds(self):
        # #192: the paused arm runs the SAME preregistered confirmation
        # rate grid and the SAME held-out seeds as the continuous arm, so
        # every paused cell has a matched continuous cell; no more welding
        # the paused control to a single 60 Hz cell.
        specs = runner.phase_specs(self.args("paused"))
        self.assertEqual(
            specs,
            [
                (rate, seed, True)
                for rate in runner.CONFIRMATION_RATES
                for seed in range(1, 11)
            ],
        )

    def test_confirmation_is_preregistered_rates_and_ten_held_out_seeds(self):
        specs = runner.phase_specs(self.args("confirmation"))
        self.assertEqual(
            specs,
            [
                (rate, seed, False)
                for rate in runner.CONFIRMATION_RATES
                for seed in range(1, 11)
            ],
        )

    def test_confirmation_rates_are_preregistered_constants(self):
        self.assertEqual(len(runner.CONFIRMATION_RATES), 2)
        self.assertTrue(
            set(runner.CONFIRMATION_RATES) <= set(runner.INITIAL_RATES)
        )

    def test_seed_zero_never_enters_estimand_phases(self):
        # Seed 0 is the selection-only smoke gate; it must not appear in
        # any phase whose runs feed an estimand denominator (#192).
        for phase in ("confirmation", "paused"):
            with self.subTest(phase=phase):
                seeds = {
                    seed
                    for _, seed, _ in runner.phase_specs(self.args(phase))
                }
                self.assertNotIn(0, seeds)

    def test_command_emits_matched_mode_flags(self):
        paths = {
            key: Path(self.tmp.name) / key
            for key in ("log", "actions", "trace", "guidance")
        }
        paused = runner.command((24, 1, True), paths)
        self.assertIn("--synchronous", paused)
        self.assertIn("--no-realtime", paused)
        self.assertIn("24", paused)
        continuous = runner.command((24, 1, False), paths)
        self.assertNotIn("--synchronous", continuous)
        self.assertNotIn("--no-realtime", continuous)

    def test_high_extension_stops_after_first_boundary(self):
        self.write_phase(
            "pilot",
            [self.record(rate, "win") for rate in runner.INITIAL_RATES],
        )
        self.assertEqual(
            runner.next_extension_specs(self.out_dir), [(48, 0, False)]
        )
        self.assertEqual(
            runner.phase_specs(self.args("extension"), self.out_dir),
            [(48, 0, False), (60, 0, False)],
        )
        self.write_phase("extension", [self.record(48, "loss")])
        self.assertEqual(runner.next_extension_specs(self.out_dir), [])
        self.assertEqual(
            runner.phase_specs(self.args("extension"), self.out_dir),
            [(48, 0, False), (60, 0, False)],
        )

    def test_low_extension_stops_after_first_boundary(self):
        self.write_phase(
            "pilot",
            [self.record(rate, "loss") for rate in runner.INITIAL_RATES],
        )
        self.assertEqual(
            runner.next_extension_specs(self.out_dir), [(12, 0, False)]
        )
        self.write_phase("extension", [self.record(12, "win")])
        self.assertEqual(runner.next_extension_specs(self.out_dir), [])

    def test_phase_lock_rejects_concurrent_runner(self):
        with runner.phase_execution_lock(self.out_dir, "smoke"):
            with self.assertRaisesRegex(RuntimeError, "holds"):
                with runner.phase_execution_lock(self.out_dir, "smoke"):
                    self.fail("concurrent lock unexpectedly acquired")

    def test_confirmation_specs_ignore_pilot_outcomes(self):
        # #192: confirmation rates are preregistered constants, not a
        # quantity derived from n=1 seed-0 pilot outcomes.
        outcomes = {16: "loss", 24: "loss", 32: "win", 40: "win"}
        self.write_phase(
            "pilot",
            [self.record(rate, value) for rate, value in outcomes.items()],
        )
        self.assertEqual(
            runner.phase_specs(self.args("confirmation"), self.out_dir),
            [
                (rate, seed, False)
                for rate in runner.CONFIRMATION_RATES
                for seed in range(1, 11)
            ],
        )

    def test_pilot_requires_winning_smoke(self):
        with self.assertRaisesRegex(RuntimeError, "smoke"):
            runner.validate_phase_preconditions(
                self.args("pilot"), self.out_dir
            )
        self.write_phase(
            "smoke",
            [self.record(60, "loss", synchronous=True)],
            gate_result="loss",
        )
        with self.assertRaisesRegex(RuntimeError, "did not win"):
            runner.validate_phase_preconditions(
                self.args("pilot"), self.out_dir
            )

    def test_confirmation_rejects_user_selected_rates(self):
        with self.assertRaisesRegex(ValueError, "preregistered"):
            runner.validate_phase_preconditions(
                self.args("confirmation", [16, 24]), self.out_dir
            )

    def test_confirmation_requires_winning_smoke(self):
        with self.assertRaisesRegex(RuntimeError, "smoke"):
            runner.validate_phase_preconditions(
                self.args("confirmation"), self.out_dir
            )
        self.write_winning_smoke()
        self.assertIsNone(
            runner.validate_phase_preconditions(
                self.args("confirmation"), self.out_dir
            )
        )

    def test_plan_divergence_exit_is_complete_observation(self):
        # dp_replay exits non-zero on its #197 hard gate while emitting a
        # valid RESULT_JSON with outcome plan_divergence. The runner must
        # keep that as a complete (non-win) observation, not retry it as
        # an infrastructure failure.
        phase_dir = self.out_dir / "confirmation"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(phase_dir, (32, 1, False), 0)
        result = self.valid_result(seed=1, outcome="plan_divergence")
        record = runner.build_attempt_record(
            out_dir=phase_dir,
            spec=(32, 1, False),
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-08-27T00:00:00+00:00",
            started=runner.time.monotonic(),
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=1,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "complete")

    def test_nonzero_exit_without_divergence_stays_infrastructure(self):
        phase_dir = self.out_dir / "confirmation"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(phase_dir, (32, 1, False), 0)
        result = self.valid_result(seed=1)
        record = runner.build_attempt_record(
            out_dir=phase_dir,
            spec=(32, 1, False),
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-08-27T00:00:00+00:00",
            started=runner.time.monotonic(),
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=1,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "infrastructure_failure")

    def test_result_schema_requires_overrun_fields(self):
        for field in ("overrun_rounds", "max_round_overrun_ticks"):
            result = self.valid_result()
            result.pop(field)
            with self.subTest(field=field):
                self.assertIn(
                    field,
                    runner.result_validation_error(result, (24, 0, False)),
                )

    def test_smoke_loss_blocks_phase_and_process_exit(self):
        loss = self.record(60, "loss", synchronous=True)
        with (
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
            mock.patch.object(runner, "run_attempt", return_value=loss),
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            code = runner.execute_phase(self.args("smoke"))
        self.assertEqual(code, 3)
        manifest = runner.phase_manifest(self.out_dir, "smoke")
        self.assertEqual(manifest["status"], "blocked")
        self.assertEqual(manifest["gate_result"], "loss")

    def test_infrastructure_failure_is_retried_and_retained(self):
        failed = self.record(
            60,
            "infrastructure_failure",
            synchronous=True,
            status="infrastructure_failure",
        )
        won = self.record(60, "win", synchronous=True, attempt=1)
        with (
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
            mock.patch.object(
                runner, "run_attempt", side_effect=[failed, won]
            ) as run,
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            code = runner.execute_phase(self.args("smoke"))
        self.assertEqual(code, 0)
        self.assertEqual(run.call_count, 2)
        rows = runner.phase_records(self.out_dir, "smoke")
        self.assertEqual([row["attempt"] for row in rows], [0, 1])

    def test_resume_does_not_repeat_completed_observation(self):
        self.write_phase(
            "smoke",
            [self.record(60, "win", synchronous=True)],
            gate_result="win",
        )
        manifest_path = self.out_dir / "smoke" / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["specs"] = runner.make_manifest(
            {"commit": "abc", "upstream_commit": "abc"},
            self.args("smoke"),
            [(60, 0, True)],
            [],
        )["specs"]
        manifest_path.write_text(json.dumps(manifest))
        with (
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
            mock.patch.object(runner, "run_attempt") as run,
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
            mock.patch.object(
                runner,
                "require_resume_preflight",
                return_value={
                    "commit": "abc",
                    "upstream_commit": "abc",
                    "clean_status": "resume artifacts only",
                },
            ),
        ):
            code = runner.execute_phase(self.args("smoke", resume=True))
        self.assertEqual(code, 0)
        run.assert_not_called()

    def test_resume_preserves_smoke_loss_gate(self):
        self.write_phase(
            "smoke",
            [self.record(60, "loss", synchronous=True)],
            gate_result="loss",
        )
        manifest_path = self.out_dir / "smoke" / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["specs"] = runner.make_manifest(
            {"commit": "abc", "upstream_commit": "abc"},
            self.args("smoke"),
            [(60, 0, True)],
            [],
        )["specs"]
        manifest_path.write_text(json.dumps(manifest))
        with (
            mock.patch.object(
                runner,
                "require_resume_preflight",
                return_value={
                    "commit": "abc",
                    "upstream_commit": "abc",
                    "clean_status": "resume artifacts only",
                },
            ),
            mock.patch.object(runner, "run_attempt") as run,
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            code = runner.execute_phase(self.args("smoke", resume=True))
        self.assertEqual(code, 3)
        run.assert_not_called()
        self.assertEqual(
            runner.phase_manifest(self.out_dir, "smoke")["gate_result"],
            "loss",
        )

    def test_interrupted_attempt_is_returned_for_persistence(self):
        phase_dir = self.out_dir / "smoke"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)

        class FakeProcess:
            pid = 123
            returncode = -signal.SIGTERM

            def __init__(self):
                self.calls = 0

            def communicate(self, timeout=None):
                self.calls += 1
                if self.calls == 1:
                    raise runner.RunnerSignal(signal.SIGTERM)
                return ("partial output\n", None)

            def poll(self):
                return self.returncode

        fake = FakeProcess()
        with (
            mock.patch.object(runner.subprocess, "Popen", return_value=fake),
            mock.patch.object(runner, "terminate_process_group"),
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            result = runner.run_attempt(
                phase_dir, (60, 0, True), attempt=0
            )
        self.assertEqual(result["interrupted_signal"], signal.SIGTERM)
        self.assertEqual(result["status"], "infrastructure_failure")
        self.assertEqual(
            Path(result["paths"]["log"]).read_text(), "partial output\n"
        )

    def test_child_startup_failure_is_retained_as_infrastructure(self):
        phase_dir = self.out_dir / "smoke"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        with (
            mock.patch.object(
                runner.subprocess,
                "Popen",
                side_effect=OSError("cannot exec"),
            ),
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            result = runner.run_attempt(
                phase_dir, (60, 0, True), attempt=0
            )
        self.assertEqual(result["status"], "infrastructure_failure")
        self.assertIn(
            "cannot exec", Path(result["paths"]["log"]).read_text()
        )

    def test_post_child_exception_leaves_started_attempt_journal(self):
        phase_dir = self.out_dir / "smoke"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)

        class FinishedProcess:
            pid = 123
            returncode = 0

            def communicate(self, timeout=None):
                return ("RESULT_JSON: {}\n", None)

        with (
            mock.patch.object(
                runner.subprocess, "Popen", return_value=FinishedProcess()
            ),
            mock.patch.object(
                runner,
                "build_attempt_record",
                side_effect=runner.RunnerSignal(signal.SIGTERM),
            ),
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            with self.assertRaises(runner.RunnerSignal):
                runner.run_attempt(phase_dir, (60, 0, True), attempt=0)
        journals = list((phase_dir / "attempts").glob("*.json"))
        self.assertEqual(len(journals), 1)
        self.assertEqual(
            json.loads(journals[0].read_text())["status"], "running"
        )

    def test_signal_after_popen_terminates_owned_child(self):
        phase_dir = self.out_dir / "smoke"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)

        class RunningProcess:
            pid = 123
            returncode = -signal.SIGTERM

        process = RunningProcess()

        context_calls = 0

        @contextmanager
        def signal_on_popen_exit():
            nonlocal context_calls
            context_calls += 1
            yield
            if context_calls == 2:
                raise runner.RunnerSignal(signal.SIGTERM)

        with (
            mock.patch.object(
                runner.subprocess, "Popen", return_value=process
            ),
            mock.patch.object(
                runner,
                "deferred_termination_signals",
                signal_on_popen_exit,
            ),
            mock.patch.object(
                runner, "terminate_process_group"
            ) as terminate,
            mock.patch.object(runner, "SIMULATOR", Path(sys.executable)),
        ):
            result = runner.run_attempt(
                phase_dir, (60, 0, True), attempt=0
            )
        terminate.assert_called_once_with(process)
        self.assertEqual(result["interrupted_signal"], signal.SIGTERM)
        self.assertEqual(result["status"], "infrastructure_failure")

    def test_repeated_signal_does_not_interrupt_cleanup(self):
        previous = runner._FIRST_TERMINATION_SIGNAL
        runner._FIRST_TERMINATION_SIGNAL = None
        self.addCleanup(
            setattr,
            runner,
            "_FIRST_TERMINATION_SIGNAL",
            previous,
        )
        with self.assertRaises(runner.RunnerSignal):
            runner._raise_runner_signal(signal.SIGTERM, None)
        self.assertIsNone(
            runner._raise_runner_signal(signal.SIGHUP, None)
        )
        self.assertEqual(
            runner._FIRST_TERMINATION_SIGNAL, signal.SIGTERM
        )

    def test_empty_result_json_is_infrastructure_not_controller_loss(self):
        phase_dir = self.out_dir / "pilot"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(phase_dir, (24, 0, False), 0)
        record = runner.build_attempt_record(
            out_dir=phase_dir,
            spec=(24, 0, False),
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
            started=runner.time.monotonic(),
            output="RESULT_JSON: {}\n",
            returncode=0,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertIn("agent", record["result_validation_error"])

    def test_multiple_result_json_records_are_infrastructure(self):
        phase_dir = self.out_dir / "pilot"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(phase_dir, (24, 0, False), 0)
        record = runner.build_attempt_record(
            out_dir=phase_dir,
            spec=(24, 0, False),
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
            started=runner.time.monotonic(),
            output="RESULT_JSON: {}\nRESULT_JSON: {}\n",
            returncode=0,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertIn("exactly one", record["result_validation_error"])

    def test_result_validation_rejects_bool_aliases_and_negative_steps(self):
        valid = self.valid_result()
        for field, value in (
            ("seed", False),
            ("synchronous", 0),
            ("guided_mantle", 1),
            ("steps", -1),
        ):
            result = {**valid, field: value}
            with self.subTest(field=field):
                self.assertIsNotNone(
                    runner.result_validation_error(
                        result, (24, 0, False)
                    )
                )

    def test_result_parser_rejects_duplicate_keys_and_nonfinite_values(self):
        phase_dir = self.out_dir / "pilot"
        for child in ("logs", "actions", "traces", "guidance"):
            (phase_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(phase_dir, (24, 0, False), 0)
        valid_json = json.dumps(self.valid_result())
        duplicate = valid_json.replace(
            '"outcome": "win"',
            '"outcome": "loss", "outcome": "win"',
        )
        nonfinite = valid_json.replace(
            '"total_reward": 0.0', '"total_reward": NaN'
        )
        for payload in (duplicate, nonfinite):
            with self.subTest(payload=payload):
                record = runner.build_attempt_record(
                    out_dir=phase_dir,
                    spec=(24, 0, False),
                    attempt=0,
                    paths=paths,
                    cmd=["agent"],
                    started_at="2026-07-26T00:00:00+00:00",
                    started=runner.time.monotonic(),
                    output=f"RESULT_JSON: {payload}\n",
                    returncode=0,
                    timed_out=False,
                    interrupted_signal=None,
                )
                self.assertEqual(
                    record["status"], "infrastructure_failure"
                )
                self.assertIn(
                    "malformed", record["result_validation_error"]
                )

    def test_result_schema_rejects_string_reward(self):
        result = self.valid_result(total_reward="0.0")
        self.assertIn(
            "total_reward",
            runner.result_validation_error(result, (24, 0, False)),
        )

    def test_attempt_journal_recovers_record_missing_from_summary(self):
        phase_dir = self.out_dir / "smoke"
        record = {
            **self.record(60, "win", synchronous=True),
            "started_at": "2026-07-26T00:00:00+00:00",
        }
        runner.persist_attempt_record(
            phase_dir, (60, 0, True), 0, record
        )
        recovered = runner.recover_attempt_records(phase_dir, [])
        self.assertEqual(recovered, [record])

    def test_resume_preflight_allows_only_original_commit_artifacts(self):
        phase_dir = (
            runner.ROOT / "rebuttal/runs/guided_v1/smoke"
        ).resolve()
        commands = [
            "original\n",
            "original\n",
            "rebuttal/runs/guided_v1/smoke/summary.jsonl\n",
            "rebuttal/runs/guided_v1/smoke/logs/run.log\n",
        ]
        runtime = {
            "python": "py",
            "platform": "platform",
            "packages": {"x": "1"},
            "simulator_path": "/sim",
            "simulator_sha256": "sha",
        }
        with (
            mock.patch.object(
                runner.subprocess,
                "check_output",
                side_effect=commands,
            ),
            mock.patch.object(
                runner, "runtime_provenance", return_value=runtime
            ),
        ):
            result = runner.require_resume_preflight(
                {"commit": "original", **runtime}, phase_dir
            )
        self.assertEqual(result["commit"], "original")

    def test_resume_preflight_rejects_source_changes(self):
        phase_dir = (
            runner.ROOT / "rebuttal/runs/guided_v1/smoke"
        ).resolve()
        commands = [
            "original\n",
            "original\n",
            "tools/rebuttal/run_guided_matrix.py\n",
            "",
        ]
        runtime = {
            "python": "py",
            "platform": "platform",
            "packages": {},
            "simulator_path": "/sim",
            "simulator_sha256": "sha",
        }
        with (
            mock.patch.object(
                runner.subprocess,
                "check_output",
                side_effect=commands,
            ),
            mock.patch.object(
                runner, "runtime_provenance", return_value=runtime
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "outside"):
                runner.require_resume_preflight(
                    {"commit": "original", **runtime}, phase_dir
                )

    def test_resume_preflight_rejects_new_commit(self):
        phase_dir = (
            runner.ROOT / "rebuttal/runs/guided_v1/smoke"
        ).resolve()
        with mock.patch.object(
            runner.subprocess,
            "check_output",
            side_effect=["new\n", "new\n"],
        ):
            with self.assertRaisesRegex(RuntimeError, "original"):
                runner.require_resume_preflight(
                    {"commit": "original"}, phase_dir
                )

    def test_resume_preflight_rejects_changed_runtime(self):
        phase_dir = (
            runner.ROOT / "rebuttal/runs/guided_v1/smoke"
        ).resolve()
        old_runtime = {
            "python": "py",
            "platform": "platform",
            "packages": {},
            "simulator_path": "/sim",
            "simulator_sha256": "old",
        }
        new_runtime = {**old_runtime, "simulator_sha256": "new"}
        with (
            mock.patch.object(
                runner.subprocess,
                "check_output",
                side_effect=["original\n", "original\n"],
            ),
            mock.patch.object(
                runner, "runtime_provenance", return_value=new_runtime
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "simulator_sha256"):
                runner.require_resume_preflight(
                    {"commit": "original", **old_runtime}, phase_dir
                )

    def test_manifest_records_explicit_runtime_identity(self):
        manifest = runner.make_manifest(
            {"commit": "abc", "upstream_commit": "abc"},
            self.args("smoke"),
            [(60, 0, True)],
            [],
        )
        self.assertEqual(manifest["episode"], runner.EPISODE)
        self.assertEqual(manifest["provider"], runner.PROVIDER)
        self.assertEqual(manifest["model"], runner.MODEL)
        self.assertTrue(Path(manifest["simulator_path"]).is_absolute())


class RuntimeProvenanceTest(unittest.TestCase):
    """#193: optional run-condition fields extend runtime_provenance
    without disturbing the frozen base keys the resume preflight compares
    against previously written manifests."""

    BASE_KEYS = (
        "python",
        "platform",
        "packages",
        "simulator_path",
        "simulator_sha256",
    )

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.simulator = Path(self.tmp.name) / "thaw-sim"
        self.simulator.write_bytes(b"binary")

    def test_base_keys_are_unchanged_without_options(self):
        provenance = runner.runtime_provenance(self.simulator)
        self.assertEqual(set(provenance), set(self.BASE_KEYS))

    def test_optional_run_condition_fields_are_recorded(self):
        provenance = runner.runtime_provenance(
            self.simulator,
            tick_rate=24,
            tick_compression=6.0,
            clock_mode="synchronous",
        )
        self.assertEqual(provenance["tick_rate"], 24)
        self.assertEqual(provenance["tick_compression"], 6.0)
        self.assertEqual(provenance["clock_mode"], "synchronous")

    def test_invalid_clock_mode_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "clock_mode"):
            runner.runtime_provenance(self.simulator, clock_mode="paused")

    def test_old_manifest_base_fields_match_new_code(self):
        # A manifest written before the optional fields existed carries
        # exactly the frozen base keys; the resume preflight compares
        # only those, so old and new provenance must agree on them.
        old_manifest = dict(runner.runtime_provenance(self.simulator))
        current = runner.runtime_provenance(self.simulator)
        for field in self.BASE_KEYS:
            self.assertEqual(current[field], old_manifest[field])


if __name__ == "__main__":
    unittest.main()
