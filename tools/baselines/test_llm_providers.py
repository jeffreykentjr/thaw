"""Offline tests for the LLM provider adapters."""

from __future__ import annotations

import json
import sys
import unittest

import pytest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_providers import (
    CONVERSE_EFFORT_SEMANTICS,
    ConverseProvider,
    LmStudioProvider,
    MantleProvider,
    ProviderRequestError,
    converse_tools,
    responses_tools,
    ContextOverflowError,
    SUMMARY_REQUEST,
    SUMMARY_FALLBACK,
    STATE_SNAPSHOT_PREFIX,
    COMPACTION_PREAMBLE,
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


def response(
    response_id,
    output,
    text="",
    *,
    status="completed",
    reason=None,
    cached=None,
    cache_write=None,
    input_tokens=30,
    output_tokens=12,
):
    usage = SimpleNamespace(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        output_tokens_details=SimpleNamespace(reasoning_tokens=3),
    )
    if cached is not None or cache_write is not None:
        usage.input_tokens_details = SimpleNamespace(
            cached_tokens=cached or 0,
            cache_write_tokens=cache_write or 0,
        )
    return SimpleNamespace(
        id=response_id,
        output=output,
        output_text=text,
        status=status,
        incomplete_details=(
            SimpleNamespace(reason=reason) if reason is not None else None
        ),
        usage=usage,
    )


def function_call(call_id, name="observe", arguments='{"agent_id":0}'):
    return SimpleNamespace(
        type="function_call",
        id=f"fc-{call_id}",
        call_id=call_id,
        name=name,
        arguments=arguments,
    )


def reasoning(item_id, text="thinking"):
    return SimpleNamespace(
        type="reasoning",
        id=item_id,
        summary=[SimpleNamespace(type="summary_text", text=text)],
    )


def _text_of(item):
    """Text of a user/developer item in either string or block form."""

    content = item.get("content")
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content)


def _plain_output(items):
    """The plain-dict form the provider stores for SimpleNamespace outputs."""

    def convert(obj):
        if isinstance(obj, SimpleNamespace):
            return {k: convert(v) for k, v in vars(obj).items() if v is not None}
        if isinstance(obj, list):
            return [convert(v) for v in obj]
        return obj

    return [convert(item) for item in items]


def _block_user(text):
    return {"role": "user", "content": [{"type": "input_text", "text": text}]}


def _normalize_delta(items):
    """Chained string-form deltas rendered as block-form for comparison."""

    return [
        _block_user(item["content"])
        if item.get("role") == "user" and isinstance(item.get("content"), str)
        else item
        for item in items
    ]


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
        # The client is reused across calls and closed by the provider.
        self.assertFalse(fake.closed)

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


SYSTEM = "system prompt text"
START = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": "start"},
]


def stateless_provider(fake, **overrides):
    """Stateless provider on the historical turn-count reset (turns mode)."""
    kwargs = dict(
        model="openai.gpt-5.6-terra",
        profile="unused",
        conversation_mode="stateless",
        cache_mode="implicit",
        prompt_cache_key="run/cond/seed-1",
        client_factory=lambda: fake,
        compaction_mode="turns",
    )
    kwargs.update(overrides)
    return MantleProvider(**kwargs)


def tokens_provider(fake, **overrides):
    """Stateless provider with token-budget compaction (the campaign mode)."""
    kwargs = dict(
        model="openai.gpt-5.6-terra",
        profile="unused",
        conversation_mode="stateless",
        cache_mode="explicit",
        prompt_cache_key="run/cond/seed-1",
        client_factory=lambda: fake,
        compaction_mode="tokens",
        context_budget_tokens=10_000,
    )
    kwargs.update(overrides)
    return MantleProvider(**kwargs)


class StatelessMantleProviderTest(unittest.TestCase):
    def test_stateless_first_call_shape(self):
        for cache_mode in ("off", "implicit", "explicit"):
            fake = FakeClient([response("r1", [])])
            provider = stateless_provider(fake, cache_mode=cache_mode)
            provider.complete(list(START), [CHAT_TOOL])
            call = fake.calls[0]
            self.assertNotIn("instructions", call)
            self.assertNotIn("previous_response_id", call)
            self.assertIs(call["store"], True)
            self.assertEqual(call["input"][0]["role"], "developer")
            self.assertEqual(call["input"][0]["content"][0]["type"], "input_text")
            self.assertEqual(call["input"][0]["content"][0]["text"], SYSTEM)
            self.assertEqual(_text_of(call["input"][1]), "start")
            if cache_mode == "off":
                self.assertNotIn("prompt_cache_key", call)
            else:
                self.assertEqual(call["prompt_cache_key"], "run/cond/seed-1")
            if cache_mode == "explicit":
                self.assertEqual(
                    call["extra_body"],
                    {"prompt_cache_options": {"mode": "explicit", "ttl": "30m"}},
                )
            else:
                self.assertNotIn("extra_body", call)

    def test_stateless_continuation_replays_full_output(self):
        first = response("r1", [reasoning("rs-1"), function_call("call-1")])
        second = response("r2", [], text="done")
        fake = FakeClient([first, second])
        provider = stateless_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", '{"ok":true}')
        messages.append({"role": "user", "content": "Continue."})
        provider.complete(messages, [CHAT_TOOL])

        expected = [
            {
                "role": "developer",
                "content": [{"type": "input_text", "text": SYSTEM}],
            },
            _block_user("start"),
            *_plain_output([reasoning("rs-1"), function_call("call-1")]),
            {"type": "function_call_output", "call_id": "call-1", "output": '{"ok":true}'},
            _block_user("Continue."),
        ]
        self.assertEqual(fake.calls[1]["input"], expected)
        self.assertEqual(fake.calls[1]["input"][2]["id"], "rs-1")

    def test_stateless_incomplete_retry_resends_identical_input(self):
        cut = response("r-cut", [], status="incomplete", reason="max_output_tokens")
        ok = response("r-ok", [function_call("call-1")])
        fake = FakeClient([cut, ok])
        provider = stateless_provider(fake)
        first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=1024)
        self.assertEqual(first.output_status, "incomplete")
        self.assertEqual(provider._history, [])
        second = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=2048)
        self.assertEqual(fake.calls[1]["input"], fake.calls[0]["input"])
        self.assertEqual(
            first.request_meta["input_sha256"], second.request_meta["input_sha256"]
        )
        self.assertEqual(fake.calls[1]["max_output_tokens"], 2048)
        self.assertEqual(len(provider._history), 2)
        self.assertEqual(provider._turns_since_reset, 1)

    def test_stateless_reset_sends_checkpoint_with_empty_history(self):
        responses = [
            response("r1", [function_call("call-1")]),
            response("r2", [function_call("call-2")]),
            response("r3", [function_call("call-3")]),
            response("r4", [], text="end"),
        ]
        fake = FakeClient(responses)
        provider = stateless_provider(fake, reset_interval=2)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 3")
        messages.append({"role": "user", "content": "Continue."})
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-2", "tick 9")
        messages.insert(1, {"role": "user", "content": "ACTION HISTORY\nmove"})
        result = provider.complete(messages, [CHAT_TOOL])

        self.assertTrue(result.conversation_reset)
        third = fake.calls[2]["input"]
        self.assertEqual(len(third), 2)
        self.assertEqual(third[0]["role"], "developer")
        checkpoint = _text_of(third[1])
        self.assertIn("Conversation checkpoint", checkpoint)
        self.assertIn("ACTION HISTORY\nmove", checkpoint)
        self.assertIn("LAST TOOL RESULT:\ntick 9", checkpoint)
        self.assertTrue(checkpoint.endswith("Continue."))
        self.assertEqual(json.loads(result.checkpoint_input), third[1:])

        provider.record_tool_output("call-3", "tick 12")
        provider.complete(messages, [CHAT_TOOL])
        fourth = fake.calls[3]["input"]
        self.assertEqual(fourth[:2], third)
        self.assertEqual(fourth[2:], [
            *_plain_output([function_call("call-3")]),
            {"type": "function_call_output", "call_id": "call-3", "output": "tick 12"},
            _block_user("Continue."),
        ])

    def test_stateless_window_equals_chained_server_view(self):
        script = []
        for turn in range(20):
            if turn == 5:
                script.append([SimpleNamespace(type="message", content=[])])
            elif turn == 11:
                script.append([function_call(f"call-{turn}a"), function_call(f"call-{turn}b")])
            else:
                script.append([reasoning(f"rs-{turn}"), function_call(f"call-{turn}")])
        chained_fake = FakeClient([response(f"c{i}", out) for i, out in enumerate(script)])
        stateless_fake = FakeClient([response(f"s{i}", out) for i, out in enumerate(script)])
        chained = MantleProvider(
            model="m", profile="unused", reset_interval=8,
            client_factory=lambda: chained_fake,
        )
        stateless = stateless_provider(stateless_fake, reset_interval=8)

        def drive(provider, fake_client):
            messages = list(START)
            inputs = []
            for turn, out in enumerate(script):
                result = provider.complete(messages, [CHAT_TOOL])
                inputs.append(fake_client.calls[-1]["input"])
                calls = result.tool_calls
                if not calls:
                    messages.append({"role": "assistant", "content": ""})
                    messages.append({"role": "user", "content": "Please choose a tool to call."})
                    continue
                for extra in calls[1:]:
                    provider.record_tool_output(extra.id, "Error: one tool call per turn.")
                provider.record_tool_output(calls[0].id, f"result {turn}")
                if turn == 3:
                    messages.insert(1, {"role": "user", "content": f"ACTION HISTORY\nt{turn}"})
                messages.append({"role": "user", "content": "Continue."})
            return inputs

        chained_inputs = drive(chained, chained_fake)
        stateless_inputs = drive(stateless, stateless_fake)

        server_view = []
        for turn, out in enumerate(script):
            call = chained_fake.calls[turn]
            if "previous_response_id" not in call:
                server_view = []
            server_view = server_view + _normalize_delta(chained_inputs[turn])
            self.assertEqual(
                stateless_inputs[turn][1:], server_view, f"turn {turn} diverged"
            )
            server_view = server_view + _plain_output(out)
        self.assertTrue(any("previous_response_id" not in c for c in chained_fake.calls[1:]))

    def test_stateless_explicit_breakpoints(self):
        responses = [response(f"r{i}", [function_call(f"call-{i}")]) for i in range(12)]
        fake = FakeClient(responses)
        provider = stateless_provider(fake, cache_mode="explicit", reset_interval=8)
        messages = list(START)
        for turn in range(12):
            provider.complete(messages, [CHAT_TOOL])
            provider.record_tool_output(f"call-{turn}", f"result {turn}")
            messages.append({"role": "user", "content": "Continue."})

        def marked(items):
            return [
                i for i, item in enumerate(items)
                if isinstance(item.get("content"), list)
                and "prompt_cache_breakpoint" in item["content"][0]
            ]

        third = fake.calls[3]["input"]
        marks = marked(third)
        self.assertEqual(marks[0], 0)
        self.assertEqual(marks[-1], len(third) - 1)
        self.assertEqual(len(marks), 3)
        user_positions = [i for i, it in enumerate(third) if it.get("role") == "user"]
        self.assertEqual(marks[1], user_positions[-2])
        for call in fake.calls:
            self.assertLessEqual(len(marked(call["input"])), 4)
            self.assertEqual(marked(call["input"])[0], 0)
        for item in provider._history:
            content = item.get("content")
            if isinstance(content, list):
                self.assertNotIn("prompt_cache_breakpoint", content[0])

    def test_stateless_ignores_context_manager_truncation(self):
        import llm_agent

        big = "x" * 3000
        fake = FakeClient([
            response("r1", [function_call("call-1")]),
            response("r2", [function_call("call-2")]),
            response("r3", [], text="end"),
        ])
        provider = stateless_provider(fake)
        ctx = llm_agent.ContextManager(400, SYSTEM)
        ctx.add_message({"role": "user", "content": "start"})
        provider.complete(ctx.get_messages(), [CHAT_TOOL])
        ctx.add_message({"role": "assistant", "content": "", "tool_calls": [
            {"id": "call-1", "function": {"name": "observe", "arguments": "{}"}}
        ]})
        ctx.add_message({"role": "tool", "tool_call_id": "call-1", "content": big})
        provider.record_tool_output("call-1", big)
        for _ in range(6):
            ctx.add_message({"role": "user", "content": "Continue."})
        provider.complete(ctx.get_messages(), [CHAT_TOOL])
        provider.record_tool_output("call-2", "small")
        ctx.add_message({"role": "user", "content": "Continue."})
        provider.complete(ctx.get_messages(), [CHAT_TOOL])

        sent = [
            item for item in fake.calls[2]["input"]
            if item.get("type") == "function_call_output" and item["call_id"] == "call-1"
        ]
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0]["output"], big)
        tool_msgs = [m for m in ctx.messages if m.get("role") == "tool"]
        self.assertTrue(all(len(m["content"]) < 3000 for m in tool_msgs) or not tool_msgs)

    def test_usage_parses_cached_and_cache_write_tokens(self):
        fake = FakeClient([
            response("r1", [], cached=20, cache_write=5),
            response("r2", []),
        ])
        provider = stateless_provider(fake)
        first = provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(first.usage.cached_tokens, 20)
        self.assertEqual(first.usage.cache_write_tokens, 5)
        self.assertEqual(first.usage.prompt_tokens, 30)
        # tokens_cached / tokens_cache_write on the trace row are the only
        # cached-token fields; request_meta does not duplicate them.
        self.assertNotIn("cached_tokens", first.request_meta)
        self.assertNotIn("cache_write_tokens", first.request_meta)
        second = provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(second.usage.cached_tokens, 0)
        self.assertEqual(second.usage.cache_write_tokens, 0)

    def test_usage_parses_dict_shaped_usage(self):
        raw = {
            "id": "r1", "output": [], "output_text": "", "status": "completed",
            "usage": {
                "input_tokens": 100, "output_tokens": 7,
                "input_tokens_details": {"cached_tokens": 64, "cache_write_tokens": 36},
                "output_tokens_details": {"reasoning_tokens": 2},
            },
        }
        fake = FakeClient([raw])
        provider = stateless_provider(fake)
        result = provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(result.usage.cached_tokens, 64)
        self.assertEqual(result.usage.cache_write_tokens, 36)
        self.assertEqual(result.usage.reasoning_tokens, 2)

    def test_request_meta_fields(self):
        fake = FakeClient([
            response("r1", [function_call("call-1")]),
            response("r2", [], text="end"),
        ])
        provider = stateless_provider(fake, reset_interval=1, dump_input=False)
        messages = list(START)
        first = provider.complete(messages, [CHAT_TOOL])
        meta = first.request_meta
        self.assertEqual(meta["conversation_mode"], "stateless")
        self.assertEqual(meta["cache_mode"], "implicit")
        self.assertIs(meta["store"], True)
        self.assertEqual(meta["reasoning_replay"], "by_id")
        self.assertIsNone(meta["previous_response_id"])
        self.assertFalse(meta["previous_response_id_sent"])
        self.assertFalse(meta["conversation_reset"])
        self.assertEqual(meta["input_items"], 2)
        self.assertEqual(meta["input_chars"], len(json.dumps(
            fake.calls[0]["input"], sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )))
        self.assertEqual(len(meta["input_sha256"]), 64)
        self.assertEqual(meta["history_items"], 0)
        self.assertEqual(len(meta["tools_sha256"]), 64)
        self.assertTrue(meta["client_created"])
        self.assertIsNone(meta["token_age_s"])
        self.assertNotIn("input_dump", meta)

        provider.record_tool_output("call-1", "tick 1")
        messages.append({"role": "user", "content": "Continue."})
        second = provider.complete(messages, [CHAT_TOOL])
        self.assertTrue(second.request_meta["conversation_reset"])
        self.assertFalse(second.request_meta["client_created"])
        # committed: block-form "start" plus the one function_call item
        self.assertEqual(second.request_meta["history_items"], 2)

        dumper = stateless_provider(FakeClient([response("r1", [])]), dump_input=True)
        dumped = dumper.complete(list(START), [CHAT_TOOL])
        self.assertEqual(dumped.request_meta["input_dump"][0]["role"], "developer")

    def test_explicit_cache_rejected_in_chained_mode(self):
        with self.assertRaises(ValueError):
            MantleProvider(
                model="m", profile="unused", conversation_mode="chained",
                cache_mode="explicit", client_factory=lambda: None,
            )
        with self.assertRaises(ValueError):
            MantleProvider(model="m", profile="unused", conversation_mode="bogus")

    def test_encrypted_reasoning_replay_kwargs(self):
        fake = FakeClient([response("r1", [])])
        provider = stateless_provider(fake, reasoning_replay="encrypted")
        result = provider.complete(list(START), [CHAT_TOOL])
        call = fake.calls[0]
        self.assertIs(call["store"], False)
        self.assertEqual(call["include"], ["reasoning.encrypted_content"])
        self.assertIs(result.request_meta["store"], False)
        self.assertEqual(result.request_meta["reasoning_replay"], "encrypted")

    def test_chained_implicit_adds_only_prompt_cache_key(self):
        fake = FakeClient([response("r1", [function_call("call-1")]), response("r2", [])])
        provider = MantleProvider(
            model="m", profile="unused", cache_mode="implicit",
            prompt_cache_key="key-1", client_factory=lambda: fake,
        )
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 1")
        messages.append({"role": "user", "content": "Continue."})
        second = provider.complete(messages, [CHAT_TOOL])
        for call in fake.calls:
            self.assertEqual(call["prompt_cache_key"], "key-1")
            self.assertNotIn("store", call)
            self.assertNotIn("extra_body", call)
        self.assertEqual(fake.calls[0]["instructions"], SYSTEM)
        self.assertEqual(fake.calls[0]["input"], [{"role": "user", "content": "start"}])
        self.assertEqual(fake.calls[1]["previous_response_id"], "r1")
        self.assertEqual(second.request_meta["previous_response_id"], "r1")
        self.assertTrue(second.request_meta["previous_response_id_sent"])
        self.assertIsNone(second.request_meta["store"])

    def test_chained_off_has_no_cache_key_and_default_key_is_generated(self):
        fake = FakeClient([response("r1", [])])
        provider = MantleProvider(model="m", profile="unused", client_factory=lambda: fake)
        provider.complete(list(START), [CHAT_TOOL])
        self.assertNotIn("prompt_cache_key", fake.calls[0])
        self.assertIsNone(provider.prompt_cache_key)
        generated = MantleProvider(
            model="openai.gpt-5.6-luna", profile="unused", cache_mode="implicit",
            client_factory=lambda: fake,
        )
        self.assertTrue(generated.prompt_cache_key.startswith("openai.gpt-5.6-luna:"))


