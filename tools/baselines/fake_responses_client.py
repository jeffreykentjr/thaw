"""Offline stand-in for the OpenAI Responses client used by MantleProvider.

The fake speaks the same surface MantleProvider consumes
(``client.responses.create(**kwargs)`` returning an object with ``id``,
``model``, ``status``, ``incomplete_details``, ``output``, ``output_text`` and
``usage``), so it plugs into ``MantleProvider(client_factory=...)`` and
exercises the real chain, reset, cache-annotation and usage-parsing code for
zero dollars. Token counts are a fixed chars-per-token estimate and the
cache arithmetic is a prefix-hash simulation; nothing here calibrates the
ledger, it only exercises the arithmetic.

Simplifications, deliberately documented:

- Explicit and implicit cache modes are simulated identically (breakpoint
  placement is ignored; any previously seen prefix hits).
- Chained requests (``previous_response_id`` present) are accounted as if
  the server rendered the stored conversation in front of the delta: the
  effective item list is the stored items of the referenced response plus
  the new input. Whether a real chained request re-bills its instructions
  is exactly what the paid billing probe measures; the fake takes no
  position on it beyond this rendering.
- Token counts are ``ceil(chars / chars_per_token)`` over canonical JSON.
"""

from __future__ import annotations

import hashlib
import json
import re
import math
import time
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any, Callable, Sequence


_CACHE_ANNOTATION_KEYS = frozenset({"prompt_cache_breakpoint"})


def _strip_cache_annotations(obj: Any) -> Any:
    """Drop cache-control annotations before hashing.

    Explicit breakpoint markers are routing metadata, not rendered prompt
    content. The provider moves the marker to the latest user message on
    every request, so hashing it would make each request look like a fresh
    prefix and understate hits. Real caching keys on rendered content.
    """
    if isinstance(obj, dict):
        return {
            k: _strip_cache_annotations(v)
            for k, v in obj.items()
            if k not in _CACHE_ANNOTATION_KEYS
        }
    if isinstance(obj, (list, tuple)):
        return [_strip_cache_annotations(v) for v in obj]
    return obj


