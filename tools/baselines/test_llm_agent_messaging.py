"""P1 work package WP4: the LLM messaging surface, the per-scientist fog
views and the leak test (docs/reboot/p1_design.md sections 4.2 to 4.5).

The pure tests at the top need no sim. The sim tests drive llm_agent.main()
with the fake provider (USD 0) and skip when the thaw-sim binary is not
built; the fog tests also skip when the fog configs (episodes/fog_*.toml,
work package WP2) are not in the checkout.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "tools" / "experiments"))

import llm_agent  # noqa: E402
from fake_responses_client import function_call_item  # noqa: E402
from openreward import server as server_mod  # noqa: E402
from openreward.observation import fog_team_json, is_fogged_episode  # noqa: E402
from openreward.server import (  # noqa: E402
    MESSAGE_KIND_COSTS,
    MESSAGE_TEXT_FREE_BYTES,
    MESSAGE_TEXT_MAX_BYTES,
    SendMessageParams,
    note_cost,
    plan_message,
)


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(),
    reason="thaw-sim binary not built in this checkout",
)
FOG_CONFIG = "fog_r60_1x"
requires_fog = pytest.mark.skipif(
    not (_ROOT / "episodes" / f"{FOG_CONFIG}.toml").is_file(),
    reason="fog configs (WP2) are not in this checkout",
)

RAW_TYPES = ("GeothermalOre", "CryoCrystal", "XenofloraSample")


# --------------------------------------------------------------------------- #
# Synthetic episode for the pure tests
# --------------------------------------------------------------------------- #
def _episode_info(perception=60.0):
    return {
        "zones": [
            {"zone_id": 0, "position": {"x": 0.0, "y": 0.0}},
            {"zone_id": 1, "position": {"x": -90.0, "y": 0.0}},
            {"zone_id": 2, "position": {"x": 90.0, "y": 0.0}},
            {"zone_id": 3, "position": {"x": 0.0, "y": 150.0}},
        ],
        "perception_range": perception,
        "bandwidth_budget": {"max": 10, "refill_per_tick": 1, "refill_every_ticks": 10},
        "params": {"comm_base_range": 200.0},
        "agent_count": 2,
    }


def _obs(tick, *, resources=(), zones=(0,), agents=(), messages=(), receipts=(),
         budget=10, in_range=(1,)):
    obs = {
        "tick": tick,
        "self_state": {"position": {"x": 0.0, "y": 0.0}, "current_zone": 0,
                       "location": {"kind": "in_zone", "zone_id": 0}},
        "visible_zones": [{"zone_id": z} for z in zones],
        "visible_resources": list(resources),
        "visible_agents": list(agents),
        "messages": list(messages),
        "available_actions": {
            "can_send_message": {"bandwidth_remaining": budget,
                                 "agents_in_comm_range": list(in_range)},
        },
        "base_status": {},
    }
    if receipts:
        obs["message_receipts"] = list(receipts)
    return obs


def _node(node_id, zone, rtype, qty, pos):
    return {"node_id": node_id, "zone_id": zone, "resource_type": rtype,
            "estimated_quantity": qty, "quantity_max": 80.0, "regen_rate": 0.003,
            "accessible": True, "position": {"x": pos[0], "y": pos[1]}}


def _message(sender, tick, payload):
    return {"sender": sender, "tick": tick, "payload": payload}


def _tracker(per_agent=True, fogged=True, messaging=True):
    return llm_agent.FogTracker(
        _episode_info(), 2, per_agent=per_agent, fogged=fogged, messaging=messaging,
    )


def _feed(tracker, agent_id, obs):
    tracker._listen(agent_id, obs)
    tracker.sync()


# --------------------------------------------------------------------------- #
# send_message: validation and cost
# --------------------------------------------------------------------------- #
def _plan(budget=10, **kwargs):
    kinds = {k: kwargs.pop(k) for k in ("ping_kinds",) if k in kwargs}
    if kwargs.get("kind") == "ping":
        kinds.setdefault("ping_kinds", True)
    params = SendMessageParams(agent_id=0, **kwargs)
    return plan_message(params, episode_info=_episode_info(), agent_count=2,
                        tick=5, bandwidth_remaining=budget, **kinds)


def test_message_costs_follow_the_protocol():
    assert _plan(to="all", kind="sighting", zone=2, resource_type="CryoCrystal",
                 quantity=30).cost == 2
    assert _plan(to=1, kind="claim", zone=2, eta_ticks=40).cost == 1
    assert note_cost("x" * 16) == 1
    assert note_cost("x" * 17) == 2
    assert note_cost("x" * 40) == 3
    assert note_cost("x" * 120) == 1 + 7
    plan = _plan(to="all", kind="claim", zone=1, resource_type="GeothermalOre",
                 eta_ticks=10, note="x" * 40)
    assert plan.kinds == ["claim", "note"] and plan.cost == 1 + 3
    assert len(plan.actions) == 2
    sighting = _plan(to="all", kind="sighting", zone=2, resource_type="cryocrystal",
                     quantity=12.5).actions[0]["SendMessage"]
    assert sighting["target"] == "Broadcast"
    assert sighting["message"]["payload"]["ResourceSighting"]["position"] == {"x": 90.0, "y": 0.0}
    assert sighting["message"]["payload"]["ResourceSighting"]["resource_type"] == "CryoCrystal"
    targeted = _plan(to="1", kind="note", note="hello")
    assert targeted.actions[0]["SendMessage"]["target"] == {"Agent": 1}


@pytest.mark.parametrize("kwargs, reason", [
    ({"to": "all", "kind": "shout", "note": "x"}, "kind must be"),
    ({"to": 0, "kind": "note", "note": "x"}, "names yourself"),
    ({"to": 7, "kind": "note", "note": "x"}, "no teammate 7"),
    ({"to": "all", "kind": "sighting", "zone": 9, "resource_type": "CryoCrystal",
      "quantity": 1}, "zone 9 does not exist"),
    ({"to": "all", "kind": "claim", "zone": 1, "resource_type": "Gold"}, "resource_type must"),
    ({"to": "all", "kind": "sighting", "zone": 1, "quantity": 3}, "needs resource_type"),
    ({"to": "all", "kind": "note"}, "needs note text"),
    ({"to": "all", "kind": "note", "note": "x" * (MESSAGE_TEXT_MAX_BYTES + 1)}, "limit is 120"),
])
def test_invalid_calls_are_refused_before_sending(kwargs, reason):
    with pytest.raises(ValueError, match=reason):
        _plan(**kwargs)


def test_a_call_over_the_budget_is_refused_whole():
    with pytest.raises(ValueError, match="costs 5 units and 4 remain"):
        _plan(budget=4, to="all", kind="sighting", zone=1,
              resource_type="GeothermalOre", quantity=4, note="x" * 40)


def test_server_cost_constants_mirror_the_rules_file():
    rules = json.loads((_ROOT / "thaw-rules.json").read_text())
    send = rules["actions"]["send_message"]
    costs = {k: v["bandwidth_cost"] for k, v in send["message_types"].items()}
    assert costs["ResourceSighting"] == MESSAGE_KIND_COSTS["sighting"]
    assert costs["Intent"] == MESSAGE_KIND_COSTS["claim"]
    assert costs["Note"] == MESSAGE_KIND_COSTS["note"]
    assert send["text_free_bytes"] == MESSAGE_TEXT_FREE_BYTES
    assert send["text_max_bytes"] == MESSAGE_TEXT_MAX_BYTES


def test_the_tool_description_states_budget_refill_and_range():
    tool = llm_agent.send_message_tool(_episode_info())
    text = tool["function"]["description"]
    assert "at most 10 units" in text
    assert "1 unit every 10 ticks" in text
    assert "within 200 units" in text
    assert "a 40-byte note costs 3" in text
    assert "tick t+1" in text
    assert tool["function"]["parameters"]["required"] == ["to", "kind"]

    delayed = _episode_info()
    delayed["bandwidth_budget"]["delivery_delay_ticks"] = 2
    delayed_text = llm_agent.send_message_tool(delayed)["function"]["description"]
    assert "queued (charged on the send tick" in delayed_text
    assert "final delivered or out_of_range receipt on arrival" in delayed_text
    assert "tick t+3" in delayed_text

    delayed["bandwidth_budget"]["drop_chance"] = 0.25
    noisy_text = llm_agent.send_message_tool(delayed)["function"]["description"]
    assert "dropped (0.25 chance of loss when in range" in noisy_text
    assert "final delivered, dropped, or out_of_range" in noisy_text


# --------------------------------------------------------------------------- #
# FogTracker: memory, inbox, receipts, render
# --------------------------------------------------------------------------- #
def test_memory_records_seen_and_told_nodes_and_unseen_zones():
    tracker = _tracker()
    _feed(tracker, 0, _obs(3, zones=(0, 2), resources=[
        _node(7, 2, "CryoCrystal", 55.0, (90.0, 0.0))]))
    _feed(tracker, 0, _obs(4, messages=[_message(1, 4, {"ResourceSighting": {
        "position": {"x": -90.0, "y": 0.0}, "resource_type": "GeothermalOre",
        "quantity": 21.0}})]))
    known = tracker.known_nodes(0)
    assert [(n["node_id"], n["zone"], n["type"], n["quantity"], n["known_at_tick"],
             n["source"]) for n in known] == [
        (None, 1, "GeothermalOre", 21.0, 4, "told by 1 at tick 4"),
        (7, 2, "CryoCrystal", 55.0, 3, "seen"),
    ]
    assert tracker.unseen_zones(0) == [1, 3]
    # Scientist 1 saw and was told nothing.
    assert tracker.known_nodes(1) == [] and tracker.unseen_zones(1) == [0, 1, 2, 3]
    trace = tracker.trace_known_nodes(0)
    assert trace[1] == {"node_id": 7, "zone": 2, "resource_type": "CryoCrystal",
                        "quantity": 55.0, "last_seen_tick": 3, "source": "seen"}


def test_inbox_keys_count_each_senders_messages_of_a_tick():
    tracker = _tracker()
    note = {"Note": {"text": "going east"}}
    claim = {"Intent": {"zone_id": 2, "resource_type": "CryoCrystal", "eta_ticks": 40}}
    _feed(tracker, 1, _obs(9, messages=[_message(0, 9, claim), _message(0, 9, note)]))
    assert tracker.has_unread(1) and not tracker.has_unread(0)
    info = {}
    text = tracker.render(1, {"tick": 9, "agent": {"id": 1}, "available_actions": {}},
                          _obs(9), 6000, info)
    payload = json.loads(text)
    assert info["inbox_rendered"] == [[0, 9, 0], [0, 9, 1]]
    assert payload["inbox"] == [
        {"tick": 9, "from": 0, "kind": "claim", "zone": 2, "resource_type": "CryoCrystal",
         "eta_ticks": 40},
        {"tick": 9, "from": 0, "kind": "note", "text": "going east"},
    ]
    assert payload["available_actions"]["can_send_message"] == {
        "bandwidth_remaining": 10, "agents_in_comm_range": []}
    # Rendering drained the inbox.
    assert not tracker.has_unread(1)
    again = json.loads(tracker.render(1, {"tick": 10}, _obs(10), 6000, {}))
    assert again["inbox"] == []


def test_receipts_are_rendered_once_as_sent_and_counted():
    tracker = _tracker()
    receipt = {"tick": 6, "target": {"Agent": 1}, "kind": "Intent", "cost": 1,
               "status": "out_of_range", "delivered_to": []}
    _feed(tracker, 0, _obs(6, receipts=[receipt]))
    payload = json.loads(tracker.render(0, {"tick": 6}, _obs(6), 6000, {}))
    assert payload["sent"] == [{"tick": 6, "to": 1, "kind": "claim", "cost": 1,
                                "status": "out_of_range", "delivered_to": []}]
    assert tracker.result_block(0)["messages_sent"] == 1
    assert tracker.result_block(0)["bandwidth_charged"] == 1
    assert json.loads(tracker.render(0, {"tick": 7}, _obs(7), 6000, {}))["sent"] == []


def test_the_inbox_survives_a_payload_over_budget():
    tracker = _tracker()
    messages = [_message(1, 12, {"Note": {"text": f"n{i:02d} " + "x" * 100}})
                for i in range(25)]
    _feed(tracker, 0, _obs(12, messages=messages))
    big = {
        "tick": 12, "agent": {"id": 0}, "base": {},
        "available_actions": {"can_gather": []},
        "events": ["e" * 400], "messages": [{"m": "x" * 400}],
        "team": [{"agent_id": 1}] * 30,
        "world": [{"zone_id": z, "resources": [{"node_id": z, "type": "CryoCrystal"}] * 20}
                  for z in range(8)],
    }
    info = {}
    text = tracker.render(0, big, _obs(12), 5000, info)
    payload = json.loads(text)
    assert len(text) <= 5000
    assert "world" in payload["_truncated"]
    assert payload["inbox"], "the inbox was dropped for budget"
    shown = len(payload["inbox"])
    assert shown + payload["inbox_omitted"] == 25
    assert len(info["inbox_rendered"]) == shown
    assert info["inbox_rendered"][-1] == [1, 12, 24]


def test_the_fog_team_block_reads_only_the_scientists_view():
    info = _episode_info()
    obs = _obs(20, agents=[{"agent_id": 1, "position": {"x": 90.0, "y": 0.0},
                            "apparent_action": "gathering", "is_exhausted": False}])
    assert fog_team_json(0, obs, info, {}) == [
        {"agent_id": 1, "in_view": True, "zone": 2, "action": "gathering",
         "is_exhausted": False}]
    later = _obs(40)
    assert fog_team_json(0, later, info, {1: {"tick": 20, "zone": 2}}) == [
        {"agent_id": 1, "in_view": False, "last_seen_zone": 2, "last_seen_tick": 20}]
    assert fog_team_json(0, later, info, {}) == []


def test_fog_is_perception_below_the_map_extent():
    assert is_fogged_episode(_episode_info(60.0))
    assert not is_fogged_episode(_episode_info(10000.0))
    extent = 180.0  # zone 1 to zone 2
    assert is_fogged_episode(_episode_info(extent - 1))
    assert not is_fogged_episode(_episode_info(extent))


# --------------------------------------------------------------------------- #
# Per-scientist views (fog_view) and the compaction record
# --------------------------------------------------------------------------- #
class _StubBridge:
    def __init__(self, all_obs):
        self.all_obs = all_obs

    def get_all_latest(self):
        return dict(self.all_obs)

    def get_latest_observation(self, agent_id):
        return self.all_obs.get(agent_id)


def _stub_env(fogged=True, per_agent=True, tracker=None):
    env = server_mod.ThawEnvironment.__new__(server_mod.ThawEnvironment)
    server_mod.ThawEnvironment.__init__(env, task_spec={})
    a0 = _obs(30, resources=[_node(7, 2, "CryoCrystal", 50.0, (90.0, 0.0))])
    a0["self_state"]["inventory"] = []
    a1 = _obs(30, resources=[_node(9, 1, "GeothermalOre", 40.0, (-90.0, 0.0))])
    a1["self_state"] = {"current_zone": 1, "energy": 70.0, "inventory": [],
                        "location": {"kind": "in_zone", "zone_id": 1}}
    for obs in (a0, a1):
        obs["last_action_outcome"] = {"result": "pending",
                                      "action_executed": {"action_type": "Move"}}
    env.bridge = _StubBridge({0: a0, 1: a1})
    env.episode_info = _episode_info()
    env.fogged = fogged
    env._commanded_target_zones = {0: 2, 1: 3}
    env._command_history = [(10, 0, "move_to(target_zone=2) @ Z0"),
                            (11, 1, "move_to(target_zone=3) @ Z0")]
    env.configure_fog_views(per_agent=per_agent, tracker=tracker)
    return env


def test_fog_view_filters_every_input_to_one_scientist():
    env = _stub_env()
    view = server_mod.fog_view(env, 0)
    assert view.filtered
    assert list(view.all_obs) == [0]
    assert view.commanded_targets == {0: 2}
    assert [c[1] for c in view.recent_commands] == [0]
    full = server_mod.fog_view(_stub_env(fogged=False), 0)
    assert not full.filtered and sorted(full.all_obs) == [0, 1]
    assert full.commanded_targets == {0: 2, 1: 3} and len(full.recent_commands) == 2
    central = server_mod.fog_view(_stub_env(per_agent=False), 0)
    assert not central.filtered


def test_the_compaction_record_is_one_scientists_view_under_fog():
    tracker = _tracker()
    env = _stub_env(tracker=tracker)
    for agent_id, obs in env.bridge.all_obs.items():
        _feed(tracker, agent_id, obs)
    snap = llm_agent.build_state_snapshot(env, 0)
    assert [a["agent_id"] for a in snap["agents"]] == [0]
    assert snap["agents"][0]["target_zone"] == 2
    assert [c["agent_id"] for c in snap["recent_commands"]] == [0]
    assert [n["node_id"] for n in snap["nodes"]] == [7]
    # The team record is unchanged outside the fog views.
    team = llm_agent.build_state_snapshot(_stub_env(fogged=False))
    assert [a["agent_id"] for a in team["agents"]] == [0, 1]
    assert sorted(n["node_id"] for n in team["nodes"]) == [7, 9]
    assert llm_agent.build_state_snapshot(_stub_env(fogged=False), 0) == team


def test_the_terminal_text_is_the_scientists_own_view_under_fog():
    env = _stub_env()
    env._resolved_terminal = {"outcome": "loss"}
    env._terminal_reward = 0.0
    text = env._terminal_text(1)
    assert "AGENT 1 (you commanded this agent)" in text
    assert "a0 move_to" not in text and "Agent 0: Zone" not in text


# --------------------------------------------------------------------------- #
# System text and schema
# --------------------------------------------------------------------------- #
def test_the_messaging_arm_replaces_the_no_channel_sentences():
    silent = llm_agent.per_agent_preamble(0, 2, "paused")
    talk = llm_agent.per_agent_preamble(0, 2, "paused", messaging=True)
    assert "there is no messaging channel" in silent
    assert "there is no messaging channel" not in talk
    assert "send_message" in talk and "costs bandwidth" in talk
    assigned = llm_agent.per_agent_preamble(0, 2, "paused", assigned_latency_ticks=32)
    assert "lands 32 ticks after the observation it answers" in assigned
    base = llm_agent.build_system_message(
        "PROMPT", episode_info=_episode_info(), controlled_agent_id=0, agent_count=2,
        clock_mode="paused",
    )
    assert "NODE DIRECTORY" in base and "not part of this evaluation" in base
    fog = llm_agent.build_system_message(
        "PROMPT", episode_info=_episode_info(), controlled_agent_id=0, agent_count=2,
        clock_mode="paused", fogged=True, messaging=True,
    )
    assert "NODE DIRECTORY" not in fog
    assert "not part of this evaluation" not in fog
    assert "known_nodes lists every node seen or told about" in fog
    assert "within 60 units" in fog


def test_only_the_per_agent_messaging_arm_offers_send_message():
    central = llm_agent.build_tools(2, synchronous=True, sync_tool_mode="nonblocking")
    per_agent = llm_agent.build_tools(2, synchronous=True, sync_tool_mode="nonblocking",
                                      controlled_agent_id=0)
    for tools in (central, per_agent):
        assert "send_message" not in {t["function"]["name"] for t in tools}
    argv = ["llm_agent.py", "--provider", "fake", "--synchronous", "--no-realtime",
            "--sync-tool-mode", "nonblocking", "--messaging", "on"]
    with mock.patch.object(sys, "argv", argv), pytest.raises(SystemExit):
        with contextlib.redirect_stderr(io.StringIO()):
            llm_agent.main()


def test_scripted_seats_parse_and_reject_bad_entries():
    assert llm_agent.parse_scripted_seats(["1:heuristic-comms"], 2) == {1: "heuristic-comms"}
    assert llm_agent.parse_scripted_seats(["1:heuristic-comms-mis"]) == {1: "heuristic-comms-mis"}
    for bad in (["1"], ["x:heuristic"], ["1:oracle"], ["1:heuristic-mis"],
                ["1:heuristic", "1:heuristic-mem"]):
        with pytest.raises(ValueError):
            llm_agent.parse_scripted_seats(bad)
    with pytest.raises(ValueError):
        llm_agent.parse_scripted_seats(["2:heuristic"], 2)



def _mistake_args(**overrides):
    values = dict(scripted_seat=["1:heuristic-comms"], scripted_seat_mistake_rate=0.03,
                  scripted_seat_mistake_schedule="turn",
                  scripted_seat_mistake_turn_ticks=None)
    values.update(overrides)
    return argparse.Namespace(**values)


def test_scripted_seat_mistake_options():
    check = llm_agent.check_scripted_seat_mistake
    mistake = llm_agent.scripted_seat_mistake
    assert check(_mistake_args()) is None
    assert mistake(_mistake_args()) == {"rate": 0.03, "schedule": "turn", "turn_ticks": None}
    assert mistake(_mistake_args(scripted_seat_mistake_schedule="tick")) == {
        "rate": 0.03, "schedule": "tick",
        "turn_ticks": float(llm_agent.SCRIPTED_SEAT_MISTAKE_TURN_TICKS),
    }
    assert llm_agent.SCRIPTED_SEAT_MISTAKE_TURN_TICKS == 64
    assert mistake(_mistake_args(scripted_seat_mistake_rate=None)) is None
    assert check(_mistake_args(scripted_seat_mistake_rate=None)) is None
    for bad in (
        _mistake_args(scripted_seat=None),
        _mistake_args(scripted_seat=["1:heuristic"]),
        _mistake_args(scripted_seat=["1:heuristic-comms-mis"]),
        _mistake_args(scripted_seat_mistake_rate=1.5),
        _mistake_args(scripted_seat_mistake_turn_ticks=32.0),
        _mistake_args(scripted_seat_mistake_rate=None,
                      scripted_seat_mistake_schedule="tick"),
    ):
        assert check(bad), bad
    argv = ["llm_agent.py", "--provider", "fake", "--synchronous", "--no-realtime",
            "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
            "--scripted-seat", "1:heuristic", "--scripted-seat-mistake-rate", "0.1"]
    with mock.patch.object(sys, "argv", argv), pytest.raises(SystemExit), \
            contextlib.redirect_stderr(io.StringIO()):
        llm_agent.main()

# --------------------------------------------------------------------------- #
# The leak scanner (section 4.3) and its negative control
# --------------------------------------------------------------------------- #
class Allowed:
    """What one scientist may know: node ids and (zone, type) pairs it saw
    or was told, and (teammate, zone) positions it saw."""

    def __init__(self):
        self.nodes = set()
        self.pairs = set()
        self.teammate_zones = set()


def allowed_from_observations(observations, episode_info):
    from openreward.observation import zone_at_position

    out = {}
    for agent_id, seen in observations.items():
        allowed = out.setdefault(agent_id, Allowed())
        for obs in seen:
            for res in obs.get("visible_resources") or []:
                allowed.nodes.add(res.get("node_id"))
                allowed.pairs.add((res.get("zone_id"), res.get("resource_type")))
            for va in obs.get("visible_agents") or []:
                allowed.teammate_zones.add(
                    (va.get("agent_id"), zone_at_position(va.get("position") or {}, episode_info))
                )
            for message in obs.get("messages") or []:
                payload = message.get("payload") or {}
                if "ResourceSighting" in payload:
                    body = payload["ResourceSighting"]
                    zone = zone_at_position(body["position"], episode_info, radius=float("inf"))
                    allowed.pairs.add((zone, body["resource_type"]))
                if "Intent" in payload:
                    body = payload["Intent"]
                    allowed.pairs.add((body.get("zone_id"), body.get("resource_type")))
    return out


_TEXT_RULES = [
    (re.compile(r"NODE DIRECTORY"), "node_directory"),
    (re.compile(r"AGENT (\d+) \(you commanded this agent\)"), "foreign_render"),
    (re.compile(r"\[t=\s*\d+\] a(\d+) "), "teammate_command"),
    (re.compile(r"Agent (\d+): (?:Zone \d+|on R\d+) \|"), "teammate_status"),
    (re.compile(r"\] agent(\d+):"), "teammate_action_history"),
]


def scan_text(text, agent_id, allowed, where, leaks):
    for pattern, kind in _TEXT_RULES:
        for match in pattern.finditer(text):
            if kind == "node_directory" or int(match.group(1)) != agent_id:
                leaks.append((where, kind, match.group(0)))
    for match in re.finditer(r"node_(\d+)", text):
        if int(match.group(1)) not in allowed.nodes:
            leaks.append((where, "node_id", match.group(0)))


def scan_json(value, agent_id, allowed, where, leaks, parent_zone=None):
    if isinstance(value, list):
        for item in value:
            scan_json(item, agent_id, allowed, where, leaks, parent_zone)
        return
    if not isinstance(value, dict):
        if isinstance(value, str):
            scan_text(value, agent_id, allowed, where, leaks)
        return
    node = value.get("node_id")
    if isinstance(node, int) and node not in allowed.nodes:
        leaks.append((where, "node_id", node))
    rtype = value.get("type", value.get("resource_type"))
    if rtype in RAW_TYPES:
        zone = value.get("zone", value.get("zone_id", parent_zone))
        if zone is not None and (zone, rtype) not in allowed.pairs:
            leaks.append((where, "zone_resource", (zone, rtype)))
    other = value.get("agent_id")
    if isinstance(other, int) and other != agent_id:
        if "command" in value:
            leaks.append((where, "teammate_command", value))
        if "energy" in value or "inventory" in value or "target_zone" in value:
            leaks.append((where, "teammate_state", value))
        for key in ("zone", "last_seen_zone", "zone_id"):
            zone = value.get(key)
            if zone is not None and (other, zone) not in allowed.teammate_zones:
                leaks.append((where, "teammate_position", (other, key, zone)))
    child_zone = value.get("zone_id") if "resources" in value else parent_zone
    for key, item in value.items():
        scan_json(item, agent_id, allowed, where, leaks, child_zone)


# Headings the provider puts in front of a JSON block when it assembles a
# compaction input (llm_providers._compaction_input) or a state snapshot.
_JSON_BLOCK_PREFIXES = (
    llm_agent.STATE_SNAPSHOT_PREFIX,
    "Current state snapshot:\n",
    "LAST TOOL RESULT:\n",
)


def _scan_block(block, agent_id, allowed, where, leaks):
    body = block
    for prefix in _JSON_BLOCK_PREFIXES:
        if body.startswith(prefix):
            body = body[len(prefix):]
            break
    try:
        value = json.loads(body)
    except ValueError:
        value = None
    if isinstance(value, (dict, list)):
        scan_json(value, agent_id, allowed, where, leaks)
    else:
        scan_text(block, agent_id, allowed, where, leaks)


def scan_string(text, agent_id, allowed, where, leaks):
    """Scan one string: as JSON when it is JSON, else block by block (a
    compaction input joins its snapshot, last tool results and text with
    blank lines), each block as JSON when it parses and as text otherwise."""
    _scan_block(text, agent_id, allowed, where, leaks)
    blocks = text.split("\n\n")
    if len(blocks) > 1:
        for block in blocks:
            _scan_block(block, agent_id, allowed, where, leaks)


def request_strings(kwargs):
    """Every string a model request carries: the instructions and each
    input item's text or tool output."""
    out = []
    if isinstance(kwargs.get("instructions"), str):
        out.append(kwargs["instructions"])
    for item in kwargs.get("input") or []:
        if not isinstance(item, dict):
            continue
        if item.get("type") == "function_call_output":
            out.append(str(item.get("output") or ""))
            continue
        content = item.get("content")
        if isinstance(content, str):
            out.append(content)
        elif isinstance(content, list):
            out.extend(str(part.get("text") or "") for part in content
                       if isinstance(part, dict))
    return out