class ClientReuseTest(unittest.TestCase):
    def test_factory_called_once_and_closed_by_provider(self):
        fake = FakeClient([response("r1", [function_call("call-1")]), response("r2", [])])
        created = []

        def factory():
            created.append(1)
            return fake

        provider = MantleProvider(model="m", profile="unused", client_factory=factory)
        messages = list(START)
        first = provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick")
        messages.append({"role": "user", "content": "Continue."})
        second = provider.complete(messages, [CHAT_TOOL])
        self.assertEqual(len(created), 1)
        self.assertTrue(first.request_meta["client_created"])
        self.assertFalse(second.request_meta["client_created"])
        self.assertFalse(fake.closed)
        provider.close()
        self.assertTrue(fake.closed)
        provider.close()

    def test_auth_error_reminted_once(self):
        class Denied(Exception):
            status_code = 401

        attempts = []

        class FlakyResponses:
            def __init__(self, outer):
                self.outer = outer

            def create(self, **kwargs):
                self.outer.calls.append(kwargs)
                attempts.append(kwargs)
                if len(attempts) == 1:
                    raise Denied("expired")
                return response("r1", [])

        class FlakyClient:
            def __init__(self):
                self.calls = []
                self.responses = FlakyResponses(self)
                self.closed = 0

            def close(self):
                self.closed += 1

        clients = []

        def factory():
            client = FlakyClient()
            clients.append(client)
            return client

        provider = MantleProvider(model="m", profile="unused", client_factory=factory)
        result = provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(len(clients), 2)
        self.assertEqual(clients[0].closed, 1)
        self.assertEqual(len(clients[1].calls), 1)
        self.assertTrue(result.request_meta["token_reminted"])
        self.assertTrue(result.request_meta["client_created"])

    def test_auth_error_twice_is_a_provider_failure(self):
        class Denied(Exception):
            status_code = 403

        class DeniedResponses:
            def create(self, **_kwargs):
                raise Denied("no")

        provider = MantleProvider(
            model="m", profile="unused",
            client_factory=lambda: SimpleNamespace(responses=DeniedResponses(), close=lambda: None),
        )
        with self.assertRaises(Denied):
            provider.complete(list(START), [CHAT_TOOL])

    def test_stale_token_triggers_new_client(self):
        import llm_providers

        fake_a = FakeClient([response("r1", [])])
        fake_b = FakeClient([response("r2", [])])
        clients = iter([fake_a, fake_b])
        provider = MantleProvider(model="m", profile="unused", client_factory=lambda: next(clients))
        provider.complete(list(START), [CHAT_TOOL])
        provider._token_minted_at = 0.0
        with mock.patch.object(llm_providers.time, "monotonic", return_value=llm_providers.TOKEN_MAX_AGE_SECONDS + 5):
            result = provider.complete(list(START), [CHAT_TOOL])
        self.assertTrue(result.request_meta["client_created"])
        self.assertTrue(fake_a.closed)
        self.assertEqual(len(fake_b.calls), 1)


if __name__ == "__main__":
    unittest.main()


