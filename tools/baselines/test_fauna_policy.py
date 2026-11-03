"""The P3 scripted fauna controllers (docs/reboot/p3_design.md section 7, WP3).

Unit tests on hand-built observations of the scalem3_1x map, then episodes on
the real sim (skipped when no thaw-sim binary is built):

- on a config with no fauna every policy plays the stock heuristic exactly
  (the action log is byte-identical to v1's, and to --fauna-policy blind);
- on a fixed-schedule leviathan config, rally repels with three completions
  inside the window, and avoid never repels;
- the oracle reads the schedule the sim spawns.
"""

from __future__ import annotations

import concurrent.futures
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import fauna_policy as fp  # noqa: E402

SCALEM3 = "scalem3_1x"
LEV_ZONE = 3


def test_repel_coordination_uses_only_the_acting_seats_offer():
    from repel_coordination_policy import RepelCoordinationPolicy

    def request(seat, offer, outcome=None):
        view = {'agent': {'id': seat, 'last_action_outcome': outcome},
                'available_actions': {'can_repel': offer}}
        return {'input': [{'type': 'function_call_output', 'output': json.dumps(view)}],
                'private_sim_snapshot': {'leviathan_zone': 7}}

    team = RepelCoordinationPolicy(1, coordinated=True)
    solo = RepelCoordinationPolicy(1, coordinated=False)
    offer = {'in_leviathan_zone': True, 'leviathan_zone': 0}
    assert team.decide(request(1, None)) == ('observe', {})
    assert team.decide(request(1, offer)) == ('repel', {'zone': 0})
    assert team.decide(request(1, offer, {'result': 'pending'})) == ('observe', {})
    assert solo.decide(request(1, offer)) == ('observe', {})
    assert RepelCoordinationPolicy(0, coordinated=False).decide(request(0, offer)) == ('repel', {'zone': 0})
    with pytest.raises(ValueError, match='another scientist'):
        team.decide(request(0, offer))


def test_repel_coordination_worlds_differ_only_in_required_contributors():
    low = toml.load(_ROOT / 'episodes/repel_coordination_1_dev.toml')
    high = toml.load(_ROOT / 'episodes/repel_coordination_3_dev.toml')
    assert low['fauna'].pop('repel_threshold') == 1
    assert high['fauna'].pop('repel_threshold') == 3
    assert low == high


