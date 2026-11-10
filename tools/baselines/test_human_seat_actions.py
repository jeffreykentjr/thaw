"""The human seat's action surface is the model's (the same tools, the same
checks): raw cache storage, direct raw handoff, the team note board and the
team route board.

The pure tests hold the seat's command set equal to the model runner's, the
tool schema to the episode's mechanics, and the seat session to the tools the
open turn offers. The sim test plays one short episode through the seat
protocol with a scripted seat client and reads back, from the seat's own
views, that the sim applied every one of the seven actions. It starts its sim
through openreward/sim_manager.py and skips when no thaw-sim is built.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import threading
import time
from pathlib import Path
from unittest import mock

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import human_seat as hs  # noqa: E402
import llm_agent  # noqa: E402
import seat_bot  # noqa: E402
import seat_protocol as sp  # noqa: E402
from tools.seat import board_actions  # noqa: E402

NEW_TOOLS = board_actions.BOARD_TOOLS


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)


# --------------------------------------------------------------------------- #
# Pure tests
# --------------------------------------------------------------------------- #
def test_the_seat_commands_are_the_model_runners_commands():
    assert hs.COMMAND_TOOLS == llm_agent.COMMAND_TOOLS
    assert set(NEW_TOOLS) <= hs.COMMAND_TOOLS
    # Every command the runner can dispatch has a parameter model, so the
    # same validation runs whoever sent it.
    assert set(llm_agent.COMMAND_TOOLS) == set(llm_agent._COMMAND_PARAM_MODELS)
    assert set(llm_agent.COMMAND_TOOLS) <= set(llm_agent._DISPATCH)


def _names(**kwargs):
    tools = llm_agent.build_tools(
        2, synchronous=True, sync_tool_mode="nonblocking", **kwargs)
    return [tool["function"]["name"] for tool in tools]


def test_board_and_handoff_tools_follow_the_episodes_mechanics():
    plain = _names()
    assert not set(NEW_TOOLS) & set(plain)
    assert "publish_route" in _names(shared_routes={"ttl_ticks": 20, "max_entries": 4})
    assert "give_raw" in _names(direct_raw_handoff=True)
    assert {"store_raw", "take_raw"} <= set(_names(economy=True))
    assert {"set_team_marker", "claim_team_task", "release_team_task"} <= set(
        _names(team_markers={"ttl_ticks": 30}))
    # With neither mechanic set the schema is the one models had before.
    assert plain == [
        "observe", "advance_ticks", "wait_for", "move_to", "gather", "process",
        "deposit", "repel", "get_rules",
    ]
    # The per-agent schema carries the same tools without agent_id.
    per_agent = llm_agent.build_tools(
        2, synchronous=True, sync_tool_mode="nonblocking", controlled_agent_id=0,
        shared_routes={"ttl_ticks": 20, "max_entries": 4}, direct_raw_handoff=True)
    by_name = {tool["function"]["name"]: tool["function"] for tool in per_agent}
    assert by_name["publish_route"]["parameters"]["required"] == ["route_id"]
    assert by_name["give_raw"]["parameters"]["required"] == ["target", "slot"]
    assert "20 ticks" in by_name["publish_route"]["description"]


def test_the_seat_view_allowlist_carries_every_capability_flag():
    actions = {
        "can_gather": [], "can_process": [], "can_deposit": [], "can_move": True,
        "can_repel": None, "can_send_message": None,
        "can_set_team_marker": {"ttl_ticks": 30, "max_text_bytes": 64},
        "can_store_raw": [0], "can_take_raw": [1], "can_publish_route": [2],
        "can_give_raw": [{
            "agent_id": 1, "position": {"x": 1.0, "y": 2.0}, "raw_inventory_slots": [0],
        }],
    }
    tree = sp.OBSERVATION["available_actions"]
    assert sp.violations(tree, actions) == []
    leaked = dict(actions, can_give_raw=[dict(actions["can_give_raw"][0], energy=5.0)])
    assert sp.violations(tree, leaked) != []


class _Episode:
    last_tick = 40


class _Bridge:
    def get_latest_observation(self, agent_id):
        return {"tick": 40, "last_action_outcome": {"result": "success"}}


class _Env:
    bridge = _Bridge()


def _session(tools):
    arm = hs.seat_arm(
        assigned_latency_ticks=16, latency_replay_rate=None, pace_tps=0.0, queue_max=3,
        auto_wait=False, messaging=True, wake_on_message=True, wake_on_threat=False,
        fogged=True, reminder_s=60.0, timeout_s=600.0, abandon_s=1800.0,
    )
    session = hs.SeatSession(seat=0, episode=_Episode(), arm=arm)
    sent = []
    send = session.send

    def capture(kind, **fields):
        message = send(kind, **fields)
        sent.append(message)
        return message

    session.send = capture
    session.set_hello(
        episode_map=hs.build_seat_episode({"zones": [], "routes": []}),
        teammates=[], system_prompt="rules",
        tools=[{"name": name, "description": "", "parameters": {}} for name in tools],
    )
    return session, sent


def _kwargs(tools):
    return {"tools": [{"type": "function", "name": name} for name in tools], "input": []}


def _client(session, kind, **fields):
    session._on_frame(0, sp.dumps(sp.client_message(kind, **fields)), False)


def _open_turn(sent):
    for _ in range(400):
        turns = [m for m in sent if m["type"] == "turn"]
        if turns:
            return turns[-1]["turn_id"]
        time.sleep(0.005)
    raise AssertionError("no turn was sent")


ARGUMENTS = {
    "store_raw": {"slot": 0},
    "take_raw": {"cache_slot": 1},
    "give_raw": {"target": 1, "slot": 0},
    "set_team_marker": {"text": "ore at the ridge"},
    "claim_team_task": {"owner": 1, "updated_tick": 12, "text": "ore at the ridge"},
    "release_team_task": {"owner": 1, "updated_tick": 12},
    "publish_route": {"route_id": 2},
}


@pytest.mark.parametrize("tool", NEW_TOOLS)
def test_the_seat_sends_a_new_action_only_when_the_turn_offers_it(tool):
    offered = ("move_to", tool, "wait_for", "advance_ticks")
    session, sent = _session(offered)
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    out = {}
    thread = threading.Thread(
        target=lambda: out.setdefault("result", policy(_kwargs(offered), 0)), daemon=True)
    thread.start()
    _client(session, "command", turn_id=_open_turn(sent), tool=tool,
            arguments=dict(ARGUMENTS[tool], agent_id=7), source="key")
    thread.join(2.0)
    call = out["result"].output[0]
    assert call["name"] == tool
    # The seat cannot name another scientist: agent_id never passes.
    assert json.loads(call["arguments"]) == ARGUMENTS[tool]
    # The next turn reports it as a command that landed, as for a model.
    assert policy._reason(policy._previous, "ok") == "command_landed"

    plain = ("move_to", "wait_for", "advance_ticks")
    session, sent = _session(offered)
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    thread = threading.Thread(target=lambda: policy(_kwargs(plain), 0), daemon=True)
    thread.start()
    turn_id = _open_turn(sent)
    _client(session, "command", turn_id=turn_id, tool=tool,
            arguments=ARGUMENTS[tool], source="key")
    for _ in range(400):
        if any(m["type"] == "error" for m in sent):
            break
        time.sleep(0.005)
    assert [m["code"] for m in sent if m["type"] == "error"] == ["tool_not_offered"]
    _client(session, "command", turn_id=turn_id, tool="move_to",
            arguments={"target_zone": 1}, source="key")
    thread.join(2.0)
    assert not thread.is_alive()


def test_new_actions_can_be_queued_like_any_command():
    session, sent = _session(("move_to", "wait_for", *NEW_TOOLS))
    _client(session, "queue", commands=[
        {"tool": "set_team_marker", "arguments": ARGUMENTS["set_team_marker"], "source": "key"},
        {"tool": "publish_route", "arguments": ARGUMENTS["publish_route"], "source": "key"},
        {"tool": "store_raw", "arguments": ARGUMENTS["store_raw"], "source": "key"},
    ])
    assert not [m for m in sent if m["type"] == "error"]
    assert session.queue_len() == 3
    assert session.pop_queued()[0] == "set_team_marker"


# --------------------------------------------------------------------------- #
# One episode through the seat protocol
# --------------------------------------------------------------------------- #
@requires_sim
def test_every_new_action_reaches_the_sim_through_the_seat(tmp_path):
    """A seat client plays each action once from its own view (the brain the
    live check in tools/seat/board_actions.py also uses); the trace shows
    the sim accepted each, and the seat's later views show the effect."""
    config = tmp_path / "seat_actions.toml"
    episode = board_actions.episode_config()
    config.write_text(toml.dumps(episode))
    script = tmp_path / "teammate.json"
    script.write_text(json.dumps(
        board_actions.idle_teammates(int(episode["agents"]["count"]))))
    trace = tmp_path / "trace.jsonl"
    brains = []

    def brain():
        brains.append(board_actions.BoardBrain())
        return brains[-1]

    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", str(config), "--seed", "3",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", f"scripted:{script}",
        "--max-steps", "60", "--step-log", str(trace),
        "--run-id", "human_seat_actions/seed-3", "--per-agent-serial",
        "--human-seat", "0", "--seat-bot", "view", "--seat-auto-wait", "off",
        "--seat-pace-tps", "0",
    ]
    out = io.StringIO()
    with mock.patch.object(seat_bot, "ViewBrain", brain), \
            mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    rows = board_actions.seat_rows(trace)
    assert set(rows) == set(NEW_TOOLS), (sorted(rows), out.getvalue()[-2000:])
    assert all(row["seat_source"] == "bot" for row in rows.values())
    evidence = brains[0].evidence
    assert board_actions.problems(rows, evidence) == [], evidence
    assert evidence["note"] == board_actions.NOTE
    assert evidence["route"] == json.loads(rows["publish_route"]["tool_args_json"])["route_id"]
    assert evidence["stored"] in board_actions.RAW_ITEMS