def test_effort_none_omits_reasoning_summary():
    fake = FakeClient([response("r1", [])])
    provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p", effort="none",
                              client_factory=lambda: fake)
    provider.complete([{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], [], timeout_seconds=1)
    assert fake.calls[0]["reasoning"] == {"effort": "none"}
    fake2 = FakeClient([response("r2", [])])
    provider2 = MantleProvider(model="openai.gpt-5.6-terra", profile="p", effort="low",
                               client_factory=lambda: fake2)
    provider2.complete([{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], [], timeout_seconds=1)
    assert fake2.calls[0]["reasoning"] == {"effort": "low", "summary": "auto"}


class _OverflowError(Exception):
    status_code = 400

    def __str__(self):
        return "Your input exceeds the context length of the model"


# Exact text of LM Studio's oversize-prompt rejection (parity probe h on the
# dense model, rebuttal/runs/local_parity_probe_v1/qwen3.8-27b): HTTP 500
# wrapping the engine's 400. The MoE text differs only in the numbers.
LM_STUDIO_OVERFLOW_TEXT = (
    "Error code: 500 - {'error': {'message': 'Engine protocol predict request "
    "returned 400: {\"error\":{\"code\":400,\"message\":\"request (405661 tokens) "
    "exceeds the available context size (32768 tokens), try increasing it\","
    "\"type\":\"exceed_context_size_error\",\"n_prompt_tokens\":405661,"
    "\"n_ctx\":32768}}', 'type': 'internal_error', 'param': None, 'code': 'unknown'}}"
)


class _FlakyClient(FakeClient):
    """Raise the queued exception the first time a request matches."""

    def __init__(self, responses, *, raise_on_call=None, exc=None):
        super().__init__(responses)
        self._raise_on = set(raise_on_call if isinstance(raise_on_call, (set, list, tuple)) else [raise_on_call])
        self._exc = exc
        outer = self

        class Responses:
            def create(self, **kwargs):
                index = len(outer.calls)
                outer.calls.append(kwargs)
                if index in outer._raise_on:
                    raise outer._exc
                return next(outer._responses)

        self.responses = Responses()


def _is_summary_call(kwargs):
    items = kwargs.get("input") or []
    if not items:
        return False
    return _text_of(items[-1]).startswith(SUMMARY_REQUEST[:40])


def _summary_calls(fake):
    return [c for c in fake.calls if _is_summary_call(c)]


def _turn_calls(fake):
    return [c for c in fake.calls if not _is_summary_call(c)]


class TokensCompactionTest(unittest.TestCase):
    def _play(self, provider, fake_len, messages, tokens=None):
        """Drive turns: each response is a function call whose output is recorded."""
        raise NotImplementedError

    def test_budget_validation_and_mode_constraints(self):
        fake = FakeClient([])
        with self.assertRaises(ValueError):
            MantleProvider(model="m", profile="p", conversation_mode="chained",
                           compaction_mode="tokens", client_factory=lambda: fake)
        with self.assertRaises(ValueError):
            tokens_provider(fake, context_budget_tokens=272_000)
        with self.assertRaises(ValueError):
            tokens_provider(fake, context_budget_tokens=8_000)
        # Budget plus slack must stay at or under the pricing tier.
        from llm_providers import CONTEXT_BUDGET_SLACK_TOKENS, CONTEXT_PRICING_TIER_TOKENS
        limit = CONTEXT_PRICING_TIER_TOKENS - CONTEXT_BUDGET_SLACK_TOKENS
        self.assertEqual(tokens_provider(fake, context_budget_tokens=limit).context_budget_tokens, limit)
        with self.assertRaises(ValueError):
            tokens_provider(fake, context_budget_tokens=limit + 1)
        with self.assertRaises(ValueError):
            tokens_provider(fake, compaction_mode="weekly")
        chained = MantleProvider(model="m", profile="p", client_factory=lambda: fake)
        self.assertEqual(chained.compaction_mode, "turns")
        stateless = MantleProvider(model="m", profile="p", conversation_mode="stateless",
                                   client_factory=lambda: fake)
        self.assertEqual(stateless.compaction_mode, "tokens")
        self.assertEqual(stateless.context_budget_tokens, 120_000)

    def test_trigger_is_deferred_to_the_call_after_crossing(self):
        # Turn 1 bills 5000 (below budget), turn 2 bills 10500 (crosses), so
        # turn 3 compacts: summary call, then the compaction turn.
        responses = [
            response("r1", [function_call("call-1")], input_tokens=5000),
            response("r2", [function_call("call-2")], input_tokens=10500),
            response("s1", [], text="I plan to keep gathering. Agent 0 thermal, agent 1 power."),
            response("r3", [function_call("call-3")], input_tokens=4000),
            response("r4", [function_call("call-4")], input_tokens=5200),
        ]
        fake = FakeClient(responses)
        provider = tokens_provider(fake)
        messages = list(START)
        r1 = provider.complete(messages, [CHAT_TOOL])
        self.assertFalse(r1.conversation_reset)
        provider.record_tool_output("call-1", "tick 3")
        messages.append({"role": "user", "content": "Continue."})
        r2 = provider.complete(messages, [CHAT_TOOL])
        self.assertFalse(r2.conversation_reset)   # crossing call is a normal turn
        self.assertEqual(len(fake.calls), 2)
        provider.record_tool_output("call-2", "tick 9")
        messages.insert(1, {"role": "user", "content": "ACTION HISTORY (recent):\n[t3] agent0:observe->ok"})
        messages.insert(2, {"role": "user", "content": STATE_SNAPSHOT_PREFIX + json.dumps({"tick": 9, "agents": []})})
        r3 = provider.complete(messages, [CHAT_TOOL])
        self.assertTrue(r3.conversation_reset)
        self.assertEqual(len(fake.calls), 4)      # summary call + compaction turn
        self.assertEqual(r3.request_meta["compaction_index"], 1)
        self.assertEqual(r3.request_meta["compaction_tokens_before"], 10500)
        self.assertFalse(r3.request_meta["context_overflow_recovered"])
        self.assertIsNone(r3.request_meta["reset_interval"])
        self.assertEqual(r3.request_meta["compaction_mode"], "tokens")
        self.assertEqual(r3.request_meta["context_budget_tokens"], 10_000)
        self.assertEqual(r3.compaction_summary, "I plan to keep gathering. Agent 0 thermal, agent 1 power.")
        self.assertEqual(r3.compaction_usage.prompt_tokens, 30)
        provider.record_tool_output("call-3", "tick 12")
        r4 = provider.complete(messages, [CHAT_TOOL])
        self.assertFalse(r4.conversation_reset)
        # The turn after a compaction extends from the compaction message.
        fourth = _turn_calls(fake)[3]["input"]
        third = _turn_calls(fake)[2]["input"]
        self.assertEqual(fourth[:2], third[:2])
        self.assertEqual(fourth[0]["role"], "developer")
        self.assertGreater(len(fourth), 2)

    def test_summary_call_shape_and_compaction_message_content(self):
        responses = [
            response("r1", [function_call("call-1")], input_tokens=12_000),
            response("s1", [], text="Summary text here."),
            response("r2", [function_call("call-2")], input_tokens=4000),
        ]
        fake = FakeClient(responses)
        provider = tokens_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 5 result")
        messages.insert(1, {"role": "user", "content": "ACTION HISTORY (recent):\n[t5] agent0:gather->ok"})
        messages.insert(2, {"role": "user", "content": STATE_SNAPSHOT_PREFIX + json.dumps({"tick": 5, "base": {"integrity": 0.9}})})
        messages.append({"role": "user", "content": "Continue. Choose your next action."})
        result = provider.complete(messages, [CHAT_TOOL])

        summary_call = _summary_calls(fake)[0]
        # Same tools as the turn calls so the cached prefix is identical.
        self.assertEqual(summary_call["tools"], _turn_calls(fake)[0]["tools"])
        self.assertTrue(summary_call["tools"])
        # tool_choice, parallel_tool_calls, and reasoning equal the turn's:
        # each of them renders into the cached prefix.
        turn0 = _turn_calls(fake)[0]
        self.assertEqual(summary_call["tool_choice"], turn0["tool_choice"])
        self.assertEqual(summary_call["parallel_tool_calls"], turn0["parallel_tool_calls"])
        self.assertEqual(summary_call["reasoning"], turn0["reasoning"])
        self.assertNotEqual(summary_call["reasoning"], {"effort": "none"})
        self.assertIs(summary_call["store"], False)
        self.assertEqual(summary_call["max_output_tokens"], 800)
        self.assertEqual(summary_call["prompt_cache_key"], "run/cond/seed-1")
        self.assertEqual(summary_call["extra_body"]["prompt_cache_options"]["mode"], "explicit")
        self.assertEqual(summary_call["input"][0]["role"], "developer")
        self.assertEqual(_text_of(summary_call["input"][-1]), SUMMARY_REQUEST)
        # summary input = developer + committed history (start user, function
        # call) + the pending tool output + the request. The output must be
        # present: the API rejects a function call without its output.
        self.assertEqual(len(summary_call["input"]), 5)
        self.assertEqual(summary_call["input"][3]["type"], "function_call_output")
        self.assertEqual(summary_call["input"][3]["call_id"], "call-1")
        calls = {it.get("call_id") for it in summary_call["input"] if it.get("type") == "function_call"}
        outputs = {it.get("call_id") for it in summary_call["input"] if it.get("type") == "function_call_output"}
        self.assertTrue(calls <= outputs)
        marks = [i for i, it in enumerate(summary_call["input"]) if "prompt_cache_breakpoint" in str(it)]
        self.assertEqual(len(marks), 3)   # developer, last committed user, summary request
        self.assertEqual(result.request_meta["summary_status"], "completed")
        self.assertNotIn("summary_error", result.request_meta)

        turn = _turn_calls(fake)[1]["input"]
        self.assertEqual(len(turn), 2)
        text = _text_of(turn[1])
        self.assertTrue(text.startswith(COMPACTION_PREAMBLE.format(index=1, tick=" at tick 5")))
        order = [text.index(k) for k in (
            "Your own summary of play so far:\nSummary text here.",
            "Current state snapshot:\n",
            '"integrity": 0.9',
            "Recent actions:\nACTION HISTORY (recent):\n[t5] agent0:gather->ok",
            "LAST TOOL RESULT:\ntick 5 result",
        )]
        self.assertEqual(order, sorted(order))
        self.assertTrue(text.endswith("Continue. Choose your next action."))
        self.assertTrue(result.conversation_reset)
        # checkpoint_input is the clean turn item; the wire copy carries the
        # explicit breakpoint annotation.
        stripped = json.loads(json.dumps(turn[1:]))
        for item in stripped:
            for block in item.get("content", []):
                block.pop("prompt_cache_breakpoint", None)
        self.assertEqual(json.loads(result.checkpoint_input), stripped)
        marks = [i for i, it in enumerate(turn) if "prompt_cache_breakpoint" in str(it)]
        # developer and the compaction message (history dropped, so the
        # trailing user item is also the last committed one).
        self.assertEqual(marks, [0, 1])

    def test_summary_failure_falls_back_and_proceeds(self):
        responses = [
            response("r1", [function_call("call-1")], input_tokens=12_000),
            response("r2", [function_call("call-2")], input_tokens=4000),
        ]
        fake = _FlakyClient(responses, raise_on_call=1, exc=TimeoutError("slow"))
        provider = tokens_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 5")
        result = provider.complete(messages, [CHAT_TOOL])
        self.assertTrue(result.conversation_reset)
        self.assertEqual(result.compaction_summary, SUMMARY_FALLBACK)
        self.assertIsNone(result.compaction_usage)
        self.assertIn("summary_error", result.request_meta)
        self.assertEqual(result.request_meta["summary_status"], "error")
        self.assertIn(SUMMARY_FALLBACK, _text_of(_turn_calls(fake)[1]["input"][1]))

    def test_incomplete_summary_is_used_but_flagged(self):
        responses = [
            response("r1", [function_call("call-1")], input_tokens=12_000),
            response("s1", [], text="Cut off summ", status="incomplete", reason="max_output_tokens"),
            response("r2", [function_call("call-2")], input_tokens=4000),
        ]
        fake = FakeClient(responses)
        provider = tokens_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 5")
        result = provider.complete(messages, [CHAT_TOOL])
        self.assertTrue(result.conversation_reset)
        self.assertEqual(result.compaction_summary, "Cut off summ")
        self.assertEqual(result.request_meta["summary_status"], "incomplete")
        self.assertNotIn("summary_error", result.request_meta)

    def test_context_overflow_detection_strings_and_code(self):
        from llm_providers import _is_context_overflow

        class _E(Exception):
            status_code = 400
            def __init__(self, text, code=None):
                super().__init__(text)
                self.code = code

        self.assertTrue(_is_context_overflow(_E("This model's maximum context length is 272000 tokens")))
        self.assertTrue(_is_context_overflow(_E("Your input exceeds the context window of this model")))
        self.assertTrue(_is_context_overflow(_E("bad request", code="context_length_exceeded")))
        self.assertFalse(_is_context_overflow(_E("invalid tool schema")))
        not_400 = _E("maximum context length"); not_400.status_code = 500
        self.assertFalse(_is_context_overflow(not_400))

    def test_lm_studio_overflow_is_recognised_on_a_500(self):
        from llm_providers import _is_context_overflow

        class _E(Exception):
            status_code = 500
            code = "unknown"
            body = None

        # The exact dense-model text, and the MoE text (same words, other
        # numbers: 405623 tokens against n_ctx 143360).
        self.assertTrue(_is_context_overflow(_E(LM_STUDIO_OVERFLOW_TEXT)))
        moe = LM_STUDIO_OVERFLOW_TEXT.replace("405661", "405623").replace("32768", "143360")
        self.assertTrue(_is_context_overflow(_E(moe)))
        # Either marker alone is enough, on any status, case-insensitively.
        self.assertTrue(_is_context_overflow(_E("Request EXCEEDS THE AVAILABLE CONTEXT SIZE")))
        self.assertTrue(_is_context_overflow(_E('{"type":"Exceed_Context_Size_Error"}')))
        on_400 = _E("request (5 tokens) exceeds the available context size (4 tokens)")
        on_400.status_code = 400
        self.assertTrue(_is_context_overflow(on_400))
        # A marker carried only in the SDK's body dict counts too.
        with_body = _E("Error code: 500")
        with_body.body = {"error": {"message": "request exceeds the available context size"}}
        self.assertTrue(_is_context_overflow(with_body))
        # The transient engine-restart 500 seen in the sizing run is not an overflow.
        self.assertFalse(_is_context_overflow(_E("Engine protocol predict request failed: fetch failed")))

    def test_incomplete_retry_resends_identical_input_across_pending_compaction(self):
        responses = [
            response("r1", [function_call("call-1")], input_tokens=12_000),
            response("s1", [], text="Summary."),
            response("r2", [], status="incomplete", reason="max_output_tokens", input_tokens=4000),
            response("s2", [], text="Summary."),
            response("r3", [function_call("call-2")], input_tokens=4100),
        ]
        fake = FakeClient(responses)
        provider = tokens_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 5")
        first = provider.complete(messages, [CHAT_TOOL])
        self.assertEqual(first.output_status, "incomplete")
        self.assertTrue(provider._compact_next)          # not consumed by an incomplete
        self.assertEqual(provider._compaction_count, 0)
        second = provider.complete(messages, [CHAT_TOOL], max_output_tokens=2048)
        turns = _turn_calls(fake)
        self.assertEqual(turns[1]["input"], turns[2]["input"])
        self.assertEqual(first.request_meta["input_sha256"], second.request_meta["input_sha256"])
        self.assertEqual(second.request_meta["compaction_index"], 1)
        self.assertEqual(provider._compaction_count, 1)
        self.assertFalse(provider._compact_next)

    def test_overflow_backstop_compacts_and_retries_once(self):
        responses = [
            response("r1", [function_call("call-1")], input_tokens=5000),
            response("s1", [], text="Summary after overflow."),
            response("r2", [function_call("call-2")], input_tokens=3000),
        ]
        fake = _FlakyClient(responses, raise_on_call=1, exc=_OverflowError())
        provider = tokens_provider(fake)
        messages = list(START)
        provider.complete(messages, [CHAT_TOOL])
        provider.record_tool_output("call-1", "tick 5")
        result = provider.complete(messages, [CHAT_TOOL])
        self.assertTrue(result.conversation_reset)
        self.assertTrue(result.request_meta["context_overflow_recovered"])
        self.assertEqual(result.request_meta["compaction_index"], 1)
        self.assertEqual(len(fake.calls), 4)   # turn (400), summary, compaction turn
        self.assertEqual(result.compaction_summary, "Summary after overflow.")
        # A second overflow on the compaction retry is not retried again.
        responses2 = [
            response("r1", [function_call("call-1")], input_tokens=5000),
            response("s1", [], text="Summary."),
        ]
        fake2 = _FlakyClient(responses2, raise_on_call={1, 3}, exc=_OverflowError())
        provider2 = tokens_provider(fake2)
        messages2 = list(START)
        provider2.complete(messages2, [CHAT_TOOL])
        provider2.record_tool_output("call-1", "tick 5")
        # The test exception is not an openai APIError, so it propagates raw;
        # a real 400 would surface as ProviderRequestError. Either way there
        # is no second compaction retry.
        with self.assertRaises(Exception):
            provider2.complete(messages2, [CHAT_TOOL])
        self.assertEqual(len(fake2.calls), 4)

    def test_turns_mode_is_unchanged_and_tokens_mode_ignores_reset_interval(self):
        responses = [response(f"r{i}", [function_call(f"call-{i}")], input_tokens=100) for i in range(1, 6)]
        fake = FakeClient(responses)
        provider = tokens_provider(fake, reset_interval=1)
        messages = list(START)
        for i in range(1, 6):
            result = provider.complete(messages, [CHAT_TOOL])
            provider.record_tool_output(f"call-{i}", f"tick {i}")
            self.assertFalse(result.conversation_reset)
        self.assertEqual(len(_summary_calls(fake)), 0)
        self.assertEqual(len(provider._history), 5 * 2 + 4)  # start user + per turn: fc, fco, (no continue text)


def test_side_channel_user_messages_never_reach_the_wire_as_turn_text():
    """ACTION HISTORY and STATE SNAPSHOT user messages are compaction-only
    inputs; the first call and continuations must not send them."""
    fake = FakeClient([response("r1", []), response("r2", [])])
    provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p", client_factory=lambda: fake,
                              conversation_mode="stateless", compaction_mode="tokens")
    messages = [
        {"role": "system", "content": "rules"},
        {"role": "user", "content": "ACTION HISTORY (recent):\n[t1] agent0:observe->ok"},
        {"role": "user", "content": STATE_SNAPSHOT_PREFIX + '{"tick": 5}'},
        {"role": "user", "content": "The episode has started."},
    ]
    provider.complete(messages, [], timeout_seconds=1)
    texts = json.dumps(fake.calls[0]["input"])
    assert "STATE SNAPSHOT" not in texts and "ACTION HISTORY" not in texts
    assert "The episode has started." in texts
    messages.append({"role": "assistant", "content": ""})
    messages.append({"role": "user", "content": "Continue."})
    provider.complete(messages, [], timeout_seconds=1)
    texts2 = json.dumps(fake.calls[1]["input"])
    assert "STATE SNAPSHOT" not in texts2 and texts2.count("Continue.") == 1


def test_compaction_meta_records_summary_wall_time():
    from fake_responses_client import FakeResponsesClient, PrefixCache, RoundRobinPolicy
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=2), cache=PrefixCache(chars_per_token=1.0), cache_simulation=True)
    provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p", client_factory=lambda: fake,
                              conversation_mode="stateless", compaction_mode="tokens", context_budget_tokens=9000)
    messages = [{"role": "system", "content": "r" * 2000}, {"role": "user", "content": "go"}]
    seen = None
    for i in range(20):
        result = provider.complete(messages, [], timeout_seconds=1)
        for call in result.tool_calls:
            provider.record_tool_output(call.id, "x" * 3000)
        if result.request_meta.get("compaction_index"):
            seen = result.request_meta
            break
        messages = messages + [{"role": "assistant", "content": ""}, {"role": "user", "content": f"turn {i}"}]
    assert seen is not None, "no compaction happened"
    assert isinstance(seen.get("compaction_wall_ms"), float) and seen["compaction_wall_ms"] >= 0.0