def test_the_leak_scanner_catches_every_kind_of_leak():
    allowed = Allowed()
    allowed.nodes = {7}
    allowed.pairs = {(2, "CryoCrystal")}
    allowed.teammate_zones = {(1, 2)}
    cases = {
        "node_id": {"world": [{"zone_id": 2, "resources": [{"node_id": 9, "type": "CryoCrystal"}]}]},
        "zone_resource": {"known_nodes": [{"node_id": None, "zone": 1, "type": "GeothermalOre"}]},
        "teammate_position": {"team": [{"agent_id": 1, "in_view": False, "last_seen_zone": 3}]},
        "teammate_state": {"agents": [{"agent_id": 1, "zone_id": 2, "energy": 50}]},
        "teammate_command": {"recent_commands": [{"tick": 3, "agent_id": 1, "command": "x"}]},
    }
    for kind, value in cases.items():
        leaks = []
        scan_json(value, 0, allowed, "case", leaks)
        assert kind in {k for _, k, _ in leaks}, (kind, leaks)
    clean = {"world": [{"zone_id": 2, "resources": [{"node_id": 7, "type": "CryoCrystal"}]}],
             "team": [{"agent_id": 1, "in_view": True, "zone": 2}],
             "agents": [{"agent_id": 0, "energy": 50}]}
    leaks = []
    scan_json(clean, 0, allowed, "clean", leaks)
    assert leaks == []
    texts = {
        "node_directory": "NODE DIRECTORY (initial nodes per zone)",
        "foreign_render": "AGENT 1 (you commanded this agent):",
        "teammate_command": "RECENT COMMANDS:\n  [t=  120] a1 move_to(target_zone=3) @ Z0",
        "teammate_status": "TEAM STATUS:\n  Agent 1: Zone 3 | Energy 90/100 | move | clean",
        "teammate_action_history": "[t12] agent1:move_to->Move dispatched",
        "node_id": "gather(node_9)",
    }
    for kind, text in texts.items():
        leaks = []
        scan_string(text, 0, allowed, "text", leaks)
        assert kind in {k for _, k, _ in leaks}, (kind, leaks)
    leaks = []
    scan_string("RECENT COMMANDS:\n  [t=  1] a0 gather(node_7) @ Z2\nAgent 1: moving",
                0, allowed, "own", leaks)
    assert leaks == []


