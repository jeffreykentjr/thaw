"""HS-2: the human seat in the per-agent runner
(docs/reboot/human_seat_design.md sections 4 to 6, 11 and 14).

The pure tests drive SeatSession, HumanSeatPolicy and SeatServer with fakes
and real ZMQ sockets, no sim. The sim tests run llm_agent.main() in process
with the fake provider (USD 0) and a headless seat bot over the seat
protocol, and skip when the thaw-sim binary is not built:

- equivalence: a bot playing the scripted seat's policy through the seat
  protocol gives the scripted seat's trace (paused clock, and assigned16
  with messaging), apart from the seat fields;
- pacing: the trace is the same paced and unpaced;
- clocks: a slow bot leaves the paused and assigned traces unchanged, and
  the replay clock charges its measured wait;
- leaks: every message sent to the seat of a fogged messaging episode
  passes the P1 leak scanner and the allowlist, with a negative control;
- the seat's header, RESULT_JSON fields and abandonment.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import threading
import time
from types import SimpleNamespace
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import human_seat as hs  # noqa: E402
import llm_agent  # noqa: E402
import seat_bot  # noqa: E402
import seat_protocol as sp  # noqa: E402

FOG_CONFIG = "fog_r60_1x"
CAPTURE = _ROOT / "thaw-protocol" / "tests" / "fixtures" / "seat" / "runner_capture.jsonl"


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
# Pure tests: the session, the policy and the transport
# --------------------------------------------------------------------------- #
ARM = hs.seat_arm(
    assigned_latency_ticks=16, latency_replay_rate=None, pace_tps=0.0, queue_max=3,
    auto_wait=True, messaging=True, wake_on_message=True, wake_on_threat=False,
    fogged=True, reminder_s=60.0, timeout_s=600.0, abandon_s=1800.0,
)


class _Episode:
    last_tick = 40


class _Bridge:
    def __init__(self, in_flight=False):
        self.in_flight = in_flight

    def get_latest_observation(self, agent_id):
        result = "started" if self.in_flight else "success"
        return {"tick": 40, "last_action_outcome": {"result": result}}


class _Env:
    def __init__(self, in_flight=False):
        self.bridge = _Bridge(in_flight)


def _session(**arm):
    session = hs.SeatSession(seat=0, episode=_Episode(), arm={**ARM, **arm})
    sent = []
    session.send_orig = session.send

    def capture(kind, **fields):
        message = session.send_orig(kind, **fields)
        sent.append(message)
        return message

    session.send = capture
    session.set_hello(
        episode_map=hs.build_seat_episode({"zones": [], "routes": []}),
        teammates=[], system_prompt="rules", tools=[
            {"name": n, "description": "", "parameters": {}}
            for n in ("move_to", "gather", "wait_for", "advance_ticks")
        ],
    )
    return session, sent


def _kwargs(tools=("move_to", "gather", "wait_for", "advance_ticks"), output=None, call_id=None):
    items = []
    if output is not None:
        items.append({"type": "function_call_output", "call_id": call_id, "output": output})
    return {"tools": [{"type": "function", "name": n} for n in tools], "input": items}


def _client(session, kind, **fields):
    session._on_frame(0, sp.dumps(sp.client_message(kind, **fields)), False)


def _answer_when_asked(session, sent, tool, arguments, source="click"):
    """A thread that answers the next turn sent to the seat."""
    def run():
        for _ in range(400):
            turns = [m for m in sent if m["type"] == "turn" and not m["reminded"]]
            if (turns and session._open is not None and not session._open.closed
                    and turns[-1]["turn_id"] == session._open.turn_id):
                _client(session, "command", turn_id=turns[-1]["turn_id"], tool=tool,
                        arguments=arguments, source=source)
                return
            time.sleep(0.005)
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread


def test_every_message_the_session_sends_is_allowlisted():
    session, sent = _session()
    with pytest.raises(ValueError, match="allowlist"):
        session.send("clock", tick=1, state="running", pace_tps=0.0, teammate_thinking=1)
    session.send("clock", tick=1, state="running", pace_tps=0.0)
    assert sent[-1]["seq"] == 1


def test_seat_view_passes_its_interaction_offer_without_world_coordinates():
    offer = {
        "interaction_id": 42,
        "name": "Open the west gate",
        "description": "Clear the crossing.",
        "zone_id": 1,
        "cost_item": "fuel_rod",
        "available": True,
        "unavailable_reason": None,
        "position": {"x": 17.5, "y": -3.0},
        "interaction_range": 8.0,
        "private_config": "not part of the seat view",
    }
    view = sp.filter_allowed(sp.OBSERVATION, {
        "available_actions": {"can_interact": [offer]},
    })
    projected = view["available_actions"]["can_interact"][0]
    assert projected == {
        "interaction_id": 42,
        "name": "Open the west gate",
        "description": "Clear the crossing.",
        "zone_id": 1,
        "cost_item": "fuel_rod",
        "available": True,
        "unavailable_reason": None,
    }


def test_seat_view_shows_only_its_repair_offer_and_its_required_material():
    from openreward import corruption_text, observation, server

    offers = {
        0: [{"structure_id": 12, "structure_type": "CommRelay",
             "material_item": "glass", "health_fraction": 0.4,
             "position": {"x": 99.0, "y": 99.0},
             "private_config": "not part of the seat view"}],
        1: [{"structure_id": 999, "structure_type": "HiddenStructure",
             "material_item": "secret_alloy", "health_fraction": 0.2}],
    }

    def fake_fog_view(_env, agent_id):
        return SimpleNamespace(
            obs={"agent_id": agent_id, "research_unlocked": ["survey", "power_focus"]},
            all_obs={}, commanded_targets={},
        )

    def fake_render(agent_id, *_args, **_kwargs):
        return {"available_actions": {"can_repair": offers[agent_id]}}

    env = SimpleNamespace(episode_info={}, fog_tracker=None)
    with mock.patch.object(server, "fog_view", fake_fog_view), \
            mock.patch.object(observation, "render_observation_json", fake_render), \
            mock.patch.object(corruption_text, "observation_has_corruption", lambda _obs: False):
        own = hs.build_seat_view(env, 0)
        teammate = hs.build_seat_view(env, 1)

    assert own["available_actions"]["can_repair"] == [{
        "structure_id": 12,
        "structure_type": "CommRelay",
        "material_item": "glass",
    }]
    assert teammate["available_actions"]["can_repair"] == [{
        "structure_id": 999,
        "structure_type": "HiddenStructure",
        "material_item": "secret_alloy",
    }]
    assert own["research_unlocked"] == ["survey", "power_focus"]
    assert "HiddenStructure" not in json.dumps(own)


def test_answer_helper_waits_until_the_new_turn_has_been_asked():
    session, sent = _session()
    previous = session.open_turn(1, "start", ["move_to"])
    session.ask(previous)
    session.close_turn(previous)
    current = session.open_turn(2, "wait_ended", ["move_to"])
    examined = threading.Event()
    allow_next_poll = threading.Event()
    attempts = []
    original_client = _client

    def capture(*args, **kwargs):
        attempts.append(kwargs["turn_id"])
        examined.set()
        return original_client(*args, **kwargs)

    def pause(_):
        examined.set()
        assert allow_next_poll.wait(2.0)

    with mock.patch.dict(_answer_when_asked.__globals__, {"_client": capture}), \
            mock.patch.object(time, "sleep", side_effect=pause):
        thread = _answer_when_asked(session, sent, "move_to", {"target_zone": 2})
        try:
            assert examined.wait(2.0)
            assert attempts == [], "the previous turn must not answer the new open turn"
            session.ask(current)
            allow_next_poll.set()
            thread.join(2.0)
            assert not thread.is_alive()
            assert attempts == [current.turn_id]
        finally:
            allow_next_poll.set()
            thread.join(2.0)


def test_a_person_answers_a_turn_and_the_result_follows_at_the_next_turn():
    session, sent = _session(abandon_s=5.0)
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    _answer_when_asked(session, sent, "move_to", {"target_zone": 2, "agent_id": 1})
    first = policy(_kwargs(), 0)
    call = first.output[0]
    assert call["name"] == "move_to"
    # The seat binding: the runner pins the scientist, a client's agent_id
    # is dropped.
    assert json.loads(call["arguments"]) == {"target_zone": 2}
    turn = [m for m in sent if m["type"] == "turn"][0]
    assert turn["reason"] == "start" and turn["tools"] == [
        "move_to", "gather", "wait_for", "advance_ticks"]
    session.trace_fields(decided_tick=40, charge=16)
    # Next call: the command landed; auto-wait answers without asking.
    second = policy(_kwargs(output='{"tick":57}', call_id=call["call_id"]), 1)
    assert second.output[0]["name"] == "wait_for"
    result = [m for m in sent if m["type"] == "result"][0]
    assert result["content"] == '{"tick":57}' and result["source"] == "click"
    assert (result["decided_tick"], result["land_tick"], result["charge_ticks"]) == (40, 56, 16)
    assert session.last_decision()["source"] == "auto"
    assert len([m for m in sent if m["type"] == "turn"]) == 1
    # A wait that ended hands the turn to the person (no auto-wait chain).
    _answer_when_asked(session, sent, "gather", {"resource_type": "CryoCrystal"})
    third = policy(_kwargs(output='{"tick":60}', call_id=second.output[0]["call_id"]), 2)
    assert third.output[0]["name"] == "gather"
    turns = [m for m in sent if m["type"] == "turn"]
    assert len(turns) == 2 and turns[-1]["reason"] == "wait_ended"


def test_human_seat_accepts_interact_only_when_the_current_turn_offers_it():
    assert "interact" in hs.COMMAND_TOOLS
    session, sent = _session()
    session.set_hello(
        episode_map=hs.build_seat_episode({"zones": [], "routes": []}),
        teammates=[], system_prompt="rules", tools=[
            {"name": name, "description": "", "parameters": {}}
            for name in ("move_to", "interact", "wait_for", "advance_ticks")
        ],
    )
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    _answer_when_asked(session, sent, "interact", {"interaction_id": 42})
    result = policy(_kwargs(tools=("move_to", "interact", "wait_for", "advance_ticks")), 0)
    call = result.output[0]
    assert call["name"] == "interact"
    assert json.loads(call["arguments"]) == {"interaction_id": 42}

    restricted, restricted_sent = _session()
    policy = hs.HumanSeatPolicy(restricted, _Env(), agent_id=0)
    done = threading.Event()

    def ask_move_only():
        policy(_kwargs(tools=("move_to",)), 0)
        done.set()

    threading.Thread(target=ask_move_only, daemon=True).start()
    for _ in range(200):
        if any(row["type"] == "turn" for row in restricted_sent):
            break
        time.sleep(0.005)
    turn_id = next(row["turn_id"] for row in restricted_sent
                   if row["type"] == "turn")
    _client(restricted, "command", turn_id=turn_id, tool="interact",
            arguments={"interaction_id": 42}, source="click")
    _answer_when_asked(restricted, restricted_sent, "move_to", {"target_zone": 1})
    # The same open turn remains active after the refusal; the offered move can
    # still answer it.
    for _ in range(200):
        if any(row["type"] == "error" for row in restricted_sent):
            break
        time.sleep(0.005)
    assert next(row["code"] for row in restricted_sent if row["type"] == "error") == \
        "tool_not_offered"
    assert done.wait(2.0)


def test_stale_and_duplicate_commands_are_refused():
    session, sent = _session()
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    done = threading.Event()

    def run():
        policy(_kwargs(), 0)
        done.set()

    threading.Thread(target=run, daemon=True).start()
    for _ in range(200):
        if any(m["type"] == "turn" for m in sent):
            break
        time.sleep(0.005)
    turn_id = [m for m in sent if m["type"] == "turn"][0]["turn_id"]
    _client(session, "command", turn_id=turn_id + 5, tool="move_to",
            arguments={"target_zone": 1}, source="click")
    _client(session, "command", turn_id=turn_id, tool="repel",
            arguments={"zone": 1}, source="click")
    _client(session, "command", turn_id=turn_id, tool="move_to",
            arguments={"target_zone": 1}, source="click")
    assert done.wait(2.0)
    _client(session, "command", turn_id=turn_id, tool="move_to",
            arguments={"target_zone": 1}, source="click")
    codes = [m["code"] for m in sent if m["type"] == "error"]
    assert codes == ["stale_turn", "tool_not_offered", "no_open_turn"]


def test_resume_resends_hello_missed_results_the_view_and_the_open_turn():
    session, sent = _session()
    session.send_view(12, {"tick": 12})
    for turn_id in (1, 2):
        session.send("result", turn_id=turn_id, tool="observe", arguments={}, source="auto",
                     content="{}", charge_ticks=0, decided_tick=1, land_tick=1)
    last_seq_seen = sent[-2]["seq"]
    turn = session.open_turn(12, "start", ["move_to"])
    session.ask(turn)
    sent.clear()
    _client(session, "resume", last_seq=last_seq_seen)
    kinds = [m["type"] for m in sent]
    assert kinds == ["hello", "result", "view", "turn"]
    assert sent[1]["turn_id"] == 2
    assert sent[3]["turn_id"] == turn.turn_id
    assert session.is_attached()


def test_queue_settings_and_interrupts_follow_the_arm():
    session, sent = _session()
    _client(session, "queue", commands=[
        {"tool": "gather", "arguments": {"resource_type": "CryoCrystal"}, "source": "key"},
    ] * 4)
    _client(session, "queue", commands=[
        {"tool": "wait_for", "arguments": {"max_ticks": 5}, "source": "key"},
    ])
    _client(session, "settings", pace_tps=500.0)
    _client(session, "interrupt")
    codes = [m["code"] for m in sent if m["type"] == "error"]
    assert codes == ["queue_full", "tool_not_offered", "not_in_this_arm", "not_in_this_arm"]
    _client(session, "settings", auto_wait=False)
    assert session.auto_wait is False
    replay, sent2 = _session(queue_max=0, clock="replay")
    _client(replay, "queue", commands=[
        {"tool": "gather", "arguments": {"resource_type": "CryoCrystal"}, "source": "key"},
    ])
    assert [m["code"] for m in sent2 if m["type"] == "error"] == ["not_in_this_arm"]


def test_a_queued_command_waits_until_nothing_is_in_flight():
    """Finding C7: a queued command is released at the first turn with no
    action in flight; until then the seat auto-waits."""
    session, sent = _session()
    env = _Env(in_flight=True)
    policy = hs.HumanSeatPolicy(session, env, agent_id=0)
    _client(session, "queue", commands=[
        {"tool": "gather", "arguments": {"resource_type": "CryoCrystal"}, "source": "key"},
    ])
    first = policy(_kwargs(), 0)
    assert first.output[0]["name"] == "wait_for"
    assert session.last_decision()["source"] == "auto"
    env.bridge.in_flight = False
    second = policy(_kwargs(output="{}", call_id=first.output[0]["call_id"]), 1)
    assert second.output[0]["name"] == "gather"
    assert session.last_decision()["source"] == "queue"
    assert not [m for m in sent if m["type"] == "turn"]
    assert session.answered == {"auto": 1, "queue": 1}


def test_reminder_timeout_and_abandonment():
    session, sent = _session(reminder_s=0.05, timeout_s=0.15, abandon_s=30.0)
    _client(session, "resume", last_seq=0)
    policy = hs.HumanSeatPolicy(session, _Env(), agent_id=0)
    rows = []
    policy.on_control = lambda name, detail: rows.append(name)

    def keep_alive():
        for _ in range(40):
            _client(session, "ping", nonce=1)
            time.sleep(0.01)

    threading.Thread(target=keep_alive, daemon=True).start()
    result = policy(_kwargs(), 0)
    assert result.output[0]["name"] == "wait_for"
    assert session.last_decision()["source"] == "timeout"
    turns = [m for m in sent if m["type"] == "turn"]
    assert [t["reminded"] for t in turns] == [False, True]
    assert session.reminders == 1 and "seat_reminder" in rows
    lonely, _ = _session(abandon_s=0.1)
    policy = hs.HumanSeatPolicy(lonely, _Env(), agent_id=0)
    with pytest.raises(hs.SeatAbandoned):
        policy(_kwargs(), 0)
    assert lonely.abandoned


def test_the_seat_server_wants_the_relay_key_and_follows_a_takeover():
    import zmq

    received = []
    server = hs.SeatServer(relay_key="k" * 32, on_message=lambda s, t, c: received.append((s, t, c)))
    ctx = zmq.Context()
    try:
        first = ctx.socket(zmq.DEALER)
        first.connect(server.endpoint)
        first.send_multipart([b"0", b"wrong", b'{"type":"ping","nonce":1}'])
        first.send_multipart([b"0", b"k" * 32, b'{"type":"ping","nonce":2}'])
        for _ in range(100):
            if received:
                break
            time.sleep(0.01)
        assert received == [(0, '{"type":"ping","nonce":2}', False)]
        assert server.dropped_frames == 1
        server.send(0, '{"type":"pong"}')
        assert first.poll(2000)
        assert first.recv_multipart() == [b"0", b'{"type":"pong"}']
        second = ctx.socket(zmq.DEALER)
        second.connect(server.endpoint)
        second.send_multipart([b"0", b"k" * 32, b'{"type":"ping","nonce":3}'])
        for _ in range(100):
            if len(received) == 2:
                break
            time.sleep(0.01)
        assert received[1][2] is True
        server.send(0, '{"type":"pong"}')
        assert second.poll(2000) and not first.poll(100)
        first.close(0)
        second.close(0)
    finally:
        server.close()
        ctx.term()
    assert server.endpoint.startswith("tcp://127.0.0.1:")


def test_the_pacer_holds_the_clock_while_the_seat_is_detached():
    """Finding X3: a detach (or silence) stops the paced clock until the
    seat is back; past the abandonment limit the session ends."""
    session, sent = _session(abandon_s=30.0)
    pacer = hs.SeatPacer(session, _Env(), 0, pace_tps=0.0)
    _client(session, "resume", last_seq=0)
    assert pacer.chunk(500) == 500
    _client(session, "detach")
    released = threading.Event()

    def run():
        pacer.chunk(500)
        released.set()

    threading.Thread(target=run, daemon=True).start()
    assert not released.wait(0.3)
    assert [m["state"] for m in sent if m["type"] == "clock"][-1] == "paused_disconnected"
    _client(session, "resume", last_seq=0)
    assert released.wait(2.0)
    assert session.detaches == 1
    paced = hs.SeatPacer(session, _Env(), 0, pace_tps=120.0)
    assert paced.chunk(500) == 12
    session.arm["abandon_s"] = 0.05
    _client(session, "detach")
    with pytest.raises(hs.SeatAbandoned):
        pacer.chunk(10)


def test_the_endpoints_file_is_owner_only(tmp_path):
    path = tmp_path / "seat.json"
    hs.write_endpoints_file(path, {"relay_key": "x"})
    assert (os.stat(path).st_mode & 0o777) == 0o600


@pytest.mark.parametrize("existing", [False, True])
def test_readers_never_see_partial_endpoints(tmp_path, existing):
    path = tmp_path / "seat.json"
    if existing:
        path.write_text('{"relay_key":"old"}')
        path.chmod(0o644)

    def paused_dump(payload, stream, **kwargs):
        stream.write("{")
        stream.flush()
        assert os.fstat(stream.fileno()).st_mode & 0o777 == 0o600
        if existing:
            assert json.loads(path.read_text()) == {"relay_key": "old"}
        else:
            assert not path.exists()
        stream.write(json.dumps(payload, **kwargs)[1:])

    with mock.patch.object(hs.json, "dump", paused_dump):
        hs.write_endpoints_file(path, {"relay_key": "new"})
    assert json.loads(path.read_text()) == {"relay_key": "new"}
    assert path.stat().st_mode & 0o777 == 0o600


def test_failed_endpoint_write_keeps_the_previous_file_and_cleans_up(tmp_path):
    path = tmp_path / "seat.json"
    hs.write_endpoints_file(path, {"relay_key": "old"})
    with pytest.raises(TypeError):
        hs.write_endpoints_file(path, {"relay_key": object()})
    assert json.loads(path.read_text()) == {"relay_key": "old"}
    assert list(tmp_path.iterdir()) == [path]


def test_teammate_names_and_the_seat_episode_allowlist():
    names = ("Fourier", "Kepler", "Margulis", "Wegener",
             "Curie", "Dewar", "Pasteur", "Turing")
    for agent_id, name in enumerate(names):
        assert hs.teammate_name(agent_id, "scripted", "x") == name
        assert hs.teammate_name(agent_id, "model", "x") == name
    assert hs.teammate_name(1, "scripted", "x") == "Kepler"
    assert hs.teammate_name(1, "model", "openai.gpt-5.6-luna") == "Kepler"
    assert hs.teammate_name(8, "model", "x") == "Scientist 8"
    info = {
        "zones": [{"zone_id": 1, "position": {"x": 3, "y": 4}, "initial_terrain": "frozen",
                   "initial_thaw_level": 0.2, "name": "Basin"}],
        "routes": [{"route_id": 0, "zone_a": 0, "zone_b": 1, "length": 5.0,
                    "initial_terrain": "frozen", "initial_traversable": True,
                    "base_traversal_cost": 1.0}],
        "thaw_centers": [{"position": {"x": 1, "y": 1}, "intensity": 2.0}],
        "params": {"stalker_speed_multiplier": 1.5},
        "outpost": {"zone_id": 0, "position": {"x": 0, "y": 0}, "thermal": {}},
        "agent_count": 2, "max_ticks": 18000, "perception_range": 60.0,
        "inventory_slots": 4, "max_energy": 100.0,
        "bandwidth_budget": {"max": 10, "refill_per_tick": 1},
        "scenario_criteria": [
            {"type": "any_of", "criteria": [
                {"type": "build_structure", "structure": "CommRelay", "zone_id": 1,
                        "hidden_schedule": [7200]},
                {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
                {"type": "complete_research", "node_ids": ["thermal_focus"]},
            ]},
            {"type": "clean_zone_pollution", "zone_id": 3, "max_level": 0.25},
            {"type": "build_structure", "structure": "FieldStation", "zone_id": 2},
        ],
    }
    episode = hs.build_seat_episode(info)
    assert sp.violations(sp.EPISODE, episode) == []
    assert episode["scenario_goal_groups"] == [
        {"any_of": True, "goals": [
            {"type": "build_structure", "structure": "CommRelay", "zone_id": 1},
            {"type": "deliver_item_quantity", "item": "FuelRod"},
            {"type": "complete_research", "node_ids": ["thermal_focus"]},
        ]},
        {"any_of": False, "goals": [
            {"type": "clean_zone_pollution", "zone_id": 3, "max_level": 0.25},
        ]},
        {"any_of": False, "goals": [
            {"type": "build_structure", "structure": "FieldStation", "zone_id": 2},
        ]},
    ]
    info["scenario_criteria"].append({"type": "any_of", "criteria": [
        {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
        {"type": "future_unsupported_goal", "zone_id": 4},
    ]})
    # Never imply a choice is fully described after dropping an unsupported
    # branch from its public labels.
    assert hs.build_seat_episode(info)["scenario_goal_groups"] == episode[
        "scenario_goal_groups"
    ]
    text = json.dumps(episode)
    for hidden in ("thaw_centers", "intensity", "stalker", "initial_thaw_level",
                   "base_traversal_cost", "\"thermal\":"):
        assert hidden not in text
    assert episode["bandwidth_budget"]["refill_every_ticks"] == 1
    assert "delivery_delay_ticks" not in episode["bandwidth_budget"]
    info["bandwidth_budget"]["delivery_delay_ticks"] = 2
    delayed_episode = hs.build_seat_episode(info)
    assert delayed_episode["bandwidth_budget"]["delivery_delay_ticks"] == 2
    info["bandwidth_budget"]["drop_chance"] = 0.25
    noisy_episode = hs.build_seat_episode(info)
    assert noisy_episode["bandwidth_budget"]["drop_chance"] == 0.25
    info["bandwidth_budget"]["range_limit"] = 30.0
    limited_episode = hs.build_seat_episode(info)
    assert limited_episode["bandwidth_budget"]["range_limit"] == 30.0
    assert "range_limit" not in episode["bandwidth_budget"]
    assert sp.violations(sp.EPISODE, noisy_episode) == []
    assert sp.violations(sp.EPISODE, delayed_episode) == []
    assert sp.violations(sp.EPISODE, limited_episode) == []
    info["bandwidth_budget"]["payload_corruption_chance"] = 0.5
    corrupted_episode = hs.build_seat_episode(info)
    assert corrupted_episode["bandwidth_budget"]["payload_corruption_chance"] == 0.5
    assert "payload_corruption_chance" not in episode["bandwidth_budget"]
    assert sp.violations(sp.EPISODE, corrupted_episode) == []
    for cost, channels in [(0, []), (4, ["Ping"]), (1, ["Ping", "Note"])]:
        info["bandwidth_budget"].update(ping_cost=cost, channels=channels)
        ping_episode = hs.build_seat_episode(info)
        assert ping_episode["bandwidth_budget"]["ping_cost"] == cost
        assert ping_episode["bandwidth_budget"]["channels"] == channels
        assert sp.violations(sp.EPISODE, ping_episode) == []
    assert "ping_cost" not in episode["bandwidth_budget"]
    assert "channels" not in episode["bandwidth_budget"]


# --------------------------------------------------------------------------- #
# Sim tests
# --------------------------------------------------------------------------- #
def _run(tmp_path, *, tag, config=FOG_CONFIG, seed=1, max_steps=40, extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", str(seed),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic-mem",
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"human_seat/{tag}/seed-{seed}", "--per-agent-serial", *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [line for line in out.getvalue().splitlines() if line.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-3000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    return result, rows[0], [r for r in rows if r.get("record_type") == "step"], trace


def _seat(policy="heuristic-mem", *extra, pace="0"):
    return ("--human-seat", "0", "--seat-bot", policy, "--seat-auto-wait", "off",
            "--seat-pace-tps", pace, *extra)


# The decision trace: what each scientist did and got back, with no wall
# times, reasoning text or seat fields.
PROJECTION = ("agent_id", "step", "tick_before", "tick_after", "action_name",
              "tool_call_json", "action_result", "action_valid", "tool_result_content",
              "inbox_rendered", "message_receipts", "known_nodes")
SEAT_FIELDS = {"seat", "seat_source", "seat_turn_id", "turn_wall_ms", "view_seq",
               "decided_tick", "land_tick"}


def _decisions(steps):
    return [
        tuple(json.dumps(r.get(k), sort_keys=True) for k in PROJECTION)
        for r in steps if not str(r.get("action_name")).startswith("seat_")
    ]


def _assert_same(a, b):
    da, db = _decisions(a), _decisions(b)
    assert len(da) == len(db)
    for index, (x, y) in enumerate(zip(da, db)):
        assert x == y, (index, [(k, u[:200], v[:200]) for k, u, v in zip(PROJECTION, x, y)
                                if u != v])


@requires_sim
def test_a_seat_bot_playing_heuristic_mem_is_the_scripted_seat(tmp_path):
    """Section 11: the human path is the model path. The bot answers every
    turn over the seat protocol with the scripted seat's policy."""
    base = ("--scripted-seat", "1:heuristic-mem")
    human, header, steps, _ = _run(tmp_path, tag="eq_h", extra_args=(*base, *_seat()))
    scripted, _, ref, _ = _run(
        tmp_path, tag="eq_s", extra_args=(*base, "--scripted-seat", "0:heuristic-mem"))
    _assert_same(steps, ref)
    assert human["survival_ticks"] == scripted["survival_ticks"]
    seat_rows = [r for r in steps if r["agent_id"] == 0
                 and not r["action_name"].startswith("seat_")]
    assert seat_rows and all(r["seat"] == "human" and r["seat_source"] == "bot"
                             for r in seat_rows)
    assert all(r["land_tick"] == r["decided_tick"] for r in seat_rows)
    assert not any("seat" in r for r in steps if r["agent_id"] == 1)
    assert header["human_seats"]["0"]["controller"] == "bot:heuristic-mem"
    assert header["per_agent"][0]["human_seat"] == "bot:heuristic-mem"
    block = human["per_agent"]["0"]
    assert block["seat"] == "human" and block["tokens_prompt"] == 0
    assert block["seat_answered_by"] == {"bot": block["seat_turns"]}
    assert human["human_seats"]["0"]["arm"]["clock"] == "paused"