class OpenAICompatibleEndpointTest(unittest.TestCase):
    """The stateless instrument against a local OpenAI-compatible server."""

    def _provider(self, fake, **overrides):
        kwargs = dict(
            model="qwen/qwen3-30b",
            profile="unused",
            conversation_mode="stateless",
            cache_mode="implicit",
            prompt_cache_key="run/cond/seed-1",
            client_factory=lambda: fake,
            compaction_mode="tokens",
            context_budget_tokens=10_000,
            endpoint="openai-compatible",
            base_url="http://strix:1234/v1",
        )
        kwargs.update(overrides)
        return MantleProvider(**kwargs)

    def test_client_is_built_against_the_base_url_with_a_static_key(self):
        from llm_providers import build_openai_compatible_client
        built = {}

        class Client:
            def __init__(self, **kwargs):
                built.update(kwargs)

        with mock.patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=Client)}):
            build_openai_compatible_client("http://strix:1234/v1", "lm-studio", timeout_seconds=30.0)
        self.assertEqual(built["base_url"], "http://strix:1234/v1")
        self.assertEqual(built["api_key"], "lm-studio")
        self.assertEqual(built["max_retries"], 0)
        self.assertEqual(built["timeout"], 30.0)

    def test_no_token_mint_and_no_bedrock_extras(self):
        fake = FakeClient([response("r1", [function_call("c1")], input_tokens=100)])
        provider = MantleProvider(
            model="qwen/qwen3-30b", profile="unused", conversation_mode="stateless",
            cache_mode="implicit", endpoint="openai-compatible",
            base_url="http://strix:1234/v1", client_factory=lambda: fake,
        )
        with mock.patch("llm_providers.mint_mantle_token", side_effect=AssertionError("minted")):
            result = provider.complete(list(START), [CHAT_TOOL])
        call = fake.calls[0]
        self.assertNotIn("prompt_cache_key", call)
        self.assertNotIn("extra_body", call)
        self.assertNotIn("include", call)
        self.assertIs(call["store"], True)
        self.assertFalse(any("prompt_cache_breakpoint" in json.dumps(item) for item in call["input"]))
        self.assertEqual(call["input"][0]["role"], "developer")
        self.assertEqual(result.request_meta["endpoint"], "openai-compatible")
        self.assertEqual(result.request_meta["base_url_host"], "http://strix:1234")
        self.assertIsNone(result.request_meta["prompt_cache_key"])
        self.assertIsNone(result.request_meta["token_age_s"])
        # Usage without input_tokens_details is tolerated: cache fields are 0.
        self.assertEqual(result.usage.cached_tokens, 0)
        self.assertEqual(result.usage.cache_write_tokens, 0)
        self.assertEqual(result.usage.prompt_tokens, 100)

    def test_prompt_cache_key_only_when_asked(self):
        fake = FakeClient([response("r1", [function_call("c1")])])
        provider = self._provider(fake, send_prompt_cache_key=True)
        provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(fake.calls[0]["prompt_cache_key"], "run/cond/seed-1")

    def test_explicit_cache_mode_is_refused_off_bedrock(self):
        with self.assertRaises(ValueError):
            self._provider(FakeClient([]), cache_mode="explicit")
        with self.assertRaises(ValueError):
            self._provider(FakeClient([]), endpoint="bogus")

    def test_reasoning_replay_none_drops_reasoning_items_from_history(self):
        fake = FakeClient([
            response("r1", [reasoning("rs-1"), function_call("c1")]),
            response("r2", [reasoning("rs-2"), function_call("c2")]),
        ])
        provider = self._provider(fake, reasoning_replay="none")
        provider.complete(list(START), [CHAT_TOOL])
        provider.record_tool_output("c1", "obs 1")
        provider.complete(list(START) + [{"role": "user", "content": "Continue."}], [CHAT_TOOL])
        second = fake.calls[1]["input"]
        types = [item.get("type") for item in second]
        self.assertNotIn("reasoning", types)
        self.assertIn("function_call", types)
        self.assertIn("function_call_output", types)
        self.assertEqual(fake.calls[1]["store"], True)
        self.assertNotIn("include", fake.calls[1])
        with self.assertRaises(ValueError):
            MantleProvider(model="m", profile="p", conversation_mode="chained",
                           reasoning_replay="none", client_factory=lambda: fake)

    def test_served_model_check_is_lenient(self):
        from llm_providers import model_ids_match
        self.assertTrue(model_ids_match("qwen/qwen3-30b", "qwen3-30b"))
        self.assertTrue(model_ids_match("qwen3-30b", "qwen/qwen3-30b"))
        self.assertTrue(model_ids_match("Qwen3-30B", "qwen3-30b"))
        self.assertFalse(model_ids_match("qwen/qwen3-30b", "llama-3"))
        self.assertFalse(model_ids_match(None, "x"))
        served = response("r1", [function_call("c1")])
        served.model = "qwen3-30b"
        other = response("r2", [function_call("c2")])
        other.model = "llama-3"
        fake = FakeClient([served, other])
        provider = self._provider(fake)
        first = provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(first.served_model, "qwen3-30b")
        self.assertIs(first.request_meta["served_model_matches"], True)
        provider.record_tool_output("c1", "obs")
        second = provider.complete(list(START) + [{"role": "user", "content": "Continue."}], [CHAT_TOOL])
        self.assertIs(second.request_meta["served_model_matches"], False)

    def test_auth_error_is_not_reminted_off_bedrock(self):
        class Auth(Exception):
            status_code = 401

        class Client:
            def __init__(self):
                self.calls = 0
                outer = self

                class Responses:
                    def create(self, **kwargs):
                        outer.calls += 1
                        raise Auth("bad key")

                self.responses = Responses()

        client = Client()
        provider = self._provider(client)
        with self.assertRaises(Auth):
            provider.complete(list(START), [CHAT_TOOL])
        self.assertEqual(client.calls, 1)

    def test_base_url_host_strips_path_and_credentials(self):
        from llm_providers import base_url_host
        self.assertEqual(base_url_host("http://strix.local:1234/v1"), "http://strix.local:1234")
        self.assertEqual(base_url_host("https://user:pw@host/v1"), "https://host")
        self.assertIsNone(base_url_host(None))