# --------------------------------------------------------------------------- #
# Sim tests
# --------------------------------------------------------------------------- #
def _run(tmp_path, *, tag, config="level1_1x", policy="heuristic", max_steps=40,
         seed=1, extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", str(seed),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", policy,
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"messaging/{tag}/seed-{seed}", "--wall-timeout", "900",
        "--per-agent-serial", *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [l for l in out.getvalue().splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-2000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    header = rows[0]
    return result, header, [r for r in rows if r.get("record_type") == "step"]


def _call(call_id, name, args):
    return {"output": [function_call_item(call_id, name, args)]}


def _script(tmp_path, per_agent):
    path = tmp_path / "script.json"
    path.write_text(json.dumps({"agents": {
        str(agent): [_call(f"a{agent}-{i}", name, args) for i, (name, args) in enumerate(turns)]
        for agent, turns in per_agent.items()
    }}))
    return f"scripted:{path}"


def _rows(steps, agent_id, name=None):
    return [r for r in steps if r["agent_id"] == agent_id
            and (name is None or r["action_name"] == name)]


@requires_sim
def test_a_message_wakes_a_waiting_recipient_on_the_delivery_tick(tmp_path):
    policy = _script(tmp_path, {
        0: [("send_message", {"to": "all", "kind": "note", "note": "hello"}),
            ("advance_ticks", {"ticks": 200}), ("advance_ticks", {"ticks": 200})],
        1: [("advance_ticks", {"ticks": 50}), ("advance_ticks", {"ticks": 50}),
            ("advance_ticks", {"ticks": 50})],
    })
    result, header, steps = _run(tmp_path, tag="wake", policy=policy, max_steps=3,
                                 extra_args=("--messaging", "on"))
    assert header["messaging"] == "on" and header["wake_on_message"] == "on"
    send = _rows(steps, 0, "send_message")[0]
    t = send["tick_before"]
    receipts = send["message_receipts"]
    assert [r["status"] for r in receipts] == ["delivered"] and receipts[0]["tick"] == t + 1
    wakes = _rows(steps, 1, "wake_on_message")
    assert len(wakes) == 1
    assert wakes[0]["scientist"] == 1 and wakes[0]["tick"] == t + 1
    assert wakes[0]["waiting_call"] == "advance_ticks"
    assert wakes[0]["ticks_cut"] == 50 - 1
    first = _rows(steps, 1, "advance_ticks")[0]
    assert first["tick_after"] == t + 1
    assert first["inbox_rendered"] == [[0, t + 1, 0]]
    assert json.loads(first["tool_result_content"])["inbox"][0]["text"] == "hello"
    assert result["per_agent"]["1"]["wake_on_message"] == 1
    assert result["per_agent"]["1"]["messages_received"] == 1
    assert result["per_agent"]["0"]["messages_sent"] == 1


@requires_sim
def test_without_wake_the_message_waits_for_the_recipients_next_turn(tmp_path):
    policy = _script(tmp_path, {
        0: [("send_message", {"to": 1, "kind": "note", "note": "hello"}),
            ("advance_ticks", {"ticks": 200}), ("advance_ticks", {"ticks": 200})],
        1: [("advance_ticks", {"ticks": 50}), ("advance_ticks", {"ticks": 50}),
            ("advance_ticks", {"ticks": 50})],
    })
    _, header, steps = _run(tmp_path, tag="nowake", policy=policy, max_steps=3,
                            extra_args=("--messaging", "on", "--wake-on-message", "off"))
    assert header["wake_on_message"] == "off"
    t = _rows(steps, 0, "send_message")[0]["tick_before"]
    assert not _rows(steps, 1, "wake_on_message")
    first = _rows(steps, 1, "advance_ticks")[0]
    assert first["tick_after"] == t + 50
    assert first["inbox_rendered"] == [[0, t + 1, 0]]


@requires_sim
def test_a_round_with_one_send_and_one_move_advances_one_tick(tmp_path):
    policy = _script(tmp_path, {
        0: [("send_message", {"to": "all", "kind": "claim", "zone": 1,
                              "resource_type": "GeothermalOre", "eta_ticks": 80}),
            ("observe", {}), ("observe", {})],
        1: [("move_to", {"target_zone": 1}), ("observe", {}), ("observe", {})],
    })
    _, _, steps = _run(tmp_path, tag="round", policy=policy, max_steps=3,
                       extra_args=("--messaging", "on"))
    send = _rows(steps, 0, "send_message")[0]
    move = _rows(steps, 1, "move_to")[0]
    assert send["tick_before"] == move["tick_before"]
    assert send["tick_after"] == move["tick_after"] == send["tick_before"] + 1
    assert send["action_result"] == "delivered"
    assert move["action_result"] in ("started", "pending")
    # The send did not become the sender's action.
    obs = json.loads(send["tool_result_content"])
    assert (obs["agent"]["last_action_outcome"] or {}).get("action_executed", {}).get(
        "action_type") != "send_message"
    # The deciding recipient reads it in the first observation it gets on or
    # after the delivery tick.
    observe = _rows(steps, 1, "observe")[0]
    assert observe["tick_before"] >= send["tick_before"] + 1
    assert observe["inbox_rendered"] == [[0, send["tick_before"] + 1, 0]]


@requires_sim
def test_a_refused_send_costs_nothing_and_says_why(tmp_path):
    policy = _script(tmp_path, {
        0: [("send_message", {"to": "all", "kind": "note", "note": "x" * 150}),
            ("observe", {})],
        1: [("observe", {}), ("observe", {})],
    })
    _, _, steps = _run(tmp_path, tag="refused", policy=policy, max_steps=2,
                       extra_args=("--messaging", "on"))
    row = _rows(steps, 0, "send_message")[0]
    assert row["action_result"] == "rejected"
    assert row["tick_after"] == row["tick_before"]
    assert "limit is 120" in json.loads(row["tool_result_content"])["action"]["detail"]


@requires_sim
@requires_fog
def test_fake_comms_episode_writes_what_the_readouts_read(tmp_path):
    from fog_readouts import events_from_rows

    result, header, steps = _run(
        tmp_path, tag="comms", config=FOG_CONFIG, policy="heuristic-comms",
        max_steps=150, extra_args=("--messaging", "on"),
    )
    assert header["fogged"] is True and header["perception_range"] == 60.0
    assert header["bandwidth"] == {"max": 10, "refill_per_tick": 1, "refill_every_ticks": 10}
    sends = [r for r in steps if r["action_name"] == "send_message"]
    assert sends and all(r["message_receipts"] for r in sends)
    events = events_from_rows([header, *steps], source="trace")
    assert len(events["sends"]) == sum(len(r["message_receipts"]) for r in sends)
    assert events["renders"] and events["wakes"]
    index = {(s["agent"], s["receipt"]["tick"], s["seq"]) for s in events["sends"]}
    rendered = {(k["from"], k["tick"], k["seq"]) for r in events["renders"] for k in r["keys"]}
    assert rendered and rendered <= index
    for row in steps:
        if row["action_name"] in ("terminal_state", "final_state"):
            continue
        assert "known_node_count" in row and "unseen_zone_count" in row
    rendering = [r for r in steps if r.get("known_nodes") is not None]
    assert rendering and all(
        set(n) == {"node_id", "zone", "resource_type", "quantity", "last_seen_tick", "source"}
        for r in rendering for n in r["known_nodes"])
    assert result["per_agent"]["0"]["messages_sent"] > 0




def test_fresh_delay_policy_specs_parse():
    assert llm_agent._split_fresh("heuristic-comms-fresh32") == ("heuristic-comms", 32)
    assert llm_agent._split_fresh("heuristic-mem-fresh8") == ("heuristic-mem", 8)
    assert llm_agent._split_fresh("heuristic-comms") == ("heuristic-comms", 0)
    assert llm_agent.fake_policy_spec_valid("heuristic-comms-fresh32")
    for bad in ("heuristic-fresh32", "heuristic-comms-fresh0", "heuristic-comms-freshx",
                "roundrobin-fresh4"):
        assert not llm_agent.fake_policy_spec_valid(bad)


@requires_sim
@requires_fog
def test_fresh_delay_variant_waits_before_every_command(tmp_path):
    """heuristic-comms-fresh16: every command follows an uncharged 16-tick
    wait on the paused clock, and the decision is taken at the wait's end."""
    _, _, steps = _run(
        tmp_path, tag="fresh", config=FOG_CONFIG, policy="heuristic-comms-fresh16",
        max_steps=60, extra_args=("--messaging", "on"),
    )
    commands = {"move_to", "gather", "process", "deposit", "repel", "send_message"}
    for aid in (0, 1):
        rows = [r for r in steps if r.get("agent_id") == aid]
        sent = [i for i, r in enumerate(rows) if r["action_name"] in commands]
        assert sent
        for i in sent:
            before = rows[i - 1]
            assert before["action_name"] in ("advance_ticks", "wake_on_message")
        waits = [json.loads(r["tool_args_json"]).get("ticks") for r in rows
                 if r["action_name"] == "advance_ticks"]
        assert 16 in waits


@requires_sim
@requires_fog
def test_fake_fog_policy_counts_action_deadlines_from_the_landing_tick(tmp_path):
    """On the assigned-latency clock a gather or process takes effect N ticks
    after it was decided. The fake seat waits for it from the tick it took
    effect, so its next action is never decided before the action could have
    finished, and it does not overshoot with idle skips."""
    n = 16
    _, _, steps = _run(
        tmp_path, tag="anchor", config=FOG_CONFIG, policy="heuristic-mem",
        max_steps=80, extra_args=("--assigned-latency-ticks", str(n)),
    )
    durations = {"gather": 15, "process": 30}
    actions = {"move_to", "gather", "process", "deposit", "repel"}
    checked = 0
    for aid in (0, 1):
        rows = [r for r in steps if r.get("agent_id") == aid]
        cmds = [r for r in rows if r["action_name"] in actions]
        for cur, nxt in zip(cmds, cmds[1:]):
            if cur["action_name"] not in durations:
                continue
            earliest = cur["decided_tick"] + n + durations[cur["action_name"]]
            assert nxt["decided_tick"] >= earliest
            between = [r for r in rows
                       if cur["decided_tick"] < r["tick_before"] < nxt["decided_tick"]
                       and r["action_name"] == "advance_ticks"]
            assert all(json.loads(r["tool_args_json"])["ticks"] == 1 or
                       r["tick_before"] >= earliest for r in between)
            checked += 1
    assert checked


def _fog_zone_info():
    import tomllib

    config = tomllib.loads((_ROOT / "episodes" / f"{FOG_CONFIG}.toml").read_text())
    return {
        "zones": [{"zone_id": z["zone_id"], "position": z["position"]}
                  for z in config["map"]["zones"]],
    }


def _leak_run(tmp_path, *, tag, views=True):
    """A fake per-agent messaging episode on the primary fogged condition,
    with a short horizon so it reaches its terminal output and a small
    context budget so every scientist compacts. Returns the leaks found in
    everything a model received and every render made for a scientist, the
    surfaces that were seen, and the run's result and rows. views=False
    turns the per-scientist views off (the negative control)."""
    from openreward import sim_manager, zmq_bridge
    import heuristic_fake_policy

    observations = {0: [], 1: []}
    requests = []
    renders = []
    terminals = []
    original_ingest = zmq_bridge.ZmqBridge._ingest_observation
    original_start = sim_manager.SimManager.start
    original_format = server_mod.format_observation
    original_terminal = server_mod.ThawEnvironment._terminal_text
    original_configure = server_mod.ThawEnvironment.configure_fog_views
    original_decide = heuristic_fake_policy.HeuristicToolPolicy._decide_fog
    base_client = llm_agent.FakeResponsesClient

    def ingest(self, agent_id, obs):
        observations.setdefault(agent_id, []).append(obs)
        return original_ingest(self, agent_id, obs)

    def start(self):
        self._parsed_config["max_ticks"] = 1500
        return original_start(self)

    def format_observation(agent_id, *args, **kwargs):
        text = original_format(agent_id, *args, **kwargs)
        renders.append((int(agent_id), text))
        return text

    def terminal_text(self, agent_id):
        text = original_terminal(self, agent_id)
        terminals.append((0 if agent_id is None else int(agent_id), text))
        return text

    def configure(self, *, per_agent, tracker=None):
        return original_configure(self, per_agent=per_agent and views, tracker=tracker)

    def decide(self, names, kwargs):
        # Every seventh turn observes, so the observe surface is exercised.
        if self.turns % 7 == 3:
            self._read_tool_output(kwargs)
            return "observe", {}
        return original_decide(self, names, kwargs)

    class RecordingClient(base_client):
        def _create(self, **kwargs):
            requests.append((getattr(self.policy, "agent_id", None), kwargs))
            return super()._create(**kwargs)

    with mock.patch.object(zmq_bridge.ZmqBridge, "_ingest_observation", ingest), \
            mock.patch.object(sim_manager.SimManager, "start", start), \
            mock.patch.object(server_mod, "format_observation", format_observation), \
            mock.patch.object(server_mod.ThawEnvironment, "_terminal_text", terminal_text), \
            mock.patch.object(server_mod.ThawEnvironment, "configure_fog_views", configure), \
            mock.patch.object(heuristic_fake_policy.HeuristicToolPolicy, "_decide_fog", decide), \
            mock.patch.object(llm_agent, "FakeResponsesClient", RecordingClient):
        result, header, steps = _run(
            tmp_path, tag=tag, config=FOG_CONFIG, policy="heuristic-comms",
            max_steps=0, extra_args=(
                "--messaging", "on", "--mantle-conversation-mode", "stateless",
                "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "9000",
                "--mantle-cache-mode", "off",
            ),
        )
    allowed = allowed_from_observations(observations, _fog_zone_info())
    leaks = []
    surfaces = {0: set(), 1: set()}
    for agent, kwargs in requests:
        assert agent in (0, 1)
        for text in request_strings(kwargs):
            if (text.startswith(llm_agent.STATE_SNAPSHOT_PREFIX)
                    or "Current state snapshot:\n{" in text):
                surfaces[agent].add("compaction_record")
            scan_string(text, agent, allowed[agent], f"request a{agent}", leaks)
    for agent, text in renders:
        if "RECENT COMMANDS" in text:
            surfaces[agent].add("command_log")
        scan_text(text, agent, allowed[agent], f"render a{agent}", leaks)
    for agent, text in terminals:
        surfaces[agent].add("terminal_render")
        scan_text(text, agent, allowed[agent], f"terminal a{agent}", leaks)
    return leaks, surfaces, result, steps


@requires_sim
@requires_fog
def test_no_scientist_surface_leaks_under_fog(tmp_path):
    """The leak test of section 4.3. Every string a model receives (the
    system prompt with the initial prompt, step payloads, observe, clock and
    action results, the send receipts, the compaction record with its
    command log) and every text render the environment makes for a
    scientist (tool texts with the command log, the terminal render) is
    scanned against what that scientist saw or was told on the ticks it
    observed: node ids, (zone, resource type) pairs, teammate positions and
    teammate commands outside that set are leaks."""
    leaks, surfaces, result, steps = _leak_run(tmp_path, tag="leak")
    assert result["outcome"] in ("win", "loss"), result.get("outcome")
    assert not leaks, leaks[:10]
    for agent in (0, 1):
        assert result["per_agent"][str(agent)]["compaction_count"] >= 1, agent
        names = {r["action_name"] for r in steps if r["agent_id"] == agent}
        assert {"observe", "send_message"} <= names, names
        assert names & {"advance_ticks", "wait_for"}, names
        assert names & {"move_to", "gather", "process", "deposit"}, names
        assert "compaction_record" in surfaces[agent], agent
        assert "command_log" in surfaces[agent], agent
        assert any(r.get("inbox_rendered") for r in steps if r["agent_id"] == agent)
    assert steps[-1]["action_name"] == "terminal_state"
    assert surfaces[0] | surfaces[1] >= {"terminal_render"}


@requires_sim
@requires_fog
def test_the_leak_test_fails_without_the_fog_views(tmp_path):
    """Negative control: the same episode with the per-scientist views off
    (every render reads the team's inputs, as before P1) must leak."""
    leaks, _, _, _ = _leak_run(tmp_path, tag="leakcontrol", views=False)
    kinds = {kind for _, kind, _ in leaks}
    assert {"teammate_state", "teammate_command"} <= kinds, sorted(kinds)


def _seat_run(tmp_path, *, tag, seat="1:heuristic-comms", max_steps=160,
              extra_args=()):
    """Seat 0 is the fake LLM, seat 1 a scripted seat, token-budget
    compaction on with a small budget so the LLM seat compacts."""
    return _run(
        tmp_path, tag=tag, config=FOG_CONFIG, policy="heuristic-comms",
        max_steps=max_steps, extra_args=(
            "--messaging", "on", "--mantle-conversation-mode", "stateless",
            "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "9000",
            "--mantle-cache-mode", "off", "--scripted-seat", seat, *extra_args,
        ),
    )


@requires_sim
@requires_fog
def test_a_scripted_seat_bypasses_token_compaction(tmp_path):
    """A scripted seat calls no model and reports no usage. Under
    --mantle-compaction-mode tokens it must neither compact nor fail the
    usage check, while the LLM seat beside it keeps compacting."""
    result, header, steps = _seat_run(tmp_path, tag="seat_tokens")
    assert header["scripted_seats"] == {"1": "heuristic-comms"}
    llm, seat = result["per_agent"]["0"], result["per_agent"]["1"]
    assert seat["scripted_seat"] == "heuristic-comms"
    assert seat["tokens_prompt"] == seat["tokens_completion"] == 0
    assert seat["compaction_count"] == 0
    assert llm["tokens_prompt"] > 0
    assert llm["compaction_count"] >= 1
    seat_rows = [r for r in _rows(steps, 1) if r.get("model_response")]
    assert seat_rows
    assert not any(r.get("compaction_index") for r in seat_rows)
    # Nothing compacts the seat's window, so it keeps only its last turn
    # instead of growing for the whole episode.
    assert len(seat_rows) >= 20
    assert max(r["input_chars"] for r in seat_rows) < 40_000
    assert any(r["action_name"] in llm_agent.COMMAND_TOOLS for r in _rows(steps, 1))


@requires_sim
@requires_fog
def test_a_mistaken_scripted_seat_on_both_schedules(tmp_path):
    """--scripted-seat-mistake-rate makes the seat the seeded-mistake
    teammate on the turn or the tick schedule; the LLM seat is untouched."""
    stats = {}
    for schedule in ("turn", "tick"):
        result, header, steps = _seat_run(
            tmp_path, tag=f"seat_mis_{schedule}", max_steps=240, extra_args=(
                "--scripted-seat-mistake-rate", "0.3",
                "--scripted-seat-mistake-schedule", schedule,
            ),
        )
        expected = {
            "rate": 0.3, "schedule": schedule,
            "turn_ticks": None if schedule == "turn" else 64.0,
        }
        assert header["scripted_seat_mistake"] == expected
        assert result["scripted_seat_mistake"] == expected
        assert "scripted_seat_mistakes" not in result["per_agent"]["0"]
        seat = result["per_agent"]["1"]["scripted_seat_mistakes"]
        assert seat["agent_id"] == 1 and seat["rate"] == 0.3
        assert seat["decision_turns"] > 0
        assert seat.get("schedule", "turn") == schedule
        stats[schedule] = seat
    assert stats["turn"]["mistakes"] > 0
    assert stats["tick"]["turn_ticks"] == 64.0
    assert stats["tick"]["mistake_times"] > 0
    # Without the flag the seat makes no mistakes and reports none.
    result, header, _ = _seat_run(tmp_path, tag="seat_competent", max_steps=40)
    assert "scripted_seat_mistake" not in header
    assert "scripted_seat_mistakes" not in result["per_agent"]["1"]


# --------------------------------------------------------------------------- #
# ping: the shared vocabulary (protocol 0.11.0, docs/play/pings.md)
# --------------------------------------------------------------------------- #
def _ping_info(**budget):
    info = _episode_info()
    info["bandwidth_budget"] = {"max": 10, "refill_per_tick": 1, **budget}
    return info


def test_pings_are_offered_only_on_a_config_that_opts_in():
    with pytest.raises(ValueError, match="kind must be one of sighting, claim, note, got"):
        _plan(to="all", kind="ping", ping="look", zone=2, ping_kinds=None)
    plain = llm_agent.send_message_tool(_episode_info())
    assert "ping" not in plain["function"]["parameters"]["properties"]["kind"]["enum"]
    tool = llm_agent.send_message_tool(_ping_info(ping_cost=2))
    props = tool["function"]["parameters"]["properties"]
    assert props["kind"]["enum"][-1] == "ping"
    assert props["ping"]["enum"] == ["look", "go", "help", "danger", "done", "no"]
    assert "costs 2 units" in tool["function"]["description"]
    plan = plan_message(SendMessageParams(agent_id=0, to="all", kind="ping", ping="go",
                                          zone=2),
                        episode_info=_ping_info(channels=["Ping", "Note"]),
                        agent_count=2, tick=5, bandwidth_remaining=10)
    assert plan.cost == 1


def test_a_ping_costs_one_by_default():
    plan = _plan(to="all", kind="ping", ping="Danger", zone=2)
    assert plan.kinds == ["ping"] and plan.cost == 1
    payload = plan.actions[0]["SendMessage"]["message"]["payload"]
    assert payload == {"Ping": {"kind": "danger", "zone_id": 2, "position": None}}
    placed = _plan(to=1, kind="ping", ping="go", zone=2, x=88, y=2)
    body = placed.actions[0]["SendMessage"]["message"]["payload"]["Ping"]
    assert body["position"] == {"x": 88.0, "y": 2.0}
    assert "ping" in placed.summary and "go" in placed.summary


@pytest.mark.parametrize("kwargs, reason", [
    ({"to": "all", "kind": "ping", "zone": 2}, "a ping needs ping"),
    ({"to": "all", "kind": "ping", "ping": "hurry", "zone": 2}, "a ping needs ping"),
    ({"to": "all", "kind": "ping", "ping": "look"}, "a ping needs zone"),
    ({"to": "all", "kind": "ping", "ping": "look", "zone": 9}, "zone 9 does not exist"),
    ({"to": "all", "kind": "ping", "ping": "look", "zone": 2, "x": 1.0}, "both x and y"),
])
def test_invalid_pings_are_refused_before_sending(kwargs, reason):
    with pytest.raises(ValueError, match=reason):
        _plan(**kwargs)


def test_a_received_ping_reads_as_kind_zone_and_point_when_kept():
    tracker = _tracker()
    seen = tracker._inbox_entry(
        {"payload": {"Ping": {"kind": "help", "zone_id": 2,
                              "position": {"x": 90.0, "y": 0.0}}}},
        1, 40, 0,
    )
    assert seen == {"tick": 40, "from": 1, "seq": 0, "kind": "ping", "ping": "help",
                    "zone": 2, "position": {"x": 90.0, "y": 0.0}}
    zone_only = tracker._inbox_entry(
        {"payload": {"Ping": {"kind": "no", "zone_id": 1, "position": None}}}, 1, 41, 0,
    )
    assert zone_only["ping"] == "no" and zone_only["position"] is None


# The send_message tool every config without the ping and channel knobs
# sees, as main built it before pings (sha256 of its sorted-key JSON): the
# preregistered surfaces stay byte for byte.
_DEFAULT_TOOL_SHA256 = {
    ("plain", "p1"): "075de358ae4577bf4704963e0700bdb28f34215521f363872f4aeb2bed454227",
    ("plain", "fauna"): "24fd6e7f7e570187ac296df29ec02bcd7dff8e225a1afad5084295ec3fba0940",
    ("plain", "corr"): "0c35bcb044d4ed70f5ee53cf24140493a3d20271d32adcc4dcb0a391a70216ea",
    ("plain", "both"): "c34c7a9fa9248041e4ec61c783a6520776fe7e5e56eaf2e227d2851f548642ab",
    ("slow_delay_drop", "p1"): "1f5fbe479830859ea971019e819d1b7e7a6c07976acc36c0c304de56caa8b7b9",
    ("slow_delay_drop", "fauna"): "d3818589e6a9a3c846aeeb957489f02b36d5444ad8f22658d6efbc444d3d89f3",
    ("slow_delay_drop", "corr"): "f7f4bf75f344ece40f54fc9810381c502e7534863da09af2369ccfac0c52e5a6",
    ("slow_delay_drop", "both"): "2992165a150de337f7fdbb1b38c97bae8f88d0277c8641c2758da1868c90922c",
}


def test_configs_without_the_ping_knobs_keep_the_tool_byte_for_byte():
    import hashlib
    infos = {
        "plain": {"bandwidth_budget": {"max": 10, "refill_per_tick": 1},
                  "params": {"comm_base_range": 200.0}},
        "slow_delay_drop": {"bandwidth_budget": {
            "max": 8, "refill_per_tick": 2, "refill_every_ticks": 5,
            "delivery_delay_ticks": 3, "drop_chance": 0.2},
            "params": {"comm_base_range": 150.0}},
    }
    arms = {"p1": {}, "fauna": {"fauna": object()}, "corr": {"corruption": object()},
            "both": {"fauna": object(), "corruption": object()}}
    for (name, arm), want in _DEFAULT_TOOL_SHA256.items():
        tool = llm_agent.send_message_tool(infos[name], **arms[arm])
        got = hashlib.sha256(json.dumps(tool, sort_keys=True).encode()).hexdigest()
        assert got == want, (name, arm)


def _arm(channels, **budget):
    return _ping_info(channels=channels, **budget)


def test_the_no_words_arm_offers_only_pings():
    info = _arm(["Ping"])
    tool = llm_agent.send_message_tool(info, fauna=object())
    props = tool["function"]["parameters"]["properties"]
    text = tool["function"]["description"]
    assert props["kind"]["enum"] == ["ping"]
    assert "note" not in props
    for closed in ("kind sighting", "kind claim", "kind note", "kind threat", "kind rally"):
        assert closed not in text, closed
    assert "kind ping" in text and "channel_closed" in text and "invalid_target" in text
    plan = plan_message(SendMessageParams(agent_id=0, to="all", kind="ping", ping="help",
                                          zone=2),
                        episode_info=info, agent_count=2, tick=5, bandwidth_remaining=10)
    assert plan.kinds == ["ping"]
    for kwargs in ({"kind": "note", "note": "hi"},
                   {"kind": "sighting", "zone": 2, "resource_type": "CryoCrystal",
                    "quantity": 3},
                   {"kind": "ping", "ping": "go", "zone": 2, "note": "hi"}):
        with pytest.raises(ValueError, match="channel is closed"):
            plan_message(SendMessageParams(agent_id=0, to="all", **kwargs),
                         episode_info=info, agent_count=2, tick=5,
                         bandwidth_remaining=10)


def test_the_words_only_arm_offers_only_notes_even_with_a_ping_cost():
    info = _arm(["Note"], ping_cost=2)
    from openreward.server import pings_offered
    assert not pings_offered(info)
    tool = llm_agent.send_message_tool(info)
    props = tool["function"]["parameters"]["properties"]
    assert props["kind"]["enum"] == ["note"]
    assert "kind note" in tool["function"]["description"]
    assert "kind ping" not in tool["function"]["description"]
    assert plan_message(SendMessageParams(agent_id=0, to="all", kind="note", note="ok"),
                        episode_info=info, agent_count=2, tick=5,
                        bandwidth_remaining=10).kinds == ["note"]
    with pytest.raises(ValueError, match="the claim channel is closed"):
        plan_message(SendMessageParams(agent_id=0, to="all", kind="claim", zone=2,
                                       eta_ticks=5),
                     episode_info=info, agent_count=2, tick=5, bandwidth_remaining=10)
