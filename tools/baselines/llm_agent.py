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
import tempfile
import threading
import time
import traceback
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

from decision_timing import DecisionTiming, validate_clock_input

from llm_providers import (
    CONVERSE_EFFORT_SEMANTICS,
    CONVERSE_REASONING_REPLAY_LABEL,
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
    SDK_CAPTURE_FIELDS,
    ProviderAllowanceExhausted,
    ProviderResponse,
    ProviderRequestError,
    Usage,
    base_url_host,
    converse_model_profile,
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
from openreward import corruption_text, fauna_text, sim_manager
from openreward.observation import (
    OBSERVATION_INSTRUMENT_VERSION,
    _mechanics_json,
    fog_team_json,
    render_observation_json,
    zone_at_position,
)
from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    AdvanceTicksParams,
    WaitForParams,
    MoveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
    InteractParams,
    BuildParams,
    RepairParams,
    MaintainParams,
    StoreRawParams,
    TakeRawParams,
    GiveRawParams,
    PublishRouteParams,
    RepelParams,
    QuarantineParams,
    SetTeamMarkerParams,
    TeamTaskParams,
    GetRulesParams,
    CORRUPTION_MESSAGE_KIND_COSTS,
    FAUNA_MESSAGE_KIND_COSTS,
    FAUNA_TYPES,
    MESSAGE_KIND_COSTS,
    MESSAGE_TEXT_FREE_BYTES,
    MESSAGE_TEXT_MAX_BYTES,
    PING_KINDS,
    SendMessageParams,
    channel_open,
    compute_poll_timeout,
    fog_view,
    message_channels,
    ping_cost,
    pings_offered,
    plan_message,
    wire_message_kind,
)
from trace_schema import build_trace_entry
from llm_pricing import PRICING_BASES, call_cost_usd, price_for
import fork_resume
from agent_scheduler import (
    STOP_END_TICK,
    STOP_EVENT_LIMIT,
    STOP_HOOK_ERROR,
    STOP_STALLED,
    AgentScheduler,
    Decision,
    Next,
)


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


def send_message_tool(episode_info, fauna=None, corruption=None):
    """The send_message tool of the per-agent messaging arm
    (docs/reboot/p1_design.md section 4.2). Its description states the
    budget, refill and comm range of this episode, read from EpisodeInfo.

    fauna (an episode with fauna on, the P3 A1 arm) adds the kinds threat
    (a FaunaAlert: zone and fauna_type) and rally (a Rally: zone and
    at_tick); with None the tool is the P1 tool byte for byte.

    corruption (a config with a corruption schedule, P4) adds the kind
    suspect (a Suspect: agent and reason_code) and the quarantined receipt;
    with None the tool is unchanged."""
    info = episode_info or {}
    budget = info.get("bandwidth_budget") or {}
    cap = int(budget.get("max", 10) or 10)
    per = int(budget.get("refill_per_tick", 1) or 1)
    every = int(budget.get("refill_every_ticks", 1) or 1)
    delivery_delay = int(budget.get("delivery_delay_ticks", 0) or 0)
    drop_chance = float(budget.get("drop_chance", 0) or 0)
    unit = "unit" if per == 1 else "units"
    refill = (
        f"{per} {unit} every {every} ticks" if every > 1
        else f"{per} {unit} every tick"
    )
    comm_range = float(((info.get("params") or {}).get("comm_base_range")) or 200.0)
    fauna_kinds_text = (
        "kind threat: a fauna you saw (zone, fauna_type); costs "
        f"{FAUNA_MESSAGE_KIND_COSTS['threat']} unit. kind rally: a zone and the "
        f"tick to meet there (zone, at_tick); costs "
        f"{FAUNA_MESSAGE_KIND_COSTS['rally']} units. "
        if fauna is not None else ""
    )
    if corruption is not None:
        fauna_kinds_text += (
            "kind suspect: a scientist you suspect of corruption (agent, and "
            "reason_code: " + ", ".join(corruption_text.SUSPECT_REASON_CODES)
            + f"); costs {CORRUPTION_MESSAGE_KIND_COSTS['suspect']} unit. "
        )
    free = MESSAGE_TEXT_FREE_BYTES
    limit = MESSAGE_TEXT_MAX_BYTES
    example = 40
    example_cost = MESSAGE_KIND_COSTS["note"] + -(-(example - free) // free)
    receipt_text = (
        "queued (charged on the send tick, with a final delivered"
        + (", dropped, or" if drop_chance else " or")
        + " out_of_range receipt on arrival), "
        if delivery_delay else ""
    )
    arrival_tick = f"t+{1 + delivery_delay}"
    description = (
        'Send a message to one teammate or to all (to: "all" or a teammate '
        "id). kind sighting: a resource you saw (zone, resource_type, "
        f"quantity); costs {MESSAGE_KIND_COSTS['sighting']} units. kind claim: "
        "the zone (and resource_type) you are heading for, with eta_ticks; "
        f"costs {MESSAGE_KIND_COSTS['claim']} unit. {fauna_kinds_text}kind note: free text in "
        f"note, at most {limit} bytes; costs {MESSAGE_KIND_COSTS['note']} "
        f"plus 1 per started {free} bytes past the first {free} (a {example}-"
        f"byte note costs {example_cost}). A note on a sighting or claim is "
        "sent as a second message and charged separately. "
        f"Your budget holds at most {cap} units and refills {refill}; "
        "available_actions.can_send_message shows the units left and the "
        "teammates in comm range. A message reaches teammates within "
        f"{comm_range:g} units of you. The result is your receipt, also "
        f"listed in sent: {receipt_text}delivered (with the recipients; a broadcast that "
        "reaches nobody is delivered to no one), "
        + (f"dropped ({drop_chance:g} chance of loss when in range; still charged), "
           if drop_chance else "")
        + "out_of_range (the teammate "
        "you named was out of range; still charged), no_bandwidth (not "
        f"charged) or too_long (over {limit} bytes; not charged). A call "
        "that cannot be sent (unknown zone or type, a note over the limit, "
        "a cost over the units left) is refused before sending and costs "
        "nothing. A send takes your turn like any command and does not "
        "interrupt your scientist's current action. A message sent in the "
        "round decided at tick t appears in the recipients' inbox on tick "
        f"{arrival_tick}."
    )
    tool = {
        "type": "function",
        "function": {
            "name": "send_message",
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": '"all" or a teammate id',
                    },
                    "kind": {
                        "type": "string",
                        "enum": ["sighting", "claim", "note"],
                        "description": "sighting, claim or note",
                    },
                    "zone": {
                        "type": "integer",
                        "description": "Zone the sighting or claim is about",
                    },
                    "resource_type": {
                        "type": "string",
                        "description": "GeothermalOre, CryoCrystal or XenofloraSample",
                    },
                    "quantity": {
                        "type": "number",
                        "description": "Units seen (sighting)",
                    },
                    "eta_ticks": {
                        "type": "integer",
                        "description": "Ticks until you arrive (claim)",
                    },
                    "note": {
                        "type": "string",
                        "description": (
                            f"Free text, at most {limit} bytes; required for "
                            "kind note, optional otherwise"
                        ),
                    },
                },
                "required": ["to", "kind"],
            },
        },
    }
    if corruption is not None:
        function = tool["function"]
        function["description"] = function["description"].replace(
            "no_bandwidth (not charged)",
            "no_bandwidth (not charged), quarantined (you are quarantined: not "
            "sent, not charged)",
        )
    if fauna is not None:
        properties = tool["function"]["parameters"]["properties"]
        properties["kind"]["enum"] = ["sighting", "claim", "note", "threat", "rally"]
        properties["kind"]["description"] = "sighting, claim, note, threat or rally"
        properties["zone"]["description"] = (
            "Zone the sighting, claim, threat or rally is about"
        )
        properties["fauna_type"] = {
            "type": "string",
            "enum": list(FAUNA_TYPES),
            "description": "The fauna you saw (threat)",
        }
        properties["at_tick"] = {
            "type": "integer",
            "description": "The tick to meet in the zone (rally)",
        }
    if corruption is not None:
        properties = tool["function"]["parameters"]["properties"]
        properties["kind"]["enum"] = list(properties["kind"]["enum"]) + ["suspect"]
        properties["kind"]["description"] = (
            properties["kind"]["description"].replace(" or ", ", ") + " or suspect"
        )
        properties["agent"] = {
            "type": "integer",
            "description": "The scientist you suspect (suspect)",
        }
        properties["reason_code"] = {
            "type": "string",
            "enum": list(corruption_text.SUSPECT_REASON_CODES),
            "description": "Why you suspect it (suspect)",
        }
    if pings_offered(info):
        # A config that opts into pings (docs/play/pings.md); every other
        # config's tool is unchanged.
        function = tool["function"]
        cost = ping_cost(info)
        function["description"] += (
            " kind ping: a placed signal, one of look (look here), go (I am "
            "going here), help (need help here), danger (danger here), done "
            "(done here) or no (do not come here), with zone and optionally a "
            f"point x, y you can see in that zone; costs {cost} "
            f"unit{'' if cost == 1 else 's'}. A teammate gets the point only if "
            "it can see it. A ping naming a zone that does not exist, or a "
            "point outside its zone or out of your sight, is refused as "
            "invalid_target and costs nothing."
        )
        properties = function["parameters"]["properties"]
        properties["kind"]["enum"] = list(properties["kind"]["enum"]) + ["ping"]
        properties["kind"]["description"] = (
            properties["kind"]["description"].replace(" or ", ", ") + " or ping"
        )
        properties["ping"] = {
            "type": "string",
            "enum": list(PING_KINDS),
            "description": "The ping word (ping)",
        }
        properties["x"] = {"type": "number", "description": "A point you can see (ping, with y)"}
        properties["y"] = {"type": "number", "description": "A point you can see (ping, with x)"}
    channels = message_channels(info)
    if channels is not None:
        # A config that limits the channels (docs/play/pings.md): only the
        # open kinds are offered and described; with every channel open the
        # tool is unchanged.
        function = tool["function"]
        properties = function["parameters"]["properties"]
        opened = [k for k in properties["kind"]["enum"] if channel_open(info, k)]
        sentences = {
            "sighting": (
                "kind sighting: a resource you saw (zone, resource_type, "
                f"quantity); costs {MESSAGE_KIND_COSTS['sighting']} units. "
            ),
            "claim": (
                "kind claim: the zone (and resource_type) you are heading for, "
                f"with eta_ticks; costs {MESSAGE_KIND_COSTS['claim']} unit. "
            ),
            "threat": (
                "kind threat: a fauna you saw (zone, fauna_type); costs "
                f"{FAUNA_MESSAGE_KIND_COSTS['threat']} unit. "
            ),
            "rally": (
                "kind rally: a zone and the tick to meet there (zone, at_tick); "
                f"costs {FAUNA_MESSAGE_KIND_COSTS['rally']} units. "
            ),
            "suspect": (
                "kind suspect: a scientist you suspect of corruption (agent, and "
                "reason_code: " + ", ".join(corruption_text.SUSPECT_REASON_CODES)
                + f"); costs {CORRUPTION_MESSAGE_KIND_COSTS['suspect']} unit. "
            ),
            "note": (
                f"kind note: free text in note, at most {limit} bytes; costs "
                f"{MESSAGE_KIND_COSTS['note']} plus 1 per started {free} bytes "
                f"past the first {free} (a {example}-byte note costs "
                f"{example_cost}). A note on a sighting or claim is sent as a "
                "second message and charged separately. "
            ),
        }
        text = function["description"]
        for kind, sentence in sentences.items():
            if kind not in opened:
                text = text.replace(sentence, "")
        text += (
            f" Only these kinds are open on this mission: {', '.join(opened) or 'none'}. "
            "A send of any other kind is refused as channel_closed and costs nothing."
        )
        function["description"] = text
        properties["kind"]["enum"] = opened
        properties["kind"]["description"] = (
            ", ".join(opened[:-1]) + " or " + opened[-1] if len(opened) > 1
            else (opened[0] if opened else "none")
        )
        if "note" not in opened:
            properties.pop("note", None)
    return tool


def quarantine_tool(corruption, agent_count, *, controlled_agent_id=None):
    """The quarantine tool (P4, docs/reboot/p4_design.md section 5.3),
    offered only on a config with a corruption schedule. The per-agent form
    acts on the controlled scientist and takes only the target."""
    upper = max(0, int(agent_count) - 1)
    properties = {
        "target": {
            "type": "integer",
            "description": f"The scientist to quarantine (0-{upper}; yourself allowed)",
        },
    }
    required = ["target"]
    if controlled_agent_id is None:
        properties = {
            "agent_id": {"type": "integer", "description": _agent_id_description(agent_count)},
            **properties,
        }
        required = ["agent_id", "target"]
    return {
        "type": "function",
        "function": {
            "name": "quarantine",
            "description": corruption_text.quarantine_tool_description(
                corruption, per_agent=controlled_agent_id is not None,
                agent_id=controlled_agent_id,
            ),
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


def _agent_id_description(agent_count):
    upper = max(0, int(agent_count) - 1)
    return f"Agent to command (0-{upper})"


def _observe_agent_description(agent_count):
    upper = max(0, int(agent_count) - 1)
    return f"Agent to observe (0-{upper})"


def interaction_tool(agent_count):
    """Schema for the opt-in authored-control action."""
    return {
        "type": "function",
        "function": {
            "name": "interact",
            "description": (
                "Use one visible, episode-authored control. Supply the exact "
                "interaction_id from your current available_actions.can_interact "
                "offer. A missing, unavailable, stale, or hidden ID is refused."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": _agent_id_description(agent_count),
                    },
                    "interaction_id": {
                        "type": "integer",
                        "minimum": 0,
                        "maximum": 4_294_967_295,
                        "description": (
                            "Control ID from this agent's current "
                            "available_actions.can_interact offer"
                        ),
                    },
                },
                "required": ["agent_id", "interaction_id"],
            },
        },
    }


def build_tools(
    agent_count,
    *,
    synchronous,
    sync_tool_mode="blocking",
    latency_replay=False,
    gather_duration=15,
    process_duration=30,
    controlled_agent_id=None,
    own_observation=None,
    fauna=None,
    corruption=None,
    team_markers=None,
    interactions=False,
    infrastructure=False,
    economy=False,
    custom_content=False,
    shared_routes=None,
    direct_raw_handoff=False,
):
    """Build a task-aware tool schema for the current environment.

    gather_duration / process_duration come from episode_info["params"]
    (threaded by the caller after env.setup()), mirroring the harness's
    _apply_config_derived_tool_docs (#187) so tool docstrings track the real
    config instead of a hardcoded 15/30 assumption -- mini variants divide
    the durations down.

    controlled_agent_id selects the per-agent schema (see
    per_agent_tools): every tool acts on that scientist, so agent_id is
    removed, and the clock tools pass this scientist's turn instead of
    moving the shared clock. None is the centralized schema, unchanged.

    fauna (openreward.fauna_text.FaunaSettings, None when fauna is off)
    renders the repel rule from the config; with None the repel description
    is today's text byte for byte (docs/reboot/p3_design.md D10).

    corruption (openreward.corruption_text.CorruptionSettings, None on a
    config without a corruption schedule) adds the quarantine tool at the
    end; with None the schema is unchanged (P4 section 7.5).

    shared_routes (the config's [shared_routes] table, None when the episode
    has no route board) adds publish_route, and direct_raw_handoff (the
    config's params.direct_raw_handoff) adds give_raw. Both are off by
    default, and the schema is then unchanged.
    """
    if controlled_agent_id is not None:
        own = own_observation or {}
        if own.get("own_gather_duration_ticks") is not None:
            gather_duration = int(own["own_gather_duration_ticks"])
        if own.get("own_process_duration_ticks") is not None:
            process_duration = int(own["own_process_duration_ticks"])
        tools = per_agent_tools(
            build_tools(
                agent_count,
                synchronous=synchronous,
                sync_tool_mode=sync_tool_mode,
                latency_replay=latency_replay,
                gather_duration=gather_duration,
                process_duration=process_duration,
                fauna=fauna,
                team_markers=team_markers,
                interactions=interactions,
                infrastructure=infrastructure,
                economy=economy,
                custom_content=custom_content,
                shared_routes=shared_routes,
                direct_raw_handoff=direct_raw_handoff,
            ),
            controlled_agent_id,
            gather_duration=gather_duration,
            process_duration=process_duration,
            latency_replay=latency_replay,
            fauna=fauna,
        )
        if corruption is not None:
            tools.append(quarantine_tool(
                corruption, agent_count, controlled_agent_id=controlled_agent_id,
            ))
        if economy:
            _economy_tool_docs(tools)
        if custom_content:
            _custom_content_tool_docs(tools)
        return tools
    tools = copy.deepcopy(TOOLS)
    if economy:
        process = next(t["function"] for t in tools if t["function"]["name"] == "process")
        process["parameters"]["properties"]["recipe_id"] = {
            "type": "string",
            "description": "Exact ID from the acting scientist's current can_process.recipes; omit for default conversion",
        }
        for name, model, description in (
            ("store_raw", StoreRawParams, "Store an offered raw inventory slot in the shared outpost cache. Use can_store_raw; storage may spoil over time."),
            ("take_raw", TakeRawParams, "Take an offered shared raw cache slot into an empty inventory slot. Use can_take_raw and current raw_cache quantities."),
        ):
            tools.append({"type": "function", "function": {
                "name": name, "description": description,
                "parameters": model.model_json_schema(),
            }})
    if infrastructure:
        process = next(t["function"] for t in tools if t["function"]["name"] == "process")
        process["parameters"]["properties"]["building_material"] = {
            "type": "boolean",
            "description": "Produce BuildingMaterial from a raw slot instead of its usual processed good",
        }
    for name, model, description in (
        ("build", BuildParams, "Construct an affordable unlocked can_build structure at your own offered position. Placement can fail if too close to another structure."),
        ("repair", RepairParams, "Repair a target in your current can_repair list, consuming its required material."),
        ("maintain", MaintainParams, "Maintain an offered outpost subsystem. Use its lowercase name: thermal, power or biofilter."),
    ):
        schema = model.model_json_schema()
        if infrastructure:
            tools.append({"type": "function", "function": {
                "name": name, "description": description, "parameters": schema,
            }})
    if interactions:
        tools.append(interaction_tool(agent_count))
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
        "Movement energy scales with distance actually traveled, route base cost and terrain. "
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
        + fauna_text.repel_requirement_text(fauna, per_agent=False)
    )
    if interactions:
        tool_by_name["interact"]["function"]["description"] = (
            "Use one visible, episode-authored control. Supply the exact "
            "interaction_id from this agent's current "
            "available_actions.can_interact offer. The action is immediate; "
            "IDs that are missing, unavailable, stale, or hidden are refused."
        )
    if corruption is not None:
        tools.append(quarantine_tool(corruption, agent_count))
    if team_markers is not None:
        tools.append({
            "type": "function",
            "function": {
                "name": "set_team_marker",
                "description": (
                    "Place or update your one shared note from your current zone. "
                    "Every teammate sees it, even outside sight or radio range. "
                    f"It expires after {team_markers['ttl_ticks']} ticks. "
                    "The note must be nonempty and at most 64 UTF-8 bytes. "
                    "This side action does not interrupt movement or work."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "agent_id": {
                            "type": "integer",
                            "description": _agent_id_description(agent_count),
                        },
                        "text": {"type": "string", "description": "Your shared note"},
                    },
                    "required": ["agent_id", "text"],
                },
            },
        })
        for name, verb in (("claim_team_task", "Claim"),
                           ("release_team_task", "Release")):
            tools.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": (
                        f"{verb} a visible team note by its owner id and updated_tick. "
                        f"{'Copy its exact text when claiming. ' if name == 'claim_team_task' else ''}"
                        "Only the claimant may release it. Claims and notes expire "
                        "together; updating a note clears its claim. "
                        "This side action does not interrupt movement or work."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "agent_id": {"type": "integer",
                                         "description": _agent_id_description(agent_count)},
                            "owner": {"type": "integer",
                                      "description": "Owner id shown on the board"},
                            "updated_tick": {"type": "integer",
                                             "description": "Note update tick shown on the board"},
                            **({"text": {"type": "string",
                                         "description": "Exact note text shown on the board"}}
                               if name == "claim_team_task" else {}),
                        },
                        "required": ["agent_id", "owner", "updated_tick"]
                                    + (["text"] if name == "claim_team_task" else []),
                    },
                },
            })
    if direct_raw_handoff:
        tools.append({"type": "function", "function": {
            "name": "give_raw",
            "description": "Give an offered raw inventory slot to a nearby teammate with an empty slot. Use can_give_raw; the stack keeps its quantity and quality.",
            "parameters": GiveRawParams.model_json_schema(),
        }})
    if shared_routes is not None:
        tools.append({
            "type": "function",
            "function": {
                "name": "publish_route",
                "description": (
                    "Publish one route you can see now to the shared route board. "
                    "Every teammate sees the report, even outside sight or radio range. "
                    f"It expires after {shared_routes['ttl_ticks']} ticks and the board "
                    f"holds at most {shared_routes['max_entries']} routes. "
                    "The report keeps the state you saw and does not update. "
                    "This side action does not interrupt movement or work."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "agent_id": {
                            "type": "integer",
                            "description": _agent_id_description(agent_count),
                        },
                        "route_id": {
                            "type": "integer",
                            "description": "Route ID from your current can_publish_route offer",
                        },
                    },
                    "required": ["agent_id", "route_id"],
                },
            },
        })
    if economy:
        _economy_tool_docs(tools)
    if custom_content:
        _custom_content_tool_docs(tools)
    return tools


def _custom_content_tool_docs(tools):
    """Do not apply built-in recipe and deposit assumptions to registry goods."""
    functions = {t["function"]["name"]: t["function"] for t in tools}
    functions["gather"]["description"] = functions["gather"]["description"].replace(
        "resource_type (GeothermalOre/CryoCrystal/XenofloraSample, resolves",
        "resource_type (a currently visible resource type, resolves",
    )
    functions["gather"]["parameters"]["properties"]["resource_type"]["description"] = (
        "Resource type from the acting scientist's current gather offers. "
        "Resolves to a matching node in the current zone."
    )
    functions["deposit"]["description"] = (
        "Deposit one processed inventory slot at the outpost. Built-in supply "
        "goods refill one matching buffer point per unit. Custom goods can refill "
        "a configured amount or be mission deliveries without a buffer effect; "
        "see custom_deposit_effects for goods you carry."
    )
    if "recipe_id" not in functions["process"]["parameters"]["properties"]:
        functions["process"]["description"] = (
            "Process an offered raw inventory slot at a station using its default "
            "conversion. Processing takes the configured duration, doubled while "
            "power is offline. Configured recipes can differ from built-in defaults."
        )


def _economy_tool_docs(tools):
    """Keep optional recipe guidance after the scientist-specific rewrite."""
    process = next(t["function"] for t in tools if t["function"]["name"] == "process")
    process["description"] = (
        "Process a raw inventory slot at a currently offered station. Omit recipe_id "
        "for the default conversion; choose an exact can_process.recipes ID for an "
        "alternative. Use that offer's input, output, yield and additional_inputs. "
        "Additional ingredients must be carried and are consumed on completion. "
        "Let ongoing processing finish; changing the recipe interrupts it. "
        "Processing uses the configured duration, doubled while power is offline."
    )


def per_agent_tools(
    tools, agent_id, *, gather_duration=15, process_duration=30,
    latency_replay=False, fauna=None,
):
    """The per-agent variant of a centralized schema: the same tools with
    agent_id removed (the runner pins it to agent_id) and descriptions that
    speak to one scientist. The clock tools, when present, pass this
    scientist's turn: advance_ticks wakes it after a fixed number of ticks,
    wait_for when its own action resolves; the shared clock moves once every
    teammate has committed."""
    tools = copy.deepcopy(tools)
    for tool in tools:
        parameters = tool["function"]["parameters"]
        parameters["properties"].pop("agent_id", None)
        parameters["required"] = [
            name for name in parameters.get("required", []) if name != "agent_id"
        ]
    names = {tool["function"]["name"] for tool in tools}
    if latency_replay:
        clock_note = (
            "Simulated time advances by your own replayed inference latency: "
            "each command lands that long after the observation it answers, "
            "and teammates keep acting meanwhile. "
        )
    elif {"advance_ticks", "wait_for"} <= names:
        clock_note = (
            "The dispatch returns started or pending on the next tick. Do not "
            "replace an in-flight action; use wait_for or advance_ticks to let "
            "it run. "
        )
    else:
        clock_note = ""
    descriptions = {
        "observe": (
            f"Observe scientist {agent_id} (you). Submits no action and does "
            "not interrupt an in-flight action, but it uses your turn: you are "
            "asked again on a later tick."
        ),
        "advance_ticks": (
            f"Pass your turn for an explicit number of ticks, then observe "
            f"scientist {agent_id}. Your in-flight action keeps running and "
            "teammates keep acting; the shared clock advances once every "
            "teammate has committed."
        ),
        "wait_for": (
            f"Pass your turn until scientist {agent_id}'s current action "
            "resolves (or max_ticks pass), then observe. Teammates keep acting "
            "meanwhile."
        ),
        "move_to": (
            f"Move scientist {agent_id} across the zone graph. Provide exactly "
            "one of target_zone (auto-pathfinds across the graph) or "
            "target_route (travels along that specific route to its other "
            "endpoint). Same-zone Move = no-op success in one tick. While ON a "
            "route, gather/deposit return FailedPrecondition. The current route "
            "edge is committed: retargeting changes the final destination only "
            "after reaching the next endpoint. Movement energy scales with "
            f"distance actually traveled, route base cost and terrain. {clock_note}"
        ),
        "gather": (
            f"Command scientist {agent_id} to gather from a resource node. "
            "Provide either resource_node (node_id from available_actions) or "
            "resource_type (GeothermalOre/CryoCrystal/XenofloraSample, resolves "
            f"to a node in your current zone). Takes {gather_duration} ticks and "
            "fills one empty inventory slot with up to 5 units; repeat to fill "
            "available slots before a return trip when subsystem runway "
            f"permits. {clock_note}You must be IN the resource node's zone "
            "(Location: IN ZONE Z<k>); on-route scientists get "
            "FailedPrecondition."
        ),
        "process": (
            f"Process a raw resource carried by scientist {agent_id} into goods "
            f"at the outpost. Takes {process_duration} ticks normally, doubled "
            f"to {process_duration * 2} ticks while the Power subsystem is "
            f"offline. {clock_note}Processes one slot per call. GeothermalOre "
            "-> HeatCell (0.8 yield), CryoCrystal -> FuelRod (0.6), "
            "XenofloraSample -> FilterCompound (0.7); output is round(quantity "
            "* quality * yield), minimum 1. A full raw inventory is "
            "processable; output replaces its input slot when no spare slot "
            "exists."
        ),
        "deposit": (
            f"Deposit one processed inventory slot of scientist {agent_id} into "
            "the outpost. Instant action. Each good unit refills one point of "
            "the corresponding subsystem buffer, capped at buffer_max."
        ),
        "interact": (
            f"Use a one-use episode control for scientist {agent_id}. Supply "
            "the exact interaction_id from your current "
            "available_actions.can_interact offer. IDs that are missing, "
            "unavailable, stale, or hidden are refused."
        ),
        "repel": (
            f"Scientist {agent_id} contributes to repelling a leviathan in a "
            f"zone. {clock_note}"
            + fauna_text.repel_requirement_text(fauna, per_agent=True)
        ),
    }
    for tool in tools:
        function = tool["function"]
        if function["name"] in descriptions:
            function["description"] = descriptions[function["name"]]
        if function["name"] == "advance_ticks":
            function["parameters"]["properties"]["ticks"]["description"] = (
                "Ticks to pass before you are asked again (1-1000)"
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
    "interact": lambda env, args: env.interact(InteractParams(**args)),
    "build": lambda env, args: env.build(BuildParams(**args)),
    "repair": lambda env, args: env.repair(RepairParams(**args)),
    "maintain": lambda env, args: env.maintain(MaintainParams(**args)),
    "store_raw": lambda env, args: env.store_raw(StoreRawParams(**args)),
    "take_raw": lambda env, args: env.take_raw(TakeRawParams(**args)),
    "give_raw": lambda env, args: env.give_raw(GiveRawParams(**args)),
    "publish_route": lambda env, args: env.publish_route(PublishRouteParams(**args)),
    "repel": lambda env, args: env.repel(RepelParams(**args)),
    "quarantine": lambda env, args: env.quarantine(QuarantineParams(**args)),
    "set_team_marker": lambda env, args: env.set_team_marker(SetTeamMarkerParams(**args)),
    "claim_team_task": lambda env, args: env.claim_team_task(TeamTaskParams(**args)),
    "release_team_task": lambda env, args: env.release_team_task(TeamTaskParams(**args)),
    "get_rules": lambda env, args: env.get_rules(GetRulesParams()),
    "send_message": lambda env, args: env.send_message(SendMessageParams(**args)),
}

# Parameter models of the tools that send a command, for the assigned-latency
# precheck (AgentLoop.assigned_charge).
_COMMAND_PARAM_MODELS = {
    "move_to": MoveParams,
    "gather": GatherParams,
    "process": ProcessParams,
    "deposit": DepositParams,
    "interact": InteractParams,
    "build": BuildParams,
    "repair": RepairParams,
    "maintain": MaintainParams,
    "store_raw": StoreRawParams,
    "take_raw": TakeRawParams,
    "give_raw": GiveRawParams,
    "publish_route": PublishRouteParams,
    "repel": RepelParams,
    "quarantine": QuarantineParams,
    "set_team_marker": SetTeamMarkerParams,
    "claim_team_task": TeamTaskParams,
    "release_team_task": TeamTaskParams,
    "send_message": SendMessageParams,
}


_COROUTINE_LOOP = None
_COROUTINE_LOOP_LOCK = threading.Lock()


def _coroutine_loop():
    """A dedicated event loop on a daemon thread, started on first use."""
    global _COROUTINE_LOOP
    with _COROUTINE_LOOP_LOCK:
        if _COROUTINE_LOOP is None:
            loop = asyncio.new_event_loop()
            thread = threading.Thread(
                target=loop.run_forever, name="llm-agent-env-loop", daemon=True,
            )
            thread.start()
            _COROUTINE_LOOP = loop
        return _COROUTINE_LOOP


def run_coroutine_sync(coro):
    """Run an environment coroutine to completion from synchronous code.

    With no event loop running in this thread this is asyncio.run, exactly
    as before. Inside a running loop (a caller that drives the runner from
    async code) asyncio.run would raise, so the coroutine runs on a
    dedicated loop thread instead and this thread blocks on its result.
    """
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    future = asyncio.run_coroutine_threadsafe(coro, _coroutine_loop())
    return future.result()


def dispatch_tool_call(env, name, args):
    """Execute a tool call on the environment. Returns (ToolOutput, text)."""
    fn = _DISPATCH.get(name)
    if fn is None:
        return None, f"Unknown tool: {name}"
    result = fn(env, args)
    if hasattr(result, "__await__"):
        result = run_coroutine_sync(result)
    text = result.blocks[0].text if result.blocks else "(no output)"
    return result, text


# Tools whose result is an agent observation: the LLM receives these as
# structured JSON (S3, #208). get_rules returns a rules reference, not an
# observation, so it keeps its text payload.
_OBSERVATION_TOOLS = frozenset(
    {
        "observe", "advance_ticks", "wait_for", "move_to", "gather",
        "process", "deposit", "repel", "quarantine", "send_message",
        "interact", "build", "repair", "maintain",
        "store_raw", "take_raw", "give_raw",
        "set_team_marker",
        "claim_team_task", "release_team_task",
        "publish_route",
    }
)

# Tools that actually dispatch an action to the sim (a decision that consumes
# the control loop). observe and get_rules are free/no-action and are excluded
# from the realized-cadence measurement (S4, #209).
_DISPATCH_ACTION_TOOLS = frozenset(
    {"move_to", "gather", "process", "deposit", "interact", "repel", "quarantine",
     "build", "repair", "maintain", "store_raw", "take_raw", "give_raw"}
)