def test_bedrock_endpoint_records_the_bedrock_host_and_refuses_a_base_url():
    from llm_providers import MANTLE_BASE_URL, base_url_host
    fake = FakeClient([response("r1", [function_call("c1")], input_tokens=100)])
    provider = tokens_provider(fake, region="us-east-2")
    result = provider.complete(list(START), [CHAT_TOOL])
    host = result.request_meta["base_url_host"]
    assert host == base_url_host(MANTLE_BASE_URL.format(region="us-east-2"))
    assert "bedrock-mantle.us-east-2" in host and "localhost" not in host
    assert provider.base_url == MANTLE_BASE_URL.format(region="us-east-2")
    with pytest.raises(ValueError):
        tokens_provider(fake, base_url="http://localhost:1234/v1")


def test_missing_input_usage_is_an_infrastructure_failure_in_tokens_mode():
    from llm_providers import ProviderRequestError
    fake = FakeClient([response("r1", [function_call("c1")], input_tokens=0),
                       response("r2", [function_call("c2")], input_tokens=None)])
    provider = tokens_provider(fake)
    with pytest.raises(ProviderRequestError, match="input_tokens"):
        provider.complete(list(START), [CHAT_TOOL])
    with pytest.raises(ProviderRequestError, match="input_tokens"):
        provider.complete(list(START), [CHAT_TOOL])
    # The turn-count mode has no such dependency.
    fake2 = FakeClient([response("r1", [function_call("c1")], input_tokens=0)])
    provider2 = tokens_provider(fake2, compaction_mode="turns")
    assert provider2.complete(list(START), [CHAT_TOOL]).tool_calls


def test_a_usage_free_provider_never_compacts_or_resets():
    """A scripted seat's provider reports no usage: tokens mode must not
    fail on it, neither mode compacts or resets, and the stateless window
    keeps only the last turn."""
    for mode in ("tokens", "turns"):
        turns = 6
        fake = FakeClient([
            response(f"r{i}", [function_call(f"c{i}")], input_tokens=0, output_tokens=0)
            for i in range(turns)
        ])
        provider = tokens_provider(
            fake, compaction_mode=mode, reset_interval=2, usage_free=True,
        )
        messages = list(START)
        sizes = []
        for i in range(turns):
            result = provider.complete(messages, [CHAT_TOOL])
            assert not result.conversation_reset, (mode, i)
            assert result.request_meta["compaction_index"] is None, (mode, i)
            provider.record_tool_output(f"c{i}", f"tick {i}")
            sizes.append(len(fake.calls[-1]["input"]))
        assert len(fake.calls) == turns, mode   # no summary call
        assert len(set(sizes[2:])) == 1, (mode, sizes)


def test_unknown_response_status_is_an_infrastructure_failure():
    from llm_providers import ProviderRequestError
    for status in ("failed", "cancelled", "in_progress", "queued"):
        fake = FakeClient([response("r1", [], status=status, input_tokens=50)])
        with pytest.raises(ProviderRequestError, match=status):
            tokens_provider(fake).complete(list(START), [CHAT_TOOL])
    fake = FakeClient([response("r1", [function_call("c1")], status="completed", input_tokens=50)])
    assert tokens_provider(fake).complete(list(START), [CHAT_TOOL]).tool_calls


def test_model_ids_match_on_the_last_path_segment():
    from llm_providers import model_ids_match
    assert model_ids_match("qwen3-30b", "publisher/repo/qwen3-30b.gguf")
    assert model_ids_match("qwen/qwen3-30b", "lmstudio-community/qwen3-30b-GGUF/qwen3-30b.gguf")
    assert model_ids_match("qwen/qwen3-30b", "qwen3-30b")
    assert model_ids_match("qwen3-30b", "qwen/qwen3-30b")
    assert not model_ids_match("qwen3-30b", "qwen/qwen3-8b")
    assert not model_ids_match("", "qwen3-30b")


def test_summary_output_cap_follows_the_constructor_and_defaults_to_800():
    # Turn 1 bills 5000, turn 2 bills 10500 (crosses the 10000 budget), so
    # turn 3 compacts: the summary call carries the configured cap while the
    # turn calls keep the per-turn cap.
    responses = [
        response("r1", [function_call("call-1")], input_tokens=5000),
        response("r2", [function_call("call-2")], input_tokens=10500),
        response("s1", [], text="Plan: keep gathering."),
        response("r3", [function_call("call-3")], input_tokens=4000),
    ]
    fake = FakeClient(responses)
    provider = tokens_provider(fake, summary_max_output_tokens=2000, max_output_tokens=4096,
                               endpoint="openai-compatible", cache_mode="implicit",
                               base_url="http://strix:1235/v1")
    assert provider.summary_max_output_tokens == 2000
    messages = list(START)
    provider.complete(messages, [CHAT_TOOL])
    provider.record_tool_output("call-1", "tick 3")
    messages.append({"role": "user", "content": "Continue."})
    provider.complete(messages, [CHAT_TOOL])
    provider.record_tool_output("call-2", "tick 9")
    messages.insert(1, {"role": "user", "content": "ACTION HISTORY (recent):\n[t3] agent0:observe->ok"})
    messages.insert(2, {"role": "user", "content": STATE_SNAPSHOT_PREFIX + json.dumps({"tick": 9})})
    r3 = provider.complete(messages, [CHAT_TOOL])
    assert r3.conversation_reset and r3.compaction_summary == "Plan: keep gathering."
    summary_call = _summary_calls(fake)[0]
    assert summary_call["max_output_tokens"] == 2000
    assert all(c["max_output_tokens"] == 4096 for c in _turn_calls(fake))
    # The default is the module constant, and a non-positive cap is refused.
    from llm_providers import SUMMARY_MAX_OUTPUT_TOKENS
    assert tokens_provider(FakeClient([])).summary_max_output_tokens == SUMMARY_MAX_OUTPUT_TOKENS == 800
    with pytest.raises(ValueError):
        tokens_provider(FakeClient([]), summary_max_output_tokens=0)


# -- local endpoint: overflow on a 500 and the inferred output cap --------------


def _local_provider(fake, **overrides):
    """Stateless provider on the openai-compatible endpoint (LM Studio)."""
    kwargs = dict(
        model="qwen3.8-27b",
        profile="unused",
        conversation_mode="stateless",
        cache_mode="implicit",
        prompt_cache_key="run/cond/seed-1",
        client_factory=lambda: fake,
        compaction_mode="turns",
        endpoint="openai-compatible",
        base_url="http://strix:1235/v1",
        max_output_tokens=16,
    )
    kwargs.update(overrides)
    return MantleProvider(**kwargs)


class _LmStudioOverflowError(Exception):
    """LM Studio's rejection of an oversize prompt: an HTTP 500 wrapping the
    engine's 400 (parity probe h, dense model, exact text)."""

    status_code = 500
    code = "unknown"
    body = None

    def __str__(self):
        return LM_STUDIO_OVERFLOW_TEXT


def test_local_overflow_500_fires_the_backstop():
    responses = [
        response("r1", [function_call("call-1")], input_tokens=5000),
        response("s1", [], text="Summary after overflow."),
        response("r2", [function_call("call-2")], input_tokens=3000),
    ]
    fake = _FlakyClient(responses, raise_on_call=1, exc=_LmStudioOverflowError())
    provider = tokens_provider(
        fake, endpoint="openai-compatible", cache_mode="implicit",
        base_url="http://strix:1235/v1",
    )
    messages = list(START)
    provider.complete(messages, [CHAT_TOOL])
    provider.record_tool_output("call-1", "tick 5")
    result = provider.complete(messages, [CHAT_TOOL])
    assert result.conversation_reset
    assert result.request_meta["context_overflow_recovered"] is True
    assert result.request_meta["compaction_index"] == 1
    assert result.compaction_summary == "Summary after overflow."
    assert len(fake.calls) == 4   # turn (500), summary, compaction turn


def test_local_capped_completed_response_is_classified_incomplete_and_retried():
    # LM Studio at cap 16 (parity probe g_output_cap_16): status completed,
    # incomplete_details null, a 16-token reasoning item and no function
    # call. The provider classifies it as incomplete at the cap, leaves the
    # history untouched, and the retry rebuilds a byte-identical input.
    cut = response("r-cut", [reasoning("rs-1", "Let me check")], output_tokens=16)
    ok = response("r-ok", [function_call("call-1")], output_tokens=20)
    fake = FakeClient([cut, ok])
    provider = _local_provider(fake)
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=16)
    assert first.output_status == "incomplete"
    assert first.incomplete_reason == "max_output_tokens"
    assert first.output_cap_inferred is True
    assert first.max_output_tokens == 16
    assert first.tool_calls == []
    assert first.usage.completion_tokens == 16
    assert provider._history == [] and not provider._started
    second = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=32)
    assert second.output_status == "completed"
    assert second.incomplete_reason is None
    assert second.output_cap_inferred is False
    assert fake.calls[1]["input"] == fake.calls[0]["input"]
    assert fake.calls[1]["max_output_tokens"] == 32
    assert [c.function.name for c in second.tool_calls] == ["observe"]
    assert len(provider._history) == 2 and provider._started


def test_local_cap_inference_tolerates_the_one_token_undercount():
    # Sizing run at cap 4096: both capped turns reported output_tokens 4095
    # with a reasoning item alone and status completed.
    cut = response("r-cut", [reasoning("rs-1")], output_tokens=4095)
    provider = _local_provider(FakeClient([cut]))
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=4096)
    assert first.output_status == "incomplete"
    assert first.incomplete_reason == "max_output_tokens"
    assert first.output_cap_inferred is True
    assert provider._history == []


def test_local_response_below_the_cap_stays_completed():
    below = response("r-1", [reasoning("rs-1")], output_tokens=14)
    provider = _local_provider(FakeClient([below]))
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=16)
    assert first.output_status == "completed"
    assert first.incomplete_reason is None
    assert first.output_cap_inferred is False
    assert provider._started


def test_local_capped_response_with_a_function_call_stays_completed():
    # The cap was used but the tool call came out: a usable turn.
    full = response("r-1", [reasoning("rs-1"), function_call("call-1")], output_tokens=16)
    provider = _local_provider(FakeClient([full]))
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=16)
    assert first.output_status == "completed"
    assert first.output_cap_inferred is False
    assert [c.function.name for c in first.tool_calls] == ["observe"]
    assert provider._started


def test_local_server_reported_incomplete_is_not_marked_inferred():
    cut = response(
        "r-cut", [], status="incomplete", reason="max_output_tokens", output_tokens=16
    )
    provider = _local_provider(FakeClient([cut]))
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=16)
    assert first.output_status == "incomplete"
    assert first.incomplete_reason == "max_output_tokens"
    assert first.output_cap_inferred is False


