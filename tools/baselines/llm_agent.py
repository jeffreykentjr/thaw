#!/usr/bin/env python3
"""Vanilla LLM baseline agent for Thaw. Uses local LM Studio (Qwen 3.5) for decisions."""

import argparse
import asyncio
import copy
import hashlib
import json
import math
import os
import random
import re
import statistics
import sys
import time
import uuid
from pathlib import Path

# Add project root to path so openreward imports work.
_project_root = str(Path(__file__).resolve().parents[2])
_tools_root = str(Path(__file__).resolve().parents[1])
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
if _tools_root not in sys.path:
    sys.path.insert(0, _tools_root)

# openai is only required for the LM Studio provider path (the Mantle path
# constructs its client lazily inside llm_providers.make_mantle_client).
# Guarded so the pure-helper surface (build_tools, build_system_message,
# classify_final_outcome, ...) stays importable and testable without it.
try:
    from openai import OpenAI
except ModuleNotFoundError:
    OpenAI = None
from pydantic import ValidationError

from llm_providers import (
    CONVERSE_EFFORT_SEMANTICS,
    DEFAULT_ENDPOINT,
    DEFAULT_LOCAL_API_KEY,
    ENDPOINTS,
    REASONING_REPLAY_MODES,
    SUMMARY_FALLBACK,
    SUMMARY_MAX_OUTPUT_TOKENS,
    JEV_DEFAULT_MODEL,
    ConverseProvider,
    JevProvider,
    LmStudioProvider,
    MantleProvider,
    ProviderRequestError,
    base_url_host,
    model_ids_match,
)
# The fake Responses client is an optional module (it ships with the provider
# layer). Guarded so this file stays importable when it is absent; the fake
# provider path then fails closed with a clear message.
try:
    from fake_responses_client import (
        FakeResponsesClient,
        PrefixCache,
        RoundRobinPolicy,
        ScriptedPolicy,
    )
except ModuleNotFoundError:
    FakeResponsesClient = None
    PrefixCache = None
    RoundRobinPolicy = None
    ScriptedPolicy = None
from openreward.observation import _mechanics_json, render_observation_json
from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    AdvanceTicksParams,
    WaitForParams,
    MoveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
    RepelParams,
    GetRulesParams,
)
from trace_schema import build_trace_entry