def _header(tmp_path, tag, seat_args, *, seat=0):
    """The trace header of a few steps of the seat actions episode, with
    every scientist but the seat idling on a script."""
    config = tmp_path / f"seat_tools_{tag}.toml"
    episode = board_actions.episode_config()
    config.write_text(toml.dumps(episode))
    script = tmp_path / f"teammates_{tag}.json"
    script.write_text(json.dumps(
        board_actions.idle_teammates(int(episode["agents"]["count"]), seat=seat)))
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", str(config), "--seed", "3",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", f"scripted:{script}",
        "--max-steps", "4", "--step-log", str(trace),
        "--run-id", f"human_seat_tools/{tag}", "--per-agent-serial", *seat_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    header = json.loads(trace.read_text().splitlines()[0])
    if seat is not None:
        messages = [json.loads(line) for line in Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
        header["seat_hello_tools"] = next(row["msg"]["tools"] for row in messages
                                          if row["dir"] == "out" and row["msg"]["type"] == "hello")
    return header


@requires_sim
@pytest.mark.parametrize("seat", [0, 1])
def test_only_the_seated_scientist_gets_the_seat_tools(tmp_path, seat):
    """A human seat adds the cache and infrastructure tools to its own
    scientist only: every model teammate's schema and prompt are the ones a
    model-only run of the same episode and arm gives it."""
    seated = _header(tmp_path, "seat", (
        "--human-seat", str(seat), "--seat-bot", "view", "--seat-auto-wait", "off",
        "--seat-pace-tps", "0"), seat=seat)
    plain = _header(tmp_path, "plain", (), seat=None)
    by_agent = {row["agent_id"]: row for row in seated["per_agent"]}
    plain_by_agent = {row["agent_id"]: row for row in plain["per_agent"]}
    assert set(by_agent) == set(plain_by_agent) and len(by_agent) > 1
    for agent_id in by_agent:
        if agent_id == seat:
            continue
        for key in ("tool_schema_sha256", "system_prompt_sha256"):
            assert by_agent[agent_id][key] == plain_by_agent[agent_id][key], (agent_id, key)
    assert by_agent[seat]["tool_schema_sha256"] != plain_by_agent[seat]["tool_schema_sha256"]
    # The legacy top-level schema belongs to agent zero, even with a different seat.
    assert seated["tool_schema_sha256"] == by_agent[0]["tool_schema_sha256"]
    seat_names = {tool["name"] for tool in seated["seat_hello_tools"]}
    plain_names = {tool["function"]["name"] for tool in plain["tool_schema"]}
    assert {"store_raw", "take_raw", "build", "repair", "maintain"} <= seat_names
    assert not {"store_raw", "take_raw", "build", "repair", "maintain"} & plain_names
    assert seated["human_seat_tools"] == {"infrastructure": True, "economy": True}
    assert "human_seat_tools" not in plain


def test_seat_tool_keywords_touch_only_the_seat():
    base = {"economy": False, "infrastructure": False, "synchronous": True}
    assert llm_agent.seat_tool_kwargs_for(base, None, True) is None
    seat = llm_agent.seat_tool_kwargs_for(base, 0, True)
    assert seat == {"economy": True, "infrastructure": True, "synchronous": True}
    assert base == {"economy": False, "infrastructure": False, "synchronous": True}
    assert llm_agent.seat_tool_kwargs_for(base, 0, False)["economy"] is False
