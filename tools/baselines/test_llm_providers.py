"""Offline tests for the LLM provider adapters."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_providers import (
    LmStudioProvider,
    MantleProvider,
    ProviderRequestError,
    responses_tools,
)


CHAT_TOOL = {
    "type": "function",
    "function": {
        "name": "observe",
        "description": "Observe one agent.",
        "parameters": {
            "type": "object",
            "properties": {"agent_id": {"type": "integer"}},
            "required": ["agent_id"],
        },
    },
}


class FakeClient:
    def __init__(self, responses):
        self.calls = []
        self._responses = iter(responses)
        outer = self

        class Responses:
            def create(self, **kwargs):
                outer.calls.append(kwargs)
                return next(outer._responses)

        self.responses = Responses()
        self.closed = False

    def close(self):
        self.closed = True


def response(response_id, output, text="", *, status="completed", reason=None):
    return SimpleNamespace(
        id=response_id,
        output=output,
        output_text=text,
        status=status,
        incomplete_details=(
            SimpleNamespace(reason=reason) if reason is not None else None
        ),
        usage=SimpleNamespace(
            input_tokens=30,
            output_tokens=12,
            output_tokens_details=SimpleNamespace(reasoning_tokens=3),
        ),
    )


class ToolConversionTest(unittest.TestCase):
    def test_chat_tool_converts_to_responses_shape(self):
        converted = responses_tools([CHAT_TOOL])
        self.assertEqual(converted[0]["type"], "function")
        self.assertEqual(converted[0]["name"], "observe")
        self.assertNotIn("function", converted[0])


class MantleProviderTest(unittest.TestCase):
    def test_output_cap_incomplete_does_not_advance_conversation(self):
        incomplete = response(
            "resp-cut", [], status="incomplete", reason="max_output_tokens"
        )
        complete = response("resp-ok", [], text="done")
        fake = FakeClient([incomplete, complete])
        provider = MantleProvider(
            model="model", profile="unused", reset_interval=8,
            client_factory=lambda: fake,
        )
        messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "start"},
        ]

        first = provider.complete(messages, [CHAT_TOOL], max_output_tokens=1024)
        self.assertEqual(first.output_status, "incomplete")
        self.assertEqual(first.incomplete_reason, "max_output_tokens")
        self.assertIsNone(provider._previous_response_id)
        self.assertEqual(provider._turns_since_reset, 0)

        second = provider.complete(messages, [CHAT_TOOL], max_output_tokens=2048)
        self.assertEqual(second.output_status, "completed")
        self.assertEqual(second.max_output_tokens, 2048)
        self.assertEqual(provider._previous_response_id, "resp-ok")
        self.assertNotIn("previous_response_id", fake.calls[1])

    def test_function_call_then_continuation(self):
        first = response(
            "resp-1",
            [
                SimpleNamespace(
                    type="function_call",
                    call_id="call-1",
                    name="observe",
                    arguments='{"agent_id":0}',
                )
            ],
        )
        second = response(
            "resp-2",
            [SimpleNamespace(type="message", content=[])],
            text="done",
        )
        fake = FakeClient([first, second])
        provider = MantleProvider(
            model="openai.gpt-5.6-terra",
            profile="unused",
            client_factory=lambda: fake,
        )
        messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "start"},
        ]

        result1 = provider.complete(messages, [CHAT_TOOL])
        self.assertEqual(result1.tool_calls[0].function.name, "observe")
        self.assertEqual(result1.usage.reasoning_tokens, 3)
        self.assertEqual(fake.calls[0]["instructions"], "system")
        self.assertFalse(fake.calls[0]["parallel_tool_calls"])
        self.assertTrue(fake.closed)

        provider.record_tool_output("call-1", '{"ok":true}')
        messages.append({"role": "user", "content": "Continue."})
        result2 = provider.complete(messages, [CHAT_TOOL])

        self.assertEqual(result2.content, "done")
        self.assertEqual(fake.calls[1]["previous_response_id"], "resp-1")
        self.assertEqual(
            fake.calls[1]["input"][0],
            {
                "type": "function_call_output",
                "call_id": "call-1",
                "output": '{"ok":true}',
            },
        )

    def test_failed_request_retains_pending_output(self):
        class FailureResponses:
            def create(self, **_kwargs):
                raise RuntimeError("transport failed")

        failure_client = SimpleNamespace(responses=FailureResponses())
        provider = MantleProvider(
            model="model",
            profile="unused",
            client_factory=lambda: failure_client,
        )
        provider._previous_response_id = "resp-1"
        provider.record_tool_output("call-1", "result")

        with self.assertRaises(RuntimeError):
            provider.complete([{"role": "user", "content": "continue"}], [CHAT_TOOL])
        self.assertEqual(len(provider._pending_outputs), 1)

    def test_periodic_checkpoint_drops_previous_response_id(self):
        first = response(
            "resp-1",
            [
                SimpleNamespace(
                    type="function_call",
                    call_id="call-1",
                    name="observe",
                    arguments='{"agent_id":0}',
                )
            ],
        )
        second = response("resp-2", [], text="checkpointed")
        fake = FakeClient([first, second])
        provider = MantleProvider(
            model="model",
            profile="unused",
            reset_interval=1,
            client_factory=lambda: fake,
        )
        messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "start"},
        ]
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 9")
        messages.insert(1, {"role": "user", "content": "ACTION HISTORY\nmove"})
        result = provider.complete(messages, [CHAT_TOOL])

        self.assertTrue(result.conversation_reset)
        self.assertNotIn("previous_response_id", fake.calls[1])
        self.assertIn("tick 9", fake.calls[1]["input"][0]["content"])

    def test_required_tool_choice_is_forwarded(self):
        fake = FakeClient([response("resp-1", [])])
        provider = MantleProvider(
            model="model",
            profile="unused",
            tool_choice="required",
            client_factory=lambda: fake,
        )
        provider.complete(
            [
                {"role": "system", "content": "system"},
                {"role": "user", "content": "call"},
            ],
            [CHAT_TOOL],
        )
        self.assertEqual(fake.calls[0]["tool_choice"], "required")

    def test_timeout_is_wrapped_as_provider_request_failure(self):
        class TimeoutResponses:
            def create(self, **_kwargs):
                raise TimeoutError("slow")

        client = SimpleNamespace(
            responses=TimeoutResponses(),
            close=lambda: None,
        )
        provider = MantleProvider(
            model="model",
            profile="unused",
            client_factory=lambda: client,
        )
        with self.assertRaises(ProviderRequestError):
            provider.complete(
                [{"role": "user", "content": "call"}],
                [CHAT_TOOL],
            )


class LmStudioProviderTest(unittest.TestCase):
    def test_served_model_identity_is_preserved(self):
        response_obj = SimpleNamespace(
            id="response-1",
            model="qwen/qwen3.5-4b",
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="",
                        tool_calls=[],
                    )
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=4,
                completion_tokens=2,
            ),
        )

        class Completions:
            def create(self, **kwargs):
                self.kwargs = kwargs
                return response_obj

        completions = Completions()
        client = SimpleNamespace(
            chat=SimpleNamespace(completions=completions)
        )
        provider = LmStudioProvider(client, "qwen/qwen3.5-4b")
        result = provider.complete(
            [{"role": "user", "content": "call"}],
            [CHAT_TOOL],
            timeout_seconds=12.0,
        )
        self.assertEqual(result.served_model, "qwen/qwen3.5-4b")
        self.assertEqual(completions.kwargs["timeout"], 12.0)

    def test_transport_failure_is_typed_as_provider_failure(self):
        class Completions:
            def create(self, **_kwargs):
                raise OSError("connection refused")

        client = SimpleNamespace(
            chat=SimpleNamespace(completions=Completions())
        )
        provider = LmStudioProvider(client, "qwen/qwen3.5-4b")
        with self.assertRaises(ProviderRequestError):
            provider.complete(
                [{"role": "user", "content": "call"}],
                [CHAT_TOOL],
            )

    def test_adapter_bug_remains_infrastructure_exception(self):
        class BrokenResponse:
            choices = []

        class Completions:
            def create(self, **_kwargs):
                return BrokenResponse()

        client = SimpleNamespace(
            chat=SimpleNamespace(completions=Completions())
        )
        provider = LmStudioProvider(client, "qwen/qwen3.5-4b")
        with self.assertRaises(IndexError):
            provider.complete(
                [{"role": "user", "content": "call"}],
                [CHAT_TOOL],
            )


if __name__ == "__main__":
    unittest.main()