def test_bedrock_endpoint_never_infers_the_cap():
    # Bedrock reports status incomplete at the cap itself; a completed
    # response there is committed as written even when output_tokens equals
    # max_output_tokens and no tool was called.
    cut = response("r-cut", [reasoning("rs-1")], output_tokens=16)
    provider = stateless_provider(FakeClient([cut]), max_output_tokens=16)
    first = provider.complete(list(START), [CHAT_TOOL], max_output_tokens=16)
    assert first.output_status == "completed"
    assert first.incomplete_reason is None
    assert first.output_cap_inferred is False
    assert provider._started and len(provider._history) == 2


# --------------------------------------------------------------------------- #
# ConverseProvider (native bedrock-runtime Converse open-model instrument)
# --------------------------------------------------------------------------- #
from fake_responses_client import (
    ConverseScriptedPolicy,
    FakeConverseClient,
    converse_reasoning_block,
    converse_redacted_reasoning_block,
    converse_text_block,
    converse_tool_use_block,
    converse_turn,
)

MOVE_TOOL = {
    "type": "function",
    "function": {
        "name": "move_to",
        "description": "Move an agent." + "x" * 4000,
        "parameters": {
            "type": "object",
            "properties": {
                "agent_id": {"type": "integer"},
                "target_zone": {"type": "integer"},
            },
            "required": ["agent_id"],
        },
    },
}

CONVERSE_SYS = {"role": "system", "content": "You control the Thaw outpost."}
CONVERSE_USER = {"role": "user", "content": "The episode has started. Observe first."}
CONVERSE_START = (CONVERSE_SYS, CONVERSE_USER)


def converse_provider(fake, **overrides):
    kwargs = dict(
        model="nvidia.nemotron-super-3-120b",
        profile="unused",
        region="us-east-2",
        effort="high",
        max_output_tokens=4096,
        client_factory=lambda: fake,
    )
    kwargs.update(overrides)
    return ConverseProvider(**kwargs)


def test_converse_tools_maps_to_toolspec_and_caps_description():
    converted = converse_tools([CHAT_TOOL, MOVE_TOOL])
    assert converted[0]["toolSpec"]["name"] == "observe"
    assert converted[0]["toolSpec"]["inputSchema"]["json"]["required"] == ["agent_id"]
    # description is capped at 1024 chars
    assert len(converted[1]["toolSpec"]["description"]) == 1024
    # unknown tool schema is rejected
    with pytest.raises(ValueError):
        converse_tools([{"type": "not_a_function"}])


def test_converse_strips_reasoning_from_resent_history():
    entries = [
        converse_turn(
            [converse_reasoning_block(f"think {i}"),
             converse_tool_use_block(f"t{i}", "observe", {"agent_id": i})],
            stop_reason="tool_use", input_tokens=500 + i,
        )
        for i in range(3)
    ]
    # reject_reasoning_in_input=True: the fake raises exactly as the real API
    # does if any resent message carries reasoningContent, so three clean turns
    # prove the strip.
    fake = FakeConverseClient(
        ConverseScriptedPolicy(entries), served_model="nvidia.nemotron-super-3-120b"
    )
    provider = converse_provider(fake)
    r0 = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert r0.tool_calls[0].function.name == "observe"
    assert r0.reasoning == "think 0"
    assert r0.output_status == "completed"
    provider.record_tool_output("t0", '{"obs":"idle"}')
    r1 = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert r1.tool_calls[0].function.name == "observe"
    provider.record_tool_output("t1", '{"obs":"idle"}')
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    # No exception raised anywhere: every resent message was reasoning-free.
    for call in fake.calls:
        for message in call["messages"]:
            for block in message["content"]:
                assert "reasoningContent" not in block
    # The committed history holds assistant toolUse blocks but no reasoning.
    for message in provider._history:
        for block in message["content"]:
            assert "reasoningContent" not in block


def test_converse_max_tokens_without_tool_is_output_cap_incomplete():
    capped = converse_turn(
        [converse_reasoning_block("thinking but capped")],
        stop_reason="max_tokens", input_tokens=700, output_tokens=2048,
    )
    fake = FakeConverseClient(
        ConverseScriptedPolicy([capped], repeat_last=True),
        served_model="nvidia.nemotron-super-3-120b",
    )
    provider = converse_provider(fake, max_output_tokens=2048)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL], max_output_tokens=2048)
    assert result.output_status == "incomplete"
    assert result.incomplete_reason == "max_output_tokens"
    assert result.tool_calls == []
    # An explicit cap is served-reported, not inferred.
    assert result.output_cap_inferred is False
    assert result.max_output_tokens == 2048
    # The empty turn is not committed and no tool output is consumed.
    assert provider._started is False


def test_converse_max_tokens_with_tool_use_still_commits():
    # A tool call that also happened to hit the cap is a valid turn.
    capped_call = converse_turn(
        [converse_reasoning_block("t"),
         converse_tool_use_block("t0", "observe", {"agent_id": 0})],
        stop_reason="max_tokens", input_tokens=500,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([capped_call], repeat_last=True))
    provider = converse_provider(fake)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.output_status == "completed"
    assert result.tool_calls[0].function.name == "observe"
    assert provider._started is True


