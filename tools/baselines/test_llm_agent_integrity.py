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