def _canonical(obj: Any) -> str:
    return json.dumps(
        _strip_cache_annotations(obj),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


class PrefixCache:
    """Per-key record of prefix hashes for a prefix-caching simulation."""

    def __init__(self, chars_per_token: float = 4.0, min_tokens: int = 1024):
        self.chars_per_token = float(chars_per_token)
        self.min_tokens = int(min_tokens)
        self._seen: dict[str, set[str]] = {}

    def tokens(self, text: str) -> int:
        if not text:
            return 0
        return int(math.ceil(len(text) / self.chars_per_token))

    def account(
        self,
        key: str,
        static_block: str,
        items: Sequence[Any],
    ) -> tuple[int, int, int]:
        """Return (input_tokens, cached_tokens, cache_write_tokens).

        Prefix i is static_block followed by items[:i]. The longest prefix
        already seen under ``key`` is served from cache when it is at least
        ``min_tokens`` long; the remainder is written on first sight. Every
        prefix of this request is then recorded so the next request that
        extends it hits.
        """

        seen = self._seen.setdefault(key, set())
        digest = hashlib.sha256(static_block.encode("utf-8")).hexdigest()
        cumulative = self.tokens(static_block)
        prefixes = [(digest, cumulative)]
        for item in items:
            text = _canonical(item)
            digest = hashlib.sha256((digest + text).encode("utf-8")).hexdigest()
            cumulative += self.tokens(text)
            prefixes.append((digest, cumulative))
        total = cumulative

        cached = 0
        for prefix_digest, prefix_tokens in reversed(prefixes):
            if prefix_digest in seen:
                cached = prefix_tokens
                break
        if total < self.min_tokens:
            cached = 0
            write = 0
        else:
            if cached < self.min_tokens:
                cached = 0
            write = total - cached
            if prefixes[-1][0] in seen:
                write = 0
        for prefix_digest, _ in prefixes:
            seen.add(prefix_digest)
        return total, cached, write


@dataclass
class PolicyResult:
    output: list[dict[str, Any]]
    status: str = "completed"
    incomplete_reason: str | None = None
    output_text: str = ""


PolicyFn = Callable[[dict[str, Any], int], PolicyResult]

try:  # the summary request text lives with the provider
    from llm_providers import SUMMARY_REQUEST
except ImportError:  # pragma: no cover - direct import without sys.path shim
    SUMMARY_REQUEST = "Your conversation is about to be compacted"

SUMMARY_ANSWER = "Plan: keep gathering. Agent 0 thermal, agent 1 power."


def _last_input_text(kwargs: dict[str, Any]) -> str:
    items = kwargs.get("input") or []
    if not items:
        return ""
    last = items[-1]
    content = last.get("content") if isinstance(last, dict) else None
    if isinstance(content, str):
        return content
    if isinstance(content, list) and content and isinstance(content[0], dict):
        return str(content[0].get("text") or "")
    return ""


def _bad_request(message: str, code: str = "validation_error") -> Exception:
    """A 400 shaped like the Responses API's, so the provider classifies it
    as a ProviderRequestError exactly as it would a real rejection."""

    body = {"error": {"code": code, "message": message, "param": "input",
                      "type": "invalid_request_error"}}
    try:
        import httpx2
        import openai
    except ImportError:  # pragma: no cover - openai is a hard dependency
        return RuntimeError(f"Error code: 400 - {body}")
    response = httpx2.Response(
        400, request=httpx2.Request("POST", "https://fake.local/responses"), json=body
    )
    return openai.BadRequestError(f"Error code: 400 - {body}", response=response, body=body)


def _reject_orphan_function_calls(items: list[dict[str, Any]]) -> None:
    """The real API rejects an input whose function_call has no matching
    function_call_output anywhere in the request. The stateless summary call
    once tripped this (it omitted the pending outputs), so the fake enforces
    the same rule."""

    outputs = {
        str(item.get("call_id"))
        for item in items
        if isinstance(item, dict) and item.get("type") == "function_call_output"
    }
    for item in items:
        if isinstance(item, dict) and item.get("type") == "function_call":
            call_id = str(item.get("call_id"))
            if call_id not in outputs:
                raise _bad_request(f"No tool output found for function call {call_id}.")


def is_summary_request(kwargs: dict[str, Any]) -> bool:
    """A compaction summary request: no tool call allowed, summary text asked."""

    if kwargs.get("tool_choice") == "none":
        return True
    return _last_input_text(kwargs).startswith(SUMMARY_REQUEST[:40])


def summary_result() -> PolicyResult:
    return PolicyResult(output=[], output_text=SUMMARY_ANSWER)


def reasoning_item(item_id: str, summary: str) -> dict[str, Any]:
    return {
        "type": "reasoning",
        "id": item_id,
        "summary": [{"type": "summary_text", "text": summary}],
    }


def function_call_item(call_id: str, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "function_call",
        "id": f"fc-{call_id}",
        "call_id": call_id,
        "name": name,
        "arguments": json.dumps(arguments, sort_keys=True),
    }


class ScriptedPolicy:
    """Replay a fixed list of turns.

    Each entry is a dict with ``output`` (list of output items) and optional
    ``status``, ``incomplete_reason`` and ``output_text``. The script raises
    RuntimeError when exhausted unless ``repeat_last`` is set.
    """

    def __init__(self, entries: Sequence[dict[str, Any]], *, repeat_last: bool = False):
        self.entries = [dict(entry) for entry in entries]
        self.repeat_last = repeat_last
        self.calls = 0
        self.summaries = 0

    def __call__(self, kwargs: dict[str, Any], call_index: int) -> PolicyResult:
        if is_summary_request(kwargs):
            self.summaries += 1
            return summary_result()
        # Summary requests do not consume a script slot.
        call_index = self.calls
        if call_index >= len(self.entries):
            if not self.repeat_last or not self.entries:
                raise RuntimeError(
                    f"scripted policy exhausted at call {call_index}"
                )
            entry = self.entries[-1]
        else:
            entry = self.entries[call_index]
        self.calls += 1
        return PolicyResult(
            output=[dict(item) for item in entry.get("output", [])],
            status=str(entry.get("status", "completed")),
            incomplete_reason=entry.get("incomplete_reason"),
            output_text=str(entry.get("output_text", "")),
        )


def last_function_call_output(kwargs: dict[str, Any]) -> Any:
    """Decode the most recent function_call_output in the request, if any."""

    for item in reversed(kwargs.get("input") or []):
        if isinstance(item, dict) and item.get("type") == "function_call_output":
            raw = item.get("output")
            try:
                return json.loads(raw) if isinstance(raw, str) else raw
            except (TypeError, ValueError):
                return raw
    return None


class RoundRobinPolicy:
    """Cycle agents through a fixed tool plan, one tool call per turn.

    Every turn emits a reasoning item followed by exactly one function_call.
    Tool arguments are the minimum the schema requires; when the last
    observation exposes a gatherable node it is used for gather, otherwise
    the policy falls back to observe so the loop never issues an invalid
    call.
    """

    def __init__(
        self,
        agent_count: int = 4,
        plan: Sequence[str] = ("observe", "gather", "process", "deposit"),
    ):
        self.agent_count = max(1, int(agent_count))
        self.plan = tuple(plan) or ("observe",)
        self.turns = 0
        self.summaries = 0

    def _arguments(self, name: str, agent_id: int, observation: Any) -> tuple[str, dict[str, Any]]:
        if name == "observe":
            return name, {"agent_id": agent_id}
        if name == "gather":
            node_id = None
            if isinstance(observation, dict):
                actions = observation.get("available_actions") or {}
                gather = actions.get("can_gather") if isinstance(actions, dict) else None
                if isinstance(gather, list) and gather:
                    first = gather[0]
                    node_id = first.get("node_id") if isinstance(first, dict) else None
            if node_id is None:
                return "observe", {"agent_id": agent_id}
            return name, {"agent_id": agent_id, "node_id": int(node_id)}
        if name == "process":
            return name, {"agent_id": agent_id, "input_slot": 0, "station": "outpost"}
        if name == "deposit":
            return name, {"agent_id": agent_id, "target": "outpost", "slot": 0}
        if name == "move_to":
            return name, {"agent_id": agent_id}
        return "observe", {"agent_id": agent_id}

    def __call__(self, kwargs: dict[str, Any], call_index: int) -> PolicyResult:
        if is_summary_request(kwargs):
            self.summaries += 1
            return summary_result()
        # Plan position advances on turns only, so summary requests do not
        # shift the plan.
        call_index = self.turns
        self.turns += 1
        agent_id = call_index % self.agent_count
        planned = self.plan[(call_index // self.agent_count) % len(self.plan)]
        observation = last_function_call_output(kwargs)
        name, arguments = self._arguments(planned, agent_id, observation)
        call_id = f"call-{call_index}"
        return PolicyResult(
            output=[
                reasoning_item(f"rs-{call_index}", f"turn {call_index}: {name} agent {agent_id}"),
                function_call_item(call_id, name, arguments),
            ]
        )


@dataclass
class _Conversation:
    items: list[dict[str, Any]] = field(default_factory=list)


class FakeResponsesClient:
    """Responses-shaped fake client with deterministic usage numbers."""

    def __init__(
        self,
        policy: PolicyFn,
        *,
        cache: PrefixCache | None = None,
        cache_simulation: bool = True,
        latency_ms: float = 0.0,
        served_model: str | None = None,
        summary_failures: int = 0,
        request_failures: int = 0,
        request_failure_ms: float = 0.0,
    ):
        self.policy = policy
        self.cache = cache or PrefixCache()
        self.cache_simulation = bool(cache_simulation)
        self.latency_ms = float(latency_ms)
        self.served_model = served_model
        self.calls: list[dict[str, Any]] = []
        self.responses_seen: list[Any] = []
        # Test knob: the first N compaction summary requests fail with a 400,
        # exercising the harness's fallback and failure accounting.
        self.summary_failures_remaining = int(summary_failures)
        # Test knob: the first N turn requests (summary requests excluded)
        # time out after request_failure_ms of wall, exercising the harness's
        # retry and the rule that a failed request is never clock-billed.
        self.request_failures_remaining = int(request_failures)
        self.request_failure_ms = float(request_failure_ms)
        self.closed = False
        self._conversations: dict[str, _Conversation] = {}
        outer = self

        class _Responses:
            def create(self, **kwargs: Any) -> Any:
                return outer._create(**kwargs)

        self.responses = _Responses()

    def close(self) -> None:
        self.closed = True

    # A fork checkpoint (tools/baselines/fork_resume.py) pickles the client
    # with its policy and history. The responses facade is a local class, so
    # it is rebuilt on load instead of saved.
    def __getstate__(self) -> dict[str, Any]:
        state = dict(self.__dict__)
        state.pop("responses", None)
        return state

    def __setstate__(self, state: dict[str, Any]) -> None:
        self.__dict__.update(state)
        outer = self

        class _Responses:
            def create(self, **kwargs: Any) -> Any:
                return outer._create(**kwargs)

        self.responses = _Responses()

    def _create(self, **kwargs: Any) -> Any:
        index = len(self.calls)
        self.calls.append(kwargs)
        model = str(kwargs.get("model") or "")
        static_block = _canonical(
            {
                "model": model,
                "tools": kwargs.get("tools") or [],
                "instructions": kwargs.get("instructions"),
            }
        )
        previous_id = kwargs.get("previous_response_id")
        prior_items: list[dict[str, Any]] = []
        if previous_id is not None:
            conversation = self._conversations.get(str(previous_id))
            if conversation is None:
                raise ValueError(f"unknown previous_response_id {previous_id!r}")
            prior_items = list(conversation.items)
        input_items = list(kwargs.get("input") or [])
        effective_items = prior_items + input_items
        _reject_orphan_function_calls(effective_items)
        if self.summary_failures_remaining > 0 and is_summary_request(kwargs):
            self.summary_failures_remaining -= 1
            raise _bad_request("Injected summary failure for testing.")
        if self.request_failures_remaining > 0 and not is_summary_request(kwargs):
            self.request_failures_remaining -= 1
            if self.request_failure_ms > 0:
                time.sleep(self.request_failure_ms / 1000.0)
            # The openai client raises APITimeoutError (an APIConnectionError,
            # message "Request timed out."); TimeoutError takes the same
            # ProviderRequestError path in MantleProvider._send.
            raise TimeoutError("Request timed out.")

        # A chained request sends only new items, but the model sees the
        # server-side conversation as well. Policies must receive that same
        # effective input without changing the recorded wire request.
        result = self.policy({**kwargs, "input": effective_items}, index)
        output_items = [dict(item) for item in result.output]

        key = str(kwargs.get("prompt_cache_key") or "")
        if self.cache_simulation:
            input_tokens, cached, written = self.cache.account(
                key, static_block, effective_items
            )
        else:
            input_tokens = self.cache.tokens(static_block) + sum(
                self.cache.tokens(_canonical(item)) for item in effective_items
            )
            cached = 0
            written = 0
        output_text = result.output_text
        output_tokens = self.cache.tokens(_canonical(output_items)) + self.cache.tokens(
            output_text
        )
        reasoning_tokens = sum(
            self.cache.tokens(_canonical(item.get("summary")))
            for item in output_items
            if item.get("type") == "reasoning"
        )

        response_id = f"fake-{index}"
        if result.status != "incomplete":
            self._conversations[response_id] = _Conversation(
                items=effective_items + output_items
            )
        if self.latency_ms > 0:
            time.sleep(self.latency_ms / 1000.0)
        made = SimpleNamespace(
            id=response_id,
            model=self.served_model or model,
            status=result.status,
            incomplete_details=(
                SimpleNamespace(reason=result.incomplete_reason)
                if result.incomplete_reason is not None
                else None
            ),
            output=output_items,
            output_text=output_text,
            usage=SimpleNamespace(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                input_tokens_details=SimpleNamespace(
                    cached_tokens=cached,
                    cache_write_tokens=written,
                ),
                output_tokens_details=SimpleNamespace(
                    reasoning_tokens=reasoning_tokens
                ),
            ),
        )
        self.responses_seen.append(made)
        return made


# --------------------------------------------------------------------------- #
# Offline stand-in for the bedrock-runtime Converse client (ConverseProvider).
# --------------------------------------------------------------------------- #
# The fake speaks the surface ConverseProvider consumes: client.converse(**kwargs)
# returning {"output":{"message":{"role","content":[...blocks...]}}, "stopReason",
# "usage", "modelId"}. It plugs into ConverseProvider(client_factory=...) and
# exercises the reasoning-strip, the output-cap classification/retry, usage
# accounting and the token-budget compaction path with no network and no sim.
# Content blocks are keyed reasoningContent | text | toolUse exactly as the real
# API returns them.


def converse_reasoning_block(text: str) -> dict[str, Any]:
    return {"reasoningContent": {"reasoningText": {"text": text}}}


def converse_redacted_reasoning_block(data: bytes) -> dict[str, Any]:
    """An encrypted reasoning block as GPT-6 returns it on Converse."""
    return {"reasoningContent": {"redactedContent": bytes(data)}}


def converse_text_block(text: str) -> dict[str, Any]:
    return {"text": text}


def converse_tool_use_block(
    tool_use_id: str, name: str, tool_input: dict[str, Any]
) -> dict[str, Any]:
    return {"toolUse": {"toolUseId": tool_use_id, "name": name, "input": dict(tool_input)}}


def converse_turn(
    content: Sequence[dict[str, Any]],
    *,
    stop_reason: str = "tool_use",
    input_tokens: int = 500,
    output_tokens: int = 40,
    cache_read: int = 0,
    cache_write: int = 0,
) -> dict[str, Any]:
    """A canned Converse turn entry for FakeConverseClient/ConverseScriptedPolicy."""

    return {
        "content": [dict(block) for block in content],
        "stopReason": stop_reason,
        "usage": {
            "inputTokens": int(input_tokens),
            "outputTokens": int(output_tokens),
            "cacheReadInputTokens": int(cache_read),
            "cacheWriteInputTokens": int(cache_write),
        },
    }


def _is_redacted_reasoning(block: dict[str, Any]) -> bool:
    reasoning = block.get("reasoningContent")
    return (
        isinstance(reasoning, dict)
        and set(reasoning) == {"redactedContent"}
        and isinstance(reasoning["redactedContent"], (bytes, bytearray))
    )


def _converse_input_carries_reasoning(
    messages: Sequence[Any], *, allow_redacted: bool = False
) -> bool:
    for message in messages or []:
        content = message.get("content") if isinstance(message, dict) else None
        for block in content or []:
            if isinstance(block, dict) and "reasoningContent" in block:
                if allow_redacted and _is_redacted_reasoning(block):
                    continue
                return True
    return False


_BEDROCK_IDENT = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _converse_input_carries_tool_blocks(messages: Sequence[Any]) -> bool:
    for message in messages or []:
        content = message.get("content") if isinstance(message, dict) else None
        for block in content or []:
            if isinstance(block, dict) and ("toolUse" in block or "toolResult" in block):
                return True
    return False


def _is_converse_summary_request(kwargs: dict[str, Any]) -> bool:
    """A compaction summary call carries no toolConfig (so the model must return
    text) and ends with the SUMMARY_REQUEST user text."""

    if kwargs.get("toolConfig"):
        return False
    messages = kwargs.get("messages") or []
    if not messages:
        return False
    last = messages[-1]
    content = last.get("content") if isinstance(last, dict) else None
    for block in content or []:
        if isinstance(block, dict) and str(block.get("text") or "").startswith(
            SUMMARY_REQUEST[:40]
        ):
            return True
    return False


class ConverseScriptedPolicy:
    """Replay a fixed list of Converse turn entries (see converse_turn).

    Summary requests (no toolConfig) do not consume a turn slot; they return a
    canned text summary so the compaction path can be exercised.
    """

    def __init__(self, entries: Sequence[dict[str, Any]], *, repeat_last: bool = False):
        self.entries = [dict(entry) for entry in entries]
        self.repeat_last = repeat_last
        self.turns = 0
        self.summaries = 0

    def __call__(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        if _is_converse_summary_request(kwargs):
            self.summaries += 1
            return converse_turn(
                [converse_text_block(SUMMARY_ANSWER)],
                stop_reason="end_turn",
                input_tokens=200,
                output_tokens=20,
            )
        index = self.turns
        if index >= len(self.entries):
            if not self.repeat_last or not self.entries:
                raise RuntimeError(f"converse scripted policy exhausted at turn {index}")
            entry = self.entries[-1]
        else:
            entry = self.entries[index]
        self.turns += 1
        return dict(entry)


class FakeConverseClient:
    """bedrock-runtime-shaped fake with a scripted turn policy.

    reject_reasoning_in_input mirrors the real API's refusal of reasoningContent
    echoed back in the message history, so a multi-turn test proves the provider
    strips it before resending. allow_redacted_reasoning mirrors GPT-6, which
    accepts its own encrypted reasoning (redactedContent bytes) back in the
    history while any plain reasoning block is still refused.
    reject_tool_blocks_without_tool_config mirrors
    the ValidationException the real API raises when a request carries toolUse
    or toolResult blocks but no toolConfig (the defect that failed every
    Converse compaction summary in the Nemotron cells).
    """

    TOOL_CONFIG_ERROR = (
        "ValidationException: The toolConfig field must be defined when using "
        "toolUse and toolResult content blocks"
    )

    def __init__(
        self,
        policy: "ConverseScriptedPolicy",
        *,
        served_model: str | None = None,
        reject_reasoning_in_input: bool = True,
        reject_tool_blocks_without_tool_config: bool = True,
        reject_invalid_tool_use: bool = True,
        latency_ms: float = 0.0,
        allow_redacted_reasoning: bool = False,
    ):
        self.policy = policy
        self.served_model = served_model
        self.reject_reasoning_in_input = bool(reject_reasoning_in_input)
        self.allow_redacted_reasoning = bool(allow_redacted_reasoning)
        self.reject_tool_blocks_without_tool_config = bool(
            reject_tool_blocks_without_tool_config
        )
        # Mirrors the Bedrock constraint on replayed toolUse name / toolUseId
        # ([a-zA-Z0-9_-]+, at most 64 chars) and on toolUse.input (a JSON
        # object): ValidationException "failed to satisfy constraint".
        self.reject_invalid_tool_use = bool(reject_invalid_tool_use)
        self.latency_ms = float(latency_ms)
        self.calls: list[dict[str, Any]] = []
        self.closed = False

    def close(self) -> None:
        self.closed = True

    def converse(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(kwargs)
        messages = kwargs.get("messages") or []
        if self.reject_reasoning_in_input and _converse_input_carries_reasoning(
            messages, allow_redacted=self.allow_redacted_reasoning
        ):
            raise ValueError(
                "ValidationException: messages cannot contain reasoning content"
            )
        if (
            self.reject_tool_blocks_without_tool_config
            and not kwargs.get("toolConfig")
            and _converse_input_carries_tool_blocks(messages)
        ):
            raise ValueError(self.TOOL_CONFIG_ERROR)
        if self.reject_invalid_tool_use:
            for m_index, message in enumerate(messages):
                content = message.get("content") if isinstance(message, dict) else None
                for b_index, block in enumerate(content or []):
                    if not isinstance(block, dict):
                        continue
                    use = block.get("toolUse")
                    result = block.get("toolResult")
                    where = f"messages.{m_index}.member.content.{b_index}.member"
                    if isinstance(use, dict):
                        for key in ("name", "toolUseId"):
                            if not _BEDROCK_IDENT.match(str(use.get(key) or "")):
                                raise ValueError(
                                    f"ValidationException: Value at '{where}.toolUse.{key}' "
                                    "failed to satisfy constraint: Member must satisfy "
                                    "regular expression pattern: [a-zA-Z0-9_-]+"
                                )
                        if not isinstance(use.get("input"), dict):
                            raise ValueError(
                                f"ValidationException: Value at '{where}.toolUse.input' "
                                "failed to satisfy constraint: must be a JSON object"
                            )
                    if isinstance(result, dict) and not _BEDROCK_IDENT.match(
                        str(result.get("toolUseId") or "")
                    ):
                        raise ValueError(
                            f"ValidationException: Value at '{where}.toolResult.toolUseId' "
                            "failed to satisfy constraint"
                        )
        # Any non-final assistant message with no content, or a final user
        # message with empty content, is what the real API rejects with
        # "content field is empty"; the provider must never resend one.
        for message in messages:
            content = message.get("content") if isinstance(message, dict) else None
            if not content:
                raise ValueError(
                    "ValidationException: the content field in the message is empty"
                )
        entry = self.policy(kwargs)
        if self.latency_ms > 0:
            time.sleep(self.latency_ms / 1000.0)
        return {
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [dict(block) for block in entry["content"]],
                }
            },
            "stopReason": entry.get("stopReason", "end_turn"),
            "usage": dict(entry.get("usage") or {}),
            "modelId": self.served_model,
        }