def test_converse_empty_reasoning_only_turn_is_nudged_to_a_tool_call():
    # A heavy reasoner can end its turn (end_turn) with only reasoningContent,
    # which is empty once stripped. Instead of failing the episode, the provider
    # nudges once and adopts the tool call the nudge produces.
    reasoning_only = converse_turn(
        [converse_reasoning_block("thinking, no action")],
        stop_reason="end_turn", input_tokens=600, output_tokens=300,
    )
    after_nudge = converse_turn(
        [converse_reasoning_block("ok"),
         converse_tool_use_block("t0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=650, output_tokens=40,
    )
    fake = FakeConverseClient(
        ConverseScriptedPolicy([reasoning_only, after_nudge]),
        served_model="nvidia.nemotron-super-3-120b",
    )
    provider = converse_provider(fake)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.output_status == "completed"
    assert [c.function.name for c in result.tool_calls] == ["observe"]
    assert provider._started is True
    # Two converse calls in the one complete(): the empty turn and the nudge.
    assert len(fake.calls) == 2
    nudge_texts = [
        b.get("text", "")
        for m in fake.calls[1]["messages"] if m["role"] == "user"
        for b in m["content"] if "text" in b
    ]
    assert any("exactly one tool call" in t for t in nudge_texts)
    # Only the adopted assistant turn is committed; the nudge user message is
    # transient and reasoning is stripped from history.
    assert len(provider._history) == 2
    for message in provider._history:
        for block in message["content"]:
            assert "reasoningContent" not in block


def test_converse_empty_turn_that_stays_empty_after_the_nudge_fails():
    # If the nudge also comes back empty, the turn is an output-cap failure and
    # nothing is committed.
    empty = converse_turn(
        [converse_reasoning_block("still no action")],
        stop_reason="end_turn", input_tokens=600, output_tokens=300,
    )
    fake = FakeConverseClient(
        ConverseScriptedPolicy([empty], repeat_last=True),
        served_model="nvidia.nemotron-super-3-120b",
    )
    provider = converse_provider(fake)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.output_status == "incomplete"
    assert result.incomplete_reason == "empty_output"
    assert result.tool_calls == []
    assert provider._started is False


def test_converse_usage_accounting_from_the_usage_block():
    entry = converse_turn(
        [converse_tool_use_block("t0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=1234, output_tokens=56,
        cache_read=0, cache_write=0,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([entry]))
    provider = converse_provider(fake)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.usage.prompt_tokens == 1234
    assert result.usage.completion_tokens == 56
    assert result.usage.cached_tokens == 0
    assert result.usage.cache_write_tokens == 0


def test_converse_usage_cache_counts_when_cache_point_enabled():
    entry = converse_turn(
        [converse_tool_use_block("t0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=1000, output_tokens=20,
        cache_read=800, cache_write=100,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([entry]))
    provider = converse_provider(fake, cache_point=True)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    # With a cachePoint the cache counts are folded into the billed prompt so
    # the cost model's uncached = prompt - cached - written = the raw input.
    assert result.usage.prompt_tokens == 1000 + 800 + 100
    assert result.usage.cached_tokens == 800
    assert result.usage.cache_write_tokens == 100


def test_converse_served_model_tolerance():
    entry = converse_turn([converse_tool_use_block("t0", "observe", {"agent_id": 0})])
    # A publisher-prefixed served id still matches the requested bare model id.
    fake = FakeConverseClient(
        ConverseScriptedPolicy([entry], repeat_last=True),
        served_model="bedrock/nvidia.nemotron-super-3-120b",
    )
    provider = converse_provider(fake)
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.request_meta["served_model_matches"] is True
    assert result.served_model == "bedrock/nvidia.nemotron-super-3-120b"
    # A None served id (Bedrock echoes none) is tolerated as no-check.
    fake2 = FakeConverseClient(ConverseScriptedPolicy([entry], repeat_last=True))
    provider2 = converse_provider(fake2)
    result2 = provider2.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result2.served_model is None
    assert result2.request_meta["served_model_matches"] is None
    # A different served id is flagged (but not raised by the provider).
    fake3 = FakeConverseClient(
        ConverseScriptedPolicy([entry], repeat_last=True), served_model="some.other-model"
    )
    provider3 = converse_provider(fake3)
    result3 = provider3.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result3.request_meta["served_model_matches"] is False


def test_converse_token_budget_compaction():
    big = converse_turn(
        [converse_reasoning_block("t0"),
         converse_tool_use_block("c0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=20000,
    )
    small = converse_turn(
        [converse_reasoning_block("t1"),
         converse_tool_use_block("c1", "observe", {"agent_id": 1})],
        stop_reason="tool_use", input_tokens=500,
    )
    fake = FakeConverseClient(
        ConverseScriptedPolicy([big, small], repeat_last=True),
        served_model="nvidia.nemotron-super-3-120b",
    )
    provider = converse_provider(
        fake, context_budget_tokens=9000, summary_max_output_tokens=800
    )
    snapshot = {"role": "user", "content": STATE_SNAPSHOT_PREFIX + '{"tick": 42}'}
    first = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert first.request_meta.get("compaction_index") is None
    provider.record_tool_output("c0", '{"obs":"x"}')
    second = provider.complete(
        [CONVERSE_SYS, CONVERSE_USER, snapshot], [CHAT_TOOL]
    )
    assert second.request_meta["compaction_index"] == 1
    assert second.conversation_reset is True
    assert second.compaction_summary  # the model-written summary text
    # A text-only summary call (no toolConfig) was made.
    assert any("toolConfig" not in call for call in fake.calls)
    # The compaction message replaced the history and embeds the snapshot tick.
    assert "tick 42" in provider._history[0]["content"][0]["text"]
    assert COMPACTION_PREAMBLE.split("{")[0] in provider._history[0]["content"][0]["text"]


def test_converse_summary_call_forces_text_effort_and_no_tools():
    big = converse_turn(
        [converse_tool_use_block("c0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=20000,
    )
    small = converse_turn(
        [converse_tool_use_block("c1", "observe", {"agent_id": 1})],
        stop_reason="tool_use", input_tokens=500,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([big, small], repeat_last=True))
    provider = converse_provider(fake, context_budget_tokens=9000, effort="high")
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("c0", "{}")
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    summary_calls = [c for c in fake.calls if "toolConfig" not in c]
    assert summary_calls, "a text summary call should have been made"
    for call in summary_calls:
        # forced to the text-only effort even though the turn effort is high
        assert call["additionalModelRequestFields"]["reasoning_effort"] == "low"


def test_converse_effort_field_mapping_and_endpoint_metadata():
    entry = converse_turn([converse_tool_use_block("t0", "observe", {"agent_id": 0})])
    fake = FakeConverseClient(ConverseScriptedPolicy([entry]))
    provider = converse_provider(fake, effort="high")
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.request_meta["endpoint"] == "converse"
    assert result.request_meta["effort_semantics"] == CONVERSE_EFFORT_SEMANTICS
    assert result.request_meta["base_url_host"].startswith("https://bedrock-runtime.")
    sent = fake.calls[0]
    assert sent["additionalModelRequestFields"]["reasoning_effort"] == "high"
    assert sent["toolConfig"]["toolChoice"] == {"auto": {}}
    # effort none maps onto the text-only low setting for Nemotron.
    fake2 = FakeConverseClient(ConverseScriptedPolicy([entry]))
    provider2 = converse_provider(fake2, effort="none")
    provider2.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert fake2.calls[0]["additionalModelRequestFields"]["reasoning_effort"] == "low"


def test_converse_omits_toolconfig_when_no_tools():
    # Bedrock Converse rejects a toolConfig whose tools list is empty (min
    # length 1), so a tool-free text call (a plain text request) must omit
    # toolConfig entirely. A tool-using call still carries it (see the effort
    # test above, which asserts toolConfig.toolChoice).
    entry = converse_turn(
        [converse_text_block("a plain answer")],
        stop_reason="end_turn", input_tokens=100, output_tokens=5,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([entry]))
    provider = converse_provider(fake)
    provider.complete(list(CONVERSE_START), [])
    assert "toolConfig" not in fake.calls[0]


def test_converse_rejects_bad_budget_and_summary_cap():
    with pytest.raises(ValueError):
        ConverseProvider(model="m", profile="p", context_budget_tokens=1)
    with pytest.raises(ValueError):
        ConverseProvider(model="m", profile="p", summary_max_output_tokens=0)
    with pytest.raises(ValueError):
        ConverseProvider(model="m", profile="p", compaction_mode="turns")


# --------------------------------------------------------------------------- #
# harness_fixes_2026_09_10: the Converse compaction summary request
# --------------------------------------------------------------------------- #

def test_converse_summary_request_is_well_formed_and_its_text_is_used():
    """Defect 1: every archived Nemotron compaction summary failed with
    "The toolConfig field must be defined when using toolUse and toolResult
    content blocks". The fake now raises exactly that when a request carries
    tool blocks without toolConfig, so this test fails on the old request."""
    from fake_responses_client import SUMMARY_ANSWER
    from llm_providers import SUMMARY_REQUEST

    big = converse_turn(
        [converse_reasoning_block("t0"),
         converse_tool_use_block("c0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=20000,
    )
    small = converse_turn(
        [converse_tool_use_block("c1", "observe", {"agent_id": 1})],
        stop_reason="tool_use", input_tokens=500,
    )
    fake = FakeConverseClient(
        ConverseScriptedPolicy([big, small], repeat_last=True),
        served_model="nvidia.nemotron-super-3-120b",
    )
    assert fake.reject_tool_blocks_without_tool_config is True
    provider = converse_provider(fake, context_budget_tokens=9000)
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("c0", '{"tick":7,"obs":"idle"}')
    second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])

    summary_calls = [c for c in fake.calls if "toolConfig" not in c]
    assert len(summary_calls) == 1
    call = summary_calls[0]
    messages = call["messages"]
    # No tool blocks anywhere in a request that carries no toolConfig.
    for message in messages:
        for block in message["content"]:
            assert "toolUse" not in block and "toolResult" not in block
            assert "text" in block
    # Roles alternate and the request ends with the summary prompt.
    assert [m["role"] for m in messages] == ["user", "assistant", "user"]
    assert messages[-1]["content"][-1]["text"] == SUMMARY_REQUEST
    # The tool traffic is still in the request, as text.
    flat = "\n".join(b["text"] for m in messages for b in m["content"])
    assert '[tool call observe: {"agent_id":0}]' in flat
    assert "[tool result]" in flat and '"obs":"idle"' in flat
    # Text-only effort, summary cap, no toolConfig key at all.
    assert call["additionalModelRequestFields"]["reasoning_effort"] == "low"
    assert call["inferenceConfig"]["maxTokens"] == provider.summary_max_output_tokens
    # The model's summary text is used, not the fallback.
    assert second.compaction_summary == SUMMARY_ANSWER
    assert second.request_meta["summary_status"] == "completed"
    assert "summary_error" not in second.request_meta
    assert SUMMARY_ANSWER in provider._history[0]["content"][0]["text"]
    assert SUMMARY_FALLBACK not in provider._history[0]["content"][0]["text"]
    # The turn call that followed the summary carries toolConfig as before.
    assert "toolConfig" in fake.calls[-1]


def test_converse_summary_failure_is_logged_at_warning_and_falls_back(caplog):
    import logging

    class _SummaryRejectingClient(FakeConverseClient):
        def converse(self, **kwargs):
            if "toolConfig" not in kwargs:
                raise ValueError(
                    "An error occurred (ValidationException) when calling the "
                    "Converse operation: injected summary rejection"
                )
            return super().converse(**kwargs)

    big = converse_turn(
        [converse_tool_use_block("c0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=20000,
    )
    small = converse_turn(
        [converse_tool_use_block("c1", "observe", {"agent_id": 1})],
        stop_reason="tool_use", input_tokens=500,
    )
    fake = _SummaryRejectingClient(ConverseScriptedPolicy([big, small], repeat_last=True))
    provider = converse_provider(fake, context_budget_tokens=9000)
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("c0", "{}")
    with caplog.at_level(logging.WARNING, logger="llm_providers"):
        second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert second.compaction_summary == SUMMARY_FALLBACK
    assert second.request_meta["summary_status"] == "error"
    assert "injected summary rejection" in second.request_meta["summary_error"]
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert warnings and "injected summary rejection" in warnings[-1].getMessage()
    assert SUMMARY_FALLBACK in warnings[-1].getMessage()


# --------------------------------------------------------------------------- #
# harness_fixes_2026_09_10 item 7: garbled toolUse blocks in replayed history
# --------------------------------------------------------------------------- #

GARBLED_NAME = 'move_to_426s://obs-point/placeholder" ... </think' + "x" * 180


def test_converse_garbled_tool_use_is_replayed_sanitized_and_the_error_reaches_the_model():
    from llm_providers import INVALID_TOOL_NAME_PLACEHOLDER

    garbled = converse_turn(
        [converse_tool_use_block("t0", GARBLED_NAME, {"agent_id": 0})],
        stop_reason="tool_use", input_tokens=500,
    )
    bad_id_and_input = converse_turn(
        [{"toolUse": {"toolUseId": "call id!/1", "name": "observe", "input": "[not an object]"}}],
        stop_reason="tool_use", input_tokens=520,
    )
    normal = converse_turn(
        [converse_tool_use_block("t2", "observe", {"agent_id": 1})],
        stop_reason="tool_use", input_tokens=540,
    )
    fake = FakeConverseClient(ConverseScriptedPolicy([garbled, bad_id_and_input, normal], repeat_last=True))
    assert fake.reject_invalid_tool_use is True
    provider = converse_provider(fake)

    first = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    # The agent loop still sees the original name (and rejects it there).
    assert first.tool_calls[0].function.name == GARBLED_NAME
    assert first.tool_calls[0].id == "t0"
    error = f"Error: tool {GARBLED_NAME!r} is not available in this episode."
    provider.record_tool_output("t0", error)

    # Before the fix this second request raised the ValidationException.
    second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert second.tool_calls[0].function.name == "observe"
    assert second.tool_calls[0].id == "call id!/1"
    provider.record_tool_output("call id!/1", "Tool error: input must be an object")
    third = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert third.tool_calls[0].function.name == "observe"

    replayed = fake.calls[-1]["messages"]
    uses = [b["toolUse"] for m in replayed for b in m["content"] if "toolUse" in b]
    results = [b["toolResult"] for m in replayed for b in m["content"] if "toolResult" in b]
    assert [u["name"] for u in uses] == [INVALID_TOOL_NAME_PLACEHOLDER, "observe"]
    assert [u["toolUseId"] for u in uses] == ["t0", "call_id__1"]
    assert uses[1]["input"] == {}
    assert [r["toolUseId"] for r in results] == ["t0", "call_id__1"]
    # The paired toolResult carries what was sent plus the harness error.
    first_result = results[0]["content"][0]["text"]
    assert GARBLED_NAME[:200] in first_result and error in first_result
    assert "malformed" in first_result
    second_result = results[1]["content"][0]["text"]
    assert "[not an object]" in second_result and "Tool error: input must be an object" in second_result
    # History and every replayed message satisfy the constraint (the fake
    # would have raised otherwise); the summary path renders the same history.
    provider._compact_next = True
    provider.record_tool_output("t2", "{}")
    fourth = provider.complete(
        [CONVERSE_SYS, CONVERSE_USER, {"role": "user", "content": STATE_SNAPSHOT_PREFIX + '{"tick": 9}'}],
        [CHAT_TOOL],
    )
    assert fourth.request_meta["summary_status"] == "completed"


# --------------------------------------------------------------------------- #
# ConverseProvider: the 2026-09 roster (GPT-6, Claude Opus 5.5)
# --------------------------------------------------------------------------- #
def _roster_turn(**usage):
    return converse_turn(
        [converse_tool_use_block("t0", "observe", {"agent_id": 0})],
        stop_reason="tool_use", **usage,
    )


def test_converse_usage_reads_the_service_and_legacy_cache_key_names():
    from llm_providers import _parse_converse_usage

    for read_key, write_key in (
        ("cacheReadInputTokens", "cacheWriteInputTokens"),
        ("cacheReadInputTokenCount", "cacheWriteInputTokenCount"),
    ):
        usage = _parse_converse_usage(
            {"inputTokens": 83, "outputTokens": 45, read_key: 11485, write_key: 7},
            count_cache_in_prompt=True,
        )
        assert usage.prompt_tokens == 83 + 11485 + 7
        assert usage.cached_tokens == 11485
        assert usage.cache_write_tokens == 7


def test_converse_gpt6_effort_no_temperature_and_implicit_cache():
    fake = FakeConverseClient(ConverseScriptedPolicy(
        [_roster_turn(input_tokens=2, output_tokens=17, cache_read=0, cache_write=7248),
         _roster_turn(input_tokens=2, output_tokens=17, cache_read=7248, cache_write=0)],
    ))
    provider = converse_provider(
        fake, model="global.openai.gpt-6-luna", effort="low", cache_point=True,
    )
    first = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t0", "ok")
    second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    call = fake.calls[0]
    assert call["additionalModelRequestFields"] == {"reasoning": {"effort": "low"}}
    assert "temperature" not in call["inferenceConfig"]
    # GPT-6 refuses a cachePoint (AccessDeniedException): none is sent even
    # with cache_point on, and the cache counts still reach the usage.
    for sent in fake.calls:
        assert "cachePoint" not in json.dumps(sent)
    assert first.usage.prompt_tokens == 2 + 7248
    assert first.usage.cache_write_tokens == 7248
    assert second.usage.cached_tokens == 7248
    assert first.request_meta["cache_mode"] == "implicit"


def test_converse_gpt6_counts_cache_without_the_flag():
    fake = FakeConverseClient(ConverseScriptedPolicy(
        [_roster_turn(input_tokens=2, output_tokens=17, cache_read=7248)]
    ))
    provider = converse_provider(fake, model="global.openai.gpt-6-sol", effort="none")
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert result.usage.prompt_tokens == 7250
    assert result.usage.cached_tokens == 7248
    # "none" is sent as the lowest effort the model takes.
    assert fake.calls[0]["additionalModelRequestFields"] == {"reasoning": {"effort": "low"}}


# GPT-6 returns its reasoning as an encrypted redactedContent block and
# accepts it back in the history (probed 2026-09-25, docs/reboot/gpt6_debug.md).
def _gpt6_turn(i, *, input_tokens=500, extra=()):
    return converse_turn(
        [converse_redacted_reasoning_block(b"rsn_\x00\xff" + bytes([i])),
         *extra,
         converse_tool_use_block(f"t{i}", "observe", {"agent_id": i})],
        stop_reason="tool_use", input_tokens=input_tokens,
    )


def test_converse_gpt6_replays_its_encrypted_reasoning():
    fake = FakeConverseClient(
        ConverseScriptedPolicy([_gpt6_turn(i) for i in range(3)]),
        allow_redacted_reasoning=True,
    )
    provider = converse_provider(
        fake, model="global.openai.gpt-6-luna", effort="low",
        reasoning_replay="by_id", dump_input=True,
    )
    first = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert first.tool_calls[0].function.name == "observe"
    assert first.request_meta["reasoning_replay"] == "redacted"
    provider.record_tool_output("t0", "ok")
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t1", "ok")
    third = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    # The third request replays both earlier assistant turns with their
    # reasoning block first, byte for byte, then the toolUse.
    assistants = [m for m in fake.calls[2]["messages"] if m["role"] == "assistant"]
    assert [m["content"] for m in assistants] == [
        [{"reasoningContent": {"redactedContent": b"rsn_\x00\xff\x00"}},
         {"toolUse": {"toolUseId": "t0", "name": "observe", "input": {"agent_id": 0}}}],
        [{"reasoningContent": {"redactedContent": b"rsn_\x00\xff\x01"}},
         {"toolUse": {"toolUseId": "t1", "name": "observe", "input": {"agent_id": 1}}}],
    ]
    # The input hash and the dump stay JSON: the bytes enter as a digest.
    assert len(third.request_meta["input_sha256"]) == 64
    dumped = json.dumps(third.request_meta["input_dump"])
    assert "<bytes 7 sha256:" in dumped
    # The visible outputs carry no reasoning text (it is encrypted).
    assert third.reasoning == ""


def test_converse_gpt6_replay_none_keeps_the_old_stripped_history():
    fake = FakeConverseClient(ConverseScriptedPolicy([_gpt6_turn(i) for i in range(2)]))
    provider = converse_provider(
        fake, model="global.openai.gpt-6-luna", effort="low", reasoning_replay="none",
    )
    first = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t0", "ok")
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    # The fake refuses every reasoning block: two clean calls prove the strip.
    assert "reasoningContent" not in json.dumps(fake.calls[1]["messages"], default=str)
    assert first.request_meta["reasoning_replay"] is None


def test_converse_default_and_other_models_never_replay_reasoning():
    # The constructor default is no replay, and a model without the profile
    # flag strips reasoning even when replay is asked for.
    for model, replay in (
        ("global.openai.gpt-6-sol", "none"),
        ("nvidia.nemotron-super-3-120b", "by_id"),
        ("global.anthropic.claude-opus-5-5", "by_id"),
    ):
        fake = FakeConverseClient(ConverseScriptedPolicy(
            [_gpt6_turn(0), _gpt6_turn(1)]
        ))
        provider = converse_provider(fake, model=model, reasoning_replay=replay)
        provider.complete(list(CONVERSE_START), [CHAT_TOOL])
        provider.record_tool_output("t0", "ok")
        second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
        assert second.request_meta["reasoning_replay"] is None
    fake = FakeConverseClient(ConverseScriptedPolicy([_gpt6_turn(0)]))
    provider = ConverseProvider(
        model="global.openai.gpt-6-luna", profile="unused", client_factory=lambda: fake
    )
    assert provider.complete(list(CONVERSE_START), [CHAT_TOOL]).request_meta[
        "reasoning_replay"
    ] is None


def test_converse_gpt6_plain_reasoning_text_is_not_replayed():
    turn = _gpt6_turn(0, extra=(converse_reasoning_block("visible"),))
    fake = FakeConverseClient(
        ConverseScriptedPolicy([turn, _gpt6_turn(1)]), allow_redacted_reasoning=True
    )
    provider = converse_provider(
        fake, model="global.openai.gpt-6-luna", reasoning_replay="by_id"
    )
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t0", "ok")
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    replayed = fake.calls[1]["messages"][1]["content"]
    assert replayed[0] == {"reasoningContent": {"redactedContent": b"rsn_\x00\xff\x00"}}
    assert "reasoningText" not in json.dumps(replayed, default=str)


def test_converse_gpt6_summary_drops_the_replayed_reasoning():
    fake = FakeConverseClient(
        ConverseScriptedPolicy(
            [_gpt6_turn(0, input_tokens=20000), _gpt6_turn(1)], repeat_last=True
        ),
        allow_redacted_reasoning=True,
    )
    provider = converse_provider(
        fake, model="global.openai.gpt-6-luna", reasoning_replay="by_id",
        context_budget_tokens=9000,
    )
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t0", "ok")
    second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert second.request_meta["compaction_index"] == 1
    summary_calls = [c for c in fake.calls if "toolConfig" not in c]
    assert len(summary_calls) == 1
    assert "reasoningContent" not in json.dumps(summary_calls[0]["messages"], default=str)
    # After the compaction the history restarts from the compaction message
    # and keeps the new turn's reasoning block.
    assert provider._history[1]["content"][0] == {
        "reasoningContent": {"redactedContent": b"rsn_\x00\xff\x01"}
    }


def test_converse_gpt6_sends_whole_tool_descriptions():
    fake = FakeConverseClient(ConverseScriptedPolicy([_roster_turn()], repeat_last=True))
    converse_provider(fake, model="global.openai.gpt-6-luna").complete(
        list(CONVERSE_START), [MOVE_TOOL]
    )
    sent = fake.calls[-1]["toolConfig"]["tools"][0]["toolSpec"]["description"]
    assert sent == MOVE_TOOL["function"]["description"]
    # Every other model keeps the historical 1024-character cut.
    for model in ("nvidia.nemotron-super-3-120b", "global.anthropic.claude-opus-5-5"):
        converse_provider(fake, model=model).complete(list(CONVERSE_START), [MOVE_TOOL])
        assert len(fake.calls[-1]["toolConfig"]["tools"][0]["toolSpec"]["description"]) == 1024


def test_converse_opus55_output_config_effort_and_cache_points():
    fake = FakeConverseClient(ConverseScriptedPolicy(
        [_roster_turn(input_tokens=83, output_tokens=45, cache_write=11485),
         _roster_turn(input_tokens=90, output_tokens=45, cache_read=11485)],
    ))
    provider = converse_provider(
        fake, model="global.anthropic.claude-opus-5-5", effort="low",
        cache_point=True,
    )
    provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    provider.record_tool_output("t0", "ok")
    second = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    first_call, second_call = fake.calls[0], fake.calls[1]
    assert first_call["additionalModelRequestFields"] == {"output_config": {"effort": "low"}}
    assert "temperature" not in first_call["inferenceConfig"]
    assert first_call["toolConfig"]["toolChoice"] == {"auto": {}}
    # One breakpoint after the system prompt, one closing the last message.
    assert first_call["system"][-1] == {"cachePoint": {"type": "default"}}
    assert second_call["messages"][-1]["content"][-1] == {"cachePoint": {"type": "default"}}
    # Only the sent copy carries them: the replayed history does not.
    for message in second_call["messages"][:-1]:
        assert "cachePoint" not in json.dumps(message)
    for message in provider._history:
        assert "cachePoint" not in json.dumps(message)
    assert second.usage.prompt_tokens == 90 + 11485
    assert second.usage.cached_tokens == 11485
    assert second.request_meta["cache_mode"] == "explicit"


def test_converse_opus55_refuses_forced_tool_choice():
    fake = FakeConverseClient(ConverseScriptedPolicy([_roster_turn()]))
    with pytest.raises(ValueError, match="toolChoice any"):
        converse_provider(
            fake, model="global.anthropic.claude-opus-5-5", tool_choice="required"
        )


def test_converse_legacy_models_keep_their_request_shape():
    # Nemotron keeps reasoning_effort and temperature; the Opus 5 paper
    # readers keep neither; neither sends a cachePoint without the flag.
    fake = FakeConverseClient(ConverseScriptedPolicy([_roster_turn()], repeat_last=True))
    converse_provider(fake).complete(list(CONVERSE_START), [CHAT_TOOL])
    call = fake.calls[-1]
    assert call["additionalModelRequestFields"] == {"reasoning_effort": "high"}
    assert "temperature" in call["inferenceConfig"]
    assert "cachePoint" not in json.dumps(call)
    converse_provider(fake, model="us.anthropic.claude-opus-5").complete(
        list(CONVERSE_START), [CHAT_TOOL]
    )
    call = fake.calls[-1]
    assert "additionalModelRequestFields" not in call
    assert "temperature" not in call["inferenceConfig"]
    assert "cachePoint" not in json.dumps(call)


class ReadTimeoutError(Exception):
    """Stands in for botocore.exceptions.ReadTimeoutError (matched by name)."""


class InternalServerException(Exception):
    """Stands in for the Bedrock 5xx client error class (matched by name)."""


class _FlakyConverseClient:
    def __init__(self, failures, response):
        self.failures = list(failures)
        self.response = response
        self.calls = 0

    def converse(self, **kwargs):
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        return self.response


@pytest.mark.parametrize("error", [
    ReadTimeoutError("Read timeout on endpoint URL"),
    InternalServerException("The system encountered an unexpected error"),
    TimeoutError("timed out"),
])
def test_converse_retries_transient_faults(monkeypatch, error):
    import llm_providers

    monkeypatch.setattr(llm_providers.time, "sleep", lambda s: None)
    turn = _roster_turn(input_tokens=5, output_tokens=3)
    response = {"output": {"message": {"role": "assistant", "content": turn["content"]}},
                "stopReason": "tool_use", "usage": turn["usage"]}
    flaky = _FlakyConverseClient([error, error], response)
    provider = converse_provider(
        flaky, model="global.openai.gpt-6-luna", request_retries=2,
    )
    result = provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert flaky.calls == 3
    assert result.request_meta["converse_retries"] == 2
    assert result.request_meta["converse_retry_errors"] == [type(error).__name__] * 2
    # Past the retry budget the fault still surfaces as a ProviderRequestError.
    flaky = _FlakyConverseClient([error, error, error], response)
    provider = converse_provider(
        flaky, model="global.openai.gpt-6-luna", request_retries=2,
    )
    with pytest.raises(llm_providers.ProviderRequestError):
        provider.complete(list(CONVERSE_START), [CHAT_TOOL])


def test_converse_does_not_retry_a_validation_error(monkeypatch):
    import llm_providers

    class ValidationException(Exception):
        pass

    turn = _roster_turn()
    response = {"output": {"message": {"role": "assistant", "content": turn["content"]}},
                "stopReason": "tool_use", "usage": turn["usage"]}
    flaky = _FlakyConverseClient([ValidationException("bad field")], response)
    provider = converse_provider(flaky, model="global.openai.gpt-6-luna", request_retries=2)
    with pytest.raises(llm_providers.ProviderRequestError):
        provider.complete(list(CONVERSE_START), [CHAT_TOOL])
    assert flaky.calls == 1


def test_mantle_send_waits_out_rate_limit(monkeypatch):
    import llm_providers

    class RateLimited(Exception):
        status_code = 429

    calls = []

    class Responses:
        @staticmethod
        def create(**kwargs):
            calls.append(kwargs)
            if len(calls) < 3:
                raise RateLimited("rate_limit_exceeded")
            return "response"

    class Client:
        responses = Responses

    monkeypatch.setattr(llm_providers.time, "sleep", lambda seconds: None)
    provider = llm_providers.MantleProvider.__new__(llm_providers.MantleProvider)
    provider._client = lambda: (Client, False)
    provider._token_age = lambda: 0
    provider.endpoint = "mantle"
    meta = {}
    assert provider._send({}, meta) == "response"
    assert meta["rate_limit_retries"] == 2
    assert len(calls) == 3
