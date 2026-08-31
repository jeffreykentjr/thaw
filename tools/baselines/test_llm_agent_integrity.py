"""Integrity tests for frontier LLM-agent outcomes and trace identity."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm_agent


class LlmAgentIntegrityTest(unittest.TestCase):
    def test_context_manager_survives_500_tool_turns_without_orphans(self):
        manager = llm_agent.ContextManager(1800, "system prompt")
        for index in range(500):
            call_id = f"call-{index}"
            manager.add_message({
                "role": "assistant",
                "content": "",
                "tool_calls": [{
                    "id": call_id,
                    "type": "function",
                    "function": {
                        "name": "observe",
                        "arguments": json.dumps({"agent_id": index % 4}),
                    },
                }],
            })
            manager.add_message({
                "role": "tool",
                "tool_call_id": call_id,
                "content": json.dumps({"tick": index, "payload": "x" * 500}),
            })

        self.assertLessEqual(manager._total_tokens(), manager.max_tokens)
        seen_calls = set()
        for message in manager.messages:
            if message.get("role") == "assistant":
                seen_calls.update(
                    call["id"] for call in message.get("tool_calls", [])
                )
            if message.get("role") == "tool":
                self.assertIn(message.get("tool_call_id"), seen_calls)

    def test_step_logger_writes_episode_provenance_header(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            logger = llm_agent.StepLogger(path, run_id="batch/cell/seed-1")
            logger.log_header(
                system_prompt_sha256="a" * 64,
                tool_schema_sha256="b" * 64,
                config_sha256="c" * 64,
                clock_mode="paused",
            )
            logger.close()
            row = json.loads(path.read_text())
        self.assertEqual(row["trace_schema_version"], 2)
        self.assertEqual(row["record_type"], "episode_header")
        self.assertEqual(row["run_id"], "batch/cell/seed-1")
        self.assertEqual(row["clock_mode"], "paused")
        self.assertEqual(row["system_prompt_sha256"], "a" * 64)

    def test_provider_failure_is_used_for_either_provider_without_terminal(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error="ProviderRequestError: timeout",
                wall_budget_exhausted=False,
                terminal_data=None,
            ),
            "provider_error",
        )

    def test_terminal_outcome_supersedes_provider_failure(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error="ProviderRequestError: timeout",
                wall_budget_exhausted=False,
                terminal_data={"outcome": "loss"},
            ),
            "loss",
        )

    def test_infrastructure_supersedes_terminal_and_budgets(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error="RuntimeError: bridge failed",
                provider_error=None,
                wall_budget_exhausted=True,
                terminal_data={"outcome": "win"},
            ),
            "infrastructure_error",
        )

    def test_wall_budget_is_distinct_from_action_budget(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error=None,
                wall_budget_exhausted=True,
                terminal_data=None,
            ),
            "wall_budget_exhausted",
        )

    def test_request_timeout_is_bounded_by_remaining_wall_budget(self):
        self.assertEqual(
            llm_agent.remaining_request_timeout(
                100.0, 60.0, 180.0, now=150.0
            ),
            10.0,
        )
        self.assertIsNone(
            llm_agent.remaining_request_timeout(
                100.0, 60.0, 180.0, now=160.0
            )
        )

    def test_semantic_precondition_failure_is_invalid(self):
        self.assertFalse(
            llm_agent.semantic_action_valid("failed_precondition")
        )
        self.assertTrue(llm_agent.semantic_action_valid("started"))

    def test_pinned_lm_studio_instance_fails_closed(self):
        payload = {
            "models": [
                {
                    "key": "qwen/qwen3.5-4b",
                    "loaded_instances": [
                        {
                            "id": "different-instance",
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

        with mock.patch(
            "urllib.request.urlopen",
            return_value=response(),
        ):
            with self.assertRaisesRegex(RuntimeError, "not uniquely loaded"):
                llm_agent.require_lm_studio_instance(
                    "http://localhost:1235/v1",
                    "qwen/qwen3.5-4b",
                    "qwen/qwen3.5-4b",
                    8192,
                )

    def test_build_tools_threads_episode_durations(self):
        """#187: tool descriptions quote the episode's configured durations
        instead of the hardcoded 15/30/60 tick strings."""
        tools = llm_agent.build_tools(
            4,
            synchronous=False,
            gather_duration=5,
            process_duration=10,
        )
        by_name = {t["function"]["name"]: t["function"] for t in tools}
        self.assertIn("Takes 5 ticks", by_name["gather"]["description"])
        self.assertIn("Takes 10 ticks normally", by_name["process"]["description"])
        self.assertIn("doubled to 20 ticks", by_name["process"]["description"])
        for fn in by_name.values():
            self.assertNotIn("Takes 15 ticks", fn["description"])
            self.assertNotIn("Takes 30 ticks", fn["description"])
            self.assertNotIn("doubled to 60", fn["description"])

    def test_clock_tools_only_exist_for_manual_nonblocking_mode(self):
        manual = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="nonblocking",
        )
        manual_names = {item["function"]["name"] for item in manual}
        self.assertIn("advance_ticks", manual_names)
        self.assertIn("wait_for", manual_names)

        replay = llm_agent.build_tools(
            2,
            synchronous=True,
            sync_tool_mode="nonblocking",
            latency_replay=True,
        )
        replay_names = {item["function"]["name"] for item in replay}
        self.assertNotIn("advance_ticks", replay_names)
        self.assertNotIn("wait_for", replay_names)

        blocking = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="blocking",
        )
        blocking_names = {item["function"]["name"] for item in blocking}
        self.assertNotIn("advance_ticks", blocking_names)
        self.assertNotIn("wait_for", blocking_names)

    def test_build_system_message_threads_durations_and_tick_compression(self):
        """#187/#186: the strategy hints quote process_duration * 2 for the
        power-offline case and scale the integrity-drain base by the config's
        tick_compression."""
        msg = llm_agent.build_system_message(
            "INITIAL PROMPT",
            process_duration=10,
            tick_compression=12.0,
        )
        self.assertIn("~20 ticks instead of 10", msg)
        self.assertIn("0.600 * n_offline^2", msg)
        self.assertNotIn("instead of 30", msg)
        self.assertNotIn("0.05 * n_offline^2", msg)
        # Default parameters reproduce the standard-config numbers.
        default_msg = llm_agent.build_system_message("INITIAL PROMPT")
        self.assertIn("~60 ticks instead of 30", default_msg)
        self.assertIn("0.050 * n_offline^2", default_msg)

    def test_realized_cadence_computes_gap_and_cv(self):
        """S4/#209: realized mean gap and cv come from the deltas between
        successive dispatch ticks."""
        # dispatch ticks 10, 20, 35, 45 -> gaps 10, 15, 10.
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks(
            [10, 20, 35, 45]
        )
        self.assertEqual(count, 4)
        self.assertAlmostEqual(mean_gap, 35.0 / 3.0)
        # pstdev([10,15,10]) / mean.
        import statistics

        expected_cv = statistics.pstdev([10, 15, 10]) / (35.0 / 3.0)
        self.assertAlmostEqual(cv, expected_cv)

    def test_realized_cadence_single_dispatch_yields_null_cv(self):
        """S4/#209: a single-dispatch episode must not crash and yields no gap
        and no cv (both None), count 1."""
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks([5])
        self.assertIsNone(mean_gap)
        self.assertIsNone(cv)
        self.assertEqual(count, 1)

    def test_realized_cadence_zero_dispatch_yields_nulls(self):
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks([])
        self.assertIsNone(mean_gap)
        self.assertIsNone(cv)
        self.assertEqual(count, 0)

    def test_realized_cadence_two_dispatches_gap_but_null_cv(self):
        """One gap gives a mean but cv is undefined (needs >= 2 gaps), matching
        LatencyGate.realized_cv."""
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks(
            [3, 11]
        )
        self.assertEqual(mean_gap, 8.0)
        self.assertIsNone(cv)
        self.assertEqual(count, 2)

    def test_llm_gate_metadata_shares_scripted_gate_keys(self):
        """S4/#209: the LLM gate dict carries every key the scripted agents'
        LatencyGate.result_metadata emits, so downstream analysis reads one
        cadence schema across strata."""
        import _latency_gate

        scripted_keys = set(
            _latency_gate.LatencyGate(8, 0.5, 1).result_metadata().keys()
        )
        gate = llm_agent.build_llm_gate_metadata(
            [10, 20, 35], realtime=False, tick_rate=None
        )
        self.assertTrue(
            scripted_keys.issubset(set(gate.keys())),
            f"missing keys: {scripted_keys - set(gate.keys())}",
        )
        # LLM has no LatencyGate: nominal fields null, gate inactive.
        self.assertFalse(gate["gate_active"])
        self.assertIsNone(gate["nominal_interval_k"])
        self.assertIsNone(gate["requested_interval_k"])
        self.assertIsNone(gate["nominal_jitter_cv"])
        self.assertIsNone(gate["jitter_seed"])
        self.assertFalse(gate["k0_k1_identical_by_design"])
        # Realized fields populated from the trace.
        self.assertAlmostEqual(gate["realized_mean_gap"], 12.5)
        self.assertEqual(gate["realized_dispatch_count"], 3)

    def test_llm_gate_metadata_paused_vs_realtime_descriptors(self):
        """S4/#209: gap_unit and tick_rate describe the arm. Paused reports
        advanced-tick gaps with no tick rate; realtime reports sim-tick gaps."""
        paused = llm_agent.build_llm_gate_metadata(
            [1, 2], realtime=False, tick_rate=4.0
        )
        self.assertEqual(paused["mode"], "paused")
        self.assertEqual(paused["gap_unit"], "advanced_ticks")
        self.assertIsNone(paused["tick_rate"])

        realtime = llm_agent.build_llm_gate_metadata(
            [1, 2], realtime=True, tick_rate=4.0
        )
        self.assertEqual(realtime["mode"], "realtime")
        self.assertEqual(realtime["gap_unit"], "sim_ticks")
        self.assertEqual(realtime["tick_rate"], 4.0)
        # Gate dict must be JSON-serializable for RESULT_JSON.
        json.dumps(realtime)

        replay = llm_agent.build_llm_gate_metadata(
            [2, 17],
            realtime=False,
            tick_rate=10.0,
            latency_replay_rate=3.0,
        )
        self.assertEqual(replay["mode"], "latency_replay")
        self.assertEqual(replay["gap_unit"], "base_ticks")
        self.assertEqual(replay["tick_rate"], 3.0)

    def test_latency_replay_fractional_carry_avoids_rounding_bias(self):
        carry = 0.0
        emitted = []
        for _ in range(10):
            ticks, carry = llm_agent.latency_replay_ticks(0.05, 3.0, carry)
            emitted.append(ticks)
        self.assertEqual(sum(emitted), 1)
        self.assertAlmostEqual(carry, 0.5)
        ticks, carry = llm_agent.latency_replay_ticks(0.5, 3.0, carry)
        self.assertEqual(ticks, 2)
        self.assertAlmostEqual(carry, 0.0)

    def test_fit_observation_json_always_valid_and_keeps_core(self):
        """S3/#208: over-budget observations are trimmed structurally, never by
        a mid-JSON string slice, so the payload always parses and the core
        (agent, base, mechanics) survives."""
        obs_json = {
            "tick": 100,
            "agent": {"id": 0, "energy": 50.0},
            "base": {"integrity": 90.0, "n_offline": 0},
            "mechanics": {"gather_duration_ticks": 3, "process_duration_ticks": 5},
            "team": [{"agent_id": i, "energy": 10.0} for i in range(10)],
            "messages": [{"tick": t, "sender": 1, "payload": "x" * 50} for t in range(20)],
            "events": ["evt" * 20 for _ in range(10)],
            "visible_fauna": [{"fauna_type": "grazer"} for _ in range(10)],
            "visible_routes": [{"route_id": i} for i in range(10)],
        }
        full = len(json.dumps(obs_json, separators=(",", ":")))
        # Budget above the irreducible core but well below the full payload:
        # the ladder must drop whole sections and land under budget.
        fitted = llm_agent._fit_observation_json(obs_json, 300)
        self.assertLess(len(fitted), full)
        self.assertLessEqual(len(fitted), 300)
        parsed = json.loads(fitted)  # must not raise
        # Dynamic core control state is never dropped. Invariant mechanics may
        # be dropped before team/world state under an impossible legacy cap.
        self.assertIn("agent", parsed)
        self.assertIn("base", parsed)
        self.assertIn("mechanics", parsed["_truncated"])
        self.assertIn("_truncated", parsed)

    def test_fit_observation_json_best_effort_floor_stays_valid(self):
        """Even below the irreducible core budget, the result is valid JSON
        with the core preserved (best-effort floor, never a broken slice)."""
        obs_json = {
            "tick": 1,
            "agent": {"id": 0, "energy": 50.0},
            "base": {"integrity": 90.0},
            "mechanics": {"gather_duration_ticks": 3},
            "team": [{"agent_id": i} for i in range(10)],
        }
        fitted = llm_agent._fit_observation_json(obs_json, 10)
        parsed = json.loads(fitted)  # must not raise despite impossible budget
        self.assertIn("agent", parsed)
        self.assertIn("mechanics", parsed["_truncated"])

    def test_fit_observation_json_no_op_when_under_budget(self):
        obs_json = {"tick": 1, "agent": {"id": 0}, "mechanics": {"gather_duration_ticks": 3}}
        fitted = llm_agent._fit_observation_json(obs_json, 10000)
        self.assertEqual(json.loads(fitted), obs_json)
        self.assertNotIn("_truncated", json.loads(fitted))

    def test_step_logger_persists_run_and_api_model(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            logger = llm_agent.StepLogger(
                path,
                run_id="batch/condition/seed-0",
                api_model="provider-model",
            )
            logger.log(
                step=0,
                tick_before=0,
                tick_after=1,
                action_name="observe",
                agent_id=0,
                tokens_prompt=1,
                tokens_completion=1,
                context_messages=1,
                context_est_tokens=1,
                action_valid=True,
                wall_clock_ms=1.0,
                tool_call_json="{}",
                llm_reasoning="",
                reward=0.0,
                model="reported-model",
                config="route_phased",
                seed=0,
                prompt_variant="default",
                synchronous=False,
                condition_id="condition",
            )
            logger.close()
            row = json.loads(path.read_text())
        self.assertEqual(row["run_id"], "batch/condition/seed-0")
        self.assertEqual(row["api_model"], "provider-model")


if __name__ == "__main__":
    unittest.main()
