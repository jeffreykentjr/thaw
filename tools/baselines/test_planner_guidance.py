"""Offline tests for exact-adherence planner guidance."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from llm_providers import FunctionCall, ProviderResponse, ToolCall, Usage
from planner_guidance import (
    DuplicateKeyError,
    GuidedMantleAdapter,
    arguments_match,
    exact_schema,
    expected_action_arguments,
    guidance_tool,
    parse_arguments,
)


class FakeProvider:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def complete(self, messages, tools):
        self.calls.append((messages, tools))
        if self.error is not None:
            raise self.error
        return self.response


def response(name: str, arguments: str) -> ProviderResponse:
    return ProviderResponse(
        content="",
        tool_calls=[
            ToolCall(
                id="call-1",
                function=FunctionCall(name=name, arguments=arguments),
            )
        ],
        usage=Usage(prompt_tokens=11, completion_tokens=7, reasoning_tokens=3),
        provider_response_id="resp-1",
    )


class CanonicalArgumentsTest(unittest.TestCase):
    def test_numeric_spellings_compare_equal(self):
        matched, emitted = arguments_match(
            {"agent_id": 1, "target_x": 1.0},
            '{"target_x":1e0,"agent_id":1.0}',
        )
        self.assertTrue(matched)
        self.assertEqual(emitted["target_x"], 1.0)

    def test_bool_does_not_equal_integer(self):
        matched, _ = arguments_match({"agent_id": 1}, '{"agent_id":true}')
        self.assertFalse(matched)

    def test_duplicate_keys_are_rejected(self):
        with self.assertRaises(DuplicateKeyError):
            parse_arguments('{"agent_id":1,"agent_id":2}')

    def test_non_finite_numbers_are_rejected(self):
        matched, emitted = arguments_match({"x": 1}, '{"x":NaN}')
        self.assertFalse(matched)
        self.assertIn("parse_error", emitted)

    def test_extra_keys_fail(self):
        matched, _ = arguments_match(
            {"agent_id": 1}, '{"agent_id":1,"extra":0}'
        )
        self.assertFalse(matched)


class SchemaTest(unittest.TestCase):
    def test_schema_is_closed_and_exact(self):
        args = {"agent_id": 0, "target_x": 1.5}
        schema = exact_schema(args)
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["required"], ["agent_id", "target_x"])
        self.assertEqual(schema["properties"]["target_x"]["enum"], [1.5])
        tool = guidance_tool("move_to", args)
        self.assertEqual(tool["function"]["name"], "move_to")

    def test_expected_move_arguments_include_agent_and_coordinates(self):
        params = SimpleNamespace(target_x=-80.0, target_y=0.0)
        self.assertEqual(
            expected_action_arguments(1, "move_to", params),
            {"agent_id": 1, "target_x": -80.0, "target_y": 0.0},
        )


class AdapterTest(unittest.TestCase):
    def _adapter(self, provider):
        tmp = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False)
        tmp.close()
        path = Path(tmp.name)
        adapter = GuidedMantleAdapter(
            path, provider_factory=lambda: provider
        )
        self.addCleanup(path.unlink, missing_ok=True)
        self.addCleanup(adapter.close)
        return adapter, path

    def test_exact_call_is_adherent_and_request_has_no_observation(self):
        provider = FakeProvider(response("deposit", '{"slot":2,"agent_id":0,"target":9}'))
        adapter, path = self._adapter(provider)
        decision = adapter.authorize(
            action_name="deposit",
            arguments={"agent_id": 0, "target": 9, "slot": 2},
            tick_before=100,
            step=1,
            agent_id=0,
        )
        adapter.record_tick_after(step=1, tick_before=100, tick_after=174)
        self.assertTrue(decision.adherence)
        messages, tools = provider.calls[0]
        self.assertEqual(len(messages), 2)
        self.assertNotIn("observation", messages[1]["content"].lower())
        payload = json.loads(messages[1]["content"])
        self.assertEqual(payload["REQUIRED_ACTION"]["function"], "deposit")
        self.assertEqual(len(tools), 1)
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(rows[1]["ticks_consumed"], 74)

    def test_wrong_action_terminates_adherence(self):
        provider = FakeProvider(response("gather", '{"agent_id":0,"target":9,"slot":2}'))
        adapter, _ = self._adapter(provider)
        decision = adapter.authorize(
            action_name="deposit",
            arguments={"agent_id": 0, "target": 9, "slot": 2},
            tick_before=1,
            step=1,
            agent_id=0,
        )
        self.assertEqual(decision.status, "planner_adherence_failure")
        self.assertFalse(decision.adherence)

    def test_multiple_calls_fail_adherence(self):
        provider_response = ProviderResponse(
            content="",
            tool_calls=[
                ToolCall("a", FunctionCall("deposit", '{"agent_id":0}')),
                ToolCall("b", FunctionCall("deposit", '{"agent_id":0}')),
            ],
            usage=Usage(),
        )
        adapter, _ = self._adapter(FakeProvider(provider_response))
        decision = adapter.authorize(
            action_name="deposit",
            arguments={"agent_id": 0},
            tick_before=1,
            step=1,
            agent_id=0,
        )
        self.assertEqual(decision.status, "planner_adherence_failure")

    def test_provider_exception_is_provider_failure(self):
        adapter, _ = self._adapter(FakeProvider(error=TimeoutError("slow")))
        decision = adapter.authorize(
            action_name="gather",
            arguments={"agent_id": 0, "resource_node": 7},
            tick_before=1,
            step=1,
            agent_id=0,
        )
        self.assertEqual(decision.status, "provider_failure")
        self.assertIn("TimeoutError", decision.error)


if __name__ == "__main__":
    unittest.main()

