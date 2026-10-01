"""The P3 LLM surface against the real sim (fake provider, USD 0).

Until WP1's scheduled trigger lands, fauna is switched on the way the P3
design probe did it (docs/reboot/p3_design.md section 3): zone 3 of
scalem3_1x starts fully thawed, so the natural leviathan roll fires there
and nowhere else. The config is written to episodes/zz_test_p3_*.toml for
the test and removed afterwards; it is never committed. The same checks
hold on WP1's levm3_1x once it exists.

Skips when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import uuid
from pathlib import Path
from unittest import mock

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402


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

LEV_ZONE = 3


def write_leviathan_probe(*, chance=0.05, departure=400, threshold=None, name=None,
                          perception=None, fauna_extra=None):
    """episodes/zz_test_p3_<id>.toml: scalem3_1x with zone 3 thawed and the
    natural leviathan roll on. perception fogs it (P1's fog settings);
    fauna_extra adds [fauna] fields, which a sim before WP1 ignores.
    Returns (config name, path)."""
    cfg = toml.load(_ROOT / "episodes" / "scalem3_1x.toml")
    for zone in cfg["map"]["zones"]:
        if int(zone["zone_id"]) == LEV_ZONE:
            zone["initial_thaw_level"] = 1.0
    cfg["fauna"]["leviathan_biosphere_threshold"] = 0.99
    cfg["fauna"]["leviathan_spawn_chance_per_tick"] = chance
    cfg["fauna"]["leviathan_departure_ticks"] = departure
    if threshold is not None:
        cfg["fauna"]["repel_threshold"] = threshold
    if perception is not None:
        cfg["agents"]["perception_range"] = perception
        cfg["agents"]["perception_noise_range"] = 10000.0
    cfg["fauna"].update(fauna_extra or {})
    name = name or f"zz_test_p3_{uuid.uuid4().hex[:8]}"
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text(
        "# Test fixture written by tools/baselines/test_llm_fauna_sim.py. "
        "Do not commit.\n\n" + toml.dumps(cfg), encoding="utf-8")
    return name, path


@pytest.fixture
def leviathan_config():
    name, path = write_leviathan_probe()
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


def run_fake(tmp_path, config, *, tag, max_steps=60, extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", "1",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic",
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"p3/{tag}/seed-1", "--wall-timeout", "600",
        "--assigned-latency-ticks", "16", "--division-hint", "off",
        "--mechanics-in-system-prompt",
        *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [l for l in out.getvalue().splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-2000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    header = next(r for r in rows if r.get("record_type") == "episode_header")
    steps = [r for r in rows if r.get("record_type") == "step"]
    return result, header, steps


@requires_sim
def test_a_fauna_episode_states_the_config_and_wakes_on_the_leviathan(
        tmp_path, leviathan_config):
    result, header, steps = run_fake(tmp_path, leviathan_config, tag="lev")
    system = header["system_prompt"]
    assert "needs 3 agents" not in system
    assert "3 different scientists each complete a 30-tick repel" in system
    assert "loses 0.333 energy per tick" in system
    assert "400 ticks after it arrives" in system
    assert header["wake_on_threat"] == result["wake_on_threat"] == "on"
    assert header["fauna"]["kinds"] == ["leviathan"]
    repel_tools = [t for t in header["tool_schema"] if t["function"]["name"] == "repel"]
    assert "3 different scientists" in repel_tools[0]["function"]["description"]
    # The leviathan reaches the JSON observation with its id and zone.
    seen = []
    for row in steps:
        content = row.get("tool_result_content") or ""
        if content.startswith("{"):
            for fauna in json.loads(content).get("visible_fauna") or []:
                seen.append(fauna)
    leviathans = [f for f in seen if f["fauna_type"] == "leviathan"]
    assert leviathans, "no leviathan reached an observation"
    assert {f["zone_id"] for f in leviathans} == {LEV_ZONE}
    assert all(f["fauna_id"] is not None for f in leviathans)
    assert all(f["repel_threshold"] == 3 for f in leviathans)
    wakes = [r for r in steps if r.get("action_name") == "wake_on_threat"]
    assert wakes, "no scientist was woken by the leviathan"
    for row in wakes:
        extra = row.get("provider_extra") or row
        assert extra.get("threat") in (
            llm_agent.THREAT_LEVIATHAN_SEEN, llm_agent.THREAT_TARGETED,
            llm_agent.THREAT_REPEL_COMPLETED)
    per_agent = result["per_agent"]
    assert sum(entry["wake_on_threat"] for entry in per_agent.values()) == len(wakes)


@requires_sim
def test_wake_on_threat_off_writes_no_wake_rows(tmp_path, leviathan_config):
    result, header, steps = run_fake(
        tmp_path, leviathan_config, tag="lev_off", max_steps=30,
        extra_args=("--wake-on-threat", "off"))
    assert header["wake_on_threat"] == result["wake_on_threat"] == "off"
    assert not [r for r in steps if r.get("action_name") == "wake_on_threat"]


@requires_sim
def test_repel_rows_carry_the_outcome_and_the_accumulator():
    """Drive the environment directly: scientist 0 walks to the leviathan's
    zone and repels; the dispatch row names the zone and the accumulator,
    and the wait that sees the repel resolve carries its result."""
    from openreward.server import ThawEnvironment

    name, path = write_leviathan_probe(chance=1.0, departure=5000)
    env = ThawEnvironment(task_spec={
        "config": name, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default", "seed": 1,
    })
    try:
        env.setup()
        assert env.fauna is not None and env.fauna.kinds == ("leviathan",)
        llm_agent.dispatch_tool_call(env, "move_to", {"agent_id": 0, "target_zone": LEV_ZONE})
        for _ in range(40):
            llm_agent.dispatch_tool_call(env, "wait_for", {"agent_id": 0, "max_ticks": 50})
            obs = env.bridge.get_latest_observation(0) or {}
            state = obs.get("self_state") or {}
            location = state.get("location") or {}
            if location.get("kind") != "on_route" and state.get("current_zone") == LEV_ZONE:
                break
        else:
            pytest.fail("scientist 0 never reached the leviathan zone")
        dispatched, _ = llm_agent.dispatch_tool_call(
            env, "repel", {"agent_id": 0, "zone": LEV_ZONE})
        meta = dispatched.metadata
        assert meta["repel_zone"] == LEV_ZONE
        assert meta["repel_result"] in ("started", "pending", "success")
        assert meta["leviathan"]["zone_id"] == LEV_ZONE
        assert meta["leviathan"]["repel_threshold"] == 3
        assert meta["leviathan"]["repel_points"] == 0
        waited, _ = llm_agent.dispatch_tool_call(
            env, "wait_for", {"agent_id": 0, "max_ticks": 60})
        meta = waited.metadata
        assert meta["repel_zone"] == LEV_ZONE
        assert meta["repel_result"] == "success"
        assert meta["repel_detail"] == "repel contribution added"
        assert meta["leviathan"]["repel_points"] == 1
    finally:
        with contextlib.suppress(Exception):
            env.teardown()
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


# -- The fauna fake policies and scripted seats (section 7), played by WP3's
# tools/baselines/fauna_policy.py. make_fauna_policy is wrapped so the test
# sees every policy a seat builds and what it was built with. --


@pytest.fixture
def fauna_policies(monkeypatch):
    import fauna_policy

    made = []
    real = fauna_policy.make_fauna_policy

    def recording(mode, **kwargs):
        policy = real(mode, **kwargs)
        policy.made_with = dict(kwargs)
        received = []
        receive = policy.receive

        def receive_and_keep(agent_id, entry):
            received.append(dict(entry))
            receive(agent_id, entry)

        policy.receive = receive_and_keep
        policy.received = received
        made.append(policy)
        return policy

    monkeypatch.setattr(fauna_policy, "make_fauna_policy", recording)
    return made


@pytest.fixture
def standing_leviathan():
    name, path = write_leviathan_probe(chance=1.0, departure=5000)
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


@requires_sim
def test_the_rally_fake_policy_plays_the_fauna_controller(
        tmp_path, fauna_policies, standing_leviathan):
    # The leviathan arrives on tick 1; the rendezvous is 592 ticks later
    # (T_rally on this map), so the episode runs past it.
    result, header, steps = run_fake(
        tmp_path, standing_leviathan, tag="rally", max_steps=400,
        extra_args=("--fake-policy", "heuristic-rally"))
    assert sorted(p.made_with["agent_id"] for p in fauna_policies) == [0, 1, 2]
    assert {p.mode for p in fauna_policies} == {"rally"}
    assert all(p.made_with["config"] == standing_leviathan for p in fauna_policies)
    assert all(p.made_with["seed"] == 1 and p.made_with["comms"] is False
               for p in fauna_policies)
    assert all(p.counts["rally_moves"] > 0 for p in fauna_policies)
    repels = [r for r in steps if r.get("action_name") == "repel"]
    assert {r["agent_id"] for r in repels} == {0, 1, 2}
    assert all(r["tool_metadata"]["repel_zone"] == LEV_ZONE for r in repels)


@requires_sim
def test_a_rally_seat_beside_the_model_seats(tmp_path, fauna_policies,
                                             standing_leviathan):
    result, header, steps = run_fake(
        tmp_path, standing_leviathan, tag="seat", max_steps=40,
        extra_args=("--scripted-seat", "1:heuristic-rally",
                    "--scripted-seat", "2:heuristic-rally"))
    assert result["scripted_seats"] == {"1": "heuristic-rally", "2": "heuristic-rally"}
    assert sorted(p.made_with["agent_id"] for p in fauna_policies) == [1, 2]
    assert result["per_agent"]["1"]["tokens_prompt"] == 0


@requires_sim
def test_a_comms_rally_seat_sends_a_rally_and_reads_it_back(
        tmp_path, fauna_policies, standing_leviathan):
    result, header, steps = run_fake(
        tmp_path, standing_leviathan, tag="comms", max_steps=60,
        extra_args=("--fake-policy", "heuristic-rally-comms", "--messaging", "on"))
    sends = [r for r in steps if r.get("action_name") == "send_message"]
    kinds = [json.loads(r["tool_args_json"]).get("kind") for r in sends]
    rallies = [r for r, kind in zip(sends, kinds) if kind == "rally"]
    assert rallies, [r.get("tool_args_json") for r in sends]
    assert all(r["tool_metadata"]["message_kinds"][0] == "rally" for r in rallies)
    delivered = [r for r in rallies if r["tool_metadata"]["action_result"] == "delivered"]
    assert delivered
    # every seat that saw the leviathan alerts (threat) and names the
    # rendezvous (rally); what the others read back is those two kinds
    assert any(p.received for p in fauna_policies)
    received = {e["kind"] for p in fauna_policies for e in p.received}
    assert "rally" in received and received <= {"threat", "rally"}
    at_ticks = {e["at_tick"] for p in fauna_policies for e in p.received
                if e["kind"] == "rally"}
    # the first leviathan arrives on tick 1 (chance 1.0), so the first rally
    # names tick 1 plus T_rally; after a repel the roll brings another one
    assert min(at_ticks) == 1 + fauna_policies[0].t_rally(LEV_ZONE)


# -- The fauna leak test (sections 5.2 and 11, WP4; review R16): under fog
# no scientist sees a fauna outside its view, and no surface carries the
# schedule or GlobalState. --

# A schedule_draw with values that appear nowhere else in the config or the
# rules; a sim before WP1 ignores the block, and the fauna text reads it.
SENTINEL_DRAW = {
    "kind": "leviathan", "zones": [3], "count": 2, "first_tick": 2345,
    "last_tick": 13579, "min_gap": 2468, "departure_ticks": 400,
}
SENTINELS = ("2345", "13579", "2468", "schedule", "first_tick", "last_tick",
             "min_gap")
# The zones and routes from which a scientist at perception 60 can see the
# zone 3 point: the zone itself and the last stretch of routes 0-3 and 3-4.
VIEW_OF_ZONE_3 = {("in_zone", 3), ("on_route", 3), ("on_route", 4)}


def _surfaces(header, steps):
    """(where, text) for every text an agent reads: each scientist's system
    prompt (the header keeps scientist 0's; the others differ only in the
    preamble and the own view), the tool schema and every tool result."""
    yield "system", header["system_prompt"]
    yield "tools", json.dumps(header["tool_schema"])
    for row in steps:
        content = row.get("tool_result_content")
        if content:
            yield f"step {row.get('step')} agent {row.get('agent_id')}", content


def _keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from _keys(item)


@requires_sim
def test_no_fauna_leaks_outside_a_scientists_view_under_fog(tmp_path):
    name, path = write_leviathan_probe(
        chance=0.05, departure=400, perception=60.0,
        fauna_extra={"schedule_draw": dict(SENTINEL_DRAW)})
    try:
        result, header, steps = run_fake(
            tmp_path, name, tag="leak", max_steps=120,
            extra_args=("--fake-policy", "heuristic-comms", "--messaging", "on"))
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)
    assert result["fogged"] is True
    leaks = []
    for where, text in _surfaces(header, steps):
        for sentinel in SENTINELS:
            if sentinel in text:
                leaks.append((where, "schedule", sentinel))
    seen_by = set()
    unseen_rows = 0
    for row in steps:
        content = row.get("tool_result_content") or ""
        if not content.startswith("{"):
            continue
        obs = json.loads(content)
        for key in _keys(obs):
            if key in ("fauna_count", "global_state", "GlobalState"):
                leaks.append((row.get("step"), "global_state", key))
        agent = obs.get("agent") or {}
        location = agent.get("location") or {}
        where = (location.get("kind"),
                 location.get("zone_id") if location.get("kind") == "in_zone"
                 else location.get("route_id"))
        fauna = obs.get("visible_fauna") or []
        leviathan_events = [e for e in obs.get("events") or [] if "leviathan" in e]
        if fauna or leviathan_events:
            seen_by.add(agent.get("id"))
            if where not in VIEW_OF_ZONE_3:
                leaks.append((row.get("step"), "out_of_view", where, fauna, leviathan_events))
        else:
            unseen_rows += 1
        for zone in obs.get("world") or []:
            if zone.get("has_leviathan") and where not in VIEW_OF_ZONE_3:
                leaks.append((row.get("step"), "has_leviathan", where))
    assert not leaks, leaks[:5]
    # The test would pass vacuously if nobody ever saw the leviathan, or if
    # everybody always did.
    assert seen_by, "no scientist ever saw the leviathan"
    assert unseen_rows > 0


@requires_sim
def test_the_rules_answer_carries_no_schedule(tmp_path):
    from openreward.server import GetRulesParams, ThawEnvironment

    name, path = write_leviathan_probe(
        chance=0.05, fauna_extra={"schedule_draw": dict(SENTINEL_DRAW)})
    env = ThawEnvironment(task_spec={
        "config": name, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default", "seed": 1,
    })
    try:
        env.setup()
        rules = env.get_rules(GetRulesParams()).blocks[0].text
        info = json.dumps(env.episode_info)
    finally:
        with contextlib.suppress(Exception):
            env.teardown()
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)
    for sentinel in SENTINELS:
        assert sentinel not in rules, sentinel
        assert sentinel not in info, sentinel