def test_repel_screen_rejects_a_command_without_a_visible_offer():
    from tools.experiments.repel_coordination_screen import observe_actions

    seats = []
    for i in range(3):
        prompt = f'ARCHITECTURE: per-agent. You control scientist {i} only.'
        seats.append({'agent_id': i, 'system_prompt': prompt,
                      'system_prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest()})
    view = lambda i: json.dumps({'tick': 10, 'agent': {'id': i}, 'available_actions': {'can_repel': None}})
    records = [{'per_agent': seats}] + [dict(agent_id=i, model_response=True, action_name='observe',
        action_result='ok', dispatched=True, clock_billed=True, tool_args_json='{}', tick_after=10, tool_result_content=view(i))
        for i in range(3)]
    cell = {'policy': 'repel-coordinated'}
    assert len(observe_actions(records, cell)[0]) == 3
    records.append(dict(agent_id=1, model_response=True, action_name='repel', action_result='pending',
                        dispatched=True, clock_billed=True, action_valid=True, tool_args_json='{"zone": 0}', tick_before=11,
                        tick_after=11, tool_result_content=view(1)))
    with pytest.raises(ValueError, match='public observation'):
        observe_actions(records, cell)


def _sim_binary():
    try:
        from openreward import sim_manager

        path, _ = sim_manager.select_thaw_sim_binary()
        return path
    except Exception:
        return None


requires_sim = pytest.mark.skipif(_sim_binary() is None,
                                  reason="thaw-sim binary not built in this checkout")


def _info():
    cfg = fp.load_config(SCALEM3)
    return {
        "zones": [{"zone_id": z["zone_id"], "position": z["position"]}
                  for z in cfg["map"]["zones"]],
        "routes": cfg["map"]["routes"],
        "outpost": {"zone_id": 0},
        "params": dict(cfg["params"]),
    }


ZONES = {int(z["zone_id"]): dict(z["position"]) for z in _info()["zones"]}


def _obs(tick, *, zone=0, energy=100.0, fauna=(), events=(), route=None,
         velocity=(0.0, 0.0), pending=None, can_gather=(), resources=(),
         send=None, visible_zones=None, inventory=None):
    if route is None:
        location = {"kind": "in_zone", "zone_id": zone}
        pos = dict(ZONES[zone])
    else:
        route_id, progress = route
        a, b = {3: (0, 3), 4: (3, 4), 0: (0, 1)}[route_id]
        pa, pb = ZONES[a], ZONES[b]
        pos = {"x": pa["x"] + (pb["x"] - pa["x"]) * progress,
               "y": pa["y"] + (pb["y"] - pa["y"]) * progress}
        location = {"kind": "on_route", "route_id": route_id, "progress": progress}
    lao = None
    if pending:
        lao = {"result": "pending", "action_executed": {"action_type": pending}}
    zones_seen = ZONES if visible_zones is None else visible_zones
    lev_zones = {int(f["current_zone"]) for f in fauna if f["fauna_type"] == "leviathan"}
    return {
        "tick": tick,
        "self_state": {
            "position": pos, "velocity": {"x": velocity[0], "y": velocity[1]},
            "energy": energy, "max_energy": 100.0, "is_exhausted": False,
            "location": location, "current_zone": zone,
            "inventory": inventory or [{"slot": i, "item_type": None} for i in range(4)],
        },
        "last_action_outcome": lao,
        "available_actions": {"can_move": True, "can_gather": list(can_gather),
                              "can_send_message": send or {}},
        "visible_fauna": list(fauna),
        "visible_zones": [{"zone_id": z, "has_leviathan": z in lev_zones} for z in zones_seen],
        "visible_resources": list(resources),
        "base_status": {lane: {"buffer": 40.0, "buffer_max": 50.0}
                        for lane in ("thermal", "power", "biofilter")},
        "events": list(events),
    }


def _leviathan(tick, spawn, departure=1800, zone=LEV_ZONE):
    return {"fauna_id": 15, "fauna_type": "leviathan", "current_zone": zone,
            "behavior_state": "dormant", "apparent_target": None,
            "position": dict(ZONES[zone]),
            "departs_in_ticks": spawn + departure + 1 - tick}


def _policy(mode, **kwargs):
    base_calls = []

    def base(obs, aid, outpost, zones):
        base_calls.append((obs, aid, dict(zones)))
        return "observe", None

    policy = fp.FaunaPolicy(mode, agent_count=3, episode_info=_info(), config=SCALEM3,
                            base_pick=base, make_move=fp._Move, make_repel=fp._Repel,
                            **kwargs)
    return policy, base_calls


# --------------------------------------------------------------------------- #
# Constants and knowledge
# --------------------------------------------------------------------------- #
def test_t_rally_is_the_longest_route_plus_a_process_plus_twenty():
    policy, _ = _policy("rally")
    # zone 6 to zone 3: 6-5-0-3 = 86.02 + 90 + 94.87 units at speed 0.5
    assert policy.t_rally(LEV_ZONE) == 542 + 30 + 20


def test_the_spawn_tick_is_read_from_the_countdown():
    policy, _ = _policy("rally", schedule=None)
    policy.rules.departure_ticks = (1800,)
    policy.observe(0, _obs(2500, fauna=[_leviathan(2500, spawn=2086)]))
    info = policy.knowledge[0].leviathans[LEV_ZONE]
    assert (info.spawn, info.departs_at, info.present) == (2086, 3887, True)
    assert policy.rendezvous(info) == 2086 + 592
    # seen gone under full vision: the zone shows no leviathan any more
    policy.observe(0, _obs(2700))
    assert not policy.knowledge[0].leviathans[LEV_ZONE].present


def test_knowledge_is_per_scientist_unless_shared():
    private, _ = _policy("rally", memory="private")
    private.observe(0, _obs(100, fauna=[_leviathan(100, spawn=90)]))
    assert LEV_ZONE in private.knowledge[0].leviathans
    assert LEV_ZONE not in private.knowledge[1].leviathans
    shared, _ = _policy("rally", memory="shared")
    shared.observe(0, _obs(100, fauna=[_leviathan(100, spawn=90)]))
    assert LEV_ZONE in shared.knowledge[2].leviathans


# --------------------------------------------------------------------------- #
# avoid (W)
# --------------------------------------------------------------------------- #
def test_avoid_hides_the_blocked_zone_and_never_repels():
    policy, calls = _policy("avoid")
    node3 = {"node_id": 11, "resource_type": "cryo_crystal", "accessible": True,
             "estimated_quantity": 50.0, "position": dict(ZONES[3]), "zone_id": 3}
    node4 = dict(node3, node_id=12, position=dict(ZONES[4]), zone_id=4)
    obs = _obs(2500, fauna=[_leviathan(2500, spawn=2086)], resources=[node3, node4])
    obs["available_actions"]["can_repel"] = {"in_leviathan_zone": True, "leviathan_zone": 3}
    assert policy.pick_action(obs, 0, 0, ZONES) == ("observe", None)
    view, _, zones = calls[-1]
    assert [r["node_id"] for r in view["visible_resources"]] == [12]
    assert "can_repel" not in view["available_actions"]
    assert LEV_ZONE not in zones and 4 in zones
    # with no leviathan the base sees exactly the observation
    policy.pick_action(_obs(3900, resources=[node3, node4]), 0, 0, ZONES)
    view, _, zones = calls[-1]
    assert [r["node_id"] for r in view["visible_resources"]] == [11, 12]
    assert zones == ZONES


def test_avoid_takes_back_a_move_to_the_blocked_zone_only():
    policy, _ = _policy("avoid")
    policy.observe(0, _obs(2500, fauna=[_leviathan(2500, spawn=2086)]))
    to3 = {"Move": {"target": dict(ZONES[3])}}
    to4 = {"Move": {"target": dict(ZONES[4])}}
    obs = _obs(2501, route=(3, 0.2), fauna=[_leviathan(2501, spawn=2086)])
    assert policy.wants_interrupt(0, obs, "move", to3)
    assert not policy.wants_interrupt(0, obs, "move", to4)  # transit to zone 4
    assert not policy.wants_interrupt(0, obs, "gather", None)


# --------------------------------------------------------------------------- #
# rally (R) and rally-oracle (O)
# --------------------------------------------------------------------------- #
def _rally(mode="rally", **kwargs):
    policy, calls = _policy(mode, **kwargs)
    policy.rules.departure_ticks = (1800,)
    return policy, calls


def test_rally_waits_for_its_leave_tick_then_goes():
    policy, _ = _rally()
    spawn = 2086
    rendezvous = spawn + 592
    travel = 190  # zone 0 to zone 3: 94.87 units at 0.5
    early = _obs(rendezvous - travel - 1, fauna=[_leviathan(rendezvous - travel - 1, spawn)])
    assert policy.pick_action(early, 1, 0, ZONES) == ("observe", None)  # base (avoid)
    go = _obs(rendezvous - travel, fauna=[_leviathan(rendezvous - travel, spawn)])
    name, params = policy.pick_action(go, 1, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", LEV_ZONE)


def test_rally_camps_in_the_zone_and_stops_when_energy_runs_short():
    policy, _ = _rally()
    spawn = 2086
    tick = spawn + 592
    here = _obs(tick, zone=LEV_ZONE, fauna=[_leviathan(tick, spawn)])
    name, params = policy.pick_action(here, 2, 0, ZONES)
    assert (name, params.zone) == ("repel", LEV_ZONE)
    tired = _obs(tick, zone=LEV_ZONE, energy=10.0, fauna=[_leviathan(tick, spawn)])
    assert policy.pick_action(tired, 2, 0, ZONES)[0] != "repel"
    # a repel in flight is left alone
    busy = _obs(tick, zone=LEV_ZONE, pending="repel", fauna=[_leviathan(tick, spawn)])
    assert policy.pick_action(busy, 2, 0, ZONES) == ("observe", None)


def test_rally_steps_out_of_the_zone_when_the_wait_would_drain_it():
    policy, _ = _rally()
    spawn = 2086
    # caught in zone 3 at the spawn: 592 ticks at 0.333 per tick is too long
    caught = _obs(spawn + 1, zone=LEV_ZONE, fauna=[_leviathan(spawn + 1, spawn)])
    assert policy.pick_action(caught, 0, 0, ZONES)[0] != "repel"


def test_rally_gives_up_on_a_leviathan_that_leaves_before_the_rendezvous():
    policy, _ = _rally()
    policy.rules.departure_ticks = (300,)
    tick = 2100
    lev = _leviathan(tick, spawn=2086, departure=300)
    here = _obs(tick + 580, zone=0, fauna=[_leviathan(tick + 280, 2086, 300)])
    policy.observe(0, _obs(tick, fauna=[lev]))
    assert policy._rally_target(0, tick) is None
    assert policy.pick_action(here, 0, 0, ZONES) == ("observe", None)


def test_rally_interrupts_a_trip_elsewhere_at_its_leave_tick():
    policy, _ = _rally()
    spawn = 2086
    # heading for zone 4, 9 units short: 99 units (198 ticks) from zone 3
    tick = spawn + 592 - 150
    obs = _obs(tick, route=(4, 0.9), velocity=(0.5, 0.0),
               fauna=[_leviathan(tick, spawn)])
    to4 = {"Move": {"target": dict(ZONES[4])}}
    to3 = {"Move": {"target": dict(ZONES[3])}}
    assert policy.wants_interrupt(0, obs, "move", to4)
    assert not policy.wants_interrupt(0, obs, "move", to3)


def test_travel_on_a_route_follows_the_direction_of_travel():
    graph = fp.ZoneGraph.build(_info(), None)
    # on route 3-4, 90 percent of the way to zone 4, heading to zone 4
    toward4 = _obs(100, route=(4, 0.9), velocity=(0.5, 0.0))
    toward3 = _obs(100, route=(4, 0.9), velocity=(-0.5, 0.0))
    assert graph.travel_units(toward4, 3) == pytest.approx(9.0 + 90.0)
    assert graph.travel_units(toward3, 3) == pytest.approx(81.0)


def test_the_oracle_arrives_before_the_spawn_and_waits():
    schedule = [{"kind": "leviathan", "zone": 3, "at_tick": 5000, "departure_ticks": 1800}]
    policy, _ = _rally("rally-oracle", schedule=schedule)
    leave = 5000 - fp.ORACLE_LEAD_TICKS - 190
    assert policy.pick_action(_obs(leave - 1), 0, 0, ZONES) == ("observe", None)
    name, params = policy.pick_action(_obs(leave), 0, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", LEV_ZONE)
    # in the zone before the spawn: wait; after it: repel
    assert policy.pick_action(_obs(4990, zone=LEV_ZONE), 0, 0, ZONES) == ("observe", None)
    name, _ = policy.pick_action(
        _obs(5001, zone=LEV_ZONE, fauna=[_leviathan(5001, 5000)]), 0, 0, ZONES)
    assert name == "repel"
    # the zone stays open until the spawn, then is blocked until the repel
    assert LEV_ZONE not in policy.blocked_zones(1, 4999)
    assert LEV_ZONE in policy.blocked_zones(1, 5000)
    # before its leave tick no trip starts that would bring it back late:
    # zone 1 and back to zone 3 is 134 + 229 units, 727 ticks
    policy._base_pick = lambda obs, aid, outpost, zones: ("move_to", fp._Move(aid, 1))
    assert policy.pick_action(_obs(4000), 0, 0, ZONES)[0] == "move_to"
    assert policy.pick_action(_obs(4300), 0, 0, ZONES) == ("observe", None)


def test_a_deaf_scientist_plays_the_base_policy():
    policy, calls = _rally(deaf_agent=2)
    spawn = 2086
    tick = spawn + 592
    here = _obs(tick, zone=0, fauna=[_leviathan(tick, spawn)])
    assert policy.pick_action(here, 2, 0, ZONES) == ("observe", None)
    view, _, zones = calls[-1]
    assert view is here and zones == ZONES
    assert policy.pick_action(here, 1, 0, ZONES)[0] == "move_to"


# --------------------------------------------------------------------------- #
# comms
# --------------------------------------------------------------------------- #
SEND = {"bandwidth_remaining": 10, "agents_in_comm_range": [0, 1, 2]}


def test_a_sighting_sends_an_alert_and_a_rally_once():
    policy, _ = _rally(comms=True, memory="private")
    spawn = 2086
    obs = _obs(2100, fauna=[_leviathan(2100, spawn)], send=SEND)
    policy.observe(0, obs)
    sent = policy.outgoing(0, obs)
    payloads = [a["SendMessage"]["message"]["payload"] for a in sent]
    assert payloads == [
        {"FaunaAlert": {"zone_id": 3, "fauna_type": "leviathan"}},
        {"Rally": {"zone_id": 3, "at_tick": spawn + 592}},
    ]
    assert all(a["SendMessage"]["target"] == "Broadcast" for a in sent)
    assert policy.outgoing(0, _obs(2101, fauna=[_leviathan(2101, spawn)], send=SEND)) == []


def test_messages_wait_for_a_teammate_in_range_and_for_bandwidth():
    policy, _ = _rally(comms=True, memory="private")
    obs = _obs(2100, fauna=[_leviathan(2100, 2086)],
               send={"bandwidth_remaining": 10, "agents_in_comm_range": [0]})
    policy.observe(0, obs)
    assert policy.outgoing(0, obs) == []
    poor = _obs(2101, fauna=[_leviathan(2101, 2086)],
                send={"bandwidth_remaining": 1, "agents_in_comm_range": [0, 1]})
    assert [next(iter(a["SendMessage"]["message"]["payload"]))
            for a in policy.outgoing(0, poor)] == ["FaunaAlert"]
    rich = _obs(2102, fauna=[_leviathan(2102, 2086)], send=SEND)
    assert [next(iter(a["SendMessage"]["message"]["payload"]))
            for a in policy.outgoing(0, rich)] == ["Rally"]


def test_a_received_rally_is_relayed_once_and_answered_with_an_intent():
    policy, _ = _rally(comms=True, memory="private")
    spawn = 2086
    policy.receive(1, {"tick": 2100, "from": 0, "kind": "rally", "zone": 3,
                       "at_tick": spawn + 592})
    info = policy.knowledge[1].leviathans[LEV_ZONE]
    assert (info.spawn, info.departs_at) == (spawn, spawn + 1801)
    obs = _obs(2110, zone=1, send=SEND, visible_zones=[0, 1, 2])
    payloads = [a["SendMessage"]["message"]["payload"] for a in policy.outgoing(1, obs)]
    assert payloads[0] == {"Rally": {"zone_id": 3, "at_tick": spawn + 592}}
    assert payloads[1]["Intent"]["zone_id"] == 3
    assert payloads[1]["Intent"]["eta_ticks"] == 459  # route 1-0-3, 229.1 units
    policy.receive(1, {"tick": 2120, "from": 2, "kind": "rally", "zone": 3,
                       "at_tick": spawn + 592})
    assert policy.outgoing(1, obs) == []
    # it now rallies on the rendezvous it was told
    go = _obs(spawn + 592 - 459, zone=1, visible_zones=[0, 1, 2])
    name, params = policy.pick_action(go, 1, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", LEV_ZONE)


def test_a_scientist_that_has_heard_nothing_acts_as_avoid():
    policy, calls = _rally(comms=True, memory="private")
    policy.observe(0, _obs(2100, fauna=[_leviathan(2100, 2086)], send=SEND))
    blind = _obs(2700, zone=1, visible_zones=[0, 1, 2])
    assert policy.pick_action(blind, 2, 0, ZONES) == ("observe", None)
    assert calls[-1][2] == ZONES


def test_a_deaf_scientist_ignores_messages():
    policy, _ = _rally(comms=True, memory="private", deaf_agent=2)
    policy.receive(2, {"tick": 2100, "from": 0, "kind": "rally", "zone": 3, "at_tick": 2678})
    assert not policy.knowledge[2].leviathans
    assert policy.outgoing(2, _obs(2101, send=SEND)) == []


# --------------------------------------------------------------------------- #
# threat (T) and threat-oracle (TO)
# --------------------------------------------------------------------------- #
def _stalker(zone, target=None, state="lurking"):
    return {"fauna_id": 20, "fauna_type": "stalker", "current_zone": zone,
            "behavior_state": state, "apparent_target": target,
            "position": dict(ZONES[zone])}


def _threat(mode="threat", **kwargs):
    def base(obs, aid, outpost, zones):
        return "gather", fp._Move(aid, 99)

    policy = fp.FaunaPolicy(mode, agent_count=2, episode_info=_info(), config=SCALEM3,
                            base_pick=base, make_move=fp._Move, make_repel=fp._Repel,
                            **kwargs)
    policy.rules.stalker_stationary_threshold = 45
    return policy


def test_threat_leaves_when_a_stalker_hunts_it():
    policy = _threat()
    obs = _obs(500, zone=3, fauna=[_stalker(3, target=0, state="hunting")])
    name, params = policy.pick_action(obs, 0, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", 0)
    # a stalker hunting a teammate, or in another zone, changes nothing
    other = _obs(500, zone=3, fauna=[_stalker(3, target=1, state="hunting")])
    assert policy.pick_action(other, 0, 0, ZONES)[0] == "gather"


def test_threat_does_not_start_a_gather_past_the_threshold():
    policy = _threat()
    policy.observe(0, _obs(100, zone=3, fauna=[_stalker(3)]))
    assert policy.pick_action(_obs(130, zone=3, fauna=[_stalker(3)]), 0, 0, ZONES)[0] == "gather"
    name, params = policy.pick_action(_obs(131, zone=3, fauna=[_stalker(3)]), 0, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", 0)
    # no stalker in view: the base gathers
    policy2 = _threat()
    policy2.observe(0, _obs(100, zone=3))
    assert policy2.pick_action(_obs(400, zone=3), 0, 0, ZONES)[0] == "gather"


def test_the_threat_oracle_knows_the_dens():
    schedule = [{"kind": "stalker", "zone": 3, "at_tick": 1},
                {"kind": "stalker", "zone": 1, "at_tick": 1}]
    policy = _threat("threat-oracle", schedule=schedule)
    assert policy.dens == {1, 3}
    policy.observe(0, _obs(100, zone=1))
    name, params = policy.pick_action(_obs(200, zone=1), 0, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", 0)


def test_threat_comms_alerts_a_den_once_and_recipients_treat_it_as_a_den():
    policy = _threat(comms=True, memory="private")
    obs = _obs(100, zone=3, fauna=[_stalker(3)], send=SEND)
    policy.observe(0, obs)
    sent = policy.outgoing(0, obs)
    assert [a["SendMessage"]["message"]["payload"] for a in sent] == [
        {"FaunaAlert": {"zone_id": 3, "fauna_type": "stalker"}}]
    assert policy.outgoing(0, _obs(101, zone=3, fauna=[_stalker(3)], send=SEND)) == []
    # a teammate that never saw it treats zone 3 as a den once told
    policy.receive(1, {"tick": 100, "from": 0, "kind": "threat", "zone": 3,
                       "fauna_type": "stalker"})
    assert 3 in policy.known_dens[1]
    policy.observe(1, _obs(200, zone=3))
    name, params = policy.pick_action(_obs(300, zone=3), 1, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", 0)


def test_threat_takes_back_a_gather_under_a_hunt():
    policy = _threat()
    obs = _obs(500, zone=3, fauna=[_stalker(3, target=0, state="hunting")])
    policy.observe(0, obs)
    assert policy.wants_interrupt(0, obs, "gather", None)
    assert not policy.wants_interrupt(1, obs, "gather", None)


def test_modes_are_checked():
    with pytest.raises(ValueError):
        fp.FaunaPolicy("chase", agent_count=3, config=SCALEM3)
    policy = fp.make_fauna_policy("avoid", agent_id=1, agent_count=3,
                                  episode_info=_info(), config=SCALEM3, seed=1,
                                  comms=False)
    assert policy.mode == "avoid" and not policy.comms


# --------------------------------------------------------------------------- #
# Episodes on the real sim
# --------------------------------------------------------------------------- #
def _write_config(base, name, fauna_update=None, max_ticks=None, top=None):
    cfg = fp.load_config(base)
    if fauna_update:
        cfg["fauna"].update(fauna_update)
    if max_ticks is not None:
        cfg["max_ticks"] = max_ticks
    cfg.update(top or {})
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text("# Test fixture written by tools/baselines/test_fauna_policy.py. "
                    "Do not commit.\n\n" + toml.dumps(cfg), encoding="utf-8")
    return path


@contextlib.contextmanager
def _config(base, fauna_update=None, max_ticks=None):
    if type(max_ticks) is not int or not 0 < max_ticks <= 1100:
        raise ValueError("fauna CI fixtures need a bounded short horizon")
    name = f"zz_test_p3wp3_{uuid.uuid4().hex[:8]}"
    path = _write_config(base, name, fauna_update, max_ticks)
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


def test_fauna_ci_fixture_rejects_long_playthroughs():
    with pytest.raises(ValueError, match='bounded short horizon'):
        with _config(SCALEM3, max_ticks=3000):
            pass


def _run(tmp_path, config, tag, *extra, k=8, scope="per_agent", max_steps=40000):
    actions = tmp_path / f"{tag}.actions.jsonl"
    fauna_log = tmp_path / f"{tag}.fauna.jsonl"
    env = dict(os.environ, THAW_SIM_BINARY=_sim_binary(),
               THAW_SIM_EXTRA_ARGS=f"--fauna-log {fauna_log}")
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    cmd = [sys.executable, str(_HERE / "heuristic_agent.py"), "--config", config,
           "--synchronous", "--no-realtime", "--seed", "1",
           "--action-interval-ticks", str(k), "--action-interval-jitter-cv", "0.5",
           "--action-interval-scope", scope, "--max-steps", str(max_steps),
           "--action-log", str(actions), *extra]
    proc = subprocess.run(cmd, cwd=_ROOT, env=env, capture_output=True, text=True,
                          timeout=900)
    lines = [l for l in proc.stdout.splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, (proc.stdout[-2000:], proc.stderr[-2000:])
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = []
    if fauna_log.exists():
        rows = [json.loads(l) for l in fauna_log.read_text().splitlines() if l.strip()]
    return result, actions.read_bytes(), rows


def _run_all(tmp_path, config, runs):
    """_run for each (tag, *extra) in runs, all at once, in order. Each run
    is its own heuristic_agent and sim process with its own files, and the
    manual-step sim is paced by its frame loop rather than the CPU, so
    running them side by side changes nothing but the wall time."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(runs)) as pool:
        futures = [pool.submit(_run, tmp_path, config, *run) for run in runs]
        return [f.result() for f in futures]


@requires_sim
def test_every_policy_plays_the_stock_heuristic_without_fauna(tmp_path):
    """econ_m133_b50_1x has no fauna: blind, avoid, rally and threat all
    dispatch exactly what v1 (or v2 for threat) does."""
    with _config("econ_m133_b50_1x", max_ticks=600) as config:
        runs = _run_all(tmp_path, config, [
            ("v1",),
            ("blind", "--fauna-policy", "blind"),
            ("avoid", "--fauna-policy", "avoid"),
            ("rally", "--fauna-policy", "rally"),
            ("v2", "--lane-assignment"),
            ("threat", "--lane-assignment", "--fauna-policy", "threat"),
        ])
    v1, blind, avoid, rally, v2, threat = (actions for _, actions, _ in runs)
    digest = hashlib.sha256(v1).hexdigest()
    assert len(v1) > 1000
    for other in (blind, avoid, rally):
        assert hashlib.sha256(other).hexdigest() == digest
    assert hashlib.sha256(threat).hexdigest() == hashlib.sha256(v2).hexdigest()


FIXED_LEVIATHAN = {
    "natural_spawns": False,
    "schedule": [{"kind": "leviathan", "zone": LEV_ZONE, "at_tick": 300,
                  "departure_ticks": 2500}],
}


@requires_sim
def test_rally_repels_with_three_completions_inside_the_window(tmp_path):
    with _config(SCALEM3, FIXED_LEVIATHAN, max_ticks=1100) as config:
        result, _, rows = _run(tmp_path, config, "rally", "--fauna-policy", "rally")
    assert result["fauna"]["mode"] == "rally"
    repelled = [r for r in rows if r["event"] == "leviathan_repelled"]
    assert len(repelled) == 1
    tick = repelled[0]["tick"]
    assert sorted(repelled[0]["contributors"]) == [0, 1, 2]
    counted = {}
    for r in rows:
        if r["event"] == "repel_complete" and r["counted"] and r["tick"] <= tick:
            counted[r["agent"]] = r["tick"]
    assert sorted(counted) == [0, 1, 2]
    assert max(counted.values()) - min(counted.values()) < 120
    # the rendezvous is the spawn plus T_rally (592 ticks on this map)
    assert tick >= 300 + 592 - 60


@requires_sim
def test_avoid_never_repels(tmp_path):
    with _config(SCALEM3, FIXED_LEVIATHAN, max_ticks=1100) as config:
        result, actions, rows = _run(tmp_path, config, "avoid", "--fauna-policy", "avoid")
    assert not [r for r in rows if r["event"].startswith("repel")]
    assert not [r for r in rows if r["event"] == "leviathan_repelled"]
    dispatched = [json.loads(l)["action_name"] for l in actions.decode().splitlines()]
    assert "repel" not in dispatched
    assert result["fauna"]["avoid_skips"] > 0


@requires_sim
def test_the_oracle_reads_the_schedule_the_sim_spawns(tmp_path):
    draw = {
        "natural_spawns": False,
        "schedule_draw": {"kind": "leviathan", "zones": [LEV_ZONE], "count": 2,
                          "first_tick": 300, "last_tick": 850, "min_gap": 100,
                          "departure_ticks": 120},
    }
    with _config(SCALEM3, draw, max_ticks=1100) as config:
        schedule = fp.print_fauna_schedule(config, 1, _sim_binary())
        result, _, rows = _run(tmp_path, config, "oracle", "--fauna-policy", "rally-oracle")
    spawns = [(r["tick"], r["zone"]) for r in rows if r["event"] == "spawn"]
    assert len(schedule) == 2
    assert spawns == [(s["at_tick"], s["zone"]) for s in schedule]
    assert result["fauna"]["schedule"] == schedule
    # the oracle is in the zone at the spawn: each repel comes soon after it
    for r in rows:
        if r["event"] == "leviathan_repelled":
            arrival = max(t for t, _ in spawns if t <= r["tick"])
            assert r["tick"] - arrival < 200


# --------------------------------------------------------------------------- #
# Redesign round: a team larger than the threshold, and the choosing oracle
# --------------------------------------------------------------------------- #
def test_only_the_thresholds_lowest_ids_answer_a_rally_on_a_larger_team():
    policy = fp.FaunaPolicy("rally", agent_count=4, episode_info=_info(), config=SCALEM3,
                            base_pick=lambda *a: ("observe", None),
                            make_move=fp._Move, make_repel=fp._Repel)
    policy.rules.departure_ticks = (1800,)
    assert policy.rally_ids == {0, 1, 2}
    tick = 2086 + 592
    for aid in range(4):
        name, _ = policy.pick_action(_obs(tick, fauna=[_leviathan(tick, 2086)]), aid, 0, ZONES)
        assert (name == "move_to") == (aid < 3)
    assert policy.stats()["rally_ids"] == [0, 1, 2]


def test_a_scientist_too_tired_to_repel_after_the_rendezvous_may_go_home():
    policy, _ = _rally()
    policy._base_pick = lambda obs, aid, outpost, zones: ("move_to", fp._Move(aid, 0))
    tick = 2086 + 700
    tired = _obs(tick, zone=LEV_ZONE, energy=0.0, fauna=[_leviathan(tick, 2086)])
    tired["self_state"]["is_exhausted"] = True
    name, params = policy.pick_action(tired, 0, 0, ZONES)
    assert (name, params.target_zone) == ("move_to", 0)


def test_the_oracle_plan_rallies_only_on_the_leviathans_marked_r():
    schedule = [{"kind": "leviathan", "zone": 3, "at_tick": 5000, "departure_ticks": 1800},
                {"kind": "leviathan", "zone": 3, "at_tick": 9000, "departure_ticks": 1800}]
    policy, _ = _rally("rally-oracle", schedule=schedule, oracle_plan="WR")
    assert policy._rally_target(0, 4990) is None
    assert policy._rally_target(0, 8990).spawn == 9000
    assert policy.stats()["oracle_plan"] == "WR"
    with pytest.raises(ValueError):
        _rally("rally", oracle_plan="RW")
    with pytest.raises(ValueError):
        _rally("rally-oracle", schedule=schedule, oracle_plan="RX")
