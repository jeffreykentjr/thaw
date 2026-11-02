"""Tests for the offline Responses-shaped fake client and its cache model."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fake_responses_client import (
    FakeResponsesClient,
    PrefixCache,
    RoundRobinPolicy,
    ScriptedPolicy,
    function_call_item,
    reasoning_item,
)
from llm_providers import MantleProvider

TOOL = {
    "type": "function",
    "function": {
        "name": "observe",
        "description": "Observe one agent. " * 40,
        "parameters": {
            "type": "object",
            "properties": {"agent_id": {"type": "integer"}},
            "required": ["agent_id"],
        },
    },
}
SYSTEM = "S" * 6000
START = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": "start"},
]


def scripted(n):
    return ScriptedPolicy(
        [{"output": [reasoning_item(f"rs-{i}", "t"), function_call_item(f"call-{i}", "observe", {"agent_id": 0})]} for i in range(n)]
    )


class PrefixCacheTest(unittest.TestCase):
    def test_identical_request_is_fully_cached_second_time(self):
        cache = PrefixCache()
        static = "x" * 8000
        items = [{"a": 1}, {"b": 2}]
        total, cached, write = cache.account("k", static, items)
        self.assertEqual(cached, 0)
        self.assertEqual(write, total)
        total2, cached2, write2 = cache.account("k", static, items)
        self.assertEqual(total2, total)
        self.assertEqual(cached2, total)
        self.assertEqual(write2, 0)

    def test_extended_request_caches_previous_total_and_writes_delta(self):
        cache = PrefixCache()
        static = "x" * 8000
        total, _, _ = cache.account("k", static, [{"a": 1}])
        total2, cached2, write2 = cache.account("k", static, [{"a": 1}, {"b": "y" * 400}])
        self.assertEqual(cached2, total)
        self.assertEqual(write2, total2 - total)

    def test_other_key_misses(self):
        cache = PrefixCache()
        static = "x" * 8000
        cache.account("k1", static, [{"a": 1}])
        _, cached, _ = cache.account("k2", static, [{"a": 1}])
        self.assertEqual(cached, 0)

    def test_post_reset_request_hits_static_block_only(self):
        cache = PrefixCache()
        static = "x" * 8000
        cache.account("k", static, [{"a": 1}, {"b": 2}])
        _, cached, _ = cache.account("k", static, [{"c": 3}])
        self.assertEqual(cached, cache.tokens(static))

    def test_short_prefix_below_minimum_is_never_cached(self):
        cache = PrefixCache(min_tokens=1024)
        static = "x" * 400
        cache.account("k", static, [{"a": 1}])
        total, cached, write = cache.account("k", static, [{"a": 1}])
        self.assertEqual(cached, 0)
        self.assertEqual(write, 0)
        self.assertGreater(total, 0)


class FakeResponsesClientTest(unittest.TestCase):
    def drive(self, provider, fake, turns):
        messages = list(START)
        results = []
        for turn in range(turns):
            result = provider.complete(messages, [TOOL])
            results.append(result)
            for call in result.tool_calls:
                provider.record_tool_output(call.id, json.dumps({"tick": turn}))
            messages.append({"role": "user", "content": "Continue."})
        return results

    def test_stateless_implicit_hits_from_second_call(self):
        fake = FakeResponsesClient(scripted(4))
        provider = MantleProvider(
            model="openai.gpt-5.6-terra", profile="unused",
            conversation_mode="stateless", cache_mode="implicit",
            prompt_cache_key="k", client_factory=lambda: fake,
        )
        results = self.drive(provider, fake, 4)
        self.assertEqual(results[0].usage.cached_tokens, 0)
        self.assertGreater(results[0].usage.cache_write_tokens, 0)
        for result in results[1:]:
            self.assertGreater(result.usage.cached_tokens, 0)
            self.assertLessEqual(
                result.usage.cached_tokens + result.usage.cache_write_tokens,
                result.usage.prompt_tokens,
            )
        self.assertEqual(len(fake.calls), 4)
        self.assertEqual(results[1].tool_calls[0].id, "call-1")
        self.assertEqual(results[1].usage.reasoning_tokens, fake.cache.tokens(json.dumps(
            [{"type": "summary_text", "text": "t"}], sort_keys=True, separators=(",", ":")
        )))

    def test_cache_simulation_off_yields_zeros(self):
        fake = FakeResponsesClient(scripted(3), cache_simulation=False)
        provider = MantleProvider(
            model="openai.gpt-5.6-terra", profile="unused",
            conversation_mode="stateless", cache_mode="implicit",
            client_factory=lambda: fake,
        )
        for result in self.drive(provider, fake, 3):
            self.assertEqual(result.usage.cached_tokens, 0)
            self.assertEqual(result.usage.cache_write_tokens, 0)
            self.assertGreater(result.usage.prompt_tokens, 0)

    def test_chained_requests_accumulate_server_side(self):
        fake = FakeResponsesClient(scripted(3))
        provider = MantleProvider(
            model="openai.gpt-5.6-terra", profile="unused",
            cache_mode="implicit", prompt_cache_key="k", client_factory=lambda: fake,
        )
        results = self.drive(provider, fake, 3)
        self.assertIn("previous_response_id", fake.calls[1])
        self.assertGreater(results[1].usage.prompt_tokens, results[0].usage.prompt_tokens)
        self.assertGreater(results[1].usage.cached_tokens, 0)

    def test_unknown_previous_response_id_is_rejected(self):
        fake = FakeResponsesClient(scripted(1))
        with self.assertRaises(ValueError):
            fake.responses.create(model="m", input=[], tools=[], previous_response_id="nope")

    def test_determinism_across_runs(self):
        def run():
            fake = FakeResponsesClient(scripted(5))
            provider = MantleProvider(
                model="openai.gpt-5.6-luna", profile="unused",
                conversation_mode="stateless", cache_mode="explicit",
                prompt_cache_key="k", client_factory=lambda: fake,
            )
            return [
                (r.usage.prompt_tokens, r.usage.cached_tokens, r.usage.cache_write_tokens, r.usage.completion_tokens)
                for r in self.drive(provider, fake, 5)
            ]

        self.assertEqual(run(), run())

    def test_scripted_incomplete_and_exhaustion(self):
        policy = ScriptedPolicy([
            {"output": [], "status": "incomplete", "incomplete_reason": "max_output_tokens"},
            {"output": [function_call_item("call-0", "observe", {"agent_id": 1})], "output_text": "ok"},
        ])
        fake = FakeResponsesClient(policy)
        provider = MantleProvider(
            model="openai.gpt-5.6-terra", profile="unused",
            conversation_mode="stateless", client_factory=lambda: fake,
        )
        first = provider.complete(list(START), [TOOL])
        self.assertEqual(first.output_status, "incomplete")
        self.assertEqual(first.incomplete_reason, "max_output_tokens")
        second = provider.complete(list(START), [TOOL])
        self.assertEqual(second.content, "ok")
        self.assertEqual(second.tool_calls[0].function.arguments, '{"agent_id": 1}')
        with self.assertRaises(RuntimeError):
            provider.complete(list(START), [TOOL])

    def test_round_robin_policy_cycles_agents_and_uses_observed_node(self):
        policy = RoundRobinPolicy(agent_count=2, plan=("observe", "gather"))
        first = policy({"input": []}, 0)
        self.assertEqual(first.output[1]["name"], "observe")
        self.assertEqual(json.loads(first.output[1]["arguments"]), {"agent_id": 0})
        second = policy({"input": []}, 1)
        self.assertEqual(json.loads(second.output[1]["arguments"])["agent_id"], 1)
        no_node = policy({"input": [{"type": "function_call_output", "call_id": "c", "output": "{}"}]}, 2)
        self.assertEqual(no_node.output[1]["name"], "observe")
        obs = json.dumps({"available_actions": {"can_gather": [{"node_id": 7}]}})
        with_node = policy({"input": [{"type": "function_call_output", "call_id": "c", "output": obs}]}, 3)
        self.assertEqual(with_node.output[1]["name"], "gather")
        self.assertEqual(json.loads(with_node.output[1]["arguments"]), {"agent_id": 1, "node_id": 7})
        self.assertEqual(with_node.output[0]["type"], "reasoning")
        self.assertEqual(with_node.output[0]["id"], "rs-3")

    def test_close_and_served_model(self):
        fake = FakeResponsesClient(scripted(1), served_model="openai.gpt-5.6-terra")
        provider = MantleProvider(
            model="terra-alias", profile="unused",
            conversation_mode="stateless", client_factory=lambda: fake,
        )
        result = provider.complete(list(START), [TOOL])
        self.assertEqual(result.served_model, "openai.gpt-5.6-terra")
        self.assertEqual(result.provider_response_id, "fake-0")
        provider.close()
        self.assertTrue(fake.closed)


if __name__ == "__main__":
    unittest.main()


def test_breakpoint_markers_do_not_break_prefix_hits():
    """Moving the explicit breakpoint marker between requests must not
    invalidate the prefix: the marker is routing metadata, not content."""
    cache = PrefixCache(chars_per_token=1.0, min_tokens=1)
    static = "s" * 100
    user_a = {"role": "user", "content": [{"type": "input_text", "text": "a" * 100}]}
    user_b = {"role": "user", "content": [{"type": "input_text", "text": "b" * 100}]}
    marked = lambda item: {
        **item,
        "content": [dict(item["content"][0], prompt_cache_breakpoint={"mode": "explicit"})],
    }
    total1, cached1, write1 = cache.account("k", static, [marked(user_a)])
    total2, cached2, write2 = cache.account("k", static, [user_a, marked(user_b)])
    assert cached1 == 0 and write1 == total1
    assert cached2 == total1, (cached2, total1)
    assert write2 == total2 - total1


def test_policies_answer_summary_requests_without_consuming_plan_slots():
    from fake_responses_client import RoundRobinPolicy, ScriptedPolicy, SUMMARY_ANSWER, function_call_item
    from llm_providers import SUMMARY_REQUEST
    rr = RoundRobinPolicy(agent_count=2, plan=("observe", "gather"))
    first = rr({"input": []}, 0)
    summary = rr({"tool_choice": "none", "input": [{"role": "user", "content": [{"type": "input_text", "text": SUMMARY_REQUEST}]}]}, 1)
    second = rr({"input": []}, 2)
    assert summary.output == [] and summary.output_text == SUMMARY_ANSWER
    assert first.output[1]["arguments"] != second.output[1]["arguments"] or first.output[1]["name"] != second.output[1]["name"]
    assert rr.turns == 2 and rr.summaries == 1
    sp = ScriptedPolicy([{"output": [function_call_item("a", "observe", {"agent_id": 0})]},
                         {"output": [function_call_item("b", "observe", {"agent_id": 1})]}])
    a = sp({"input": []}, 0)
    s = sp({"tool_choice": "none", "input": []}, 1)
    b = sp({"input": []}, 2)
    assert a.output[0]["call_id"] == "a" and b.output[0]["call_id"] == "b"
    assert s.output_text == SUMMARY_ANSWER and sp.summaries == 1


def test_fake_run_hits_budget_compactions_and_stays_under_budget_plus_turn():
    from fake_responses_client import FakeResponsesClient, PrefixCache, RoundRobinPolicy
    from llm_providers import MantleProvider
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=2), cache=PrefixCache())
    provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p", conversation_mode="stateless",
                              cache_mode="explicit", prompt_cache_key="k", client_factory=lambda: fake,
                              compaction_mode="tokens", context_budget_tokens=20_000)
    tools = [{"type": "function", "function": {"name": n, "description": "d" * 200,
              "parameters": {"type": "object", "properties": {"agent_id": {"type": "integer"}}}}}
             for n in ("observe", "gather", "process", "deposit")]
    messages = [{"role": "system", "content": "RULES " * 400}, {"role": "user", "content": "start"}]
    big_obs = json.dumps({"tick": 0, "world": ["x" * 60] * 100})
    compactions = 0
    for turn in range(40):
        result = provider.complete(messages, tools)
        for call in result.tool_calls:
            provider.record_tool_output(call.id, big_obs.replace('"tick": 0', f'"tick": {turn}'))
        if result.conversation_reset:
            compactions += 1
        messages = [messages[0], {"role": "user", "content": "STATE SNAPSHOT (json):\n" + json.dumps({"tick": turn})},
                    {"role": "user", "content": "Continue."}]
    assert compactions >= 2, compactions
    # The summary call carries the turn's tools, so its prefix (tools,
    # developer, history) is the cached window: nearly all of it reads.
    from fake_responses_client import is_summary_request
    summary_calls = [c for c in fake.calls if is_summary_request(c)]
    assert len(summary_calls) == compactions
    for kwargs in summary_calls:
        assert kwargs["tools"] == fake.calls[0]["tools"]
    summary_indexes = [i for i, c in enumerate(fake.calls) if is_summary_request(c)]
    for i in summary_indexes:
        usage = fake.responses_seen[i].usage
        cached = usage.input_tokens_details.cached_tokens
        assert cached >= 0.9 * usage.input_tokens, (cached, usage.input_tokens)
    # Every request stayed below budget + one turn of growth.
    limit = 20_000 + 6_000
    for kwargs in fake.calls:
        rendered = sum(len(json.dumps(i, sort_keys=True)) for i in kwargs["input"]) / 4.0
        assert rendered < limit, rendered
    assert len(fake.calls) == 40 + compactions


def test_orphan_function_call_is_rejected_like_the_real_api():
    import pytest
    from fake_responses_client import FakeResponsesClient, RoundRobinPolicy, function_call_item
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=1))
    orphan = function_call_item("call_orphan", "observe", {"agent_id": 0})
    with pytest.raises(Exception) as info:
        fake.responses.create(model="m", input=[{"role": "user", "content": "x"}, orphan], tools=[])
    assert "No tool output found for function call call_orphan" in str(info.value)
    import openai
    assert isinstance(info.value, openai.APIError)
    paired = [orphan, {"type": "function_call_output", "call_id": "call_orphan", "output": "ok"}]
    fake.responses.create(model="m", input=[{"role": "user", "content": "x"}] + paired, tools=[])


def test_injected_summary_failures_fall_back_and_are_flagged():
    from fake_responses_client import FakeResponsesClient, PrefixCache, RoundRobinPolicy
    from llm_providers import SUMMARY_FALLBACK, MantleProvider
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=2), cache=PrefixCache(), summary_failures=1)
    provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p", conversation_mode="stateless",
                              cache_mode="explicit", prompt_cache_key="k", client_factory=lambda: fake,
                              compaction_mode="tokens", context_budget_tokens=20_000)
    tools = [{"type": "function", "function": {"name": n, "description": "d" * 200,
              "parameters": {"type": "object", "properties": {"agent_id": {"type": "integer"}}}}}
             for n in ("observe", "gather", "process", "deposit")]
    messages = [{"role": "system", "content": "RULES " * 400}, {"role": "user", "content": "start"}]
    big_obs = json.dumps({"tick": 0, "world": ["x" * 60] * 100})
    metas = []
    for turn in range(40):
        result = provider.complete(messages, tools)
        for call in result.tool_calls:
            provider.record_tool_output(call.id, big_obs.replace('"tick": 0', f'"tick": {turn}'))
        if result.conversation_reset:
            metas.append((result.request_meta, result.compaction_summary, result.compaction_usage))
        messages = [messages[0], {"role": "user", "content": "STATE SNAPSHOT (json):\n" + json.dumps({"tick": turn})},
                    {"role": "user", "content": "Continue."}]
    assert len(metas) >= 2
    first, later = metas[0], metas[1:]
    assert first[0]["summary_status"] == "error" and "Injected summary failure" in first[0]["summary_error"]
    assert first[1] == SUMMARY_FALLBACK and first[2] is None
    assert first[0]["compaction_index"] == 1
    for meta, summary, usage in later:
        assert meta["summary_status"] == "completed" and usage is not None and summary != SUMMARY_FALLBACK


def test_chained_policy_sees_effective_history_without_changing_wire_request():
    from fake_responses_client import PolicyResult

    seen = []
    def policy(request, _):
        seen.append(request['input'])
        return PolicyResult(output=[], output_text='ok')
    fake = FakeResponsesClient(policy, cache_simulation=False)
    first = {'role': 'user', 'content': 'first'}
    second = {'role': 'user', 'content': 'second'}
    response = fake.responses.create(model='m', input=[first], tools=[])
    fake.responses.create(model='m', input=[second], tools=[], previous_response_id=response.id)
    assert seen == [[first], [first, second]]
    assert fake.calls[1]['input'] == [second]
