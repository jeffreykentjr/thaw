#!/usr/bin/env python3
"""Vanilla LLM baseline agent for Thaw. Uses local LM Studio (Qwen 3.5) for decisions."""

import argparse
import asyncio
import copy
import hashlib
import json
import math
import os
import re
import statistics
import sys
import time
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
    LmStudioProvider,
    MantleProvider,
    ProviderRequestError,
)
from openreward.observation import render_observation_json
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
            "Simulation time advances automatically from measured inference "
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
    tool_by_name["move_to"]["function"]["description"] = (
        "Move an agent across the zone graph. Provide exactly one of target_zone "
        "(auto-pathfinds across the graph) or target_route (travels along that "
        "specific route to its other endpoint). Same-zone Move = no-op success in "
        "one tick. While ON a route, gather/deposit return FailedPrecondition. "
        "Per-tick energy on a route scales with route terrain. "
        f"{long_action_note}"
    )
    tool_by_name["gather"]["function"]["description"] = (
        "Command an agent to gather from a resource node. Provide either "
        "resource_node (node_id from available_actions) or resource_type "
        "(GeothermalOre/CryoCrystal/XenofloraSample, resolves to a node in "
        f"the agent's current zone). Takes {gather_duration} ticks. "
        f"{long_action_note}"
        "Agent must be IN the resource node's zone (Location: IN ZONE Z<k>); "
        "on-route agents get FailedPrecondition."
    )
    tool_by_name["process"]["function"]["description"] = (
        f"Process a raw resource into goods at the outpost. Takes "
        f"{process_duration} ticks normally, doubled to "
        f"{process_duration * 2} ticks while the Power subsystem is offline. "
        f"{long_action_note}"
        "GeothermalOre -> HeatCell, CryoCrystal -> FuelRod, "
        "XenofloraSample -> FilterCompound."
    )
    tool_by_name["deposit"]["function"]["description"] = (
        "Deposit goods from inventory into the outpost. Instant action. "
        "Depositing refills the corresponding subsystem buffer."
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


def _observation_json_content(env, agent_id, metadata, char_limit):
    """Build the JSON tool-result content for an observation-returning tool.

    Reads the current structured state from the environment bridge and renders
    it through openreward.observation.render_observation_json, then fits it to
    the char budget structurally (never a mid-JSON string slice) so the payload
    is always valid JSON. Returns a JSON string.
    """
    all_obs = {}
    if env.bridge is not None:
        all_obs = env.bridge.get_all_latest() or {}
    obs_for_agent = all_obs.get(agent_id)
    if obs_for_agent is None:
        obs_for_agent = all_obs.get(str(agent_id), {})
    obs_json = render_observation_json(
        agent_id,
        obs_for_agent,
        all_obs,
        env.episode_info,
        last_action_metadata=(metadata or None),
    )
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
    return dump(payload)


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
        "mode": (
            "latency_replay" if latency_replay_rate is not None
            else "realtime" if realtime
            else "paused"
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


# -- Context management --

# Conservative chars-per-token ratio for Thaw's dense numeric/coordinate content.
# Thaw observations contain coordinates, IDs, and short tokens that tokenize
# closer to 1:1 with characters than typical English prose (~3.5).
CHARS_PER_TOKEN = 2.5
PRIMARY_OBSERVATION_CHAR_LIMIT = 6000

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
    requested = str(requested_model or "").strip().lower()
    key = str(key or "").strip().lower()
    if not requested or not key:
        return False
    if requested == key:
        return True
    if "/" in requested and requested.split("/", 1)[1] == key:
        return True
    return False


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


def build_system_message(
    initial_prompt,
    *,
    process_duration=30,
    tick_compression=1.0,
):
    """Build the system message from the initial prompt.

    process_duration and tick_compression come from episode_info["params"]
    (threaded by the caller after env.setup(), #187) so the strategy hints
    quote the active config's numbers: the power-offline example doubles the
    real process duration, and the integrity-drain base is scaled by
    tick_compression exactly as the sim scales it.
    """
    integrity_base = 0.05 * float(tick_compression or 1.0)
    strategy = (
        "\n\nSTRATEGY HINTS:\n"
        "- Use observe (free, no-action) to inspect any agent's current state without consuming a tick. Survey your team before deciding what to do.\n"
        "- When in a zone with unknown nodes, call observe first -- it lists every gatherable node with its resource_type, node_id, and current quantity/quality. Don't guess names or IDs.\n"
        "- Watch zone thaw_level. Some resources are thaw-gated (see the NODE DIRECTORY in the initial prompt for thresholds); attempting to gather a node in a zone whose thaw_level is below the gate just fails. Move agents to higher-thaw zones first when waiting for early-game lanes to unlock.\n"
        "- Prioritize keeping subsystem buffers from emptying. "
        "Check which buffer is lowest and gather/process/deposit that resource first.\n"
        "- Subsystem failure is graceful: when a buffer empties, the subsystem stops being operational and health begins to decay; refilling the buffer before health hits 0 recovers it. Power buffer empty does NOT instantly fail the subsystem.\n"
        f"- Integrity drains 0 when all subsystems are operational and at least {integrity_base:.3f} * n_offline^2 per tick otherwise (cold damage and contamination add more); one offline subsystem is survivable for many ticks, two offline cascades fast.\n"
        "- Movement is graph-constrained: each agent is either IN a zone or ON a route. While ON a route, gather/deposit will fail -- watch the LOCATION line. Once Move is dispatched the agent auto-continues every tick until it arrives; you do NOT need to reissue Move. Issuing a new command overrides the previous one.\n"
        "- Assign agents to different resource types for parallelism.\n"
        "- The resource chain is: gather raw -> process at station -> deposit at outpost.\n"
        "- Keep agents near the outpost zone for energy regeneration. Thermal offline throttles regen to 25%, so prioritize thermal recovery if energy is bottlenecking the team.\n"
        f"- Power offline doubles processing duration; if power is offline, expect process tools to take ~{process_duration * 2} ticks instead of {process_duration}.\n"
        "- Watch for fauna threats and low energy.\n"
        "- Call one tool at a time. Each tool call commands one agent.\n"
        "- Focus on observe, move_to, gather, process, deposit, and get_rules.\n"
        "- Do not invent messaging or coordination payloads. Communication tools are not part of this evaluation."
    )
    return initial_prompt + strategy


def classify_final_outcome(
    *,
    infrastructure_error,
    provider_error,
    wall_budget_exhausted,
    terminal_data,
):
    """Apply the preregistered failure precedence to one completed run."""
    if infrastructure_error:
        return "infrastructure_error"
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


def run_agent(args):
    """Run the LLM baseline agent."""
    sync_tool_mode = getattr(args, "sync_tool_mode", None)
    if sync_tool_mode is None:
        sync_tool_mode = "nonblocking" if args.synchronous else "blocking"
    latency_replay_rate = getattr(args, "latency_replay_rate", None)
    api_model = args.api_model or args.model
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
    else:
        if not args.model.startswith("openai.gpt-5.6-"):
            print("ERROR: Mantle rebuttal runs require an openai.gpt-5.6-* model")
            sys.exit(2)
        model_provider = MantleProvider(
            model=args.model,
            profile=args.aws_profile,
            region=args.aws_region,
            effort=args.reasoning_effort,
            max_output_tokens=args.max_output_tokens,
            timeout_seconds=args.request_timeout,
            reset_interval=args.mantle_reset_interval,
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
            source="mantle_llm" if args.provider == "mantle" else "local_llm",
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
        )
        ctx = ContextManager(args.context_limit, system_msg)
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
            clock_mode=(
                "latency_replay" if latency_replay_rate is not None
                else "realtime" if args.realtime else "paused"
            ),
            dispatch_mode=sync_tool_mode,
            tick_rate=args.tick_rate,
            latency_replay_rate=latency_replay_rate,
            reasoning_effort=(
                args.reasoning_effort if args.provider == "mantle" else None
            ),
            max_output_tokens=args.max_output_tokens,
            mantle_reset_interval=(
                args.mantle_reset_interval if args.provider == "mantle" else None
            ),
            observation_char_limit=PRIMARY_OBSERVATION_CHAR_LIMIT,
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
        step = 0
        finished = False
        wall_start = time.monotonic()
        wall_budget = args.wall_timeout
        last_tick = 0
        provider_error = None
        infrastructure_error = None
        wall_budget_exhausted = False
        latency_tick_carry = 0.0
        latency_replay_total_ticks = 0
        last_latency_advanced_ticks = 0

        def apply_latency_replay(inference_wall_ms):
            """Advance paused time for one completed provider request window."""
            nonlocal latency_tick_carry, latency_replay_total_ticks
            nonlocal last_latency_advanced_ticks, last_tick, finished
            last_latency_advanced_ticks = 0
            if latency_replay_rate is None:
                return 0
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
            consume_step=True,
            provider_extra=None,
        ):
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
                        args.reasoning_effort
                        if args.provider == "mantle"
                        else None
                    ),
                    "conversation_reset": False,
                    "dispatched": False,
                    "model_response": model_response,
                    "tool_metadata": None,
                    "latency_replay_rate": latency_replay_rate,
                    "latency_advanced_ticks": last_latency_advanced_ticks,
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
            api_messages = ctx.get_messages()
            response = None
            request_retries = 0
            output_cap_retries = 0
            output_limit = args.max_output_tokens
            request_event_logged = False
            while response is None:
                call_timeout = remaining_request_timeout(
                    wall_start,
                    wall_budget,
                    args.request_timeout,
                )
                if call_timeout is None:
                    wall_budget_exhausted = True
                    break
                try:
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
                                    "checkpoint_input": incomplete.checkpoint_input,
                                },
                            )
                            response = None
                            output_limit = max(2048, output_limit * 2)
                            inference_wall_start = time.monotonic()
                            continue
                        provider_error = (
                            "incomplete provider response: "
                            f"{incomplete.incomplete_reason or 'unknown'}"
                        )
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
                                "checkpoint_input": incomplete.checkpoint_input,
                            },
                        )
                        response = None
                        request_event_logged = True
                        break
                except ProviderRequestError as e:
                    if (
                        args.provider == "mantle"
                        and request_retries < args.request_retries
                    ):
                        request_retries += 1
                        delay = min(2.0, 0.5 * (2 ** (request_retries - 1)))
                        print(
                            f"  LLM API error: {e}; retry "
                            f"{request_retries}/{args.request_retries}"
                        )
                        time.sleep(delay)
                        continue
                    if time.monotonic() - wall_start >= wall_budget:
                        wall_budget_exhausted = True
                        inference_wall_ms = (
                            time.monotonic() - inference_wall_start
                        ) * 1000
                        apply_latency_replay(inference_wall_ms)
                        log_control_event(
                            "wall_budget_exhausted",
                            action_name="provider_request",
                            wall_clock_ms=inference_wall_ms,
                            inference_wall_ms=round(inference_wall_ms, 1),
                            request_retries=request_retries,
                        )
                        request_event_logged = True
                        break
                    print(f"  LLM API error: {e}")
                    provider_error = f"{type(e).__name__}: {e}"
                    inference_wall_ms = (
                        time.monotonic() - inference_wall_start
                    ) * 1000
                    apply_latency_replay(inference_wall_ms)
                    log_control_event(
                        "provider_failure",
                        action_name="provider_request",
                        wall_clock_ms=inference_wall_ms,
                        inference_wall_ms=round(inference_wall_ms, 1),
                        request_retries=request_retries,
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
            apply_latency_replay(inference_wall_ms)
            if finished:
                break
            served_model = response.served_model
            if args.provider == "lm-studio" and served_model != api_model:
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
            provider_extra = {
                "provider": args.provider,
                "provider_response_id": response.provider_response_id,
                "served_model": served_model,
                "inference_wall_ms": round(inference_wall_ms, 1),
                "reasoning_tokens": usage.reasoning_tokens,
                "request_retries": request_retries,
                "reasoning_effort": (
                    args.reasoning_effort if args.provider == "mantle" else None
                ),
                "conversation_reset": response.conversation_reset,
                "model_response": True,
                "latency_replay_rate": latency_replay_rate,
                "latency_advanced_ticks": last_latency_advanced_ticks,
                "assistant_text": response.content,
                "reasoning_summary": response.reasoning,
                "output_status": response.output_status,
                "incomplete_reason": response.incomplete_reason,
                "max_output_tokens": response.max_output_tokens,
                "checkpoint_input": response.checkpoint_input,
            }

            if len(assistant_msg.tool_calls) > 1:
                for extra_call in assistant_msg.tool_calls[1:]:
                    log_control_event(
                        "extra_tool_call",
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
                        },
                    )
                    step += 1
                    continue

                try:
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
                        action_result="unknown_tool",
                        terminal=False,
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
                        env, agent_id, metadata, json_char_limit
                    )
                    parsed_content = json.loads(content)
                    if parsed_content.get("_truncated"):
                        infrastructure_error = (
                            "primary observation exceeded contract budget: "
                            f"{parsed_content['_truncated']}"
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

            if infrastructure_error:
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
            observed_terminal if not infrastructure_error else None
        )
        outcome = classify_final_outcome(
            infrastructure_error=infrastructure_error,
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
            "injected_delay_ms": injected_delay_ms,
            "condition_id": args.condition_id,
            "run_id": args.run_id,
            "clock_mode": (
                "latency_replay" if latency_replay_rate is not None
                else "realtime" if args.realtime else "paused"
            ),
            "dispatch_mode": sync_tool_mode,
            "mantle_reset_interval": (
                args.mantle_reset_interval if args.provider == "mantle" else None
            ),
            "reasoning_effort": (
                args.reasoning_effort if args.provider == "mantle" else None
            ),
            "max_output_tokens": args.max_output_tokens,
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
            ),
        }
        if provider_error and not terminal_data:
            result_obj["provider_error"] = provider_error
        elif provider_error:
            result_obj["superseded_provider_error"] = provider_error
        if infrastructure_error:
            result_obj["infrastructure_error"] = infrastructure_error
        if terminal_data:
            result_obj["outcome"] = terminal_data.get("outcome", "unknown")
            for k, v in terminal_data.items():
                if k not in result_obj:
                    result_obj[k] = v
        else:
            result_obj["outcome"] = outcome
            result_obj["survival_ticks"] = int(last_tick)
        print(f"RESULT_JSON: {json.dumps(result_obj)}")

    finally:
        if step_logger is not None:
            step_logger.close()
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
        choices=["lm-studio", "mantle"],
        default="lm-studio",
        help="Inference provider (default: lm-studio)",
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
        default="bedrock",
        help="AWS profile used to mint short-lived Mantle tokens",
    )
    parser.add_argument(
        "--aws-region",
        default="us-east-2",
        help="Mantle region (default: us-east-2)",
    )
    parser.add_argument(
        "--reasoning-effort",
        choices=["low", "medium", "high"],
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
        "--request-timeout",
        type=float,
        default=180.0,
        help="Mantle request timeout in seconds; the SDK does not retry implicitly",
    )
    parser.add_argument(
        "--request-retries",
        type=int,
        default=0,
        help="Explicit Mantle request retries; elapsed retry time remains measured",
    )
    parser.add_argument(
        "--mantle-reset-interval",
        type=int,
        default=8,
        help="Start a compact Mantle conversation checkpoint every N turns",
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
    run_agent(args)


if __name__ == "__main__":
    main()