@requires_sim
def test_a_seat_bot_playing_heuristic_comms_is_the_scripted_seat_on_assigned16(tmp_path):
    """The channel (inbox and receipts only inside results) and the assigned
    charge through the seat."""
    base = ("--messaging", "on", "--assigned-latency-ticks", "16",
            "--scripted-seat", "1:heuristic-comms")
    _, _, steps, _ = _run(tmp_path, tag="eqc_h", max_steps=40,
                          extra_args=(*base, *_seat("heuristic-comms")))
    _, _, ref, _ = _run(tmp_path, tag="eqc_s", max_steps=40,
                        extra_args=(*base, "--scripted-seat", "0:heuristic-comms"))
    _assert_same(steps, ref)
    seat_rows = [r for r in steps if r["agent_id"] == 0 and "land_tick" in r]
    commands = [r for r in seat_rows if r["action_name"] in llm_agent.COMMAND_TOOLS]
    assert any(r["action_name"] == "send_message" for r in commands)
    assert all(r["land_tick"] - r["decided_tick"] in (0, 16) for r in commands)
    assert any(r["land_tick"] - r["decided_tick"] == 16 for r in commands)


@requires_sim
def test_pacing_leaves_the_trace_unchanged(tmp_path):
    """Finding C1: the paced advance takes the unpaced path in chunks."""
    base = ("--scripted-seat", "1:heuristic-mem")
    _, _, paced, trace = _run(tmp_path, tag="pace_on", max_steps=30,
                              extra_args=(*base, *_seat(pace="3000")))
    _, _, unpaced, _ = _run(tmp_path, tag="pace_off", max_steps=30,
                            extra_args=(*base, *_seat()))
    _assert_same(paced, unpaced)
    io_rows = [json.loads(line) for line in
               Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
    states = {r["msg"]["state"] for r in io_rows if r["msg"].get("type") == "clock"}
    assert {"running", "your_turn", "ended"} <= states


@requires_sim
def test_a_slow_seat_changes_nothing_on_paused_and_assigned_and_is_charged_on_replay(tmp_path):
    """Probe 2 as a test, with one slow seat beside a fast scripted one."""
    base = ("--scripted-seat", "1:heuristic-mem")
    for clock in ((), ("--assigned-latency-ticks", "16")):
        _, _, slow, _ = _run(tmp_path, tag=f"slow{len(clock)}", max_steps=12,
                             extra_args=(*base, *clock, *_seat(),
                                         "--seat-bot-delay-ms", "150"))
        _, _, fast, _ = _run(tmp_path, tag=f"fast{len(clock)}", max_steps=12,
                             extra_args=(*base, *clock, *_seat()))
        _assert_same(slow, fast)
    replay = ("--latency-replay-rate", "20")
    result, header, steps, _ = _run(
        tmp_path, tag="slow_replay", max_steps=12,
        extra_args=(*base, *replay, *_seat("view"), "--seat-bot-delay-ms", "150"))
    assert header["human_seats"]["0"]["arm"]["clock"] == "replay"
    assert header["human_seats"]["0"]["arm"]["queue_max"] == 0
    seat_rows = [r for r in steps if r["agent_id"] == 0 and "land_tick" in r]
    # 150 ms at 20 ticks a second is 3 ticks a decision, give or take one of
    # rounding carry.
    charges = [r["land_tick"] - r["decided_tick"] for r in seat_rows]
    assert charges and min(charges) >= 2
    assert result["per_agent"]["0"]["latency_charged_ticks"] >= 2 * len(charges)
    assert result["per_agent"]["1"]["latency_charged_ticks"] == 0


def _allowed_sets(observations):
    from test_llm_agent_messaging import _fog_zone_info, allowed_from_observations

    return allowed_from_observations(observations, _fog_zone_info())


def _leak_run(tmp_path, *, tag, bypass=False, max_steps=80):
    """A fogged messaging episode with the view bot in seat 0 and a
    heuristic-comms teammate. Returns the messages sent to the seat and the
    seat's allowed set from its own observations."""
    from openreward import zmq_bridge

    observations = {0: [], 1: []}
    original_ingest = zmq_bridge.ZmqBridge._ingest_observation
    original_build = hs.build_seat_view

    def ingest(self, agent_id, obs):
        observations.setdefault(agent_id, []).append(obs)
        return original_ingest(self, agent_id, obs)

    def leaky_view(env, agent_id, **kwargs):
        # The negative control: bypass the allowlist with raw teammate data
        # and a known unseen sentinel. The sentinel keeps this control valid
        # even when a stronger bot explores every real node in the episode.
        view = original_build(env, agent_id, **kwargs)
        view["raw"] = {
            "observations": env.bridge.get_all_latest(),
            "planted_leak": {"node_id": 99999999, "zone_id": 999,
                             "resource_type": "CryoCrystal",
                             "position": {"x": 999.0, "y": 999.0}},
        }
        return view

    patches = [mock.patch.object(zmq_bridge.ZmqBridge, "_ingest_observation", ingest)]
    if bypass:
        patches += [
            mock.patch.object(hs, "build_seat_view", leaky_view),
            mock.patch.object(sp, "validate_server", lambda message: []),
        ]
    with contextlib.ExitStack() as stack:
        for patch in patches:
            stack.enter_context(patch)
        result, header, steps, trace = _run(
            tmp_path, tag=tag, max_steps=max_steps,
            extra_args=("--messaging", "on", "--scripted-seat", "1:heuristic-comms",
                        *_seat("view", pace="4000")),
        )
    io_rows = [json.loads(line) for line in
               Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
    sent = [r["msg"] for r in io_rows if r["dir"] == "out"]
    return sent, _allowed_sets(observations)[0], result, steps


def _scan(sent, allowed):
    from test_llm_agent_messaging import scan_json, scan_string

    leaks = []
    for message in sent:
        where = f"{message['type']} {message['seq']}"
        if message["type"] == "hello":
            scan_string(message["system_prompt"], 0, allowed, where, leaks)
            continue
        if message["type"] == "result":
            scan_string(message["content"], 0, allowed, where, leaks)
            continue
        scan_json(message, 0, allowed, where, leaks)
    return leaks


# Keys of the spectator stream and the raw observation that no seat message
# may carry. Positions are allowed in the public map, the scientist's own
# observed location, visible structures, and the sim's offered targets.
SPECTATOR_ONLY_KEYS = {
    "fauna_schedule", "nodes", "agents", "raw", "self_state", "visible_agents",
    "visible_resources", "velocity", "messages", "message_receipts",
}


def _entity_positions(message):
    """Paths that carry a position outside the places it is allowed."""
    if message["type"] == "hello":
        return []
    found = []

    def walk(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                here = f"{path}.{key}"
                own = path == "$.obs.agent"
                visible_structure = path == "$.obs.visible_structures"
                if key == "position" and ".available_actions.can_" not in path and not (
                    own or visible_structure
                ):
                    found.append(here)
                walk(item, here)
        elif isinstance(value, list):
            for item in value:
                walk(item, path)

    walk(message, "$")
    return found


def _keys(value, out):
    if isinstance(value, dict):
        for key, item in value.items():
            out.add(key)
            _keys(item, out)
    elif isinstance(value, list):
        for item in value:
            _keys(item, out)
    return out


@requires_sim
def test_nothing_sent_to_the_seat_leaks_under_fog(tmp_path):
    """The P1 leak scanner over every message the seat received, plus the
    allowlist and the spectator-only keys (section 3.4)."""
    sent, allowed, result, steps = _leak_run(tmp_path, tag="leak")
    kinds = {m["type"] for m in sent}
    assert {"hello", "view", "turn", "result", "clock", "end", "pong"} <= kinds
    assert _scan(sent, allowed) == []
    for message in sent:
        assert sp.validate_server(message) == [], message["type"]
        keys = _keys({k: v for k, v in message.items()
                      if k not in ("tools", "content")}, set())
        assert not keys & SPECTATOR_ONLY_KEYS, (message["type"], keys & SPECTATOR_ONLY_KEYS)
        assert _entity_positions(message) == [], message["type"]
    views = [m for m in sent if m["type"] == "view"]
    assert views and all("inbox" not in m["obs"] and "sent" not in m["obs"] for m in views)
    # Another scientist's corruption phase never reaches the seat under fog.
    for view in views:
        for entry in view["obs"].get("team") or []:
            assert "corruption_phase" not in entry
    # Messages reached the person only inside results.
    assert any('"inbox":[{' in m["content"] for m in sent if m["type"] == "result")
    assert result["per_agent"]["0"]["controller"] == "bot:view"
    if os.environ.get("THAW_UPDATE_SEAT_CAPTURE"):
        _write_capture(sent)


def _write_capture(sent):
    """runner_capture.jsonl for the Rust decode test: the first of each
    message type and the first view with memory."""
    chosen, seen = [], set()
    for message in sent:
        kind = message["type"]
        if kind == "view" and not message["obs"].get("known_nodes"):
            continue
        if kind not in seen:
            seen.add(kind)
            chosen.append(message)
    CAPTURE.write_text("".join(sp.dumps(m) + "\n" for m in chosen))


def test_the_committed_runner_capture_is_allowlisted():
    lines = [json.loads(line) for line in CAPTURE.read_text().splitlines() if line.strip()]
    assert {"hello", "view", "turn", "result", "end"} <= {m["type"] for m in lines}
    for message in lines:
        assert sp.validate_server(message) == []


@requires_sim
def test_the_leak_test_fails_when_the_allowlist_is_bypassed(tmp_path):
    # Keep the planted-leak control short; the positive coverage run above
    # still exercises a complete eighty-step episode.
    sent, allowed, _, _ = _leak_run(tmp_path, tag="leakctl", bypass=True,
                                   max_steps=10)
    kinds = {kind for _, kind, _ in _scan(sent, allowed)}
    assert {"node_id", "zone_resource"} <= kinds, kinds
    views = [m for m in sent if m["type"] == "view"]
    assert any(sp.violations(sp.SERVER_TREES["view"], m) for m in views)
    assert any(_entity_positions(m) for m in views)
    assert any(_keys(m, set()) & SPECTATOR_ONLY_KEYS for m in views)


@requires_sim
def test_an_out_of_process_runner_and_the_standalone_bot(tmp_path):
    """The runner in its own process, the bot reading its endpoints file:
    the path the bridge will take (HS-3)."""
    import subprocess

    endpoints = tmp_path / "seat.json"
    trace = tmp_path / "trace_oop.jsonl"
    cmd = [
        sys.executable, str(_HERE / "llm_agent.py"), "--provider", "fake",
        "--model", "openai.gpt-5.6-fake", "--config", FOG_CONFIG, "--seed", "2",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--max-steps", "12", "--per-agent-serial",
        "--scripted-seat", "1:heuristic-mem", "--human-seat", "0",
        "--assigned-latency-ticks", "16", "--seat-pace-tps", "2000",
        "--seat-endpoints-file", str(endpoints), "--step-log", str(trace),
    ]
    proc = subprocess.Popen(cmd, cwd=str(_ROOT), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    try:
        code = seat_bot.main(["--endpoints", str(endpoints), "--timeout-s", "300"])
        out, _ = proc.communicate(timeout=300)
    finally:
        if proc.poll() is None:
            proc.kill()
    assert code == 0, out[-3000:]
    assert proc.returncode == 0, out[-3000:]
    result = json.loads([line for line in out.splitlines()
                         if line.startswith("RESULT_JSON: ")][0][len("RESULT_JSON: "):])
    block = result["per_agent"]["0"]
    assert block["controller"] == "human:anon"
    assert block["seat_answered_by"].get("bot", 0) > 0
    assert block["seat_answered_by"].get("auto", 0) > 0
    assert block["decision_wall_ms"]["n"] == block["seat_answered_by"]["bot"]
    assert result["human_seats"]["0"]["arm"]["clock"] == "assigned"


@requires_sim
def test_a_seat_nobody_answers_is_abandoned(tmp_path):
    result, header, steps, trace = _run(
        tmp_path, tag="abandon", max_steps=10,
        extra_args=("--scripted-seat", "1:heuristic-mem", "--human-seat", "0",
                    "--seat-pace-tps", "0", "--seat-abandon-s", "1"),
    )
    assert result["outcome"] == "abandoned" and result["seat_abandoned"] is True
    assert result["per_agent"]["0"]["seat_abandoned"] is True
    assert result["per_agent"]["0"]["controller"] == "human:anon"
    assert "SeatAbandoned" in result.get("infrastructure_error", "")


def test_human_seat_options_are_checked():
    import argparse

    def args(**overrides):
        base = dict(human_seat=0, architecture="per-agent", realtime=False,
                    synchronous=True, injected_latency_file=None, scripted_seat=None,
                    seat_pace_tps=120.0, seat_queue_max=3, seat_reminder_s=60.0,
                    seat_timeout_s=600.0, seat_abandon_s=1800.0, seat_bot=None)
        base.update(overrides)
        return argparse.Namespace(**base)

    check = llm_agent.check_human_seat_args
    assert check(args()) is None
    assert check(args(seat_bot="view")) is None
    assert check(args(seat_bot="heuristic-comms")) is None
    assert "per-agent" in check(args(architecture="centralized"))
    assert "synchronous" in check(args(realtime=True))
    assert "also a --scripted-seat" in check(args(scripted_seat=["0:heuristic"]))
    assert "--seat-bot" in check(args(seat_bot="oracle"))
    assert "positive" in check(args(seat_timeout_s=0))
    assert "needs --human-seat" in check(args(human_seat=None, seat_bot="view"))


def test_the_bot_brains_answer_in_the_models_argument_shape():
    brain = seat_bot.ViewBrain()
    hello = {"episode": {"outpost": {"zone_id": 0}, "inventory_slots": 4,
                         "zones": [{"zone_id": 0}, {"zone_id": 1}]}}
    view = {"obs": {"agent": {"zone": 1, "inventory": [], "last_action_outcome": None},
                    "available_actions": {"can_gather": [{"node_id": 5}]}}}
    turn = {"tools": ["move_to", "gather", "wait_for"]}
    assert brain.decide(turn, {"hello": hello, "view": view}) == (
        "gather", {"resource_node": 5})
    view["obs"]["agent"]["last_action_outcome"] = {"result": "started"}
    assert brain.decide(turn, {"hello": hello, "view": view})[0] == "wait_for"


def test_view_brain_uses_seat_action_ids_for_processing_and_deposit():
    brain = seat_bot.ViewBrain()
    hello = {"episode": {"outpost": {"zone_id": 0}, "inventory_slots": 4}}
    agent = {"zone": 0, "last_action_outcome": None,
             "inventory": [{"slot": 2, "item": "GeothermalOre", "quantity": 5}]}
    actions = {"can_process": [{"station_id": 7,
                                 "processable_inventory_slots": [2]}]}
    turn = {"tools": ["process", "deposit", "move_to"]}
    view = {"obs": {"agent": agent, "available_actions": actions}}
    assert brain.decide(turn, {"hello": hello, "view": view}) == (
        "process", {"input_slot": 2, "station": 7})

    agent["inventory"] = [{"slot": 2, "item": "FuelRod", "quantity": 5}]
    actions["can_deposit"] = [{"target_id": 3, "accepts": ["FuelRod"],
                               "depositable_inventory_slots": [2]}]
    assert brain.decide(turn, {"hello": hello, "view": view}) == (
        "deposit", {"target": 3, "slot": 2})


def test_seat_describes_every_mission_alternative_without_private_fields():
    goals = [
        {"type": "maintain_throughput", "min_rate": 0.5, "for_ticks": 20},
        {"type": "recover_from_plague", "resource_type": "XenofloraSample", "recovery_ticks": 60},
        {"type": "complete_any_research", "node_ids": ["survey", "power_focus"]},
    ]
    info = {"scenario_criteria": [
        {"type": "any_of", "criteria": [dict(g, hidden_schedule=[7200]) for g in goals]},
        *goals,
    ]}
    episode = hs.build_seat_episode(info)
    assert episode["scenario_goal_groups"] == [
        {"any_of": True, "goals": goals},
        *[{"any_of": False, "goals": [g]} for g in goals],
    ]
    assert sp.violations(sp.EPISODE, episode) == []
    assert "hidden_schedule" not in json.dumps(episode)
