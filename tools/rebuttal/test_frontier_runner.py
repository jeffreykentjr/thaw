"""Offline tests for the preregistered fresh frontier matrix runner."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tools.rebuttal import run_frontier_matrix as runner


@contextmanager
def missing_process_stat(pid):
    """Model an exited leader without reading a coincident host PID."""
    read_text = Path.read_text
    stat_path = Path(f"/proc/{pid}/stat")

    def read(path, *args, **kwargs):
        if path == stat_path:
            raise FileNotFoundError(stat_path)
        return read_text(path, *args, **kwargs)

    with mock.patch.object(Path, "read_text", new=read):
        yield


class FrontierRunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out_dir = Path(self.tmp.name) / "frontier_n10_v1"
        self.spec = runner.condition_specs("terra_60hz_complete")[0]

    def args(self, condition="terra_60hz_complete", resume=False):
        return SimpleNamespace(
            condition=condition,
            resume=resume,
            out_dir=self.out_dir,
        )

    def valid_result(self, spec=None, **overrides):
        spec = spec or self.spec
        result = {
            "agent": "llm",
            "provider": spec["provider"],
            "model": spec["model"],
            "api_model": spec["api_model"],
            "config": spec["config"],
            "seed": spec["seed"],
            "steps": 1,
            "total_reward": 1.0,
            "context_limit": spec["context_limit"],
            "prompt_variant": spec["prompt_variant"],
            "synchronous": spec["synchronous"],
            "condition_id": spec["condition_id"],
            "run_id": (
                f"{runner.BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
            ),
            "outcome": "loss",
            "survival_ticks": 100,
        }
        result.update(overrides)
        return result

    def trace_row(self, spec=None, **overrides):
        spec = spec or self.spec
        row = {
            "source": (
                "mantle_llm"
                if spec["provider"] == "mantle"
                else "local_llm"
            ),
            "run_id": (
                f"{runner.BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
            ),
            "model": spec["model"],
            "api_model": spec["api_model"],
            "config": spec["config"],
            "seed": spec["seed"],
            "condition_id": spec["condition_id"],
            "prompt_variant": spec["prompt_variant"],
            "synchronous": spec["synchronous"],
            "step": 0,
            "tick_before": 90,
            "tick_after": 100,
            "agent_id": -1,
            "action_name": "terminal_state",
            "action_valid": False,
            "dispatched": False,
            "model_response": False,
            "action_result": "terminal_loss",
            "terminal": True,
            "wall_clock_ms": 100.0,
            "reward": 0.0,
            "provider": spec["provider"],
            "tool_args_json": None,
            "provider_response_id": None,
            "served_model": None,
            "inference_wall_ms": None,
            "tokens_prompt": 0,
            "tokens_completion": 0,
            "request_retries": 0,
            "tool_metadata": None,
        }
        row.update(overrides)
        return row

    def complete_record(self, spec=None, attempt=0, outcome="loss"):
        spec = spec or self.spec
        return {
            "batch_id": runner.BATCH_ID,
            **spec,
            "attempt": attempt,
            "status": "complete",
            "interrupted_signal": None,
            "primary_outcome": outcome,
            "result": self.valid_result(spec, outcome=outcome),
        }

    def prepare_paths(self, spec=None, attempt=0):
        spec = spec or self.spec
        condition_dir = self.out_dir / spec["condition_id"]
        for child in ("logs", "traces", "attempts"):
            (condition_dir / child).mkdir(parents=True, exist_ok=True)
        paths = runner.output_paths(condition_dir, spec, attempt)
        paths["trace"].write_text(json.dumps(self.trace_row(spec)) + "\n")
        return condition_dir, paths

    def test_matrix_is_exactly_six_conditions_by_ten_seeds(self):
        specs = runner.matrix()
        self.assertEqual(len(specs), 60)
        self.assertEqual(
            runner.canonical_condition_ids(),
            (
                "terra_60hz_complete",
                "luna_60hz_complete",
                "qwen4b_60hz_complete",
                "terra_60hz_synchronous_complete",
                "terra_sop_60hz_complete",
                "terra_sop_60hz_synchronous_complete",
            ),
        )
        for condition in runner.canonical_condition_ids():
            rows = runner.condition_specs(condition)
            self.assertEqual([row["seed"] for row in rows], list(range(10)))
            self.assertEqual({row["tick_rate"] for row in rows}, {60})
            self.assertEqual({row["config"] for row in rows}, {"route_phased"})

    def test_commands_pin_provider_and_no_provider_retries(self):
        condition_dir, paths = self.prepare_paths()
        command = runner.command(self.spec, paths)
        self.assertIn("bedrock", command)
        self.assertIn("us-east-2", command)
        retries = command.index("--request-retries")
        self.assertEqual(command[retries + 1], "0")
        qwen = runner.condition_specs("qwen4b_60hz_complete")[0]
        _, qwen_paths = self.prepare_paths(qwen)
        qwen_command = runner.command(qwen, qwen_paths)
        self.assertIn("http://localhost:1235/v1", qwen_command)

    def test_result_validation_distinguishes_provider_failure(self):
        result = self.valid_result(
            outcome="provider_error",
            provider_error="TimeoutError: request timed out",
        )
        self.assertIsNone(runner.result_validation_error(result, self.spec))
        self.assertEqual(runner.normalized_outcome(result), "provider_failure")
        del result["provider_error"]
        self.assertIn(
            "detail", runner.result_validation_error(result, self.spec)
        )

    def test_result_validation_rejects_confounded_identity_and_bad_types(self):
        valid = self.valid_result()
        for field, value in (
            ("model", "another-model"),
            ("seed", False),
            ("synchronous", 0),
            ("steps", -1),
            ("total_reward", "1.0"),
            ("survival_ticks", 1.5),
        ):
            with self.subTest(field=field):
                result = {**valid, field: value}
                self.assertIsNotNone(
                    runner.result_validation_error(result, self.spec)
                )

    def test_build_attempt_rejects_multiple_or_malformed_results(self):
        condition_dir, paths = self.prepare_paths()
        valid = json.dumps(self.valid_result())
        for output in (
            f"RESULT_JSON: {valid}\nRESULT_JSON: {valid}\n",
            'RESULT_JSON: {"agent":"llm","agent":"other"}\n',
            valid.replace("1.0", "NaN"),
        ):
            if not output.startswith("RESULT_JSON"):
                output = f"RESULT_JSON: {output}\n"
            record = runner.build_attempt_record(
                condition_dir=condition_dir,
                spec=self.spec,
                attempt=0,
                paths=paths,
                cmd=["agent"],
                started_at="2026-07-26T00:00:00+00:00",
                started=runner.time.monotonic(),
                output=output,
                returncode=0,
                timed_out=False,
                interrupted_signal=None,
            )
            self.assertEqual(record["status"], "infrastructure_failure")

    def test_trace_identity_is_strictly_validated(self):
        condition_dir, paths = self.prepare_paths()
        paths["trace"].write_text(
            json.dumps(self.trace_row(seed=9)) + "\n"
        )
        result = self.valid_result()
        record = runner.build_attempt_record(
            condition_dir=condition_dir,
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
            started=runner.time.monotonic(),
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=0,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertIn("trace line", record["result_validation_error"])

    def test_trace_rejects_step_gaps_and_terminal_disagreement(self):
        condition_dir, paths = self.prepare_paths()
        result = self.valid_result()
        for row in (
            self.trace_row(step=1),
            self.trace_row(terminal=False),
            self.trace_row(tick_after=101),
        ):
            with self.subTest(row=row):
                paths["trace"].write_text(json.dumps(row) + "\n")
                error = runner.trace_validation_error(
                    paths["trace"], result, self.spec
                )
                self.assertIsNotNone(error)

    def test_trace_rejects_incomplete_dispatched_metadata(self):
        _, paths = self.prepare_paths()
        dispatched = self.trace_row(
            step=0,
            action_name="observe",
            action_result="ok",
            action_valid=True,
            dispatched=True,
            model_response=True,
            terminal=False,
            tick_before=0,
            tick_after=1,
            tool_args_json='{"agent_id":0}',
            provider_response_id="response-1",
            served_model=self.spec["api_model"],
            inference_wall_ms=50.0,
            tokens_prompt=10,
            tokens_completion=2,
            tool_metadata={},
        )
        final = self.trace_row(step=1)
        paths["trace"].write_text(
            json.dumps(dispatched) + "\n" + json.dumps(final) + "\n"
        )
        error = runner.trace_validation_error(
            paths["trace"], self.valid_result(steps=2), self.spec
        )
        self.assertIn("incomplete dispatched", error)

    def test_trace_requires_exact_model_and_tool_metadata(self):
        _, paths = self.prepare_paths()
        base = self.trace_row(
            action_name="observe",
            action_result="ok",
            action_valid=True,
            dispatched=True,
            model_response=True,
            terminal=False,
            tick_before=0,
            tick_after=1,
            agent_id=0,
            tool_args_json='{"agent_id":0}',
            provider_response_id="response-1",
            served_model=self.spec["api_model"],
            inference_wall_ms=50.0,
            tokens_prompt=10,
            tokens_completion=2,
            tool_metadata={
                "tick_before": 0,
                "tick_after": 1,
                "action_result": "ok",
                "action_type": "observe",
                "acting_agent_id": 0,
            },
        )
        final = self.trace_row(step=1)
        result = self.valid_result(steps=2)
        for field, value, expected in (
            ("served_model", None, "model-response"),
            ("served_model", "wrong-model", "model-response"),
            ("provider_response_id", None, "model-response"),
            ("inference_wall_ms", None, "model-response"),
        ):
            with self.subTest(field=field, value=value):
                row = {**base, field: value}
                paths["trace"].write_text(
                    json.dumps(row) + "\n" + json.dumps(final) + "\n"
                )
                self.assertIn(
                    expected,
                    runner.trace_validation_error(
                        paths["trace"], result, self.spec
                    ),
                )
        for field, value in (
            ("tick_before", 9),
            ("tick_after", 9),
            ("action_result", "wrong"),
            ("action_type", "move_to"),
            ("acting_agent_id", 9),
        ):
            with self.subTest(metadata_field=field):
                metadata = {**base["tool_metadata"], field: value}
                row = {**base, "tool_metadata": metadata}
                paths["trace"].write_text(
                    json.dumps(row) + "\n" + json.dumps(final) + "\n"
                )
                self.assertIn(
                    f"tool_metadata.{field}",
                    runner.trace_validation_error(
                        paths["trace"], result, self.spec
                    ),
                )

    def test_non_dispatched_model_response_is_explicitly_validated(self):
        _, paths = self.prepare_paths()
        response = self.trace_row(
            action_name="thinking",
            action_result="no_tool_call",
            terminal=False,
            model_response=True,
            provider_response_id=None,
            served_model=None,
            inference_wall_ms=None,
        )
        final = self.trace_row(step=1)
        paths["trace"].write_text(
            json.dumps(response) + "\n" + json.dumps(final) + "\n"
        )
        self.assertIn(
            "model-response",
            runner.trace_validation_error(
                paths["trace"], self.valid_result(steps=2), self.spec
            ),
        )

    def test_model_response_flag_cannot_hide_semantic_response(self):
        _, paths = self.prepare_paths()
        response = self.trace_row(
            action_name="thinking",
            action_result="no_tool_call",
            terminal=False,
            model_response=False,
            provider_response_id=None,
            served_model=None,
            inference_wall_ms=None,
        )
        final = self.trace_row(step=1)
        paths["trace"].write_text(
            json.dumps(response) + "\n" + json.dumps(final) + "\n"
        )
        self.assertIn(
            "event semantics",
            runner.trace_validation_error(
                paths["trace"], self.valid_result(steps=2), self.spec
            ),
        )

    def test_agentless_get_rules_uses_valid_integer_sentinel(self):
        _, paths = self.prepare_paths()
        response = self.trace_row(
            action_name="get_rules",
            action_result="ok",
            action_valid=True,
            dispatched=True,
            model_response=True,
            terminal=False,
            tick_before=0,
            tick_after=1,
            agent_id=-1,
            tool_args_json="{}",
            provider_response_id="response-1",
            served_model=self.spec["api_model"],
            inference_wall_ms=50.0,
            tokens_prompt=10,
            tokens_completion=2,
            tool_metadata={
                "tick_before": 0,
                "tick_after": 1,
                "action_result": "ok",
                "action_type": "get_rules",
                "acting_agent_id": -1,
            },
        )
        final = self.trace_row(step=1)
        paths["trace"].write_text(
            json.dumps(response) + "\n" + json.dumps(final) + "\n"
        )
        self.assertIsNone(
            runner.trace_validation_error(
                paths["trace"], self.valid_result(steps=2), self.spec
            )
        )

    def test_terminal_may_supersede_provider_failure_after_last_trace(self):
        _, paths = self.prepare_paths()
        paths["trace"].write_text(
            json.dumps(
                self.trace_row(
                    action_name="terminal_state",
                    action_result="terminal_loss",
                    dispatched=False,
                    terminal=True,
                    provider_response_id=None,
                    served_model=None,
                    inference_wall_ms=None,
                    tool_metadata=None,
                )
            )
            + "\n"
        )
        result = self.valid_result(
            superseded_provider_error="ProviderRequestError: timeout"
        )
        self.assertIsNone(
            runner.result_validation_error(result, self.spec)
        )
        self.assertIsNone(
            runner.trace_validation_error(paths["trace"], result, self.spec)
        )

    def test_infrastructure_result_is_retryable_not_controller_loss(self):
        condition_dir, paths = self.prepare_paths()
        paths["trace"].write_text(
            json.dumps(
                self.trace_row(
                    action_name="final_state",
                    action_result="infrastructure_error",
                    action_valid=False,
                    dispatched=False,
                    terminal=False,
                    provider_response_id=None,
                    served_model=None,
                    tool_args_json=None,
                    tool_metadata=None,
                )
            )
            + "\n"
        )
        result = self.valid_result(
            outcome="infrastructure_error",
            infrastructure_error="RuntimeError: bridge failed",
        )
        record = runner.build_attempt_record(
            condition_dir=condition_dir,
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
            started=runner.time.monotonic(),
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=0,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertEqual(record["primary_outcome"], "infrastructure_failure")

    def test_provider_failure_requires_explicit_trace_event(self):
        condition_dir, paths = self.prepare_paths()
        paths["trace"].write_text(
            json.dumps(
                self.trace_row(
                    action_name="final_state",
                    action_result="provider_failure",
                    action_valid=False,
                    dispatched=False,
                    terminal=False,
                    provider_response_id=None,
                    served_model=None,
                    tool_args_json=None,
                    tool_metadata=None,
                )
            )
            + "\n"
        )
        result = self.valid_result(
            outcome="provider_error",
            provider_error="TimeoutError: request timed out",
        )
        record = runner.build_attempt_record(
            condition_dir=condition_dir,
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
            started=runner.time.monotonic(),
            output=f"RESULT_JSON: {json.dumps(result)}\n",
            returncode=0,
            timed_out=False,
            interrupted_signal=None,
        )
        self.assertEqual(record["status"], "complete")
        self.assertEqual(record["primary_outcome"], "provider_failure")

    def test_condition_lock_rejects_concurrent_runner(self):
        with runner.condition_execution_lock(
            self.out_dir, self.spec["condition_id"]
        ):
            with self.assertRaisesRegex(RuntimeError, "batch lock"):
                with runner.condition_execution_lock(
                    self.out_dir, "luna_60hz_complete"
                ):
                    self.fail("concurrent lock unexpectedly acquired")

    def test_noncanonical_output_root_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "canonical fresh root"):
            runner.require_canonical_out_dir(self.out_dir)

    def test_infrastructure_failure_is_retried_once_and_retained(self):
        specs = runner.condition_specs(self.spec["condition_id"])
        failed = {
            **self.complete_record(specs[0]),
            "status": "infrastructure_failure",
            "primary_outcome": "infrastructure_failure",
        }
        won = self.complete_record(specs[0], attempt=1, outcome="win")
        remaining = [
            self.complete_record(spec, outcome="loss") for spec in specs[1:]
        ]
        with (
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
            mock.patch.object(
                runner,
                "run_attempt",
                side_effect=[failed, won, *remaining],
            ) as run,
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
            mock.patch.object(runner, "compatible_prior_manifests"),
            mock.patch.object(
                runner, "CANONICAL_OUT_DIR", self.out_dir.resolve()
            ),
        ):
            code = runner.execute_condition(self.args())
        self.assertEqual(code, 0)
        self.assertEqual(run.call_count, 11)
        rows = runner.load_jsonl(
            self.out_dir / self.spec["condition_id"] / "summary.jsonl"
        )
        self.assertEqual(
            [row["attempt"] for row in rows if row["seed"] == 0], [0, 1]
        )

    def test_resume_preserves_completed_records(self):
        condition_dir = self.out_dir / self.spec["condition_id"]
        condition_dir.mkdir(parents=True)
        specs = runner.condition_specs(self.spec["condition_id"])
        records = [self.complete_record(spec) for spec in specs]
        (condition_dir / "summary.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in records)
        )
        args = self.args(resume=True)
        with mock.patch.object(runner, "SIMULATOR", runner.PYTHON):
            manifest = runner.make_manifest(
                {"commit": "abc", "upstream_commit": "abc"},
                args,
                specs,
                records,
            )
        (condition_dir / "manifest.json").write_text(json.dumps(manifest))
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
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
            mock.patch.object(runner, "validate_recovered_records"),
            mock.patch.object(
                runner, "CANONICAL_OUT_DIR", self.out_dir.resolve()
            ),
        ):
            code = runner.execute_condition(args)
        self.assertEqual(code, 0)
        run.assert_not_called()

    def test_attempt_journal_recovers_record_missing_from_summary(self):
        condition_dir, _ = self.prepare_paths()
        record = {
            **self.complete_record(),
            "started_at": "2026-07-26T00:00:00+00:00",
        }
        runner.persist_attempt_record(
            condition_dir, self.spec, 0, record
        )
        self.assertEqual(
            runner.recover_attempt_records(condition_dir, []), [record]
        )

    def test_conflicting_attempt_journal_is_rejected(self):
        condition_dir, _ = self.prepare_paths()
        summary = {
            **self.complete_record(),
            "started_at": "2026-07-26T00:00:00+00:00",
        }
        journal = {**summary, "primary_outcome": "win"}
        runner.persist_attempt_record(
            condition_dir, self.spec, 0, journal
        )
        with self.assertRaisesRegex(RuntimeError, "conflicting"):
            runner.recover_attempt_records(condition_dir, [summary])

    def test_recovered_complete_trace_is_revalidated(self):
        condition_dir, paths = self.prepare_paths()
        paths["log"].write_text("complete\n")
        paths["child_identity"].write_text("{}\n")
        record = {
            **self.complete_record(),
            "run_id": (
                f"{runner.BATCH_ID}/{self.spec['condition_id']}/seed-0"
            ),
            "paths": {
                name: str(path.resolve()) for name, path in paths.items()
            },
            "artifact_sha256": {
                name: runner.sha256_file(path)
                for name, path in paths.items()
            },
        }
        paths["trace"].write_text("{bad json\n")
        with self.assertRaisesRegex(RuntimeError, "changed trace content"):
            runner.validate_recovered_records(
                condition_dir, [record], [self.spec]
            )

    def test_nonempty_unmanifested_condition_directory_is_rejected(self):
        condition_dir = self.out_dir / self.spec["condition_id"]
        condition_dir.mkdir(parents=True)
        (condition_dir / "stale.txt").write_text("stale")
        with (
            mock.patch.object(
                runner, "CANONICAL_OUT_DIR", self.out_dir.resolve()
            ),
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "nonempty"):
                runner.execute_condition(self.args())

    def test_initial_qwen_preflight_failure_creates_no_artifacts(self):
        args = self.args("qwen4b_60hz_complete")
        with (
            mock.patch.object(
                runner, "CANONICAL_OUT_DIR", self.out_dir.resolve()
            ),
            mock.patch.object(
                runner,
                "require_clean_pushed",
                return_value={"commit": "abc", "upstream_commit": "abc"},
            ),
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
            mock.patch.object(
                runner,
                "lm_studio_preflight",
                side_effect=RuntimeError("wrong model"),
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "wrong model"):
                runner.execute_condition(args)
        self.assertFalse(
            (self.out_dir / "qwen4b_60hz_complete").exists()
        )

    def test_stale_unmanifested_sibling_is_rejected(self):
        stale = self.out_dir / "stale"
        stale.mkdir(parents=True)
        (stale / "trace.jsonl").write_text("{}\n")
        current = {
            "batch_id": runner.BATCH_ID,
            "implementation": {},
        }
        with self.assertRaisesRegex(RuntimeError, "stale unmanifested"):
            runner.compatible_prior_manifests(self.out_dir, current)

    def test_interrupted_attempt_is_persisted_as_infrastructure(self):
        condition_dir, _ = self.prepare_paths()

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

        with (
            mock.patch.object(
                runner.subprocess, "Popen", return_value=FakeProcess()
            ),
            mock.patch.object(
                runner,
                "wait_for_child_identity",
                return_value={
                    "pid": 123,
                    "pgid": 123,
                    "proc_start_ticks": 1,
                },
            ),
            mock.patch.object(runner, "terminate_process_group"),
            mock.patch.object(runner.os, "pipe", return_value=(50, 51)),
            mock.patch.object(runner.os, "close"),
            mock.patch.object(runner.os, "write"),
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
        ):
            result = runner.run_attempt(condition_dir, self.spec, 0)
        self.assertEqual(result["interrupted_signal"], signal.SIGTERM)
        self.assertEqual(result["status"], "infrastructure_failure")

    def test_repeated_signal_only_raises_first(self):
        previous = runner._FIRST_TERMINATION_SIGNAL
        runner._FIRST_TERMINATION_SIGNAL = None
        self.addCleanup(
            setattr, runner, "_FIRST_TERMINATION_SIGNAL", previous
        )
        with self.assertRaises(runner.RunnerSignal):
            runner._raise_runner_signal(signal.SIGTERM, None)
        self.assertIsNone(runner._raise_runner_signal(signal.SIGHUP, None))

    def test_lm_studio_preflight_requires_matching_loaded_context(self):
        payload = {
            "models": [
                {
                    "key": runner.QWEN_MODEL,
                    "loaded_instances": [
                        {
                            "id": runner.QWEN_API_MODEL,
                            "config": {"context_length": 8192},
                        }
                    ],
                }
            ]
        }

        @contextmanager
        def response():
            yield SimpleNamespace(
                read=lambda: json.dumps(payload).encode("utf-8")
            )

        with mock.patch.object(
            runner.urllib.request, "urlopen", return_value=response()
        ):
            result = runner.lm_studio_preflight()
        self.assertEqual(
            result["loaded_instance"]["instance_id"],
            runner.QWEN_API_MODEL,
        )

    def test_lm_studio_preflight_rejects_model_name_extensions(self):
        payload = {
            "models": [
                {
                    "key": runner.QWEN_MODEL + "-different",
                    "loaded_instances": [
                        {
                            "id": "wrong-model",
                            "config": {"context_length": 8192},
                        }
                    ],
                }
            ]
        }

        @contextmanager
        def response():
            yield SimpleNamespace(
                read=lambda: json.dumps(payload).encode("utf-8")
            )

        with mock.patch.object(
            runner.urllib.request, "urlopen", return_value=response()
        ):
            with self.assertRaisesRegex(RuntimeError, "requires exactly"):
                runner.lm_studio_preflight()

    def test_qwen_attempt_preflight_failure_is_retained_without_child(self):
        spec = runner.condition_specs("qwen4b_60hz_complete")[0]
        condition_dir, _ = self.prepare_paths(spec)
        with (
            mock.patch.object(
                runner,
                "lm_studio_preflight",
                side_effect=RuntimeError("wrong instance"),
            ),
            mock.patch.object(runner.subprocess, "Popen") as popen,
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
        ):
            record = runner.run_attempt(condition_dir, spec, 0)
        popen.assert_not_called()
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertIn("wrong instance", record["provider_preflight_error"])

    def test_qwen_preflight_signal_is_finalized(self):
        spec = runner.condition_specs("qwen4b_60hz_complete")[0]
        condition_dir, _ = self.prepare_paths(spec)
        with (
            mock.patch.object(
                runner,
                "lm_studio_preflight",
                side_effect=runner.RunnerSignal(signal.SIGTERM),
            ),
            mock.patch.object(runner.subprocess, "Popen") as popen,
            mock.patch.object(runner, "SIMULATOR", runner.PYTHON),
        ):
            record = runner.run_attempt(condition_dir, spec, 0)
        popen.assert_not_called()
        self.assertEqual(record["status"], "infrastructure_failure")
        self.assertEqual(record["interrupted_signal"], signal.SIGTERM)

    def test_hard_killed_running_attempt_is_finalized(self):
        condition_dir, paths = self.prepare_paths()
        running = runner.started_attempt_record(
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
        )
        running["child_process"] = {
            "pid": 123,
            "pgid": 123,
            "proc_start_ticks": 1,
        }
        with mock.patch.object(
            runner, "terminate_recovered_child", return_value=True
        ) as terminate:
            finalized = runner.finalize_recovered_running(
                condition_dir, [running]
            )
        terminate.assert_called_once_with(running)
        self.assertEqual(
            finalized[0]["status"], "infrastructure_failure"
        )
        self.assertTrue(finalized[0]["recovered_child_reaped"])
        journal = runner.attempt_record_path(
            condition_dir, self.spec, 0
        )
        self.assertEqual(
            json.loads(journal.read_text())["status"],
            "infrastructure_failure",
        )

    def test_recovery_uses_sidecar_and_reaps_surviving_descendants(self):
        condition_dir, paths = self.prepare_paths()
        running = runner.started_attempt_record(
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent", "--run-id", "test"],
            started_at="2026-07-26T00:00:00+00:00",
        )
        paths["child_identity"].write_text(json.dumps({
            "pid": 123,
            "pgid": 123,
            "proc_start_ticks": 1,
            "run_id": running["run_id"],
            "command": running["command"],
        }))
        with (
            missing_process_stat(123),
            mock.patch.object(
                runner,
                "process_group_members",
                side_effect=([124], [], [], [], []),
            ),
            mock.patch.object(
                runner,
                "process_environment",
                return_value={
                    b"THAW_FRONTIER_RUN_ID": running["run_id"].encode()
                },
            ),
            mock.patch.object(runner.os, "killpg") as killpg,
        ):
            self.assertTrue(runner.terminate_recovered_child(running))
        killpg.assert_called_once_with(123, signal.SIGTERM)

    def test_recovery_waits_for_descendants_after_sigkill(self):
        condition_dir, paths = self.prepare_paths()
        running = runner.started_attempt_record(
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
        )
        running["child_process"] = {
            "pid": 123,
            "pgid": 123,
            "proc_start_ticks": 1,
        }
        with (
            missing_process_stat(123),
            mock.patch.object(
                runner,
                "process_group_members",
                side_effect=([124], [124], [124], [124], []),
            ),
            mock.patch.object(
                runner,
                "process_environment",
                return_value={
                    b"THAW_FRONTIER_RUN_ID": running["run_id"].encode()
                },
            ),
            mock.patch.object(runner.os, "killpg") as killpg,
        ):
            self.assertTrue(
                runner.terminate_recovered_child(
                    running, grace_seconds=0
                )
            )
        self.assertEqual(
            killpg.call_args_list,
            [
                mock.call(123, signal.SIGTERM),
                mock.call(123, signal.SIGKILL),
            ],
        )

    def test_recovery_rejects_foreign_process_group_member(self):
        condition_dir, paths = self.prepare_paths()
        running = runner.started_attempt_record(
            spec=self.spec,
            attempt=0,
            paths=paths,
            cmd=["agent"],
            started_at="2026-07-26T00:00:00+00:00",
        )
        running["child_process"] = {
            "pid": 123,
            "pgid": 123,
            "proc_start_ticks": 1,
        }
        with (
            missing_process_stat(123),
            mock.patch.object(
                runner, "process_group_members", return_value=[124]
            ),
            mock.patch.object(
                runner,
                "process_environment",
                return_value={b"THAW_FRONTIER_RUN_ID": b"foreign"},
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "foreign run"):
                runner.terminate_recovered_child(running)

    @unittest.skipUnless(
        sys.platform.startswith("linux"),
        "child_supervisor journals /proc start ticks; Linux only",
    )
    def test_supervisor_cannot_execute_before_durable_release(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            identity = root / "identity.json"
            marker = root / "executed"
            read_fd, write_fd = os.pipe()
            command = [
                sys.executable,
                str(runner.CHILD_SUPERVISOR),
                "--identity-path",
                str(identity),
                "--run-id",
                "test/run",
                "--barrier-fd",
                str(read_fd),
                "--",
                sys.executable,
                "-c",
                f"from pathlib import Path; Path({str(marker)!r}).write_text('ok')",
            ]
            process = subprocess.Popen(
                command,
                pass_fds=(read_fd,),
                start_new_session=True,
            )
            os.close(read_fd)
            self.addCleanup(
                lambda: process.poll() is None
                and os.killpg(process.pid, signal.SIGKILL)
            )
            deadline = time.monotonic() + 5
            while not identity.exists() and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(identity.exists())
            self.assertFalse(marker.exists())
            os.write(write_fd, b"1")
            os.close(write_fd)
            self.assertEqual(process.wait(timeout=5), 0)
            self.assertEqual(marker.read_text(), "ok")

    @unittest.skipUnless(
        sys.platform.startswith("linux"),
        "process_group_members scans /proc; Linux only",
    )
    def test_live_cleanup_reaps_descendant_after_leader_exits(self):
        script = (
            "import signal,subprocess,sys,time;"
            "subprocess.Popen([sys.executable,'-c',"
            "\"import signal,time;"
            "signal.signal(signal.SIGTERM,signal.SIG_IGN);time.sleep(60)\"]);"
            "time.sleep(0.2)"
        )
        process = subprocess.Popen(
            [sys.executable, "-c", script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        process.wait(timeout=5)
        self.assertTrue(runner.process_group_members(process.pid))
        runner.terminate_process_group(process, grace_seconds=0.2)
        self.assertFalse(runner.process_group_members(process.pid))

    def test_readme_executes_only_amended_four_cells(self):
        readme = (
            runner.ROOT / "tools" / "rebuttal" / "FRONTIER_COMMANDS.md"
        ).read_text()
        command_block = readme.split("for condition in", 1)[1].split(
            "done", 1
        )[0]
        for condition in (
            "terra_60hz_complete",
            "terra_60hz_synchronous_complete",
            "luna_60hz_complete",
            "qwen4b_60hz_complete",
        ):
            self.assertIn(condition, command_block)
        self.assertNotIn("terra_sop", command_block)

    def test_prior_batch_manifest_rejects_implementation_drift(self):
        prior_dir = self.out_dir / "prior"
        prior_dir.mkdir(parents=True)
        current = {"batch_id": runner.BATCH_ID, "implementation": {"a": "1"}}
        fields = (
            "python",
            "python_executable",
            "platform",
            "packages",
            "simulator_path",
            "simulator_sha256",
            "canonical_matrix",
        )
        current.update({field: field for field in fields})
        prior = {**current, "implementation": {"a": "2"}}
        (prior_dir / "manifest.json").write_text(json.dumps(prior))
        with self.assertRaisesRegex(RuntimeError, "implementation"):
            runner.compatible_prior_manifests(self.out_dir, current)


if __name__ == "__main__":
    unittest.main()
