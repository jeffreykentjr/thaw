"""Model-provider adapters for the Thaw LLM baseline."""

from __future__ import annotations

import copy
import hashlib
import json
import logging
import math
import random
import re
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable

try:
    from .request_allowance import AllowanceExhausted, RequestAllowance
    from .llm_pricing import price_for
except ImportError:  # Direct script imports from tools/baselines.
    from request_allowance import AllowanceExhausted, RequestAllowance
    from llm_pricing import price_for

LOG = logging.getLogger(__name__)
SDK_CAPTURE_FIELDS = ("sdk_request", "sdk_response", "sdk_request_timing", "sdk_request_issued")

MANTLE_BASE_URL = "https://bedrock-mantle.{region}.api.aws/openai/v1"

# Endpoints. "mantle": Amazon Bedrock Mantle (bearer token minted from an AWS
# profile, explicit prompt caching, reasoning items replayed by id).
# "openai-compatible": any server that speaks the OpenAI Responses API with a
# static API key, such as LM Studio. The conversation mechanics (stateless
# input array, developer item, history commit, token-budget compaction,
# incomplete retry, overflow backstop) are identical on both; only the client
# construction, the Bedrock-specific request extras, and the two local
# classifications below (an overflow reported as a 500, an output cap
# reported as completed) differ. See
# docs/experiments/local_serving_parity.md for the deviations recorded on a
# real local server.
ENDPOINTS = ("mantle", "openai-compatible")
DEFAULT_ENDPOINT = "mantle"
DEFAULT_LOCAL_BASE_URL = "http://localhost:1234/v1"
DEFAULT_LOCAL_API_KEY = "lm-studio"

CONVERSATION_MODES = ("chained", "stateless")
CACHE_MODES = ("off", "implicit", "explicit")
# by_id: reasoning items are stored server-side and replayed by id (Bedrock).
# encrypted: reasoning items are returned encrypted and replayed inline.
# none: no reasoning items are replayed at all (servers that return reasoning
# items without stable ids, or none at all). Stateless mode only.
REASONING_REPLAY_MODES = ("by_id", "encrypted", "none")

# Context compaction. "turns": the historical fixed-interval reset (every
# reset_interval completed turns the conversation is replaced by a short
# checkpoint). "tokens": token-budget compaction; when the last billed prompt
# reaches context_budget_tokens the next call first asks the model to
# summarize its own play and then replaces the history with that summary, a
# harness-built state snapshot, the recent action log, and the latest tool
# result. Stateless mode only.
COMPACTION_MODES = ("turns", "tokens")
DEFAULT_COMPACTION_MODE = "tokens"
DEFAULT_CONTEXT_BUDGET_TOKENS = 120_000
# Bedrock prices GPT-5.6 requests above this many input tokens at the long
# context tier (double). Every request must stay below it.
CONTEXT_PRICING_TIER_TOKENS = 272_000
# Headroom above the budget for one turn of growth plus the summary request;
# a budget is valid only when budget + slack stays under the pricing tier.
CONTEXT_BUDGET_SLACK_TOKENS = 8_000
MIN_CONTEXT_BUDGET_TOKENS = 8_000
SUMMARY_MAX_OUTPUT_TOKENS = 800
# Output-cap inference off Bedrock. LM Studio reports status completed with
# incomplete_details null when max_output_tokens is hit, and its output_tokens
# count can sit one below the cap: the parity probe at cap 16 reported 16
# output tokens, the sizing run at cap 4096 reported 4095 on both capped
# turns (rebuttal/runs/local_parity_probe_v1/qwen3.8-27b/effort_sizing.json).
# A completed response with no function call whose output_tokens is within
# this many tokens of the cap is classified as incomplete at the cap.
OUTPUT_CAP_SLACK_TOKENS = 1
SUMMARY_REQUEST = (
    "Your conversation is about to be compacted: everything above this "
    "message will be replaced by a summary you write now plus a state "
    "snapshot from the simulator. Write the summary for your future self, in "
    "plain prose, under 400 words. Cover: your plan; each agent's role and "
    "current task; what you have learned about the map and the resource "
    "nodes (quantities, depletion, contention); problems you ran into; and "
    "what you intend to do next. Do not call any tool."
)
COMPACTION_PREAMBLE = (
    "Context compaction number {index}{tick}. The conversation history was "
    "replaced by your own summary and a state snapshot. Continue controlling "
    "the same episode."
)
STATE_SNAPSHOT_PREFIX = "STATE SNAPSHOT (json):\n"
SUMMARY_FALLBACK = "Summary unavailable."

# Bedrock bearer tokens minted by aws_bedrock_token_generator are valid for
# at most 12 hours; re-mint with an hour of margin.
TOKEN_MAX_AGE_SECONDS = 11 * 3600.0



def _is_side_channel_user(message: dict[str, Any]) -> bool:
    """User messages the agent supplies for compaction only (ACTION HISTORY,
    STATE SNAPSHOT); never sent as a turn's user text."""
    content = str(message.get("content") or "")
    return content.startswith(STATE_SNAPSHOT_PREFIX) or content.startswith("ACTION HISTORY")

class ProviderRequestError(RuntimeError):
    """A request reached the model provider but failed before a response."""


class ContextOverflowError(ProviderRequestError):
    """The provider rejected the request because the context was too long."""


class ProviderAllowanceExhausted(ProviderRequestError):
    """No further provider request was issued; retain any completed summary."""

    compaction_usage = None
    compaction_summary = None
    compaction_meta = None