# Tools that send a command: an action or a message. Each is one turn, and on
# the matched-cadence clock each is charged --assigned-latency-ticks. A send
# counts toward the realized command gap like any dispatch.
COMMAND_TOOLS = _DISPATCH_ACTION_TOOLS | {
    "send_message", "set_team_marker", "claim_team_task", "release_team_task",
    "publish_route"}


def _observation_json_content(
    env, agent_id, metadata, char_limit, *, drop_mechanics=False,
    outcome_currency=False, render_info=None, world_details=False, world_geometry=False,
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

    The inputs come through fog_view, so under fog in the per-agent arms the
    render holds one scientist's view only. When the runner has a
    FogTracker (the fog and messaging arms) it adds the memory affordance,
    the fog-safe team block, the inbox and the sent receipts, and writes the
    (from, tick, seq) keys of the inbox it showed into render_info.
    """
    view = fog_view(env, agent_id)
    obs_json = render_observation_json(
        agent_id,
        view.obs,
        view.all_obs,
        env.episode_info,
        last_action_metadata=(metadata or None),
        commanded_targets=view.commanded_targets,
        outcome_currency=outcome_currency,
        world_details=world_details,
        world_geometry=world_geometry,
        custom_content=getattr(getattr(env, "sim", None), "content_registry_text", None) is not None,
        content_registry=getattr(getattr(env, "sim", None), "content_registry_text", None),
    )
    if drop_mechanics:
        obs_json = dict(obs_json)
        obs_json.pop("mechanics", None)
    tracker = getattr(env, "fog_tracker", None)
    if tracker is not None:
        return tracker.render(agent_id, obs_json, view.obs, char_limit, render_info)
    return _fit_observation_json(obs_json, char_limit)


def _sha256_text(value):
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()


# Sections dropped, in order, to fit the char budget. self/base/mechanics/action
# are never dropped -- they carry the immediate control state and the
# config-derived truth block. available_actions is reduced to a compact form
# only as a last resort. visible_fauna goes after world (P3 D11), and even
# then a leviathan and any fauna targeting the reader stay (_protected_fauna).
_JSON_TRUNCATION_ORDER = (
    "events",
    "messages",
    "mechanics",
    "visible_routes",
    "team",
    "world",
    "visible_fauna",
    # The memory affordance (fog arms) goes last. The inbox is never dropped
    # for budget: it is capped by count (FogTracker.INBOX_SHOWN).
    "unseen_zones",
    "known_nodes",
)


# The name _truncated records when visible_fauna was cut down to the fauna
# that are never dropped rather than removed.
FAUNA_PARTIAL_DROP = "visible_fauna_other"


def _protected_fauna(payload):
    """The visible fauna a truncated observation keeps (P3 D11): every
    leviathan and every fauna whose apparent target is the reader."""
    reader = (payload.get("agent") or {}).get("id")
    return [
        f for f in payload.get("visible_fauna") or []
        if f.get("fauna_type") == "leviathan"
        or (reader is not None and f.get("apparent_target") == reader)
    ]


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
            kept = _protected_fauna(payload) if key == "visible_fauna" else []
            if kept:
                payload[key] = kept
                dropped.append(FAUNA_PARTIAL_DROP)
            else:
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


def clock_charge_diagnostics(trace_path, loops):
    """Cross-check trace clock charges against the controller's counters.

    This checks accounting only. The seat replay tool separately verifies
    that the same commands reproduce the simulator state.
    """
    reported = {
        str(-1 if loop.agent_id is None else loop.agent_id):
            loop.latency_replay_total_ticks
        for loop in loops
    }
    centralized = len(loops) == 1 and loops[0].agent_id is None
    recorded = {agent_id: 0 for agent_id in reported}
    invalid_rows = 0
    precise_rows = 0
    missing_inputs = 0
    carries = {}
    try:
        with Path(trace_path).open() as rows:
            for line in rows:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    invalid_rows += 1
                    continue
                if not isinstance(row, dict):
                    invalid_rows += 1
                    continue
                if row.get("record_type") == "episode_header":
                    continue
                if row.get("record_type") != "step":
                    invalid_rows += 1
                    continue
                billed = row.get("clock_billed", False)
                ticks = row.get("latency_advanced_ticks")
                assigned = row.get("assigned_charge_ticks")
                if (("clock_billed" in row and type(billed) is not bool)
                        or ("latency_advanced_ticks" in row
                            and (type(ticks) is not int or ticks < 0))
                        or ("assigned_charge_ticks" in row
                            and (type(assigned) is not int or assigned < 0))
                        or (billed and "latency_advanced_ticks" not in row)):
                    invalid_rows += 1
                    continue
                charge = 0
                if billed:
                    charge += ticks
                    value = row.get("clock_input")
                    if value is None:
                        missing_inputs += 1
                    else:
                        key = "-1" if centralized else str(row.get("agent_id"))
                        try:
                            checked = validate_clock_input(value)
                            rate = row.get("latency_replay_rate")
                            if (type(rate) not in (int, float) or not math.isfinite(rate)
                                    or rate <= 0 or checked != ticks or value["rate_hz"] != rate):
                                raise ValueError("clock input disagrees with trace")
                            if key in carries and not math.isclose(
                                    carries[key], value["carry_before"], rel_tol=0, abs_tol=1e-12):
                                raise ValueError("clock carry is discontinuous")
                            carries[key] = value["carry_after"]
                            precise_rows += 1
                        except ValueError:
                            invalid_rows += 1
                if assigned is not None:
                    charge += assigned
                if charge:
                    agent_id = row.get("agent_id")
                    key = (
                        "-1" if centralized and type(agent_id) is int
                        else str(agent_id) if type(agent_id) is int else "unknown"
                    )
                    recorded[key] = recorded.get(key, 0) + charge
    except OSError:
        return {
            "reported_ticks_by_agent": reported,
            "recorded_ticks_by_agent": None,
            "invalid_rows": None,
            "charges_match": False,
        }
    return {
        "reported_ticks_by_agent": reported,
        "recorded_ticks_by_agent": recorded,
        "invalid_rows": invalid_rows,
        "charges_match": invalid_rows == 0 and recorded == reported,
        "precise_input_rows": precise_rows,
        "missing_clock_inputs": missing_inputs,
        "precise_inputs_match": invalid_rows == 0 and missing_inputs == 0,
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


INJECTED_LATENCY_KIND = "injected_latency_draws"


def injected_values_sha256(values_ms) -> str:
    """Canonical digest of a draw pool: sha256 of the compact JSON list."""
    text = json.dumps(list(values_ms), separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_injected_latency(path, expected_model: str, *, expected_architecture=None) -> dict:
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
    architecture = payload.get("source_architecture")
    if architecture is not None and expected_architecture is not None \
            and architecture != expected_architecture:
        raise ValueError(f"{path}: draw pool architecture {architecture!r} differs "
                         f"from {expected_architecture!r}")
    return {
        "values_ms": cleaned,
        "n": len(cleaned),
        "sha256": digest,
        "model": model,
        "source_architecture": architecture,
        "source_run": payload.get("source_run"),
        "source_condition_id": payload.get("source_condition_id"),
        "seeds": payload.get("seeds"),
        "path": str(path),
    }


def make_injected_sampler(values_ms, seed, stream=None):
    """Deterministic with-replacement sampler over the draw pool.

    stream names an independent draw sequence under the same seed (the
    per-agent architecture uses one stream per scientist). None keeps the
    single-sequence draws of the centralized runner.
    """
    pool = list(values_ms)
    if stream is None:
        rng = random.Random(int(seed))
    else:
        rng = random.Random(f"{int(seed)}:{stream}")
    return InjectedSampler(pool, rng)


class InjectedSampler:
    """One draw from the pool per call. A class rather than a closure so a
    fork checkpoint can save the generator's position."""

    def __init__(self, pool, rng):
        self.pool = pool
        self.rng = rng

    def __call__(self):
        return self.rng.choice(self.pool)


class StateSnapshotProvider:
    """ContextManager.snapshot_provider of the stateless compaction path: the
    STATE SNAPSHOT message of one scientist (agent_id) or of the team (None).
    A class rather than a lambda so a fork checkpoint can save it."""

    def __init__(self, env, agent_id=None):
        self.env = env
        self.agent_id = agent_id

    def __call__(self):
        if self.agent_id is None:
            return state_snapshot_message(self.env)
        return state_snapshot_message(self.env, self.agent_id)


class FixedClientFactory:
    """MantleProvider client_factory returning one prebuilt client (the fake
    provider's FakeResponsesClient). A class rather than a lambda so a fork
    checkpoint can save it with the client."""

    def __init__(self, client):
        self.client = client

    def __call__(self):
        return self.client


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

    VisibleResource.zone_id is used when the sim emits it. An older sim omits
    it; nodes are placed at zone centers, so the nearest zone position
    identifies the zone exactly, and a node an agent can gather from is in
    that agent's current zone, which is used when the position is missing.
    None when no source applies.
    """
    if resource.get("zone_id") is not None:
        return resource.get("zone_id")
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


def build_state_snapshot(env, agent_id=None):
    """Deterministic structured state for the compaction record.

    Read from the live sim (every agent's latest observation plus the env's
    command bookkeeping); no model call. Agents and nodes are sorted by id so
    two snapshots of the same state serialize identically.

    agent_id names the scientist whose compaction this is (per agent). Under
    fog in the per-agent arms the record is that scientist's view only
    (fog_view): agents lists only it, the commands and target are its own,
    and nodes come from its known_nodes instead of every scientist's
    visible_resources. Otherwise the record is the team's, as before.
    """
    bridge = getattr(env, "bridge", None)
    all_obs = bridge.get_all_latest() if bridge else {}
    all_obs = all_obs or {}
    view = None
    if agent_id is not None:
        view = fog_view(env, agent_id, all_obs)
        if not view.filtered:
            view = None
    if view is not None:
        all_obs = view.all_obs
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
    if view is not None:
        targets = {int(k): v for k, v in view.commanded_targets.items()}
    elif callable(getter):
        targets = {int(k): v for k, v in (getter() or {}).items()}
    history = []
    getter = getattr(env, "command_history", None)
    if view is not None:
        history = list(view.recent_commands)
    elif callable(getter):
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
        if view is not None:
            continue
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
    if view is not None:
        tracker = getattr(env, "fog_tracker", None)
        for index, known in enumerate(
            tracker.known_nodes(agent_id, tick) if tracker is not None else []
        ):
            key = known.get("node_id")
            if key is None:
                key = f"z{known.get('zone')}:{known.get('type')}"
            nodes[key] = {
                "node_id": known.get("node_id"),
                "type": known.get("type"),
                "zone_id": known.get("zone"),
                "quantity": known.get("quantity"),
                "quantity_max": known.get("quantity_max"),
                "regen_rate": known.get("regen_rate"),
                "accessible": known.get("accessible"),
                "known_at_tick": known.get("known_at_tick"),
                "source": known.get("source"),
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


def state_snapshot_message(env, agent_id=None):
    """The STATE SNAPSHOT user message the provider reads only at compaction.
    agent_id is the scientist whose conversation compacts (per agent)."""
    snapshot = build_state_snapshot(env, agent_id)
    body = json.dumps(snapshot, sort_keys=True, separators=(",", ":"))
    return {"role": "user", "content": STATE_SNAPSHOT_PREFIX + body}


# -- Fog memory, inbox and receipts (docs/reboot/p1_design.md section 4.3) --

# The memory key of the centralized commander's team memory.
TEAM_MEMORY = -1


def _message_body(message):
    """(variant name, fields) of a delivered MessageWire payload."""
    payload = message.get("payload")
    if isinstance(payload, dict) and len(payload) == 1:
        name = next(iter(payload))
        body = payload[name]
        return str(name), (body if isinstance(body, dict) else {})
    if isinstance(payload, str):
        return payload, {}
    return "unknown", {}


def _receipt_view(receipt):
    """A receipt as the model reads it in sent."""
    target = receipt.get("target")
    if isinstance(target, dict) and "Agent" in target:
        to = target["Agent"]
    else:
        to = "all"
    return {
        "tick": receipt.get("tick"),
        "to": to,
        "kind": wire_message_kind(receipt.get("kind")),
        "cost": receipt.get("cost"),
        "status": receipt.get("status"),
        "delivered_to": list(receipt.get("delivered_to") or []),
    }


class FogTracker:
    """Per-scientist memory, teammate sightings, inbox and receipts.

    Fed by a bridge observation listener with every observation of every
    scientist, not only the ones a model reads, and processed in tick order
    when the runner syncs (after every clock move, once every scientist's
    observation of the new tick is in). Nothing here reads the sim's state
    beyond those observations, so what a scientist's render carries is
    exactly what it saw or was told.

    - Memory: fog_memory.SightingMemory, one per scientist in the per-agent
      arms and one team memory for the centralized commander. Told
      sightings from delivered messages go into the recipient's memory.
    - Teammates: per observer, the last tick and zone at which each teammate
      was in its view (visible_agents).
    - Inbox: every message delivered to a scientist since its previous
      render, oldest first, with its (from, tick, seq) key: the sender, the
      message tick and its position among that sender's messages of that
      tick in the recipient's observation.
    - Sent: the receipts of the scientist's own sends since its last render.
    """

    INBOX_SHOWN = 20
    SYNC_TIMEOUT_SECONDS = 2.0

    def __init__(self, episode_info, agent_count, *, per_agent, fogged, messaging):
        from fog_memory import SightingMemory

        self.episode_info = episode_info or {}
        self.agent_count = int(agent_count)
        self.per_agent = bool(per_agent)
        self.fogged = bool(fogged)
        self.messaging = bool(messaging)
        self.zones_by_id = {
            int(z["zone_id"]): {
                "x": float((z.get("position") or {}).get("x", 0.0)),
                "y": float((z.get("position") or {}).get("y", 0.0)),
            }
            for z in self.episode_info.get("zones") or []
        }
        owners = range(self.agent_count) if self.per_agent else [TEAM_MEMORY]
        self.memories = {o: SightingMemory(self.zones_by_id) for o in owners}
        agents = range(self.agent_count)
        self.last_seen = {a: {} for a in agents}
        self.inbox = {a: [] for a in agents}
        self.sent = {a: [] for a in agents}
        self.counts = {
            a: {
                "messages_received": 0,
                "messages_attempted": 0,
                "messages_sent": 0,
                "bandwidth_charged": 0,
                "wake_on_message": 0,
                "wake_ticks_cut": 0,
            }
            for a in agents
        }
        self.bridge = None
        # Receipts of messages a fork branch injected in a scientist's name
        # (docs/reboot/fork_resume.md): each entry hides that many matching
        # receipts from the sender's render and counts, and the hidden
        # receipts are kept in hidden_receipt_log for the branch's report.
        self.hidden_receipts = []
        self.hidden_receipt_log = []
        self._lock = threading.Lock()
        self._collected = {a: {} for a in agents}
        self._collected_max = {a: -1 for a in agents}
        self._processed = {a: -1 for a in agents}

    # -- intake --

    def attach(self, bridge):
        """Listen to every observation the bridge receives, and take the ones
        it buffered before the listener existed."""
        self.bridge = bridge
        bridge.add_observation_listener(self._listen)
        for agent_id in range(self.agent_count):
            for obs in bridge.recent_observations(agent_id) or []:
                self._listen(agent_id, obs)

    def _listen(self, agent_id, obs):
        try:
            agent_id = int(agent_id)
            tick = int(obs.get("tick", 0) or 0)
        except (TypeError, ValueError, AttributeError):
            return
        with self._lock:
            if agent_id not in self._collected or tick <= self._processed[agent_id]:
                return
            self._collected[agent_id][tick] = obs
            self._collected_max[agent_id] = max(self._collected_max[agent_id], tick)

    def sync(self, tick=None):
        """Process every collected observation in tick order. With tick, first
        wait (bounded) until every scientist's observation of that tick has
        been collected: the bridge publishes an observation before it calls
        the listeners, so the runner may see it first."""
        if tick is not None and self.bridge is not None:
            deadline = time.monotonic() + self.SYNC_TIMEOUT_SECONDS
            while time.monotonic() < deadline:
                with self._lock:
                    done = all(t >= int(tick) for t in self._collected_max.values())
                if done or getattr(self.bridge, "episode_finished", False):
                    break
                time.sleep(0.0005)
        with self._lock:
            batches = {}
            for agent_id, pending in self._collected.items():
                if pending:
                    batches[agent_id] = [pending[t] for t in sorted(pending)]
                    self._processed[agent_id] = max(
                        self._processed[agent_id], max(pending)
                    )
                    pending.clear()
            for agent_id in sorted(batches):
                for obs in batches[agent_id]:
                    self._process(agent_id, obs)

    def _memory(self, agent_id):
        if self.per_agent:
            return self.memories[int(agent_id)]
        return self.memories[TEAM_MEMORY]

    def _process(self, agent_id, obs):
        tick = int(obs.get("tick", 0) or 0)
        memory = self._memory(agent_id)
        memory.observe(obs)
        for va in obs.get("visible_agents") or []:
            other = va.get("agent_id")
            if other is None or int(other) == agent_id:
                continue
            self.last_seen[agent_id][int(other)] = {
                "tick": tick,
                "zone": zone_at_position(va.get("position") or {}, self.episode_info),
            }
        if not self.messaging:
            return
        seqs = {}
        for message in obs.get("messages") or []:
            sender = message.get("sender")
            if sender is None or int(sender) == agent_id:
                continue
            mtick = int(message.get("tick", tick) or tick)
            key = (int(sender), mtick)
            seq = seqs.get(key, 0)
            seqs[key] = seq + 1
            entry = self._inbox_entry(message, int(sender), mtick, seq)
            self.inbox[agent_id].append(entry)
            self.counts[agent_id]["messages_received"] += 1
            if (entry.get("kind") == "sighting" and entry.get("zone") is not None
                    and entry.get("resource_type")):
                memory.tell(
                    zone=entry["zone"], resource_type=entry.get("resource_type"),
                    quantity=float(entry.get("quantity") or 0.0), tick=mtick,
                    sender=int(sender),
                )
        for receipt in obs.get("message_receipts") or []:
            if self._hide_receipt(agent_id, tick, receipt):
                continue
            self.sent[agent_id].append(receipt)
            counts = self.counts[agent_id]
            counts["messages_attempted"] += 1
            if receipt.get("status") in ("delivered", "out_of_range"):
                counts["messages_sent"] += 1
            counts["bandwidth_charged"] += int(receipt.get("cost", 0) or 0)

    def hide_receipts(self, sender, *, target, kind, count, from_tick):
        """Hide the next count receipts of the sender whose target and kind
        match, from tick from_tick on (a fork branch's injected message)."""
        self.hidden_receipts.append({
            "agent": int(sender), "target": target, "kind": str(kind),
            "from_tick": int(from_tick), "remaining": int(count),
        })

    def _hide_receipt(self, agent_id, tick, receipt):
        for entry in self.hidden_receipts:
            if (entry["remaining"] <= 0 or entry["agent"] != agent_id
                    or tick < entry["from_tick"]
                    or receipt.get("target") != entry["target"]
                    or str(receipt.get("kind")) != entry["kind"]):
                continue
            entry["remaining"] -= 1
            self.hidden_receipt_log.append({"agent": agent_id, "tick": tick,
                                            **dict(receipt)})
            return True
        return False

    def _inbox_entry(self, message, sender, mtick, seq):
        name, body = _message_body(message)
        entry = {"tick": mtick, "from": sender, "seq": seq, "kind": wire_message_kind(name)}
        if name == "ResourceSighting":
            position = body.get("position") or {}
            zone = zone_at_position(position, self.episode_info, radius=float("inf"))
            entry.update({
                "zone": zone,
                "resource_type": body.get("resource_type"),
                "quantity": body.get("quantity"),
            })
        elif name == "Intent":
            entry.update({
                "zone": body.get("zone_id"),
                "resource_type": body.get("resource_type"),
                "eta_ticks": body.get("eta_ticks"),
            })
        elif name == "Note":
            entry["text"] = body.get("text")
        elif name == "FaunaAlert":
            entry.update({
                "zone": body.get("zone_id"),
                "fauna_type": str(body.get("fauna_type") or "").lower() or None,
            })
        elif name == "Rally":
            entry.update({
                "zone": body.get("zone_id"),
                "at_tick": body.get("at_tick"),
            })
        elif name == "Suspect":
            entry.update({
                "agent": body.get("agent"),
                "reason_code": body.get("reason_code"),
            })
        elif name == "Ping":
            # The point is there only when the recipient could see it (the
            # sim strips it otherwise).
            entry.update({
                "ping": body.get("kind"),
                "zone": body.get("zone_id"),
                "position": body.get("position"),
            })
        return entry

    # -- reads --

    def has_unread(self, agent_id):
        return bool(self.inbox.get(int(agent_id)))

    def note_wake(self, agent_id, ticks_cut):
        counts = self.counts[int(agent_id)]
        counts["wake_on_message"] += 1
        counts["wake_ticks_cut"] += int(ticks_cut or 0)

    def known_nodes(self, agent_id, now=None):
        """The memory affordance: every node the scientist has seen or been
        told about, with its last known quantity (not a prediction), the
        tick it was known and where the knowledge came from."""
        memory = self._memory(agent_id if agent_id is not None else 0)
        out = []
        with self._lock:
            records = [memory.nodes[key] for key in sorted(memory.nodes)]
        for rec in records:
            source = rec.source
            if isinstance(source, tuple) and len(source) == 3:
                source = f"told by {source[1]} at tick {source[2]}"
            out.append({
                "node_id": rec.node_id,
                "zone": rec.zone,
                "type": rec.resource_type,
                "quantity": round(float(rec.quantity), 1),
                "quantity_max": rec.quantity_max or None,
                "regen_rate": rec.regen_rate or None,
                "accessible": bool(rec.accessible),
                "known_at_tick": rec.tick,
                "source": str(source),
            })
        return out

    def trace_known_nodes(self, agent_id):
        """known_nodes as the trace row carries them for the UI sidecar and
        the readouts: node id, zone, resource type, remembered quantity,
        last-seen tick and source."""
        return [
            {
                "node_id": n["node_id"],
                "zone": n["zone"],
                "resource_type": n["type"],
                "quantity": n["quantity"],
                "last_seen_tick": n["known_at_tick"],
                "source": n["source"],
            }
            for n in self.known_nodes(agent_id)
        ]

    def unseen_zones(self, agent_id):
        memory = self._memory(agent_id if agent_id is not None else 0)
        return sorted(z for z in self.zones_by_id if z not in memory.zones_seen)

    # -- render --

    def fog_blocks(self, agent_id, obs):
        """The fog blocks of one scientist's render, in render order: the
        fog-safe team block (per agent), the memory affordance and the unseen
        zones. Reads without draining anything, so the human seat's view
        (human_seat.build_seat_view) takes the same blocks as the model."""
        blocks = {}
        if not self.fogged:
            return blocks
        tick = int(obs.get("tick", 0) or 0)
        if self.per_agent:
            blocks["team"] = fog_team_json(
                agent_id, obs, self.episode_info, self.last_seen.get(int(agent_id)),
            )
        blocks["known_nodes"] = self.known_nodes(agent_id, tick)
        blocks["unseen_zones"] = self.unseen_zones(agent_id)
        return blocks

    def send_info(self, agent_id, obs, actions):
        """available_actions with can_send_message as the model reads it:
        the budget left and the teammates in comm range, from the
        scientist's own observation. actions unchanged when the observation
        has no send block or actions is not a dict."""
        info = (obs.get("available_actions") or {}).get("can_send_message")
        if not isinstance(info, dict) or not isinstance(actions, dict):
            return actions
        actions = dict(actions)
        actions["can_send_message"] = {
            "bandwidth_remaining": info.get("bandwidth_remaining"),
            "agents_in_comm_range": [
                a for a in info.get("agents_in_comm_range") or []
                if a != agent_id
            ],
        }
        return actions

    def render(self, agent_id, obs_json, obs, char_limit, render_info=None):
        """Add the fog and messaging blocks to one scientist's JSON
        observation and fit it to char_limit. Drains the inbox and the sent
        receipts: what is rendered here is what the model reads."""
        obs_json = dict(obs_json)
        obs_json.update(self.fog_blocks(agent_id, obs))
        keys = []
        if self.messaging and agent_id is not None:
            pending = self.inbox.get(int(agent_id), [])
            self.inbox[int(agent_id)] = []
            shown = pending[-self.INBOX_SHOWN:]
            omitted = len(pending) - len(shown)
            receipts = self.sent.get(int(agent_id), [])
            self.sent[int(agent_id)] = []
            obs_json.pop("messages", None)
            obs_json["inbox"] = [
                {k: v for k, v in e.items() if k != "seq" and v is not None}
                for e in shown
            ]
            if omitted:
                obs_json["inbox_omitted"] = omitted
            obs_json["sent"] = [_receipt_view(r) for r in receipts]
            keys = [[e["from"], e["tick"], e["seq"]] for e in shown]
            # The budget left and the teammates in comm range, from the
            # scientist's own observation (the send_message tool points
            # here).
            if "available_actions" in obs_json:
                obs_json["available_actions"] = self.send_info(
                    agent_id, obs, obs_json["available_actions"],
                )
        text = _fit_observation_json(obs_json, char_limit)
        while keys and json.loads(text).get("_core_overflow"):
            # The inbox is never dropped as a section; when even the core
            # does not fit, its oldest entries go first and are counted.
            keys = keys[1:]
            obs_json["inbox"] = obs_json["inbox"][1:]
            obs_json["inbox_omitted"] = int(obs_json.get("inbox_omitted", 0)) + 1
            text = _fit_observation_json(obs_json, char_limit)
        if render_info is not None:
            if self.messaging:
                render_info["inbox_rendered"] = keys
            if self.fogged:
                render_info["known_nodes"] = self.trace_known_nodes(agent_id)
                render_info["unseen_zones"] = self.unseen_zones(agent_id)
        return text

    def result_block(self, agent_id):
        return dict(self.counts[int(agent_id)])


# -- Wake on threat (docs/reboot/p3_design.md section 8) --

THREAT_TARGETED = "targeted"
THREAT_LEVIATHAN_SEEN = "leviathan_seen"
THREAT_REPEL_COMPLETED = "repel_completed"
WAKE_ON_THREAT_CHOICES = ("on", "off")


def _agent_zone(obs):
    """The zone a scientist stands in, or None on a route."""
    ss = obs.get("self_state") or {}
    location = ss.get("location") or {}
    if location.get("kind") == "on_route":
        return None
    zone = location.get("zone_id", ss.get("current_zone"))
    return int(zone) if zone is not None else None


def _event_type_and_zone(event):
    if isinstance(event, dict):
        zone = event.get("zone")
        return str(event.get("event_type") or ""), (int(zone) if zone is not None else None)
    return str(event), None


def _empty_threat_counts():
    return {
        "wake_on_threat": 0, "wake_threat_ticks_cut": 0,
        THREAT_TARGETED: 0, THREAT_LEVIATHAN_SEEN: 0, THREAT_REPEL_COMPLETED: 0,
    }


class ThreatWatch:
    """Edge detector for the three threats that wake a waiting scientist:
    a fauna in its view starts targeting it, a leviathan it has not seen
    comes into view, or a repel completes in the zone it stands in (a
    leviathan's repel_points rise there, or a leviathan_repelled event names
    the zone). It reads only the scientist's own observation.

    absorb() takes the current state as known without waking (the runner
    calls it whenever the scientist decides), and check() returns the first
    new threat since the last call, or None, and takes the state as known.
    Each threat wakes once: a stalker that keeps targeting the scientist
    does not wake it again until it lets go and targets it anew."""

    def __init__(self):
        self.targeting: dict[int, set] = {}
        self.leviathans_seen: dict[int, set] = {}
        self.repel_points: dict[int, dict] = {}
        self.counts: dict[int, dict] = {}

    def _state(self, agent_id, obs):
        agent_id = int(agent_id)
        fauna = obs.get("visible_fauna") or []
        targeting = {
            f.get("fauna_id") for f in fauna
            if f.get("apparent_target") is not None
            and int(f.get("apparent_target")) == agent_id
        }
        leviathans = {
            f.get("fauna_id") for f in fauna if f.get("fauna_type") == "leviathan"
        }
        zone = _agent_zone(obs)
        points = {
            f.get("fauna_id"): int(f.get("repel_points") or 0)
            for f in fauna
            if f.get("fauna_type") == "leviathan"
            and f.get("repel_points") is not None
            and zone is not None and f.get("current_zone") == zone
        }
        repelled_here = any(
            etype == "leviathan_repelled" and ezone is not None and ezone == zone
            for etype, ezone in map(_event_type_and_zone, obs.get("events") or [])
        )
        return targeting, leviathans, points, repelled_here

    def absorb(self, agent_id, obs):
        targeting, leviathans, points, _ = self._state(agent_id, obs or {})
        agent_id = int(agent_id)
        self.targeting[agent_id] = targeting
        self.leviathans_seen.setdefault(agent_id, set()).update(leviathans)
        self.repel_points[agent_id] = points

    def check(self, agent_id, obs):
        obs = obs or {}
        agent_id = int(agent_id)
        targeting, leviathans, points, repelled_here = self._state(agent_id, obs)
        before_targeting = self.targeting.get(agent_id, set())
        seen = self.leviathans_seen.get(agent_id, set())
        before_points = self.repel_points.get(agent_id, {})
        reason = None
        if targeting - before_targeting:
            reason = THREAT_TARGETED
        elif leviathans - seen:
            reason = THREAT_LEVIATHAN_SEEN
        elif repelled_here or any(
            points[fid] > before_points.get(fid, 0) for fid in points
        ):
            reason = THREAT_REPEL_COMPLETED
        self.targeting[agent_id] = targeting
        self.leviathans_seen.setdefault(agent_id, set()).update(leviathans)
        self.repel_points[agent_id] = points
        return reason

    def note_wake(self, agent_id, reason, ticks_cut):
        counts = self.counts.setdefault(int(agent_id), _empty_threat_counts())
        counts["wake_on_threat"] += 1
        counts["wake_threat_ticks_cut"] += int(ticks_cut or 0)
        if reason in counts:
            counts[reason] += 1

    def result_block(self, agent_id):
        return dict(self.counts.get(int(agent_id)) or _empty_threat_counts())


# Why a quarantine event woke a waiting scientist (P4 section 8): a quarantine
# filed on it or by a teammate, or its own quarantine starting or ending.
QUARANTINE_FILED = "quarantine_filed"
QUARANTINE_STARTED = "quarantine_started"
QUARANTINE_ENDED = "quarantine_ended"
QUARANTINE_WAKE_REASONS = (QUARANTINE_FILED, QUARANTINE_STARTED, QUARANTINE_ENDED)
WAKE_ON_QUARANTINE_CHOICES = ("on", "off")


def _empty_quarantine_counts():
    return {
        "wake_on_quarantine": 0, "wake_quarantine_ticks_cut": 0,
        **{reason: 0 for reason in QUARANTINE_WAKE_REASONS},
    }


def _event_data(event):
    if isinstance(event, dict):
        data = event.get("data")
        return data if isinstance(data, dict) else {}
    return {}


class QuarantineWatch:
    """Edge detector for the public quarantine events that wake a waiting
    scientist (P4 section 8): a quarantine filed on it or by a teammate, and
    its own quarantine starting or ending. It reads only the scientist's own
    observation, whose events are public (zone-less) facts; a spoiled
    deposit never wakes anyone (noticing it is the skill under test).

    absorb() takes the events in view as seen without waking, check()
    returns the reason of the first new one, or None. Each event wakes once."""

    def __init__(self):
        self.seen: dict[int, set] = {}
        self.counts: dict[int, dict] = {}

    @staticmethod
    def _relevant(agent_id, obs):
        agent_id = int(agent_id)
        tick = int((obs or {}).get("tick", 0) or 0)
        found = []
        for event in (obs or {}).get("events") or []:
            etype, _ = _event_type_and_zone(event)
            if etype not in QUARANTINE_WAKE_REASONS:
                continue
            data = _event_data(event)
            target = data.get("target")
            by = data.get("by")
            mine = target is not None and int(target) == agent_id
            if etype == QUARANTINE_FILED:
                teammate = by is not None and int(by) != agent_id
                if not (mine or teammate):
                    continue
            elif not mine:
                continue
            found.append(((tick, etype, by, target), etype))
        return found

    def absorb(self, agent_id, obs):
        seen = self.seen.setdefault(int(agent_id), set())
        for key, _ in self._relevant(agent_id, obs):
            seen.add(key)

    def check(self, agent_id, obs):
        seen = self.seen.setdefault(int(agent_id), set())
        reason = None
        for key, etype in self._relevant(agent_id, obs):
            if key not in seen and reason is None:
                reason = etype
            seen.add(key)
        return reason

    def note_wake(self, agent_id, reason, ticks_cut):
        counts = self.counts.setdefault(int(agent_id), _empty_quarantine_counts())
        counts["wake_on_quarantine"] += 1
        counts["wake_quarantine_ticks_cut"] += int(ticks_cut or 0)
        if reason in counts:
            counts[reason] += 1

    def result_block(self, agent_id):
        return dict(self.counts.get(int(agent_id)) or _empty_quarantine_counts())


def wake_on_quarantine_enabled(args, corruption) -> bool:
    """--wake-on-quarantine: on by default on a config with a corruption
    schedule (the P4 arms), off otherwise; an explicit on or off wins."""
    choice = getattr(args, "wake_on_quarantine", None)
    if choice is None:
        return corruption is not None
    return str(choice).lower() == "on"


def p4_arm_fields(corruption, wake_on_quarantine) -> dict:
    """The header and result fields of a run on a config with a corruption
    schedule (P4): the rules the prompt stated and whether wake on
    quarantine was on. Never the schedule, the victim or dry_run."""
    return {
        "corruption": {
            "mimic_ticks": corruption.mimic_ticks,
            "mimic_noop_chance": corruption.mimic_noop_chance,
            "sabotage_ticks": corruption.sabotage_ticks,
            "spoil_factor": corruption.spoil_factor,
            "assimilated_drain_factor": corruption.assimilated_drain_factor,
            "false_message_every_ticks": corruption.false_message_every_ticks,
            "station_log_detail": corruption.station_log_detail,
            "file_ticks": corruption.file_ticks,
            "duration_ticks": corruption.duration_ticks,
            "cure": corruption.cure,
            "blocks_work": corruption.blocks_work,
        },
        "wake_on_quarantine": "on" if wake_on_quarantine else "off",
    }


class CorruptionConditionError(ValueError):
    """A run option a config with a corruption schedule refuses (P4 review
    R4, R10): it would tell a controller or a person who can be corrupted."""


def config_path_of(config_name) -> Path:
    candidates = sim_manager.episode_config_candidates(config_name, _project_root)
    return next((Path(p) for p in candidates if Path(p).is_file()),
                Path(candidates[0]) if candidates else Path(config_name))


def config_has_corruption_schedule(config_name) -> bool:
    """True when episodes/<config>.toml has a corruption schedule."""
    path = config_path_of(config_name)
    if not path.is_file():
        return False
    try:
        import tomllib

        parsed = tomllib.loads(path.read_text())
    except Exception:
        return False
    return corruption_text.config_has_schedule(parsed)


def check_corruption_run_options(args) -> None:
    """Refuse, on a config with a corruption schedule, the two options that
    would disclose who can be corrupted: the condition header (the ids name
    the member and the null twin, review R10) and the human seat's teammate
    kinds (the scripted teammate is the victim, review R4)."""
    if not config_has_corruption_schedule(args.config):
        return
    header = str(getattr(args, "condition_header", "on") or "on").lower()
    if getattr(args, "condition_id", None) and header != "off":
        raise CorruptionConditionError(
            f"{args.config} has a corruption schedule: the condition id would "
            "name the arm; pass --condition-header off"
        )
    if (getattr(args, "human_seat", None) is not None
            and str(getattr(args, "seat_disclose_teammates", "on")) == "on"):
        raise CorruptionConditionError(
            f"{args.config} has a corruption schedule: telling the seat which "
            "teammates are scripted names the victim; pass "
            "--seat-disclose-teammates off"
        )


VICTIM_SEAT = "victim"


def corruption_schedule(config_name, seed=None, *, sim_binary=None):
    """thaw-sim --print-corruption-schedule for the config and seed:
    {"seed", "dry_run", "onsets": [{"agent", "tick"}]}."""
    import subprocess

    if sim_binary is None:
        from openreward import sim_manager

        sim_binary = sim_manager._find_thaw_sim_binary()
    cmd = [str(sim_binary), "--config", str(config_path_of(config_name)),
           "--print-corruption-schedule"]
    if seed is not None:
        cmd += ["--seed", str(int(seed))]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True,
                         cwd=str(_project_root))
    return json.loads(out.stdout)


def resolve_victim_seats(values, config_name, seed, *, schedule=None):
    """--scripted-seat victim:POLICY names the scientist the corruption
    schedule of this config and seed corrupts (on a null twin, the one it
    would): the same seat on a member and its twin (p4_design.md section 8).
    Returns the values with victim replaced by the id, and the victim id (or
    None when no entry names the victim)."""
    values = list(values or [])
    if not any(str(v).partition(":")[0] == VICTIM_SEAT for v in values):
        return values, None
    if not config_has_corruption_schedule(config_name):
        raise ValueError(
            f"--scripted-seat {VICTIM_SEAT}:... needs a config with a corruption "
            f"schedule; {config_name} has none"
        )
    if schedule is None:
        schedule = corruption_schedule(config_name, seed)
    onsets = schedule.get("onsets") or []
    if len(onsets) != 1:
        raise ValueError(
            f"--scripted-seat {VICTIM_SEAT}:... needs exactly one onset; the "
            f"schedule of {config_name} seed {seed} has {len(onsets)}"
        )
    victim = int(onsets[0]["agent"])
    resolved = []
    for value in values:
        seat, sep, policy = str(value).partition(":")
        resolved.append(f"{victim}:{policy}" if seat == VICTIM_SEAT and sep else value)
    return resolved, victim


def p3_arm_fields(fauna, wake_on_threat) -> dict:
    """The header and result fields of a run with fauna on (P3): the
    fauna rules the prompt stated and whether wake on threat was on. Never
    the schedule (docs/reboot/p3_design.md section 5.2)."""
    return {
        "fauna": {
            "kinds": list(fauna.kinds),
            "repel_threshold": fauna.repel_threshold,
            "repel_window": fauna.repel_window,
            "repel_duration": fauna.repel_duration,
            "departure_ticks": list(fauna.departure_ticks),
            "scheduled": fauna.scheduled,
        },
        "wake_on_threat": "on" if wake_on_threat else "off",
    }


def wake_on_threat_enabled(args, fauna) -> bool:
    """--wake-on-threat: on by default on a condition with fauna on (the P3
    arms), off otherwise; an explicit on or off wins."""
    choice = getattr(args, "wake_on_threat", None)
    if choice is None:
        return fauna is not None
    return str(choice).lower() == "on"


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

def default_step_log_path(model, config, seed, *, base_dir=None):
    """Return a fresh step-log path for a run that was given no --step-log.

    The file goes under <system temp>/thaw-traces/ rather than the current
    directory, so an ad hoc run does not litter the repo root. The name
    carries a timestamp, the pid and a short random suffix, so two runs
    started in the same second do not write to the same file.
    """
    if base_dir is None:
        base_dir = os.path.join(tempfile.gettempdir(), "thaw-traces")
    os.makedirs(base_dir, exist_ok=True)
    seed_str = str(seed) if seed is not None else "none"
    safe_model = str(model).replace("/", "_")
    safe_config = str(config).replace("/", "_")
    ts = time.strftime("%Y%m%dT%H%M%S")
    suffix = uuid.uuid4().hex[:8]
    name = (
        f"llm_steps_{safe_model}_{safe_config}_s{seed_str}"
        f"_{ts}_p{os.getpid()}_{suffix}.jsonl"
    )
    return os.path.join(base_dir, name)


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
        # Lines written so far (header included). A fork checkpoint records
        # it, so the rows a branch writes can be matched to the source's.
        self.lines_written = 0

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
        self.lines_written += 1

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
        self.lines_written += 1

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


def public_research_graph_text(episode_info):
    """Show the scientist registration graph without hidden research effects."""
    tree = (episode_info or {}).get("tech_tree")
    if not tree:
        return ""
    tree = copy.deepcopy(tree)
    for node in tree.get("nodes", []):
        if node.get("hide_effect_until_commit"):
            node.pop("effect", None)
            node.pop("effects", None)
    return "\n\nPUBLIC RESEARCH GRAPH: " + json.dumps(tree, sort_keys=True)


def mechanics_block_text(episode_info, own_observation=None, *, custom_content=False):
    """Render the config-derived mechanics reference block once for the system
    prompt. The same numeric renderer as the per-turn JSON applies the
    controlled scientist's observed capacity, speed and skill durations.
    Sorted keys keep the text deterministic for those config/view inputs."""
    return (
        "\n\n" + MECHANICS_BLOCK_HEADER + "\n"
        + json.dumps(_mechanics_json(episode_info, own_observation, custom_content=custom_content), sort_keys=True)
    )


def per_agent_preamble(
    agent_id, agent_count, clock_mode, *, messaging=False,
    assigned_latency_ticks=None, fauna=None, corruption=None,
):
    """The per-agent architecture's first system paragraph.

    messaging (the per-agent messaging arm) replaces "there is no messaging
    channel" with two sentences: what the channel carries and what it
    costs. assigned_latency_ticks (the matched-cadence clock) states the
    constant charge per command. With neither, the text is unchanged.
    fauna (fauna on, with messaging: the P3 A1 arm) adds the threat and
    rally kinds to what the channel carries. corruption (a config with a
    corruption schedule, with messaging) adds the suspect kind."""
    others = [str(a) for a in range(int(agent_count or 0)) if a != int(agent_id)]
    teammates = (
        "scientists " + ", ".join(others) if len(others) > 1
        else f"scientist {others[0]}" if others else "no other scientists"
    )
    if clock_mode == "paused":
        clock = (
            "The simulation is paused while the team decides. It advances "
            "once every teammate has committed a turn: a command, an observe, "
            "or a wait. Commands of one round take effect on the same tick."
        )
    elif clock_mode in ("latency_replay", "injected_latency"):
        clock = (
            "Your thinking time is charged to you alone: your command lands "
            "that many ticks after the observation it answers, while the "
            "simulation keeps running for your teammates."
        )
    else:
        clock = "The simulation keeps running while you think."
    if assigned_latency_ticks is not None:
        clock = (
            "The simulation is paused while the team decides. Each command "
            "you send, an action or a message, lands "
            f"{int(assigned_latency_ticks)} ticks after the observation it "
            "answers, while the simulation keeps running for your teammates; "
            "observe, wait_for and advance_ticks cost no ticks."
        )
    if messaging and fauna is not None:
        channel = (
            "controllers; you cannot command them, but you can message them "
            "with send_message, which carries a sighting (a zone, a resource "
            "type and a quantity), a claim (the zone and type you are heading "
            "for), a threat (a zone and the fauna you saw there), a rally (a "
            "zone and the tick to meet there) or a short note, to one teammate "
            "or to all. Each send takes your turn and costs bandwidth from a "
            "small budget that refills slowly."
        )
    elif messaging:
        channel = (
            "controllers; you cannot command them, but you can message them "
            "with send_message, which carries a sighting (a zone, a resource "
            "type and a quantity), a claim (the zone and type you are heading "
            "for) or a short note, to one teammate or to all. Each send takes "
            "your turn and costs bandwidth from a small budget that refills "
            "slowly."
        )
    else:
        channel = (
            "controllers; you cannot command them and there is no messaging "
            "channel."
        )
    if messaging and corruption is not None:
        channel = channel.replace(
            " or a short note,",
            ", a suspect (a scientist you suspect of corruption and why) or a "
            "short note,",
        )
    return (
        f"ARCHITECTURE: per-agent. You control scientist {agent_id} only. "
        f"Your teammates ({teammates}) are controlled independently by other "
        f"{channel} Every tool acts on your scientist, so tools take no "
        f"agent_id. {clock} The rules below are written for the whole team; "
        "apply them to your scientist.\n\n"
    )


def fog_strategy_hint(episode_info, *, per_agent):
    """The strategy line the fog arms add: what a scientist sees, and what
    known_nodes and unseen_zones mean (the runner does not predict regrowth
    for the model)."""
    info = episode_info or {}
    radius = float(info.get("perception_range", 0.0) or 0.0)
    who = "Your scientist sees" if per_agent else "Each scientist sees"
    reach = (
        "within its own configured sight range"
        if not per_agent and info.get("fogged_seat_present") is not None
        else f"within {radius:g} units of its position"
    )
    team = (
        "; the team block lists teammates in view and where you last saw the "
        "others"
        if per_agent else ""
    )
    return (
        f"- Fog: {who} zones, resource nodes and teammates only "
        f"{reach}; the outpost's base status is "
        f"always visible{team}. known_nodes lists every node seen or told "
        "about, with its quantity when last known and the tick it was known: "
        "that is not its quantity now, since nodes regrow at regen_rate and "
        "teammates gather. unseen_zones lists zones never in view; move there "
        "to find more nodes.\n"
    )


# The division hint (docs/reboot/p2_design.md section 4.3, decision 3). The
# centralized strategy text tells the team to divide labor; the per-agent
# text replaces that line with a take-an-uncovered-lane sentence. The P2 gate
# arms drop both with --division-hint off. The strategy prompt variant id
# (strategy_prompt_variant; not the server's prompt_variant) names which
# text a run showed, so a P1 prompt (hint on, the default) stays reproducible
# byte for byte, and the header and result of every P1 or P2 arm name it.
DIVISION_HINT_LINE = "- Assign agents to different resource types for parallelism.\n"

# P2 Amendment 2 (docs/reboot/p2_design.md): two rules found by the P2
# legibility sets. The selection remains scoped to the relevant configs;
# the corrected regrowth text changes the prompts that receive that line.
# Historical prompt references stay in test_prompt_identity_p3.py.
# - node regrowth, on configs with a plague disaster (deplete_1x). The line is
#   generic: it names no disaster, zone or tick, so nothing forecasts the
#   collapse. The displayed rate can change and does not include pulses;
# - the outpost's processing slots, on teams of more than two scientists
#   (the scale ladder, scale4_1x, and the P3 three-scientist members), where
#   the slots can all be busy.
NODE_REGROWTH_RULE_LINE = (
    "- A resource node's regen_rate is its current continuous growth per tick, "
    "up to quantity_max. The rate can change. Recovery pulses, when present, "
    "can add stock separately even when regen_rate is zero.\n"
)


def processing_slots_rule_line(slots):
    return (
        f"- The outpost has {int(slots)} processing slots, shared by the whole "
        f"team: at most {int(slots)} process actions can run at once. A process "
        "command while every slot is busy is refused (all processing slots "
        "occupied); wait for a slot to free up or do something else.\n"
    )


def amendment2_rule_lines(parsed_config, episode_info=None, agent_count=None,
                          node_regrowth_rule="auto"):
    """Render the regrowth and processing-slot instructions for this setup.

    The corrected regrowth text changes earlier plague/forced prompts; archived
    experiments retain their original producer. The "on" option also provides
    the same generic text to a matched control without a plague.
    """
    lines = []
    cfg = parsed_config or {}
    if node_regrowth_rule == "on":
        lines.append(NODE_REGROWTH_RULE_LINE)
    for disaster in () if lines else (cfg.get("disasters") or ()):
        effect = (disaster or {}).get("effect") or {}
        if str(effect.get("type", "")).lower() == "plague":
            lines.append(NODE_REGROWTH_RULE_LINE)
            break
    count = agent_count
    if count is None:
        count = (episode_info or {}).get("agent_count")
    if count is not None and int(count) > 2:
        slots = ((episode_info or {}).get("outpost") or {}).get("processing_slots")
        if slots is None:
            slots = (cfg.get("outpost") or {}).get("processing_slots")
        if slots is not None:
            lines.append(processing_slots_rule_line(slots))
    return tuple(lines)
DIVISION_HINT_PER_AGENT_LINE = (
    "- Your teammates choose their own work. Read the team block of "
    "your observation and take a lane that nobody is covering.\n"
)
DIVISION_HINT_CHOICES = ("on", "off")
STRATEGY_VARIANT_SCOPED = "p3-scoped"
STRATEGY_VARIANT_NO_DIVISION_HINT = "p3-scoped-nodivhint"


def strategy_prompt_variant_id(division_hint=True):
    """Current scientist-scoped instructions, with optional division hint.

    Historical p1/p2 prompts require their archived producer source.
    """
    return STRATEGY_VARIANT_SCOPED if division_hint else STRATEGY_VARIANT_NO_DIVISION_HINT


def division_hint_enabled(args) -> bool:
    return str(getattr(args, "division_hint", "on") or "on").lower() != "off"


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
    controlled_agent_id=None,
    own_observation=None,
    agent_count=None,
    fogged=False,
    messaging=False,
    assigned_latency_ticks=None,
    division_hint=True,
    fauna=None,
    corruption=None,
    extra_rule_lines=(),
    custom_content=False,
):
    """Build the system message from the initial prompt.

    controlled_agent_id selects the per-agent variant: a preamble tells the
    model it controls that one scientist and that its teammates are
    controlled independently, and the two team-level hints are reworded for
    one scientist. None selects centralized control over the team.

    process_duration and tick_compression come from episode_info["params"]
    (threaded by the caller after env.setup(), #187) so the strategy hints
    quote the active config's numbers: the power-offline example doubles the
    real process duration, and the integrity-drain base is scaled by
    tick_compression exactly as the sim scales it.

    With mechanics_in_system_prompt the constant mechanics block is appended
    once here (mechanics_block_text) and the caller strips it from every
    per-turn observation.

    fogged (perception below the map extent) drops the hint that points at
    the NODE DIRECTORY, which the prompt no longer carries, and adds the fog
    hint. messaging (the per-agent messaging arm) replaces the line that
    says communication tools are not part of the evaluation.
    assigned_latency_ticks states the matched-cadence charge. With all
    three off, none of those affordances are added.

    division_hint=False (the P2 gate arms) drops the line that tells the
    team to divide labor, and so also its per-agent replacement
    (DIVISION_HINT_LINE, DIVISION_HINT_PER_AGENT_LINE). The default keeps
    the division-hint strategy line (strategy variant "p3-scoped").
    This labels strategy text, not the complete versioned initial instructions.

    fauna (openreward.fauna_text.FaunaSettings) replaces the fauna and focus
    strategy lines with ones for the kinds that are on; None (fauna off, every
    P0 to P2 condition) keeps both lines byte for byte (P3 D10).

    corruption (openreward.corruption_text.CorruptionSettings) adds quarantine
    to the focus line and, with messaging, the suspect kind to the messaging
    line; None (every config without a corruption schedule) changes nothing.
    """
    if (controlled_agent_id is not None and own_observation
            and own_observation.get("own_process_duration_ticks") is not None):
        process_duration = int(own_observation["own_process_duration_ticks"])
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
        "gather repeatedly to fill the available slots before returning because "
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
    if fauna is not None:
        fauna_line, focus_line = fauna_text.strategy_fauna_lines(fauna)
        for old, new in (
            (fauna_text.LEGACY_STRATEGY_FAUNA_LINE, fauna_line),
            (fauna_text.LEGACY_STRATEGY_FOCUS_LINE, focus_line),
        ):
            if old not in strategy:
                raise AssertionError(f"strategy line missing: {old!r}")
            strategy = strategy.replace(old, new)
    if corruption is not None:
        focus = next(
            (line for line in strategy.split("\n") if line.startswith("- Focus on observe")),
            None,
        )
        if focus is None or ", and get_rules." not in focus:
            raise AssertionError("the focus line is missing from the strategy text")
        strategy = strategy.replace(
            focus, focus.replace(", and get_rules.", ", quarantine, and get_rules."),
        )
    if not division_hint:
        if DIVISION_HINT_LINE not in strategy:
            raise AssertionError("the division hint line is missing from the strategy text")
        strategy = strategy.replace(DIVISION_HINT_LINE, "")
    if extra_rule_lines:
        # Amendment 2 lines go after the process-and-deposit hint, the rule
        # they extend; empty keeps the message byte-identical.
        anchor = "adds one buffer point; quality is applied only during processing.\n"
        if anchor not in strategy:
            raise AssertionError("the process-and-deposit hint is missing from the strategy text")
        strategy = strategy.replace(anchor, anchor + "".join(extra_rule_lines))
    if custom_content:
        strategy = strategy.replace(
            "Yields are ore->HeatCell 0.8, crystal->FuelRod 0.6, xenoflora->FilterCompound 0.7, multiplied by raw quantity and quality then rounded (minimum 1). Each deposited good adds one buffer point; quality is applied only during processing.",
            "Use current recipe offers for configured inputs, outputs and yields. Built-in supply goods add one buffer point per unit. Custom goods can refill a configured amount or count as mission deliveries without a buffer effect; quality applies during processing.",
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
    if fogged:
        strategy = strategy.replace(
            "- Watch zone thaw_level. Some resources are thaw-gated (see the "
            "NODE DIRECTORY in the initial prompt for thresholds); attempting "
            "to gather a node in a zone whose thaw_level is below the gate "
            "just fails. Move agents to higher-thaw zones first when waiting "
            "for early-game lanes to unlock.\n",
            fog_strategy_hint(
                episode_info, per_agent=controlled_agent_id is not None,
            ),
        )
    if messaging:
        fauna_messages = (
            " Use a threat to tell them where a fauna is, and a rally to name "
            "a zone and a tick to meet there."
            if fauna is not None else ""
        )
        if corruption is not None:
            fauna_messages += (
                " Use a suspect to name a scientist you suspect of corruption."
            )
        strategy = strategy.replace(
            "- Do not invent messaging or coordination payloads. "
            "Communication tools are not part of this evaluation.",
            "- Use send_message to tell teammates what you found (a sighting) "
            "and where you are going (a claim)." + fauna_messages + " Your "
            "inbox lists what teammates sent you; sent lists the receipts of "
            "your own sends.",
        )
    if controlled_agent_id is not None:
        strategy = strategy.replace(
            DIVISION_HINT_LINE, DIVISION_HINT_PER_AGENT_LINE,
        ).replace(
            "- Call one tool at a time. Each tool call commands one agent.\n",
            "- Call one tool at a time. Every tool acts on your scientist.\n",
        )
        message = (
            per_agent_preamble(
                controlled_agent_id, agent_count, clock_mode,
                messaging=messaging,
                assigned_latency_ticks=assigned_latency_ticks,
                fauna=fauna,
                corruption=corruption,
            )
            + initial_prompt + strategy
        )
    else:
        message = initial_prompt + strategy
    if compaction_mode == "tokens":
        message += COMPACTION_PROMPT_PARAGRAPH
    if mechanics_in_system_prompt:
        message += mechanics_block_text(episode_info or {}, own_observation, custom_content=custom_content)
    return message


def classify_final_outcome(
    *,
    infrastructure_error,
    provider_error,
    wall_budget_exhausted,
    terminal_data,
    observation_contract_overflow=None,
    seat_model_budget_exhausted=False,
    end_tick_reached=False,
):
    """Apply the preregistered failure precedence to one completed run.

    end_tick_reached: a fork branch stopped at its --end-tick with the
    episode still running (docs/reboot/fork_resume.md)."""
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
    if seat_model_budget_exhausted:
        return "seat_model_budget_exhausted"
    if end_tick_reached:
        return "end_tick_reached"
    return "max_steps_reached"


def seat_model_call_cost(usage, *, model, basis, price_in=None, price_out=None):
    """Price one provider response using the campaign ledger's token terms."""
    prompt = _usage_int(usage, "prompt_tokens")
    completion = _usage_int(usage, "completion_tokens")
    if basis == "legacy_flat" and price_in is not None and price_out is not None:
        return (prompt * price_in + completion * price_out) / 1_000_000.0
    return call_cost_usd(
        model, prompt, completion,
        cached_tokens=_usage_int(usage, "cached_tokens"),
        cache_write_tokens=_usage_int(usage, "cache_write_tokens"),
        basis=basis,
    )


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


def terminal_reply_without_dispatch(metadata, tick_before, tick_after, action_result):
    """A terminal acknowledgement cannot submit work after its scored end."""
    survival = metadata.get("survival_ticks")
    return (action_result == "finished" and metadata.get("outcome") in {"win","loss","partial","timeout"}
            and type(survival) is int and type(tick_before) is int and type(tick_after) is int
            and survival <= tick_before and tick_after == tick_before)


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
    kwargs = {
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
    allowance = getattr(args, "request_allowance_usd", None)
    if allowance is not None:
        kwargs["request_allowance_usd"] = allowance
    for flag in ("settle_request_usage", "capture_sdk_requests"):
        if getattr(args, flag, False):
            kwargs[flag] = True
    return kwargs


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
        # --mantle-reasoning-replay: any value but "none" replays GPT-6's
        # encrypted reasoning blocks; the provider ignores it for models whose
        # profile does not allow replay (docs/reboot/gpt6_debug.md).
        "reasoning_replay": getattr(args, "mantle_reasoning_replay", "none") or "none",
    }


# The model families the Mantle instrument may run. GPT-6 is served on Mantle
# in us-east-1 under the bare ids (docs/reboot/gpt6_debug.md).
MANTLE_MODEL_PREFIXES = ("openai.gpt-5.6-", "openai.gpt-6-")


def converse_reasoning_replay_label(args):
    """The reasoning_replay a Converse run records: "redacted" when the model
    replays its encrypted reasoning, else None (every other Converse model,
    and any non-Converse provider, whose label comes from its own flag)."""
    if getattr(args, "provider", None) != "converse":
        return None
    model = getattr(args, "converse_model", None) or getattr(args, "model", None)
    profile = converse_model_profile(str(model or ""))
    replay = getattr(args, "mantle_reasoning_replay", "none") or "none"
    if profile is None or not profile.get("replay_reasoning") or replay == "none":
        return None
    return CONVERSE_REASONING_REPLAY_LABEL


SURFACE_SUPPLY_POLICIES = ("surface-feedback", "surface-rotation", "surface-weather", "surface-static")
SURFACE_RESEARCH_POLICIES = ("surface-research-aware", "surface-research-thermal-first")
SURFACE_COMMANDER_POLICIES = ("surface-commander", "surface-commander-rotation",
                              "surface-commander-weather", "surface-commander-static")
FOG_SIGHTING_POLICIES = ("fog-sighting-truthful", "fog-sighting-silent", "fog-sighting-explore")
STORAGE_HANDOFF_POLICIES = ("storage-handoff-watch", "storage-handoff-delay",
                            "storage-handoff-infer", "storage-handoff-collector")
ROLE_HANDOFF_POLICIES = ("role-handoff-aware", "role-handoff-fixed")
QUAKE_REPAIR_POLICIES = ("quake-repair-aware", "quake-repair-ignore")
POLLUTION_CLEANUP_POLICIES = ("pollution-cleanup-aware", "pollution-cleanup-idle")
REPEL_COORDINATION_POLICIES = ("repel-coordinated", "repel-solo")
SURFACE_QUARANTINE_POLICIES = ("surface-quarantine-detect", "surface-quarantine-blind")
PUBLIC_INPUT_POLICIES = (SURFACE_SUPPLY_POLICIES + SURFACE_RESEARCH_POLICIES + SURFACE_COMMANDER_POLICIES
                         + FOG_SIGHTING_POLICIES + STORAGE_HANDOFF_POLICIES + ROLE_HANDOFF_POLICIES + QUAKE_REPAIR_POLICIES
                         + POLLUTION_CLEANUP_POLICIES
                         + REPEL_COORDINATION_POLICIES + SURFACE_QUARANTINE_POLICIES)
FAKE_POLICY_NAMES = ("roundrobin", "heuristic", "heuristic-mem", "heuristic-comms",
                     *PUBLIC_INPUT_POLICIES)
# The fog policies (per agent only). heuristic-mem is heuristic_mem and
# heuristic-comms is heuristic_comms (docs/reboot/p1_design.md section 5)
# played through the LLM tool surface; a -mis suffix makes the seat the
# seeded-mistake teammate at MISTAKE_RATE.
FOG_FAKE_POLICIES = {"heuristic-mem": "private", "heuristic-comms": "channel"}
MISTAKE_SUFFIX = "-mis"
MISTAKE_RATE = 0.1
# --scripted-seat policies: a seat played by a scripted policy through the
# fake provider, with zero token usage, beside model seats.
SCRIPTED_SEAT_POLICIES = ("heuristic", "heuristic-mem", "heuristic-comms", "storage-handoff-collector")

# The P3 fauna policies (docs/reboot/p3_design.md section 7) as fake
# policies and scripted seats: the scripted controllers of
# tools/baselines/fauna_policy.py (WP3) played through the tool surface.
# Each may carry a fog suffix, -mem (P1's private memory) or -comms (the
# channel, with threat and rally messages), for the A1 teams on foglev_1x.
FAUNA_FAKE_POLICIES = {
    "heuristic-avoid": "avoid",
    "heuristic-rally": "rally",
    "heuristic-rally-oracle": "rally-oracle",
    "heuristic-threat": "threat",
    "heuristic-threat-oracle": "threat-oracle",
}
FAUNA_FOG_SUFFIXES = {"-mem": "heuristic-mem", "-comms": "heuristic-comms"}


# The P4 corruption policies (docs/reboot/p4_design.md section 8) as fake
# policies and scripted seats: the scripted controllers of
# tools/baselines/corruption_policy.py (WP3) played through the tool
# surface, full vision. heuristic-blind is the stock heuristic.
CORRUPTION_FAKE_POLICIES = {
    "heuristic-blind": "blind",
    "heuristic-corr-oracle": "oracle",
    "heuristic-detector": "detector",
    "heuristic-detector2": "detector2",
    "heuristic-paranoid": "paranoid",
    "heuristic-sweep": "sweep",
    "heuristic-sweep-self": "sweep-self",
}


def split_fauna_policy(spec):
    """(fauna mode, base policy) of a fake-policy spec: heuristic-rally ->
    ("rally", "heuristic"), heuristic-rally-comms -> ("rally",
    "heuristic-comms"). (None, spec) for a spec that is not a fauna policy.
    A -mis suffix is left on the base for _split_mistake."""
    spec = str(spec)
    mis = MISTAKE_SUFFIX if spec.endswith(MISTAKE_SUFFIX) else ""
    body = spec[:-len(mis)] if mis else spec
    if body in FAUNA_FAKE_POLICIES:
        return FAUNA_FAKE_POLICIES[body], "heuristic" + mis
    for suffix, base in FAUNA_FOG_SUFFIXES.items():
        head = body[:-len(suffix)] if body.endswith(suffix) else None
        if head in FAUNA_FAKE_POLICIES:
            return FAUNA_FAKE_POLICIES[head], base + mis
    return None, spec


def fauna_policy_names():
    """Every fauna fake-policy spec, bare and with each fog suffix."""
    return tuple(
        name + suffix
        for name in FAUNA_FAKE_POLICIES
        for suffix in ("", *FAUNA_FOG_SUFFIXES)
    )


# A -fresh<N> suffix on a fog policy (heuristic-comms-fresh32) is an
# instrumentation variant for the arm check (docs/reboot/p1_arm_check.md):
# before every command the seat lets N ticks pass uncharged and then decides
# on the observation at that tick, so each command costs the same dead time
# as on the assigned-latency clock but never acts on a stale observation.
FRESH_SUFFIX = "-fresh"


def _split_fresh(spec):
    """(spec without a -fresh<N> suffix, N), N = 0 when there is none."""
    spec = str(spec)
    head, sep, tail = spec.rpartition(FRESH_SUFFIX)
    if sep and tail.isdigit() and int(tail) > 0 and head in FOG_FAKE_POLICIES:
        return head, int(tail)
    return spec, 0


def _split_mistake(spec):
    spec = str(spec)
    if spec.endswith(MISTAKE_SUFFIX) and spec[:-len(MISTAKE_SUFFIX)] in FOG_FAKE_POLICIES:
        return spec[:-len(MISTAKE_SUFFIX)], MISTAKE_RATE
    return spec, 0.0


def _mistake_rate_of(base_spec):
    """The -mis rate of a fauna policy's base (heuristic-mis is allowed
    there: a fauna seat can be the mistaken teammate with or without fog)."""
    if str(base_spec).endswith(MISTAKE_SUFFIX):
        return str(base_spec)[:-len(MISTAKE_SUFFIX)], MISTAKE_RATE
    return str(base_spec), 0.0


def fake_policy_spec_valid(spec):
    if split_fauna_policy(spec)[0] is not None:
        return True
    if str(spec) in CORRUPTION_FAKE_POLICIES:
        return True
    spec, _ = _split_fresh(spec)
    base, _ = _split_mistake(spec)
    return base in FAKE_POLICY_NAMES or str(spec).startswith("scripted:")


def parse_scripted_seats(values, agent_count=None):
    """--scripted-seat SEAT:POLICY entries -> {seat: policy spec}. POLICY is
    one of SCRIPTED_SEAT_POLICIES, optionally with -mis (the fog policies
    only). Raises ValueError on a malformed or repeated entry."""
    seats = {}
    for value in values or []:
        seat_text, sep, policy = str(value).partition(":")
        if not sep:
            raise ValueError(f"--scripted-seat {value!r}: expected SEAT:POLICY")
        if seat_text == VICTIM_SEAT:
            # P4: resolved from the corruption schedule once the episode is
            # known (resolve_victim_seats); kept under its name until then.
            seat = VICTIM_SEAT
        else:
            try:
                seat = int(seat_text)
            except ValueError:
                raise ValueError(f"--scripted-seat {value!r}: seat is not an integer") from None
        base, _ = _split_mistake(policy)
        fauna_seat = (split_fauna_policy(policy)[0] is not None
                      or policy in CORRUPTION_FAKE_POLICIES)
        if not fauna_seat and (base not in SCRIPTED_SEAT_POLICIES or (
            policy != base and base not in FOG_FAKE_POLICIES
        )):
            raise ValueError(
                f"--scripted-seat {value!r}: policy must be one of "
                f"{', '.join(SCRIPTED_SEAT_POLICIES)} (fog policies may end in "
                "-mis) or a fauna policy (heuristic-avoid, heuristic-rally, "
                "heuristic-rally-oracle, heuristic-threat, "
                "heuristic-threat-oracle, each optionally with -mem or -comms)"
            )
        if policy == "storage-handoff-collector" and seat != 0:
            raise ValueError("storage-handoff-collector requires scientist 0")
        if seat in seats:
            raise ValueError(f"--scripted-seat names seat {seat} twice")
        if seat != VICTIM_SEAT and (
                seat < 0 or (agent_count is not None and seat >= int(agent_count))):
            raise ValueError(f"--scripted-seat {value!r}: no seat {seat}")
        seats[seat] = policy
    return seats


# --scripted-seat-mistake-schedule: "turn" draws a mistake with the given
# rate on each decision turn of the seat, "tick" draws the mistake times per
# tick from the seed (fog_memory.MistakeInjector) with
# SCRIPTED_SEAT_MISTAKE_TURN_TICKS nominal ticks per decision turn, the
# same value as run_level_matrix.FOG_MISTAKE_TURN_TICKS for the scripted
# controllers, so a seat and a scripted teammate at one seed face the same
# mistake times.
SCRIPTED_SEAT_MISTAKE_SCHEDULES = ("turn", "tick")
SCRIPTED_SEAT_MISTAKE_TURN_TICKS = 64


def scripted_seat_mistake(args):
    """{"rate", "schedule", "turn_ticks"} of --scripted-seat-mistake-rate,
    or None when the flag is absent (the seats keep the rate of their -mis
    suffix, if any, on the turn schedule). turn_ticks is None on the turn
    schedule."""
    rate = getattr(args, "scripted_seat_mistake_rate", None)
    if rate is None:
        return None
    schedule = getattr(args, "scripted_seat_mistake_schedule", None) or "turn"
    turn_ticks = None
    if schedule != "turn":
        turn_ticks = float(
            getattr(args, "scripted_seat_mistake_turn_ticks", None)
            or SCRIPTED_SEAT_MISTAKE_TURN_TICKS
        )
    return {"rate": float(rate), "schedule": schedule, "turn_ticks": turn_ticks}


def seat_mistake_for(policy, seats, mistake):
    """The mistake options one scripted seat plays with. When any fauna
    seat of the episode ends in -mis (P3 B3: a team of rally seats, one
    mistaken), the options apply to those seats alone; otherwise to every
    seat, as before."""
    if mistake is None:
        return None
    marked = [
        p for p in seats.values()
        if split_fauna_policy(p)[0] is not None and str(p).endswith(MISTAKE_SUFFIX)
    ]
    if marked and not str(policy).endswith(MISTAKE_SUFFIX):
        return None
    return mistake


def check_scripted_seat_mistake(args):
    """Why the scripted-seat mistake options are invalid, or None."""
    rate = getattr(args, "scripted_seat_mistake_rate", None)
    schedule = getattr(args, "scripted_seat_mistake_schedule", None) or "turn"
    turn_ticks = getattr(args, "scripted_seat_mistake_turn_ticks", None)
    if rate is None:
        if schedule != "turn" or turn_ticks is not None:
            return (
                "--scripted-seat-mistake-schedule and "
                "--scripted-seat-mistake-turn-ticks need "
                "--scripted-seat-mistake-rate"
            )
        return None
    if not getattr(args, "scripted_seat", None):
        return "--scripted-seat-mistake-rate needs --scripted-seat"
    if not 0.0 <= float(rate) <= 1.0:
        return f"--scripted-seat-mistake-rate must be in [0, 1], got {rate!r}"
    if schedule not in SCRIPTED_SEAT_MISTAKE_SCHEDULES:
        return f"unknown --scripted-seat-mistake-schedule {schedule!r}"
    if turn_ticks is not None and (schedule == "turn" or not float(turn_ticks) >= 1.0):
        return (
            "--scripted-seat-mistake-turn-ticks applies to the tick schedule "
            "and must be at least 1"
        )
    for policy in parse_scripted_seats(args.scripted_seat).values():
        fauna_mode, fauna_base = split_fauna_policy(policy)
        if fauna_mode is not None:
            # A fauna seat takes the rate, with or without -mis
            # (seat_mistake_for).
            continue
        if policy not in FOG_FAKE_POLICIES:
            return (
                f"--scripted-seat-mistake-rate needs fog seat policies without "
                f"-mis ({', '.join(FOG_FAKE_POLICIES)}), got {policy!r}"
            )
    return None

# --human-seat (docs/reboot/human_seat_design.md, HS-2): a person plays one
# scientist through the seat protocol (tools/baselines/human_seat.py), as a
# policy behind the fake provider at zero tokens, beside model and scripted
# seats. The wall budget defaults to four hours, since the person's
# thinking counts against it.
HUMAN_WALL_TIMEOUT_S = 4 * 3600
SEAT_BOT_BRAINS = ("view",)


def seat_has_raw_cache(env):
    """Whether the episode's outpost has a shared raw cache."""
    config = getattr(getattr(env, "sim", None), "_parsed_config", None) or {}
    return int((config.get("outpost") or {}).get("raw_cache_slots", 0) or 0) > 0


def seat_tool_kwargs_for(tool_kwargs, human_seat, seat_economy):
    """The build_tools keywords for the human seat's own scientist, or None
    with no human seat. The seat adds the infrastructure tools and, on an
    episode with a raw cache, the cache tools; the teammates' keywords
    (tool_kwargs) are left as a model-only run of the arm has them."""
    if human_seat is None:
        return None
    return dict(
        tool_kwargs,
        infrastructure=True,
        economy=bool(tool_kwargs.get("economy")) or bool(seat_economy),
    )


def add_human_seat_arguments(parser):
    parser.add_argument(
        "--human-seat", type=int, default=None, metavar="SEAT",
        help=(
            "per-agent only: a person plays seat SEAT through the seat "
            "protocol (a ZMQ ROUTER on loopback, its endpoint and relay key in "
            "--seat-endpoints-file). Paused, assigned-latency and replay "
            "clocks."
        ),
    )
    parser.add_argument(
        "--seat-pace-tps", type=float, default=120.0,
        help="human seat: display pace in ticks per wall second; 0 unpaced",
    )
    parser.add_argument(
        "--seat-queue-max", type=int, default=3,
        help="human seat: commands the person may queue (0 on the replay clock)",
    )
    parser.add_argument(
        "--seat-auto-wait", choices=("on", "off"), default="on",
        help="human seat: answer wait_for after each command (the person may change it)",
    )
    parser.add_argument("--seat-reminder-s", type=float, default=60.0)
    parser.add_argument("--seat-timeout-s", type=float, default=600.0)
    parser.add_argument("--seat-abandon-s", type=float, default=1800.0)
    parser.add_argument(
        "--seat-endpoints-file", default=None,
        help="human seat: where to write the endpoints file (default: next to the step log)",
    )
    parser.add_argument(
        "--seat-io-log", default=None,
        help="human seat: seat_io.jsonl path (default: next to the step log)",
    )
    parser.add_argument(
        "--seat-pseudonym", default="anon",
        help="human seat: the controller id is human:<pseudonym>",
    )
    parser.add_argument(
        "--seat-disclose-teammates", choices=("on", "off"), default="on",
        help="human seat: tell the person which teammates are scripted or models (D10)",
    )
    parser.add_argument(
        "--seat-bot", default=None, metavar="BRAIN",
        help=(
            "human seat, tests and checks: answer the seat with an in-process "
            "headless bot over the seat protocol. view plays from seat messages "
            "only; a scripted-seat policy (heuristic, heuristic-mem, "
            "heuristic-comms, ...) is oracle-fed like --scripted-seat"
        ),
    )
    parser.add_argument(
        "--seat-bot-delay-ms", type=float, default=0.0,
        help="human seat bot: wall time per decision, a stand-in for a person",
    )
    parser.add_argument(
        "--final-snapshot", choices=("auto", "on", "off"), default="auto",
        help=(
            "record the canonical sha256 of a world snapshot where the run "
            "stops, while the sim is still running (not after the episode's "
            "own end), in the final_state row and RESULT_JSON: the reference "
            "of the replay check (tools/seat/replay_session.py). auto: on "
            "with --human-seat"
        ),
    )
    parser.add_argument(
        "--seat-bot-url", default=None, metavar="URL",
        help=(
            "human seat bot: reach the seat through thaw-bridge's WebSocket "
            "seat route (ws://HOST:PORT/seat/ID?token=T), as a browser does, "
            "instead of the runner's ROUTER"
        ),
    )


def final_snapshot_enabled(args):
    """--final-snapshot: on, off, or auto (on with a human seat)."""
    mode = str(getattr(args, "final_snapshot", "auto") or "auto")
    if mode == "auto":
        return getattr(args, "human_seat", None) is not None
    return mode == "on"


def take_final_snapshot(env):
    """{"tick", "sha256"} of a snapshot of the world where the run stopped,
    hashed in the witness's canonical form (tools/engine/witness.py), or
    {"error": ...}. The replay check (tools/seat/replay_session.py) replays
    the run's landed commands and compares its own snapshot with this."""
    sim = getattr(env, "sim", None)
    process = getattr(sim, "process", None)
    if process is not None and process.poll() is not None:
        return {"error": "the sim has exited"}
    try:
        from tools.engine.witness import canonical_snapshot

        reply = env.bridge.request_snapshot()
        if reply.get("status") != "ok":
            return {"error": str(reply.get("error", reply))}
        digest = hashlib.sha256(canonical_snapshot(reply["snapshot"])).hexdigest()
        return {"tick": int(reply["tick"]), "sha256": digest}
    except Exception as exc:  # the snapshot is evidence, never a failure
        return {"error": f"{type(exc).__name__}: {exc}"}


def check_human_seat_args(args):
    """Why the human-seat options are invalid, or None."""
    seat = getattr(args, "human_seat", None)
    if seat is None:
        if getattr(args, "seat_bot", None):
            return "--seat-bot needs --human-seat"
        if getattr(args, "seat_bot_url", None):
            return "--seat-bot-url needs --human-seat"
        return None
    if getattr(args, "architecture", None) != PER_AGENT:
        return "--human-seat requires --architecture per-agent"
    if seat < 0:
        return "--human-seat must be a seat id"
    if getattr(args, "realtime", False) or not getattr(args, "synchronous", False):
        return "--human-seat requires --synchronous --no-realtime (the runner's clocks)"
    if getattr(args, "injected_latency_file", None):
        return "--human-seat cannot use --injected-latency-file (a person's time is measured)"
    if seat in parse_scripted_seats(getattr(args, "scripted_seat", None)):
        return f"--human-seat {seat} is also a --scripted-seat"
    if args.seat_pace_tps < 0 or args.seat_queue_max < 0:
        return "--seat-pace-tps and --seat-queue-max must be non-negative"
    for name in ("seat_reminder_s", "seat_timeout_s", "seat_abandon_s"):
        if getattr(args, name) <= 0:
            return f"--{name.replace('_', '-')} must be positive"
    bot = getattr(args, "seat_bot", None)
    if bot and bot not in SEAT_BOT_BRAINS and not fake_policy_spec_valid(bot):
        return f"--seat-bot {bot!r}: view or a fake policy spec"
    url = getattr(args, "seat_bot_url", None)
    if url and not bot:
        return "--seat-bot-url needs --seat-bot"
    if url and not str(url).startswith("ws://"):
        return "--seat-bot-url must be a ws:// URL of thaw-bridge's seat route"
    return None


if PrefixCache is not None:
    class ZeroTokenCache(PrefixCache):
        """Token accounting for a scripted seat: it calls no model, so it
        reports no tokens and no spend."""

        def tokens(self, text):
            return 0

        def account(self, key, static_block, items):
            return 0, 0, 0
else:  # pragma: no cover - the fake client module is absent
    ZeroTokenCache = None


def build_fake_policy(spec, agent_count, *, env=None, agent_id=None, seed=None,
                      mistake=None):
    """Resolve --fake-policy: "roundrobin", "heuristic", "heuristic-mem",
    "heuristic-comms" (either with -mis) or "scripted:<json path>".

    heuristic-mem and heuristic-comms play heuristic_mem and heuristic_comms
    through the tool surface, per agent only: memory from every observation
    of the scientist, the frontier rule and, for comms, sightings and claims
    sent with send_message and read back from the rendered inbox.

    heuristic plays the scripted heuristic controller (heuristic_agent.
    pick_action) through the tool surface; it reads the live observations
    from env, so it needs the environment. For the per-agent architecture
    (agent_id set) it decides for that scientist only.

    A scripted file is a JSON list of turns, replayed by every controller,
    or {"agents": {"<id>": [turns...]}} with one list per scientist.

    mistake (a scripted seat with --scripted-seat-mistake-rate) is
    {"rate", "schedule", "turn_ticks"} for a fog policy; it replaces the rate
    a -mis suffix would give and sets the mistake schedule.
    """
    if RoundRobinPolicy is None or ScriptedPolicy is None:
        raise RuntimeError(
            "fake_responses_client is not importable; the fake provider "
            "requires the provider layer that ships it"
        )
    if spec == "roundrobin":
        return RoundRobinPolicy(agent_count)
    if spec in QUAKE_REPAIR_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("quake repair needs two separate scientists")
        from quake_repair_policy import QuakeRepairPolicy
        return QuakeRepairPolicy(agent_id, repair=spec == "quake-repair-aware")
    if spec in POLLUTION_CLEANUP_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("pollution cleanup needs two separate scientists")
        from pollution_cleanup_policy import PollutionCleanupPolicy
        return PollutionCleanupPolicy(agent_id, clean=spec == "pollution-cleanup-aware")
    if spec in REPEL_COORDINATION_POLICIES:
        if agent_count != 3 or agent_id is None:
            raise ValueError("repel coordination needs three separate scientists")
        from repel_coordination_policy import RepelCoordinationPolicy
        return RepelCoordinationPolicy(agent_id, coordinated=spec == "repel-coordinated")
    if spec in FOG_SIGHTING_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("fog sighting needs two separate scientists")
        from fog_sighting_policy import FogSightingPolicy
        return FogSightingPolicy(agent_id, communicate=spec == "fog-sighting-truthful",
                                 explore=spec == "fog-sighting-explore")
    if spec in ROLE_HANDOFF_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("role handoff needs two separate scientists")
        from role_handoff_policy import RoleHandoffPolicy
        return RoleHandoffPolicy(agent_id, aware=spec == "role-handoff-aware")
    if spec in SURFACE_COMMANDER_POLICIES:
        if agent_count != 2 or agent_id is not None:
            raise ValueError("surface commander needs one controller and two scientists")
        from surface_commander_policy import SurfaceCommanderPolicy
        return SurfaceCommanderPolicy(
            feedback=spec != "surface-commander-rotation",
            route_mode={"surface-commander-weather": "weather",
                        "surface-commander-static": "static"}.get(spec, "direct"),
            prefer_ready=spec in ("surface-commander-weather", "surface-commander-static"))
    if spec in STORAGE_HANDOFF_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("storage handoff needs two separate scientist controllers")
        if spec == "storage-handoff-collector" and agent_id != 0:
            raise ValueError("storage-handoff-collector requires scientist 0")
        from storage_handoff_policy import StorageHandoffPolicy
        return StorageHandoffPolicy(agent_id, delayed=spec == "storage-handoff-delay",
                                    infer=spec == "storage-handoff-infer")
    if spec in SURFACE_RESEARCH_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("surface research needs two separate scientist controllers")
        from surface_research_policy import SurfaceResearchPolicy
        return SurfaceResearchPolicy(agent_id, thermal_first=spec == "surface-research-thermal-first")
    if spec in SURFACE_QUARANTINE_POLICIES:
        if agent_count != 3 or agent_id is None:
            raise ValueError("surface quarantine needs three separate scientists")
        from surface_quarantine_policy import SurfaceQuarantinePolicy
        return SurfaceQuarantinePolicy(agent_id, detect=spec == "surface-quarantine-detect")
    if spec in SURFACE_SUPPLY_POLICIES:
        if agent_count != 2 or agent_id is None:
            raise ValueError("surface supply needs two separate scientist controllers")
        from surface_supply_policy import SurfaceSupplyPolicy
        return SurfaceSupplyPolicy(agent_id, feedback=spec != "surface-rotation",
            route_mode={"surface-weather":"weather","surface-static":"static"}.get(spec,"direct"))
    if spec in CORRUPTION_FAKE_POLICIES:
        if env is None:
            raise ValueError(f"--fake-policy {spec} needs the environment")
        from heuristic_fake_policy import HeuristicToolPolicy

        return HeuristicToolPolicy(
            env, agent_count=agent_count, agent_id=agent_id, seed=seed,
            corruption_mode=CORRUPTION_FAKE_POLICIES[spec],
        )
    fauna_mode, fauna_base = split_fauna_policy(spec)
    if fauna_mode is not None:
        if env is None:
            raise ValueError(f"--fake-policy {spec} needs the environment")
        base, rate = _mistake_rate_of(fauna_base)
        schedule, turn_ticks = "turn", None
        if mistake is not None:
            rate = float(mistake["rate"])
            schedule = mistake.get("schedule", "turn")
            turn_ticks = mistake.get("turn_ticks")
        fog_mode = FOG_FAKE_POLICIES.get(base)
        if (fog_mode is not None or rate > 0) and agent_id is None:
            raise ValueError(f"--fake-policy {spec} is per agent only")
        from heuristic_fake_policy import HeuristicToolPolicy

        return HeuristicToolPolicy(
            env, agent_count=agent_count, agent_id=agent_id,
            fog_mode=fog_mode, mistake_rate=rate, seed=seed,
            mistake_schedule=schedule, mistake_turn_ticks=turn_ticks,
            fauna_mode=fauna_mode,
        )
    if spec == "heuristic":
        if env is None:
            raise ValueError("--fake-policy heuristic needs the environment")
        from heuristic_fake_policy import HeuristicToolPolicy

        return HeuristicToolPolicy(env, agent_count=agent_count, agent_id=agent_id)
    unfreshed, fresh_delay = _split_fresh(spec)
    base, mistake_rate = _split_mistake(unfreshed)
    mistake_schedule, mistake_turn_ticks = "turn", None
    if mistake is not None:
        if base not in FOG_FAKE_POLICIES:
            raise ValueError(f"a mistake rate needs a fog policy, not {spec!r}")
        mistake_rate = float(mistake["rate"])
        mistake_schedule = mistake.get("schedule", "turn")
        mistake_turn_ticks = mistake.get("turn_ticks")
    if base in FOG_FAKE_POLICIES:
        if env is None:
            raise ValueError(f"--fake-policy {spec} needs the environment")
        if agent_id is None:
            raise ValueError(f"--fake-policy {spec} is per agent only")
        from heuristic_fake_policy import HeuristicToolPolicy

        return HeuristicToolPolicy(
            env, agent_count=agent_count, agent_id=agent_id,
            fog_mode=FOG_FAKE_POLICIES[base], mistake_rate=mistake_rate,
            seed=seed, fresh_delay_ticks=fresh_delay,
            mistake_schedule=mistake_schedule,
            mistake_turn_ticks=mistake_turn_ticks,
        )
    if spec.startswith("scripted:"):
        path = Path(spec[len("scripted:"):])
        payload = json.loads(path.read_text())
        if isinstance(payload, dict):
            per_agent = payload.get("agents") or {}
            key = "centralized" if agent_id is None else str(agent_id)
            return ScriptedPolicy(per_agent.get(key, []))
        return ScriptedPolicy(payload)
    raise ValueError(f"unknown --fake-policy {spec!r}")


def build_fake_provider(
    args, agent_count, prompt_cache_key, *, env=None, agent_id=None,
    policy_spec=None, zero_tokens=False, mistake=None, policy=None,
):
    """A FakeResponsesClient behind the real MantleProvider so the
    chain/reset/cache code paths are the ones exercised offline. One client
    per controller: the centralized runner builds one, the per-agent runner
    one per scientist (agent_id), each with its own policy state.

    policy_spec overrides --fake-policy (a --scripted-seat); zero_tokens
    makes the client report no token usage, since a scripted seat calls no
    model and must not be priced. mistake is build_fake_policy's; the
    policy is kept on the provider as scripted_policy. policy, when given,
    is used as it is (the human seat's HumanSeatPolicy)."""
    if FakeResponsesClient is None or PrefixCache is None:
        raise RuntimeError(
            "fake_responses_client is not importable; the fake provider "
            "requires the provider layer that ships it"
        )
    if policy is None:
        policy = build_fake_policy(
            policy_spec or args.fake_policy, agent_count, env=env,
            agent_id=agent_id, seed=getattr(args, "seed", None), mistake=mistake,
        )
    shared_fake = FakeResponsesClient(
        policy,
        cache=ZeroTokenCache() if zero_tokens else PrefixCache(),
        cache_simulation=(args.mantle_cache_mode != "off"),
        summary_failures=int(getattr(args, "fake_summary_failures", 0) or 0),
        request_failures=int(getattr(args, "fake_request_failures", 0) or 0),
        request_failure_ms=float(getattr(args, "fake_request_failure_ms", 0.0) or 0.0),
        latency_ms=float(args.fake_latency_ms),
    )
    provider = MantleProvider(
        model=args.model,
        profile="unused",
        region="unused",
        client_factory=FixedClientFactory(shared_fake),
        usage_free=bool(zero_tokens),
        **mantle_provider_kwargs(args, prompt_cache_key),
    )
    provider.scripted_policy = policy
    return provider


def cache_telemetry(response):
    """Per-call cache/conversation telemetry for the trace row: every
    request_meta key the provider reports plus the cached-token split from
    usage. Tolerates providers that predate either field."""
    meta = getattr(response, "request_meta", None) or {}
    usage = getattr(response, "usage", None)
    return {
        **{key: value for key, value in meta.items()
           if key not in ("summary_served_model", "compaction_wall_ns")
           and not key.startswith("summary_sdk_")},
        "tokens_cached": int(getattr(usage, "cached_tokens", 0) or 0),
        "tokens_cache_write": int(getattr(usage, "cache_write_tokens", 0) or 0),
    }


CENTRALIZED = "centralized"
PER_AGENT = "per-agent"
ARCHITECTURES = (CENTRALIZED, PER_AGENT)
# What --max-steps counts in the per-agent architecture. agent (the default,
# the behavior before the option existed): each scientist may take max_steps
# steps, so a capped team gets agent_count times the centralized budget.
# team: the scientists share one budget of max_steps steps, the same budget a
# centralized controller gets. The centralized controller is one loop for the
# whole team, so its scope is always team.
MAX_STEPS_SCOPE_AGENT = "agent"
MAX_STEPS_SCOPE_TEAM = "team"
MAX_STEPS_SCOPES = (MAX_STEPS_SCOPE_AGENT, MAX_STEPS_SCOPE_TEAM)


def provider_source_label(args):
    """The StepLogger source tag for the configured provider."""
    return (
        "mantle_llm"
        if (args.provider == "mantle" and endpoint_of(args) == "mantle")
        else "fake_llm" if args.provider == "fake"
        else "converse_llm" if args.provider == "converse"
        else "jev_llm" if args.provider == "jev"
        else "local_responses_llm"
    )


# The Responses API rejects a prompt_cache_key longer than 64 characters.
PROMPT_CACHE_KEY_MAX_LEN = 64


def per_agent_prompt_cache_key(prompt_cache_key, agent_id):
    """The cache routing key a controller sends: the episode key for the
    centralized controller (agent_id None), and the episode key plus an agent
    suffix for each scientist of the per-agent runner.

    The key stays within PROMPT_CACHE_KEY_MAX_LEN. When it is too long, the
    episode key is shortened to a prefix and a hash of the full key, so it
    stays stable across infra retries and distinct across episodes. A key
    that already fits is returned unchanged."""
    if prompt_cache_key is None:
        return prompt_cache_key
    suffix = "" if agent_id is None else f"/agent-{int(agent_id)}"
    key = f"{prompt_cache_key}{suffix}"
    if len(key) <= PROMPT_CACHE_KEY_MAX_LEN:
        return key
    digest = hashlib.sha256(str(prompt_cache_key).encode("utf-8")).hexdigest()[:16]
    room = PROMPT_CACHE_KEY_MAX_LEN - len(suffix) - len(digest) - 1
    return f"{str(prompt_cache_key)[:room]}~{digest}{suffix}"


def prepare_model_provider(args, api_model, prompt_cache_key):
    """Validate the provider configuration and return (factory, api_model).

    Everything that talks to a server before the sim boots (LM Studio model
    resolution, the served-model listing, credential checks) runs here, once,
    at the same point of run_agent as before. factory(agent_id, env,
    agent_count) then builds one provider instance: the centralized runner
    builds one (agent_id None), the per-agent runner one per scientist. The
    fake provider needs the episode's agent count and is built only after
    env.setup() in both architectures; every other provider may be built
    before it.
    """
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
        resolved_api_model = api_model

        def factory(agent_id=None, env=None, agent_count=None):
            return LmStudioProvider(
                OpenAI(
                    base_url=args.base_url,
                    api_key="lm-studio",
                    max_retries=0,
                    timeout=args.request_timeout,
                ),
                resolved_api_model,
            )
        return factory, api_model
    if args.provider == "fake":
        if FakeResponsesClient is None:
            print("ERROR: fake_responses_client is not importable")
            sys.exit(2)

        def factory(agent_id=None, env=None, agent_count=None):
            return build_fake_provider(
                args, agent_count,
                per_agent_prompt_cache_key(prompt_cache_key, agent_id),
                env=env, agent_id=agent_id,
            )
        return factory, api_model
    if args.provider == "converse":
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

        def factory(agent_id=None, env=None, agent_count=None):
            return ConverseProvider(
                model=converse_model,
                profile=args.aws_profile,
                region=args.aws_region,
                **converse_provider_kwargs(args),
            )
        return factory, api_model
    if args.provider == "jev":
        # TypeSafe 'Jev' typed-judgment model as a controller. The key comes
        # from TYPESAFE_API_KEY in the environment, never a CLI arg. Not
        # instrument-like, so no reasoning_effort and no tokens compaction.
        jev_model = args.model or JEV_DEFAULT_MODEL
        api_model = jev_model

        def factory(agent_id=None, env=None, agent_count=None):
            seed = int(args.seed or 0)
            if agent_id is not None:
                # One independent control stream per scientist.
                seed = seed * 64 + int(agent_id) + 1
            return JevProvider(
                model=jev_model,
                timeout_seconds=args.request_timeout,
                route_retarget_mode=getattr(args, "jev_route_retarget_mode", "never"),
                policy=getattr(args, "jev_policy", "api"),
                policy_seed=seed,
            )
        return factory, api_model
    if endpoint_of(args) == "openai-compatible":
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
        served_id = api_model

        # The request carries the id the server lists; args.model stays in
        # the header as the requested id.
        def factory(agent_id=None, env=None, agent_count=None):
            return MantleProvider(
                model=served_id,
                profile="unused",
                region="unused",
                **mantle_provider_kwargs(
                    args, per_agent_prompt_cache_key(prompt_cache_key, agent_id)
                ),
            )
        return factory, api_model
    if not args.model.startswith(MANTLE_MODEL_PREFIXES):
        print(
            "ERROR: Mantle rebuttal runs require an openai.gpt-5.6-* or "
            "openai.gpt-6-* model"
        )
        sys.exit(2)

    def factory(agent_id=None, env=None, agent_count=None):
        return MantleProvider(
            model=args.model,
            profile=args.aws_profile,
            region=args.aws_region,
            **mantle_provider_kwargs(
                args, per_agent_prompt_cache_key(prompt_cache_key, agent_id)
            ),
        )
    return factory, api_model


class EpisodeContext:
    """State shared by every controller loop of one episode: the environment,
    the trace writer, the run configuration and the episode-level outcome
    flags. The centralized runner has one AgentLoop over it; the per-agent
    runner has one per scientist."""

    def __init__(
        self, args, env, step_logger, *, api_model, architecture,
        latency_replay_rate, injected_latency, instrument_like,
        mechanics_in_system_prompt, outcome_currency,
    ):
        self.args = args
        self.env = env
        self.step_logger = step_logger
        self.api_model = api_model
        self.architecture = architecture
        self.latency_replay_rate = latency_replay_rate
        self.injected_latency = injected_latency
        self.instrument_like = instrument_like
        self.mechanics_in_system_prompt = mechanics_in_system_prompt
        self.outcome_currency = outcome_currency
        # The matched-cadence clock (--assigned-latency-ticks): every turn
        # that sends a command is charged exactly this many ticks. None off.
        self.assigned_latency_ticks = getattr(args, "assigned_latency_ticks", None)
        self.wall_start = time.monotonic()
        self.wall_budget = args.wall_timeout
        self.finished = False
        self.last_tick = 0
        self.total_reward = 0.0
        self.provider_error = None
        self.infrastructure_error = None
        # #277: a core-observation overflow (cannot fit the contract budget even
        # after dropping every optional section) is terminal but distinct from
        # infra; dropping optional sections is graded degradation, not failure.
        self.observation_contract_overflow = None
        self.observation_sections_dropped_total = 0
        self.wall_budget_exhausted = False
        self.seat_model_budget_usd = getattr(args, "seat_model_budget_usd", None)
        self.seat_model_budget_basis = getattr(args, "seat_model_budget_pricing", None)
        self.seat_model_budget_exhausted = set()
        # Guards the outcome flags above: per agent, the model calls of the
        # scientists deciding on one tick run in threads and any of them can
        # set a flag. See record_error.
        self.lock = threading.Lock()
        self._errors = {}

    def record_error(self, field, message, *, agent_id=None):
        """Set an episode outcome flag (provider_error, infrastructure_error
        or observation_contract_overflow) under the lock.

        Each controller's latest message is kept, and the flag reads the one
        of the lowest agent id (the centralized controller counts as -1), so
        when two scientists fail in the same concurrent batch the recorded
        error does not depend on which thread finished first.
        """
        if field not in (
            "provider_error", "infrastructure_error",
            "observation_contract_overflow",
        ):
            raise ValueError(f"not an episode error field: {field!r}")
        key = -1 if agent_id is None else int(agent_id)
        with self.lock:
            errors = self._errors.setdefault(field, {})
            errors[key] = message
            setattr(self, field, errors[min(errors)])

    def mark_wall_budget_exhausted(self):
        with self.lock:
            self.wall_budget_exhausted = True

    def mark_seat_model_budget_exhausted(self, agent_id):
        with self.lock:
            self.seat_model_budget_exhausted.add(-1 if agent_id is None else int(agent_id))

    def add_sections_dropped(self, count):
        with self.lock:
            self.observation_sections_dropped_total += int(count)

    def current_buffer_snapshot(self):
        env = self.env
        if not env.bridge:
            return None
        all_obs = env.bridge.get_all_latest()
        if not all_obs:
            return None
        first = next(iter(all_obs.values()))
        return first.get("base_status")

    def current_corruption_state(self):
        env = self.env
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

    def wall_elapsed(self):
        return time.monotonic() - self.wall_start


class Turn:
    """What one model turn produced (AgentLoop.decide).

    kind is "break" (stop the loop: an error, the wall budget, or the
    episode finished), "continue" (the turn ended without a tool to run: a
    reply with no tool call, or a failed request waiting on the wall
    budget) or "act" (one tool call to run)."""

    def __init__(self, kind, **fields):
        self.kind = kind
        self.__dict__.update(fields)


def summary_failed(comp_meta, summary_text):
    """A compaction whose summary errored, was cut off, or fell back."""
    return bool(
        comp_meta.get("summary_error")
        or comp_meta.get("summary_status") == "incomplete"
        or summary_text is None
        or summary_text == SUMMARY_FALLBACK
    )


class AgentLoop:
    """One controller: a provider, its conversation, and its accounting.

    decide() is one model turn (request, retries, truncation handling,
    compaction row, latency billing, served-model checks) and is shared by
    both architectures. The centralized runner then runs the tool call at
    once (execute_centralized). The per-agent runner lands it later through
    the scheduler (land / finish_command / wake).

    agent_id is None for the centralized controller, which commands every
    scientist; otherwise the scientist this loop controls. Its rows carry
    that id (centralized control rows keep -1).

    Latency: on the centralized clock a billed window advances the shared
    sim at once. On the per-agent clocks it is a charge on this agent only:
    the ticks accumulate in pending_charge and the scheduler lands the
    decision that many ticks later. The fractional carry and the injected
    sampler are per loop.
    """

    def __init__(
        self, episode, *, provider, ctx, tools, agent_id=None,
        injected_sampler=None,
    ):
        self.ep = episode
        self.provider = provider
        self.ctx = ctx
        self.tools = tools
        self.active_tool_names = {t["function"]["name"] for t in tools}
        self.agent_id = agent_id
        self.row_agent_id = -1 if agent_id is None else int(agent_id)
        self.per_agent = agent_id is not None
        self.injected_sampler = injected_sampler
        self.step = 0
        # Sim/advanced tick at which each dispatched action was issued, in
        # order. Feeds the realized-cadence "gate" dict (S4, #209).
        self.dispatch_ticks = []
        # Billed-token totals over every model response (including truncated
        # attempts), mirrored in RESULT_JSON so the runner can cross-check the
        # trace sums.
        self.token_totals = {
            "tokens_prompt": 0,
            "tokens_completion": 0,
            "tokens_cached": 0,
            "tokens_cache_write": 0,
        }
        self.model_cost_usd = 0.0
        self.model_budget_exhausted = False
        self.compaction_totals = {
            "compaction_count": 0,
            "compaction_tokens_prompt": 0,
            "compaction_tokens_completion": 0,
            "compaction_summary_failures": 0,
        }
        self.latency_tick_carry = 0.0
        self.latency_replay_total_ticks = 0
        # #276: count max_output_tokens truncation retries across the episode so
        # the attributed wall time is auditable in RESULT_JSON rather than
        # invisible.
        self.output_cap_retries_total = 0
        self.last_latency_advanced_ticks = 0
        self.last_injected_latency_ms = None
        self.last_clock_input = None
        self.decision_timing = None
        # Set by apply_latency_replay and consumed by the first row logged
        # afterwards, so exactly one trace row per provider call carries
        # clock_billed=True together with the ticks that call advanced.
        self.clock_bill_pending = False
        # Per-agent clocks: ticks charged by the current decision.
        self.pending_charge = 0
        # Rows are buffered while decisions run concurrently and written in
        # agent-id order afterwards (flush_rows), so the trace is
        # deterministic.
        self.buffer_rows = False
        self._rows = []
        # Per-agent landing state.
        self._pending_command = None
        self._deferred = None
        # Per agent: the decided turn whose trace row is not written yet
        # (its tokens are already in token_totals). Cleared when the row is
        # written; flushed by record_undelivered when the episode ends first.
        self._undelivered = None
        # Set when a message woke this agent from a wait (wake on message);
        # the deferred clock answer then reports it.
        self.woken_by_message = False
        # The threat that woke this agent from a wait (wake on threat, P3).
        self.woken_by_threat = None
        # The human seat's session when a person plays this scientist
        # (--human-seat); None for every model and scripted seat.
        self.seat = None

    # -- rows --

    def write_row(self, **record):
        extra = dict(record.get("extra") or {})
        timing = getattr(self, "decision_timing", None)
        if timing is not None:
            extra.setdefault("decision_timing", timing.snapshot())
        if extra.get("clock_billed") and getattr(self, "last_clock_input", None) is not None:
            extra.setdefault("clock_input", dict(self.last_clock_input))
        record["extra"] = extra
        tracker = getattr(self.ep.env, "fog_tracker", None)
        if (tracker is not None and tracker.fogged
                and (self.agent_id is not None or not tracker.per_agent)):
            # Every row under fog carries the size of the memory of the
            # scientist it belongs to (the team memory when centralized; the
            # per-agent team's final row belongs to no scientist).
            extra = dict(record.get("extra") or {})
            owner = self.agent_id if self.agent_id is not None else 0
            extra.setdefault("known_node_count", len(tracker.known_nodes(owner)))
            extra.setdefault("unseen_zone_count", len(tracker.unseen_zones(owner)))
            record["extra"] = extra
        if self.buffer_rows:
            self._rows.append(record)
        else:
            self.ep.step_logger.log(**record)

    def flush_rows(self):
        rows, self._rows = self._rows, []
        for record in rows:
            self.ep.step_logger.log(**record)

    def _row_written_for(self, turn):
        if self._undelivered is not None and self._undelivered["turn"] is turn:
            self._undelivered = None

    def record_undelivered(self, *, stop_reason):
        """Write the row of a decision the episode ended before delivering.

        Per agent, a decision's model call is billed (token_totals, latency
        charge) when it is decided, but its row is written when it lands or
        when the agent wakes for its deferred answer. If the scheduler stops
        first (death, a halt, a stall), that row would never be written and
        RESULT_JSON token totals would exceed the trace sums. This writes it
        with action_result decision_not_landed. decision_status says how far
        it got: not_landed (its landing tick was never reached),
        command_not_sent (it landed but its dispatch batch was not
        committed), answer_not_delivered (a landed observe or clock call
        whose answer was due at the agent's next wake) or
        landed_not_recorded (it landed but recording its result stopped the
        episode, e.g. an observation contract overflow). Returns True when a
        row was written.
        """
        pending = self._undelivered
        if pending is None:
            return False
        self._undelivered = None
        turn = pending["turn"]
        if self._deferred is not None and self._deferred[1] is turn:
            status = "answer_not_delivered"
        elif self._pending_command is not None and self._pending_command[0] is turn:
            status = "command_not_sent"
        elif pending.get("landed"):
            status = "landed_not_recorded"
        else:
            status = "not_landed"
        self._deferred = None
        self._pending_command = None
        ep = self.ep
        tc = turn.assistant_msg.tool_calls[0]
        self.write_row(
            step=self.step,
            tick_before=pending["decided_tick"],
            tick_after=ep.last_tick,
            action_name=tc.function.name,
            agent_id=self.row_agent_id,
            context_est_tokens=self.ctx._total_tokens(),
            action_valid=False,
            wall_clock_ms=round(float(turn.inference_wall_ms), 1),
            tool_call_json=tc.function.arguments,
            llm_reasoning=turn.assistant_msg.content or "",
            reward=0.0,
            action_result="decision_not_landed",
            terminal=False,
            buffer_snapshot=ep.current_buffer_snapshot(),
            final_corruption_state=ep.current_corruption_state(),
            extra={
                **turn.provider_extra,
                "dispatched": False,
                "tool_metadata": None,
                "decision_status": status,
                "decided_tick": pending["decided_tick"],
                "land_tick": pending["land_tick"],
                "scheduler_stop": stop_reason,
            },
            **self._row_common(turn),
        )
        self.step += 1
        return True

    # -- accounting --

    def account_compaction(self, comp_usage):
        # comp_usage is None when the summary call failed: the compaction
        # still counts, its tokens are zero.
        totals = self.compaction_totals
        tokens = self.token_totals
        totals["compaction_count"] += 1
        totals["compaction_tokens_prompt"] += _usage_int(comp_usage, "prompt_tokens")
        totals["compaction_tokens_completion"] += _usage_int(
            comp_usage, "completion_tokens"
        )
        tokens["tokens_prompt"] += _usage_int(comp_usage, "prompt_tokens")
        tokens["tokens_completion"] += _usage_int(comp_usage, "completion_tokens")
        tokens["tokens_cached"] += _usage_int(comp_usage, "cached_tokens")
        tokens["tokens_cache_write"] += _usage_int(comp_usage, "cache_write_tokens")
        self._account_model_cost(comp_usage)

    def account_usage(self, resp):
        usage = resp.usage
        tokens = self.token_totals
        tokens["tokens_prompt"] += int(usage.prompt_tokens or 0)
        tokens["tokens_completion"] += int(usage.completion_tokens or 0)
        tokens["tokens_cached"] += int(getattr(usage, "cached_tokens", 0) or 0)
        tokens["tokens_cache_write"] += int(
            getattr(usage, "cache_write_tokens", 0) or 0
        )
        self._account_model_cost(usage)

    def _account_model_cost(self, usage):
        ep = self.ep
        cap = ep.seat_model_budget_usd
        if cap is None or getattr(self, "scripted_seat", False) or self.seat is not None:
            return
        args = ep.args
        self.model_cost_usd += seat_model_call_cost(
            usage, model=args.model, basis=ep.seat_model_budget_basis,
            price_in=getattr(args, "seat_model_budget_price_in_per_mtok", None),
            price_out=getattr(args, "seat_model_budget_price_out_per_mtok", None),
        )
        if self.model_cost_usd >= cap:
            self.model_budget_exhausted = True
            ep.mark_seat_model_budget_exhausted(self.agent_id)

    def log_model_budget_stop(self, response, inference_wall_ms, request_retries):
        self.log_control_event(
            "seat_model_budget_exhausted",
            action_name="provider_response",
            wall_clock_ms=inference_wall_ms,
            inference_wall_ms=round(inference_wall_ms, 1),
            provider_response_id=response.provider_response_id,
            served_model=response.served_model,
            tokens_prompt=response.usage.prompt_tokens,
            tokens_completion=response.usage.completion_tokens,
            request_retries=request_retries,
            model_response=True,
            provider_extra={
                **cache_telemetry(response),
                "seat_model_budget_usd": self.ep.seat_model_budget_usd,
                "seat_model_cost_usd": self.model_cost_usd,
            },
        )

    def account_response_after_terminal(self, response, inference_wall_ms, request_retries):
        # A completed response still incurred tokens when its latency window
        # ended the simulation. Record it even when no seat cost cap was set.
        self.account_usage(response)
        # Supply-screen auditors reconstruct even an undelivered decision from
        # its public inputs. Keep the actual tool and cap in this profile only.
        surface = (self.ep.args.provider == "fake"
                   and self.ep.args.fake_policy in PUBLIC_INPUT_POLICIES)
        call = response.tool_calls[0] if surface and len(response.tool_calls) == 1 else None
        self.log_control_event(
            "response_after_terminal",
            action_name=call.function.name if call else "provider_response",
            tool_call_json=call.function.arguments if call else None,
            wall_clock_ms=inference_wall_ms,
            inference_wall_ms=round(inference_wall_ms, 1),
            provider_response_id=response.provider_response_id,
            served_model=response.served_model,
            tokens_prompt=response.usage.prompt_tokens,
            tokens_completion=response.usage.completion_tokens,
            request_retries=request_retries,
            model_response=True,
            consume_step=False,
            provider_extra={
                **cache_telemetry(response),
                **({"max_output_tokens": response.max_output_tokens} if surface else {}),
            },
        )

    def take_clock_billed(self):
        billed = self.clock_bill_pending
        self.clock_bill_pending = False
        return billed

    def apply_latency_replay(self, inference_wall_ms):
        """Bill one completed provider request window to the clock.

        Under the injected-latency arm the measured window is replaced by
        a draw from the pool (the measured value is still recorded as
        inference_wall_ms); every other arm bills the measured window.
        Centralized: the shared paused sim advances now. Per-agent: the
        ticks are charged to this agent (pending_charge) and the scheduler
        delays its landing by them; the sim does not move here.
        """
        ep = self.ep
        args = ep.args
        self.last_latency_advanced_ticks = 0
        self.last_injected_latency_ms = None
        self.last_clock_input = None
        if ep.latency_replay_rate is None:
            return 0
        self.clock_bill_pending = True
        if getattr(self, "scripted_seat", False) and self.injected_sampler is None:
            # Measured wall time only; an injected draw is seeded and stays.
            if getattr(args, "sample_model_latency_only", False):
                self.clock_bill_pending = False
            return 0
        if self.injected_sampler is not None:
            self.last_injected_latency_ms = float(self.injected_sampler())
            elapsed_seconds = max(0.0, self.last_injected_latency_ms / 1000.0)
        else:
            elapsed_seconds = max(0.0, float(inference_wall_ms) / 1000.0)
        elapsed_seconds += max(0.0, float(args.injected_delay))
        carry_before = self.latency_tick_carry
        ticks, self.latency_tick_carry = latency_replay_ticks(
            elapsed_seconds,
            float(ep.latency_replay_rate),
            self.latency_tick_carry,
        )
        self.last_clock_input = {
            "measured_ms": float(inference_wall_ms),
            "applied_ms": (self.last_injected_latency_ms if self.injected_sampler is not None
                           else float(inference_wall_ms)),
            "added_delay_ms": max(0.0, float(args.injected_delay)) * 1000,
            "rate_hz": float(ep.latency_replay_rate),
            "carry_before": carry_before, "carry_after": self.latency_tick_carry,
            "charged_ticks": ticks, "requested_ticks": ticks,
            "terminal_clipped": False, "sampled": self.injected_sampler is not None,
        }
        if self.per_agent:
            self.pending_charge += ticks
            self.last_latency_advanced_ticks = ticks
            self.latency_replay_total_ticks += ticks
            return ticks
        env = ep.env
        remaining = ticks
        while remaining > 0 and not ep.finished:
            chunk = min(remaining, 1000)
            clock_result = env.advance_ticks(AdvanceTicksParams(
                ticks=chunk,
                agent_id=0,
            ))
            metadata = clock_result.metadata or {}
            advanced = int(metadata.get("advanced_ticks", 0) or 0)
            self.last_latency_advanced_ticks += advanced
            self.latency_replay_total_ticks += advanced
            ep.last_tick = int(metadata.get("tick_after", ep.last_tick) or ep.last_tick)
            ep.finished = bool(clock_result.finished)
            if advanced <= 0:
                break
            remaining -= advanced
        self.last_clock_input["charged_ticks"] = self.last_latency_advanced_ticks
        self.last_clock_input["terminal_clipped"] = bool(ep.finished and remaining > 0)
        return self.last_latency_advanced_ticks

    def log_control_event(
        self,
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
        agent_id=None,
    ):
        ep = self.ep
        args = ep.args
        billed = self.take_clock_billed() if clock_billed is None else bool(clock_billed)
        if clock_billed is not None and billed:
            self.take_clock_billed()
        final_tick = ep.last_tick if tick_after is None else int(tick_after)
        self.write_row(
            step=self.step,
            tick_before=ep.last_tick,
            tick_after=final_tick,
            action_name=action_name,
            agent_id=self.row_agent_id if agent_id is None else agent_id,
            tokens_prompt=tokens_prompt,
            tokens_completion=tokens_completion,
            context_messages=len(self.ctx.get_messages()),
            context_est_tokens=self.ctx._total_tokens(),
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
                ep.current_buffer_snapshot()
                if action_result != "infrastructure_error"
                else None
            ),
            final_corruption_state=(
                ep.current_corruption_state()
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
                    args.reasoning_effort if ep.instrument_like else None
                ),
                "conversation_reset": False,
                "dispatched": False,
                "model_response": model_response,
                "tool_metadata": None,
                "latency_replay_rate": ep.latency_replay_rate,
                "clock_billed": billed,
                "latency_advanced_ticks": (
                    self.last_latency_advanced_ticks if billed else 0
                ),
                "injected_latency_ms": (
                    self.last_injected_latency_ms if billed else None
                ),
                **(provider_extra or {}),
            },
        )
        if consume_step:
            self.step += 1

    def _row_common(self, turn):
        """Row fields every tool-result row of one turn shares."""
        args = self.ep.args
        return dict(
            tokens_prompt=turn.tokens_prompt,
            tokens_completion=turn.tokens_completion,
            context_messages=len(turn.api_messages),
            model=args.model,
            config=args.config,
            seed=args.seed,
            prompt_variant=args.prompt_variant,
            synchronous=args.synchronous,
            condition_id=args.condition_id,
        )

    # -- one model turn --

    def decide(self, *, check_wall_budget=True):
        """Run one model turn. Returns a Turn."""
        ep = self.ep
        args = ep.args
        env = ep.env
        ctx = self.ctx
        model_provider = self.provider
        self.pending_charge = 0
        self.decision_timing = DecisionTiming()
        wall_start = ep.wall_start
        wall_budget = ep.wall_budget
        if (
            ep.seat_model_budget_usd == 0
            and not getattr(self, "scripted_seat", False)
            and self.seat is None
        ):
            ep.mark_seat_model_budget_exhausted(self.agent_id)
            self.model_budget_exhausted = True
            self.log_control_event(
                "seat_model_budget_exhausted", action_name="provider_request",
                provider_extra={"seat_model_budget_usd": 0.0, "seat_model_cost_usd": 0.0},
            )
            return Turn("break")
        if check_wall_budget:
            # Check wall-clock budget
            elapsed = time.monotonic() - wall_start
            if wall_budget and elapsed >= wall_budget:
                print(f"\n  Wall-clock budget reached ({wall_budget}s)")
                ep.mark_wall_budget_exhausted()
                # Capture final state
                for aid in range(env._agent_count):
                    env.observe(ObserveParams(agent_id=aid))
                return Turn("break")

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
                ep.mark_wall_budget_exhausted()
                # #276: bill any latency accrued this step (e.g. a prior
                # truncation retry) before the wall-budget break, matching
                # the provider_failure/infrastructure_error exits. When no
                # request went out this step there is nothing to bill and
                # the injected arm must not consume a draw.
                if request_issued:
                    self.apply_latency_replay(
                        (time.monotonic() - inference_wall_start) * 1000
                    )
                break
            try:
                request_issued = True
                response = self.decision_timing.call(model_provider.complete,
                    api_messages,
                    self.tools,
                    timeout_seconds=call_timeout,
                    max_output_tokens=output_limit,
                )
                if (response.output_status == "incomplete"
                        and getattr(args, "request_allowance_usd", None) is not None):
                    # Source probes stop on truncation. Account the completed
                    # response and any summary below before rejecting the cell;
                    # never spend a second request on an automatic output retry.
                    # ProviderResponse is frozen, but its metadata dictionary
                    # belongs to this response and is mutable.
                    if response.request_meta is None:
                        from dataclasses import replace
                        response = replace(response, request_meta={})
                    response.request_meta["request_allowance_error"] = (
                        "incomplete response in request-allowance probe")
                elif response.output_status == "incomplete":
                    incomplete = response
                    if (
                        incomplete.incomplete_reason == "max_output_tokens"
                        and output_cap_retries < 1
                    ):
                        self.account_usage(incomplete)
                        if self.model_budget_exhausted:
                            elapsed_ms = (time.monotonic() - inference_wall_start) * 1000
                            self.apply_latency_replay(elapsed_ms)
                            self.log_model_budget_stop(incomplete, elapsed_ms, request_retries)
                            return Turn("break")
                        output_cap_retries += 1
                        self.output_cap_retries_total += 1
                        self.log_control_event(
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
                    self.account_usage(incomplete)
                    if self.model_budget_exhausted:
                        elapsed_ms = (time.monotonic() - inference_wall_start) * 1000
                        self.apply_latency_replay(elapsed_ms)
                        self.log_model_budget_stop(incomplete, elapsed_ms, request_retries)
                        return Turn("break")
                    ep.record_error(
                        "provider_error",
                        "incomplete provider response: "
                        f"{incomplete.incomplete_reason or 'unknown'}",
                        agent_id=self.agent_id,
                    )
                    self.log_control_event(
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
                    self.apply_latency_replay(
                        (time.monotonic() - inference_wall_start) * 1000
                    )
                    break
            except ProviderAllowanceExhausted as exc:
                # A completed summary remains a real, separately billed response.
                response = ProviderResponse(content="", tool_calls=[], usage=Usage(),
                    output_status="request_allowance_exhausted",
                    request_meta=exc.compaction_meta or {"request_allowance_error": str(exc)},
                    compaction_usage=exc.compaction_usage,
                    compaction_summary=exc.compaction_summary)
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
                    self.decision_timing.sleep(delay, sleeper=time.sleep)
                    inference_wall_start = time.monotonic()
                    continue
                if time.monotonic() - wall_start >= wall_budget:
                    ep.mark_wall_budget_exhausted()
                    self.log_control_event(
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
                ep.record_error(
                    "provider_error", f"{type(e).__name__}: {e}",
                    agent_id=self.agent_id,
                )
                self.log_control_event(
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
                ep.record_error(
                    "infrastructure_error", f"{type(e).__name__}: {e}",
                    agent_id=self.agent_id,
                )
                print(f"  Provider adapter infrastructure error: {e}")
                inference_wall_ms = (
                    time.monotonic() - inference_wall_start
                ) * 1000
                self.apply_latency_replay(inference_wall_ms)
                self.log_control_event(
                    "infrastructure_error",
                    action_name="provider_request",
                    wall_clock_ms=inference_wall_ms,
                    inference_wall_ms=round(inference_wall_ms, 1),
                    request_retries=request_retries,
                )
                request_event_logged = True
                break
        if response is None:
            if ep.provider_error:
                return Turn("break")
            if ep.infrastructure_error:
                return Turn("break")
            if ep.wall_budget_exhausted and not request_event_logged:
                self.log_control_event(
                    "wall_budget_exhausted",
                    action_name="provider_request",
                    request_retries=request_retries,
                )
                return Turn("break")
            time.sleep(1)
            return Turn("continue")
        inference_wall_ms = (time.monotonic() - inference_wall_start) * 1000
        comp_usage = getattr(response, "compaction_usage", None)
        comp_meta = getattr(response, "request_meta", None) or {}
        allowance_stop = response.output_status == "request_allowance_exhausted"
        allowance_error = comp_meta.get("request_allowance_error")
        if comp_meta.get("compaction_index") is not None:
            # A context compaction ran inside this request: its summary
            # call is billed on its own row (agent_id -1 on the centralized
            # controller, the scientist's id per agent; no step), and its
            # wall time is billed to the replay clock separately from the
            # turn's own window so the two are never double counted. The
            # row is written even when the summary call failed (usage is
            # then None and the tokens are zero) so the compaction count
            # and the failure count stay truthful.
            comp_wall = comp_meta.get("compaction_wall_ms")
            if getattr(args, "capture_sdk_requests", False) and comp_meta.get("compaction_wall_ns") is not None:
                comp_wall = comp_meta["compaction_wall_ns"] / 1e6
            snapshot_msg = ctx.snapshot_provider() if ctx.snapshot_provider else None
            self.account_compaction(comp_usage)
            summary_text = getattr(response, "compaction_summary", None)
            if summary_failed(comp_meta, summary_text):
                self.compaction_totals["compaction_summary_failures"] += 1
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
                elif ep.latency_replay_rate is not None:
                    self.apply_latency_replay(comp_wall)
                    comp_billed = True
            self.log_control_event(
                "compaction",
                action_name="compaction",
                served_model=comp_meta.get("summary_served_model"),
                wall_clock_ms=float(comp_wall or 0.0),
                provider_response_id=comp_meta.get("summary_response_id"),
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
                    **({"request_allowance": comp_meta.get("summary_request_allowance"),
                        "request_allowance_error": comp_meta.get("summary_request_allowance_error")}
                       if getattr(args, "request_allowance_usd", None) is not None else {}),
                    **({key: comp_meta.get("summary_" + key) for key in SDK_CAPTURE_FIELDS}
                       if getattr(args, "capture_sdk_requests", False) else {}),
                    **({"compaction_wall_ns": comp_meta.get("compaction_wall_ns")}
                       if getattr(args, "capture_sdk_requests", False) else {}),
                },
            )
            if ep.finished and not (allowance_stop or allowance_error):
                self.account_response_after_terminal(
                    response, inference_wall_ms, request_retries
                )
                return Turn("break")
        if allowance_stop:
            if allowance_error == "conservative request allowance exhausted before provider call":
                ep.mark_seat_model_budget_exhausted(self.agent_id)
            else:
                ep.record_error("infrastructure_error", allowance_error or "request allowance refused", agent_id=self.agent_id)
            self.model_budget_exhausted = True
            self.log_control_event("request_allowance_exhausted", action_name="provider_request",
                clock_billed=False, provider_extra={"request_allowance_error": allowance_error,
                                                   "request_allowance": comp_meta.get("request_allowance"),
                    **({key: comp_meta.get(key) for key in SDK_CAPTURE_FIELDS}
                       if getattr(args, "capture_sdk_requests", False) else {})})
            return Turn("break")
        self.apply_latency_replay(inference_wall_ms)
        if allowance_error:
            self.account_usage(response)
            ep.record_error("infrastructure_error", allowance_error, agent_id=self.agent_id)
            self.log_control_event("request_allowance_contract_failure", action_name="provider_response",
                served_model=response.served_model, provider_response_id=response.provider_response_id,
                tokens_prompt=response.usage.prompt_tokens, tokens_completion=response.usage.completion_tokens,
                model_response=True, provider_extra={"request_allowance_error": allowance_error,
                                                   **cache_telemetry(response)})
            return Turn("break")
        if ep.finished:
            self.account_response_after_terminal(
                response, inference_wall_ms, request_retries
            )
            return Turn("break")
        served_model = response.served_model
        api_model = ep.api_model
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
            self.account_usage(response)
            ep.record_error(
                "infrastructure_error",
                "served model mismatch: "
                f"{served_model!r} != {api_model!r}",
                agent_id=self.agent_id,
            )
            self.log_control_event(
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
            return Turn("break")
        if time.monotonic() - wall_start >= wall_budget:
            self.account_usage(response)
            ep.mark_wall_budget_exhausted()
            self.log_control_event(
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
            return Turn("break")

        assistant_msg = response

        # Extract token usage from response
        usage = response.usage
        tokens_prompt = usage.prompt_tokens
        tokens_completion = usage.completion_tokens
        self.account_usage(response)
        if self.model_budget_exhausted:
            self.log_model_budget_stop(response, inference_wall_ms, request_retries)
            return Turn("break")
        provider_extra = {
            "provider": args.provider,
            "decision_timing": self.decision_timing.snapshot(),
            "clock_input": self.last_clock_input,
            "provider_response_id": response.provider_response_id,
            "served_model": served_model,
            "inference_wall_ms": round(inference_wall_ms, 1),
            "reasoning_tokens": usage.reasoning_tokens,
            "request_retries": request_retries,
            "reasoning_effort": (
                args.reasoning_effort if ep.instrument_like else None
            ),
            "conversation_reset": response.conversation_reset,
            "model_response": True,
            "latency_replay_rate": ep.latency_replay_rate,
            "clock_billed": True if self.take_clock_billed() else False,
            "latency_advanced_ticks": self.last_latency_advanced_ticks,
            "injected_latency_ms": self.last_injected_latency_ms,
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
                self.log_control_event(
                    "extra_tool_call",
                    clock_billed=False,
                    action_name=extra_call.function.name,
                    wall_clock_ms=inference_wall_ms,
                    tool_call_json=extra_call.function.arguments,
                    provider_response_id=response.provider_response_id,
                    served_model=served_model,
                    inference_wall_ms=round(inference_wall_ms, 1),
                    # The response's tokens are billed once, on the turn's
                    # own row. Repeating them here made trace_token_totals
                    # count the prompt again per extra call, as uncached
                    # input with no cache fields (found 2026-09-24 on Claude
                    # Opus 5.5, which issues parallel tool calls).
                    tokens_prompt=0,
                    tokens_completion=0,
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
                print(f"  [{self.step}] LLM thinking: {text[:120]}")
            ctx.add_message({"role": "assistant", "content": text})
            ctx.add_message({
                "role": "user",
                "content": "Please choose a tool to call.",
            })
            step_wall_ms = (time.monotonic() - step_wall_start) * 1000
            self.write_row(
                step=self.step, tick_before=ep.last_tick, tick_after=ep.last_tick,
                action_name="thinking",
                agent_id=self.row_agent_id, tokens_prompt=tokens_prompt,
                tokens_completion=tokens_completion,
                context_messages=len(api_messages),
                context_est_tokens=ctx._total_tokens(),
                action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                tool_call_json=None, llm_reasoning=text[:200],
                reward=0.0, model=args.model, config=args.config,
                seed=args.seed, prompt_variant=args.prompt_variant,
                synchronous=args.synchronous, condition_id=args.condition_id,
                action_result="no_tool_call", terminal=False,
                buffer_snapshot=ep.current_buffer_snapshot(),
                final_corruption_state=ep.current_corruption_state(),
                extra={
                    **provider_extra,
                    "dispatched": False,
                    "tool_metadata": None,
                },
            )
            self.step += 1
            return Turn("continue")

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

        if ep.assigned_latency_ticks is not None:
            charge = self.assigned_charge(assistant_msg.tool_calls[0])
            provider_extra["assigned_latency_ticks"] = int(ep.assigned_latency_ticks)
            provider_extra["assigned_charge_ticks"] = charge
            provider_extra["decided_tick"] = (
                int(ep.last_tick) if self.per_agent else current_sim_tick(env)
            )
            if charge:
                if self.per_agent:
                    self.pending_charge += charge
                else:
                    self._advance_shared_clock(charge)
                self.latency_replay_total_ticks += charge

        if self.seat is not None:
            # A human seat (human_seat.SeatSession): the turn's source, wall
            # time, the view on screen, and the decided and landing ticks.
            provider_extra.update(self.seat.trace_fields(
                decided_tick=int(ep.last_tick), charge=int(self.pending_charge),
            ))

        return Turn(
            "act",
            assistant_msg=assistant_msg,
            provider_extra=provider_extra,
            tokens_prompt=tokens_prompt,
            tokens_completion=tokens_completion,
            api_messages=api_messages,
            step_wall_start=step_wall_start,
            inference_wall_ms=inference_wall_ms,
        )

    def assigned_charge(self, tc):
        """Ticks the matched-cadence clock charges this tool call: exactly
        --assigned-latency-ticks for a call that sends a command (an action
        tool or send_message) and 0 for every other turn, including a call
        the runner will refuse before sending (malformed arguments, an
        undeclared tool, parameters that fail validation, an unknown zone, a
        message that fails its checks). A call that passes these checks and
        is still rejected by the simulator when it lands has been charged."""
        name = tc.function.name
        if name not in COMMAND_TOOLS or name not in self.active_tool_names:
            return 0
        try:
            args = json.loads(tc.function.arguments)
        except (TypeError, ValueError):
            return 0
        if not isinstance(args, dict):
            return 0
        ep = self.ep
        env = ep.env
        if self.agent_id is not None:
            args["agent_id"] = self.agent_id
        try:
            params = _COMMAND_PARAM_MODELS[name](**args)
        except (TypeError, ValueError, ValidationError):
            return 0
        agent_count = int(getattr(env, "_agent_count", 0) or 0)
        agent_id = getattr(params, "agent_id", None)
        if agent_id is None or not 0 <= int(agent_id) < max(agent_count, 1):
            return 0
        info = getattr(env, "episode_info", None) or {}
        zones = {int(z.get("zone_id")) for z in info.get("zones") or []}
        if name == "move_to" and params.target_zone is not None:
            if int(params.target_zone) not in zones:
                return 0
        if name == "send_message":
            bridge = getattr(env, "bridge", None)
            latest = (bridge.get_latest_observation(int(agent_id)) if bridge else None) or {}
            budget = (
                ((latest.get("available_actions") or {}).get("can_send_message") or {})
                .get("bandwidth_remaining", 0)
            )
            try:
                plan_message(
                    params, episode_info=info, agent_count=agent_count,
                    tick=int(latest.get("tick", 0) or 0),
                    bandwidth_remaining=budget,
                )
            except ValueError:
                return 0
        if name == "interact":
            bridge = getattr(env, "bridge", None)
            latest = (bridge.get_latest_observation(int(agent_id)) if bridge else None) or {}
            offers = ((latest.get("available_actions") or {}).get("can_interact") or [])
            if not any(
                offer.get("interaction_id") == params.interaction_id
                and offer.get("available") is True
                for offer in offers
                if isinstance(offer, dict)
            ):
                return 0
        if name == "set_team_marker":
            bridge = getattr(env, "bridge", None)
            latest = (bridge.get_latest_observation(int(agent_id)) if bridge else None) or {}
            if not (latest.get("available_actions") or {}).get("can_set_team_marker"):
                return 0
            if not params.text.strip() or len(params.text.encode("utf-8")) > 64:
                return 0
        if name == "publish_route":
            bridge = getattr(env, "bridge", None)
            latest = (bridge.get_latest_observation(int(agent_id)) if bridge else None) or {}
            offered = (latest.get("available_actions") or {}).get("can_publish_route") or []
            if params.route_id not in offered:
                return 0
        if name in {"claim_team_task", "release_team_task"}:
            bridge = getattr(env, "bridge", None)
            latest = (bridge.get_latest_observation(int(agent_id)) if bridge else None) or {}
            row = next((row for row in latest.get("team_markers") or []
                        if row.get("owner") == params.owner), None)
            if row is None:
                return 0
            if row.get("updated_tick") != params.updated_tick:
                return 0
            if name == "claim_team_task" and row.get("text") != params.text:
                return 0
            if name == "claim_team_task" and row.get("claimed_by") is not None:
                return 0
            if name == "release_team_task" and row.get("claimed_by") != agent_id:
                return 0
        return int(ep.assigned_latency_ticks)

    def _advance_shared_clock(self, ticks):
        """Advance the shared paused sim by ticks (centralized clocks)."""
        ep = self.ep
        env = ep.env
        remaining = int(ticks)
        advanced_total = 0
        while remaining > 0 and not ep.finished:
            chunk = min(remaining, 1000)
            clock_result = env.advance_ticks(AdvanceTicksParams(
                ticks=chunk,
                agent_id=0,
            ))
            metadata = clock_result.metadata or {}
            advanced = int(metadata.get("advanced_ticks", 0) or 0)
            advanced_total += advanced
            ep.last_tick = int(metadata.get("tick_after", ep.last_tick) or ep.last_tick)
            ep.finished = bool(clock_result.finished)
            if advanced <= 0:
                break
            remaining -= advanced
        tracker = getattr(env, "fog_tracker", None)
        if tracker is not None and advanced_total and not ep.finished:
            tracker.sync(ep.last_tick)
        return advanced_total

    def log_wake_on_message(self, tick, ticks_cut, call):
        """The wake_on_message control row: the scientist, the tick it woke,
        the waiting call a message cut short and the ticks cut (the ticks
        left to its scheduled wake for advance_ticks, to its cap for
        wait_for). It consumes no step."""
        self.woken_by_message = True
        self.log_control_event(
            "wake_on_message",
            action_name="wake_on_message",
            clock_billed=False,
            consume_step=False,
            tick_after=int(tick),
            provider_extra={
                "scientist": self.row_agent_id,
                "tick": int(tick),
                "ticks_cut": int(ticks_cut),
                "waiting_call": call,
            },
        )

    def log_wake_on_quarantine(self, tick, ticks_cut, call, reason):
        """The wake_on_quarantine control row (P4): the scientist, the tick
        it woke, the event (quarantine_filed, quarantine_started or
        quarantine_ended), the waiting call cut short and the ticks cut. It
        consumes no step."""
        self.log_control_event(
            "wake_on_quarantine",
            action_name="wake_on_quarantine",
            clock_billed=False,
            consume_step=False,
            tick_after=int(tick),
            provider_extra={
                "scientist": self.row_agent_id,
                "tick": int(tick),
                "event": reason,
                "ticks_cut": int(ticks_cut),
                "waiting_call": call,
            },
        )

    def log_wake_on_threat(self, tick, ticks_cut, call, reason):
        """The wake_on_threat control row (P3): the scientist, the tick it
        woke, the threat (targeted, leviathan_seen or repel_completed), the
        waiting call cut short and the ticks cut. It consumes no step."""
        self.woken_by_threat = reason or "threat"
        self.log_control_event(
            "wake_on_threat",
            action_name="wake_on_threat",
            clock_billed=False,
            consume_step=False,
            tick_after=int(tick),
            provider_extra={
                "scientist": self.row_agent_id,
                "tick": int(tick),
                "threat": reason,
                "ticks_cut": int(ticks_cut),
                "waiting_call": call,
            },
        )

    # -- tool results --

    def _tool_text_row(self, turn, tc, name, agent_id, action_result, content, *, extra=None):
        """A row for a tool call that did not reach the sim: the model gets
        content back as the tool result (an error or a rejection)."""
        ep = self.ep
        self.ctx.add_message({
            "role": "tool",
            "tool_call_id": tc.id,
            "content": content,
        })
        self.provider.record_tool_output(tc.id, content)
        self._row_written_for(turn)
        step_wall_ms = (time.monotonic() - turn.step_wall_start) * 1000
        self.write_row(
            step=self.step, tick_before=ep.last_tick, tick_after=ep.last_tick,
            action_name=name,
            agent_id=agent_id,
            context_est_tokens=self.ctx._total_tokens(),
            action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
            tool_call_json=tc.function.arguments,
            llm_reasoning=turn.assistant_msg.content or "",
            reward=0.0,
            action_result=action_result, terminal=False,
            buffer_snapshot=ep.current_buffer_snapshot(),
            final_corruption_state=ep.current_corruption_state(),
            extra={
                **turn.provider_extra,
                "dispatched": False,
                "tool_metadata": None,
                **(extra or {}),
                "tool_result_content": content,
                "tool_result_chars": len(content),
            },
            **self._row_common(turn),
        )
        self.step += 1

    def record_tool_result(self, turn, tc, name, tool_args, result, text):
        """Record a tool call whose result came back from the environment:
        reward, tick bookkeeping, the realized-cadence dispatch tick, the JSON
        observation the model receives, and the trace row. Returns "break"
        on a core observation overflow (#277), else None."""
        ep = self.ep
        env = ep.env
        ctx = self.ctx
        reward = result.reward or 0.0
        ep.total_reward += reward
        ep.finished = result.finished

        agent_id = tool_args.get("agent_id", -1)
        summary = text[:100] if len(text) > 100 else text
        summary_line = summary.split("\n")[0]
        print(
            f"  [{self.step}] {name}(agent={agent_id}) "
            f"-> {summary_line} | reward={reward:.3f}"
        )

        # Update rolling summary with action outcome
        metadata = result.metadata or {}
        last_tick = ep.last_tick
        tick_before = metadata.get("tick_before", last_tick)
        tick = metadata.get("tick_after", last_tick)
        if tick == last_tick:
            # Fall back to parsing the observation text when metadata is absent.
            for line in text.split("\n"):
                match = re.match(r"== Tick (\d+)\b", line.strip())
                if match:
                    tick = int(match.group(1))
                    break
        if not self.per_agent:
            ep.last_tick = tick
        # Per agent, the runner owns the shared tick (PerAgentRunner): one
        # scientist's observation can trail another's by a tick while the
        # bridge drains, so a row's tick never moves the clock.
        action_result = metadata.get("action_result") or (
            "tool_error" if metadata.get("error") else "finished" if ep.finished else "ok")
        has_dispatch_ticks = all(type(metadata.get(key)) is int
                                 for key in ("tick_before", "tick_after"))
        # Preflight errors are tool replies, not world actions or observations.
        # A simulator rejection has actual dispatch ticks and stays replayable.
        preflight_refusal = not ep.finished and not has_dispatch_ticks and (
            name in COMMAND_TOOLS or bool(metadata.get("error")))
        if preflight_refusal and not metadata.get("action_result"):
            action_result = "tool_error"
        dispatched = not preflight_refusal and not terminal_reply_without_dispatch(
            metadata, tick_before, tick, action_result)
        trace_metadata = {
            **metadata,
            "action_result": action_result,
            "action_type": name,
            "acting_agent_id": agent_id,
        }
        if not preflight_refusal:
            trace_metadata.update(tick_before=tick_before, tick_after=tick)
        ctx.summary.update(self.step, tick, name, agent_id, summary_line)

        # Record the dispatch tick for realized-cadence measurement
        # (S4, #209). Only real actions dispatched to the sim count:
        # observe/get_rules are free, and malformed commands (e.g. an
        # invalid move target) return without tick metadata and never
        # reach send_action, so both are excluded. tick_before is the
        # tick at which the action was issued (the dispatch instant),
        # mirroring LatencyGate.on_dispatch(cur_tick).
        if (
            name in COMMAND_TOOLS
            and dispatched
            and metadata.get("tick_after") is not None
        ):
            self.dispatch_ticks.append(tick_before)

        # Context-aware char budget (inverse of the token estimate).
        available_tokens = ctx.available_budget_for_content()
        render_info = {}
        if name in _OBSERVATION_TOOLS:
            # Structured JSON observation (S3, #208). JSON is denser
            # than the old prose, so give it a slightly wider floor;
            # overflow is trimmed structurally so the payload is always
            # valid JSON (never a mid-JSON string slice).
            json_char_limit = PRIMARY_OBSERVATION_CHAR_LIMIT
            if preflight_refusal and metadata.get("error") == "agent_id_out_of_range":
                content = json.dumps({
                    "error": metadata.get("error") or action_result,
                    "message": text[:1200],
                    "acting_agent_id": agent_id,
                })
            else:
                content = _observation_json_content(
                    env, agent_id, metadata, json_char_limit,
                    drop_mechanics=ep.mechanics_in_system_prompt,
                    outcome_currency=ep.outcome_currency,
                    render_info=render_info,
                    world_details=getattr(ep.args, "world_details", False),
                    world_geometry=getattr(ep.args, "world_geometry", False),
                )
            parsed_content = json.loads(content)
            dropped_sections = parsed_content.get("_truncated") or []
            if dropped_sections:
                # #277: dropping an OPTIONAL section (events, messages,
                # mechanics, visible_routes, team, world, visible_fauna,
                # or the available_actions detail) is graded degradation,
                # not a failure. Record it and continue; the model still
                # gets a valid observation with its core intact. This
                # preserves the #237 drop-order intent instead of making
                # the loss of the least-important section fatal.
                ep.add_sections_dropped(len(dropped_sections))
                self.log_control_event(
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
                ep.record_error(
                    "observation_contract_overflow",
                    "primary observation core exceeded contract budget "
                    f"({len(content)} chars > {json_char_limit})",
                    agent_id=self.agent_id,
                )
                return "break"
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
        self.provider.record_tool_output(tc.id, content)
        self._row_written_for(turn)

        step_wall_ms = (time.monotonic() - turn.step_wall_start) * 1000
        # Fog and messaging fields (docs/reboot/p1_design.md section 4.4):
        # the receipts of a send, the (from, tick, seq) keys of the inbox
        # this row rendered, and the scientist's memory as rendered. Absent
        # when the arm has neither, so those rows are unchanged.
        fog_fields = {}
        if name == "send_message" and "message_receipts" in metadata:
            fog_fields["message_receipts"] = metadata.get("message_receipts") or []
        for key in ("inbox_rendered", "known_nodes", "unseen_zones"):
            if key in render_info:
                fog_fields[key] = render_info[key]
        self.write_row(
            step=self.step, tick_before=tick_before, tick_after=tick, action_name=name,
            agent_id=agent_id,
            context_est_tokens=ctx._total_tokens(),
            action_valid=semantic_action_valid(action_result),
            wall_clock_ms=round(step_wall_ms, 1),
            tool_call_json=tc.function.arguments,
            llm_reasoning=turn.assistant_msg.content or "",
            reward=reward,
            action_result=action_result,
            terminal=False,
            buffer_snapshot=ep.current_buffer_snapshot(),
            final_corruption_state=ep.current_corruption_state(),
            extra={
                **fog_fields,
                **turn.provider_extra,
                "dispatched": dispatched,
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
            **self._row_common(turn),
        )
        self.step += 1
        return None

    def execute_centralized(self, turn):
        """Run the turn's tool call at once (the centralized runner).
        Returns "break" to end the loop, else None."""
        ep = self.ep
        env = ep.env
        for tc in turn.assistant_msg.tool_calls:
            name = tc.function.name
            try:
                tool_args = json.loads(tc.function.arguments)
            except json.JSONDecodeError as e:
                error_text = f"Invalid JSON in tool arguments: {e}"
                print(f"  [{self.step}] {name} -> JSON error")
                self._tool_text_row(
                    turn, tc, name, self.row_agent_id, "invalid_json", error_text,
                )
                continue

            undeclared = name not in self.active_tool_names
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
                print(f"  [{self.step}] {name} -> error: {e}")
                self._tool_text_row(
                    turn, tc, name, tool_args.get("agent_id", -1), "tool_error",
                    error_text,
                    # The same text is the tool result the model receives
                    # (record_tool_output); recorded so the trace shows it
                    # (harness_fixes).
                    extra={"error_text": error_text},
                )
                continue
            except Exception as e:
                ep.record_error(
                    "infrastructure_error",
                    f"tool dispatch {name}: {type(e).__name__}: {e}",
                    agent_id=self.agent_id,
                )
                print(f"  [{self.step}] {ep.infrastructure_error}")
                break

            if result is None:
                self._tool_text_row(
                    turn, tc, name, tool_args.get("agent_id", -1),
                    "undeclared_tool_call" if undeclared else "unknown_tool",
                    text,
                )
                continue

            if self.record_tool_result(turn, tc, name, tool_args, result, text) == "break":
                break
            if ep.finished:
                break

        if ep.infrastructure_error or ep.observation_contract_overflow:
            return "break"

        # Qwen and some other models require a user message after tool
        # results. Add a brief prompt to continue.
        if not ep.finished:
            self.ctx.add_message({
                "role": "user",
                "content": "Continue. Choose your next action.",
            })
        return None

    # -- per-agent landing --

    def _continue_prompt(self):
        if not self.ep.finished:
            self.ctx.add_message({
                "role": "user",
                "content": "Continue. Choose your next action.",
            })

    def land(self, turn):
        """Land this agent's decision at the current tick (per-agent runner).

        Runs with the environment's dispatch batch open. Returns one of
        ("command",), ("pass",), ("wait_ticks", n), ("wait_resolve", cap) or
        ("halt",). A command is queued in the batch and finished by
        finish_command after the batch commits; observe and the clock tools
        are answered when the agent next wakes (wake), so the observation it
        reads is the one it decides on.
        """
        ep = self.ep
        env = ep.env
        self._pending_command = None
        self._deferred = None
        if turn is None or turn.kind != "act":
            return ("pass",)
        if self._undelivered is not None and self._undelivered["turn"] is turn:
            self._undelivered["landed"] = True
        tc = turn.assistant_msg.tool_calls[0]
        name = tc.function.name
        try:
            tool_args = json.loads(tc.function.arguments)
            if not isinstance(tool_args, dict):
                raise json.JSONDecodeError("arguments are not an object", tc.function.arguments, 0)
        except json.JSONDecodeError as e:
            error_text = f"Invalid JSON in tool arguments: {e}"
            print(f"  [{self.row_agent_id}:{self.step}] {name} -> JSON error")
            self._tool_text_row(
                turn, tc, name, self.row_agent_id, "invalid_json", error_text,
            )
            self._continue_prompt()
            return ("pass",)
        if name not in self.active_tool_names:
            text = f"Error: tool {name!r} is not available in this episode."
            self._tool_text_row(
                turn, tc, name, self.row_agent_id, "undeclared_tool_call", text,
            )
            self._continue_prompt()
            return ("pass",)
        # The scientist is fixed by the architecture, never by the model:
        # every call acts on this loop's agent (get_rules ignores it, but
        # its row still names the scientist).
        tool_args["agent_id"] = self.agent_id
        tick_before = ep.last_tick
        try:
            if name == "advance_ticks":
                params = AdvanceTicksParams(**tool_args)
                self._deferred = ("advance_ticks", turn, tc, tool_args, tick_before, None)
                return ("wait_ticks", int(params.ticks))
            if name == "wait_for":
                params = WaitForParams(**tool_args)
                entry_in_flight = agent_in_flight(env, self.agent_id)
                self._deferred = (
                    "wait_for", turn, tc, tool_args, tick_before, entry_in_flight,
                )
                return ("wait_resolve", int(params.max_ticks))
            if name == "observe":
                ObserveParams(**tool_args)
                self._deferred = ("observe", turn, tc, tool_args, tick_before, None)
                return ("pass",)
            result, text = dispatch_tool_call(env, name, tool_args)
        except (TypeError, ValidationError) as e:
            error_text = f"Tool error: {e}"
            print(f"  [{self.row_agent_id}:{self.step}] {name} -> error: {e}")
            self._tool_text_row(
                turn, tc, name, self.agent_id, "tool_error", error_text,
                extra={"error_text": error_text},
            )
            self._continue_prompt()
            return ("pass",)
        except Exception as e:
            ep.record_error(
                "infrastructure_error",
                f"tool dispatch {name}: {type(e).__name__}: {e}",
                agent_id=self.agent_id,
            )
            print(f"  [{self.row_agent_id}:{self.step}] {ep.infrastructure_error}")
            return ("halt",)
        if result is None:
            self._tool_text_row(
                turn, tc, name, self.agent_id, "unknown_tool", text,
            )
            self._continue_prompt()
            return ("pass",)
        if (result.metadata or {}).get("deferred_dispatch"):
            self._pending_command = (turn, tc, name, tool_args)
            return ("command",)
        # Answered without a sim command: get_rules, a server-side
        # rejection (invalid move target, no matching gather node) or the
        # terminal output.
        if self.record_tool_result(turn, tc, name, tool_args, result, text) == "break":
            return ("halt",)
        self._continue_prompt()
        return ("pass",)

    def finish_command(self, result):
        """Record a command's resolved result after its batch committed."""
        turn, tc, name, tool_args = self._pending_command
        self._pending_command = None
        text = result.blocks[0].text if result.blocks else "(no output)"
        outcome = self.record_tool_result(turn, tc, name, tool_args, result, text)
        self._continue_prompt()
        if (outcome != "break" and getattr(self, "scripted_policy_spec", None) == "storage-handoff-collector"
                and name == "store_raw" and (result.metadata or {}).get("action_result") == "success"):
            self.scripted_collector_done = True
        return outcome

    def wake(self):
        """Answer a deferred observe or clock call with the observation at the
        tick the agent wakes on. Returns "break" on an observation overflow."""
        if self._deferred is None:
            return None
        kind, turn, tc, tool_args, tick_before, entry_in_flight = self._deferred
        self._deferred = None
        woken_by_message = self.woken_by_message
        self.woken_by_message = False
        woken_by_threat = self.woken_by_threat
        self.woken_by_threat = None
        env = self.ep.env
        if kind == "observe":
            result, text = dispatch_tool_call(env, "observe", tool_args)
        else:
            if woken_by_message:
                wait_status = "woken_by_message"
            elif woken_by_threat:
                wait_status = "woken_by_threat"
            elif kind == "wait_for":
                if not entry_in_flight:
                    wait_status = "not_in_flight"
                elif env.bridge is not None and env.bridge.episode_finished:
                    wait_status = "episode_finished"
                elif agent_in_flight(env, self.agent_id):
                    wait_status = "max_ticks_reached"
                else:
                    wait_status = "resolved"
            else:
                wait_status = None
            result = env.clock_observation(
                self.agent_id, tick_before, clock_control=kind,
                wait_status=wait_status,
            )
            text = result.blocks[0].text if result.blocks else "(no output)"
        outcome = self.record_tool_result(turn, tc, kind, tool_args, result, text)
        self._continue_prompt()
        return outcome

    def realized_gate(self):
        mean_gap, cv, count = realized_cadence_from_dispatch_ticks(self.dispatch_ticks)
        return {
            "realized_mean_gap": mean_gap,
            "realized_cv": cv,
            "realized_dispatch_count": count,
        }


def agent_in_flight(env, agent_id):
    """True while the agent's latest outcome is a started or pending action."""
    bridge = getattr(env, "bridge", None)
    if bridge is None:
        return False
    obs = bridge.get_latest_observation(agent_id) or {}
    return _in_flight(obs.get("last_action_outcome") or {})


class PerAgentRunner:
    """SchedulerHooks for the per-agent architecture: one AgentLoop per
    scientist on the shared paused sim. See agent_scheduler for the tick
    semantics; this class connects them to the environment and the loops.

    Model calls of agents that decide on the same tick run concurrently in
    threads when parallel is set. They never touch the sim (the latency
    charge is logical), so the tick accounting is the same either way and
    rows are written in agent-id order after the batch.
    """

    def __init__(
        self, episode, loops, *, max_steps, parallel=True,
        max_steps_scope=MAX_STEPS_SCOPE_AGENT,
    ):
        if max_steps_scope not in MAX_STEPS_SCOPES:
            raise ValueError(f"unknown max_steps_scope {max_steps_scope!r}")
        self.ep = episode
        self.loops = loops
        self.max_steps = int(max_steps or 0)
        self.max_steps_scope = max_steps_scope
        self.parallel = bool(parallel) and len(loops) > 1
        # Wake on threat (P3): set by the caller when the arm has it on.
        self.threat_watch = None
        self._threat_reason = {}
        # Wake on quarantine (P4): set by the caller when the arm has it on.
        # It rides on the scheduler's threat check: a quarantine event is
        # one more reason to cut a wait short, logged as its own row.
        self.quarantine_watch = None
        # The human seat's pacer (human_seat.SeatPacer) when a person plays
        # a scientist: it paces the clock's advances for display and sends
        # the seat's views. None leaves every advance as before.
        self.seat_pacer = None
        # The fork hook (fork_resume.ForkController) of a checkpointing
        # source or a resumed branch; None leaves every run as before.
        self.fork = None
        self._pool = None
        if self.parallel:
            from concurrent.futures import ThreadPoolExecutor

            self._pool = ThreadPoolExecutor(max_workers=len(loops))

    def close(self):
        if self._pool is not None:
            self._pool.shutdown(wait=True)
            self._pool = None

    # -- SchedulerHooks --

    def now(self):
        return int(self.ep.last_tick)

    def at_tick(self, now, scheduler):
        """The scheduler's loop-top hook: fork checkpoints, a branch's
        injection and its end tick (fork_resume.ForkController)."""
        if self.fork is None:
            return None
        return self.fork.at_tick(
            now, scheduler, episode=self.ep,
            loops=[self.loops[a] for a in sorted(self.loops)])

    def finished(self):
        ep = self.ep
        return bool(
            ep.finished
            or ep.infrastructure_error
            or ep.observation_contract_overflow
        )

    def await_observations(self, tick, timeout=None):
        """Wait until every scientist's latest observation has reached tick.

        The bridge fills each agent's buffer from the simulator's stream
        independently, and the environment's clock calls wait only for the
        agent they name. Every scientist decides on the same tick, so the
        runner waits for all of them (the episode may end first).

        On the paused clock the real bridge's wait_for_requested_tick waits
        for the observations themselves and raises when they do not come,
        so no scientist is ever read stale (the raise ends the episode as
        an infrastructure error). The bounded loop below is for stand-in
        bridges without it.
        """
        env = self.ep.env
        bridge = getattr(env, "bridge", None)
        if bridge is None:
            return
        waiter = getattr(bridge, "wait_for_requested_tick", None)
        if waiter is not None and getattr(env, "_synchronous", False):
            waiter()
            tracker = getattr(env, "fog_tracker", None)
            if tracker is not None:
                tracker.sync(tick)
            return
        count = int(getattr(env, "_agent_count", 0) or 0)
        deadline = time.monotonic() + (
            timeout if timeout is not None
            else compute_poll_timeout(getattr(env, "_tick_rate", 2.0))
        )
        while time.monotonic() < deadline:
            if bridge.episode_finished:
                break
            ticks = [
                int((bridge.get_latest_observation(a) or {}).get("tick", 0) or 0)
                for a in range(count)
            ]
            if all(t >= tick for t in ticks):
                break
            time.sleep(0.001)
        tracker = getattr(env, "fog_tracker", None)
        if tracker is not None:
            tracker.sync(tick)

    def advance(self, ticks):
        if self.fork is not None:
            # Stop on a checkpoint tick, on every tick while a trigger is
            # armed, and at a branch's end tick. The loop visits the ticks in
            # between with nobody due, so the episode is unchanged.
            limit = self.fork.max_advance(int(self.ep.last_tick))
            if limit is not None:
                ticks = min(int(ticks), int(limit))
        pacer = self.seat_pacer
        if pacer is None:
            return self._advance(ticks)
        # A human seat watches: the same advance in display-sized chunks,
        # each followed by a view and the pace's sleep. Chunking takes the
        # path the unpaced advance takes for every 1000 ticks, so the tick
        # accounting is unchanged (human_seat_design.md finding C1).
        total = 0
        remaining = int(ticks)
        while remaining > 0 and not self.ep.finished:
            chunk = pacer.chunk(remaining)
            advanced = self._advance(chunk)
            total += advanced
            pacer.after_advance(advanced)
            if advanced <= 0:
                break
            remaining -= advanced
        return total

    def _advance(self, ticks):
        ep = self.ep
        env = ep.env
        total = 0
        remaining = int(ticks)
        while remaining > 0 and not ep.finished:
            chunk = min(remaining, 1000)
            result = env.advance_ticks(AdvanceTicksParams(ticks=chunk, agent_id=0))
            metadata = result.metadata or {}
            advanced = int(metadata.get("advanced_ticks", 0) or 0)
            total += advanced
            ep.last_tick = int(metadata.get("tick_after", ep.last_tick) or ep.last_tick)
            ep.finished = bool(result.finished)
            if advanced <= 0:
                break
            remaining -= advanced
        if total > 0 and not ep.finished:
            self.await_observations(ep.last_tick)
        return total

    def in_flight(self, agent_id):
        return agent_in_flight(self.ep.env, agent_id)

    def has_unread(self, agent_id):
        """True when a message delivered to agent_id waits unread (the
        scheduler's wake-on-message check)."""
        tracker = getattr(self.ep.env, "fog_tracker", None)
        return bool(tracker is not None and tracker.has_unread(agent_id))

    def on_message_wake(self, agent_id, tick, ticks_cut, call):
        """A message woke agent_id from a wait: write its wake_on_message
        row and count it."""
        tracker = getattr(self.ep.env, "fog_tracker", None)
        if tracker is not None:
            tracker.note_wake(agent_id, ticks_cut)
        self.loops[agent_id].log_wake_on_message(tick, ticks_cut, call)

    def has_threat(self, agent_id):
        """True when a new threat to agent_id is in its view (the
        scheduler's wake-on-threat check); the reason is kept for the row."""
        watch = self.threat_watch
        quarantine_watch = self.quarantine_watch
        if watch is None and quarantine_watch is None:
            return False
        bridge = getattr(self.ep.env, "bridge", None)
        obs = (bridge.get_latest_observation(agent_id) if bridge is not None else None) or {}
        reason = watch.check(agent_id, obs) if watch is not None else None
        if reason is None and quarantine_watch is not None:
            reason = quarantine_watch.check(agent_id, obs)
        if reason is not None:
            self._threat_reason[int(agent_id)] = reason
        return reason is not None

    def on_threat_wake(self, agent_id, tick, ticks_cut, call):
        """A threat woke agent_id from a wait: write its wake_on_threat row
        and count it."""
        reason = self._threat_reason.pop(int(agent_id), None)
        if reason in QUARANTINE_WAKE_REASONS and self.quarantine_watch is not None:
            self.quarantine_watch.note_wake(agent_id, reason, ticks_cut)
            self.loops[agent_id].log_wake_on_quarantine(tick, ticks_cut, call, reason)
            return
        self.threat_watch.note_wake(agent_id, reason, ticks_cut)
        self.loops[agent_id].log_wake_on_threat(tick, ticks_cut, call, reason)

    def absorb_threats(self, agent_ids):
        """The deciding scientists see the current state: take it as known
        so a threat already in view does not wake them later."""
        bridge = getattr(self.ep.env, "bridge", None)
        if bridge is None:
            return
        for watch in (self.threat_watch, self.quarantine_watch):
            if watch is None:
                continue
            for agent_id in agent_ids:
                watch.absorb(agent_id, bridge.get_latest_observation(agent_id) or {})

    def team_steps_committed(self):
        """Steps the team has used or is committed to: every scientist's
        recorded steps plus one per billed decision whose row is not
        written yet (it lands later and takes its step then)."""
        return sum(
            loop.step + (1 if loop._undelivered is not None else 0)
            for loop in self.loops.values()
        )

    def decide(self, agent_ids, tick):
        ep = self.ep
        all_agent_ids = agent_ids
        decisions = {agent_id: Decision(retire=True) for agent_id in agent_ids
                     if getattr(self.loops[agent_id], "scripted_collector_done", False)}
        agent_ids = [agent_id for agent_id in agent_ids if agent_id not in decisions]
        if not agent_ids:
            return decisions
        # Deferred observe / clock answers first, in agent-id order, with the
        # observation of the tick the agent decides on.
        for agent_id in agent_ids:
            if self.loops[agent_id].wake() == "break":
                return {a: Decision(halt=True) for a in all_agent_ids}
        self.absorb_threats(agent_ids)
        if self.seat_pacer is not None:
            self.seat_pacer.before_decide(agent_ids, tick)
        if ep.wall_budget and ep.wall_elapsed() >= ep.wall_budget:
            print(f"\n  Wall-clock budget reached ({ep.wall_budget}s)")
            ep.mark_wall_budget_exhausted()
            return {a: Decision(halt=True) for a in all_agent_ids}
        deciding = []
        # Team scope: the steps the scientists may still take between them,
        # granted in agent-id order. Steps only grow, so a scientist refused
        # now would be refused on every later tick and is retired.
        team_budget = (
            self.max_steps - self.team_steps_committed()
            if self.max_steps > 0 and self.max_steps_scope == MAX_STEPS_SCOPE_TEAM
            else None
        )
        for agent_id in agent_ids:
            loop = self.loops[agent_id]
            if team_budget is not None:
                if team_budget <= 0:
                    decisions[agent_id] = Decision(retire=True)
                    continue
                team_budget -= 1
            elif self.max_steps > 0 and loop.step >= self.max_steps:
                decisions[agent_id] = Decision(retire=True)
                continue
            deciding.append(loop)
        for loop in deciding:
            loop.buffer_rows = True
        # Every loop's model call runs to completion even when another's
        # raises, so each billed decision is registered below and reaches the
        # trace (as its row at landing, or as a decision_not_landed row from
        # flush_undelivered once the raised error stops the episode).
        # Serially, a failure stops the batch before the next model call.
        turns = []
        failure = None
        try:
            concurrent = self._pool is not None and len(deciding) > 1
            if concurrent:
                futures = [
                    self._pool.submit(loop.decide, check_wall_budget=False)
                    for loop in deciding
                ]
                calls = [future.result for future in futures]
            else:
                calls = [
                    (lambda loop=loop: loop.decide(check_wall_budget=False))
                    for loop in deciding
                ]
            for call in calls:
                if failure is not None and not concurrent:
                    turns.append(None)
                    continue
                try:
                    turns.append(call())
                except Exception as exc:
                    turns.append(None)
                    if failure is None:
                        failure = exc
        finally:
            for loop in deciding:
                loop.buffer_rows = False
                loop.flush_rows()
        for loop, turn in zip(deciding, turns):
            if turn is not None and turn.kind == "act":
                # Billed now, recorded when it lands (or by
                # flush_undelivered if the episode ends first).
                loop._undelivered = {
                    "turn": turn,
                    "decided_tick": int(tick),
                    "land_tick": int(tick) + int(loop.pending_charge),
                }
        if failure is not None:
            raise failure
        halt = False
        for loop, turn in zip(deciding, turns):
            if turn.kind == "break":
                halt = True
                decisions[loop.agent_id] = Decision(halt=True)
            else:
                decisions[loop.agent_id] = Decision(
                    charge_ticks=int(loop.pending_charge),
                    payload=turn if turn.kind == "act" else None,
                )
        if halt:
            for agent_id in agent_ids:
                decisions[agent_id] = Decision(halt=True)
        return decisions

    def flush_undelivered(self, stop_reason):
        """After the scheduler stops, write one decision_not_landed row per
        scientist whose billed decision never got its row, in agent-id
        order, so the trace token sums equal the RESULT_JSON totals.
        Returns the number of rows written."""
        written = 0
        for agent_id in sorted(self.loops):
            if self.loops[agent_id].record_undelivered(stop_reason=stop_reason):
                written += 1
        return written

    def land(self, tick, landings):
        ep = self.ep
        env = ep.env
        results = {}
        commands = []
        env.begin_dispatch_batch()
        try:
            for landing in landings:
                loop = self.loops[landing.agent_id]
                outcome = loop.land(landing.decision.payload)
                kind = outcome[0]
                if kind == "command":
                    commands.append(loop)
                    results[landing.agent_id] = Next.command()
                elif kind == "wait_ticks":
                    results[landing.agent_id] = Next.wait_ticks(outcome[1])
                elif kind == "wait_resolve":
                    results[landing.agent_id] = Next.wait_resolve(outcome[1])
                elif kind == "halt":
                    results[landing.agent_id] = Next.halt()
                else:
                    results[landing.agent_id] = Next.pass_()
            if any(r.kind == "halt" for r in results.values()):
                env.abort_dispatch_batch()
                return {l.agent_id: Next.halt() for l in landings}
            try:
                outputs = env.commit_dispatch_batch()
            except Exception as e:
                ep.record_error(
                    "infrastructure_error",
                    f"batch dispatch: {type(e).__name__}: {e}",
                )
                print(f"  {ep.infrastructure_error}")
                return {l.agent_id: Next.halt() for l in landings}
        finally:
            if env._dispatch_batch is not None:
                env.abort_dispatch_batch()
        if len(outputs) != len(commands):
            ep.record_error(
                "infrastructure_error",
                f"batch dispatch returned {len(outputs)} results for "
                f"{len(commands)} commands",
            )
            return {l.agent_id: Next.halt() for l in landings}
        halted = False
        for loop, output in zip(commands, outputs):
            if loop.finish_command(output) == "break":
                halted = True
        if commands and not ep.finished:
            ep.last_tick = tick + 1
            self.await_observations(ep.last_tick)
            if self.seat_pacer is not None:
                self.seat_pacer.after_advance(1)
        if halted:
            return {l.agent_id: Next.halt() for l in landings}
        return results


def per_agent_initial_message(agent_id):
    return (
        f"The episode has started. You control scientist {agent_id}. "
        "Observe your scientist first, then begin gathering and processing "
        "resources to keep the outpost alive. Call one tool at a time."
    )


def current_sim_tick(env):
    """The latest observed tick across agents (0 before any observation)."""
    bridge = getattr(env, "bridge", None)
    if bridge is None:
        return 0
    all_obs = bridge.get_all_latest() or {}
    return max((int(obs.get("tick", 0) or 0) for obs in all_obs.values()), default=0)


def task_brief_block(value):
    """Return the caller's shared, public task instructions."""
    if value is None:
        return ''
    if not isinstance(value, str) or not value.strip():
        raise ValueError('task brief must contain non-whitespace text')
    return '\n\nTASK BRIEF:\n' + value + '\nEND TASK BRIEF.\n'


def run_agent(args):
    """Run the LLM baseline agent."""
    brief_block = task_brief_block(getattr(args, "task_brief", None))
    economy_tools = bool(getattr(args, "economy_tools", False))
    infrastructure_tools = bool(getattr(args, "infrastructure_tools", False))
    if getattr(args, "world_geometry", False) and not getattr(args, "world_details", False):
        raise ValueError("--world-geometry requires --world-details")
    if infrastructure_tools and not getattr(args, "world_details", False):
        raise ValueError("--infrastructure-tools requires --world-details for visible action offers")
    architecture = getattr(args, "architecture", CENTRALIZED) or CENTRALIZED
    if architecture not in ARCHITECTURES:
        raise ValueError(f"unknown architecture {architecture!r}")
    per_agent = architecture == PER_AGENT
    # The budget --max-steps sets: per scientist or shared by the team. The
    # centralized controller is one loop for the team, so its scope is team.
    max_steps_scope = (
        getattr(args, "max_steps_scope", None) or MAX_STEPS_SCOPE_AGENT
        if per_agent else MAX_STEPS_SCOPE_TEAM
    )
    if max_steps_scope not in MAX_STEPS_SCOPES:
        raise ValueError(f"unknown max_steps_scope {max_steps_scope!r}")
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
        injected_latency = load_injected_latency(injected_file, args.model,
                                                 expected_architecture=architecture)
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
    provider_factory, api_model = prepare_model_provider(
        args, api_model, prompt_cache_key
    )
    model_provider = None
    if not per_agent and args.provider != "fake":
        model_provider = provider_factory()
    # Fork and resume (docs/reboot/fork_resume.md): a branch reads its
    # checkpoint and checks it against this run's options before any sim
    # or model starts.
    checkpoint = None
    if getattr(args, "resume_checkpoint", None):
        checkpoint = fork_resume.read_checkpoint(args.resume_checkpoint)
        fork_resume.check_resume_compatible(checkpoint, args)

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
    # Amendment 3: off drops the EXPERIMENT CONDITION line from the prompt.
    # on (the default) adds nothing to the task spec, so it is unchanged.
    if str(getattr(args, "condition_header", "on") or "on").lower() == "off":
        task_spec["condition_header"] = False
    # P4 (review R4, R10): a config with a corruption schedule refuses the
    # condition header and the seat's teammate kinds.
    try:
        check_corruption_run_options(args)
    except CorruptionConditionError as exc:
        print(f"ERROR: {exc}")
        sys.exit(2)
    env = ThawEnvironment(task_spec=task_spec)

    print(f"Starting environment: config={args.config} tick_rate={args.tick_rate}")
    env.setup()
    agent_count = env._agent_count
    restored_world = None
    if checkpoint is not None:
        # The fresh sim has run its first tick; the checkpoint's world and
        # observation buffers replace it before anything reads them.
        fork_resume.restore_into(env, checkpoint)
        restored_world = fork_resume.verify_restored_world(env, checkpoint)
        print(f"Restored checkpoint {checkpoint.manifest['fork_id']} at tick "
              f"{restored_world['tick']} (world {restored_world['canonical_sha256'][:12]})")
    if not per_agent and args.provider == "fake":
        model_provider = provider_factory(None, env, agent_count)
    # Fog and messaging (docs/reboot/p1_design.md section 4). The episode is
    # fogged when perception_range is below the map extent. The tracker (the
    # memory affordance, inbox and receipts) exists only in the fog and
    # messaging arms, so every other run renders exactly as before.
    messaging = str(getattr(args, "messaging", "off") or "off").lower() == "on"
    wake_on_message = messaging and (
        str(getattr(args, "wake_on_message", "on") or "on").lower() == "on"
    )
    fogged = bool(getattr(env, "fogged", False))
    # Wake on threat (docs/reboot/p3_design.md section 8): per agent only,
    # on by default when fauna is on.
    fauna = getattr(env, "fauna", None)
    wake_on_threat = per_agent and wake_on_threat_enabled(args, fauna)
    # Wake on quarantine (docs/reboot/p4_design.md section 8): per agent
    # only, on by default on a config with a corruption schedule.
    corruption = getattr(env, "corruption", None)
    wake_on_quarantine = per_agent and wake_on_quarantine_enabled(args, corruption)
    assigned_latency_ticks = getattr(args, "assigned_latency_ticks", None)
    # --scripted-seat victim:POLICY seats the scientist this seed's schedule
    # corrupts (the same seat on the null twin).
    scripted_values, victim_seat = resolve_victim_seats(
        getattr(args, "scripted_seat", None), args.config, args.seed,
    )
    scripted_seats = parse_scripted_seats(scripted_values, agent_count)
    if victim_seat is not None and getattr(args, "human_seat", None) == victim_seat:
        raise ValueError(
            f"--human-seat {victim_seat} is the victim seat this seed's schedule "
            "names, which --scripted-seat victim:... also plays"
        )
    seat_mistake = scripted_seat_mistake(args) if scripted_seats else None
    fog_tracker = None
    if fogged or messaging:
        fog_tracker = FogTracker(
            env.episode_info, agent_count,
            per_agent=per_agent, fogged=fogged, messaging=messaging,
        )
        fog_tracker.attach(env.bridge)
        fog_tracker.sync(current_sim_tick(env))
    env.configure_fog_views(per_agent=per_agent, tracker=fog_tracker)
    division_hint = division_hint_enabled(args)
    strategy_variant = strategy_prompt_variant_id(division_hint)
    # The arm fields are written for the P1 arms and for a P2 prompt without
    # the division hint; every other run keeps its header and result keys.
    human_seat = getattr(args, "human_seat", None)
    p1_arm = bool(
        fogged or messaging or assigned_latency_ticks is not None or scripted_seats
        or not division_hint or human_seat is not None
    )
    # Episode-derived durations for tool docs and strategy hints (#187):
    # mirror server.py's _apply_config_derived_tool_docs so the baseline's
    # prompt surfaces track the real config instead of hardcoded 15/30/60.
    episode_params = (env.episode_info or {}).get("params") or {}
    gather_duration = int(episode_params.get("gather_duration", 15) or 15)
    process_duration = int(episode_params.get("process_duration", 30) or 30)
    tick_compression = float(episode_params.get("tick_compression", 1.0) or 1.0)
    tool_kwargs = dict(
        economy=economy_tools,
        infrastructure=infrastructure_tools,
        synchronous=args.synchronous,
        sync_tool_mode=sync_tool_mode,
        latency_replay=latency_replay_rate is not None,
        gather_duration=gather_duration,
        process_duration=process_duration,
        fauna=getattr(env, "fauna", None),
        corruption=corruption,
        team_markers=(getattr(getattr(env, "sim", None), "_parsed_config", None) or {}).get(
            "team_markers"),
        shared_routes=(getattr(getattr(env, "sim", None), "_parsed_config", None) or {}).get(
            "shared_routes"),
        direct_raw_handoff=bool(
            ((getattr(getattr(env, "sim", None), "_parsed_config", None) or {}).get("params")
             or {}).get("direct_raw_handoff")),
        interactions="interact" in (
            (env.episode_info or {}).get("required_actions") or []
        ),
        custom_content=getattr(getattr(env, "sim", None), "content_registry_text", None) is not None,
    )
    # A person at the seat gets the infrastructure tools, and the raw cache
    # tools whenever the episode has a cache: the seat's keys follow the
    # sim's offers, not a launch flag. Only the seated scientist's schema
    # changes; every model teammate keeps the schema and prompt a model-only
    # run of the same arm gives it.
    seat_economy = human_seat is not None and seat_has_raw_cache(env)
    seat_tool_kwargs = seat_tool_kwargs_for(tool_kwargs, human_seat, seat_economy)
    active_tools = build_tools(agent_count, **tool_kwargs)
    if messaging:
        message_tool = send_message_tool(
            env.episode_info, fauna=getattr(env, "fauna", None),
            corruption=corruption)

    # Set up step logger
    step_log_path = args.step_log
    if step_log_path is None:
        step_log_path = default_step_log_path(args.model, args.config, args.seed)
    step_logger = None
    per_agent_providers = []
    runner = None
    human = None
    restored = None
    injection = []
    fork_controller = None

    try:
        injected_delay_ms = round(float(args.injected_delay) * 1000.0, 1)
        clock_parameters = {
            "mode": clock_mode,
            "dispatch_mode": sync_tool_mode,
            "tick_rate_hz": args.tick_rate if args.realtime else None,
            "latency_replay_rate_hz": latency_replay_rate,
            "assigned_latency_ticks": assigned_latency_ticks,
            "injected_latency_sha256": (
                injected_latency["sha256"] if injected_latency else None
            ),
            "injected_latency_seed": injected_latency_seed,
            "injected_delay_ms": injected_delay_ms,
        }
        if getattr(args, "sample_model_latency_only", False):
            clock_parameters["sample_model_latency_only"] = True
        step_logger = StepLogger(
            step_log_path,
            source=provider_source_label(args),
            run_id=args.run_id,
            api_model=api_model,
            realtime=args.realtime,
            injected_delay_ms=injected_delay_ms,
        )
        print(f"Step log: {step_log_path}")
        # Each separate controller starts from its own scientist's observation
        # and control scope in either vision mode.
        prompt_blocks = env.get_prompt()
        initial_prompt = prompt_blocks[0].text
        per_agent_prompts = {}
        if per_agent:
            per_agent_prompts = {
                agent_id: env.get_prompt(agent_id)[0].text
                for agent_id in range(agent_count)
            }

        if brief_block:
            initial_prompt += brief_block
            per_agent_prompts = {aid: prompt + brief_block for aid, prompt in per_agent_prompts.items()}

        if getattr(args, "world_details", False):
            graph = public_research_graph_text(env.episode_info)
            initial_prompt += graph
            per_agent_prompts = {aid: prompt + graph for aid, prompt in per_agent_prompts.items()}

        if economy_tools:
            guidance = (
                "\n\nSTORAGE AND RECIPE TOOLS:\n"
                "Use current can_store_raw and can_take_raw offers for the shared raw cache. "
                "Read raw_cache quantities again before withdrawing; stock can spoil. "
                "For alternate processing, pass an exact can_process.recipes recipe_id "
                "and carry its additional_inputs. Omit recipe_id for the default conversion. "
                "Only the acting scientist's current offers identify available actions."
            )
            initial_prompt += guidance
            per_agent_prompts = {aid: prompt + guidance for aid, prompt in per_agent_prompts.items()}

        if infrastructure_tools:
            guidance = (
                "\n\nINFRASTRUCTURE TOOLS:\n"
                "Set building_material=true on process to produce BuildingMaterial from a raw slot. "
                "Use the current available_actions build, repair and maintenance offers for targets "
                "and material requirements. Build uses your offered position. "
                "Follow observed scenario goal progress and let an ongoing action finish before replacing it."
            )
            initial_prompt += guidance
            per_agent_prompts = {aid: prompt + guidance for aid, prompt in per_agent_prompts.items()}

        system_kwargs = dict(
            process_duration=process_duration,
            tick_compression=tick_compression,
            episode_info=env.episode_info,
            mechanics_in_system_prompt=mechanics_in_system_prompt,
            flood_rules=flood_rules,
            compaction_mode=compaction_mode or "turns",
            clock_mode=clock_mode,
            fogged=fogged,
            assigned_latency_ticks=assigned_latency_ticks,
            division_hint=division_hint,
            fauna=getattr(env, "fauna", None),
            corruption=corruption,
            custom_content=getattr(getattr(env, "sim", None), "content_registry_text", None) is not None,
            extra_rule_lines=amendment2_rule_lines(
                getattr(getattr(env, "sim", None), "_parsed_config", None),
                env.episode_info,
                node_regrowth_rule=getattr(args, "node_regrowth_rule", "auto") or "auto",
            ),
        )
        episode = EpisodeContext(
            args, env, step_logger,
            api_model=api_model,
            architecture=architecture,
            latency_replay_rate=latency_replay_rate,
            injected_latency=injected_latency,
            instrument_like=instrument_like,
            mechanics_in_system_prompt=mechanics_in_system_prompt,
            outcome_currency=outcome_currency,
        )
        if human_seat is not None:
            from human_seat import HumanSeatRun

            human = HumanSeatRun(
                args, env, episode, agent_count=agent_count, fogged=fogged,
                messaging=messaging, wake_on_message=wake_on_message,
                wake_on_threat=wake_on_threat, step_log_path=step_log_path,
            )
        loops = []
        if per_agent:
            for agent_id in range(agent_count):
                agent_system_kwargs = dict(system_kwargs)
                own_obs = env.bridge.get_latest_observation(agent_id) or {}
                own_range = own_obs.get("own_perception_range")
                if own_range is not None:
                    agent_system_kwargs["episode_info"] = {
                        **env.episode_info, "perception_range": own_range,
                    }
                agent_system = build_system_message(
                    per_agent_prompts.get(agent_id, initial_prompt),
                    controlled_agent_id=agent_id,
                    own_observation=own_obs,
                    agent_count=agent_count,
                    messaging=messaging,
                    **agent_system_kwargs,
                )
                agent_tools = build_tools(
                    agent_count, controlled_agent_id=agent_id, own_observation=own_obs,
                    **(seat_tool_kwargs if agent_id == human_seat else tool_kwargs),
                )
                if messaging:
                    agent_tools = agent_tools + [copy.deepcopy(message_tool)]
                agent_ctx = ContextManager(args.context_limit, agent_system)
                if instrument_like and compaction_mode == "tokens":
                    agent_ctx.snapshot_provider = StateSnapshotProvider(env, agent_id)
                if agent_id in scripted_seats:
                    agent_provider = build_fake_provider(
                        args, agent_count,
                        per_agent_prompt_cache_key(prompt_cache_key, agent_id),
                        env=env, agent_id=agent_id,
                        policy_spec=scripted_seats[agent_id], zero_tokens=True,
                        mistake=seat_mistake_for(
                            scripted_seats[agent_id], scripted_seats, seat_mistake),
                    )
                elif human is not None and agent_id == human.seat:
                    agent_provider = human.build_provider(
                        build_fake_provider,
                        per_agent_prompt_cache_key(prompt_cache_key, agent_id),
                    )
                else:
                    agent_provider = provider_factory(agent_id, env, agent_count)
                per_agent_providers.append(agent_provider)
                agent_sampler = (
                    make_injected_sampler(
                        injected_latency["values_ms"], injected_latency_seed,
                        stream=agent_id,
                    )
                    if injected_latency and not (agent_id in scripted_seats
                        and getattr(args, "sample_model_latency_only", False)) else None
                )
                loops.append(AgentLoop(
                    episode, provider=agent_provider, ctx=agent_ctx,
                    tools=agent_tools, agent_id=agent_id,
                    injected_sampler=agent_sampler,
                ))
                # A scripted seat has no thinking time: the replay clock
                # charges it nothing, rather than its own measured compute
                # time, so a run does not depend on how loaded the machine
                # is (injected-latency draws are seeded and still apply).
                loops[-1].scripted_seat = agent_id in scripted_seats
                if scripted_seats.get(agent_id) == "storage-handoff-collector":
                    loops[-1].scripted_policy_spec = "storage-handoff-collector"
                if human is not None and agent_id == human.seat:
                    human.attach_loop(loops[-1])
            if checkpoint is not None:
                restored = fork_resume.apply_runner_state(
                    checkpoint.runner_bytes, env=env, args=args,
                    step_logger=step_logger,
                )
                changed = fork_resume.restored_tools_mismatch(loops, restored.loops)
                if changed:
                    raise fork_resume.CheckpointError(
                        "the tool schema of scientists "
                        f"{', '.join(changed)} differs from the source's"
                    )
                for provider in per_agent_providers:
                    close_fresh = getattr(provider, "close", None)
                    if callable(close_fresh):
                        close_fresh()
                loops = list(restored.loops)
                per_agent_providers = [loop.provider for loop in loops]
                episode = restored.episode
                fog_tracker = env.fog_tracker
                try:
                    injection = fork_resume.plan_injection(
                        fork_resume.injection_specs(args, checkpoint.manifest),
                        env=env, tick=int(checkpoint.manifest["tick"]),
                    )
                except fork_resume.InjectionRefused as exc:
                    print(f"ERROR: injection refused: {exc}")
                    print("RESULT_JSON: " + json.dumps({
                        "agent": "llm", "config": args.config, "seed": args.seed,
                        "run_id": args.run_id, "outcome": "injection_refused",
                        "survival_ticks": None,
                        "fork": {"role": "branch", "error": str(exc),
                                 "checkpoint": checkpoint.manifest["fork_id"],
                                 "fork_tick": checkpoint.manifest["tick"]},
                    }))
                    return fork_resume.EXIT_INJECTION_REFUSED
            system_msg = loops[0].ctx.system_msg["content"]
            active_tools = loops[0].tools
            if human is not None:
                human.start_server()
                human.set_hello(scripted_seats=scripted_seats, model=args.model)
        else:
            system_msg = build_system_message(initial_prompt, **system_kwargs)
            ctx = ContextManager(args.context_limit, system_msg)
            if instrument_like and compaction_mode == "tokens":
                ctx.snapshot_provider = StateSnapshotProvider(env)
            loops.append(AgentLoop(
                episode, provider=model_provider, ctx=ctx, tools=active_tools,
                injected_sampler=injected_sampler,
            ))
        tool_schema_text = json.dumps(active_tools, sort_keys=True, separators=(",", ":"))
        config_file = config_path_of(args.config)
        config_text = getattr(env.sim, "config_source_text", None)
        if config_text is None:
            config_text = config_file.read_text() if config_file.exists() else ""
        header_provider = model_provider if not per_agent else per_agent_providers[0]
        per_agent_header = (
            {
                "per_agent": [
                    {
                        "agent_id": loop.agent_id,
                        "system_prompt_sha256": _sha256_text(
                            loop.ctx.system_msg["content"]
                        ),
                        **({"system_prompt": loop.ctx.system_msg["content"]}
                           if args.provider == "fake" and args.fake_policy in PUBLIC_INPUT_POLICIES else {}),
                        "tool_schema_sha256": _sha256_text(json.dumps(
                            loop.tools, sort_keys=True, separators=(",", ":")
                        )),
                        "prompt_cache_key": per_agent_prompt_cache_key(
                            prompt_cache_key, loop.agent_id
                        ),
                        **(
                            {"scripted_seat": scripted_seats[loop.agent_id]}
                            if loop.agent_id in scripted_seats else {}
                        ),
                        **(
                            {"human_seat": human.controller}
                            if human is not None and loop.agent_id == human.seat
                            else {}
                        ),
                    }
                    for loop in loops
                ],
            }
            if per_agent else {}
        )
        # The P1 arm fields (docs/reboot/p1_design.md section 4.4), written
        # only for a fog, messaging, matched-cadence or scripted-seat run so
        # every other header keeps its keys.
        p1_header = {}
        if getattr(env.sim, "content_registry_text", None) is not None:
            p1_header["content_registry"] = env.sim.content_registry_text
        if getattr(env.sim, "lua_mod_text", None) is not None:
            p1_header["lua_mod"] = env.sim.lua_mod_text
        if getattr(args, "world_details", False):
            p1_header["world_details"] = True
        if getattr(args, "world_geometry", False):
            p1_header["world_geometry"] = True
        if infrastructure_tools:
            p1_header["infrastructure_tools"] = True
        if economy_tools:
            p1_header["economy_tools"] = True
        if seat_tool_kwargs is not None:
            # The seated scientist's own tool additions; teammates have none.
            p1_header["human_seat_tools"] = {
                "infrastructure": bool(seat_tool_kwargs["infrastructure"]),
                "economy": bool(seat_tool_kwargs["economy"]),
            }
        if args.provider == "fake" and args.fake_policy in PUBLIC_INPUT_POLICIES:
            p1_header["reference_policy"] = args.fake_policy
        if getattr(args, "request_allowance_usd", None) is not None:
            p1_header["request_allowance_usd"] = args.request_allowance_usd
        for flag in ("settle_request_usage", "capture_sdk_requests"):
            if getattr(args, flag, False):
                p1_header[flag] = True
        if p1_arm:
            info = env.episode_info or {}
            p1_header.update({
                "messaging": "on" if messaging else "off",
                "wake_on_message": "on" if wake_on_message else "off",
                "bandwidth": info.get("bandwidth_budget"),
                "comm_base_range": (info.get("params") or {}).get("comm_base_range"),
                "perception_range": info.get("perception_range"),
                "perception_noise_range": info.get("perception_noise_range"),
                "fogged": fogged,
                "assigned_latency_ticks": assigned_latency_ticks,
                "scripted_seats": {str(k): v for k, v in sorted(scripted_seats.items())},
                "division_hint": "on" if division_hint else "off",
                "strategy_prompt_variant": strategy_variant,
            })
            if seat_mistake is not None:
                p1_header["scripted_seat_mistake"] = dict(seat_mistake)
        # The P3 fields, written only when the episode has fauna on, so every
        # fauna-off header keeps its keys.
        if fauna is not None:
            p1_header.update(p3_arm_fields(fauna, wake_on_threat))
        # The P4 fields, written only on a config with a corruption schedule.
        if corruption is not None:
            p1_header.update(p4_arm_fields(corruption, wake_on_quarantine))
        if human is not None:
            p1_header.update(human.header())
        fork_role = (
            "branch" if checkpoint is not None
            else "source" if (getattr(args, "checkpoint_at_tick", None)
                              or getattr(args, "fork_trigger", None))
            else "end_tick" if getattr(args, "end_tick", None) is not None
            else None
        )
        if fork_role is not None:
            # Written only on a fork run, so every other header keeps its keys.
            p1_header["fork"] = {
                "role": fork_role,
                "checkpoint_dir": getattr(args, "checkpoint_dir", None),
                "checkpoint_at_tick": getattr(args, "checkpoint_at_tick", None),
                "fork_trigger": getattr(args, "fork_trigger", None),
                "end_tick": getattr(args, "end_tick", None),
                **({
                    "checkpoint": str(checkpoint.path),
                    "fork_id": checkpoint.manifest["fork_id"],
                    "fork_tick": checkpoint.manifest["tick"],
                    "source": checkpoint.manifest.get("source"),
                    "sim_snapshot_canonical_sha256":
                        checkpoint.manifest["sim_snapshot_canonical_sha256"],
                    "runner_state_sha256":
                        checkpoint.manifest["files"][fork_resume.RUNNER_STATE_NAME],
                    "restored_world": restored_world,
                    # Decisions made in the source before the fork that this
                    # branch lands: their rows carry the source's tokens,
                    # which are not this branch's spend.
                    "restored_decisions": checkpoint.manifest.get("restored_decisions"),
                    "injection": [
                        {k: v for k, v in item.items() if k != "actions"}
                        for item in injection
                    ],
                    "inject_receipt": getattr(args, "inject_receipt", "hidden"),
                    "reasoning_replay_change": restored.reasoning_replay_change,
                } if checkpoint is not None else {}),
            }
        step_logger.log_header(
            model=args.model,
            api_model=api_model,
            config=args.config,
            seed=args.seed,
            condition_id=args.condition_id,
            architecture=architecture,
            agent_count=agent_count,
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
                base_url_host(getattr(header_provider, "base_url", None))
                if instrument_like else None
            ),
            observation_char_limit=PRIMARY_OBSERVATION_CHAR_LIMIT,
            conversation_mode=(
                args.mantle_conversation_mode if mantle_like else None
            ),
            cache_mode=(args.mantle_cache_mode if mantle_like else None),
            prompt_cache_key=(
                prompt_cache_key if per_agent
                else per_agent_prompt_cache_key(prompt_cache_key, None)
            ),
            store=(
                (args.mantle_reasoning_replay != "encrypted")
                if mantle_like else None
            ),
            reasoning_replay=(
                args.mantle_reasoning_replay if mantle_like
                else converse_reasoning_replay_label(args)
            ),
            mechanics_in_system_prompt=mechanics_in_system_prompt,
            observation_instrument_version=OBSERVATION_INSTRUMENT_VERSION,
            max_steps=args.max_steps,
            max_steps_scope=max_steps_scope,
            # Emit effort_semantics only for the converse instrument so the
            # preregistered Mantle/local/fake header rows stay byte-identical
            # (the key was absent before the converse instrument was added).
            **(
                {"effort_semantics": effort_semantics}
                if effort_semantics is not None else {}
            ),
            # Emitted only when on, for the same byte-identity reason.
            **({"observation_outcome_currency": True} if outcome_currency else {}),
            **per_agent_header,
            **p1_header,
        )

        stop_reason = None
        if per_agent:
            if restored is None:
                for loop in loops:
                    loop.ctx.add_message({
                        "role": "user",
                        "content": per_agent_initial_message(loop.agent_id),
                    })
            episode.last_tick = current_sim_tick(env)
            episode.wall_start = time.monotonic()
            runner = PerAgentRunner(
                episode, {loop.agent_id: loop for loop in loops},
                max_steps=args.max_steps,
                max_steps_scope=max_steps_scope,
                parallel=not bool(getattr(args, "per_agent_serial", False)),
            )
            if wake_on_threat:
                runner.threat_watch = ThreatWatch()
            if wake_on_quarantine:
                runner.quarantine_watch = QuarantineWatch()
            if human is not None:
                human.start(runner, build_fake_policy)
            scheduler = AgentScheduler(
                list(range(agent_count)), wake_on_message=wake_on_message,
                wake_on_threat=wake_on_threat or wake_on_quarantine,
            )
            if restored is not None:
                if (restored.scheduler.wake_on_message != scheduler.wake_on_message
                        or restored.scheduler.wake_on_threat != scheduler.wake_on_threat):
                    raise fork_resume.CheckpointError(
                        "the source's wake options differ from this branch's")
                scheduler = restored.scheduler
                runner.threat_watch = restored.runner_fields["threat_watch"]
                runner.quarantine_watch = restored.runner_fields["quarantine_watch"]
                runner._threat_reason = restored.runner_fields["_threat_reason"]
            if fork_role is not None:
                fork_controller = fork_resume.ForkController(
                    args=args, env=env, step_logger=step_logger, runner=runner,
                    fog_tracker_getter=lambda: env.fog_tracker,
                    checkpoint_dir=getattr(args, "checkpoint_dir", None),
                    checkpoint_ticks=getattr(args, "checkpoint_at_tick", None) or (),
                    trigger=(
                        fork_resume.SoleSightingTrigger(
                            agent_count,
                            partial=getattr(args, "fork_trigger", None)
                            == fork_resume.TRIGGER_LEVIATHAN_PARTIAL_SIGHTING)
                        if getattr(args, "fork_trigger", None)
                        in fork_resume.FORK_TRIGGERS else None
                    ),
                    end_tick=getattr(args, "end_tick", None),
                    injection=injection,
                    receipt_mode=getattr(args, "inject_receipt", "hidden"),
                    manifest_extra={"source": {
                        "run_id": args.run_id,
                        "condition_id": args.condition_id,
                        "config": args.config,
                        "seed": args.seed,
                        "tick_rate": args.tick_rate,
                        "model": args.model,
                        "provider": args.provider,
                        "clock_mode": clock_mode,
                        "assigned_latency_ticks": assigned_latency_ticks,
                        "messaging": "on" if messaging else "off",
                        "agent_count": agent_count,
                        "step_log": str(step_log_path),
                    }},
                )
                runner.fork = fork_controller
            try:
                runner.await_observations(episode.last_tick)
                stop_reason = scheduler.run(runner)
            except Exception as exc:
                # An environment failure inside the scheduler (advance_ticks
                # raising on a dead sim, a failed observe at a wake, a model
                # call's adapter raising outside its own handling) ends the
                # episode as infrastructure, the same outcome the centralized
                # runner records for a failed tool dispatch, and the run still
                # reaches RESULT_JSON and flushes the billed decisions below.
                stop_reason = STOP_HOOK_ERROR
                episode.record_error(
                    "infrastructure_error",
                    f"per-agent scheduler: {type(exc).__name__}: {exc}",
                )
                print(f"  {episode.infrastructure_error}")
                traceback.print_exc()
            runner.flush_undelivered(stop_reason)
            if stop_reason in (STOP_STALLED, STOP_EVENT_LIMIT) and not episode.finished:
                episode.record_error(
                    "infrastructure_error",
                    f"per-agent scheduler stopped: {stop_reason}",
                )
            if episode.wall_budget_exhausted:
                # Capture final state
                for aid in range(agent_count):
                    env.observe(ObserveParams(agent_id=aid))
        else:
            loop = loops[0]
            # Initial user message
            loop.ctx.add_message({
                "role": "user",
                "content": (
                    "The episode has started. Observe all your agents first, "
                    "then begin gathering and processing resources to keep the "
                    "outpost alive. Call one tool at a time."
                ),
            })
            episode.wall_start = time.monotonic()
            while (
                (args.max_steps <= 0 or loop.step < args.max_steps)
                and not episode.finished
            ):
                turn = loop.decide()
                if turn.kind == "break":
                    break
                if turn.kind == "continue":
                    continue
                if loop.execute_centralized(turn) == "break":
                    break

        # The episode-level rows (terminal / final state) belong to the team:
        # on the centralized controller they are its own rows; per agent they
        # are written once with agent_id -1 after every scientist's rows.
        if per_agent:
            final_logger = AgentLoop(
                episode, provider=None, ctx=loops[0].ctx, tools=[], agent_id=None,
            )
            final_logger.step = sum(loop.step for loop in loops)
        else:
            final_logger = loops[0]
        infrastructure_error = episode.infrastructure_error
        observation_contract_overflow = episode.observation_contract_overflow
        provider_error = episode.provider_error
        finished = episode.finished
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
            wall_budget_exhausted=episode.wall_budget_exhausted,
            terminal_data=terminal_data,
            seat_model_budget_exhausted=bool(episode.seat_model_budget_exhausted),
            end_tick_reached=(stop_reason == STOP_END_TICK),
        )
        if finished and terminal_data is None and not infrastructure_error:
            infrastructure_error = "finished without simulator terminal data"
            episode.infrastructure_error = infrastructure_error
            outcome = "infrastructure_error"
        # The replay check's reference: a snapshot where the run stopped,
        # taken only while the sim still runs (after the episode's own end
        # the sim has published its score and exited; the score is the
        # reference then).
        final_snapshot = None
        if (
            final_snapshot_enabled(args) and not finished and terminal_data is None
            and env.bridge is not None
        ):
            final_snapshot = take_final_snapshot(env)
        if terminal_data:
            final_logger.log_control_event(
                f"terminal_{outcome}",
                action_name="terminal_state",
                terminal=True,
                tick_after=terminal_data.get("survival_ticks", episode.last_tick),
            )
        else:
            final_result = {
                "provider_error": "provider_failure",
                "infrastructure_error": "infrastructure_error",
                "observation_contract_overflow": "observation_contract_overflow",
                "wall_budget_exhausted": "wall_budget_exhausted",
                "seat_model_budget_exhausted": "seat_model_budget_exhausted",
                "max_steps_reached": "action_budget_exhausted",
                "end_tick_reached": "end_tick_reached",
            }[outcome]
            final_logger.log_control_event(
                final_result,
                action_name="final_state",
                provider_extra=(
                    {"final_snapshot": final_snapshot} if final_snapshot is not None else None
                ),
            )
        step = final_logger.step
        last_tick = episode.last_tick
        total_reward = episode.total_reward

        def total(field):
            return sum(loop.token_totals[field] for loop in loops)

        def compaction_total(field):
            return sum(loop.compaction_totals[field] for loop in loops)

        if per_agent:
            dispatch_ticks = sorted(
                tick for loop in loops for tick in loop.dispatch_ticks
            )
        else:
            dispatch_ticks = loops[0].dispatch_ticks

        # Final summary
        print("\n" + "=" * 60)
        print("EPISODE SUMMARY")
        print(f"  Config: {args.config}")
        print(f"  Model: {args.model}")
        print(f"  Architecture: {architecture}")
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

        gate = build_llm_gate_metadata(
            dispatch_ticks,
            realtime=args.realtime,
            tick_rate=args.tick_rate,
            latency_replay_rate=latency_replay_rate,
            injected_latency=injected_latency is not None,
        )
        if per_agent:
            # The top-level realized_* fields are the team aggregate: the
            # gaps between successive dispatches of any scientist. Each
            # scientist's own cadence is in the per_agent block.
            gate["per_agent"] = {
                str(loop.agent_id): {
                    **loop.realized_gate(),
                    "latency_charged_ticks": loop.latency_replay_total_ticks,
                }
                for loop in loops
            }
        clock_diagnostics = clock_charge_diagnostics(step_log_path, loops)

        # Machine-parseable result line (matches heuristic_agent.py format)
        result_obj = {
            "agent": "llm",
            "provider": args.provider,
            "model": args.model,
            "api_model": api_model,
            "config": args.config,
            "seed": args.seed,
            "architecture": architecture,
            "steps": step,
            # The step budget and what it counts, so a per-agent run capped
            # per scientist is not compared with a team-capped one as if the
            # budgets matched (0 disables the cap).
            "max_steps": args.max_steps,
            "max_steps_scope": max_steps_scope,
            "total_reward": round(total_reward, 4),
            "context_limit": args.context_limit,
            "prompt_variant": args.prompt_variant,
            "synchronous": args.synchronous,
            "realtime": args.realtime,
            "sync_action_mode": sync_tool_mode,
            "latency_replay_rate": latency_replay_rate,
            "latency_replay_total_ticks": sum(
                loop.latency_replay_total_ticks for loop in loops
            ),
            "output_cap_retries": sum(
                loop.output_cap_retries_total for loop in loops
            ),
            "observation_sections_dropped": episode.observation_sections_dropped_total,
            "injected_delay_ms": injected_delay_ms,
            "condition_id": args.condition_id,
            "run_id": args.run_id,
            "clock_mode": clock_mode,
            "clock_parameters": clock_parameters,
            "clock_diagnostics": clock_diagnostics,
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
                base_url_host(getattr(header_provider, "base_url", None))
                if instrument_like else None
            ),
            "compaction_count": compaction_total("compaction_count"),
            "compaction_tokens_prompt": compaction_total("compaction_tokens_prompt"),
            "compaction_tokens_completion": compaction_total(
                "compaction_tokens_completion"
            ),
            "compaction_summary_failures": compaction_total(
                "compaction_summary_failures"
            ),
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
            "prompt_cache_key": (
                prompt_cache_key if per_agent
                else per_agent_prompt_cache_key(prompt_cache_key, None)
            ),
            "store": (
                (args.mantle_reasoning_replay != "encrypted")
                if mantle_like else None
            ),
            "reasoning_replay": (
                args.mantle_reasoning_replay if mantle_like
                else converse_reasoning_replay_label(args)
            ),
            "mechanics_in_system_prompt": mechanics_in_system_prompt,
            "observation_instrument_version": OBSERVATION_INSTRUMENT_VERSION,
            "tokens_prompt": total("tokens_prompt"),
            "tokens_completion": total("tokens_completion"),
            "tokens_cached": total("tokens_cached"),
            "tokens_cache_write": total("tokens_cache_write"),
            "system_prompt_sha256": _sha256_text(system_msg),
            "tool_schema_sha256": _sha256_text(tool_schema_text),
            "config_sha256": _sha256_text(config_text),
            "observation_char_limit": PRIMARY_OBSERVATION_CHAR_LIMIT,
            # Realized-cadence metadata, shape-compatible with the scripted
            # agents' LatencyGate "gate" dict so S6 reads one schema across
            # strata. Analysis keys on realized_*, never nominal (#184).
            "gate": gate,
        }
        if getattr(args, "request_allowance_usd", None) is not None:
            result_obj["request_allowance"] = {
                str(-1 if loop.agent_id is None else loop.agent_id):
                    loop.provider.request_allowance.snapshot()
                for loop in loops if getattr(loop.provider, "request_allowance", None) is not None
            }
        for flag in ("settle_request_usage", "capture_sdk_requests"):
            if getattr(args, flag, False):
                result_obj[flag] = True
        if episode.seat_model_budget_usd is not None:
            result_obj["seat_model_budget"] = {
                "limit_usd": episode.seat_model_budget_usd,
                "pricing_basis": episode.seat_model_budget_basis,
                **(
                    {
                        "price_in_per_mtok": (
                            args.seat_model_budget_price_in_per_mtok
                            if args.seat_model_budget_price_in_per_mtok is not None
                            else price_for(None, "legacy_flat").input_per_mtok
                        ),
                        "price_out_per_mtok": (
                            args.seat_model_budget_price_out_per_mtok
                            if args.seat_model_budget_price_out_per_mtok is not None
                            else price_for(None, "legacy_flat").output_per_mtok
                        ),
                    }
                    if episode.seat_model_budget_basis == "legacy_flat" else {}
                ),
                "spent_usd_by_seat": {
                    str(-1 if loop.agent_id is None else loop.agent_id):
                        loop.model_cost_usd
                    for loop in loops
                },
                "exhausted_seats": sorted(episode.seat_model_budget_exhausted),
            }
            if outcome == "seat_model_budget_exhausted":
                result_obj["stop_reason"] = "seat_model_budget_exhausted"
        if per_agent:
            # Per-scientist accounting, so the spend ledger can price each
            # conversation and the readouts can split turns by agent.
            result_obj["agent_count"] = agent_count
            result_obj["scheduler_stop"] = stop_reason
            result_obj["per_agent"] = {
                str(loop.agent_id): {
                    "steps": loop.step,
                    **dict(loop.token_totals),
                    "compaction_count": loop.compaction_totals["compaction_count"],
                    "output_cap_retries": loop.output_cap_retries_total,
                    "latency_charged_ticks": loop.latency_replay_total_ticks,
                    "dispatch_count": len(loop.dispatch_ticks),
                    "prompt_cache_key": per_agent_prompt_cache_key(
                        prompt_cache_key, loop.agent_id
                    ),
                    **(
                        fog_tracker.result_block(loop.agent_id)
                        if fog_tracker is not None and messaging else {}
                    ),
                    **(
                        {"scripted_seat": scripted_seats[loop.agent_id]}
                        if loop.agent_id in scripted_seats else {}
                    ),
                }
                for loop in loops
            }
        if fauna is not None:
            result_obj.update(p3_arm_fields(fauna, wake_on_threat))
            watch = runner.threat_watch if runner is not None else None
            if watch is not None and "per_agent" in result_obj:
                for loop in loops:
                    result_obj["per_agent"][str(loop.agent_id)].update(
                        watch.result_block(loop.agent_id))
        if corruption is not None:
            result_obj.update(p4_arm_fields(corruption, wake_on_quarantine))
            watch = runner.quarantine_watch if runner is not None else None
            if watch is not None and "per_agent" in result_obj:
                for loop in loops:
                    result_obj["per_agent"][str(loop.agent_id)].update(
                        watch.result_block(loop.agent_id))
        if p1_arm:
            result_obj["messaging"] = "on" if messaging else "off"
            result_obj["wake_on_message"] = "on" if wake_on_message else "off"
            result_obj["perception_range"] = (env.episode_info or {}).get("perception_range")
            result_obj["fogged"] = fogged
            result_obj["assigned_latency_ticks"] = assigned_latency_ticks
            result_obj["division_hint"] = "on" if division_hint else "off"
            result_obj["strategy_prompt_variant"] = strategy_variant
            if scripted_seats:
                result_obj["scripted_seats"] = {
                    str(k): v for k, v in sorted(scripted_seats.items())
                }
            if seat_mistake is not None:
                result_obj["scripted_seat_mistake"] = dict(seat_mistake)
                for loop, provider in zip(loops, per_agent_providers):
                    injector = getattr(
                        getattr(provider, "scripted_policy", None), "mistakes", None
                    )
                    if loop.agent_id in scripted_seats and injector is not None:
                        result_obj["per_agent"][str(loop.agent_id)][
                            "scripted_seat_mistakes"
                        ] = injector.stats()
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
        if final_snapshot is not None:
            result_obj["final_snapshot"] = final_snapshot
        if fork_controller is not None:
            fork_block = {"role": fork_role, **fork_controller.result_block()}
            if restored is not None:
                fork_block.update({
                    "checkpoint": str(checkpoint.path),
                    "fork_id": checkpoint.manifest["fork_id"],
                    "fork_tick": checkpoint.manifest["tick"],
                    "source": checkpoint.manifest.get("source"),
                    "restored_world": restored_world,
                    # RESULT_JSON's token totals and costs are this branch's
                    # own; the source's totals at the fork are here.
                    "source_accounting": restored.baseline,
                    "branch_steps": {
                        str(loop.agent_id): loop.step
                        - restored.baseline[str(loop.agent_id)]["steps"]
                        for loop in loops
                    },
                    "reasoning_replay_change": restored.reasoning_replay_change,
                })
            if outcome == "end_tick_reached":
                result_obj["alive_at_end_tick"] = True
            result_obj["fork"] = fork_block
        if human is not None:
            human.finish(result_obj)
        print(f"RESULT_JSON: {json.dumps(result_obj)}")

    finally:
        if human is not None:
            human.close()
        if runner is not None:
            runner.close()
        if step_logger is not None:
            step_logger.close()
        for provider in [model_provider, *per_agent_providers]:
            close_provider = getattr(provider, "close", None)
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
        "--max-steps-scope",
        choices=MAX_STEPS_SCOPES,
        default=MAX_STEPS_SCOPE_AGENT,
        help=(
            "per-agent: what --max-steps counts. agent (default): each "
            "scientist gets --max-steps steps, so the team gets agent_count "
            "times the centralized budget. team: the scientists share one "
            "budget of --max-steps steps, matching the centralized "
            "controller. Ignored (recorded as team) when centralized."
        ),
    )
    parser.add_argument(
        "--seat-model-budget-usd", type=float, default=None,
        help="Stop a model seat when it reaches this modeled USD cost; "
        "one completed request may cross the cap",
    )
    parser.add_argument(
        "--seat-model-budget-pricing", choices=PRICING_BASES, default=None,
        help="Token price basis for the seat cap (default: bedrock_list for "
        "paid providers, local/fake zero for those providers)",
    )
    parser.add_argument("--seat-model-budget-price-in-per-mtok", type=float, default=None)
    parser.add_argument("--seat-model-budget-price-out-per-mtok", type=float, default=None)
    parser.add_argument("--request-allowance-usd", type=float, default=None,
        help="Opt-in conservative list-price allowance per model seat, reserved before each "
             "text Responses request, including summaries and retries; not an invoice cap.")
    parser.add_argument("--settle-request-usage", action="store_true",
        help="Replace each request hold with its verified token cost; unknown usage keeps the full hold")
    parser.add_argument("--capture-sdk-requests", action="store_true",
        help="Record guarded Responses body kwargs, normalized replies and nanosecond SDK spans; no auth headers")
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
        "--architecture",
        choices=ARCHITECTURES,
        default=CENTRALIZED,
        help=(
            "centralized (default): one controller loop and one conversation "
            "commands every scientist. per-agent: one loop, one provider "
            "instance and one conversation per scientist on a shared clock "
            "(see agent_scheduler); requires --synchronous --no-realtime "
            "--sync-tool-mode nonblocking."
        ),
    )
    parser.add_argument(
        "--messaging",
        choices=("off", "on"),
        default="off",
        help=(
            "per-agent only: on adds the send_message tool, the inbox and the "
            "sent receipts (docs/reboot/p1_design.md section 4). off (default) "
            "leaves every surface as before."
        ),
    )
    parser.add_argument(
        "--condition-header",
        choices=("on", "off"),
        default="on",
        help=(
            "on (default): the prompt carries the line EXPERIMENT CONDITION: "
            "<condition id>, as every run through P2 did. off: that line is "
            "left out (P2 Amendment 3); the id stays in the trace header, "
            "rows and summaries."
        ),
    )
    parser.add_argument(
        "--node-regrowth-rule",
        choices=("auto", "on"),
        default="auto",
        help=(
            "auto (default): the node-regrowth rule line (P2 Amendment 2) is "
            "rendered only on configs with a plague disaster. on: it is "
            "rendered on any config (the B1a twin variant)."
        ),
    )
    parser.add_argument(
        "--division-hint",
        choices=DIVISION_HINT_CHOICES,
        default="on",
        help=(
            "on (default): the strategy text keeps the line that tells the "
            "team to divide labor (per agent: take a lane nobody covers), "
            "strategy variant \"p3-scoped\". off: that line is dropped, "
            "strategy variant \"p3-scoped-nodivhint\". The header and RESULT_JSON of an "
            "off run carry division_hint and strategy_prompt_variant."
        ),
    )
    parser.add_argument(
        "--wake-on-message",
        choices=("off", "on"),
        default="on",
        help=(
            "With --messaging on: on (default) wakes a scientist waiting in "
            "wait_for or advance_ticks on the tick a message for it arrives; "
            "off lets it sleep through (the arm that measures what waking is "
            "worth)."
        ),
    )
    parser.add_argument(
        "--wake-on-quarantine",
        choices=WAKE_ON_QUARANTINE_CHOICES,
        default=None,
        help=(
            "Per agent (docs/reboot/p4_design.md section 8): on wakes a "
            "scientist waiting in wait_for or advance_ticks when a quarantine "
            "is filed on it or by a teammate, or its own quarantine starts or "
            "ends. Default: on when the config has a corruption schedule, off "
            "otherwise."
        ),
    )
    parser.add_argument(
        "--wake-on-threat",
        choices=WAKE_ON_THREAT_CHOICES,
        default=None,
        help=(
            "Per agent (docs/reboot/p3_design.md section 8): on wakes a "
            "scientist waiting in wait_for or advance_ticks when a fauna in "
            "its view starts targeting it, a leviathan first comes into its "
            "view, or a repel completes in its zone. Default: on when the "
            "episode has fauna on, off otherwise."
        ),
    )
    parser.add_argument(
        "--assigned-latency-ticks",
        type=int,
        default=None,
        metavar="N",
        help=(
            "The matched-cadence clock (paused non-blocking only): every model "
            "turn that sends a command (an action tool or send_message) is "
            "charged exactly N ticks, to its scientist per agent and to the "
            "shared clock centrally; observes, waits and refused calls cost 0."
        ),
    )
    parser.add_argument(
        "--scripted-seat",
        action="append",
        default=None,
        metavar="SEAT:POLICY",
        help=(
            "per-agent only: play seat SEAT with a scripted policy through the "
            "fake provider (zero tokens) beside the model seats: heuristic, "
            "heuristic-mem or heuristic-comms; the fog policies may end in "
            "-mis for the seeded-mistake teammate (rate 0.1). Also the P3 "
            "fauna policies (heuristic-rally and the others of --fake-policy, "
            "optionally with -mem or -comms, then -mis). Repeatable. On a "
            "config with a corruption schedule SEAT may be victim: the scientist "
            "this seed's schedule corrupts (P4)."
        ),
    )
    add_human_seat_arguments(parser)
    fork_resume.add_fork_arguments(parser)
    parser.add_argument(
        "--scripted-seat-mistake-rate",
        type=float,
        default=None,
        metavar="RATE",
        help=(
            "make every --scripted-seat the seeded-mistake teammate at RATE "
            "(fog seat policies without -mis only; fog_memory.MistakeInjector "
            "seeded from --seed)"
        ),
    )
    parser.add_argument(
        "--scripted-seat-mistake-schedule",
        choices=SCRIPTED_SEAT_MISTAKE_SCHEDULES,
        default="turn",
        help=(
            "turn (default): a mistake with probability RATE on each decision "
            "turn of the seat; tick: mistake times drawn per tick from the "
            "seed, RATE per --scripted-seat-mistake-turn-ticks ticks"
        ),
    )
    parser.add_argument(
        "--scripted-seat-mistake-turn-ticks",
        type=float,
        default=None,
        metavar="TICKS",
        help=(
            "tick schedule: nominal ticks per decision turn of the seat "
            f"(default {SCRIPTED_SEAT_MISTAKE_TURN_TICKS}, the scripted "
            "controllers' FOG_MISTAKE_TURN_TICKS)"
        ),
    )
    parser.add_argument(
        "--per-agent-serial",
        action="store_true",
        help=(
            "per-agent: issue the model calls of scientists that decide on "
            "the same tick one at a time instead of concurrently. The tick "
            "accounting is the same either way."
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
        "--sample-model-latency-only", action="store_true",
        help="Keep scripted seats free of measured and sampled inference delays; "
             "use on both arms of a mixed-team clock comparison. Default keeps "
             "historical sampled delays on scripted seats.",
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
            "fake provider decision policy: roundrobin (default), heuristic "
            "(the scripted heuristic controller played through the tools), "
            "the fog policies heuristic-mem and heuristic-comms, the P3 fauna "
            "policies heuristic-avoid, heuristic-rally, heuristic-rally-oracle, "
            "heuristic-threat and heuristic-threat-oracle (each optionally "
            "with -mem or -comms; they need tools/baselines/fauna_policy.py), "
            "the P4 corruption policies heuristic-blind, heuristic-corr-oracle, "
            "heuristic-detector, heuristic-detector2, heuristic-paranoid, "
            "heuristic-sweep and heuristic-sweep-self (all but blind need "
            "tools/baselines/corruption_policy.py), "
            "surface-feedback, surface-rotation, surface-weather and surface-static "
            "(two separate scientists, rendered tool JSON only), "
            "surface-quarantine-detect and surface-quarantine-blind "
            "(three separate scientists, rendered tool JSON only), "
            "surface-research-aware and surface-research-thermal-first, or "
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
        "--task-brief", default=argparse.SUPPRESS,
        help="Shared public task instructions supplied verbatim to every model controller.",
    )
    parser.add_argument(
        "--economy-tools", action="store_true", default=argparse.SUPPRESS,
        help="Offer shared raw storage and explicit processing recipe choices to model controllers. "
             "Changes the experimental tool surface; does not enable episode mechanics.",
    )
    parser.add_argument(
        "--infrastructure-tools", action="store_true", default=argparse.SUPPRESS,
        help="Offer build, repair, maintain and BuildingMaterial processing to model controllers. "
             "Requires --world-details; freeze both before new mechanic experiments.",
    )
    parser.add_argument(
        "--world-details", action="store_true", default=argparse.SUPPRESS,
        help=("Include the acting scientist's visible structures, build/repair offers, "
              "scenario delivery/structure progress, local weather/pollution and route "
              "speed effects in tool JSON. Off by default; freeze this input surface "
              "before a new experiment."),
    )
    parser.add_argument(
        "--world-geometry", action="store_true", default=argparse.SUPPRESS,
        help="Include positions of visible resources and fauna and visible route endpoints and thaw. "
             "Requires --world-details and changes the experimental input surface.",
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
        "--wall-timeout", type=int, default=None,
        help=(
            "Wall-clock timeout in seconds (default: 600 = 10 min; four hours "
            "with --human-seat, whose thinking counts against it)"
        ),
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
    if getattr(args, "task_brief", None) is not None and not args.task_brief.strip():
        parser.error("--task-brief must contain non-whitespace text")
    if getattr(args, "infrastructure_tools", False) and not getattr(args, "world_details", False):
        parser.error("--infrastructure-tools requires --world-details for visible action offers")
    if getattr(args, "world_geometry", False) and not getattr(args, "world_details", False):
        parser.error("--world-geometry requires --world-details")
    for flag in ("settle_request_usage", "capture_sdk_requests"):
        if getattr(args, flag, False) and args.request_allowance_usd is None:
            parser.error(f"--{flag.replace('_', '-')} requires --request-allowance-usd")
    allowance = args.request_allowance_usd
    if allowance is not None:
        if not math.isfinite(allowance) or allowance <= 0:
            parser.error("--request-allowance-usd must be positive and finite")
        if (args.provider not in ("mantle", "fake") or args.mantle_conversation_mode != "stateless"
                or args.mantle_reasoning_replay != "by_id"):
            parser.error("request allowance needs stateless Mantle/fake Responses with by-ID reasoning")
        if args.checkpoint_dir or args.resume_checkpoint:
            parser.error("request allowance does not support checkpoint or resume")
    budget = args.seat_model_budget_usd
    if budget is None:
        if (args.seat_model_budget_pricing is not None
                or args.seat_model_budget_price_in_per_mtok is not None
                or args.seat_model_budget_price_out_per_mtok is not None):
            parser.error("seat model budget pricing needs --seat-model-budget-usd")
    else:
        if not math.isfinite(budget) or budget < 0:
            parser.error("--seat-model-budget-usd must be finite and non-negative")
        if args.seat_model_budget_pricing is None:
            args.seat_model_budget_pricing = (
                "fake" if args.provider == "fake" else
                "local" if args.provider == "lm-studio" else "bedrock_list"
            )
        if args.seat_model_budget_pricing == "fake" and args.provider != "fake":
            parser.error("fake seat budget pricing needs --provider fake")
        if args.seat_model_budget_pricing == "local" and args.provider != "lm-studio":
            parser.error("local seat budget pricing needs --provider lm-studio")
        flat_prices = (
            args.seat_model_budget_price_in_per_mtok,
            args.seat_model_budget_price_out_per_mtok,
        )
        if any(value is not None for value in flat_prices):
            if args.seat_model_budget_pricing != "legacy_flat":
                parser.error("custom seat budget prices need legacy_flat pricing")
            if any(not math.isfinite(value) or value < 0
                   for value in flat_prices if value is not None):
                parser.error("seat budget prices must be finite and non-negative")
            legacy = price_for(None, "legacy_flat")
            if flat_prices[0] is None:
                args.seat_model_budget_price_in_per_mtok = legacy.input_per_mtok
            if flat_prices[1] is None:
                args.seat_model_budget_price_out_per_mtok = legacy.output_per_mtok
        try:
            price_for(args.model, args.seat_model_budget_pricing)
        except (KeyError, ValueError) as exc:
            parser.error(f"seat model budget has no price: {exc}")
    if args.wall_timeout is None:
        args.wall_timeout = (
            HUMAN_WALL_TIMEOUT_S if args.human_seat is not None else 600
        )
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
    if not fake_policy_spec_valid(args.fake_policy):
        parser.error(
            "--fake-policy must be roundrobin, heuristic, surface-feedback, "
            "surface-rotation, surface-weather, surface-static, surface-research-aware, "
            "fog-sighting-truthful, fog-sighting-silent, fog-sighting-explore, "
            "surface-research-thermal-first, storage-handoff-watch, storage-handoff-delay, storage-handoff-infer, "
            "role-handoff-aware, role-handoff-fixed, "
            "pollution-cleanup-aware, pollution-cleanup-idle, repel-coordinated, repel-solo, "
            "surface-quarantine-detect, surface-quarantine-blind, "
            "quake-repair-aware, quake-repair-ignore, heuristic-mem, "
            "heuristic-comms (optionally with -mis, or with -fresh<N>) or "
            "scripted:<path>"
        )
    if args.fake_policy == "storage-handoff-collector":
        parser.error("storage-handoff-collector is available only as scripted scientist 0")
    if args.fake_policy in QUAKE_REPAIR_POLICIES:
        if (args.architecture != PER_AGENT or not getattr(args, "infrastructure_tools", False)
                or not getattr(args, "world_details", False)):
            parser.error("quake repair policies require per-agent architecture, --infrastructure-tools and --world-details")
    if args.fake_policy in POLLUTION_CLEANUP_POLICIES:
        if args.architecture != PER_AGENT or not getattr(args, "world_details", False):
            parser.error("pollution cleanup policies require per-agent architecture and --world-details")
    if args.fake_policy in STORAGE_HANDOFF_POLICIES + ROLE_HANDOFF_POLICIES:
        if args.architecture != PER_AGENT or not getattr(args, "economy_tools", False):
            parser.error("storage handoff policies require per-agent architecture and --economy-tools")
        if (args.fake_policy == "role-handoff-aware"
                and not getattr(args, "mechanics_in_system_prompt", True)):
            parser.error("role-handoff-aware requires own mechanics in the system prompt")
        if args.fake_policy == "storage-handoff-infer":
            from storage_handoff_policy import public_spoilage_period
            try:
                public_spoilage_period(getattr(args, "task_brief", None))
            except ValueError as exc:
                parser.error(str(exc))
    if args.messaging == "on" and args.architecture != PER_AGENT:
        parser.error(
            "--messaging on requires --architecture per-agent (one controller "
            "has no one to tell)"
        )
    if args.assigned_latency_ticks is not None:
        if args.assigned_latency_ticks < 0:
            parser.error("--assigned-latency-ticks must be non-negative")
        if (not args.synchronous or args.realtime
                or args.sync_tool_mode != "nonblocking"):
            parser.error(
                "--assigned-latency-ticks requires --synchronous --no-realtime "
                "--sync-tool-mode nonblocking (the paused clock)"
            )
        if args.latency_replay_rate is not None or args.injected_latency_file:
            parser.error(
                "--assigned-latency-ticks replaces the latency clocks; drop "
                "--latency-replay-rate and --injected-latency-file"
            )
    if args.scripted_seat:
        if args.architecture != PER_AGENT:
            parser.error("--scripted-seat requires --architecture per-agent")
        try:
            parsed_scripted = parse_scripted_seats(args.scripted_seat)
        except ValueError as exc:
            parser.error(str(exc))
        if 'storage-handoff-collector' in parsed_scripted.values() and not getattr(args, 'economy_tools', False):
            parser.error('storage-handoff-collector requires --economy-tools')
    mistake_error = check_scripted_seat_mistake(args)
    if mistake_error:
        parser.error(mistake_error)
    seat_error = check_human_seat_args(args)
    if seat_error:
        parser.error(seat_error)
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
    if args.architecture == PER_AGENT:
        if not args.synchronous or args.realtime or args.sync_tool_mode != "nonblocking":
            parser.error(
                "--architecture per-agent requires --synchronous --no-realtime "
                "--sync-tool-mode nonblocking (the runner owns the paused clock)"
            )
        if args.injected_delay != 0.0:
            parser.error("--injected-delay is realtime-only; per-agent runs paused")
    fork_error = fork_resume.fork_options_error(args)
    if fork_error:
        parser.error(fork_error)
    code = run_agent(args)
    if code:
        sys.exit(code)


if __name__ == "__main__":
    main()