# -- OpenAI function-calling tool definitions --

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "observe",
            "description": (
                "Observe an agent's current state. Free, no action consumed. "
                "Use this to survey your team before deciding what to do."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to observe (0-3)",
                    },
                },
                "required": ["agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "advance_ticks",
            "description": (
                "Advance a paused non-blocking simulation by an explicit number "
                "of ticks, then observe one agent. Use this to progress multiple "
                "concurrent in-flight actions without replacing them."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "ticks": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 1000,
                        "description": "Paused simulator ticks to advance (1-1000)",
                    },
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent whose observation to return",
                    },
                },
                "required": ["ticks", "agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "wait_for",
            "description": (
                "Advance a paused non-blocking simulation until the selected "
                "agent's current action resolves, while every other agent also "
                "continues progressing."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent whose in-flight action to await",
                    },
                    "max_ticks": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 1000,
                        "description": "Safety cap for paused ticks (default 1000)",
                    },
                },
                "required": ["agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_to",
            "description": (
                "Move an agent across the zone graph. Provide exactly one of "
                "target_zone (auto-pathfinds across the graph one route at a time) "
                "or target_route (travels along that specific route from the agent's "
                "current zone to the route's other endpoint). Same-zone Move = no-op "
                "success in one tick. While ON a route, gather/deposit return "
                "FailedPrecondition -- reach the destination zone first. Per-tick "
                "energy on a route scales with route terrain; flooded routes are "
                "impassable. In continuous mode this may return pending while the "
                "agent is still traveling; in synchronous mode the tool blocks "
                "until the move resolves."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "target_zone": {
                        "type": "integer",
                        "description": (
                            "Destination zone ID. Auto-pathfinds across the graph."
                        ),
                    },
                    "target_route": {
                        "type": "integer",
                        "description": (
                            "Route ID to travel along. Sends the agent to the "
                            "route's other endpoint from its current zone."
                        ),
                    },
                },
                "required": ["agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gather",
            "description": (
                # Config-neutral base text; build_tools overwrites it with the
                # episode's concrete gather_duration (#187).
                "Command an agent to gather from a resource node. Provide "
                "either resource_node (the node_id from the available_actions "
                "block) or resource_type (GeothermalOre/CryoCrystal/"
                "XenofloraSample). Takes the configured gather duration. The "
                "agent must be IN the resource node's zone (Location: IN ZONE "
                "Z<k>); on-route agents get FailedPrecondition."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "resource_node": {
                        "type": "integer",
                        "description": "Resource node ID to gather from",
                    },
                    "resource_type": {
                        "type": "string",
                        "description": (
                            "Resource type name (GeothermalOre, CryoCrystal, "
                            "or XenofloraSample). Resolves to a matching node "
                            "in the agent's current zone."
                        ),
                    },
                },
                "required": ["agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "process",
            "description": (
                # Config-neutral base text; build_tools overwrites it with the
                # episode's concrete process_duration (#187).
                "Process a raw resource into goods at a station. Takes the "
                "configured process duration. "
                "In continuous mode this may return pending; in synchronous mode the tool "
                "blocks until the action resolves. "
                "GeothermalOre -> HeatCell, CryoCrystal -> FuelRod, "
                "XenofloraSample -> FilterCompound."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "input_slot": {
                        "type": "integer",
                        "description": "Inventory slot index containing raw resource",
                    },
                    "station": {
                        "type": "integer",
                        "description": "Processing station ID",
                    },
                },
                "required": ["agent_id", "input_slot", "station"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deposit",
            "description": (
                "Deposit goods from inventory into the outpost. "
                "Instant action. Depositing refills the corresponding subsystem buffer."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "target": {
                        "type": "integer",
                        "description": "Target entity ID (outpost)",
                    },
                    "slot": {
                        "type": "integer",
                        "description": "Inventory slot index to deposit from",
                    },
                },
                "required": ["agent_id", "target", "slot"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "repel",
            "description": (
                "Contribute to repelling a leviathan in a zone. In continuous mode this may "
                "return pending; in synchronous mode the tool blocks until the action resolves. "
                "Requires 3 agents contributing within a time window to succeed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "zone": {
                        "type": "integer",
                        "description": "Zone ID where the leviathan is",
                    },
                },
                "required": ["agent_id", "zone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_rules",
            "description": (
                "Retrieve the full game rules reference. "
                "Use this to look up specific mechanics mid-episode."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


def _agent_id_description(agent_count):
    upper = max(0, int(agent_count) - 1)
    return f"Agent to command (0-{upper})"


def _observe_agent_description(agent_count):
    upper = max(0, int(agent_count) - 1)
    return f"Agent to observe (0-{upper})"


def build_tools(
    agent_count,
    *,
    synchronous,
    sync_tool_mode="blocking",
    latency_replay=False,
    gather_duration=15,
    process_duration=30,
):
    """Build a task-aware tool schema for the current environment.

    gather_duration / process_duration come from episode_info["params"]
    (threaded by the caller after env.setup()), mirroring the harness's
    _apply_config_derived_tool_docs (#187) so tool docstrings track the real
    config instead of a hardcoded 15/30 assumption -- mini variants divide
    the durations down.
    """
    tools = copy.deepcopy(TOOLS)
    if not synchronous or sync_tool_mode != "nonblocking" or latency_replay:
        tools = [
            item for item in tools
            if item["function"]["name"] not in {"advance_ticks", "wait_for"}
        ]

    if synchronous and sync_tool_mode in {"legacy_pending", "nonblocking"}:
        clock_guidance = (
            "Simulation time advances automatically from replayed inference "
            "latency between turns. "
            if latency_replay else
            "Command other agents, then use advance_ticks or wait_for to progress time. "
        )
        long_action_note = (
            "In paused non-blocking mode, dispatch advances one tick and returns "
            "started or pending. Do not replace an in-flight action; command other "
            f"agents. {clock_guidance}"
        )
    else:
        long_action_note = (
            "In continuous mode this may return pending while the action is still in progress; "
            "in synchronous mode the tool blocks until the action resolves. "
        )

    for tool in tools:
        function = tool["function"]
        properties = function["parameters"]["properties"]
        if "agent_id" in properties:
            if function["name"] == "observe":
                properties["agent_id"]["description"] = _observe_agent_description(agent_count)
            else:
                properties["agent_id"]["description"] = _agent_id_description(agent_count)

    tool_by_name = {tool["function"]["name"]: tool for tool in tools}
    if synchronous and not latency_replay:
        observe_note = (
            "Submits no action and does not advance the paused simulation or "
            "interrupt an in-flight action."
        )
    elif latency_replay:
        observe_note = (
            "Submits no action and does not interrupt an in-flight action, but "
            "the model call's replayed latency advances simulated time before "
            "the next turn."
        )
    else:
        observe_note = (
            "Submits no action and does not interrupt an in-flight action, but "
            "the realtime world continues ticking."
        )
    tool_by_name["observe"]["function"]["description"] = (
        "Observe an agent's current state. " + observe_note + " Use this when "
        "state is needed; avoid redundant polling."
    )
    tool_by_name["move_to"]["function"]["description"] = (
        "Move an agent across the zone graph. Provide exactly one of target_zone "
        "(auto-pathfinds across the graph) or target_route (travels along that "
        "specific route to its other endpoint). Same-zone Move = no-op success in "
        "one tick. While ON a route, gather/deposit return FailedPrecondition. "
        "The current route edge is committed: retargeting changes the final "
        "destination only after the agent reaches the next endpoint. "
        "Per-tick energy on a route scales with route terrain. "
        f"{long_action_note}"
    )
    tool_by_name["gather"]["function"]["description"] = (
        "Command an agent to gather from a resource node. Provide either "
        "resource_node (node_id from available_actions) or resource_type "
        "(GeothermalOre/CryoCrystal/XenofloraSample, resolves to a node in "
        f"the agent's current zone). Takes {gather_duration} ticks and fills "
        "one empty inventory slot with up to 5 units; repeat to fill available "
        "slots before a return trip when subsystem runway permits. "
        f"{long_action_note}"
        "Agent must be IN the resource node's zone (Location: IN ZONE Z<k>); "
        "on-route agents get FailedPrecondition."
    )
    tool_by_name["process"]["function"]["description"] = (
        f"Process a raw resource into goods at the outpost. Takes "
        f"{process_duration} ticks normally, doubled to "
        f"{process_duration * 2} ticks while the Power subsystem is offline. "
        f"{long_action_note}"
        "Processes one slot per call. GeothermalOre -> HeatCell (0.8 yield), "
        "CryoCrystal -> FuelRod (0.6), XenofloraSample -> FilterCompound "
        "(0.7); output is round(quantity * quality * yield), minimum 1. A "
        "full raw inventory is processable; output replaces its input slot "
        "when no spare slot exists."
    )
    tool_by_name["deposit"]["function"]["description"] = (
        "Deposit one processed inventory slot into the outpost. Instant "
        "action. Each good unit refills one point of the corresponding "
        "subsystem buffer, capped at buffer_max."
    )
    tool_by_name["repel"]["function"]["description"] = (
        "Contribute to repelling a leviathan in a zone. "
        f"{long_action_note}"
        "Requires 3 agents contributing within a time window to succeed."
    )
    return tools


# -- Tool dispatch --

_DISPATCH = {
    "observe": lambda env, args: env.observe(ObserveParams(**args)),
    "advance_ticks": lambda env, args: env.advance_ticks(AdvanceTicksParams(**args)),
    "wait_for": lambda env, args: env.wait_for(WaitForParams(**args)),
    "move_to": lambda env, args: env.move_to(MoveParams(**args)),
    "gather": lambda env, args: env.gather(GatherParams(**args)),
    "process": lambda env, args: env.process(ProcessParams(**args)),
    "deposit": lambda env, args: env.deposit(DepositParams(**args)),
    "repel": lambda env, args: env.repel(RepelParams(**args)),
    "get_rules": lambda env, args: env.get_rules(GetRulesParams()),
}


def dispatch_tool_call(env, name, args):
    """Execute a tool call on the environment. Returns (ToolOutput, text)."""
    fn = _DISPATCH.get(name)
    if fn is None:
        return None, f"Unknown tool: {name}"
    result = fn(env, args)
    if hasattr(result, "__await__"):
        result = asyncio.run(result)
    text = result.blocks[0].text if result.blocks else "(no output)"
    return result, text


# Tools whose result is an agent observation: the LLM receives these as
# structured JSON (S3, #208). get_rules returns a rules reference, not an
# observation, so it keeps its text payload.
_OBSERVATION_TOOLS = frozenset(
    {
        "observe", "advance_ticks", "wait_for", "move_to", "gather",
        "process", "deposit", "repel",
    }
)

# Tools that actually dispatch an action to the sim (a decision that consumes
# the control loop). observe and get_rules are free/no-action and are excluded
# from the realized-cadence measurement (S4, #209).
_DISPATCH_ACTION_TOOLS = frozenset(
    {"move_to", "gather", "process", "deposit", "repel"}
)


def _observation_json_content(
    env, agent_id, metadata, char_limit, *, drop_mechanics=False,
    outcome_currency=False,
):
    """Build the JSON tool-result content for an observation-returning tool.

    Reads the current structured state from the environment bridge and renders
    it through openreward.observation.render_observation_json, then fits it to
    the char budget structurally (never a mid-JSON string slice) so the payload
    is always valid JSON. Returns a JSON string.

    drop_mechanics removes the config-derived mechanics block from the per-turn
    payload. That block is byte-identical on every turn of an episode, so when
    the system prompt carries it once (see mechanics_block_text) repeating it
    per observation only re-bills static tokens.

    outcome_currency adds agent.last_action_outcome.is_current (see
    render_observation_json); off by default so the archived instrument's
    observation payload is unchanged.
    """
    all_obs = {}
    if env.bridge is not None:
        all_obs = env.bridge.get_all_latest() or {}
    obs_for_agent = all_obs.get(agent_id)
    if obs_for_agent is None:
        obs_for_agent = all_obs.get(str(agent_id), {})
    commanded_targets = {}
    target_getter = getattr(env, "commanded_target_zones", None)
    if callable(target_getter):
        commanded_targets = target_getter() or {}
    obs_json = render_observation_json(
        agent_id,
        obs_for_agent,
        all_obs,
        env.episode_info,
        last_action_metadata=(metadata or None),
        commanded_targets=commanded_targets,
        outcome_currency=outcome_currency,
    )
    if drop_mechanics:
        obs_json = dict(obs_json)
        obs_json.pop("mechanics", None)
    return _fit_observation_json(obs_json, char_limit)


def _sha256_text(value):
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()


# Sections dropped, in order, to fit the char budget. self/base/mechanics/action
# are never dropped -- they carry the immediate control state and the
# config-derived truth block. available_actions is reduced to a compact form
# only as a last resort.
_JSON_TRUNCATION_ORDER = (
    "events",
    "messages",
    "visible_fauna",
    "mechanics",
    "visible_routes",
    "team",
    "world",
)


def _fit_observation_json(obs_json, char_limit):
    """Serialize obs_json to at most char_limit chars, always valid JSON.

    Overflow is handled by dropping whole optional sections in priority order
    (least useful first), then by compacting available_actions, and finally by
    marking the payload truncated. The core (tick, agent, base, mechanics,
    action) is preserved so the #186/#187 truth block always survives.
    """
    def dump(d):
        return json.dumps(d, separators=(",", ":"))

    payload = dict(obs_json)
    text = dump(payload)
    if len(text) <= char_limit:
        return text

    dropped = []
    for key in _JSON_TRUNCATION_ORDER:
        if key in payload:
            payload.pop(key, None)
            dropped.append(key)
            text = dump(payload)
            if len(text) <= char_limit:
                payload["_truncated"] = dropped
                return dump(payload)

    # Last resort: compact available_actions to counts + can_move only.
    aa = payload.get("available_actions")
    if isinstance(aa, dict):
        payload["available_actions"] = {
            "can_gather_count": len(aa.get("can_gather", []) or []),
            "can_process_count": len(aa.get("can_process", []) or []),
            "can_deposit_count": len(aa.get("can_deposit", []) or []),
            "can_move": bool(aa.get("can_move", False)),
            "can_repel": aa.get("can_repel"),
        }
        dropped.append("available_actions_detail")
    payload["_truncated"] = dropped
    text = dump(payload)
    if len(text) > char_limit:
        # Even the preserved core (tick, agent, base, action) plus a compacted
        # action list exceeds the contract. This is a genuine core overflow,
        # distinct from dropping optional sections (#277): the caller makes it a
        # terminal outcome the runner does not retry, rather than delivering a
        # trimmed-but-valid observation.
        payload["_core_overflow"] = True
        return dump(payload)
    return text


def realized_cadence_from_dispatch_ticks(dispatch_ticks):
    """Realized cadence stats from the ordered dispatch ticks.

    dispatch_ticks is the sim/advanced tick at which each successive DISPATCHED
    action was issued (the tick_before of that step). The realized gap is the
    delta between consecutive dispatch ticks, mirroring LatencyGate's
    realized_mean_gap / realized_cv semantics exactly:

      - mean_gap: mean of the inter-dispatch deltas, or None when fewer than
        two dispatches were recorded (no gap exists).
      - cv: population stdev / mean of the deltas, or None when fewer than two
        deltas exist (a single-dispatch or two-dispatch episode). This is why a
        single-dispatch episode yields cv None rather than crashing.

    Returns (mean_gap, cv, dispatch_count).
    """
    gaps = [
        dispatch_ticks[i] - dispatch_ticks[i - 1]
        for i in range(1, len(dispatch_ticks))
    ]
    mean_gap = statistics.fmean(gaps) if gaps else None
    if len(gaps) >= 2 and mean_gap:
        cv = statistics.pstdev(gaps) / mean_gap
    else:
        cv = None
    return mean_gap, cv, len(dispatch_ticks)


def build_llm_gate_metadata(
    dispatch_ticks,
    *,
    realtime,
    tick_rate,
    latency_replay_rate=None,
    injected_latency=False,
):
    """Build the RESULT_JSON "gate" dict for the LLM stratum (S4, #209).

    Shape-compatible with the scripted agents' LatencyGate.result_metadata so
    downstream analysis reads one cadence schema across strata. The LLM has no
    LatencyGate, so every nominal field is null and gate_active is False; the
    realized_* fields are computed from the trace of dispatched actions.

    Gap units differ by arm and are recorded in gap_unit: realtime measures the
    gap in sim ticks that elapsed between dispatches while the model was
    thinking; paused (synchronous, no-realtime) measures the advanced ticks the
    bridge stepped between dispatches. In both, the gap is tick_before[i] -
    tick_before[i-1] over successive dispatched actions.
    """
    mean_gap, cv, dispatch_count = realized_cadence_from_dispatch_ticks(
        dispatch_ticks
    )
    return {
        # Shared keys (mirror _latency_gate.result_metadata):
        "scope": "llm",
        "gate_active": False,
        "requested_interval_k": None,
        "nominal_interval_k": None,
        "nominal_jitter_cv": None,
        "jitter_seed": None,
        "realized_mean_gap": mean_gap,
        "realized_cv": cv,
        "realized_dispatch_count": dispatch_count,
        # No K-gate boundary mechanism exists for the LLM path, so these gate
        # counters have no analog. Null (not 0) signals not-applicable rather
        # than "measured zero".
        "missed_boundary_redraws": None,
        "rate_limit_skips": None,
        "k0_k1_identical_by_design": False,
        # LLM-specific descriptors of the cadence arm:
        "mode": clock_mode_label(
            realtime=realtime,
            latency_replay_rate=latency_replay_rate,
            injected_latency=injected_latency,
        ),
        "tick_rate": (
            latency_replay_rate if latency_replay_rate is not None
            else tick_rate if realtime
            else None
        ),
        "gap_unit": (
            "base_ticks" if latency_replay_rate is not None
            else "sim_ticks" if realtime
            else "advanced_ticks"
        ),
    }


def clock_mode_label(*, realtime, latency_replay_rate, injected_latency=False):
    """One label for the clock arm, shared by the gate dict, the trace header,
    and RESULT_JSON. The injected arm runs on the replay clock but substitutes
    a drawn latency for the measured one (Amendment 1, B5)."""
    if latency_replay_rate is not None and injected_latency:
        return "injected_latency"
    if latency_replay_rate is not None:
        return "latency_replay"
    if realtime:
        return "realtime"
    return "paused"


def latency_replay_ticks(
    elapsed_seconds: float,
    tick_rate: float,
    fractional_carry: float = 0.0,
) -> tuple[int, float]:
    """Convert measured latency to base ticks without per-turn rounding bias."""
    if elapsed_seconds < 0.0:
        raise ValueError("elapsed_seconds must be non-negative")
    if tick_rate <= 0.0:
        raise ValueError("tick_rate must be positive")
    total = fractional_carry + elapsed_seconds * tick_rate
    whole_ticks = math.floor(total + 1e-12)
    return whole_ticks, total - whole_ticks


INJECTED_LATENCY_KIND = "injected_latency_draws"


def injected_values_sha256(values_ms) -> str:
    """Canonical digest of a draw pool: sha256 of the compact JSON list."""
    text = json.dumps(list(values_ms), separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_injected_latency(path, expected_model: str) -> dict:
    """Load and validate an injected-latency draw file (Amendment 1, B5).

    The file is produced by tools/experiments/build_injected_latency.py from
    the campaign replay arm's own measured per-call latencies. Validation is
    strict: the pool must be the declared kind, self-consistent in length and
    digest, finite and non-negative, and generated from the same model the
    episode runs, so an injected arm can never be dosed with another model's
    latencies.
    """
    path = Path(path)
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: expected a JSON object")
    if payload.get("kind") != INJECTED_LATENCY_KIND:
        raise ValueError(
            f"{path}: kind must be {INJECTED_LATENCY_KIND!r}, "
            f"got {payload.get('kind')!r}"
        )
    values = payload.get("values_ms")
    if not isinstance(values, list) or not values:
        raise ValueError(f"{path}: values_ms must be a non-empty list")
    cleaned = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{path}: non-numeric latency value {value!r}")
        value = float(value)
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(f"{path}: latency value {value!r} is not finite and non-negative")
        cleaned.append(value)
    declared_n = payload.get("n")
    if declared_n != len(cleaned):
        raise ValueError(f"{path}: n={declared_n!r} but values_ms has {len(cleaned)} entries")
    digest = injected_values_sha256(values)
    if payload.get("values_sha256") != digest:
        raise ValueError(
            f"{path}: values_sha256 mismatch (declared "
            f"{payload.get('values_sha256')!r}, computed {digest!r})"
        )
    model = payload.get("model")
    if model != expected_model:
        raise ValueError(
            f"{path}: draw pool is for model {model!r}, episode runs {expected_model!r}"
        )
    return {
        "values_ms": cleaned,
        "n": len(cleaned),
        "sha256": digest,
        "model": model,
        "source_run": payload.get("source_run"),
        "source_condition_id": payload.get("source_condition_id"),
        "seeds": payload.get("seeds"),
        "path": str(path),
    }


def make_injected_sampler(values_ms, seed):
    """Deterministic with-replacement sampler over the draw pool."""
    pool = list(values_ms)
    rng = random.Random(int(seed))
    return lambda: rng.choice(pool)


# -- Context management --

# Conservative chars-per-token ratio for Thaw's dense numeric/coordinate content.
# Thaw observations contain coordinates, IDs, and short tokens that tokenize
# closer to 1:1 with characters than typical English prose (~3.5).
CHARS_PER_TOKEN = 2.5
PRIMARY_OBSERVATION_CHAR_LIMIT = 6000

STATE_SNAPSHOT_PREFIX = "STATE SNAPSHOT (json):\n"
COMPACTION_MODES = ("turns", "tokens")
DEFAULT_COMPACTION_MODE = "tokens"
DEFAULT_CONTEXT_BUDGET_TOKENS = 120000
COMPACTION_PROMPT_PARAGRAPH = (
    "\n\nCONTEXT COMPACTION: your conversation history is compacted when it "
    "grows past a token budget. You will be asked to write a summary for your "
    "future self, and the earlier history is then replaced by that summary "
    "plus a state snapshot (each agent's zone or route, energy, inventory, "
    "last action and commanded target; base buffers; node quantities and "
    "zones; recent commands). Keep your plan and each agent's role "
    "explicit in your reasoning so the summary can carry them."
)


def _in_flight(outcome):
    """True while a multi-tick action is still running (started or pending)."""
    if not outcome:
        return False
    return str(outcome.get("result") or "") in {"started", "pending"}


def _zone_lookup(episode_info):
    """zone_id -> (x, y) from the registration EpisodeInfo, for placing nodes."""
    zones = {}
    for zone in (episode_info or {}).get("zones", []) or []:
        pos = zone.get("position") or {}
        try:
            zones[int(zone.get("zone_id"))] = (float(pos.get("x")), float(pos.get("y")))
        except (TypeError, ValueError):
            continue
    return zones


def _node_zone(resource, zone_positions, gather_zone_by_node):
    """The zone a visible node sits in.

    VisibleResource carries a position but no zone field. Nodes are placed at
    zone centers, so the nearest zone position identifies the zone exactly;
    a node an agent can gather from is in that agent's current zone, which is
    used when the position is missing. None when neither source applies.
    """
    node_id = resource.get("node_id")
    if node_id in gather_zone_by_node:
        return gather_zone_by_node[node_id]
    pos = resource.get("position") or {}
    try:
        x, y = float(pos.get("x")), float(pos.get("y"))
    except (TypeError, ValueError):
        return None
    best = None
    for zone_id, (zx, zy) in sorted(zone_positions.items()):
        dist = (zx - x) ** 2 + (zy - y) ** 2
        if best is None or dist < best[0]:
            best = (dist, zone_id)
    return best[1] if best is not None else None


def _usage_int(usage, field: str) -> int:
    """An integer usage field, zero when the usage object or field is absent."""
    if usage is None:
        return 0
    return int(getattr(usage, field, 0) or 0)


def build_state_snapshot(env):
    """Deterministic structured state for the compaction record.

    Read from the live sim (every agent's latest observation plus the env's
    command bookkeeping); no model call. Agents and nodes are sorted by id so
    two snapshots of the same state serialize identically.
    """
    bridge = getattr(env, "bridge", None)
    all_obs = bridge.get_all_latest() if bridge else {}
    all_obs = all_obs or {}
    zone_positions = _zone_lookup(getattr(env, "episode_info", None) or {})
    gather_zone_by_node = {}
    for obs in all_obs.values():
        obs = obs or {}
        ss = obs.get("self_state") or {}
        loc = ss.get("location") or {}
        if loc.get("kind") != "in_zone" or ss.get("current_zone") is None:
            continue
        actions = obs.get("available_actions") or {}
        for target in actions.get("can_gather") or []:
            if isinstance(target, dict) and target.get("node_id") is not None:
                gather_zone_by_node[target["node_id"]] = ss.get("current_zone")
    targets = {}
    getter = getattr(env, "commanded_target_zones", None)
    if callable(getter):
        targets = {int(k): v for k, v in (getter() or {}).items()}
    history = []
    getter = getattr(env, "command_history", None)
    if callable(getter):
        history = list(getter() or [])
    tick = 0
    agents = []
    nodes = {}
    base = None
    for raw_id, obs in sorted(all_obs.items(), key=lambda kv: int(kv[0])):
        aid = int(raw_id)
        obs = obs or {}
        tick = max(tick, int(obs.get("tick", 0) or 0))
        ss = obs.get("self_state") or {}
        loc = ss.get("location") or {}
        outcome = obs.get("last_action_outcome") or {}
        executed = outcome.get("action_executed") or {}
        entry = {
            "agent_id": aid,
            "zone_id": (
                None if loc.get("kind") == "on_route" else ss.get("current_zone")
            ),
            "route_id": loc.get("route_id") if loc.get("kind") == "on_route" else None,
            "energy": round(float(ss.get("energy", 0.0) or 0.0), 3),
            "inventory": [
                {"item": slot.get("item_type"), "quantity": slot.get("quantity", 0)}
                for slot in (ss.get("inventory") or [])
            ],
            "last_action": {
                "type": executed.get("action_type"),
                "result": outcome.get("result"),
                "in_flight": _in_flight(outcome),
            },
            "target_zone": targets.get(aid),
        }
        agents.append(entry)
        for res in obs.get("visible_resources") or []:
            nid = res.get("node_id")
            if nid is None:
                continue
            nodes[nid] = {
                "node_id": nid,
                "type": res.get("resource_type"),
                "zone_id": _node_zone(res, zone_positions, gather_zone_by_node),
                "quantity": res.get("estimated_quantity"),
                "quantity_max": res.get("quantity_max"),
                "quality": res.get("estimated_quality"),
                "regen_rate": res.get("regen_rate"),
                "accessible": bool(res.get("accessible", False)),
                "gathered_by": res.get("being_gathered_by"),
            }
        if base is None and obs.get("base_status"):
            bs = obs.get("base_status") or {}
            base = {"integrity": round(float(bs.get("integrity", 0.0) or 0.0), 3)}
            for lane in ("thermal", "power", "biofilter"):
                sub = bs.get(lane) or {}
                base[lane] = {
                    "buffer": round(float(sub.get("buffer", 0.0) or 0.0), 3),
                    "operational": bool(sub.get("operational", False)),
                }
    return {
        "tick": tick,
        "agents": agents,
        "base": base,
        "nodes": [nodes[k] for k in sorted(nodes, key=lambda k: str(k))],
        "recent_commands": [
            {"tick": int(t), "agent_id": int(aid), "command": str(text)}
            for (t, aid, text) in history[-20:]
        ],
    }


def state_snapshot_message(env):
    """The STATE SNAPSHOT user message the provider reads only at compaction."""
    snapshot = build_state_snapshot(env)
    body = json.dumps(snapshot, sort_keys=True, separators=(",", ":"))
    return {"role": "user", "content": STATE_SNAPSHOT_PREFIX + body}


class RollingSummary:
    """Rolling buffer of recent action summaries."""

    def __init__(self, max_chars=4000):
        self.max_chars = max_chars
        self.buffer = ""

    def update(self, step, tick, action_name, agent_id, outcome_snippet):
        line = f"[t{tick}] agent{agent_id}:{action_name}->{outcome_snippet[:40]}\n"
        self.buffer += line
        if len(self.buffer) > self.max_chars:
            self.buffer = self.buffer[-self.max_chars:]

    def as_text(self):
        return self.buffer.strip()


class ContextManager:
    """Token-budget-aware message history manager."""

    def __init__(self, max_tokens, system_message):
        self.max_tokens = max_tokens
        self.system_msg = {"role": "system", "content": system_message}
        self.system_tokens = self._estimate_tokens(system_message)
        self.summary = RollingSummary()
        self.messages = []  # excludes system msg and summary
        # Set only for the stateless Mantle path: a callable returning the
        # STATE SNAPSHOT user message. The provider reads it at compaction
        # time only; it never enters the per-turn wire input.
        self.snapshot_provider = None

    def _estimate_tokens(self, text):
        """Conservative token estimate for dense numeric/coordinate content."""
        if not text:
            return 0
        return max(1, int(len(str(text)) / CHARS_PER_TOKEN))

    def add_message(self, msg):
        """Add a message to history."""
        self.messages.append(msg)
        self._trim_to_budget()

    def get_messages(self):
        """Return full message list for API call."""
        result = [self.system_msg]
        summary_text = self.summary.as_text()
        if summary_text:
            result.append({"role": "user", "content": f"ACTION HISTORY (recent):\n{summary_text}"})
        if self.snapshot_provider is not None and any(
            m.get("role") in ("assistant", "tool") for m in self.messages
        ):
            # Not before the first model response: the provider's first call
            # sends every user message, and the snapshot must stay off the
            # per-turn wire (it is read only at compaction).
            snapshot = self.snapshot_provider()
            if snapshot:
                result.append(snapshot)
        result.extend(self.messages)
        return result

    def available_budget_for_content(self):
        """Return estimated tokens remaining for new content (e.g. observation truncation)."""
        used = self._total_tokens()
        remaining = self.max_tokens - used
        # Reserve some headroom for the model's response and message overhead
        return max(200, remaining - 500)

    def _trim_to_budget(self):
        """Trim messages to fit within token budget."""
        # Always keep: system + summary + last 4 messages (2 tool call/result pairs)
        min_keep = 4

        while len(self.messages) > min_keep:
            total = self._total_tokens()
            if total <= self.max_tokens:
                break
            first = self.messages[0]
            if first.get("role") == "assistant" and first.get("tool_calls"):
                call_ids = {
                    call.get("id") for call in first.get("tool_calls", [])
                    if call.get("id")
                }
                end = 1
                while end < len(self.messages) and self.messages[end].get("role") == "tool":
                    if self.messages[end].get("tool_call_id") in call_ids:
                        end += 1
                    else:
                        break
                # Remove the assistant call and all of its adjacent results as
                # one unit, even when the unit crosses the nominal last-four
                # boundary. Structural validity is more important than an
                # arbitrary message count (#249).
                del self.messages[:end]
            else:
                # Standalone user/assistant messages are safe to remove. Any
                # pre-existing orphaned tool result is removed rather than
                # protected forever (#249).
                del self.messages[0]

        # If still over budget, truncate tool result contents
        if self._total_tokens() > self.max_tokens:
            for msg in self.messages[:-min_keep]:
                if msg.get("role") == "tool" and len(msg.get("content", "")) > 400:
                    msg["content"] = msg["content"][:400] + "\n[truncated]"

    def _total_tokens(self):
        total = self.system_tokens
        summary_text = self.summary.as_text()
        if summary_text:
            total += self._estimate_tokens(summary_text) + 20  # overhead
        for msg in self.messages:
            content = msg.get("content") or ""
            total += self._estimate_tokens(content) + 10  # message overhead
            # Tool calls have arguments too
            for tc in msg.get("tool_calls", []):
                total += self._estimate_tokens(tc.get("function", {}).get("arguments", ""))
        return total


# -- Per-step JSONL logging --

class StepLogger:
    """Writes per-step records to a JSONL file for post-hoc analysis."""

    def __init__(
        self,
        path,
        source="local_llm",
        *,
        run_id=None,
        api_model=None,
        realtime=None,
        injected_delay_ms=None,
    ):
        self.path = path
        self.source = source
        self.run_id = run_id
        self.api_model = api_model
        self.realtime = realtime
        self.injected_delay_ms = injected_delay_ms
        self.fh = open(path, "w")

    def log_header(self, **fields):
        record = {
            "trace_schema_version": 2,
            "record_type": "episode_header",
            "source": self.source,
            "run_id": self.run_id,
            **fields,
        }
        self.fh.write(json.dumps(record, sort_keys=True) + "\n")
        self.fh.flush()

    def log(self, step, tick_before, tick_after, action_name, agent_id, tokens_prompt,
            tokens_completion, context_messages, context_est_tokens, action_valid,
            wall_clock_ms, tool_call_json, llm_reasoning, reward, model, config,
            seed, prompt_variant, synchronous, condition_id, *,
            action_result=None, terminal=False, buffer_snapshot=None,
            final_corruption_state=None, extra=None):
        record = build_trace_entry(
            source=self.source,
            run_id=self.run_id,
            model=model,
            config=config,
            seed=seed,
            condition_id=condition_id,
            prompt_variant=prompt_variant,
            synchronous=synchronous,
            step=step,
            tick_before=tick_before,
            tick_after=tick_after,
            agent_id=agent_id,
            action_name=action_name,
            tool_args=tool_call_json,
            action_valid=action_valid,
            action_result=action_result,
            wall_clock_ms=wall_clock_ms,
            reward=reward,
            terminal=terminal,
            buffer_snapshot=buffer_snapshot,
            final_corruption_state=final_corruption_state,
            llm_reasoning=llm_reasoning,
            extra={
                "api_model": self.api_model,
                "realtime": self.realtime,
                "injected_delay_ms": self.injected_delay_ms,
                "tokens_prompt": tokens_prompt,
                "tokens_completion": tokens_completion,
                "context_messages": context_messages,
                "context_est_tokens": context_est_tokens,
                **(extra or {}),
            },
        )
        record["trace_schema_version"] = 2
        record["record_type"] = "step"
        self.fh.write(json.dumps(record) + "\n")
        self.fh.flush()

    def close(self):
        self.fh.close()


# -- LM Studio client --

DEFAULT_BASE_URL = os.environ.get("THAW_LM_STUDIO_BASE_URL", "http://localhost:1234/v1")

def check_lm_studio(base_url):
    """Check if LM Studio is responding."""
    import urllib.request
    import urllib.error
    url = base_url.rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    health_url = url + "/v1/models"
    try:
        req = urllib.request.Request(health_url, method="GET")
        urllib.request.urlopen(req, timeout=3)
        return True
    except (urllib.error.URLError, OSError):
        return False


def resolve_lm_studio_base_url(base_url):
    """Resolve a working LM Studio base URL, trying common local ports."""
    candidates = [base_url]
    if base_url == "http://localhost:1234/v1":
        candidates.append("http://localhost:1235/v1")
    for candidate in candidates:
        if check_lm_studio(candidate):
            return candidate
    return None


def _lm_studio_http_base(base_url):
    url = base_url.rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    return url


def _lm_studio_model_matches(requested_model, key):
    return model_ids_match(requested_model, key)


def list_openai_compatible_models(base_url, timeout=10, api_key=None):
    """Model ids from GET {base}/v1/models on an OpenAI-compatible server.
    The static key goes in the Authorization header (a keyed server would
    otherwise answer 401 to the listing)."""
    import urllib.error
    import urllib.request

    url = _lm_studio_http_base(base_url) + "/v1/models"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise RuntimeError(f"cannot list models at {url}: {exc}") from exc
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, list):
        raise RuntimeError(f"unexpected /v1/models payload at {url}")
    return [str(item.get("id")) for item in data if isinstance(item, dict) and item.get("id")]


def require_openai_compatible_model(base_url, requested_model, models=None, api_key=None):
    """Fail fast unless the requested model is served. Returns the served id
    (the id the server lists, which may drop a publisher prefix)."""
    ids = (
        list_openai_compatible_models(base_url, api_key=api_key)
        if models is None else list(models)
    )
    matches = [m for m in ids if model_ids_match(requested_model, m)]
    if not matches:
        raise RuntimeError(
            f"model {requested_model!r} is not served at {base_url}; "
            f"served ids: {ids or 'none'}"
        )
    return matches[0]


def endpoint_of(args):
    """The provider endpoint of a parsed argument set (mantle unless the
    openai-compatible endpoint was requested)."""
    return getattr(args, "mantle_endpoint", DEFAULT_ENDPOINT) or DEFAULT_ENDPOINT


def local_base_url_of(args):
    """The openai-compatible base URL (flag, then THAW_LM_STUDIO_BASE_URL,
    then localhost), or None on the Bedrock endpoint so that nothing local
    is ever recorded on a Bedrock run."""
    if endpoint_of(args) != "openai-compatible":
        return None
    return getattr(args, "mantle_base_url", None) or DEFAULT_BASE_URL


def ensure_lm_studio_model(base_url, requested_model, context_limit):
    """Ensure LM Studio has a loaded instance with sufficient context; return model/instance id."""
    import urllib.error
    import urllib.request

    http_base = _lm_studio_http_base(base_url)
    try:
        with urllib.request.urlopen(http_base + "/api/v1/models", timeout=10) as response:
            payload = json.load(response)
    except (urllib.error.URLError, OSError, ValueError):
        return requested_model

    for model_info in payload.get("models", []):
        key = model_info.get("key")
        if not _lm_studio_model_matches(requested_model, key):
            continue

        loaded = sorted(
            model_info.get("loaded_instances", []),
            key=lambda inst: int((inst.get("config") or {}).get("context_length") or 0),
        )
        for inst in loaded:
            inst_ctx = int((inst.get("config") or {}).get("context_length") or 0)
            if inst_ctx >= int(context_limit):
                instance_id = inst.get("id") or requested_model
                if instance_id != requested_model:
                    print(f"LM Studio using preloaded instance {instance_id} for context {inst_ctx}")
                return instance_id

        body = json.dumps({
            "model": key,
            "context_length": max(int(context_limit), 4096),
        }).encode("utf-8")
        req = urllib.request.Request(
            http_base + "/api/v1/models/load",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as response:
                load_resp = json.load(response)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            print(f"WARNING: LM Studio load request failed for {requested_model}: {exc}")
            return requested_model

        instance_id = load_resp.get("instance_id") or requested_model
        if instance_id != requested_model:
            print(f"LM Studio loaded {instance_id} for requested model {requested_model}")
        return instance_id

    return requested_model


def require_lm_studio_instance(
    base_url, requested_model, api_model, context_limit
):
    """Fail closed unless one exact requested model instance is loaded."""
    import urllib.error
    import urllib.request

    http_base = _lm_studio_http_base(base_url)
    try:
        with urllib.request.urlopen(
            http_base + "/api/v1/models", timeout=10
        ) as response:
            payload = json.load(response)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise RuntimeError(
            f"cannot verify pinned LM Studio instance: {exc}"
        ) from exc

    matches = []
    for model_info in payload.get("models", []):
        if model_info.get("key") != requested_model:
            continue
        for instance in model_info.get("loaded_instances", []):
            instance_id = instance.get("id")
            instance_context = int(
                ((instance.get("config") or {}).get("context_length")) or 0
            )
            if (
                instance_id == api_model
                and instance_context >= int(context_limit)
            ):
                matches.append(instance)
    if len(matches) != 1:
        raise RuntimeError(
            "pinned LM Studio instance is not uniquely loaded: "
            f"model={requested_model!r} api_model={api_model!r} "
            f"context>={context_limit}, matches={len(matches)}"
        )
    return api_model


MECHANICS_BLOCK_HEADER = "MECHANICS (constant for this episode, JSON):"


def mechanics_block_text(episode_info):
    """Render the config-derived mechanics reference block once for the system
    prompt. The dict is exactly openreward.observation._mechanics_json, the
    same object the JSON observation used to repeat on every turn, serialized
    with sorted keys so the text is deterministic for a given config."""
    return (
        "\n\n" + MECHANICS_BLOCK_HEADER + "\n"
        + json.dumps(_mechanics_json(episode_info), sort_keys=True)
    )


def build_system_message(
    initial_prompt,
    *,
    process_duration=30,
    tick_compression=1.0,
    episode_info=None,
    mechanics_in_system_prompt=False,
    flood_rules=False,
    compaction_mode="turns",
    clock_mode="realtime",
):
    """Build the system message from the initial prompt.

    process_duration and tick_compression come from episode_info["params"]
    (threaded by the caller after env.setup(), #187) so the strategy hints
    quote the active config's numbers: the power-offline example doubles the
    real process duration, and the integrity-drain base is scaled by
    tick_compression exactly as the sim scales it.

    With mechanics_in_system_prompt the constant mechanics block is appended
    once here (mechanics_block_text) and the caller strips it from every
    per-turn observation.
    """
    integrity_base = 0.05 * float(tick_compression or 1.0)
    if clock_mode == "paused":
        observe_hint = (
            "Use observe to inspect an agent; it submits no action, does not "
            "advance the paused simulation, and does not interrupt the current "
            "action."
        )
    elif clock_mode in ("latency_replay", "injected_latency"):
        observe_hint = (
            "Observe submits no action and does not interrupt current work, but "
            "the model call's replayed latency advances simulated time; use it "
            "when state is needed and avoid redundant polling."
        )
    else:
        observe_hint = (
            "Observe submits no action and does not interrupt current work, but "
            "the realtime world continues ticking; avoid redundant polling."
        )
    outpost = (episode_info or {}).get("outpost") or {}
    drain_parts = []
    for lane in ("thermal", "power", "biofilter"):
        rate = float(((outpost.get(lane) or {}).get("drain_rate", 0.0)) or 0.0)
        if rate > 0:
            drain_parts.append(f"{lane}=buffer/{rate:g}")
    runway_formula = (
        " Configured-runway references: " + ", ".join(drain_parts) + "."
        if drain_parts else ""
    )
    strategy = (
        "\n\nSTRATEGY HINTS:\n"
        f"- {observe_hint} Survey your team before deciding what to do.\n"
        "- When in a zone with unknown nodes, call observe first -- it lists every gatherable node with its resource_type, node_id, and current quantity/quality. Don't guess names or IDs.\n"
        "- Watch zone thaw_level. Some resources are thaw-gated (see the NODE DIRECTORY in the initial prompt for thresholds); attempting to gather a node in a zone whose thaw_level is below the gate just fails. Move agents to higher-thaw zones first when waiting for early-game lanes to unlock.\n"
        "- Prioritize the subsystem with the shortest runway, not the smallest "
        "raw buffer: compare buffer / configured drain_rate, then subtract the "
        "time needed to gather, return, process, and deposit. Drain rises up to "
        f"1.5x as thaw progresses.{runway_formula}\n"
        "- Subsystem failure is graceful: when a buffer empties, the subsystem stops being operational and health begins to decay; refilling the buffer before health hits 0 recovers it. Power buffer empty does NOT instantly fail the subsystem.\n"
        f"- Integrity drains 0 when all subsystems are operational and at least {integrity_base:.3f} * n_offline^2 per tick otherwise (cold damage and contamination add more); one offline subsystem is survivable for many ticks, two offline cascades fast.\n"
        "- Movement is graph-constrained: each agent is either IN a zone or ON a route. While ON a route, gather/deposit will fail. Once Move is dispatched it auto-continues; do not reissue it. The current edge is committed: retargeting changes commanded_target_zone, but the agent reaches heading_to_zone before rerouting. Any non-Move action replaces movement.\n"
        "- Assign agents to different resource types for parallelism.\n"
        "- Each gather fills one empty slot with up to 5 raw units. Normally "
        "gather repeatedly to fill the four slots before returning because "
        "travel is expensive; return early only when a subsystem's runway is "
        "shorter than the extra gather plus return/process/deposit time.\n"
        "- Process and deposit one slot per call. Yields are ore->HeatCell 0.8, "
        "crystal->FuelRod 0.6, xenoflora->FilterCompound 0.7, multiplied by "
        "raw quantity and quality then rounded (minimum 1). Each deposited good "
        "adds one buffer point; quality is applied only during processing.\n"
        "- Keep agents near the outpost zone for energy regeneration. Thermal offline throttles regen to 25%, so prioritize thermal recovery if energy is bottlenecking the team.\n"
        f"- Power offline doubles processing duration; if power is offline, expect process tools to take ~{process_duration * 2} ticks instead of {process_duration}.\n"
        "- Watch for fauna threats and low energy.\n"
        "- Call one tool at a time. Each tool call commands one agent.\n"
        "- Focus on observe, move_to, gather, process, deposit, and get_rules.\n"
        "- Do not invent messaging or coordination payloads. Communication tools are not part of this evaluation."
    )
    if flood_rules:
        strategy += (
            "\n- Routes can FLOOD mid-episode and become TEMPORARILY impassable: "
            "visible_routes shows the affected route with traversable=false and "
            "terrain=flooded. An agent already ON a route when it floods freezes "
            "in place -- its position holds, its location stays on_route, and its "
            "Move returns FailedPrecondition and is consumed from the action "
            "buffer. The agent's progress along the edge is saved, so once the "
            "route clears you must reissue a Move for it to resume from where it "
            "stopped; an agent still in a zone auto-paths around flooded edges. "
            "Watch visible_routes and re-dispatch a frozen agent promptly, "
            "because subsystem buffers keep draining while it is stuck."
        )
    message = initial_prompt + strategy
    if compaction_mode == "tokens":
        message += COMPACTION_PROMPT_PARAGRAPH
    if mechanics_in_system_prompt:
        message += mechanics_block_text(episode_info or {})
    return message


def classify_final_outcome(
    *,
    infrastructure_error,
    provider_error,
    wall_budget_exhausted,
    terminal_data,
    observation_contract_overflow=None,
):
    """Apply the preregistered failure precedence to one completed run."""
    if infrastructure_error:
        return "infrastructure_error"
    if observation_contract_overflow:
        return "observation_contract_overflow"
    if terminal_data:
        return terminal_data.get("outcome", "unknown")
    if provider_error:
        return "provider_error"
    if wall_budget_exhausted:
        return "wall_budget_exhausted"
    return "max_steps_reached"


def remaining_request_timeout(
    wall_start, wall_budget, request_timeout, *, now=None
):
    """Bound one provider request by both request and run deadlines."""
    current = time.monotonic() if now is None else now
    remaining = float(wall_budget) - (current - wall_start)
    if remaining <= 0:
        return None
    return max(0.001, min(float(request_timeout), remaining))


def semantic_action_valid(action_result):
    return action_result not in {
        "failed_precondition",
        "tool_error",
        "invalid",
        "error",
    }


# Providers that speak the Mantle Responses shape (the real Bedrock endpoint
# and the offline fake that plugs into the same MantleProvider via
# client_factory). Every Mantle-only knob applies to both.
MANTLE_LIKE_PROVIDERS = frozenset({"mantle", "fake"})


def derive_prompt_cache_key(args):
    """Stable per-episode cache routing key. The run id (batch/condition/seed)
    is used verbatim when present so an infra retry of the same seed starts
    with an identical prefix and can hit the cache; otherwise a model/seed key
    with a short random suffix keeps concurrent local runs apart."""
    run_id = getattr(args, "run_id", None)
    if run_id:
        return str(run_id)
    return f"{args.model}:seed={args.seed}:{uuid.uuid4().hex[:8]}"



def effective_compaction_mode(args):
    """The compaction mode actually used: the chained conversation mode has no
    local history to compact, so it always runs the legacy turn-count reset;
    the stateless mode follows --mantle-compaction-mode (default tokens)."""
    if getattr(args, "mantle_conversation_mode", "stateless") == "chained":
        return "turns"
    return getattr(args, "mantle_compaction_mode", DEFAULT_COMPACTION_MODE)

def mantle_provider_kwargs(args, prompt_cache_key):
    """Cache/conversation kwargs shared by the mantle and fake branches."""
    return {
        "effort": args.reasoning_effort,
        "max_output_tokens": args.max_output_tokens,
        "timeout_seconds": args.request_timeout,
        "reset_interval": args.mantle_reset_interval,
        "conversation_mode": args.mantle_conversation_mode,
        "cache_mode": args.mantle_cache_mode,
        "prompt_cache_key": prompt_cache_key,
        "reasoning_replay": args.mantle_reasoning_replay,
        "dump_input": bool(getattr(args, "mantle_dump_input", False)),
        "compaction_mode": effective_compaction_mode(args),
        "context_budget_tokens": int(
            getattr(args, "mantle_context_budget", DEFAULT_CONTEXT_BUDGET_TOKENS)
        ),
        "endpoint": endpoint_of(args),
        "base_url": local_base_url_of(args),
        "api_key": getattr(args, "mantle_api_key", DEFAULT_LOCAL_API_KEY),
        "send_prompt_cache_key": getattr(args, "mantle_send_prompt_cache_key", None),
        "summary_max_output_tokens": summary_max_output_tokens_of(args),
    }


def summary_max_output_tokens_of(args) -> int:
    """Output cap of the compaction summary call (--mantle-summary-max-output-tokens,
    default the provider's SUMMARY_MAX_OUTPUT_TOKENS)."""
    return int(
        getattr(args, "mantle_summary_max_output_tokens", None)
        or SUMMARY_MAX_OUTPUT_TOKENS
    )


def converse_provider_kwargs(args):
    """Constructor kwargs for the native Converse (open-model) instrument.

    Reuses the generic decoding flags (--reasoning-effort, --max-output-tokens,
    --mantle-summary-max-output-tokens, --request-timeout, --mantle-context-budget)
    that carry the same meaning across instruments; the Responses-only knobs
    (conversation mode, cache mode, reasoning replay) do not apply."""
    return {
        "effort": args.reasoning_effort,
        "max_output_tokens": args.max_output_tokens,
        "timeout_seconds": args.request_timeout,
        "summary_max_output_tokens": summary_max_output_tokens_of(args),
        "context_budget_tokens": int(
            getattr(args, "mantle_context_budget", DEFAULT_CONTEXT_BUDGET_TOKENS)
        ),
        "request_retries": int(getattr(args, "request_retries", 0) or 0),
        "cache_point": bool(getattr(args, "converse_cache_point", False)),
        "dump_input": bool(getattr(args, "mantle_dump_input", False)),
    }


def build_fake_policy(spec, agent_count):
    """Resolve --fake-policy: "roundrobin" or "scripted:<json path>"."""
    if RoundRobinPolicy is None or ScriptedPolicy is None:
        raise RuntimeError(
            "fake_responses_client is not importable; the fake provider "
            "requires the provider layer that ships it"
        )
    if spec == "roundrobin":
        return RoundRobinPolicy(agent_count)
    if spec.startswith("scripted:"):
        path = Path(spec[len("scripted:"):])
        return ScriptedPolicy(json.loads(path.read_text()))
    raise ValueError(f"unknown --fake-policy {spec!r}")


def build_fake_provider(args, agent_count, prompt_cache_key):
    """One shared FakeResponsesClient behind the real MantleProvider so the
    chain/reset/cache code paths are the ones exercised offline."""
    if FakeResponsesClient is None or PrefixCache is None:
        raise RuntimeError(
            "fake_responses_client is not importable; the fake provider "
            "requires the provider layer that ships it"
        )
    shared_fake = FakeResponsesClient(
        build_fake_policy(args.fake_policy, agent_count),
        cache=PrefixCache(),
        cache_simulation=(args.mantle_cache_mode != "off"),
        summary_failures=int(getattr(args, "fake_summary_failures", 0) or 0),
        request_failures=int(getattr(args, "fake_request_failures", 0) or 0),
        request_failure_ms=float(getattr(args, "fake_request_failure_ms", 0.0) or 0.0),
        latency_ms=float(args.fake_latency_ms),
    )
    return MantleProvider(
        model=args.model,
        profile="unused",
        region="unused",
        client_factory=lambda: shared_fake,
        **mantle_provider_kwargs(args, prompt_cache_key),
    )


def cache_telemetry(response):
    """Per-call cache/conversation telemetry for the trace row: every
    request_meta key the provider reports plus the cached-token split from
    usage. Tolerates providers that predate either field."""
    meta = getattr(response, "request_meta", None) or {}
    usage = getattr(response, "usage", None)
    return {
        **dict(meta),
        "tokens_cached": int(getattr(usage, "cached_tokens", 0) or 0),
        "tokens_cache_write": int(getattr(usage, "cache_write_tokens", 0) or 0),
    }


def run_agent(args):
    """Run the LLM baseline agent."""
    sync_tool_mode = getattr(args, "sync_tool_mode", None)
    if sync_tool_mode is None:
        sync_tool_mode = "nonblocking" if args.synchronous else "blocking"
    latency_replay_rate = getattr(args, "latency_replay_rate", None)
    api_model = args.api_model or args.model
    injected_latency = None
    injected_sampler = None
    injected_latency_seed = None
    injected_file = getattr(args, "injected_latency_file", None)
    if injected_file:
        injected_latency = load_injected_latency(injected_file, args.model)
        injected_latency_seed = getattr(args, "injected_latency_seed", None)
        if injected_latency_seed is None:
            injected_latency_seed = args.seed if args.seed is not None else 0
        injected_sampler = make_injected_sampler(
            injected_latency["values_ms"], injected_latency_seed
        )
    clock_mode = clock_mode_label(
        realtime=args.realtime,
        latency_replay_rate=latency_replay_rate,
        injected_latency=injected_latency is not None,
    )
    mantle_like = args.provider in MANTLE_LIKE_PROVIDERS
    converse_like = args.provider == "converse"
    # Providers that produce a ProviderResponse and want the shared LLM
    # instrument report fields (effort, output caps, compaction, endpoint).
    instrument_like = mantle_like or converse_like
    prompt_cache_key = derive_prompt_cache_key(args) if mantle_like else None
    if mantle_like:
        compaction_mode = effective_compaction_mode(args)
    elif converse_like:
        # The Converse open-model instrument compacts by token budget only.
        compaction_mode = "tokens"
    else:
        compaction_mode = None
    context_budget_tokens = (
        int(getattr(args, "mantle_context_budget", DEFAULT_CONTEXT_BUDGET_TOKENS))
        if compaction_mode == "tokens" else None
    )
    reset_interval_reported = (
        args.mantle_reset_interval
        if (mantle_like and compaction_mode != "tokens") else None
    )
    effort_semantics = CONVERSE_EFFORT_SEMANTICS if converse_like else None
    mechanics_in_system_prompt = bool(
        getattr(args, "mechanics_in_system_prompt", True)
    )
    # Off by default: the archived cells were run without the flag and the
    # observation payload must stay byte-comparable across models.
    outcome_currency = bool(getattr(args, "observation_outcome_currency", False))
    flood_rules = (
        str(getattr(args, "flood_rules", "off") or "off").lower() == "on"
    )
    model_provider = None
    if args.provider == "lm-studio":
        if OpenAI is None:
            print("ERROR: the openai package is required for the lm-studio provider")
            sys.exit(1)
        resolved_base_url = resolve_lm_studio_base_url(args.base_url)
        if resolved_base_url is None:
            print(f"ERROR: LM Studio not responding at {args.base_url}")
            print("Start LM Studio and load a model, then retry.")
            sys.exit(1)
        if resolved_base_url != args.base_url:
            print(f"LM Studio detected at {resolved_base_url} (requested {args.base_url})")
        args.base_url = resolved_base_url
        if args.api_model:
            api_model = require_lm_studio_instance(
                args.base_url,
                args.model,
                args.api_model,
                args.context_limit,
            )
        else:
            api_model = ensure_lm_studio_model(
                args.base_url,
                args.model,
                args.context_limit,
            )
        model_provider = LmStudioProvider(
            OpenAI(
                base_url=args.base_url,
                api_key="lm-studio",
                max_retries=0,
                timeout=args.request_timeout,
            ),
            api_model,
        )
    elif args.provider == "fake":
        # Built after env.setup() below: the round-robin policy needs the
        # episode's agent count.
        if FakeResponsesClient is None:
            print("ERROR: fake_responses_client is not importable")
            sys.exit(2)
    elif args.provider == "converse":
        # Native bedrock-runtime Converse instrument for open-weights models
        # (nvidia.nemotron-super-3-120b and the like), which are not served on
        # the Mantle Responses gateway. Same stateless-window instrument, its
        # own toolConfig shape and reasoning_effort semantics.
        converse_model = getattr(args, "converse_model", None) or args.model
        api_model = converse_model
        if not args.aws_profile:
            print(
                "ERROR: --provider converse requires --aws-profile or "
                "THAW_AWS_PROFILE (the bedrock-runtime Converse credential)"
            )
            sys.exit(2)
        model_provider = ConverseProvider(
            model=converse_model,
            profile=args.aws_profile,
            region=args.aws_region,
            **converse_provider_kwargs(args),
        )
    elif args.provider == "jev":
        # TypeSafe 'Jev' typed-judgment model as a controller. The key comes
        # from TYPESAFE_API_KEY in the environment, never a CLI arg. Not
        # instrument-like, so no reasoning_effort and no tokens compaction.
        jev_model = args.model or JEV_DEFAULT_MODEL
        api_model = jev_model
        model_provider = JevProvider(
            model=jev_model,
            timeout_seconds=args.request_timeout,
            route_retarget_mode=getattr(args, "jev_route_retarget_mode", "never"),
            policy=getattr(args, "jev_policy", "api"),
            policy_seed=int(args.seed or 0),
        )
    elif endpoint_of(args) == "openai-compatible":
        # The stateless Responses instrument against a local OpenAI-compatible
        # server (LM Studio). Same provider, static key, no AWS. The served
        # model must already be loaded: fail before the sim boots.
        local_base_url = local_base_url_of(args)
        if args.api_model:
            # An explicit served id is honored as on the LM Studio chat path:
            # it is sent as the request model; the listing is only checked.
            api_model = args.api_model
            try:
                listed = list_openai_compatible_models(
                    local_base_url, api_key=args.mantle_api_key
                )
            except RuntimeError as exc:
                print(f"ERROR: {exc}")
                sys.exit(2)
            if not any(model_ids_match(api_model, m) for m in listed):
                print(
                    f"WARNING: --api-model {api_model!r} is not among the served "
                    f"ids {listed or 'none'}; the served-model check will stop "
                    "the run if the server answers with a different id"
                )
        else:
            try:
                api_model = require_openai_compatible_model(
                    local_base_url, args.model, api_key=args.mantle_api_key
                )
            except RuntimeError as exc:
                print(f"ERROR: {exc}")
                print(
                    "Load the model in LM Studio (or pass its served id with "
                    "--model or --api-model) and retry."
                )
                sys.exit(2)
        if api_model != args.model:
            print(f"local server lists {api_model!r} for requested {args.model!r}")
        # The request carries the id the server lists; args.model stays in
        # the header as the requested id.
        model_provider = MantleProvider(
            model=api_model,
            profile="unused",
            region="unused",
            **mantle_provider_kwargs(args, prompt_cache_key),
        )
    else:
        if not args.model.startswith("openai.gpt-5.6-"):
            print("ERROR: Mantle rebuttal runs require an openai.gpt-5.6-* model")
            sys.exit(2)
        model_provider = MantleProvider(
            model=args.model,
            profile=args.aws_profile,
            region=args.aws_region,
            **mantle_provider_kwargs(args, prompt_cache_key),
        )

    # Create and start environment
    task_spec = {
        "config": args.config,
        "tick_rate": args.tick_rate,
        "synchronous": args.synchronous,
        "realtime": args.realtime,
        "sync_action_mode": sync_tool_mode,
        "prompt_variant": args.prompt_variant,
        "latency_replay_rate": latency_replay_rate,
    }
    if args.seed is not None:
        task_spec["seed"] = args.seed
    if args.condition_id:
        task_spec["condition_id"] = args.condition_id
    env = ThawEnvironment(task_spec=task_spec)

    print(f"Starting environment: config={args.config} tick_rate={args.tick_rate}")
    env.setup()
    if args.provider == "fake":
        model_provider = build_fake_provider(
            args, env._agent_count, prompt_cache_key
        )
    # Episode-derived durations for tool docs and strategy hints (#187):
    # mirror server.py's _apply_config_derived_tool_docs so the baseline's
    # prompt surfaces track the real config instead of hardcoded 15/30/60.
    episode_params = (env.episode_info or {}).get("params") or {}
    gather_duration = int(episode_params.get("gather_duration", 15) or 15)
    process_duration = int(episode_params.get("process_duration", 30) or 30)
    tick_compression = float(episode_params.get("tick_compression", 1.0) or 1.0)
    active_tools = build_tools(
        env._agent_count,
        synchronous=args.synchronous,
        sync_tool_mode=sync_tool_mode,
        latency_replay=latency_replay_rate is not None,
        gather_duration=gather_duration,
        process_duration=process_duration,
    )

    # Set up step logger
    step_log_path = args.step_log
    if step_log_path is None:
        seed_str = str(args.seed) if args.seed is not None else "none"
        ts = int(time.time())
        safe_model = args.model.replace("/", "_")
        step_log_path = f"llm_steps_{safe_model}_{args.config}_s{seed_str}_{ts}.jsonl"
    step_logger = None

    try:
        injected_delay_ms = round(float(args.injected_delay) * 1000.0, 1)
        step_logger = StepLogger(
            step_log_path,
            source=(
                "mantle_llm"
                if (args.provider == "mantle" and endpoint_of(args) == "mantle")
                else "fake_llm" if args.provider == "fake"
                else "converse_llm" if args.provider == "converse"
                else "jev_llm" if args.provider == "jev"
                else "local_responses_llm"
            ),
            run_id=args.run_id,
            api_model=api_model,
            realtime=args.realtime,
            injected_delay_ms=injected_delay_ms,
        )
        print(f"Step log: {step_log_path}")
        # Get initial prompt
        prompt_blocks = env.get_prompt()
        initial_prompt = prompt_blocks[0].text

        system_msg = build_system_message(
            initial_prompt,
            process_duration=process_duration,
            tick_compression=tick_compression,
            episode_info=env.episode_info,
            mechanics_in_system_prompt=mechanics_in_system_prompt,
            flood_rules=flood_rules,
            compaction_mode=compaction_mode or "turns",
            clock_mode=clock_mode,
        )
        ctx = ContextManager(args.context_limit, system_msg)
        if instrument_like and compaction_mode == "tokens":
            ctx.snapshot_provider = lambda: state_snapshot_message(env)
        tool_schema_text = json.dumps(active_tools, sort_keys=True, separators=(",", ":"))
        config_file = Path(_project_root) / "episodes" / f"{args.config}.toml"
        config_text = config_file.read_text() if config_file.exists() else ""
        step_logger.log_header(
            model=args.model,
            api_model=api_model,
            config=args.config,
            seed=args.seed,
            condition_id=args.condition_id,
            system_prompt=system_msg,
            system_prompt_sha256=_sha256_text(system_msg),
            tool_schema=active_tools,
            tool_schema_sha256=_sha256_text(tool_schema_text),
            config_sha256=_sha256_text(config_text),
            clock_mode=clock_mode,
            dispatch_mode=sync_tool_mode,
            tick_rate=args.tick_rate,
            latency_replay_rate=latency_replay_rate,
            injected_latency_sha256=(
                injected_latency["sha256"] if injected_latency else None
            ),
            injected_latency_n=(
                injected_latency["n"] if injected_latency else None
            ),
            injected_latency_seed=injected_latency_seed,
            injected_latency_source=(
                {
                    "file": Path(injected_latency["path"]).name,
                    "source_run": injected_latency["source_run"],
                    "source_condition_id": injected_latency["source_condition_id"],
                }
                if injected_latency else None
            ),
            reasoning_effort=(
                args.reasoning_effort if instrument_like else None
            ),
            max_output_tokens=args.max_output_tokens,
            summary_max_output_tokens=(
                summary_max_output_tokens_of(args) if instrument_like else None
            ),
            mantle_reset_interval=reset_interval_reported,
            compaction_mode=compaction_mode,
            context_budget_tokens=context_budget_tokens,
            endpoint=(
                ("converse" if converse_like else endpoint_of(args))
                if instrument_like else None
            ),
            base_url_host=(
                base_url_host(getattr(model_provider, "base_url", None))
                if instrument_like else None
            ),
            observation_char_limit=PRIMARY_OBSERVATION_CHAR_LIMIT,
            conversation_mode=(
                args.mantle_conversation_mode if mantle_like else None
            ),
            cache_mode=(args.mantle_cache_mode if mantle_like else None),
            prompt_cache_key=prompt_cache_key,
            store=(
                (args.mantle_reasoning_replay != "encrypted")
                if mantle_like else None
            ),
            reasoning_replay=(
                args.mantle_reasoning_replay if mantle_like else None
            ),
            mechanics_in_system_prompt=mechanics_in_system_prompt,
            # Emit effort_semantics only for the converse instrument so the
            # preregistered Mantle/local/fake header rows stay byte-identical
            # (the key was absent before the converse instrument was added).
            **(
                {"effort_semantics": effort_semantics}
                if effort_semantics is not None else {}
            ),
            # Emitted only when on, for the same byte-identity reason.
            **({"observation_outcome_currency": True} if outcome_currency else {}),
        )

        # Initial user message
        ctx.add_message({
            "role": "user",
            "content": (
                "The episode has started. Observe all your agents first, "
                "then begin gathering and processing resources to keep the "
                "outpost alive. Call one tool at a time."
            ),
        })

        total_reward = 0.0
        # Sim/advanced tick at which each dispatched action was issued, in
        # order. Feeds the realized-cadence "gate" dict (S4, #209).
        dispatch_ticks = []
        # Billed-token totals over every model response (including truncated
        # attempts), mirrored in RESULT_JSON so the runner can cross-check the
        # trace sums.
        token_totals = {
            "tokens_prompt": 0,
            "tokens_completion": 0,
            "tokens_cached": 0,
            "tokens_cache_write": 0,
        }

        compaction_totals = {
            "compaction_count": 0,
            "compaction_tokens_prompt": 0,
            "compaction_tokens_completion": 0,
            "compaction_summary_failures": 0,
        }

        def summary_failed(comp_meta, summary_text):
            """A compaction whose summary errored, was cut off, or fell back."""
            return bool(
                comp_meta.get("summary_error")
                or comp_meta.get("summary_status") == "incomplete"
                or summary_text is None
                or summary_text == SUMMARY_FALLBACK
            )

        def account_compaction(comp_usage):
            # comp_usage is None when the summary call failed: the compaction
            # still counts, its tokens are zero.
            compaction_totals["compaction_count"] += 1
            compaction_totals["compaction_tokens_prompt"] += _usage_int(
                comp_usage, "prompt_tokens"
            )
            compaction_totals["compaction_tokens_completion"] += _usage_int(
                comp_usage, "completion_tokens"
            )
            token_totals["tokens_prompt"] += _usage_int(comp_usage, "prompt_tokens")
            token_totals["tokens_completion"] += _usage_int(
                comp_usage, "completion_tokens"
            )
            token_totals["tokens_cached"] += _usage_int(comp_usage, "cached_tokens")
            token_totals["tokens_cache_write"] += _usage_int(
                comp_usage, "cache_write_tokens"
            )

        def account_usage(resp):
            usage = resp.usage
            token_totals["tokens_prompt"] += int(usage.prompt_tokens or 0)
            token_totals["tokens_completion"] += int(
                usage.completion_tokens or 0
            )
            token_totals["tokens_cached"] += int(
                getattr(usage, "cached_tokens", 0) or 0
            )
            token_totals["tokens_cache_write"] += int(
                getattr(usage, "cache_write_tokens", 0) or 0
            )
        step = 0
        finished = False
        wall_start = time.monotonic()
        wall_budget = args.wall_timeout
        last_tick = 0
        provider_error = None
        infrastructure_error = None
        # #277: a core-observation overflow (cannot fit the contract budget even
        # after dropping every optional section) is terminal but distinct from
        # infra; dropping optional sections is graded degradation, not failure.
        observation_contract_overflow = None
        observation_sections_dropped_total = 0
        wall_budget_exhausted = False
        latency_tick_carry = 0.0
        latency_replay_total_ticks = 0
        # #276: count max_output_tokens truncation retries across the episode so
        # the attributed wall time is auditable in RESULT_JSON rather than
        # invisible.
        output_cap_retries_total = 0
        last_latency_advanced_ticks = 0
        last_injected_latency_ms = None
        # Set by apply_latency_replay and consumed by the first row logged
        # afterwards, so exactly one trace row per provider call carries
        # clock_billed=True together with the ticks that call advanced.
        clock_bill_pending = False
        active_tool_names = {t["function"]["name"] for t in active_tools}

        def take_clock_billed():
            nonlocal clock_bill_pending
            billed = clock_bill_pending
            clock_bill_pending = False
            return billed

        def apply_latency_replay(inference_wall_ms):
            """Advance paused time for one completed provider request window.

            Under the injected-latency arm the measured window is replaced by
            a draw from the pool (the measured value is still recorded as
            inference_wall_ms); every other arm bills the measured window.
            """
            nonlocal latency_tick_carry, latency_replay_total_ticks
            nonlocal last_latency_advanced_ticks, last_tick, finished
            nonlocal last_injected_latency_ms, clock_bill_pending
            last_latency_advanced_ticks = 0
            last_injected_latency_ms = None
            if latency_replay_rate is None:
                return 0
            clock_bill_pending = True
            if injected_sampler is not None:
                last_injected_latency_ms = float(injected_sampler())
                elapsed_seconds = max(0.0, last_injected_latency_ms / 1000.0)
            else:
                elapsed_seconds = max(0.0, float(inference_wall_ms) / 1000.0)
            elapsed_seconds += max(0.0, float(args.injected_delay))
            ticks, latency_tick_carry = latency_replay_ticks(
                elapsed_seconds,
                float(latency_replay_rate),
                latency_tick_carry,
            )
            remaining = ticks
            while remaining > 0 and not finished:
                chunk = min(remaining, 1000)
                clock_result = env.advance_ticks(AdvanceTicksParams(
                    ticks=chunk,
                    agent_id=0,
                ))
                metadata = clock_result.metadata or {}
                advanced = int(metadata.get("advanced_ticks", 0) or 0)
                last_latency_advanced_ticks += advanced
                latency_replay_total_ticks += advanced
                last_tick = int(metadata.get("tick_after", last_tick) or last_tick)
                finished = bool(clock_result.finished)
                if advanced <= 0:
                    break
                remaining -= advanced
            return last_latency_advanced_ticks

        def current_buffer_snapshot():
            if not env.bridge:
                return None
            all_obs = env.bridge.get_all_latest()
            if not all_obs:
                return None
            first = next(iter(all_obs.values()))
            return first.get("base_status")

        def current_corruption_state():
            if not env.bridge:
                return None
            all_obs = env.bridge.get_all_latest()
            states = {}
            for aid, obs in sorted(all_obs.items()):
                ss = obs.get("self_state") or {}
                states[str(aid)] = {
                    "corruption_phase": ss.get("corruption_phase"),
                    "biosphere_exposure": round(float(ss.get("biosphere_exposure", 0.0)), 6),
                }
            return states or None

        def log_control_event(
            action_result,
            *,
            action_name="control_event",
            wall_clock_ms=0.0,
            terminal=False,
            tick_after=None,
            tool_call_json=None,
            provider_response_id=None,
            served_model=None,
            inference_wall_ms=None,
            tokens_prompt=0,
            tokens_completion=0,
            request_retries=0,
            model_response=False,
            clock_billed=None,
            consume_step=True,
            provider_extra=None,
        ):
            billed = take_clock_billed() if clock_billed is None else bool(clock_billed)
            nonlocal step
            final_tick = last_tick if tick_after is None else int(tick_after)
            step_logger.log(
                step=step,
                tick_before=last_tick,
                tick_after=final_tick,
                action_name=action_name,
                agent_id=-1,
                tokens_prompt=tokens_prompt,
                tokens_completion=tokens_completion,
                context_messages=len(ctx.get_messages()),
                context_est_tokens=ctx._total_tokens(),
                action_valid=False,
                wall_clock_ms=round(float(wall_clock_ms), 1),
                tool_call_json=tool_call_json,
                llm_reasoning="",
                reward=0.0,
                model=args.model,
                config=args.config,
                seed=args.seed,
                prompt_variant=args.prompt_variant,
                synchronous=args.synchronous,
                condition_id=args.condition_id,
                action_result=action_result,
                terminal=terminal,
                buffer_snapshot=(
                    current_buffer_snapshot()
                    if action_result != "infrastructure_error"
                    else None
                ),
                final_corruption_state=(
                    current_corruption_state()
                    if action_result != "infrastructure_error"
                    else None
                ),
                extra={
                    "provider": args.provider,
                    "provider_response_id": provider_response_id,
                    "served_model": served_model,
                    "inference_wall_ms": inference_wall_ms,
                    "request_retries": request_retries,
                    "reasoning_effort": (
                        args.reasoning_effort if instrument_like else None
                    ),
                    "conversation_reset": False,
                    "dispatched": False,
                    "model_response": model_response,
                    "tool_metadata": None,
                    "latency_replay_rate": latency_replay_rate,
                    "clock_billed": billed,
                    "latency_advanced_ticks": (
                        last_latency_advanced_ticks if billed else 0
                    ),
                    "injected_latency_ms": (
                        last_injected_latency_ms if billed else None
                    ),
                    **(provider_extra or {}),
                },
            )
            if consume_step:
                step += 1

        while (args.max_steps <= 0 or step < args.max_steps) and not finished:
            # Check wall-clock budget
            elapsed = time.monotonic() - wall_start
            if wall_budget and elapsed >= wall_budget:
                print(f"\n  Wall-clock budget reached ({wall_budget}s)")
                wall_budget_exhausted = True
                # Capture final state
                for aid in range(env._agent_count):
                    env.observe(ObserveParams(agent_id=aid))
                break

            # Call LLM
            step_wall_start = time.monotonic()
            inference_wall_start = time.monotonic()
            request_issued = False
            api_messages = ctx.get_messages()
            response = None
            request_retries = 0
            output_cap_retries = 0
            output_limit = args.max_output_tokens
            request_event_logged = False
            # Wall time of provider requests that raised this step (timeout,
            # transport error, provider-side error). No model output stands
            # behind it, so it is never billed to the replay clock; it is
            # recorded on the row that ends the step (harness_fixes_2026_09_10).
            unbilled_wall_ms = 0.0
            while response is None:
                call_timeout = remaining_request_timeout(
                    wall_start,
                    wall_budget,
                    args.request_timeout,
                )
                if call_timeout is None:
                    wall_budget_exhausted = True
                    # #276: bill any latency accrued this step (e.g. a prior
                    # truncation retry) before the wall-budget break, matching
                    # the provider_failure/infrastructure_error exits. When no
                    # request went out this step there is nothing to bill and
                    # the injected arm must not consume a draw.
                    if request_issued:
                        apply_latency_replay(
                            (time.monotonic() - inference_wall_start) * 1000
                        )
                    break
                try:
                    request_issued = True
                    response = model_provider.complete(
                        api_messages,
                        active_tools,
                        timeout_seconds=call_timeout,
                        max_output_tokens=output_limit,
                    )
                    if response.output_status == "incomplete":
                        incomplete = response
                        if (
                            incomplete.incomplete_reason == "max_output_tokens"
                            and output_cap_retries < 1
                        ):
                            output_cap_retries += 1
                            output_cap_retries_total += 1
                            account_usage(incomplete)
                            log_control_event(
                                "truncated_output_retry",
                                action_name="provider_response",
                                wall_clock_ms=(
                                    time.monotonic() - inference_wall_start
                                ) * 1000,
                                provider_response_id=incomplete.provider_response_id,
                                served_model=incomplete.served_model,
                                tokens_prompt=incomplete.usage.prompt_tokens,
                                tokens_completion=incomplete.usage.completion_tokens,
                                model_response=True,
                                consume_step=False,
                                provider_extra={
                                    "assistant_text": incomplete.content,
                                    "reasoning_summary": incomplete.reasoning,
                                    "output_status": incomplete.output_status,
                                    "incomplete_reason": incomplete.incomplete_reason,
                                    "max_output_tokens": incomplete.max_output_tokens,
                                    "output_cap_inferred": incomplete.output_cap_inferred,
                                    "checkpoint_input": incomplete.checkpoint_input,
                                    **cache_telemetry(incomplete),
                                },
                            )
                            response = None
                            output_limit = max(2048, output_limit * 2)
                            # #276: do NOT reset inference_wall_start here. The
                            # wall time spent on the truncated first attempt is
                            # real provider latency and must advance the replay
                            # clock. Leaving the timer running means the single
                            # apply_latency_replay at this inference's successful
                            # exit bills the full elapsed window (truncated
                            # attempt + retry), the same as every other action.
                            continue
                        provider_error = (
                            "incomplete provider response: "
                            f"{incomplete.incomplete_reason or 'unknown'}"
                        )
                        account_usage(incomplete)
                        log_control_event(
                            "truncated_output_failure",
                            action_name="provider_response",
                            wall_clock_ms=(
                                time.monotonic() - inference_wall_start
                            ) * 1000,
                            provider_response_id=incomplete.provider_response_id,
                            served_model=incomplete.served_model,
                            tokens_prompt=incomplete.usage.prompt_tokens,
                            tokens_completion=incomplete.usage.completion_tokens,
                            model_response=True,
                            provider_extra={
                                "assistant_text": incomplete.content,
                                "reasoning_summary": incomplete.reasoning,
                                "output_status": incomplete.output_status,
                                "incomplete_reason": incomplete.incomplete_reason,
                                "max_output_tokens": incomplete.max_output_tokens,
                                "output_cap_inferred": incomplete.output_cap_inferred,
                                "checkpoint_input": incomplete.checkpoint_input,
                                **cache_telemetry(incomplete),
                            },
                        )
                        response = None
                        request_event_logged = True
                        # #276: bill the truncated attempt's latency window on
                        # this terminal exit too, symmetric with the
                        # provider_failure / infrastructure_error breaks below.
                        apply_latency_replay(
                            (time.monotonic() - inference_wall_start) * 1000
                        )
                        break
                except ProviderRequestError as e:
                    # The attempt produced no output: its window is excluded
                    # from the billed inference wall (the timer restarts for
                    # the retry) and never reaches apply_latency_replay.
                    # Before this rule a timed-out attempt that was retried
                    # billed its whole wait as replay latency ahead of the
                    # retry's action, and a fault that exhausted the retry
                    # budget was billed on the provider_failure row.
                    failed_wall_ms = (
                        time.monotonic() - inference_wall_start
                    ) * 1000
                    unbilled_wall_ms += failed_wall_ms
                    if (
                        args.provider in MANTLE_LIKE_PROVIDERS
                        and request_retries < args.request_retries
                    ):
                        request_retries += 1
                        delay = min(2.0, 0.5 * (2 ** (request_retries - 1)))
                        print(
                            f"  LLM API error: {e}; retry "
                            f"{request_retries}/{args.request_retries} "
                            f"({failed_wall_ms:.0f} ms not clock-billed)"
                        )
                        time.sleep(delay)
                        inference_wall_start = time.monotonic()
                        continue
                    if time.monotonic() - wall_start >= wall_budget:
                        wall_budget_exhausted = True
                        log_control_event(
                            "wall_budget_exhausted",
                            action_name="provider_request",
                            wall_clock_ms=failed_wall_ms,
                            inference_wall_ms=round(failed_wall_ms, 1),
                            request_retries=request_retries,
                            clock_billed=False,
                            provider_extra={
                                "unbilled_wall_ms": round(unbilled_wall_ms, 1),
                            },
                        )
                        request_event_logged = True
                        break
                    print(
                        f"  LLM API error: {e} "
                        f"({failed_wall_ms:.0f} ms not clock-billed)"
                    )
                    provider_error = f"{type(e).__name__}: {e}"
                    log_control_event(
                        "provider_failure",
                        action_name="provider_request",
                        wall_clock_ms=failed_wall_ms,
                        inference_wall_ms=round(failed_wall_ms, 1),
                        request_retries=request_retries,
                        clock_billed=False,
                        provider_extra={
                            "unbilled_wall_ms": round(unbilled_wall_ms, 1),
                        },
                    )
                    request_event_logged = True
                    break
                except Exception as e:
                    infrastructure_error = f"{type(e).__name__}: {e}"
                    print(f"  Provider adapter infrastructure error: {e}")
                    inference_wall_ms = (
                        time.monotonic() - inference_wall_start
                    ) * 1000
                    apply_latency_replay(inference_wall_ms)
                    log_control_event(
                        "infrastructure_error",
                        action_name="provider_request",
                        wall_clock_ms=inference_wall_ms,
                        inference_wall_ms=round(inference_wall_ms, 1),
                        request_retries=request_retries,
                    )
                    request_event_logged = True
                    break
            if response is None:
                if provider_error:
                    break
                if infrastructure_error:
                    break
                if wall_budget_exhausted and not request_event_logged:
                    log_control_event(
                        "wall_budget_exhausted",
                        action_name="provider_request",
                    )
                    break
                time.sleep(1)
                continue
            inference_wall_ms = (time.monotonic() - inference_wall_start) * 1000
            comp_usage = getattr(response, "compaction_usage", None)
            comp_meta = getattr(response, "request_meta", None) or {}
            if comp_meta.get("compaction_index") is not None:
                # A context compaction ran inside this request: its summary
                # call is billed on its own row (agent_id -1, no step), and its
                # wall time is billed to the replay clock separately from the
                # turn's own window so the two are never double counted. The
                # row is written even when the summary call failed (usage is
                # then None and the tokens are zero) so the compaction count
                # and the failure count stay truthful.
                comp_wall = comp_meta.get("compaction_wall_ms")
                snapshot_msg = ctx.snapshot_provider() if ctx.snapshot_provider else None
                account_compaction(comp_usage)
                summary_text = getattr(response, "compaction_summary", None)
                if summary_failed(comp_meta, summary_text):
                    compaction_totals["compaction_summary_failures"] += 1
                    print(
                        "  WARNING: compaction "
                        f"{comp_meta.get('compaction_index')} summary "
                        f"{comp_meta.get('summary_status')}: "
                        f"{comp_meta.get('summary_error') or 'fallback used'}"
                    )
                comp_billed = False
                # A summary request that raised (timeout, transport or
                # provider error) produced no output and is not clock-billed,
                # the same rule as a failed turn request.
                comp_request_failed = comp_meta.get("summary_status") == "error"
                comp_unbilled_ms = 0.0
                if comp_wall is not None:
                    # The turn's own window excludes the summary call in every
                    # arm; only the replay arm bills that time to the clock.
                    inference_wall_ms = max(0.0, inference_wall_ms - float(comp_wall))
                    if comp_request_failed:
                        comp_unbilled_ms = float(comp_wall)
                    elif latency_replay_rate is not None:
                        apply_latency_replay(comp_wall)
                        comp_billed = True
                log_control_event(
                    "compaction",
                    action_name="compaction",
                    wall_clock_ms=float(comp_wall or 0.0),
                    provider_response_id=response.provider_response_id,
                    inference_wall_ms=(
                        round(float(comp_wall), 1) if comp_wall is not None else None
                    ),
                    tokens_prompt=_usage_int(comp_usage, "prompt_tokens"),
                    tokens_completion=_usage_int(comp_usage, "completion_tokens"),
                    model_response=True,
                    clock_billed=comp_billed,
                    consume_step=False,
                    provider_extra={
                        "compaction_index": comp_meta.get("compaction_index"),
                        "compaction_tokens_before": comp_meta.get(
                            "compaction_tokens_before"
                        ),
                        "summary_text": summary_text,
                        "summary_status": comp_meta.get("summary_status"),
                        "summary_error": comp_meta.get("summary_error"),
                        "summary_failed": summary_failed(comp_meta, summary_text),
                        "state_snapshot_chars": (
                            len(snapshot_msg["content"]) if snapshot_msg else 0
                        ),
                        "tokens_cached": _usage_int(comp_usage, "cached_tokens"),
                        "tokens_cache_write": _usage_int(comp_usage, "cache_write_tokens"),
                        "reasoning_tokens": _usage_int(comp_usage, "reasoning_tokens"),
                        "unbilled_wall_ms": round(comp_unbilled_ms, 1),
                    },
                )
                if finished:
                    break
            apply_latency_replay(inference_wall_ms)
            if finished:
                break
            served_model = response.served_model
            served_mismatch = (
                (args.provider == "lm-studio" and served_model != api_model)
                or (
                    args.provider == "mantle"
                    and endpoint_of(args) == "openai-compatible"
                    and served_model is not None
                    and not model_ids_match(args.model, served_model)
                    and not model_ids_match(api_model, served_model)
                )
            )
            if served_mismatch:
                infrastructure_error = (
                    "served model mismatch: "
                    f"{served_model!r} != {api_model!r}"
                )
                log_control_event(
                    "served_model_mismatch",
                    action_name="provider_request",
                    wall_clock_ms=inference_wall_ms,
                    provider_response_id=response.provider_response_id,
                    served_model=served_model,
                    inference_wall_ms=round(inference_wall_ms, 1),
                    tokens_prompt=response.usage.prompt_tokens,
                    tokens_completion=response.usage.completion_tokens,
                    request_retries=request_retries,
                    model_response=True,
                )
                break
            if time.monotonic() - wall_start >= wall_budget:
                wall_budget_exhausted = True
                log_control_event(
                    "response_after_wall_budget",
                    action_name="provider_request",
                    wall_clock_ms=inference_wall_ms,
                    provider_response_id=response.provider_response_id,
                    served_model=served_model,
                    inference_wall_ms=round(inference_wall_ms, 1),
                    tokens_prompt=response.usage.prompt_tokens,
                    tokens_completion=response.usage.completion_tokens,
                    request_retries=request_retries,
                    model_response=True,
                )
                break

            assistant_msg = response

            # Extract token usage from response
            usage = response.usage
            tokens_prompt = usage.prompt_tokens
            tokens_completion = usage.completion_tokens
            account_usage(response)
            provider_extra = {
                "provider": args.provider,
                "provider_response_id": response.provider_response_id,
                "served_model": served_model,
                "inference_wall_ms": round(inference_wall_ms, 1),
                "reasoning_tokens": usage.reasoning_tokens,
                "request_retries": request_retries,
                "reasoning_effort": (
                    args.reasoning_effort if instrument_like else None
                ),
                "conversation_reset": response.conversation_reset,
                "model_response": True,
                "latency_replay_rate": latency_replay_rate,
                "clock_billed": True if take_clock_billed() else False,
                "latency_advanced_ticks": last_latency_advanced_ticks,
                "injected_latency_ms": last_injected_latency_ms,
                "unbilled_wall_ms": round(unbilled_wall_ms, 1),
                "assistant_text": response.content,
                "reasoning_summary": response.reasoning,
                "output_status": response.output_status,
                "incomplete_reason": response.incomplete_reason,
                "max_output_tokens": response.max_output_tokens,
                "output_cap_inferred": response.output_cap_inferred,
                "checkpoint_input": response.checkpoint_input,
                **cache_telemetry(response),
            }

            if len(assistant_msg.tool_calls) > 1:
                for extra_call in assistant_msg.tool_calls[1:]:
                    log_control_event(
                        "extra_tool_call",
                        clock_billed=False,
                        action_name=extra_call.function.name,
                        wall_clock_ms=inference_wall_ms,
                        tool_call_json=extra_call.function.arguments,
                        provider_response_id=response.provider_response_id,
                        served_model=served_model,
                        inference_wall_ms=round(inference_wall_ms, 1),
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        request_retries=request_retries,
                        model_response=True,
                    )
                    model_provider.record_tool_output(
                        extra_call.id,
                        "Error: Thaw permits exactly one tool call per turn.",
                    )
                assistant_msg = type(response)(
                    content=response.content,
                    tool_calls=response.tool_calls[:1],
                    usage=response.usage,
                    provider_response_id=response.provider_response_id,
                    reasoning=response.reasoning,
                    conversation_reset=response.conversation_reset,
                    previous_response_id_sent=response.previous_response_id_sent,
                    served_model=response.served_model,
                    output_status=response.output_status,
                    incomplete_reason=response.incomplete_reason,
                    max_output_tokens=response.max_output_tokens,
                    checkpoint_input=response.checkpoint_input,
                )

            # If no tool call, re-prompt
            if not assistant_msg.tool_calls:
                text = assistant_msg.content or ""
                if text:
                    print(f"  [{step}] LLM thinking: {text[:120]}")
                ctx.add_message({"role": "assistant", "content": text})
                ctx.add_message({
                    "role": "user",
                    "content": "Please choose a tool to call.",
                })
                step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                step_logger.log(
                    step=step, tick_before=last_tick, tick_after=last_tick, action_name="thinking",
                    agent_id=-1, tokens_prompt=tokens_prompt,
                    tokens_completion=tokens_completion,
                    context_messages=len(api_messages),
                    context_est_tokens=ctx._total_tokens(),
                    action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                    tool_call_json=None, llm_reasoning=text[:200],
                    reward=0.0, model=args.model, config=args.config,
                    seed=args.seed, prompt_variant=args.prompt_variant,
                    synchronous=args.synchronous, condition_id=args.condition_id,
                    action_result="no_tool_call", terminal=False,
                    buffer_snapshot=current_buffer_snapshot(),
                    final_corruption_state=current_corruption_state(),
                    extra={
                        **provider_extra,
                        "dispatched": False,
                        "tool_metadata": None,
                    },
                )
                step += 1
                continue

            # Build the assistant message for the conversation
            tool_calls_serialized = []
            for tc in assistant_msg.tool_calls:
                tool_calls_serialized.append({
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                })
            ctx.add_message({
                "role": "assistant",
                "content": assistant_msg.content,
                "tool_calls": tool_calls_serialized,
            })

            # Injected slow-model gap: an additive constant applied after a
            # successful model response that produced a tool call, before that
            # tool is dispatched. Realtime only (the sim clock keeps advancing
            # during the sleep so the constant lands as a real control-loop gap;
            # in paused/synchronous mode a sleep would not move the sim clock).
            # Not applied on thinking / no-tool-call / provider-error paths,
            # which return or break before reaching this point. This is an
            # additive constant (slow-model gap match), not a target clamp.
            if (
                args.realtime
                and args.injected_delay > 0.0
                and assistant_msg.tool_calls
            ):
                time.sleep(args.injected_delay)

            # Execute each tool call
            for tc in assistant_msg.tool_calls:
                name = tc.function.name
                try:
                    tool_args = json.loads(tc.function.arguments)
                except json.JSONDecodeError as e:
                    error_text = f"Invalid JSON in tool arguments: {e}"
                    print(f"  [{step}] {name} -> JSON error")
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    model_provider.record_tool_output(tc.id, error_text)
                    step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                    step_logger.log(
                        step=step, tick_before=last_tick, tick_after=last_tick, action_name=name,
                        agent_id=-1,
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        context_messages=len(api_messages),
                        context_est_tokens=ctx._total_tokens(),
                        action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                        tool_call_json=tc.function.arguments,
                        llm_reasoning=assistant_msg.content or "",
                        reward=0.0, model=args.model, config=args.config,
                        seed=args.seed, prompt_variant=args.prompt_variant,
                        synchronous=args.synchronous, condition_id=args.condition_id,
                        action_result="invalid_json", terminal=False,
                        buffer_snapshot=current_buffer_snapshot(),
                        final_corruption_state=current_corruption_state(),
                        extra={
                            **provider_extra,
                            "dispatched": False,
                            "tool_metadata": None,
                            "tool_result_content": error_text,
                            "tool_result_chars": len(error_text),
                        },
                    )
                    step += 1
                    continue

                undeclared = name not in active_tool_names
                try:
                    if undeclared:
                        # The model named a tool that exists in the harness
                        # but is not in this arm's schema (a clock tool in a
                        # replay or injected arm): no sim action, error back.
                        result, text = None, (
                            f"Error: tool {name!r} is not available in this "
                            "episode."
                        )
                    else:
                        result, text = dispatch_tool_call(env, name, tool_args)
                except (TypeError, ValidationError) as e:
                    error_text = f"Tool error: {e}"
                    print(f"  [{step}] {name} -> error: {e}")
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    model_provider.record_tool_output(tc.id, error_text)
                    step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                    step_logger.log(
                        step=step, tick_before=last_tick, tick_after=last_tick, action_name=name,
                        agent_id=tool_args.get("agent_id", -1),
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        context_messages=len(api_messages),
                        context_est_tokens=ctx._total_tokens(),
                        action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                        tool_call_json=tc.function.arguments,
                        llm_reasoning=assistant_msg.content or "",
                        reward=0.0, model=args.model, config=args.config,
                        seed=args.seed, prompt_variant=args.prompt_variant,
                        synchronous=args.synchronous, condition_id=args.condition_id,
                        action_result="tool_error", terminal=False,
                        buffer_snapshot=current_buffer_snapshot(),
                        final_corruption_state=current_corruption_state(),
                        extra={
                            **provider_extra,
                            "dispatched": False,
                            "tool_metadata": None,
                            "error_text": error_text,
                            # The same text is the tool result the model
                            # receives (record_tool_output above); recorded
                            # here so the trace shows it (harness_fixes).
                            "tool_result_content": error_text,
                            "tool_result_chars": len(error_text),
                        },
                    )
                    step += 1
                    continue
                except Exception as e:
                    infrastructure_error = (
                        f"tool dispatch {name}: {type(e).__name__}: {e}"
                    )
                    print(f"  [{step}] {infrastructure_error}")
                    break

                if result is None:
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": text,
                    })
                    model_provider.record_tool_output(tc.id, text)
                    step_wall_ms = (
                        time.monotonic() - step_wall_start
                    ) * 1000
                    step_logger.log(
                        step=step,
                        tick_before=last_tick,
                        tick_after=last_tick,
                        action_name=name,
                        agent_id=tool_args.get("agent_id", -1),
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        context_messages=len(api_messages),
                        context_est_tokens=ctx._total_tokens(),
                        action_valid=False,
                        wall_clock_ms=round(step_wall_ms, 1),
                        tool_call_json=tc.function.arguments,
                        llm_reasoning=assistant_msg.content or "",
                        reward=0.0,
                        model=args.model,
                        config=args.config,
                        seed=args.seed,
                        prompt_variant=args.prompt_variant,
                        synchronous=args.synchronous,
                        condition_id=args.condition_id,
                        action_result=(
                            "undeclared_tool_call" if undeclared else "unknown_tool"
                        ),
                        terminal=False,
                        buffer_snapshot=current_buffer_snapshot(),
                        final_corruption_state=current_corruption_state(),
                        extra={
                            **provider_extra,
                            "dispatched": False,
                            "tool_metadata": None,
                            "tool_result_content": text,
                            "tool_result_chars": len(text),
                        },
                    )
                    step += 1
                    continue

                reward = result.reward or 0.0
                total_reward += reward
                finished = result.finished

                agent_id = tool_args.get("agent_id", -1)
                summary = text[:100] if len(text) > 100 else text
                summary_line = summary.split("\n")[0]
                print(
                    f"  [{step}] {name}(agent={agent_id}) "
                    f"-> {summary_line} | reward={reward:.3f}"
                )

                # Update rolling summary with action outcome
                metadata = result.metadata or {}
                tick_before = metadata.get("tick_before", last_tick)
                tick = metadata.get("tick_after", last_tick)
                if tick == last_tick:
                    # Fall back to parsing the observation text when metadata is absent.
                    for line in text.split("\n"):
                        match = re.match(r"== Tick (\d+)\b", line.strip())
                        if match:
                            tick = int(match.group(1))
                            break
                last_tick = tick
                action_result = metadata.get("action_result") or ("finished" if finished else "ok")
                trace_metadata = {
                    **metadata,
                    "tick_before": tick_before,
                    "tick_after": tick,
                    "action_result": action_result,
                    "action_type": name,
                    "acting_agent_id": agent_id,
                }
                ctx.summary.update(step, tick, name, agent_id, summary_line)

                # Record the dispatch tick for realized-cadence measurement
                # (S4, #209). Only real actions dispatched to the sim count:
                # observe/get_rules are free, and malformed commands (e.g. an
                # invalid move target) return without tick metadata and never
                # reach send_action, so both are excluded. tick_before is the
                # tick at which the action was issued (the dispatch instant),
                # mirroring LatencyGate.on_dispatch(cur_tick).
                if (
                    name in _DISPATCH_ACTION_TOOLS
                    and metadata.get("tick_after") is not None
                ):
                    dispatch_ticks.append(tick_before)

                # Context-aware char budget (inverse of the token estimate).
                available_tokens = ctx.available_budget_for_content()
                if name in _OBSERVATION_TOOLS:
                    # Structured JSON observation (S3, #208). JSON is denser
                    # than the old prose, so give it a slightly wider floor;
                    # overflow is trimmed structurally so the payload is always
                    # valid JSON (never a mid-JSON string slice).
                    json_char_limit = PRIMARY_OBSERVATION_CHAR_LIMIT
                    content = _observation_json_content(
                        env, agent_id, metadata, json_char_limit,
                        drop_mechanics=mechanics_in_system_prompt,
                        outcome_currency=outcome_currency,
                    )
                    parsed_content = json.loads(content)
                    dropped_sections = parsed_content.get("_truncated") or []
                    if dropped_sections:
                        # #277: dropping an OPTIONAL section (events, messages,
                        # visible_fauna, mechanics, visible_routes, team, world,
                        # or the available_actions detail) is graded degradation,
                        # not a failure. Record it and continue; the model still
                        # gets a valid observation with its core intact. This
                        # preserves the #237 drop-order intent instead of making
                        # the loss of the least-important section fatal.
                        observation_sections_dropped_total += len(dropped_sections)
                        log_control_event(
                            "observation_sections_dropped",
                            action_name=name,
                            provider_extra={"dropped": dropped_sections},
                        )
                    if parsed_content.get("_core_overflow"):
                        # Genuine core overflow: the observation cannot fit the
                        # contract budget even after dropping every optional
                        # section. Deterministic in the sim state, so retrying
                        # replays into the same breach; give it its own terminal
                        # outcome that the runner does NOT retry as infra (#277).
                        observation_contract_overflow = (
                            "primary observation core exceeded contract budget "
                            f"({len(content)} chars > {json_char_limit})"
                        )
                        break
                else:
                    # get_rules and any other text-returning tool keep prose.
                    char_limit = min(1200, int(available_tokens * CHARS_PER_TOKEN))
                    char_limit = max(400, char_limit)  # never go below 400 chars
                    content = text[:char_limit] if len(text) > char_limit else text
                ctx.add_message({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": content,
                })
                model_provider.record_tool_output(tc.id, content)

                step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                step_logger.log(
                    step=step, tick_before=tick_before, tick_after=tick, action_name=name,
                    agent_id=agent_id,
                    tokens_prompt=tokens_prompt,
                    tokens_completion=tokens_completion,
                    context_messages=len(api_messages),
                    context_est_tokens=ctx._total_tokens(),
                    action_valid=semantic_action_valid(action_result),
                    wall_clock_ms=round(step_wall_ms, 1),
                    tool_call_json=tc.function.arguments,
                    llm_reasoning=assistant_msg.content or "",
                    reward=reward, model=args.model, config=args.config,
                    seed=args.seed, prompt_variant=args.prompt_variant,
                    synchronous=args.synchronous, condition_id=args.condition_id,
                    action_result=action_result,
                    terminal=False,
                    buffer_snapshot=current_buffer_snapshot(),
                    final_corruption_state=current_corruption_state(),
                    extra={
                        **provider_extra,
                        "dispatched": True,
                        "tool_metadata": trace_metadata,
                        "action_elapsed_ticks": metadata.get("action_elapsed_ticks"),
                        "tool_result_content": content,
                        "tool_result_chars": len(content),
                        "observation_truncated": (
                            parsed_content.get("_truncated", [])
                            if name in _OBSERVATION_TOOLS else []
                        ),
                        "json_char_limit": (
                            json_char_limit if name in _OBSERVATION_TOOLS else None
                        ),
                    },
                )
                step += 1

                if finished:
                    break

            if infrastructure_error or observation_contract_overflow:
                break

            # Qwen and some other models require a user message after tool
            # results. Add a brief prompt to continue.
            if not finished:
                ctx.add_message({
                    "role": "user",
                    "content": "Continue. Choose your next action.",
                })

        observed_terminal = (
            env.bridge.terminal_data
            if env.bridge and env.bridge.terminal_data
            else None
        )
        terminal_data = (
            observed_terminal
            if not infrastructure_error and not observation_contract_overflow
            else None
        )
        outcome = classify_final_outcome(
            infrastructure_error=infrastructure_error,
            observation_contract_overflow=observation_contract_overflow,
            provider_error=provider_error,
            wall_budget_exhausted=wall_budget_exhausted,
            terminal_data=terminal_data,
        )
        if finished and terminal_data is None and not infrastructure_error:
            infrastructure_error = "finished without simulator terminal data"
            outcome = "infrastructure_error"
        if terminal_data:
            log_control_event(
                f"terminal_{outcome}",
                action_name="terminal_state",
                terminal=True,
                tick_after=terminal_data.get("survival_ticks", last_tick),
            )
        else:
            final_result = {
                "provider_error": "provider_failure",
                "infrastructure_error": "infrastructure_error",
                "observation_contract_overflow": "observation_contract_overflow",
                "wall_budget_exhausted": "wall_budget_exhausted",
                "max_steps_reached": "action_budget_exhausted",
            }[outcome]
            log_control_event(
                final_result,
                action_name="final_state",
            )

        # Final summary
        print("\n" + "=" * 60)
        print("EPISODE SUMMARY")
        print(f"  Config: {args.config}")
        print(f"  Model: {args.model}")
        print(f"  Steps: {step}")
        print(f"  Total reward: {total_reward:.3f}")
        print(f"  Step log: {step_log_path}")
        if terminal_data:
            td = terminal_data
            outcome = td.get("outcome", "unknown")
            print(f"  Outcome: {outcome}")
            print(f"  Survival ticks: {td.get('survival_ticks', '?')}")
            mt = td.get("mean_throughput")
            if mt is not None:
                print(f"  Mean throughput: {mt:.3f}")
        else:
            print(f"  Outcome: {outcome}")
        print("=" * 60)

        # Machine-parseable result line (matches heuristic_agent.py format)
        result_obj = {
            "agent": "llm",
            "provider": args.provider,
            "model": args.model,
            "api_model": api_model,
            "config": args.config,
            "seed": args.seed,
            "steps": step,
            "total_reward": round(total_reward, 4),
            "context_limit": args.context_limit,
            "prompt_variant": args.prompt_variant,
            "synchronous": args.synchronous,
            "realtime": args.realtime,
            "sync_action_mode": sync_tool_mode,
            "latency_replay_rate": latency_replay_rate,
            "latency_replay_total_ticks": latency_replay_total_ticks,
            "output_cap_retries": output_cap_retries_total,
            "observation_sections_dropped": observation_sections_dropped_total,
            "injected_delay_ms": injected_delay_ms,
            "condition_id": args.condition_id,
            "run_id": args.run_id,
            "clock_mode": clock_mode,
            "injected_latency_sha256": (
                injected_latency["sha256"] if injected_latency else None
            ),
            "injected_latency_n": (
                injected_latency["n"] if injected_latency else None
            ),
            "injected_latency_seed": injected_latency_seed,
            "injected_latency_source": (
                {
                    "file": Path(injected_latency["path"]).name,
                    "source_run": injected_latency["source_run"],
                    "source_condition_id": injected_latency["source_condition_id"],
                }
                if injected_latency else None
            ),
            "dispatch_mode": sync_tool_mode,
            "mantle_reset_interval": reset_interval_reported,
            "compaction_mode": compaction_mode,
            "context_budget_tokens": context_budget_tokens,
            "endpoint": (
                ("converse" if converse_like else endpoint_of(args))
                if instrument_like else None
            ),
            "base_url_host": (
                base_url_host(getattr(model_provider, "base_url", None))
                if instrument_like else None
            ),
            "compaction_count": compaction_totals["compaction_count"],
            "compaction_tokens_prompt": compaction_totals["compaction_tokens_prompt"],
            "compaction_tokens_completion": compaction_totals[
                "compaction_tokens_completion"
            ],
            "compaction_summary_failures": compaction_totals[
                "compaction_summary_failures"
            ],
            "reasoning_effort": (
                args.reasoning_effort if instrument_like else None
            ),
            "max_output_tokens": args.max_output_tokens,
            "summary_max_output_tokens": (
                summary_max_output_tokens_of(args) if instrument_like else None
            ),
            "conversation_mode": (
                args.mantle_conversation_mode if mantle_like else None
            ),
            "cache_mode": (args.mantle_cache_mode if mantle_like else None),
            "prompt_cache_key": prompt_cache_key,
            "store": (
                (args.mantle_reasoning_replay != "encrypted")
                if mantle_like else None
            ),
            "reasoning_replay": (
                args.mantle_reasoning_replay if mantle_like else None
            ),
            "mechanics_in_system_prompt": mechanics_in_system_prompt,
            "tokens_prompt": token_totals["tokens_prompt"],
            "tokens_completion": token_totals["tokens_completion"],
            "tokens_cached": token_totals["tokens_cached"],
            "tokens_cache_write": token_totals["tokens_cache_write"],
            "system_prompt_sha256": _sha256_text(system_msg),
            "tool_schema_sha256": _sha256_text(tool_schema_text),
            "config_sha256": _sha256_text(config_text),
            "observation_char_limit": PRIMARY_OBSERVATION_CHAR_LIMIT,
            # Realized-cadence metadata, shape-compatible with the scripted
            # agents' LatencyGate "gate" dict so S6 reads one schema across
            # strata. Analysis keys on realized_*, never nominal (#184).
            "gate": build_llm_gate_metadata(
                dispatch_ticks,
                realtime=args.realtime,
                tick_rate=args.tick_rate,
                latency_replay_rate=latency_replay_rate,
                injected_latency=injected_latency is not None,
            ),
        }
        if provider_error and not terminal_data:
            result_obj["provider_error"] = provider_error
        elif provider_error:
            result_obj["superseded_provider_error"] = provider_error
        if infrastructure_error:
            result_obj["infrastructure_error"] = infrastructure_error
        if observation_contract_overflow:
            result_obj["observation_contract_overflow"] = (
                observation_contract_overflow
            )
        if terminal_data:
            result_obj["outcome"] = terminal_data.get("outcome", "unknown")
            for k, v in terminal_data.items():
                if k not in result_obj:
                    result_obj[k] = v
        elif observation_contract_overflow:
            # No valid survival measurement: the row is excluded (no_survival),
            # not counted, not infra, and not retried (#277).
            result_obj["outcome"] = outcome
            result_obj["survival_ticks"] = None
        else:
            result_obj["outcome"] = outcome
            result_obj["survival_ticks"] = int(last_tick)
        # Emit effort_semantics only for the converse instrument so the
        # preregistered Mantle/local/fake RESULT_JSON stays byte-identical.
        if effort_semantics is not None:
            result_obj["effort_semantics"] = effort_semantics
        if outcome_currency:
            result_obj["observation_outcome_currency"] = True
        print(f"RESULT_JSON: {json.dumps(result_obj)}")

    finally:
        if step_logger is not None:
            step_logger.close()
        close_provider = getattr(model_provider, "close", None)
        if callable(close_provider):
            try:
                close_provider()
            except Exception as exc:
                print(f"WARNING: provider close failed: {exc}")
        env.teardown()


def main():
    parser = argparse.ArgumentParser(
        description="Vanilla LLM baseline agent for Thaw"
    )
    parser.add_argument(
        "--config", default="route_phased",
        help="Episode config name (default: route_phased)",
    )
    parser.add_argument(
        "--tick-rate", type=float, default=2,
        help="Sim tick rate (default: 2)",
    )
    parser.add_argument(
        "--max-steps", type=int, default=0,
        help="Max tool calls before stopping; 0 disables the action cap",
    )
    parser.add_argument(
        "--model", default="qwen3.5",
        help="LM Studio model name (default: qwen3.5)",
    )
    parser.add_argument(
        "--api-model",
        default=None,
        help="Exact provider model/instance ID; LM Studio fails closed if set",
    )
    parser.add_argument(
        "--provider",
        choices=["lm-studio", "mantle", "fake", "converse", "jev"],
        default="lm-studio",
        help=(
            "Inference provider (default: lm-studio). fake drives the real "
            "MantleProvider with an offline Responses-shaped client. converse "
            "drives the native bedrock-runtime Converse instrument for "
            "open-weights models. jev drives the TypeSafe typed-judgment model "
            "(key from TYPESAFE_API_KEY) as a controller."
        ),
    )
    parser.add_argument(
        "--jev-route-retarget-mode",
        choices=("never", "legacy-running"),
        default="never",
        help=(
            "For --provider jev: never lets an in-flight Move finish; "
            "legacy-running reproduces the old integration by exposing Move "
            "choices on running-clock turns while an agent is already en route."
        ),
    )
    parser.add_argument(
        "--jev-policy",
        choices=("api", "first", "uniform"),
        default="api",
        help=(
            "For --provider jev: api queries Jev; first and uniform are "
            "zero-cost adapter controls over the same enumerated actions."
        ),
    )
    parser.add_argument(
        "--converse-model",
        default=None,
        help=(
            "bedrock-runtime modelId for --provider converse (e.g. "
            "nvidia.nemotron-super-3-120b). Defaults to --model."
        ),
    )
    parser.add_argument(
        "--converse-cache-point",
        dest="converse_cache_point",
        action="store_true",
        default=False,
        help=(
            "--provider converse: insert a cachePoint on the static prefix and "
            "count Converse cache tokens (off by default; the price relationship "
            "is unverified, see llm_pricing.py)."
        ),
    )
    parser.add_argument(
        "--synchronous", action="store_true",
        help="Run through the manual-step synchronous bridge mode",
    )
    parser.add_argument(
        "--sync-tool-mode",
        choices=("blocking", "nonblocking"),
        default=None,
        help=(
            "Synchronous long-action behavior. Defaults to nonblocking for "
            "synchronous runs and blocking otherwise."
        ),
    )
    parser.add_argument(
        "--latency-replay-rate",
        type=float,
        default=None,
        metavar="HZ",
        help=(
            "In paused nonblocking mode, convert measured inference latency "
            "to simulator ticks at HZ before processing each model response."
        ),
    )
    parser.add_argument(
        "--injected-latency-file",
        default=None,
        metavar="PATH",
        help=(
            "Injected-latency arm (Amendment 1, B5): replace each call's "
            "measured latency with a draw from this pool before converting "
            "to ticks at --latency-replay-rate. Requires the replay-arm "
            "flags; the pool's model must match --model."
        ),
    )
    parser.add_argument(
        "--injected-latency-seed",
        type=int,
        default=None,
        help="RNG seed for the injected-latency draws (default: --seed).",
    )
    parser.add_argument(
        "--no-realtime",
        dest="realtime",
        action="store_false",
        default=True,
        help=(
            "Run the sim paused between control steps (task_spec realtime=False) "
            "for a clean latency-free cell. Requires --synchronous."
        ),
    )
    parser.add_argument(
        "--injected-delay",
        type=float,
        default=0.0,
        help=(
            "Additive constant in SECONDS slept after each successful model "
            "response and before tool dispatch (realtime only). Models a slow "
            "model's control-loop gap; not a target clamp. Default 0.0."
        ),
    )
    parser.add_argument(
        "--base-url", default=DEFAULT_BASE_URL,
        help="LM Studio API URL (default: THAW_LM_STUDIO_BASE_URL or http://localhost:1234/v1; auto-detects 1235 fallback)",
    )
    parser.add_argument(
        "--aws-profile",
        default=os.environ.get("THAW_AWS_PROFILE"),
        help=(
            "AWS profile used to mint short-lived Mantle tokens "
            "(default: THAW_AWS_PROFILE; required for --provider mantle)"
        ),
    )
    parser.add_argument(
        "--aws-region",
        default="us-east-2",
        help="Mantle region (default: us-east-2)",
    )
    parser.add_argument(
        "--reasoning-effort",
        choices=["none", "low", "medium", "high"],
        default="low",
        help="Mantle reasoning effort",
    )
    parser.add_argument(
        "--max-output-tokens",
        type=int,
        default=512,
        help="Mantle per-turn output-token ceiling",
    )
    parser.add_argument(
        "--mantle-summary-max-output-tokens",
        type=int,
        default=SUMMARY_MAX_OUTPUT_TOKENS,
        help=(
            "Output-token ceiling of the compaction summary call (default "
            f"{SUMMARY_MAX_OUTPUT_TOKENS}). Raise it for thinking models at "
            "high effort, which spend reasoning tokens before the summary text."
        ),
    )
    parser.add_argument(
        "--request-timeout",
        type=float,
        default=180.0,
        help="Mantle request timeout in seconds; the SDK does not retry implicitly",
    )
    parser.add_argument(
        "--request-retries",
        type=int,
        default=0,
        help=(
            "Explicit request retries (mantle and fake providers). A failed "
            "attempt's wall is recorded as unbilled_wall_ms and never billed "
            "to the replay clock"
        ),
    )
    parser.add_argument(
        "--mantle-reset-interval",
        type=int,
        default=8,
        help="Start a compact Mantle conversation checkpoint every N turns",
    )
    parser.add_argument(
        "--mantle-compaction-mode",
        choices=list(COMPACTION_MODES),
        default=DEFAULT_COMPACTION_MODE,
        help=(
            "turns: reset the conversation to a checkpoint every "
            "--mantle-reset-interval turns (legacy). tokens: compact when the "
            "billed prompt exceeds --mantle-context-budget, replacing history "
            "with a model-written summary plus a state snapshot (default)."
        ),
    )
    parser.add_argument(
        "--mantle-context-budget",
        type=int,
        default=DEFAULT_CONTEXT_BUDGET_TOKENS,
        help=(
            "Token budget for --mantle-compaction-mode tokens (default 120000; "
            "must stay under the 272K short-context pricing tier)."
        ),
    )
    parser.add_argument(
        "--mantle-conversation-mode",
        choices=["chained", "stateless"],
        default="chained",
        help=(
            "chained: previous_response_id chain (default). stateless: resend "
            "the local history since the last checkpoint with a cacheable "
            "static prefix."
        ),
    )
    parser.add_argument(
        "--mantle-cache-mode",
        choices=["off", "implicit", "explicit"],
        default="off",
        help=(
            "Prompt-cache request annotations: off (default), implicit "
            "(prompt_cache_key only), explicit (breakpoints; stateless only)."
        ),
    )
    parser.add_argument(
        "--mantle-reasoning-replay",
        choices=list(REASONING_REPLAY_MODES),
        default="by_id",
        help=(
            "Stateless mode only: replay prior reasoning items by id with "
            "store=true (default) or as encrypted content with store=false."
        ),
    )
    parser.add_argument(
        "--mantle-endpoint",
        choices=list(ENDPOINTS),
        default=DEFAULT_ENDPOINT,
        help=(
            "Where --provider mantle sends its Responses API requests: mantle "
            "(Amazon Bedrock, bearer minted from --aws-profile) or "
            "openai-compatible (a local server such as LM Studio at "
            "--mantle-base-url with a static --mantle-api-key; no AWS)"
        ),
    )
    parser.add_argument(
        "--mantle-base-url",
        default=None,
        help=(
            "Base URL of the openai-compatible endpoint (default: "
            "THAW_LM_STUDIO_BASE_URL or http://localhost:1234/v1). Ignored, "
            "and never recorded, on the Bedrock endpoint."
        ),
    )
    parser.add_argument(
        "--mantle-api-key",
        default=DEFAULT_LOCAL_API_KEY,
        help="Static API key for the openai-compatible endpoint (never logged)",
    )
    parser.add_argument(
        "--mantle-send-prompt-cache-key",
        dest="mantle_send_prompt_cache_key",
        action="store_true",
        default=None,
        help=(
            "openai-compatible endpoint: also send prompt_cache_key (off by "
            "default off Bedrock; turn on once the parity probe shows the "
            "server accepts it)"
        ),
    )
    parser.add_argument(
        "--mantle-dump-input",
        action="store_true",
        help="Record the full request input array in every trace row",
    )
    parser.add_argument(
        "--fake-summary-failures",
        type=int,
        default=0,
        help="fake provider: the first N compaction summary calls fail with a 400",
    )
    parser.add_argument(
        "--fake-latency-ms",
        type=float,
        default=0.0,
        help="fake provider: sleep per call so measured latency is nonzero",
    )
    parser.add_argument(
        "--fake-request-failures",
        type=int,
        default=0,
        help=(
            "fake provider: the first N turn requests raise 'Request timed "
            "out.' (exercises retries and the unbilled-fault rule)"
        ),
    )
    parser.add_argument(
        "--fake-request-failure-ms",
        type=float,
        default=0.0,
        help="fake provider: wall each injected request failure consumes before raising",
    )
    parser.add_argument(
        "--observation-outcome-currency",
        dest="observation_outcome_currency",
        action="store_true",
        default=False,
        help=(
            "Add agent.last_action_outcome.is_current to every JSON "
            "observation (true only when the outcome resolved on the "
            "observation's tick or is still in flight). Off by default: the "
            "archived campaign cells were run without it."
        ),
    )
    parser.add_argument(
        "--fake-policy",
        default="roundrobin",
        help=(
            "fake provider decision policy: roundrobin (default) or "
            "scripted:<path to a JSON list of scripted responses>"
        ),
    )
    parser.add_argument(
        "--mechanics-in-system-prompt",
        dest="mechanics_in_system_prompt",
        action="store_true",
        default=True,
        help=(
            "Carry the constant mechanics block once in the system prompt and "
            "strip it from every per-turn observation (default)"
        ),
    )
    parser.add_argument(
        "--no-mechanics-in-system-prompt",
        dest="mechanics_in_system_prompt",
        action="store_false",
        help="Legacy surface: repeat the mechanics block in every observation",
    )
    parser.add_argument(
        "--flood-rules",
        choices=("on", "off"),
        default="off",
        help=(
            "Add a strategy hint describing mid-episode route floods "
            "(temporary impassable routes, mid-transit freeze, re-dispatch "
            "after the water recedes). Set on only for configs that schedule "
            "flood disasters; off keeps the system prompt byte-identical for "
            "non-flood configs (default off)."
        ),
    )
    parser.add_argument(
        "--wall-timeout", type=int, default=600,
        help="Wall-clock timeout in seconds (default: 600 = 10 min)",
    )
    parser.add_argument(
        "--context-limit", type=int, default=8192,
        help="Max tokens for context window (default: 8192)",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="RNG seed for deterministic episodes",
    )
    parser.add_argument(
        "--step-log", default=None,
        help="Path for JSONL step log (default: auto-generated)",
    )
    parser.add_argument(
        "--prompt-variant", default="default", choices=["default", "sop"],
        help="Prompt variant to request from the environment",
    )
    parser.add_argument(
        "--condition-id", default=None,
        help="Optional experiment condition label (e.g. A/B/C/D)",
    )
    parser.add_argument(
        "--run-id",
        default=None,
        help="Canonical experiment run ID recorded in results and traces",
    )
    args = parser.parse_args()
    if (
        args.provider == "mantle"
        and endpoint_of(args) == "mantle"
        and not args.aws_profile
    ):
        parser.error(
            "--provider mantle requires --aws-profile or THAW_AWS_PROFILE "
            "(not needed with --mantle-endpoint openai-compatible)"
        )
    if args.provider == "converse" and not args.aws_profile:
        parser.error(
            "--provider converse requires --aws-profile or THAW_AWS_PROFILE "
            "(the bedrock-runtime Converse credential)"
        )
    if (
        args.provider == "mantle"
        and endpoint_of(args) == "openai-compatible"
        and args.mantle_cache_mode == "explicit"
    ):
        parser.error(
            "--mantle-cache-mode explicit is Bedrock-specific; use implicit "
            "or off with --mantle-endpoint openai-compatible"
        )
    if (
        args.mantle_reasoning_replay == "none"
        and args.mantle_conversation_mode != "stateless"
    ):
        parser.error(
            "--mantle-reasoning-replay none requires "
            "--mantle-conversation-mode stateless"
        )
    if args.sync_tool_mode is None:
        args.sync_tool_mode = "nonblocking" if args.synchronous else "blocking"
    if not args.realtime and not args.synchronous:
        parser.error(
            "--no-realtime requires --synchronous: a paused sim has no wall "
            "clock to advance between control steps unless the bridge is "
            "stepped manually"
        )
    if args.injected_delay < 0.0:
        parser.error("--injected-delay must be non-negative")
    if (
        args.mantle_cache_mode == "explicit"
        and args.mantle_conversation_mode != "stateless"
    ):
        parser.error(
            "--mantle-cache-mode explicit requires "
            "--mantle-conversation-mode stateless (explicit breakpoints attach "
            "to the resent input array)"
        )
    if args.fake_latency_ms < 0.0:
        parser.error("--fake-latency-ms must be non-negative")
    if args.max_output_tokens <= 0:
        parser.error("--max-output-tokens must be positive")
    if args.mantle_summary_max_output_tokens <= 0:
        parser.error("--mantle-summary-max-output-tokens must be positive")
    if args.fake_policy != "roundrobin" and not args.fake_policy.startswith("scripted:"):
        parser.error("--fake-policy must be roundrobin or scripted:<path>")
    if args.latency_replay_rate is not None:
        if args.latency_replay_rate <= 0.0:
            parser.error("--latency-replay-rate must be positive")
        if not args.synchronous or args.realtime:
            parser.error(
                "--latency-replay-rate requires --synchronous --no-realtime"
            )
        if args.sync_tool_mode != "nonblocking":
            parser.error(
                "--latency-replay-rate requires --sync-tool-mode nonblocking"
            )
    if args.injected_latency_file is not None:
        if args.latency_replay_rate is None:
            parser.error(
                "--injected-latency-file requires --latency-replay-rate (the "
                "tick conversion) together with --synchronous --no-realtime "
                "--sync-tool-mode nonblocking"
            )
        if args.injected_delay != 0.0:
            parser.error(
                "--injected-latency-file replaces the measured window; a "
                "nonzero --injected-delay would add on top of the draw"
            )
    run_agent(args)


if __name__ == "__main__":
    main()