@dataclass(frozen=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    cached_tokens: int = 0
    cache_write_tokens: int = 0


@dataclass(frozen=True)
class FunctionCall:
    name: str
    arguments: str


@dataclass(frozen=True)
class ToolCall:
    id: str
    function: FunctionCall


@dataclass(frozen=True)
class ProviderResponse:
    content: str
    tool_calls: list[ToolCall]
    usage: Usage
    provider_response_id: str | None = None
    reasoning: str = ""
    conversation_reset: bool = False
    previous_response_id_sent: bool = False
    served_model: str | None = None
    output_status: str = "completed"
    incomplete_reason: str | None = None
    max_output_tokens: int | None = None
    # True when output_status "incomplete" was inferred from a capped
    # response the server reported as completed (openai-compatible only).
    output_cap_inferred: bool = False
    checkpoint_input: str | None = None
    request_meta: dict[str, Any] = field(default_factory=dict)
    compaction_usage: Usage | None = None
    compaction_summary: str | None = None


def mint_mantle_token(region: str, profile: str) -> str:
    """Mint a Bedrock bearer token from the named AWS profile."""

    import boto3
    from aws_bedrock_token_generator import provide_token

    session = boto3.Session(profile_name=profile)

    class _SessionCredentials:
        def load(self) -> Any:
            return session.get_credentials()

    return provide_token(
        region=region,
        aws_credentials_provider=_SessionCredentials(),
    )


def build_mantle_client(region: str, api_key: str, *, timeout_seconds: float) -> Any:
    """Construct a no-retry OpenAI client against the Mantle endpoint."""

    from openai import OpenAI

    return OpenAI(
        base_url=MANTLE_BASE_URL.format(region=region),
        api_key=api_key,
        max_retries=0,
        timeout=timeout_seconds,
    )


def make_mantle_client(
    region: str,
    profile: str,
    *,
    timeout_seconds: float,
) -> Any:
    """Mint a fresh bearer and construct a no-retry Mantle client."""

    return build_mantle_client(
        region,
        mint_mantle_token(region, profile),
        timeout_seconds=timeout_seconds,
    )


def build_openai_compatible_client(
    base_url: str, api_key: str, *, timeout_seconds: float
) -> Any:
    """Construct a no-retry OpenAI client against an OpenAI-compatible
    Responses server (LM Studio and the like) with a static API key. No
    token is minted and nothing AWS-specific is touched."""

    from openai import OpenAI

    return OpenAI(
        base_url=base_url,
        api_key=api_key,
        max_retries=0,
        timeout=timeout_seconds,
    )


def base_url_host(base_url: str | None) -> str | None:
    """The scheme, host and port of a base URL for logging; never the path or
    any credential."""

    if not base_url:
        return None
    from urllib.parse import urlsplit

    parts = urlsplit(str(base_url))
    if not parts.hostname:
        return str(base_url)
    host = parts.hostname
    if parts.port is not None:
        host = f"{host}:{parts.port}"
    return f"{parts.scheme}://{host}"


def _model_id_tail(model_id: str) -> str:
    """The last path segment of a model id, minus a .gguf suffix: LM Studio
    may list "org/model" and answer with "publisher/repo/file.gguf"."""

    tail = model_id.rsplit("/", 1)[-1]
    if tail.endswith(".gguf"):
        tail = tail[: -len(".gguf")]
    return tail


def model_ids_match(requested: str | None, served: str | None) -> bool:
    """Lenient served-model check shared with the LM Studio chat path: exact
    match, or the requested id minus a publisher prefix ("org/model") equals
    the served id, or the reverse, or the two ids share their last path
    segment (a multi-segment served id such as publisher/repo/file.gguf)."""

    a = str(requested or "").strip().lower()
    b = str(served or "").strip().lower()
    if not a or not b:
        return False
    if a == b:
        return True
    if "/" in a and a.split("/", 1)[1] == b:
        return True
    if "/" in b and b.split("/", 1)[1] == a:
        return True
    return _model_id_tail(a) == _model_id_tail(b)


def responses_tools(chat_tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert Chat Completions function tools to Responses API tools."""

    converted = []
    for tool in chat_tools:
        if tool.get("type") != "function" or not isinstance(tool.get("function"), dict):
            raise ValueError(f"unsupported tool schema: {tool!r}")
        function = tool["function"]
        converted.append(
            {
                "type": "function",
                "name": function["name"],
                "description": function.get("description", ""),
                "parameters": function.get(
                    "parameters",
                    {"type": "object", "properties": {}},
                ),
            }
        )
    return converted


def _get(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _reasoning_text(response: Any) -> str:
    parts = []
    for item in _get(response, "output", []) or []:
        if _get(item, "type") != "reasoning":
            continue
        for summary in _get(item, "summary", []) or []:
            text = _get(summary, "text")
            if text:
                parts.append(str(text))
    return "\n".join(parts)


def _plain(obj: Any, *, preserve_none: bool = False) -> Any:
    """Convert SDK objects (pydantic models, namespaces) to plain JSON data."""

    if isinstance(obj, dict):
        return {str(key): _plain(value, preserve_none=preserve_none) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain(value, preserve_none=preserve_none) for value in obj]
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    dump = getattr(obj, "model_dump", None)
    if callable(dump):
        return _plain(dump(exclude_none=not preserve_none, mode="json"), preserve_none=preserve_none)
    if hasattr(obj, "__dict__"):
        return {
            str(key): _plain(value, preserve_none=preserve_none)
            for key, value in vars(obj).items()
            if (preserve_none or value is not None) and not str(key).startswith("_")
        }
    return str(obj)


def _output_items(response: Any) -> list[dict[str, Any]]:
    items = []
    for item in _get(response, "output", []) or []:
        plain = _plain(item)
        if isinstance(plain, dict):
            items.append(plain)
    return items


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _parse_usage(raw_usage: Any) -> Usage:
    output_details = _get(raw_usage, "output_tokens_details")
    input_details = _get(raw_usage, "input_tokens_details")
    return Usage(
        prompt_tokens=int(_get(raw_usage, "input_tokens", 0) or 0),
        completion_tokens=int(_get(raw_usage, "output_tokens", 0) or 0),
        reasoning_tokens=int(_get(output_details, "reasoning_tokens", 0) or 0),
        cached_tokens=int(_get(input_details, "cached_tokens", 0) or 0),
        cache_write_tokens=int(_get(input_details, "cache_write_tokens", 0) or 0),
    )


def _is_auth_error(exc: BaseException) -> bool:
    status = getattr(exc, "status_code", None)
    if status in (401, 403):
        return True
    try:
        from openai import AuthenticationError, PermissionDeniedError
    except ImportError:
        return False
    return isinstance(exc, (AuthenticationError, PermissionDeniedError))


# LM Studio rejects an oversize prompt with HTTP 500 whose message wraps the
# engine's 400 (type exceed_context_size_error, "request (N tokens) exceeds
# the available context size (M tokens)"); see
# docs/experiments/local_serving_parity.md. These markers are accepted on
# any status so the overflow backstop fires locally too.
LM_STUDIO_OVERFLOW_MARKERS = (
    "exceeds the available context size",
    "exceed_context_size_error",
)


def _is_context_overflow(exc: BaseException) -> bool:
    """A 400 whose message says the input exceeded the model's context, or
    an LM Studio context rejection on any status."""

    text = str(exc).lower()
    body = getattr(exc, "body", None)
    if body is not None:
        text = f"{text} {str(body).lower()}"
    if any(marker in text for marker in LM_STUDIO_OVERFLOW_MARKERS):
        return True
    status = getattr(exc, "status_code", None)
    if status != 400:
        return False
    code = getattr(exc, "code", None)
    if code is None:
        body = getattr(exc, "body", None)
        if isinstance(body, dict):
            code = body.get("code") or (body.get("error") or {}).get("code")
    if str(code or "") == "context_length_exceeded":
        return True
    text = str(exc).lower()
    if "context_length_exceeded" in text or "exceeds the context window" in text:
        return True
    return "context" in text and (
        "length" in text or "too long" in text or "maximum" in text
    )


class LmStudioProvider:
    name = "lm-studio"

    def __init__(self, client: Any, model: str):
        self.client = client
        self.model = model

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                timeout=timeout_seconds,
            )
        except (TimeoutError, OSError) as exc:
            raise ProviderRequestError(str(exc)) from exc
        except Exception as exc:
            try:
                from openai import APIError
            except ImportError:
                APIError = ()  # type: ignore[assignment]
            if APIError and isinstance(exc, APIError):
                raise ProviderRequestError(str(exc)) from exc
            raise
        message = response.choices[0].message
        calls = [
            ToolCall(
                id=call.id,
                function=FunctionCall(
                    name=call.function.name,
                    arguments=call.function.arguments,
                ),
            )
            for call in (message.tool_calls or [])
        ]
        raw_usage = response.usage
        usage = Usage(
            prompt_tokens=int(_get(raw_usage, "prompt_tokens", 0) or 0),
            completion_tokens=int(_get(raw_usage, "completion_tokens", 0) or 0),
        )
        return ProviderResponse(
            content=message.content or "",
            tool_calls=calls,
            usage=usage,
            provider_response_id=_get(response, "id"),
            served_model=_get(response, "model"),
            request_meta={
                "conversation_mode": "chat_completions",
                "cache_mode": "off",
                "store": None,
                "reasoning_replay": None,
                "prompt_cache_key": None,
                "previous_response_id": None,
                "previous_response_id_sent": False,
                "conversation_reset": False,
                "input_items": len(messages),
                "input_chars": len(_canonical_json(messages)),
                "input_sha256": _sha256(_canonical_json(messages)),
                "history_items": 0,
                "tools_sha256": _sha256(_canonical_json(tools)),
                "client_created": False,
                "token_age_s": None,
            },
        )

    def record_tool_output(self, call_id: str, output: str) -> None:
        del call_id, output

    def close(self) -> None:
        close = getattr(self.client, "close", None)
        if callable(close):
            close()


# --------------------------------------------------------------------------- #
# Jev (TypeSafe) typed-judgment controller
# --------------------------------------------------------------------------- #

JEV_BASE_URL = "https://api.typesafe.ai/v1"
JEV_DEFAULT_MODEL = "jev-latest"
JEV_ROUTE_RETARGET_MODES = ("never", "legacy-running")
# The published ChoiceQuestion schema has no maxProperties constraint. Keep the
# whole enumerated action set by default; an explicit lower diagnostic limit
# fails the request instead of changing the choice set.
JEV_MAX_OPTIONS: int | None = None

# Which subsystem a raw resource ultimately feeds, for readable option labels
# (GeothermalOre -> HeatCell -> thermal; CryoCrystal -> FuelRod -> power;
# XenofloraSample -> FilterCompound -> biofilter).
_JEV_RESOURCE_SUBSYSTEM = {
    "GeothermalOre": "thermal",
    "CryoCrystal": "power",
    "XenofloraSample": "biofilter",
}

_JEV_ITEM_SUBSYSTEM = {
    **_JEV_RESOURCE_SUBSYSTEM,
    "HeatCell": "thermal",
    "FuelRod": "power",
    "FilterCompound": "biofilter",
}

_JEV_RAW_TO_GOOD = {
    "GeothermalOre": "HeatCell",
    "CryoCrystal": "FuelRod",
    "XenofloraSample": "FilterCompound",
}

_JEV_INSTRUCTIONS = (
    "You control one scientist keeping an outpost alive. Its three subsystems "
    "(thermal, power, biofilter) each drain every tick and the episode ends if "
    "one stays empty too long, so keep the subsystem with the lowest buffer "
    "supplied. The work loop is: gather a raw resource, process it into a good, "
    "then deposit the good at the outpost (target 0) to refill that subsystem's "
    "buffer. Choose the single best next action from the options: prefer "
    "processing then depositing to refill the most depleted subsystem, gather "
    "when inventory lacks what the low subsystem needs, and move to reach a "
    "needed resource. Under a stopped clock, advance the clock when no useful "
    "command is available so in-flight work can finish."
)


def _jev_round(value: Any, ndigits: int = 2) -> Any:
    if isinstance(value, bool) or value is None or isinstance(value, int):
        return value
    if isinstance(value, float):
        return round(value, ndigits)
    return value


def _jev_latest_observation(messages: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The most recent tool-message observation in the conversation, or None.

    Reverse-scans for a role:"tool" message whose content is the JSON
    observation (has "agent" and "available_actions"); skips get_rules prose and
    the ACTION HISTORY / STATE SNAPSHOT / Continue side-channel user messages.
    """
    for message in reversed(messages):
        if message.get("role") != "tool":
            continue
        content = message.get("content")
        if not isinstance(content, str):
            content = _canonical_json(content) if content is not None else ""
        text = content.lstrip()
        if not text.startswith("{"):
            continue
        try:
            obj = json.loads(content)
        except (ValueError, TypeError):
            continue
        if isinstance(obj, dict) and "agent" in obj and "available_actions" in obj:
            return obj
    return None


def _jev_enumerate_actions(
    obs: dict[str, Any],
    tool_names: set[str],
    clock_stopped: bool,
    max_options: int | None,
    *,
    route_retarget_mode: str = "never",
) -> list[tuple[int, str, str, str, dict[str, Any]]]:
    """Legal, fully-argumented actions for the observed scientist this turn.

    Returns (priority, label, description, tool_name, args) tuples. Every option
    is drawn from the current observation, so no illegal action or unfillable
    argument is ever offered; clock tools appear only when present in tool_names.
    """
    agent = obs.get("agent") or {}
    aid = int(agent.get("id", 0) or 0)
    aa = obs.get("available_actions") or {}
    loc_kind = (agent.get("location") or {}).get("kind")
    on_route = loc_kind == "on_route"
    opts: list[tuple[int, str, str, str, dict[str, Any]]] = []

    inventory_by_slot = {
        int(item["slot"]): item
        for item in (agent.get("inventory") or [])
        if item.get("slot") is not None
    }

    if "process" in tool_names:
        for pt in aa.get("can_process") or []:
            station = pt.get("station_id")
            if station is None:
                continue
            for slot in pt.get("processable_inventory_slots") or []:
                item = inventory_by_slot.get(int(slot), {})
                raw = item.get("item")
                good = _JEV_RAW_TO_GOOD.get(raw, "processed good")
                subsystem = _JEV_ITEM_SUBSYSTEM.get(raw, "unknown subsystem")
                opts.append((
                    0, f"process_s{slot}_st{station}",
                    f"Process slot {slot}: {raw or 'raw resource'} -> {good} "
                    f"at station {station}; {good} feeds {subsystem}",
                    "process",
                    {"agent_id": aid, "input_slot": int(slot), "station": int(station)},
                ))

    if "deposit" in tool_names:
        for dt in sorted(aa.get("can_deposit") or [],
                         key=lambda d: d.get("target_id", 9)):
            tid = dt.get("target_id")
            ttype = dt.get("target_type")
            if tid is None:
                continue
            for slot in dt.get("depositable_inventory_slots") or []:
                item = inventory_by_slot.get(int(slot), {})
                item_name = item.get("item") or "processed good"
                subsystem = _JEV_ITEM_SUBSYSTEM.get(item_name, "unknown subsystem")
                tail = (" -> refills a subsystem buffer" if tid == 0
                        else " (stockpile only)")
                opts.append((
                    1, f"deposit_s{slot}_t{tid}",
                    f"Deposit slot {slot} ({item_name}, feeds {subsystem}) into "
                    f"{ttype} (target {tid}){tail}",
                    "deposit",
                    {"agent_id": aid, "target": int(tid), "slot": int(slot)},
                ))

    if "gather" in tool_names:
        for g in aa.get("can_gather") or []:
            node = g.get("node_id")
            if node is None:
                continue
            rtype = g.get("resource_type")
            sub = _JEV_RESOURCE_SUBSYSTEM.get(rtype, "?")
            opts.append((
                2, f"gather_n{node}",
                f"Gather {rtype} from node {node} "
                f"(qty {_jev_round(g.get('estimated_quantity'))}, "
                f"qual {_jev_round(g.get('estimated_quality'))}) -> feeds {sub}",
                "gather",
                {"agent_id": aid, "resource_node": int(node)},
            ))

    # Movement continues without another command. Hide Move while on a route by
    # default so a judgment cannot silently replace the destination. The old
    # behavior remains available as an explicit integration ablation.
    offer_move = not on_route or (
        route_retarget_mode == "legacy-running" and not clock_stopped
    )
    if "move_to" in tool_names and aa.get("can_move") and offer_move:
        cur_zone = (agent.get("location") or {}).get("zone_id")
        for zone in obs.get("world") or []:
            zid = zone.get("zone_id")
            if zid is None or zid == cur_zone:
                continue
            kinds = sorted({
                r.get("type") for r in (zone.get("resources") or [])
                if r.get("accessible")
            } - {None})
            # Zone 0 is the outpost: its station processes raw resources and a
            # deposit there refills the subsystem buffers. It carries no
            # resources, so it must still be offered as a move target or the
            # gather -> process -> deposit loop cannot be completed once a
            # scientist is out in the field. Resource zones are offered by their
            # accessible kinds; any other empty zone is deprioritized so the
            # option cap drops it before the outpost or a resource zone.
            if zid == 0:
                what, prio = "outpost: process at its station and deposit here", 3
            elif kinds:
                what, prio = ", ".join(kinds), 3
            else:
                what, prio = "no accessible resources", 6
            opts.append((
                prio, f"move_z{zid}",
                f"Move to zone {zid} ({what})",
                "move_to",
                {"agent_id": aid, "target_zone": int(zid)},
            ))

    if "repel" in tool_names and aa.get("can_repel"):
        zone = agent.get("zone")
        if zone is not None:
            opts.append((
                2, f"repel_z{zone}",
                f"Repel the leviathan in zone {zone}",
                "repel", {"agent_id": aid, "zone": int(zone)},
            ))

    if "observe" in tool_names:
        for mate in obs.get("team") or []:
            oid = mate.get("agent_id")
            if oid is None or int(oid) == aid:
                continue
            opts.append((
                4, f"observe_a{oid}",
                f"Switch attention to scientist {oid} "
                f"(zone {mate.get('zone')}, energy {_jev_round(mate.get('energy'))}, "
                f"{mate.get('action')})",
                "observe", {"agent_id": int(oid)},
            ))

    if clock_stopped and "advance_ticks" in tool_names:
        opts.append((
            5, "advance_10",
            "Advance the paused clock 10 ticks so in-flight work progresses",
            "advance_ticks", {"ticks": 10, "agent_id": aid},
        ))
    if clock_stopped and "wait_for" in tool_names:
        # When the scientist is mid-trip, finishing it is the productive move,
        # so wait_for leads the options; otherwise it is a low-priority filler.
        wait_prio = 0 if on_route else 5
        opts.append((
            wait_prio, f"wait_a{aid}",
            (f"Advance until scientist {aid} finishes travelling"
             if on_route
             else f"Advance until scientist {aid}'s current action resolves"),
            "wait_for", {"agent_id": aid},
        ))

    opts.sort(key=lambda o: (o[0], o[1]))
    if max_options is not None and len(opts) > max_options:
        raise ProviderRequestError(
            f"Jev action set has {len(opts)} legal actions, exceeding the "
            f"configured limit {max_options}; refusing to drop legal actions"
        )
    return opts


def _jev_state_digest(
    obs: dict[str, Any],
    clock_stopped: bool,
    options: list[tuple[int, str, str, str, dict[str, Any]]],
) -> str:
    """A compact, deterministic state string for Jev to judge the options
    against. World state only; the options are also passed as Choice criteria."""
    agent = obs.get("agent") or {}
    base = obs.get("base") or {}
    subs = base.get("subsystems") or {}

    def sub_line(name: str) -> dict[str, Any]:
        s = subs.get(name) or {}
        buf, cap = s.get("buffer"), s.get("buffer_max")
        fill = (buf / cap) if (isinstance(buf, (int, float))
                               and isinstance(cap, (int, float)) and cap) else None
        return {
            "buffer": _jev_round(buf), "max": _jev_round(cap),
            "fill": _jev_round(fill), "status": s.get("status"),
            "operational": s.get("operational"),
        }

    inventory = [
        {"slot": i.get("slot"), "item": i.get("item"), "qty": i.get("quantity"),
         "feeds": _JEV_ITEM_SUBSYSTEM.get(i.get("item"))}
        for i in (agent.get("inventory") or []) if i.get("item")
    ]
    location = agent.get("location") or {}
    last_action = agent.get("last_action_outcome") or {}
    digest = {
        "tick": obs.get("tick"),
        "clock": "stopped" if clock_stopped else "running",
        "integrity": _jev_round(base.get("integrity")),
        "subsystems": {n: sub_line(n) for n in ("thermal", "power", "biofilter")},
        "scientist": {
            "id": agent.get("id"),
            "location": {
                "kind": location.get("kind"),
                "zone_id": location.get("zone_id"),
                "route_id": location.get("route_id"),
                "progress": _jev_round(location.get("progress")),
                "heading_to_zone": location.get("heading_to_zone"),
                "commanded_target_zone": location.get("commanded_target_zone"),
            },
            "energy": _jev_round(agent.get("energy")),
            "inventory": inventory,
            "current_action": {
                "result": last_action.get("result"),
                "action_submitted": last_action.get("action_submitted"),
                "action_executed": last_action.get("action_executed"),
                "is_current": last_action.get("is_current"),
            },
        },
        "team": [
            {"id": t.get("agent_id"), "zone": t.get("zone"),
             "energy": _jev_round(t.get("energy")), "action": t.get("action")}
            for t in (obs.get("team") or [])
        ],
        "actions": [{"label": label, "what": desc}
                    for (_p, label, desc, _t, _a) in options],
    }
    return json.dumps(digest, sort_keys=True, separators=(",", ":"))


def _jev_validate_payload(
    payload: Any,
    labels: list[str],
) -> tuple[str, float, dict[str, float], str, Usage]:
    """Validate the documented /v1/systemone response without guessing.

    A malformed or unmappable judgment is an integration failure. It must not
    be converted into a legal action, because that would contaminate the
    controller's measured behavior with an adapter policy.
    """
    if not isinstance(payload, dict):
        raise ProviderRequestError("jev invalid response: top level is not an object")
    served_model = payload.get("model")
    if not isinstance(served_model, str) or not served_model.strip():
        raise ProviderRequestError("jev invalid response: missing returned model")
    answer = (payload.get("answers") or {}).get("action")
    if not isinstance(answer, dict) or answer.get("type") != "choice":
        raise ProviderRequestError("jev invalid response: action is not a ChoiceAnswer")
    choice = answer.get("choice")
    if choice not in labels:
        raise ProviderRequestError(
            f"jev invalid response: choice {choice!r} is not an offered action"
        )
    confidence = answer.get("confidence")
    if (isinstance(confidence, bool) or not isinstance(confidence, (int, float))
            or not math.isfinite(float(confidence))
            or not 0.0 <= float(confidence) <= 1.0):
        raise ProviderRequestError("jev invalid response: confidence must be in [0, 1]")
    raw_probabilities = answer.get("probabilities")
    if not isinstance(raw_probabilities, dict) or set(raw_probabilities) != set(labels):
        raise ProviderRequestError(
            "jev invalid response: probabilities must cover exactly the offered actions"
        )
    probabilities: dict[str, float] = {}
    for label, value in raw_probabilities.items():
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(float(value)) or not 0.0 <= float(value) <= 1.0):
            raise ProviderRequestError(
                f"jev invalid response: probability for {label!r} is outside [0, 1]"
            )
        probabilities[label] = float(value)
    if not math.isclose(sum(probabilities.values()), 1.0, abs_tol=0.02):
        raise ProviderRequestError("jev invalid response: probabilities do not sum to 1")
    usage = payload.get("usage")
    if not isinstance(usage, dict):
        raise ProviderRequestError("jev invalid response: missing usage")
    token_values = []
    for field_name in ("input_tokens", "output_tokens"):
        value = usage.get(field_name)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ProviderRequestError(
                f"jev invalid response: usage.{field_name} must be a nonnegative integer"
            )
        token_values.append(value)
    return (
        str(choice), float(confidence), probabilities, served_model,
        Usage(prompt_tokens=token_values[0], completion_tokens=token_values[1]),
    )


class JevProvider:
    """TypeSafe 'Jev' typed-judgment model driven as a Thaw controller.

    Jev answers Choice/Noul/Score judgments, not tool calls. Each turn this
    provider reads the latest observation from `messages`, enumerates the legal
    fully-argumented actions for the observed scientist, poses a single Choice,
    and maps the returned typed choice to exactly one ToolCall. The API's
    published schema says this choice is the probability argmax, but the live
    service can disagree with its rounded probability map. The adapter executes
    the explicit choice and records that semantic contract anomaly rather than
    substituting its own action. The agent loop's clock,
    latency and one-call-per-turn machinery is reused unchanged. The API key is
    read from the TYPESAFE_API_KEY environment variable and never logged.
    """

    name = "jev"

    def __init__(
        self,
        *,
        model: str = JEV_DEFAULT_MODEL,
        api_key: str | None = None,
        base_url: str = JEV_BASE_URL,
        timeout_seconds: float = 60.0,
        max_options: int | None = JEV_MAX_OPTIONS,
        route_retarget_mode: str = "never",
        policy: str = "api",
        policy_seed: int = 0,
        session: Any = None,
    ):
        import os

        self.model = model or JEV_DEFAULT_MODEL
        if policy not in {"api", "first", "uniform"}:
            raise ProviderRequestError("Jev policy must be api, first, or uniform")
        self._policy = policy
        self._rng = random.Random(policy_seed)
        self.base_url = base_url
        self._endpoint = base_url.rstrip("/") + "/systemone"
        self._api_key = api_key or os.environ.get("TYPESAFE_API_KEY")
        if self._policy == "api" and not self._api_key:
            raise ProviderRequestError(
                "TYPESAFE_API_KEY is not set; JevProvider reads the key from the "
                "environment (never pass it on the command line)."
            )
        self._timeout = timeout_seconds
        if max_options is not None and max_options < 1:
            raise ProviderRequestError("Jev max_options must be positive when set")
        self._max_options = max_options
        if route_retarget_mode not in JEV_ROUTE_RETARGET_MODES:
            raise ProviderRequestError(
                f"Jev route_retarget_mode must be one of {JEV_ROUTE_RETARGET_MODES}"
            )
        self._route_retarget_mode = route_retarget_mode
        self._served_model: str | None = None
        if session is None and self._policy == "api":
            import requests

            session = requests.Session()
        self._session = session

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        del max_output_tokens  # Jev has no output cap.
        tool_names = {
            t.get("function", {}).get("name") for t in tools
            if isinstance(t, dict)
        }
        clock_stopped = "advance_ticks" in tool_names
        obs = _jev_latest_observation(messages)
        if obs is None:
            # No observation yet (first turn): bootstrap without an API call.
            return self._tool_response(
                "observe", {"agent_id": 0},
                content="jev: bootstrap observe(0)",
                usage=Usage(), meta_extra={"jev_bootstrap": True}, served_model=None,
            )

        options = _jev_enumerate_actions(
            obs, tool_names, clock_stopped, self._max_options,
            route_retarget_mode=self._route_retarget_mode,
        )
        if not options:
            raise ProviderRequestError("Jev action set is empty; refusing to invent an action")

        state = _jev_state_digest(obs, clock_stopped, options)
        if self._policy != "api":
            chosen = options[0] if self._policy == "first" else self._rng.choice(options)
            _priority, label, _description, tool_name, args = chosen
            return self._tool_response(
                tool_name,
                args,
                content=f"jev-adapter-{self._policy}: {label}",
                usage=Usage(),
                meta={
                    "jev_policy": self._policy,
                    "jev_choice": label,
                    "jev_route_retarget_mode": self._route_retarget_mode,
                    "n_options": len(options),
                    "n_options_total": len(options),
                },
                served_model=f"adapter-{self._policy}",
            )
        questions = {
            "action": {
                "type": "choice",
                "instructions": _JEV_INSTRUCTIONS,
                "criteria": {label: desc for (_p, label, desc, _t, _a) in options},
            }
        }
        body = {"state": state, "model": self.model, "questions": questions}

        try:
            resp = self._session.post(
                self._endpoint,
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                data=_canonical_json(body),
                timeout=timeout_seconds or self._timeout,
            )
        except Exception as exc:  # transport error (timeout, connection, ...)
            raise ProviderRequestError(f"jev transport error: {exc}") from exc

        status = getattr(resp, "status_code", 200)
        if status != 200:
            snippet = (getattr(resp, "text", "") or "")[:200]
            raise ProviderRequestError(f"jev HTTP {status}: {snippet}")

        try:
            payload = resp.json()
        except Exception as exc:
            raise ProviderRequestError(f"jev bad JSON: {exc}") from exc

        labels = [option[1] for option in options]
        choice, confidence, probabilities, served_model, usage = (
            _jev_validate_payload(payload, labels)
        )
        if self.model.endswith("-latest") and served_model == self.model:
            raise ProviderRequestError(
                "jev returned the floating request alias instead of an exact served version"
            )
        if self._served_model is None:
            self._served_model = served_model
        elif served_model != self._served_model:
            raise ProviderRequestError(
                f"jev returned model changed during the episode: "
                f"{self._served_model!r} -> {served_model!r}"
            )
        request_id = None
        headers = getattr(resp, "headers", None)
        if headers is not None:
            request_id = headers.get("x-typesafe-request-id")

        chosen = options[labels.index(choice)]
        _p, label, _desc, tool_name, args = chosen
        location = (obs.get("agent") or {}).get("location") or {}
        move_retarget = bool(
            tool_name == "move_to"
            and location.get("kind") == "on_route"
            and location.get("commanded_target_zone") != args.get("target_zone")
        )

        meta = {
            "conversation_mode": "stateless_judge",
            "input_items": len(messages),
            "input_chars": len(state),
            "state_sha256": _sha256(state),
            "questions_sha256": _sha256(_canonical_json(questions)),
            "jev_choice": label,
            "jev_confidence": confidence,
            "jev_probabilities": probabilities,
            "jev_choice_argmax_delta": (
                max(probabilities.values()) - probabilities[choice]
            ),
            "jev_choice_matches_argmax": math.isclose(
                probabilities[choice], max(probabilities.values()), abs_tol=1e-6
            ),
            "jev_requested_model": self.model,
            "jev_served_model": served_model,
            "jev_request_id": request_id,
            "jev_response_valid": True,
            "jev_route_retarget_mode": self._route_retarget_mode,
            "jev_move_retarget": move_retarget,
            "n_options": len(options),
            "n_options_total": len(options),
        }
        content = f"jev: {label}"
        if isinstance(confidence, (int, float)):
            content += f" p={confidence:.2f}"
        return self._tool_response(
            tool_name, args,
            content=content,
            usage=usage,
            provider_response_id=request_id,
            meta=meta,
            served_model=served_model,
        )

    def _tool_response(
        self,
        tool_name: str,
        args: dict[str, Any],
        *,
        content: str = "",
        usage: Usage,
        provider_response_id: str | None = None,
        meta: dict[str, Any] | None = None,
        meta_extra: dict[str, Any] | None = None,
        served_model: str | None = None,
    ) -> ProviderResponse:
        call = ToolCall(
            id=uuid.uuid4().hex,
            function=FunctionCall(
                name=tool_name, arguments=json.dumps(args, sort_keys=True)),
        )
        request_meta: dict[str, Any] = {"conversation_mode": "stateless_judge"}
        if meta:
            request_meta.update(meta)
        if meta_extra:
            request_meta.update(meta_extra)
        return ProviderResponse(
            content=content,
            tool_calls=[call],
            usage=usage,
            provider_response_id=provider_response_id or uuid.uuid4().hex,
            served_model=served_model,
            output_status="completed",
            request_meta=request_meta,
        )

    def record_tool_output(self, call_id: str, output: str) -> None:
        del call_id, output  # stateless: the observation is re-read from messages

    def close(self) -> None:
        close = getattr(self._session, "close", None)
        if callable(close):
            close()


# Mantle refuses requests over the account's per-minute token quota with a
# 429. With many episodes sharing one quota these come in bursts, so the
# request is resent with a jittered backoff capped at 60 s, for at most about
# fifteen minutes in total.
_MANTLE_RATE_LIMIT_RETRIES = 20
# Its own generator, so backoff jitter never draws from the global stream.
_BACKOFF_RNG = random.Random()


def _is_rate_limited(exc: BaseException) -> bool:
    status = getattr(exc, "status_code", None)
    return status == 429 or "rate_limit_exceeded" in str(exc)


def _rate_limit_backoff(attempt: int) -> float:
    return min(60.0, 2.0 * (2 ** (attempt - 1))) * _BACKOFF_RNG.uniform(0.5, 1.0)


class MantleProvider:
    """Responses API adapter with chained and stateless conversation modes.

    chained: the server holds the conversation via previous_response_id and
    only a small delta is sent per turn (the historical instrument).

    stateless: the provider keeps the items since the last reset locally and
    sends [developer instructions] + history + turn items on every call, so
    the whole prefix is cache-eligible. The model sees exactly the sequence
    the server would hold in chained mode: the same outputs, the same
    untruncated tool results, the same checkpoint text at reset. This method
    must never read tool or assistant messages out of ``messages``; tool
    results only enter through record_tool_output.
    """

    name = "mantle"

    def __init__(
        self,
        *,
        model: str,
        profile: str,
        region: str = "us-east-2",
        effort: str = "low",
        max_output_tokens: int = 512,
        timeout_seconds: float = 180.0,
        reset_interval: int = 8,
        tool_choice: str = "auto",
        client_factory: Callable[[], Any] | None = None,
        conversation_mode: str = "chained",
        cache_mode: str = "off",
        cache_ttl: str = "30m",
        prompt_cache_key: str | None = None,
        reasoning_replay: str = "by_id",
        dump_input: bool = False,
        compaction_mode: str | None = None,
        context_budget_tokens: int = DEFAULT_CONTEXT_BUDGET_TOKENS,
        endpoint: str = DEFAULT_ENDPOINT,
        base_url: str | None = None,
        api_key: str = DEFAULT_LOCAL_API_KEY,
        send_prompt_cache_key: bool | None = None,
        summary_max_output_tokens: int = SUMMARY_MAX_OUTPUT_TOKENS,
        usage_free: bool = False,
        request_allowance_usd: float | None = None,
        settle_request_usage: bool = False,
        capture_sdk_requests: bool = False,
    ):
        if endpoint not in ENDPOINTS:
            raise ValueError(f"unknown endpoint: {endpoint!r}")
        if int(summary_max_output_tokens) <= 0:
            raise ValueError(
                f"summary_max_output_tokens must be positive; got {summary_max_output_tokens!r}"
            )
        if conversation_mode not in CONVERSATION_MODES:
            raise ValueError(f"unknown conversation_mode: {conversation_mode!r}")
        if cache_mode not in CACHE_MODES:
            raise ValueError(f"unknown cache_mode: {cache_mode!r}")
        if reasoning_replay not in REASONING_REPLAY_MODES:
            raise ValueError(f"unknown reasoning_replay: {reasoning_replay!r}")
        if reasoning_replay == "none" and conversation_mode != "stateless":
            raise ValueError(
                "reasoning_replay='none' requires conversation_mode='stateless' "
                "(the chained mode never replays items itself)"
            )
        if endpoint == "openai-compatible" and cache_mode == "explicit":
            raise ValueError(
                "cache_mode='explicit' is Bedrock-specific (prompt_cache_breakpoint "
                "annotations and prompt_cache_options); use 'implicit' or 'off' "
                "with endpoint='openai-compatible'"
            )
        if cache_mode == "explicit" and conversation_mode == "chained":
            raise ValueError(
                "explicit cache mode requires conversation_mode='stateless' "
                "(breakpoints attach to input_text blocks, which the chained "
                "delta does not carry)"
            )
        if compaction_mode is None:
            compaction_mode = (
                DEFAULT_COMPACTION_MODE if conversation_mode == "stateless" else "turns"
            )
        if compaction_mode not in COMPACTION_MODES:
            raise ValueError(f"unknown compaction_mode: {compaction_mode!r}")
        if compaction_mode == "tokens" and conversation_mode != "stateless":
            raise ValueError(
                "compaction_mode='tokens' requires conversation_mode='stateless' "
                "(the chained mode has no local history to compact)"
            )
        budget = int(context_budget_tokens)
        max_budget = CONTEXT_PRICING_TIER_TOKENS - CONTEXT_BUDGET_SLACK_TOKENS
        if not (MIN_CONTEXT_BUDGET_TOKENS < budget <= max_budget):
            raise ValueError(
                f"context_budget_tokens must be above {MIN_CONTEXT_BUDGET_TOKENS} "
                f"and at most {max_budget} (the {CONTEXT_PRICING_TIER_TOKENS} "
                f"long-context pricing tier minus {CONTEXT_BUDGET_SLACK_TOKENS} "
                f"tokens of slack for one turn plus the summary request); got {budget}"
            )
        self.compaction_mode = compaction_mode
        self.context_budget_tokens = budget
        # A scripted seat's provider: the client behind it calls no model and
        # reports no usage. Neither compaction mode runs (no summary call, no
        # turn-count reset), a missing usage.input_tokens is not an error, and
        # the stateless window keeps only the last turn.
        self.usage_free = bool(usage_free)
        self.endpoint = endpoint
        if endpoint == "openai-compatible":
            self.base_url = base_url or DEFAULT_LOCAL_BASE_URL
        else:
            # The Bedrock endpoint is fixed by the region. A base_url here is
            # a misconfiguration (it would be recorded as the request host
            # while the client still went to Bedrock), so it is refused.
            if base_url:
                raise ValueError(
                    "base_url applies to endpoint='openai-compatible' only; "
                    "endpoint='mantle' always sends to "
                    + MANTLE_BASE_URL.format(region=region)
                )
            self.base_url = MANTLE_BASE_URL.format(region=region)
        self._api_key = api_key
        # prompt_cache_key is a Bedrock/OpenAI routing hint. Local servers may
        # reject unknown parameters, so it is off by default off Bedrock and
        # switched on only after the parity probe shows it is accepted.
        self.send_prompt_cache_key = (
            (endpoint == "mantle") if send_prompt_cache_key is None
            else bool(send_prompt_cache_key)
        )
        self.model = model
        if request_allowance_usd is not None and (
                conversation_mode != "stateless" or reasoning_replay != "by_id"):
            raise ValueError("request allowance requires stateless history with by-ID reasoning replay")
        if settle_request_usage and request_allowance_usd is None:
            raise ValueError("settling request usage requires a request allowance")
        if capture_sdk_requests and request_allowance_usd is None:
            raise ValueError("SDK capture requires a guarded request allowance")
        self.request_allowance = (RequestAllowance(request_allowance_usd, price_for(model),
                                                   settle_request_usage=settle_request_usage)
                                  if request_allowance_usd is not None and not usage_free else None)
        self.capture_sdk_requests = bool(capture_sdk_requests) and not usage_free
        self.profile = profile
        self.region = region
        self.effort = effort
        self.max_output_tokens = max_output_tokens
        # Output cap of the compaction summary call. A thinking model at high
        # effort spends reasoning tokens before it writes the summary text,
        # so the local runner may need this above the Bedrock default.
        self.summary_max_output_tokens = int(summary_max_output_tokens)
        self.timeout_seconds = timeout_seconds
        self.reset_interval = max(1, int(reset_interval))
        self.tool_choice = tool_choice
        self.conversation_mode = conversation_mode
        self.cache_mode = cache_mode
        self.cache_ttl = cache_ttl
        self.reasoning_replay = reasoning_replay
        self.dump_input = bool(dump_input)
        if cache_mode == "off":
            self.prompt_cache_key: str | None = prompt_cache_key
        else:
            self.prompt_cache_key = prompt_cache_key or (
                f"{model}:{uuid.uuid4().hex[:8]}"
            )
        self._client_factory = client_factory
        self._client_obj: Any = None
        self._token_minted_at: float | None = None
        self._previous_response_id: str | None = None
        self._pending_outputs: list[dict[str, str]] = []
        self._instructions: str | None = None
        self._turns_since_reset = 0
        self._reset_next = False
        self._history: list[dict[str, Any]] = []
        self._started = False
        self._compact_next = False
        self._last_prompt_tokens: int | None = None
        self._compaction_count = 0
        self.last_previous_response_id_sent: bool | None = None
        self.last_conversation_reset: bool | None = None

    # -- client lifecycle -------------------------------------------------

    def _token_age(self) -> float | None:
        if self._token_minted_at is None:
            return None
        return time.monotonic() - self._token_minted_at

    def _client(self) -> tuple[Any, bool]:
        """Return (client, created). One client and one bearer per provider."""

        age = self._token_age()
        if self._client_obj is not None and (age is None or age < TOKEN_MAX_AGE_SECONDS):
            return self._client_obj, False
        self._close_client()
        if self._client_factory is not None:
            self._client_obj = self._client_factory()
            self._token_minted_at = None
        elif self.endpoint == "openai-compatible":
            self._client_obj = build_openai_compatible_client(
                self.base_url,
                self._api_key,
                timeout_seconds=self.timeout_seconds,
            )
            self._token_minted_at = None
        else:
            self._client_obj = make_mantle_client(
                self.region,
                self.profile,
                timeout_seconds=self.timeout_seconds,
            )
            self._token_minted_at = time.monotonic()
        return self._client_obj, True

    def _close_client(self) -> None:
        client = self._client_obj
        self._client_obj = None
        self._token_minted_at = None
        if client is None:
            return
        close = getattr(client, "close", None)
        if callable(close):
            close()

    def close(self) -> None:
        self._close_client()

    # -- conversation bookkeeping ----------------------------------------

    def record_tool_output(self, call_id: str, output: str) -> None:
        self._pending_outputs.append(
            {
                "type": "function_call_output",
                "call_id": call_id,
                "output": output,
            }
        )

    @staticmethod
    def _last_user_text(messages: list[dict[str, Any]]) -> str:
        for message in reversed(messages):
            if message.get("role") == "user" and not _is_side_channel_user(message):
                return str(message.get("content") or "")
        return ""

    def _initial_input(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        system_parts = [
            str(message.get("content") or "")
            for message in messages
            if message.get("role") == "system"
        ]
        self._instructions = "\n\n".join(part for part in system_parts if part)
        user_parts = [
            {
                "role": "user",
                "content": str(message.get("content") or ""),
            }
            for message in messages
            if message.get("role") == "user" and not _is_side_channel_user(message)
        ]
        return user_parts or [{"role": "user", "content": "Choose one tool call."}]

    def _continuation_input(
        self,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = list(self._pending_outputs)
        user_text = self._last_user_text(messages)
        if user_text:
            items.append({"role": "user", "content": user_text})
        if not items:
            items.append({"role": "user", "content": "Choose one tool call."})
        return items

    def _checkpoint_input(
        self,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        summary = ""
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith("ACTION HISTORY"):
                summary = content
                break
        outputs = "\n\n".join(
            f"LAST TOOL RESULT:\n{item['output']}" for item in self._pending_outputs
        )
        last_user = self._last_user_text(messages)
        content = "\n\n".join(
            part
            for part in (
                "Conversation checkpoint. Continue controlling the same episode.",
                summary,
                outputs,
                last_user,
            )
            if part
        )
        return [{"role": "user", "content": content}]

    @staticmethod
    def _state_snapshot(messages: list[dict[str, Any]]) -> str:
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith(
                STATE_SNAPSHOT_PREFIX
            ):
                return content[len(STATE_SNAPSHOT_PREFIX):].strip()
        return ""

    @staticmethod
    def _snapshot_tick(snapshot: str) -> Any:
        if not snapshot:
            return None
        try:
            data = json.loads(snapshot)
        except ValueError:
            return None
        return data.get("tick") if isinstance(data, dict) else None

    def _compaction_input(
        self,
        messages: list[dict[str, Any]],
        summary: str,
        index: int,
    ) -> list[dict[str, Any]]:
        """The single user item that replaces the history at compaction."""

        action_history = ""
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith("ACTION HISTORY"):
                action_history = content
                break
        snapshot = self._state_snapshot(messages)
        tick = self._snapshot_tick(snapshot)
        preamble = COMPACTION_PREAMBLE.format(
            index=index, tick=(f" at tick {tick}" if tick is not None else "")
        )
        outputs = "\n\n".join(
            f"LAST TOOL RESULT:\n{item['output']}" for item in self._pending_outputs
        )
        last_user = self._last_user_text(messages)
        parts = [
            preamble,
            "Your own summary of play so far:\n" + (summary or SUMMARY_FALLBACK),
            ("Current state snapshot:\n" + snapshot) if snapshot else "",
            ("Recent actions:\n" + action_history) if action_history else "",
            outputs,
            last_user,
        ]
        return [{"role": "user", "content": "\n\n".join(part for part in parts if part)}]

    def _summary_call(
        self,
        timeout_seconds: float | None,
        tools: list[dict[str, Any]],
    ) -> tuple[str, Usage | None, dict[str, Any]]:
        """Ask the model to summarize the current window before compaction.

        The request carries the same tools, tool_choice, and reasoning
        settings as the turn calls and extends the cached prefix ([developer]
        + history) by the pending tool outputs and one user message, so it is
        billed almost entirely as cache reads. The pending outputs must be
        present: the history ends with the model's last function call, and
        the API rejects any request that carries a function call without its
        output ("No tool output found for function call ..."). Its output is
        not appended to the history.
        """

        developer = self._developer_item()
        request = self._block_form({"role": "user", "content": SUMMARY_REQUEST})
        input_items = (
            ([developer] if developer else [])
            + list(self._history)
            + list(self._pending_outputs)
            + [request]
        )
        if self.cache_mode == "explicit":
            wire_input = self._annotate_breakpoints(
                input_items,
                developer_present=developer is not None,
                history_len=len(self._history),
            )
        else:
            wire_input = input_items
        # Every parameter that renders into the prompt prefix must equal the
        # turn call's: measured on Bedrock (2026-09-03), a different
        # tool_choice or reasoning effort re-writes the whole prefix instead
        # of reading it (store does not matter). So the summary request keeps
        # the turn's tool_choice and reasoning and asks for no tool in text;
        # a tool_choice of "required" cannot produce a text summary and falls
        # back to "auto" (accepting the cache miss).
        kwargs: dict[str, Any] = {
            "model": self.model,
            "input": wire_input,
            "tools": tools,
            "tool_choice": "auto" if self.tool_choice == "required" else self.tool_choice,
            "parallel_tool_calls": False,
            "reasoning": (
                {"effort": "none"} if self.effort == "none"
                else {"effort": self.effort, "summary": "auto"}
            ),
            "max_output_tokens": self.summary_max_output_tokens,
            "store": False,
        }
        if self.cache_mode != "off" and self.send_prompt_cache_key:
            kwargs["prompt_cache_key"] = self.prompt_cache_key
        if self.cache_mode == "explicit":
            kwargs["extra_body"] = {
                "prompt_cache_options": {"mode": "explicit", "ttl": self.cache_ttl}
            }
        if timeout_seconds is not None:
            kwargs["timeout"] = timeout_seconds
        meta: dict[str, Any] = {
            "summary_input_items": len(wire_input),
            "summary_input_sha256": _sha256(_canonical_json(wire_input)),
        }
        started = time.monotonic()
        started_ns = time.perf_counter_ns() if getattr(self, "capture_sdk_requests", False) else None

        def record_wall():
            if started_ns is not None:
                meta["compaction_wall_ns"] = time.perf_counter_ns() - started_ns
                meta["compaction_wall_ms"] = round(meta["compaction_wall_ns"] / 1e6, 1)
            else:
                meta["compaction_wall_ms"] = round((time.monotonic() - started) * 1000.0, 1)

        try:
            response = self._send(kwargs, meta, allow_overflow=False)
        except ProviderRequestError as exc:
            for key in ("request_allowance", "request_allowance_error", *SDK_CAPTURE_FIELDS):
                if key in meta:
                    meta["summary_" + key] = meta.pop(key)
            meta["summary_error"] = str(exc)[:300]
            meta["summary_status"] = "error"
            record_wall()
            LOG.warning(
                "compaction summary call failed (falling back to %r): %s",
                SUMMARY_FALLBACK, exc,
            )
            return SUMMARY_FALLBACK, None, meta
        record_wall()
        for key in ("request_allowance", "request_allowance_error", *SDK_CAPTURE_FIELDS):
            if key in meta:
                meta["summary_" + key] = meta.pop(key)
        # An incomplete summary (output cap) is used as written but flagged so
        # the preflight can count it as a failure.
        meta["summary_status"] = str(_get(response, "status") or "completed")
        text = str(_get(response, "output_text") or "").strip()
        if not text:
            for item in _get(response, "output", []) or []:
                if _get(item, "type") == "message":
                    for block in _get(item, "content", []) or []:
                        block_text = _get(block, "text")
                        if block_text:
                            text = str(block_text).strip()
                            break
                if text:
                    break
        try:
            usage = _parse_usage(_get(response, "usage"))
        except (TypeError, ValueError, OverflowError):
            if self.request_allowance is None:
                raise
            usage = Usage()
        meta["summary_response_id"] = _get(response, "id")
        meta["summary_served_model"] = _get(response, "model")
        if not text:
            called = [
                str(_get(item, "name") or "")
                for item in _get(response, "output", []) or []
                if _get(item, "type") == "function_call"
            ]
            meta["summary_error"] = (
                "summary returned a tool call instead of text: " + ", ".join(called)
                if called else "empty summary output"
            )
            if self.request_allowance is not None:
                self.request_allowance.halted = meta["summary_error"]
                meta["summary_request_allowance_error"] = meta["summary_error"]
        return (text or SUMMARY_FALLBACK), usage, meta

    @staticmethod
    def _block_form(item: dict[str, Any]) -> dict[str, Any]:
        """Render a string-content user item as an input_text block item."""

        if item.get("role") == "user" and isinstance(item.get("content"), str):
            return {
                "role": "user",
                "content": [{"type": "input_text", "text": item["content"]}],
            }
        return item

    def _developer_item(self) -> dict[str, Any] | None:
        if not self._instructions:
            return None
        return {
            "role": "developer",
            "content": [{"type": "input_text", "text": self._instructions}],
        }

    @staticmethod
    def _annotate_breakpoints(
        input_items: list[dict[str, Any]],
        *,
        developer_present: bool,
        history_len: int,
    ) -> list[dict[str, Any]]:
        """Deep-copy and mark cache breakpoints; stored history stays clean."""

        items = copy.deepcopy(input_items)
        marks: list[dict[str, Any]] = []
        offset = 1 if developer_present else 0
        if developer_present and items:
            marks.append(items[0])
        history_end = offset + history_len
        for index in range(history_end - 1, offset - 1, -1):
            if items[index].get("role") == "user":
                marks.append(items[index])
                break
        for index in range(len(items) - 1, history_end - 1, -1):
            if items[index].get("role") == "user":
                marks.append(items[index])
                break
        for item in marks:
            content = item.get("content")
            if isinstance(content, list) and content and isinstance(content[0], dict):
                content[0]["prompt_cache_breakpoint"] = {"mode": "explicit"}
        return items

    # -- request ------------------------------------------------------------

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        stateless = self.conversation_mode == "stateless"
        tokens_mode = stateless and self.compaction_mode == "tokens"
        if stateless:
            started = self._started
        else:
            started = self._previous_response_id is not None
        compaction_used = tokens_mode and started and self._compact_next
        # A usage-free (scripted-seat) provider never resets or compacts.
        reset_used = (
            self._reset_next and not tokens_mode and not self.usage_free
        ) or compaction_used
        previous_response_id_sent = (not stateless) and started and not reset_used
        self.last_previous_response_id_sent = previous_response_id_sent
        self.last_conversation_reset = reset_used
        output_limit = int(max_output_tokens or self.max_output_tokens)
        converted_tools = responses_tools(tools)

        compaction_index: int | None = None
        compaction_tokens_before: int | None = None
        compaction_usage: Usage | None = None
        compaction_summary: str | None = None
        compaction_meta: dict[str, Any] = {}

        def compact() -> list[dict[str, Any]]:
            nonlocal compaction_index, compaction_tokens_before
            nonlocal compaction_usage, compaction_summary, compaction_meta
            compaction_index = self._compaction_count + 1
            compaction_tokens_before = self._last_prompt_tokens
            compaction_summary, compaction_usage, compaction_meta = self._summary_call(
                timeout_seconds, converted_tools
            )
            return self._compaction_input(messages, compaction_summary, compaction_index)

        def turn_items_for(is_compaction: bool) -> list[dict[str, Any]]:
            if is_compaction:
                return compact()
            if reset_used:
                return self._checkpoint_input(messages)
            if not started:
                return self._initial_input(messages)
            return self._continuation_input(messages)

        def build_kwargs(
            turn_items: list[dict[str, Any]], history_dropped: bool
        ) -> tuple[dict[str, Any], list[dict[str, Any]], bool | None]:
            kwargs: dict[str, Any] = {
                "model": self.model,
                "tools": converted_tools,
                "tool_choice": self.tool_choice,
                "parallel_tool_calls": False,
                "reasoning": (
                    {"effort": "none"} if self.effort == "none"
                    else {"effort": self.effort, "summary": "auto"}
                ),
                "max_output_tokens": output_limit,
            }
            store: bool | None = None
            if stateless:
                turn_items = [self._block_form(item) for item in turn_items]
                developer = self._developer_item()
                history_segment = (
                    [] if (history_dropped or not started) else list(self._history)
                )
                input_items = (
                    ([developer] if developer else []) + history_segment + turn_items
                )
                if self.cache_mode == "explicit":
                    wire_input = self._annotate_breakpoints(
                        input_items,
                        developer_present=developer is not None,
                        history_len=len(history_segment),
                    )
                else:
                    wire_input = input_items
                kwargs["input"] = wire_input
                # store: by_id needs the server to keep the response so the
                # reasoning items can be referenced by id; encrypted carries
                # them inline and stores nothing; none stores (harmless) and
                # never references them. A local server may ignore store.
                store = self.reasoning_replay != "encrypted"
                kwargs["store"] = store
                if self.reasoning_replay == "encrypted":
                    kwargs["include"] = ["reasoning.encrypted_content"]
                if self.cache_mode != "off" and self.send_prompt_cache_key:
                    kwargs["prompt_cache_key"] = self.prompt_cache_key
                if self.cache_mode == "explicit":
                    kwargs["extra_body"] = {
                        "prompt_cache_options": {"mode": "explicit", "ttl": self.cache_ttl}
                    }
            else:
                kwargs["input"] = turn_items
                if self._instructions:
                    kwargs["instructions"] = self._instructions
                if previous_response_id_sent:
                    kwargs["previous_response_id"] = self._previous_response_id
                if self.cache_mode != "off" and self.send_prompt_cache_key:
                    kwargs["prompt_cache_key"] = self.prompt_cache_key
            if timeout_seconds is not None:
                kwargs["timeout"] = timeout_seconds
            # The SDK forwards prompt_cache_key as a first-class parameter on
            # recent versions; extra_body carries prompt_cache_options on every
            # version so an older SDK cannot silently drop it.
            return kwargs, turn_items, store

        history_before = len(self._history) if stateless else 0
        turn_items = turn_items_for(compaction_used)
        kwargs, turn_items, store = build_kwargs(turn_items, reset_used)

        def make_meta(kwargs: dict[str, Any], overflow_recovered: bool) -> dict[str, Any]:
            input_json = _canonical_json(kwargs["input"])
            meta: dict[str, Any] = {
                "endpoint": self.endpoint,
                "base_url_host": base_url_host(self.base_url),
                "conversation_mode": self.conversation_mode,
                "cache_mode": self.cache_mode,
                "compaction_mode": self.compaction_mode if stateless else "turns",
                "context_budget_tokens": (
                    self.context_budget_tokens if tokens_mode else None
                ),
                "reset_interval": None if tokens_mode else self.reset_interval,
                "store": store,
                "reasoning_replay": self.reasoning_replay if stateless else None,
                "prompt_cache_key": kwargs.get("prompt_cache_key"),
                "previous_response_id": kwargs.get("previous_response_id"),
                "previous_response_id_sent": previous_response_id_sent,
                "conversation_reset": reset_used,
                "compaction_index": compaction_index,
                "compaction_tokens_before": compaction_tokens_before,
                "context_overflow_recovered": overflow_recovered,
                "input_items": len(kwargs["input"]),
                "input_chars": len(input_json),
                "input_sha256": _sha256(input_json),
                "history_items": history_before,
                "tools_sha256": _sha256(_canonical_json(converted_tools)),
            }
            meta.update(compaction_meta)
            if self.dump_input:
                meta["input_dump"] = copy.deepcopy(kwargs["input"])
            return meta

        try:
            request_meta = make_meta(kwargs, False)
            try:
                response = self._send(
                    kwargs,
                    request_meta,
                    allow_overflow=tokens_mode and started and not compaction_used,
                )
            except ContextOverflowError:
                # Backstop: the budget should have compacted first. Compact now
                # and retry exactly once.
                compaction_used = True
                reset_used = True
                self.last_conversation_reset = True
                turn_items = turn_items_for(True)
                kwargs, turn_items, store = build_kwargs(turn_items, True)
                request_meta = make_meta(kwargs, True)
                response = self._send(kwargs, request_meta, allow_overflow=False)
        except Exception as error:
            if self.request_allowance is None:
                raise
            exc = (error if isinstance(error, ProviderAllowanceExhausted)
                   else ProviderAllowanceExhausted(str(error)))
            exc.compaction_usage = compaction_usage
            exc.compaction_summary = compaction_summary
            exc.compaction_meta = dict(compaction_meta, compaction_index=compaction_index,
                                       compaction_tokens_before=compaction_tokens_before)
            exc.compaction_meta["request_allowance_error"] = self.request_allowance.halted or str(exc)
            exc.compaction_meta["request_allowance"] = self.request_allowance.snapshot()
            if getattr(self, "capture_sdk_requests", False):
                exc.compaction_meta.update({key: request_meta[key] for key in SDK_CAPTURE_FIELDS if key in request_meta})
            raise exc from (error if exc is not error else None)
        calls = [
            ToolCall(
                id=str(_get(item, "call_id")),
                function=FunctionCall(
                    name=str(_get(item, "name")),
                    arguments=str(_get(item, "arguments") or "{}"),
                ),
            )
            for item in (_get(response, "output", []) or [])
            if _get(item, "type") == "function_call"
        ]
        try:
            usage = _parse_usage(_get(response, "usage"))
        except (TypeError, ValueError, OverflowError):
            if self.request_allowance is None:
                raise
            usage = Usage()
        status = str(_get(response, "status") or "completed")
        if status not in ("completed", "incomplete") and self.request_allowance is None:
            # failed, cancelled, queued, in_progress: never a gameplay turn.
            raise ProviderRequestError(
                f"response status {status!r} (expected completed or incomplete)"
            )
        if (
            tokens_mode and not self.usage_free and self.request_allowance is None
            and status == "completed" and usage.prompt_tokens <= 0
        ):
            # The compaction trigger is usage.input_tokens; a server that
            # does not report it would grow the context until it overflows.
            raise ProviderRequestError(
                "the server reported no usage.input_tokens; token-budget "
                "compaction cannot run without it (compaction_mode='tokens')"
            )
        incomplete_details = _get(response, "incomplete_details")
        incomplete_reason = _get(incomplete_details, "reason")
        # LM Studio reports status completed with incomplete_details null
        # when max_output_tokens is hit, so the incomplete retry would never
        # fire and a capped thinking turn would commit as a no-tool-call
        # step. Off Bedrock, a completed response with no function call
        # whose output used the cap is classified as incomplete at the cap
        # and takes the same retry path; the row records that the status
        # was inferred. Bedrock responses are never reclassified.
        output_cap_inferred = (
            self.endpoint == "openai-compatible"
            and status == "completed"
            and incomplete_details is None
            and not calls
            and usage.completion_tokens >= output_limit - OUTPUT_CAP_SLACK_TOKENS
        )
        if output_cap_inferred:
            status = "incomplete"
            incomplete_reason = "max_output_tokens"
        response_id = _get(response, "id")
        served = _get(response, "model")
        request_meta["served_model_matches"] = (
            model_ids_match(self.model, served) if served is not None else None
        )
        # An output-cap retry is the same gameplay turn. Do not consume the
        # pending tool output or advance/reset/compact the conversation until
        # a complete response is obtained (#250). In stateless mode the retry
        # therefore rebuilds a byte-identical input.
        if status != "incomplete":
            self._previous_response_id = str(response_id) if response_id else None
            self._pending_outputs.clear()
            if stateless:
                outputs = _output_items(response)
                if self.reasoning_replay == "none":
                    outputs = [o for o in outputs if o.get("type") != "reasoning"]
                committed = list(turn_items) + outputs
                if reset_used or not started or self.usage_free:
                    # A scripted seat keeps only its last turn: it reads the
                    # latest tool result, and with no usage reported nothing
                    # would ever compact a growing window.
                    self._history = committed
                else:
                    self._history.extend(committed)
                self._started = True
            if compaction_used:
                self._compaction_count = compaction_index or (self._compaction_count + 1)
                self._compact_next = False
            if tokens_mode:
                self._last_prompt_tokens = usage.prompt_tokens
                if (
                    not self.usage_free
                    and usage.prompt_tokens >= self.context_budget_tokens
                ):
                    self._compact_next = True
            else:
                if reset_used:
                    self._turns_since_reset = 0
                    self._reset_next = False
                self._turns_since_reset += 1
                if self._turns_since_reset >= self.reset_interval:
                    self._reset_next = True
        return ProviderResponse(
            content=str(_get(response, "output_text") or ""),
            tool_calls=calls,
            usage=usage,
            provider_response_id=(str(response_id) if response_id else None),
            reasoning=_reasoning_text(response),
            conversation_reset=reset_used,
            previous_response_id_sent=previous_response_id_sent,
            served_model=_get(response, "model"),
            output_status=status,
            incomplete_reason=(
                str(incomplete_reason) if incomplete_reason is not None else None
            ),
            max_output_tokens=output_limit,
            output_cap_inferred=output_cap_inferred,
            checkpoint_input=(
                json.dumps(turn_items, sort_keys=True) if reset_used else None
            ),
            request_meta=request_meta,
            compaction_usage=compaction_usage,
            compaction_summary=compaction_summary,
        )

    def _send(
        self,
        kwargs: dict[str, Any],
        request_meta: dict[str, Any],
        *,
        allow_overflow: bool = False,
    ) -> Any:
        """Issue the request, re-minting the bearer once on an auth failure.

        With allow_overflow, a 400 that reports a too-long context is raised
        as ContextOverflowError so the caller can compact and retry once.
        """

        capture = getattr(self, "capture_sdk_requests", False)
        if capture:
            # Only body kwargs are captured. Client credentials and HTTP
            # authorization headers are not part of this dictionary.
            request_meta["sdk_request"] = copy.deepcopy(kwargs)
            request_meta["sdk_request_issued"] = False
        client, created = self._client()
        request_meta["client_created"] = created
        request_meta["token_age_s"] = self._token_age()
        reminted = False
        throttled = 0
        while True:
            allowance = getattr(self, "request_allowance", None)
            if allowance is not None:
                try:
                    if not model_ids_match(self.model, kwargs.get("model")):
                        raise AllowanceExhausted("request model differs from allowance model")
                    reservation = allowance.reserve(kwargs)
                except AllowanceExhausted as exc:
                    allowance.halted = str(exc)
                    request_meta["request_allowance_error"] = str(exc)
                    raise ProviderAllowanceExhausted(str(exc)) from exc
                request_meta["request_allowance"] = reservation
            try:
                if capture:
                    start_ns = time.perf_counter_ns()
                    request_meta["sdk_request_issued"] = True
                    try:
                        response = client.responses.create(**kwargs)
                    finally:
                        end_ns = time.perf_counter_ns()
                        request_meta["sdk_request_timing"] = dict(start_ns=start_ns, end_ns=end_ns,
                                                                  elapsed_ns=end_ns-start_ns)
                    request_meta["sdk_response"] = _plain(response, preserve_none=True)
                else:
                    response = client.responses.create(**kwargs)
                if allowance is not None:
                    raw = _get(response, "usage")
                    try:
                        counts = [_get(raw, "input_tokens"), _get(raw, "output_tokens")]
                        for field, names in (("input_tokens_details", ("cached_tokens", "cache_write_tokens")),
                                             ("output_tokens_details", ("reasoning_tokens",))):
                            details = _get(raw, field)
                            counts.extend(_get(details, name, 0) for name in names)
                        usage = (_parse_usage(raw) if all(type(value) is int for value in counts)
                                 else None)
                    except (TypeError, ValueError, OverflowError):
                        usage = None
                    error = allowance.observe(reservation, usage,
                        served_matches=(_get(response, "model") is not None
                                        and model_ids_match(self.model, _get(response, "model"))),
                        completed=(_get(response, "status") == "completed"),
                        response_id=_get(response, "id"),
                        output_items=_output_items(response),
                        output_ids=[_get(item, "id") for item in (_get(response, "output") or [])
                                    if _get(item, "id") is not None])
                    if error:
                        request_meta["request_allowance_error"] = error
                    elif _get(response, "status") != "completed":
                        allowance.halted = "provider response was not completed"
                        request_meta["request_allowance_error"] = allowance.halted
                return response
            except (TimeoutError, OSError) as exc:
                if allowance is not None:
                    allowance.failure()
                raise ProviderRequestError(str(exc)) from exc
            except Exception as exc:
                if allowance is not None:
                    allowance.failure()
                # A 429 is refused before inference: nothing is billed and no
                # output exists, so waiting and resending changes nothing but
                # wall time. Under the paused and fixed-delay clocks wall time
                # does not reach the world.
                if _is_rate_limited(exc) and throttled < _MANTLE_RATE_LIMIT_RETRIES:
                    throttled += 1
                    request_meta["rate_limit_retries"] = throttled
                    time.sleep(_rate_limit_backoff(throttled))
                    continue
                # Only the Bedrock bearer can go stale; a static key is never
                # re-minted, so an auth failure off Bedrock is a plain error.
                if _is_auth_error(exc) and not reminted and self.endpoint == "mantle":
                    reminted = True
                    self._close_client()
                    client, created = self._client()
                    request_meta["client_created"] = True
                    request_meta["token_age_s"] = self._token_age()
                    request_meta["token_reminted"] = True
                    continue
                if allow_overflow and _is_context_overflow(exc):
                    raise ContextOverflowError(str(exc)) from exc
                try:
                    from openai import APIError
                except ImportError:
                    APIError = ()  # type: ignore[assignment]
                if APIError and isinstance(exc, APIError):
                    raise ProviderRequestError(str(exc)) from exc
                raise


# --------------------------------------------------------------------------- #
# Native Bedrock Runtime Converse instrument (open-weights models)
# --------------------------------------------------------------------------- #
# The commercial GPT-5.6 models reach Bedrock through the Mantle Responses
# gateway (MantleProvider). Open-weights models (nvidia.nemotron-super-3-120b
# and the like) are not served on that gateway; they answer only on the native
# bedrock-runtime Converse API. ConverseProvider is the open-model instrument:
# a stateless conversation window resent each turn, token-budget compaction,
# reasoning_effort through additionalModelRequestFields, and usage/served-model
# accounting from the Converse response. It exposes the same public surface the
# agent loop consumes from MantleProvider (complete / record_tool_output /
# close, plus a base_url attribute for logging) and returns the same
# ProviderResponse / Usage / ToolCall / FunctionCall dataclasses, so trace rows,
# the output-cap retry, compaction accounting and deposits are unchanged.
#
# Two behaviors the live probe surfaced (docs/experiments/
# bedrock_converse_instrument.md):
#  1. Converse rejects reasoningContent echoed back in the message history
#     ("messages cannot contain reasoning content"). Assistant turns kept in
#     the window have their reasoningContent blocks stripped before resending.
#  2. A reasoning-heavy turn can hit maxTokens with stopReason=max_tokens and
#     no toolUse, leaving an empty assistant message Converse then rejects
#     ("content field is empty"). Such a turn is OUTPUT-CAP-INCOMPLETE: it is
#     not committed; the agent loop retries once at a doubled cap, then fails
#     the episode as truncated_output_failure (the same path the local
#     openai-compatible output-cap inference takes).
CONVERSE_ENDPOINT_HOST = "https://bedrock-runtime.{region}.amazonaws.com"
# effort_semantics recorded so the effort axis is read correctly: Nemotron on
# Converse serves reasoning_effort low as text-only and high as reasoningContent.
CONVERSE_EFFORT_SEMANTICS = "bedrock_converse_reasoning"
# Bedrock Converse markers of an input that exceeded the model's context.
CONVERSE_OVERFLOW_MARKERS = (
    "too many input tokens",
    "input is too long",
    "too long for this model",
    "exceeds the maximum",
    "maximum context length",
    "input length",
)


CONVERSE_TOOL_DESCRIPTION_CAP = 1024


def converse_tools(
    chat_tools: list[dict[str, Any]],
    *,
    max_description_chars: int | None = CONVERSE_TOOL_DESCRIPTION_CAP,
) -> list[dict[str, Any]]:
    """Convert Chat Completions function tools to Converse toolSpec entries.

    Each {'type':'function','function':{name,description,parameters}} becomes
    {'toolSpec':{'name','description','inputSchema':{'json':parameters}}}. The
    description is cut at max_description_chars (1024 by default, the
    historical cap of this instrument). None keeps it whole: GPT-6 on Converse
    accepts a 5000-character description (checked 2026-09-25), and the
    per-agent send_message description is 1280 characters, so the cap cut its
    last sentences (docs/reboot/gpt6_debug.md).
    """

    converted: list[dict[str, Any]] = []
    for tool in chat_tools:
        if tool.get("type") != "function" or not isinstance(tool.get("function"), dict):
            raise ValueError(f"unsupported tool schema: {tool!r}")
        function = tool["function"]
        description = str(function.get("description", ""))
        if max_description_chars is not None:
            description = description[:max_description_chars]
        converted.append(
            {
                "toolSpec": {
                    "name": function["name"],
                    "description": description,
                    "inputSchema": {
                        "json": function.get(
                            "parameters", {"type": "object", "properties": {}}
                        )
                    },
                }
            }
        )
    return converted


def make_bedrock_runtime_client(
    region: str, profile: str, *, timeout_seconds: float | None = None
) -> Any:
    """Construct a bedrock-runtime client from a named AWS profile.

    Mirrors the credential resolution the Mantle token minting uses so both
    instruments authenticate through the same profile. The per-request timeout
    is applied as the botocore read timeout (a high-effort reasoning turn can
    outlast the 60 s boto3 default), and botocore's own retries are disabled so
    a request is issued exactly once (retries are handled by the provider).
    """

    import boto3
    from botocore.config import Config

    config = Config(retries={"max_attempts": 0, "mode": "standard"})
    if timeout_seconds is not None:
        config = config.merge(
            Config(read_timeout=float(timeout_seconds), connect_timeout=30.0)
        )
    return boto3.Session(profile_name=profile, region_name=region).client(
        "bedrock-runtime", config=config
    )


def _converse_message(response: Any) -> dict[str, Any]:
    """The assistant message dict from a Converse response, tolerant of dicts
    and SDK/namespace shapes."""

    output = _get(response, "output") or {}
    message = _get(output, "message") or {}
    return message if isinstance(message, dict) else _plain(message)


def _usage_count(raw_usage: Any, *names: str) -> int:
    for name in names:
        value = _get(raw_usage, name, None)
        if value:
            return int(value)
    return 0


def _parse_converse_usage(raw_usage: Any, *, count_cache_in_prompt: bool) -> Usage:
    """Usage from a Converse ``usage`` block.

    prompt_tokens is the billed input. Bedrock reports the cache counts as
    cacheReadInputTokens / cacheWriteInputTokens (the names the service
    returned on 2026-09-24); the older *Count spellings are read as well.
    ``inputTokens`` excludes both: measured 2026-09-24 on Claude Opus 5.5
    (83 input + 11485 cache read for an 11568-token prompt) and GPT-6 Luna
    (2 input + 7248 cache write). With count_cache_in_prompt the cache counts
    are folded into prompt_tokens, so the cost model's uncached remainder
    (prompt - cached - written) is the raw input. Without it the old reading
    is kept for the instruments that never see a cache count.
    """

    input_tokens = int(_get(raw_usage, "inputTokens", 0) or 0)
    output_tokens = int(_get(raw_usage, "outputTokens", 0) or 0)
    cache_read = _usage_count(
        raw_usage, "cacheReadInputTokens", "cacheReadInputTokenCount"
    )
    cache_write = _usage_count(
        raw_usage, "cacheWriteInputTokens", "cacheWriteInputTokenCount"
    )
    prompt_tokens = input_tokens
    if count_cache_in_prompt:
        prompt_tokens = input_tokens + cache_read + cache_write
    return Usage(
        prompt_tokens=prompt_tokens,
        completion_tokens=output_tokens,
        reasoning_tokens=0,
        cached_tokens=cache_read,
        cache_write_tokens=cache_write,
    )


def _is_converse_overflow(exc: BaseException) -> bool:
    text = str(exc).lower()
    return any(marker in text for marker in CONVERSE_OVERFLOW_MARKERS)


# Bedrock Converse constraint on toolUse.name and toolUse.toolUseId in a
# replayed history (ValidationException "failed to satisfy constraint" when a
# model emits a garbled tool name; see harness_fixes_2026_09_10 item 7).
_BEDROCK_IDENTIFIER = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
INVALID_TOOL_NAME_PLACEHOLDER = "invalid_tool_call"


def _is_converse_throttle(exc: BaseException) -> bool:
    name = type(exc).__name__
    return name in ("ThrottlingException", "ModelTimeoutException") or (
        "throttl" in str(exc).lower()
    )


# Transient Converse faults that produced no output and are worth one more
# request: a read or connect timeout, and the service-side 5xx classes. On
# 2026-09-24 GPT-6 Luna stalled for minutes at a time (180 s read timeouts on
# both profiles, one InternalServerException); with no retry here and none in
# llm_agent for converse, each such stall ended its episode as
# provider_failure (docs/reboot/model_roster.md).
_CONVERSE_TRANSIENT_NAMES = (
    "ReadTimeoutError",
    "ConnectTimeoutError",
    "EndpointConnectionError",
    "InternalServerException",
    "ServiceUnavailableException",
    "ModelNotReadyException",
)


def _is_converse_transient(exc: BaseException) -> bool:
    return type(exc).__name__ in _CONVERSE_TRANSIENT_NAMES


# Per-model request handling on Converse for the 2026-09 roster, measured
# 2026-09-24 in us-east-2 (docs/reboot/model_roster.md). Matched by substring
# of the modelId. A model matching none of them keeps the historical handling
# (open weights: reasoning_effort and temperature; other Anthropic models:
# neither), so existing callers and the Nemotron instrument are unchanged.
#  effort_field: where the reasoning effort goes in
#    additionalModelRequestFields ("reasoning" sends {"reasoning": {"effort":
#    e}}, "output_config" sends {"output_config": {"effort": e}}).
#  cache: "implicit" (the service caches on its own and refuses a cachePoint
#    with AccessDeniedException) or "cache_point" (caching only where a
#    cachePoint block is sent).
#  Neither family accepts temperature. Opus 5.5 refuses toolChoice "any".
#  replay_reasoning (GPT-6 only, checked 2026-09-25): the model returns its
#    reasoning as an encrypted reasoningContent.redactedContent block, and a
#    later request that carries the block back in the assistant turn is
#    accepted and billed as input, as the Responses API replays reasoning
#    items. The other profiles never replay (history stays reasoning-free).
#  full_tool_descriptions: send tool descriptions whole instead of cutting
#    them at CONVERSE_TOOL_DESCRIPTION_CAP.
CONVERSE_MODEL_PROFILES: tuple[tuple[str, dict[str, Any]], ...] = (
    ("openai.gpt-6", {
        "family": "openai",
        "effort_field": "reasoning",
        "temperature": False,
        "cache": "implicit",
        "tool_choice_any": True,
        "replay_reasoning": True,
        "full_tool_descriptions": True,
    }),
    ("anthropic.claude-opus-5-5", {
        "family": "anthropic",
        "effort_field": "output_config",
        "temperature": False,
        "cache": "cache_point",
        "tool_choice_any": False,
    }),
    ("anthropic.claude-sonnet-5", {
        "family": "anthropic",
        "effort_field": "output_config",
        "temperature": False,
        "cache": "cache_point",
        "tool_choice_any": True,
    }),
)
# Effort values the roster models take; "none" is sent as the lowest.
CONVERSE_ROSTER_EFFORTS = ("low", "medium", "high")
# The reasoning_replay value a Converse request records when it carries the
# encrypted reasoning blocks back (see replay_reasoning above).
CONVERSE_REASONING_REPLAY_LABEL = "redacted"


def _bytes_digest(obj: Any) -> str:
    """json.dumps default for the bytes of a redactedContent block: a stable
    digest in place of the ciphertext, so input hashes and dumps stay JSON."""

    if isinstance(obj, (bytes, bytearray)):
        return f"<bytes {len(obj)} sha256:{hashlib.sha256(bytes(obj)).hexdigest()}>"
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _converse_json(obj: Any) -> str:
    """_canonical_json that also takes bytes. Byte-identical to
    _canonical_json on any input without bytes."""

    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        default=_bytes_digest,
    )


def converse_model_profile(model: str) -> dict[str, Any] | None:
    """The roster profile of a Converse modelId, else None."""

    lowered = str(model).lower()
    for marker, profile in CONVERSE_MODEL_PROFILES:
        if marker in lowered:
            return profile
    return None


class ConverseProvider:
    """Native bedrock-runtime Converse adapter (open-weights instrument).

    Stateless conversation window: the provider keeps the committed messages
    since the last compaction locally (reasoningContent stripped) and resends
    system + history + the turn's user message on every call. Tool results
    enter only through record_tool_output, never off ``messages``.
    """

    name = "converse"

    def __init__(
        self,
        *,
        model: str,
        profile: str,
        region: str = "us-east-2",
        effort: str = "low",
        max_output_tokens: int = 512,
        timeout_seconds: float = 180.0,
        tool_choice: str = "auto",
        client_factory: Callable[[], Any] | None = None,
        context_budget_tokens: int = DEFAULT_CONTEXT_BUDGET_TOKENS,
        compaction_mode: str = "tokens",
        summary_max_output_tokens: int = SUMMARY_MAX_OUTPUT_TOKENS,
        request_retries: int = 0,
        temperature: float = 0.1,
        cache_point: bool = False,
        dump_input: bool = False,
        reasoning_replay: str = "none",
    ):
        if int(summary_max_output_tokens) <= 0:
            raise ValueError(
                f"summary_max_output_tokens must be positive; got {summary_max_output_tokens!r}"
            )
        if reasoning_replay not in REASONING_REPLAY_MODES:
            raise ValueError(f"unknown reasoning_replay: {reasoning_replay!r}")
        if compaction_mode not in COMPACTION_MODES:
            raise ValueError(f"unknown compaction_mode: {compaction_mode!r}")
        if compaction_mode != "tokens":
            raise ValueError(
                "ConverseProvider supports compaction_mode='tokens' only "
                "(the open-model instrument has no turn-count reset)"
            )
        budget = int(context_budget_tokens)
        max_budget = CONTEXT_PRICING_TIER_TOKENS - CONTEXT_BUDGET_SLACK_TOKENS
        if not (MIN_CONTEXT_BUDGET_TOKENS < budget <= max_budget):
            raise ValueError(
                f"context_budget_tokens must be above {MIN_CONTEXT_BUDGET_TOKENS} "
                f"and at most {max_budget}; got {budget}"
            )
        self.model = model
        self.profile = profile
        self.region = region
        self.effort = effort
        self.max_output_tokens = int(max_output_tokens)
        self.summary_max_output_tokens = int(summary_max_output_tokens)
        self.timeout_seconds = float(timeout_seconds)
        self.tool_choice = tool_choice
        self.compaction_mode = compaction_mode
        self.context_budget_tokens = budget
        self.request_retries = max(0, int(request_retries))
        self.temperature = float(temperature)
        self.cache_point = bool(cache_point)
        self.dump_input = bool(dump_input)
        self._profile = converse_model_profile(model)
        # Replay the encrypted reasoning blocks in the history (any
        # reasoning_replay but "none", on a profile that allows it). Every
        # other model keeps the reasoning-free history (rule 1).
        self.reasoning_replay = reasoning_replay
        self._replay_reasoning = (
            reasoning_replay != "none"
            and self._profile is not None
            and bool(self._profile.get("replay_reasoning"))
        )
        self._tool_description_cap: int | None = (
            None
            if self._profile is not None and self._profile.get("full_tool_descriptions")
            else CONVERSE_TOOL_DESCRIPTION_CAP
        )
        implicit_cache = (
            self._profile is not None and self._profile["cache"] == "implicit"
        )
        # A model that caches on its own refuses a request carrying a
        # cachePoint, so for it the flag turns on the cache accounting only.
        self._send_cache_points = self.cache_point and not implicit_cache
        # Cache counts are folded into prompt_tokens whenever the model can
        # report them: with a cachePoint, or on a model that caches on its own.
        self._count_cache_in_prompt = self.cache_point or implicit_cache
        if (
            self._profile is not None
            and self.tool_choice == "required"
            and not self._profile["tool_choice_any"]
        ):
            raise ValueError(
                f"{model} refuses toolChoice any; use tool_choice='auto'"
            )
        self.base_url = CONVERSE_ENDPOINT_HOST.format(region=region)
        self._client_factory = client_factory
        self._client_obj: Any = None
        self._system: str | None = None
        self._history: list[dict[str, Any]] = []
        self._pending_tool_results: list[dict[str, Any]] = []
        # Garbled toolUse blocks are committed to history in sanitized form
        # (see _sanitize_tool_uses); these map the original toolUseId to the
        # replayed one and remember what was rewritten so the paired
        # toolResult tells the model what it actually sent.
        self._tool_use_id_map: dict[str, str] = {}
        self._sanitized_tool_uses: dict[str, list[str]] = {}
        self._started = False
        self._compact_next = False
        self._last_prompt_tokens: int | None = None
        self._compaction_count = 0
        # Reasoning knob carried on additionalModelRequestFields. Nemotron on
        # Converse has no "none": a text-only turn is served at low effort.
        self._reasoning_effort_field = "low" if effort in ("none", "low") else effort

    # -- client lifecycle -------------------------------------------------
    def _client(self) -> tuple[Any, bool]:
        if self._client_obj is not None:
            return self._client_obj, False
        if self._client_factory is not None:
            self._client_obj = self._client_factory()
        else:
            self._client_obj = make_bedrock_runtime_client(
                self.region, self.profile, timeout_seconds=self.timeout_seconds
            )
        return self._client_obj, True

    def close(self) -> None:
        client = self._client_obj
        self._client_obj = None
        if client is None:
            return
        close = getattr(client, "close", None)
        if callable(close):
            close()

    # -- conversation bookkeeping ----------------------------------------
    def record_tool_output(self, call_id: str, output: str) -> None:
        replay_id = self._tool_use_id_map.get(call_id, call_id)
        notes = self._sanitized_tool_uses.pop(replay_id, None)
        if notes:
            output = (
                "The tool call as sent was malformed and has been recorded as "
                + "; ".join(notes) + ".\n" + output
            )
        self._pending_tool_results.append(
            {
                "toolResult": {
                    "toolUseId": replay_id,
                    "content": [{"text": output}],
                }
            }
        )

    def _sanitize_tool_uses(self, blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Committed assistant blocks with every toolUse made replayable.

        A model can emit a tool name that is not a Bedrock identifier
        ([a-zA-Z0-9_-], at most 64 chars), a toolUseId with the same defect,
        or an input that is not a JSON object. The harness rejects such a
        call and answers with an error, but Converse then rejects every later
        request that replays the block (ValidationException "failed to
        satisfy constraint") and the episode died as provider_failure. The
        history copy gets a placeholder name / a sanitized id / an empty
        object; the ToolCall handed to the agent loop keeps the original so
        it is still rejected there, and record_tool_output prefixes the
        paired toolResult with what was sent.
        """

        out: list[dict[str, Any]] = []
        for block in blocks:
            if not isinstance(block, dict) or "toolUse" not in block:
                out.append(block)
                continue
            use = dict(block.get("toolUse") or {})
            notes: list[str] = []
            name = str(use.get("name") or "")
            if not _BEDROCK_IDENTIFIER.match(name):
                use["name"] = INVALID_TOOL_NAME_PLACEHOLDER
                notes.append(f"tool name {name[:200]!r}")
            original_id = str(use.get("toolUseId") or "")
            if not _BEDROCK_IDENTIFIER.match(original_id):
                safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", original_id)[:64] or "invalid_tool_use"
                use["toolUseId"] = safe_id
                self._tool_use_id_map[original_id] = safe_id
            if not isinstance(use.get("input"), dict):
                notes.append(f"tool input {str(use.get('input'))[:200]!r} (not a JSON object)")
                use["input"] = {}
            if notes:
                self._sanitized_tool_uses[str(use["toolUseId"])] = notes
            out.append({**block, "toolUse": use})
        return out

    @staticmethod
    def _last_user_text(messages: list[dict[str, Any]]) -> str:
        for message in reversed(messages):
            if message.get("role") == "user" and not _is_side_channel_user(message):
                return str(message.get("content") or "")
        return ""

    def _system_from(self, messages: list[dict[str, Any]]) -> str:
        parts = [
            str(message.get("content") or "")
            for message in messages
            if message.get("role") == "system"
        ]
        return "\n\n".join(part for part in parts if part)

    def _initial_user_message(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        parts = [
            str(message.get("content") or "")
            for message in messages
            if message.get("role") == "user" and not _is_side_channel_user(message)
        ]
        text = "\n\n".join(part for part in parts if part) or "Choose one tool call."
        return {"role": "user", "content": [{"text": text}]}

    def _continuation_user_message(
        self, messages: list[dict[str, Any]]
    ) -> dict[str, Any]:
        blocks: list[dict[str, Any]] = list(self._pending_tool_results)
        user_text = self._last_user_text(messages)
        if user_text:
            blocks.append({"text": user_text})
        if not blocks:
            blocks.append({"text": "Choose one tool call."})
        return {"role": "user", "content": blocks}

    @staticmethod
    def _state_snapshot(messages: list[dict[str, Any]]) -> str:
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith(
                STATE_SNAPSHOT_PREFIX
            ):
                return content[len(STATE_SNAPSHOT_PREFIX):].strip()
        return ""

    @staticmethod
    def _snapshot_tick(snapshot: str) -> Any:
        if not snapshot:
            return None
        try:
            data = json.loads(snapshot)
        except ValueError:
            return None
        return data.get("tick") if isinstance(data, dict) else None

    def _compaction_user_message(
        self, messages: list[dict[str, Any]], summary: str, index: int
    ) -> dict[str, Any]:
        action_history = ""
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith("ACTION HISTORY"):
                action_history = content
                break
        snapshot = self._state_snapshot(messages)
        tick = self._snapshot_tick(snapshot)
        preamble = COMPACTION_PREAMBLE.format(
            index=index, tick=(f" at tick {tick}" if tick is not None else "")
        )
        outputs = "\n\n".join(
            f"LAST TOOL RESULT:\n{block['toolResult']['content'][0]['text']}"
            for block in self._pending_tool_results
            if "toolResult" in block
        )
        last_user = self._last_user_text(messages)
        parts = [
            preamble,
            "Your own summary of play so far:\n" + (summary or SUMMARY_FALLBACK),
            ("Current state snapshot:\n" + snapshot) if snapshot else "",
            ("Recent actions:\n" + action_history) if action_history else "",
            outputs,
            last_user,
        ]
        text = "\n\n".join(part for part in parts if part)
        return {"role": "user", "content": [{"text": text}]}

    # -- request assembly -------------------------------------------------
    @staticmethod
    def _strip_reasoning(message: dict[str, Any]) -> list[dict[str, Any]]:
        """The assistant content blocks minus reasoningContent (rule 1)."""

        blocks = []
        for block in message.get("content", []) or []:
            if not isinstance(block, dict):
                continue
            if "reasoningContent" in block:
                continue
            blocks.append(block)
        return blocks

    def _history_blocks(self, message: dict[str, Any]) -> list[dict[str, Any]]:
        """The assistant content blocks as they are kept for the next request.

        Without reasoning replay this is _strip_reasoning. With it, the
        encrypted reasoning blocks (reasoningContent.redactedContent) stay in
        place, in the order the model sent them, so the next request carries
        the model's own reasoning back. A plain-text reasoning block is still
        dropped: it has no signature to replay.
        """

        if not self._replay_reasoning:
            return self._strip_reasoning(message)
        blocks = []
        for block in message.get("content", []) or []:
            if not isinstance(block, dict):
                continue
            reasoning = block.get("reasoningContent")
            if reasoning is not None:
                if isinstance(reasoning, dict) and reasoning.get("redactedContent"):
                    blocks.append(
                        {"reasoningContent": {"redactedContent": reasoning["redactedContent"]}}
                    )
                continue
            blocks.append(block)
        return blocks

    @staticmethod
    def _tool_uses(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [b["toolUse"] for b in blocks if isinstance(b, dict) and "toolUse" in b]

    @staticmethod
    def _assistant_text(blocks: list[dict[str, Any]]) -> str:
        return "".join(
            str(b.get("text") or "")
            for b in blocks
            if isinstance(b, dict) and "text" in b and "toolUse" not in b
        )

    @staticmethod
    def _reasoning_text_blocks(message: dict[str, Any]) -> str:
        parts = []
        for block in message.get("content", []) or []:
            if not isinstance(block, dict):
                continue
            reasoning = block.get("reasoningContent")
            if not isinstance(reasoning, dict):
                continue
            reasoning_text = reasoning.get("reasoningText")
            if isinstance(reasoning_text, dict):
                text = reasoning_text.get("text")
                if text:
                    parts.append(str(text))
        return "\n".join(parts)

    def _additional_fields(self, effort_field: str) -> dict[str, Any]:
        # Anthropic models on Converse reject a reasoning_effort field in
        # additionalModelRequestFields ("Extra inputs are not permitted"); only
        # the open-weight reasoning models (Nemotron, Qwen) accept it. Omit it
        # for Anthropic so Anthropic models can run over
        # Converse. Every caller that adds this to a request skips the key when
        # the returned dict is empty.
        profile = self._profile
        if profile is not None:
            effort = (
                effort_field if effort_field in CONVERSE_ROSTER_EFFORTS else "low"
            )
            if profile["effort_field"] == "reasoning":
                return {"reasoning": {"effort": effort}}
            if profile["effort_field"] == "output_config":
                return {"output_config": {"effort": effort}}
            return {}
        model_lower = self.model.lower()
        if "anthropic" in model_lower or "claude" in model_lower:
            return {}
        return {"reasoning_effort": effort_field}

    def _is_anthropic(self) -> bool:
        model_lower = self.model.lower()
        return "anthropic" in model_lower or "claude" in model_lower

    def _inference_config(self, max_tokens: int) -> dict[str, Any]:
        # Anthropic models on Converse reject temperature ("`temperature` is
        # deprecated for this model"); the open-weight reasoning models accept
        # it. Send temperature only for the non-Anthropic path.
        config: dict[str, Any] = {"maxTokens": max_tokens}
        if self._profile is not None:
            if self._profile["temperature"]:
                config["temperature"] = self.temperature
            return config
        if not self._is_anthropic():
            config["temperature"] = self.temperature
        return config

    def cache_mode_label(self) -> str:
        """explicit (cachePoint blocks sent), implicit (the model caches on
        its own), or off."""

        if self._send_cache_points:
            return "explicit"
        if self._profile is not None and self._profile["cache"] == "implicit":
            return "implicit"
        return "off"

    def _with_cache_points(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        """The request with cachePoint blocks, when this model takes them.

        Two breakpoints: after the system prompt (tools and system are the
        static prefix) and at the end of the turn's last message, so the next
        turn reads everything up to here from the cache. The stored history
        never carries a cachePoint; only the sent copy does.
        """

        if not self._send_cache_points:
            return kwargs
        out = dict(kwargs)
        if out.get("system"):
            out["system"] = list(out["system"]) + [{"cachePoint": {"type": "default"}}]
        messages = list(out.get("messages") or [])
        if messages:
            last = dict(messages[-1])
            last["content"] = list(last.get("content") or []) + [
                {"cachePoint": {"type": "default"}}
            ]
            messages[-1] = last
            out["messages"] = messages
        return out

    @staticmethod
    def _tool_blocks_as_text(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Content blocks with every toolUse / toolResult rendered as text.

        Converse rejects any request that carries toolUse or toolResult blocks
        without a toolConfig ("The toolConfig field must be defined when using
        toolUse and toolResult content blocks"). The summary call deliberately
        sends no toolConfig so the model answers in text, so the history it
        resends must carry the tool traffic as plain text instead. Text and
        other blocks pass through unchanged, except a replayed reasoning block,
        which is dropped (the summary asks for text only).
        """

        rendered: list[dict[str, Any]] = []
        for block in blocks or []:
            if not isinstance(block, dict):
                continue
            if "reasoningContent" in block:
                continue
            if "toolUse" in block:
                use = block["toolUse"] or {}
                rendered.append({
                    "text": (
                        f"[tool call {use.get('name')}: "
                        f"{_canonical_json(use.get('input') or {})}]"
                    )
                })
            elif "toolResult" in block:
                result = block["toolResult"] or {}
                parts = [
                    str(item.get("text") or "")
                    for item in (result.get("content") or [])
                    if isinstance(item, dict)
                ]
                rendered.append({"text": "[tool result]\n" + "\n".join(parts)})
            else:
                rendered.append(block)
        return rendered

    def _summary_call(
        self,
        messages: list[dict[str, Any]],
        timeout_seconds: float | None,
    ) -> tuple[str, Usage | None, dict[str, Any]]:
        """Ask the model to summarize the window before compaction.

        The summary is a plain Converse turn asking for text: no toolConfig is
        sent (so the model returns text, never a tool), and reasoning_effort is
        forced to the text-only setting so reasoning never consumes the summary
        cap. Because a request without toolConfig may not carry toolUse or
        toolResult blocks, the resent history has its tool traffic rendered as
        text (_tool_blocks_as_text), and the pending tool results are folded
        into the summary request's own user message so the message sequence
        keeps alternating roles.
        """

        request_blocks = self._tool_blocks_as_text(list(self._pending_tool_results))
        request_blocks.append({"text": SUMMARY_REQUEST})
        request = {"role": "user", "content": request_blocks}
        history_as_text = [
            {
                "role": message.get("role"),
                "content": (
                    self._tool_blocks_as_text(list(message.get("content") or []))
                    or [{"text": "(empty)"}]
                ),
            }
            for message in self._history
        ]
        send_messages = history_as_text + [request]
        kwargs: dict[str, Any] = {
            "modelId": self.model,
            "messages": send_messages,
            "inferenceConfig": self._inference_config(self.summary_max_output_tokens),
        }
        _summary_amrf = self._additional_fields("low")
        if _summary_amrf:
            kwargs["additionalModelRequestFields"] = _summary_amrf
        if self._system:
            kwargs["system"] = [{"text": self._system}]
        meta: dict[str, Any] = {
            "summary_input_messages": len(send_messages),
            "summary_input_sha256": _sha256(_canonical_json(send_messages)),
        }
        started = time.monotonic()
        try:
            response = self._send(kwargs, meta, timeout_seconds, allow_overflow=False)
        except ProviderRequestError as exc:
            meta["summary_error"] = str(exc)[:300]
            meta["summary_status"] = "error"
            meta["compaction_wall_ms"] = round((time.monotonic() - started) * 1000.0, 1)
            LOG.warning(
                "compaction summary call failed (falling back to %r): %s",
                SUMMARY_FALLBACK, exc,
            )
            return SUMMARY_FALLBACK, None, meta
        meta["compaction_wall_ms"] = round((time.monotonic() - started) * 1000.0, 1)
        stop_reason = str(_get(response, "stopReason") or "end_turn")
        meta["summary_status"] = (
            "incomplete" if stop_reason == "max_tokens" else "completed"
        )
        message = _converse_message(response)
        blocks = self._strip_reasoning(message)
        text = self._assistant_text(blocks).strip()
        usage = _parse_converse_usage(
            _get(response, "usage"), count_cache_in_prompt=self._count_cache_in_prompt
        )
        if not text:
            meta["summary_error"] = "empty summary output"
        return (text or SUMMARY_FALLBACK), usage, meta

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        if self._system is None:
            self._system = self._system_from(messages)
        output_limit = int(max_output_tokens or self.max_output_tokens)
        converse_tool_list = converse_tools(
            tools, max_description_chars=self._tool_description_cap
        )
        # Bedrock Converse rejects a toolConfig whose tools list is empty
        # (min length 1), so a tool-free text call must omit toolConfig
        # entirely. Callers that pass tools are unaffected.
        tool_config = {
            "tools": converse_tool_list,
            "toolChoice": {"any": {}} if self.tool_choice == "required" else {"auto": {}},
        } if converse_tool_list else None

        compaction_index: int | None = None
        compaction_tokens_before: int | None = None
        compaction_usage: Usage | None = None
        compaction_summary: str | None = None
        compaction_meta: dict[str, Any] = {}

        compaction_used = self._started and self._compact_next
        if compaction_used:
            compaction_index = self._compaction_count + 1
            compaction_tokens_before = self._last_prompt_tokens
            compaction_summary, compaction_usage, compaction_meta = self._summary_call(
                messages, timeout_seconds
            )
            turn_message = self._compaction_user_message(
                messages, compaction_summary, compaction_index
            )
            send_messages = [turn_message]
        elif not self._started:
            turn_message = self._initial_user_message(messages)
            send_messages = [turn_message]
        else:
            turn_message = self._continuation_user_message(messages)
            send_messages = list(self._history) + [turn_message]

        kwargs: dict[str, Any] = {
            "modelId": self.model,
            "messages": send_messages,
            "inferenceConfig": self._inference_config(output_limit),
        }
        _amrf = self._additional_fields(self._reasoning_effort_field)
        if _amrf:
            kwargs["additionalModelRequestFields"] = _amrf
        if tool_config is not None:
            kwargs["toolConfig"] = tool_config
        if self._system:
            kwargs["system"] = [{"text": self._system}]

        def make_meta(msgs: list[dict[str, Any]], overflow_recovered: bool) -> dict[str, Any]:
            input_json = _converse_json(msgs)
            meta: dict[str, Any] = {
                "endpoint": "converse",
                "base_url_host": base_url_host(self.base_url),
                "conversation_mode": "stateless",
                "cache_mode": self.cache_mode_label(),
                "compaction_mode": self.compaction_mode,
                "context_budget_tokens": self.context_budget_tokens,
                "reset_interval": None,
                "reasoning_effort": self.effort,
                "effort_semantics": CONVERSE_EFFORT_SEMANTICS,
                "reasoning_replay": (
                    CONVERSE_REASONING_REPLAY_LABEL if self._replay_reasoning else None
                ),
                "prompt_cache_key": None,
                "previous_response_id": None,
                "previous_response_id_sent": False,
                "conversation_reset": compaction_used,
                "compaction_index": compaction_index,
                "compaction_tokens_before": compaction_tokens_before,
                "context_overflow_recovered": overflow_recovered,
                "input_items": len(msgs),
                "input_chars": len(input_json),
                "input_sha256": _sha256(input_json),
                "history_items": len(self._history),
                "tools_sha256": _sha256(_canonical_json(
                    tool_config["tools"] if tool_config else [])),
            }
            meta.update(compaction_meta)
            if self.dump_input:
                meta["input_dump"] = (
                    json.loads(input_json) if self._replay_reasoning
                    else copy.deepcopy(msgs)
                )
            return meta

        request_meta = make_meta(send_messages, False)
        try:
            response = self._send(
                kwargs,
                request_meta,
                timeout_seconds,
                allow_overflow=self._started and not compaction_used,
            )
        except ContextOverflowError:
            # Backstop: the budget should have compacted first. Compact now and
            # retry once.
            compaction_used = True
            compaction_index = self._compaction_count + 1
            compaction_tokens_before = self._last_prompt_tokens
            compaction_summary, compaction_usage, compaction_meta = self._summary_call(
                messages, timeout_seconds
            )
            turn_message = self._compaction_user_message(
                messages, compaction_summary, compaction_index
            )
            send_messages = [turn_message]
            kwargs["messages"] = send_messages
            request_meta = make_meta(send_messages, True)
            response = self._send(
                kwargs, request_meta, timeout_seconds, allow_overflow=False
            )

        message = _converse_message(response)
        committed_blocks = self._strip_reasoning(message)
        history_blocks = self._history_blocks(message)
        # A reasoning-only turn (empty once reasoning is stripped) that did not
        # hit the cap is a heavy reasoner ending its turn without acting, which
        # is common for the open thinking models at high effort. Rather than
        # kill the episode on one such turn, nudge the model once to emit a
        # tool call and adopt that response if it does. The nudge is transient
        # (not stored in history); only the adopted assistant turn is kept.
        empty_output_nudged = False
        if (
            not committed_blocks
            and str(_get(response, "stopReason") or "end_turn") != "max_tokens"
        ):
            nudge_messages = list(send_messages) + [{
                "role": "user",
                "content": [{
                    "text": (
                        "You did not issue a command. Respond now with exactly "
                        "one tool call and no plain-text answer."
                    )
                }],
            }]
            nudge_kwargs = dict(kwargs)
            nudge_kwargs["messages"] = nudge_messages
            try:
                nudge_response = self._send(
                    nudge_kwargs,
                    make_meta(nudge_messages, compaction_used),
                    timeout_seconds,
                    allow_overflow=False,
                )
                nudge_message = _converse_message(nudge_response)
                nudge_blocks = self._strip_reasoning(nudge_message)
                empty_output_nudged = True
                if nudge_blocks:
                    response = nudge_response
                    message = nudge_message
                    committed_blocks = nudge_blocks
                    history_blocks = self._history_blocks(nudge_message)
            except ProviderRequestError:
                pass
        request_meta["empty_output_nudged"] = empty_output_nudged
        tool_uses = self._tool_uses(committed_blocks)
        calls = [
            ToolCall(
                id=str(_get(tu, "toolUseId")),
                function=FunctionCall(
                    name=str(_get(tu, "name")),
                    arguments=_canonical_json(_get(tu, "input") or {}),
                ),
            )
            for tu in tool_uses
        ]
        usage = _parse_converse_usage(
            _get(response, "usage"), count_cache_in_prompt=self._count_cache_in_prompt
        )
        stop_reason = str(_get(response, "stopReason") or "end_turn")
        served = _get(response, "modelId")
        request_meta["served_model_matches"] = (
            model_ids_match(self.model, served) if served is not None else None
        )
        assistant_text = self._assistant_text(committed_blocks)
        reasoning = self._reasoning_text_blocks(message)

        # Rule 2: a capped turn with no actionable tool call (or an assistant
        # message that would be empty once reasoning is stripped) cannot be
        # committed or resent. Classify it as output-cap-incomplete so the loop
        # retries once at a doubled cap and then fails as truncated_output.
        status = "completed"
        incomplete_reason: str | None = None
        output_cap_inferred = False
        if stop_reason == "max_tokens" and not calls:
            status = "incomplete"
            incomplete_reason = "max_output_tokens"
        elif not committed_blocks:
            status = "incomplete"
            # An empty message that is not an explicit cap: inferred, not
            # served-reported, so it is flagged as inferred and does not enter
            # the max_output_tokens retry path.
            incomplete_reason = "empty_output"
            output_cap_inferred = True

        if status != "incomplete":
            assistant_message = {
                "role": "assistant",
                "content": self._sanitize_tool_uses(history_blocks),
            }
            if compaction_used:
                self._history = [turn_message, assistant_message]
                self._compaction_count = compaction_index or (self._compaction_count + 1)
                self._compact_next = False
            elif not self._started:
                self._history = [turn_message, assistant_message]
                self._started = True
            else:
                self._history.extend([turn_message, assistant_message])
            self._pending_tool_results = []
            self._last_prompt_tokens = usage.prompt_tokens
            if usage.prompt_tokens >= self.context_budget_tokens:
                self._compact_next = True

        return ProviderResponse(
            content=assistant_text,
            tool_calls=calls,
            usage=usage,
            provider_response_id=(
                _get(response, "ResponseMetadata", {}).get("RequestId")
                if isinstance(_get(response, "ResponseMetadata"), dict)
                else None
            ),
            reasoning=reasoning,
            conversation_reset=compaction_used,
            previous_response_id_sent=False,
            served_model=(str(served) if served is not None else None),
            output_status=status,
            incomplete_reason=incomplete_reason,
            max_output_tokens=output_limit,
            output_cap_inferred=output_cap_inferred,
            checkpoint_input=(
                json.dumps(turn_message, sort_keys=True) if compaction_used else None
            ),
            request_meta=request_meta,
            compaction_usage=compaction_usage,
            compaction_summary=compaction_summary,
        )

    def _send(
        self,
        kwargs: dict[str, Any],
        request_meta: dict[str, Any],
        timeout_seconds: float | None,
        *,
        allow_overflow: bool = False,
    ) -> Any:
        """Issue a Converse request with bounded retries.

        A too-long-context ValidationException is raised as ContextOverflowError
        under allow_overflow so the caller can compact and retry; throttling,
        timeouts and the transient 5xx classes are retried up to
        request_retries times with a short backoff. The read
        timeout is set on the client from timeout_seconds at construction (a
        botocore ReadTimeoutError then surfaces as a ProviderRequestError), so
        the per-call value is not re-applied here.
        """

        del timeout_seconds
        client, created = self._client()
        request_meta["client_created"] = created
        attempts = 0
        kwargs = self._with_cache_points(kwargs)
        while True:
            try:
                return client.converse(**kwargs)
            except Exception as exc:
                if allow_overflow and _is_converse_overflow(exc):
                    raise ContextOverflowError(str(exc)) from exc
                retryable = (
                    _is_converse_throttle(exc)
                    or _is_converse_transient(exc)
                    or isinstance(exc, (TimeoutError, OSError))
                )
                if retryable and attempts < self.request_retries:
                    attempts += 1
                    request_meta["converse_retries"] = attempts
                    request_meta.setdefault("converse_retry_errors", []).append(
                        type(exc).__name__
                    )
                    time.sleep(min(2.0, 0.5 * (2 ** (attempts - 1))))
                    continue
                raise ProviderRequestError(str(exc)) from exc
