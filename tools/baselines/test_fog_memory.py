"""Tests for tools/baselines/fog_memory.py and its wiring in heuristic_agent.py
(docs/reboot/p1_design.md section 5, work package WP3).

The unit tests need nothing. The sim tests drive heuristic_agent against the
real sim (USD 0) and skip when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import random
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import fog_memory as fm  # noqa: E402


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _econ_map():
    with open(_ROOT / "episodes" / "econ_m133_b50_1x.toml", "rb") as fh:
        cfg = tomllib.load(fh)
    zones = {
        int(z["zone_id"]): {"x": z["position"]["x"], "y": z["position"]["y"]}
        for z in cfg["map"]["zones"]
    }
    return zones, cfg["map"]["routes"]


def _res(node_id, zone, rtype, qty, *, tick_pos=None, qmax=80.0, regen=0.004,
         accessible=True, zones=None):
    pos = tick_pos or (zones or {}).get(zone, {"x": 0.0, "y": 0.0})
    return {
        "node_id": node_id, "position": dict(pos), "resource_type": rtype,
        "estimated_quantity": qty, "accessible": accessible, "zone_id": zone,
        "quantity_max": qmax, "regen_rate": regen,
    }


def _obs(tick, *, zones_seen=(), resources=(), zone=0, pos=None, energy=100.0,
         inventory=None, can_move=True, can_gather=(), lao=None, bs=None,
         can_send=None):
    aa = {"can_move": can_move, "can_gather": list(can_gather)}
    if can_send is not None:
        aa["can_send_message"] = can_send
    return {
        "tick": tick,
        "visible_zones": [{"zone_id": z} for z in zones_seen],
        "visible_resources": list(resources),
        "self_state": {
            "position": pos or {"x": 0.0, "y": 0.0}, "current_zone": zone,
            "energy": energy, "max_energy": 100.0,
            "inventory": inventory if inventory is not None
            else [{"slot_index": 0, "item_type": None, "quantity": 0}],
        },
        "available_actions": aa,
        "last_action_outcome": lao,
        "base_status": bs or {
            "thermal": {"buffer": 40, "buffer_max": 50},
            "power": {"buffer": 20, "buffer_max": 50},
            "biofilter": {"buffer": 40, "buffer_max": 50},
        },
    }


@dataclass
class Move:
    agent_id: int
    target_zone: int

    def model_dump(self):
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


def _critical(bs, agent_id):
    # Lane assignment for two scientists: 1 serves power, 0 the other two.
    return "power" if agent_id % 2 == 1 else "thermal"


def _controller(mode, zones=None, routes=None, agents=2):
    if zones is None:
        zones, routes = _econ_map()
    return fm.FogController(
        mode, agents, zones, 0, fm.RouteGraph(zones, routes), _critical,
        movement_speed=0.5, make_move=lambda a, z: Move(a, z),
    )


# --------------------------------------------------------------------------- #
# Memory update and prediction
# --------------------------------------------------------------------------- #
def test_memory_records_nodes_and_zones_and_predicts_regrowth():
    mem = fm.SightingMemory()
    mem.observe(_obs(100, zones_seen=(0, 3), resources=[
        _res(7, 3, "CryoCrystal", 20.0, qmax=80.0, regen=0.004),
    ]))
    assert mem.zones_seen == {0, 3}
    rec = mem.nodes[(3, "CryoCrystal")]
    assert rec.node_id == 7 and rec.tick == 100 and rec.source == "seen"
    assert rec.predicted(100) == pytest.approx(20.0)
    assert rec.predicted(600) == pytest.approx(22.0)
    # Capped at quantity_max.
    assert rec.predicted(100 + 100_000) == pytest.approx(80.0)
    # Never predicts backwards in time.
    assert rec.predicted(50) == pytest.approx(20.0)


def test_memory_keeps_the_newest_observation():
    mem = fm.SightingMemory()
    mem.observe(_obs(200, resources=[_res(7, 3, "CryoCrystal", 5.0)]))
    mem.observe(_obs(150, resources=[_res(7, 3, "CryoCrystal", 50.0)]))
    assert mem.nodes[(3, "CryoCrystal")].quantity == 5.0
    assert mem.first_seen[(3, "CryoCrystal")] == 200


def test_known_resources_excludes_visible_ids_and_uses_predictions():
    mem = fm.SightingMemory()
    mem.observe(_obs(0, resources=[
        _res(7, 3, "CryoCrystal", 10.0, regen=0.01),
        _res(9, 1, "GeothermalOre", 30.0, regen=0.0),
    ]))
    known = mem.known_resources(1000, exclude_node_ids={9})
    assert [r["node_id"] for r in known] == [7]
    assert known[0]["estimated_quantity"] == pytest.approx(20.0)
    assert known[0]["zone_id"] == 3


def test_sighting_overwrites_only_when_newer_and_keeps_published_rates():
    zones, _ = _econ_map()
    mem = fm.SightingMemory(zones)
    mem.observe(_obs(100, resources=[_res(7, 3, "CryoCrystal", 40.0, zones=zones)]))
    assert not mem.tell(zone=3, resource_type="CryoCrystal", quantity=1.0,
                        tick=100, sender=1)
    assert mem.tell(zone=3, resource_type="CryoCrystal", quantity=12.0,
                    tick=300, sender=1)
    rec = mem.nodes[(3, "CryoCrystal")]
    assert rec.quantity == 12.0 and rec.tick == 300
    assert rec.source == ("told", 1, 300)
    assert rec.node_id == 7 and rec.quantity_max == 80.0 and rec.regen_rate == 0.004
    # A node known only from a message: no rate, accessible, at the zone center.
    assert mem.tell(zone=4, resource_type="CryoCrystal", quantity=60.0,
                    tick=400, sender=1)
    told = mem.nodes[(4, "CryoCrystal")]
    assert told.accessible and told.node_id is None
    assert told.predicted(5000) == 60.0
    assert told.position == zones[4]


# --------------------------------------------------------------------------- #
# Frontier choice on the econ_m133_b50_1x graph
# --------------------------------------------------------------------------- #
def test_route_graph_path_distances_on_the_tight_economy():
    zones, routes = _econ_map()
    g = fm.RouteGraph(zones, routes)
    assert g.path_dist(0, 2) == pytest.approx(80.0)
    assert g.path_dist(0, 4) == pytest.approx(94.868 + 90.0, abs=1e-3)
    # 1 to 3 goes through the outpost.
    assert g.path_dist(1, 3) == pytest.approx(g.path_dist(1, 0) + g.path_dist(0, 3))
    assert g.path_dist(6, 6) == 0.0


def test_frontier_is_unseen_zones_without_the_outpost():
    zones, _ = _econ_map()
    assert sorted(fm.frontier_zones(zones, {0, 2}, 0)) == [1, 3, 4, 5, 6]
    assert fm.frontier_zones(zones, set(zones), 0) == []


def test_frontier_choice_is_nearest_by_path():
    zones, routes = _econ_map()
    g = fm.RouteGraph(zones, routes)
    every = [1, 2, 3, 4, 5, 6]
    assert fm.choose_frontier(every, 0, 0, g) == 2
    assert fm.choose_frontier(every, 0, 1, g) == 2
    assert fm.choose_frontier([1, 3, 4, 5, 6], 0, 0, g) == 5
    assert fm.choose_frontier([4, 5, 6], 3, 1, g) == 4
    assert fm.choose_frontier([3, 4, 6], 2, 0, g) == 3
    assert fm.choose_frontier([], 0, 0, g) is None


def test_frontier_ties_split_even_low_and_odd_high():
    # A hub with four zones at equal path distance.
    zones = {0: {"x": 0, "y": 0}, 1: {"x": 50, "y": 0}, 2: {"x": 0, "y": 50},
             3: {"x": -50, "y": 0}, 4: {"x": 0, "y": -50}}
    routes = [{"zone_a": 0, "zone_b": z} for z in (1, 2, 3, 4)]
    g = fm.RouteGraph(zones, routes)
    assert fm.choose_frontier([1, 2, 3, 4], 0, 0, g) == 1
    assert fm.choose_frontier([1, 2, 3, 4], 0, 1, g) == 4
    assert fm.choose_frontier([1, 2, 3, 4], 0, 2, g) == 1
    assert fm.choose_frontier([1, 2, 3, 4], 0, 3, g) == 4


# --------------------------------------------------------------------------- #
# The exploration wrapper
# --------------------------------------------------------------------------- #
def _stock_step7(obs, agent_id, outpost, zones):
    # Stands in for pick_action's step 7: scientist k to a fixed zone.
    return "move_to", Move(agent_id, 4)


def test_pick_explores_when_nothing_of_the_critical_type_is_known():
    fc = _controller("private")
    obs = _obs(10, zones_seen=(0,))
    name, params = fc.pick(obs, 0, 0, fc.zones_by_id, _stock_step7)
    assert name == "move_to" and params.target_zone == 2
    assert fc.decisions[0].explore and fc.counts["explore"] == 1


def test_pick_leaves_the_stock_choice_when_the_critical_node_is_known():
    fc = _controller("private")
    zones = fc.zones_by_id
    fc.memory(0).observe(_obs(5, zones_seen=(0, 1), resources=[
        _res(3, 1, "GeothermalOre", 40.0, zones=zones),
    ]))

    def stock(obs, aid, outpost, zmap):
        # The remembered node is injected into visible_resources.
        assert any(r["zone_id"] == 1 for r in obs["visible_resources"])
        return "move_to", Move(aid, 1)

    name, params = fc.pick(_obs(10, zones_seen=(0,)), 0, 0, zones, stock)
    assert params.target_zone == 1
    assert not fc.decisions[0].explore
    assert fc.decisions[0].target_type == "GeothermalOre"
    assert fc.counts["memory_moves"] == 1


def test_pick_is_the_stock_policy_under_full_vision():
    fc = _controller("private")
    zones = fc.zones_by_id
    every = tuple(zones)
    resources = [
        _res(1, 1, "GeothermalOre", 40.0, zones=zones),
        _res(2, 3, "CryoCrystal", 40.0, zones=zones),
    ]
    calls = []

    def stock(obs, aid, outpost, zmap):
        calls.append(obs)
        return "observe", None

    obs = _obs(10, zones_seen=every, resources=resources)
    assert fc.pick(obs, 0, 0, zones, stock) == ("observe", None)
    assert calls[0]["visible_resources"] == resources
    assert fc.counts["explore"] == 0


def test_shared_memory_is_one_memory_and_splits_the_frontier():
    fc = _controller("shared")
    assert fc.memory(0) is fc.memory(1)
    a = fc.pick(_obs(10, zones_seen=(0,)), 0, 0, fc.zones_by_id, _stock_step7)
    b = fc.pick(_obs(10, zones_seen=(0,)), 1, 0, fc.zones_by_id, _stock_step7)
    assert a[1].target_zone == 2
    # Scientist 0 holds zone 2 in the free claim table, so 1 goes elsewhere.
    assert b[1].target_zone == 5


# --------------------------------------------------------------------------- #
# Claims, messages and the channel
# --------------------------------------------------------------------------- #
def test_claim_expires_after_eta_plus_slack():
    book = fm.ClaimBook()
    book.record(3, "CryoCrystal", sender=1, tick=100, eta_ticks=200)
    expiry = 100 + 200 + fm.CLAIM_EXPIRY_SLACK_TICKS
    assert book.target_claimed(3, "CryoCrystal", expiry, by_other_than=0)
    assert not book.target_claimed(3, "CryoCrystal", expiry + 1, by_other_than=0)
    # A scientist's own claim never blocks it.
    assert not book.target_claimed(3, "CryoCrystal", 150, by_other_than=1)
    assert book.zone_claimed(3, 150, by_other_than=0)
    book.expire(expiry + 1)
    assert book.claims == {}


def test_message_encoding_round_trips_through_decode():
    zones, _ = _econ_map()
    action = fm.send_message_action(
        0, 50, fm.encode_sighting(zones[4], "CryoCrystal", 33.0))
    msg = action["SendMessage"]["message"]
    assert action["SendMessage"]["target"] == "Broadcast"
    kind, body = fm.decode_message(msg, zones)
    assert kind == "sighting" and body["zone"] == 4 and body["quantity"] == 33.0
    claim = fm.send_message_action(1, 60, fm.encode_intent(5, None, 180), target=0)
    assert claim["SendMessage"]["target"] == {"Agent": 0}
    kind, body = fm.decode_message(claim["SendMessage"]["message"], zones)
    assert kind == "claim" and body == {
        "sender": 1, "tick": 60, "zone": 5, "resource_type": None, "eta_ticks": 180,
    }
    assert fm.decode_message({"sender": 1, "tick": 1,
                              "payload": {"RoleDeclaration": {"role": "x"}}}, zones) is None


def test_channel_receives_sightings_and_claims_from_observations():
    fc = _controller("channel")
    zones = fc.zones_by_id
    sighting = fm.send_message_action(
        1, 40, fm.encode_sighting(zones[4], "CryoCrystal", 70.0))["SendMessage"]["message"]
    claim = fm.send_message_action(
        1, 40, fm.encode_intent(2, "GeothermalOre", 100))["SendMessage"]["message"]
    obs = _obs(41, zones_seen=(0,))
    obs["messages"] = [sighting, claim]
    fc.ingest(0, obs)
    rec = fc.memory(0).nodes[(4, "CryoCrystal")]
    assert rec.source == ("told", 1, 40) and rec.quantity == 70.0
    assert fc.claims[0].target_claimed(2, "GeothermalOre", 41, by_other_than=0)
    assert fc.channel.received == {"sighting": 1, "claim": 1}
    # Scientist 1's own memory is untouched.
    assert (4, "CryoCrystal") not in fc.memory(1).nodes


class _ListenerBridge:
    def __init__(self, history):
        self.history = history
        self.listeners = []

    def add_observation_listener(self, fn):
        self.listeners.append(fn)

    def recent_observations(self, aid):
        return list(self.history.get(aid, ()))

    def emit(self, aid, tick):
        obs = {"tick": tick}
        self.history.setdefault(aid, []).append(obs)
        for fn in self.listeners:
            fn(aid, obs)


def test_feed_uses_the_listener_and_backfills_from_history_once():
    bridge = _ListenerBridge({0: [{"tick": 0}, {"tick": 1}], 1: [{"tick": 0}]})
    feed = fm.ObservationFeed(bridge, 2)
    assert feed.uses_listener and len(bridge.listeners) == 1
    bridge.emit(0, 2)
    bridge.emit(1, 1)
    got = [(aid, o["tick"]) for aid, o in feed.pull()]
    assert got == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)]
    # Later pulls read the listener only; history is not re-read.
    bridge.history[0].append({"tick": 99})
    bridge.emit(0, 3)
    assert [(aid, o["tick"]) for aid, o in feed.pull()] == [(0, 3)]
    assert feed.history_gaps == 0
    bridge.emit(0, 6)
    feed.pull()
    assert feed.history_gaps == 1


def test_feed_falls_back_to_history_without_a_listener():
    class Old:
        def __init__(self):
            self.h = {0: [{"tick": 0}, {"tick": 1}]}

        def recent_observations(self, aid):
            return list(self.h.get(aid, ()))

    old = Old()
    feed = fm.ObservationFeed(old, 1)
    assert not feed.uses_listener
    assert [o["tick"] for _, o in feed.pull()] == [0, 1]
    old.h[0].append({"tick": 2})
    assert [o["tick"] for _, o in feed.pull()] == [2]


def test_channel_log_rows_carry_inbox_keys_and_receipts_for_the_readouts():
    fc = _controller("channel")
    zones = fc.zones_by_id
    s1 = fm.send_message_action(
        1, 40, fm.encode_sighting(zones[4], "CryoCrystal", 70.0))["SendMessage"]["message"]
    s2 = fm.send_message_action(
        1, 40, fm.encode_intent(3, "CryoCrystal", 90))["SendMessage"]["message"]
    obs = _obs(41)
    obs["messages"] = [s1, s2]
    obs["message_receipts"] = [
        {"tick": 40, "target": "Broadcast", "kind": "Intent", "cost": 1,
         "status": "delivered", "delivered_to": [1]},
        {"tick": 40, "target": "Broadcast", "kind": "ResourceSighting", "cost": 2,
         "status": "no_bandwidth", "delivered_to": []},
    ]
    fc.ingest(0, obs)
    inbox, sent = fc.drain_log_events()
    assert inbox["action_name"] == "read_inbox" and inbox["tick"] == 41
    assert inbox["agent_id"] == 0
    assert inbox["inbox_rendered"] == [
        {"from": 1, "tick": 40, "seq": 0, "kind": "sighting", "zone": 4,
         "resource_type": "CryoCrystal"},
        {"from": 1, "tick": 40, "seq": 1, "kind": "claim", "zone": 3,
         "resource_type": "CryoCrystal"},
    ]
    assert sent["action_name"] == "send_message" and sent["tick"] == 40
    assert [r["status"] for r in sent["message_receipts"]] == ["delivered", "no_bandwidth"]
    assert fc.drain_log_events() == []


def test_gather_fields_name_the_node_type_and_zone():
    fc = _controller("private")
    zones = fc.zones_by_id
    obs = _obs(5, can_gather=[{"node_id": 11, "resource_type": "CryoCrystal",
                               "position": dict(zones[3])}])
    assert fc.gather_fields(obs, 11) == {"resource_type": "CryoCrystal", "zone_id": 3}
    assert fc.gather_fields(obs, 99) == {"resource_type": None, "zone_id": None}


def test_channel_sends_claim_then_sightings_within_budget():
    fc = _controller("channel")
    zones = fc.zones_by_id
    fc.memory(0).observe(_obs(5, resources=[
        _res(11, 3, "CryoCrystal", 50.0, zones=zones),
        _res(12, 1, "GeothermalOre", 40.0, zones=zones),
        _res(13, 5, "CryoCrystal", 50.0, zones=zones, accessible=False),
    ]))
    fc.decisions[0] = fm._Decision(explore=True, target_zone=2, target_type=None)
    obs = _obs(20, can_send={"bandwidth_remaining": 5, "agents_in_comm_range": [1]})
    out = fc.outgoing(0, obs, "move_to", Move(0, 2))
    kinds = [fm.payload_kind(a["SendMessage"]["message"]["payload"]) for a in out]
    # Claim (1) + two sightings (2 each) = 5. The inaccessible node is not
    # reported; the teammate's power lane (CryoCrystal) goes first.
    assert kinds == ["Intent", "ResourceSighting", "ResourceSighting"]
    intent = out[0]["SendMessage"]["message"]["payload"]["Intent"]
    assert intent == {"zone_id": 2, "resource_type": None, "eta_ticks": 160}
    first = out[1]["SendMessage"]["message"]["payload"]["ResourceSighting"]
    assert first["resource_type"] == "CryoCrystal"
    # Nothing new to say on the next turn.
    obs2 = _obs(30, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": [1]})
    assert fc.outgoing(0, obs2, "gather", object()) == []


def test_channel_holds_messages_when_no_teammate_is_in_range():
    fc = _controller("channel")
    zones = fc.zones_by_id
    fc.memory(0).observe(_obs(5, resources=[_res(11, 3, "CryoCrystal", 50.0, zones=zones)]))
    fc.decisions[0] = fm._Decision(target_zone=3, target_type="CryoCrystal")
    alone = _obs(20, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": []})
    assert fc.outgoing(0, alone, "move_to", Move(0, 3)) == []
    assert fc.channel.blocked_no_teammate == 1
    # Queued, not dropped: the claim and the sighting go on the next turn in range.
    fc.decisions[0] = fm._Decision()
    near = _obs(40, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": [1]})
    out = fc.outgoing(0, near, "observe", None)
    assert [fm.payload_kind(a["SendMessage"]["message"]["payload"]) for a in out] == [
        "Intent", "ResourceSighting"]


def test_undelivered_sighting_is_reported_again():
    fc = _controller("channel")
    zones = fc.zones_by_id
    fc.memory(0).observe(_obs(5, resources=[_res(11, 3, "CryoCrystal", 50.0, zones=zones)]))
    obs = _obs(20, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": [1]})
    assert len(fc.outgoing(0, obs, "observe", None)) == 1
    receipt_obs = _obs(21)
    receipt_obs["message_receipts"] = [{
        "tick": 20, "target": "Broadcast", "kind": "ResourceSighting", "cost": 2,
        "status": "delivered", "delivered_to": [],
    }]
    fc.ingest(0, receipt_obs)
    assert fc.channel.receipts == {"delivered": 1}
    again = _obs(22, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": [1]})
    assert len(fc.outgoing(0, again, "observe", None)) == 1


def test_channel_skips_a_claimed_target_while_an_alternative_exists():
    fc = _controller("channel")
    zones = fc.zones_by_id
    fc.claims[1].record(3, "CryoCrystal", sender=0, tick=0, eta_ticks=500)
    injected = [
        _res(11, 3, "CryoCrystal", 50.0, zones=zones),
        _res(12, 4, "CryoCrystal", 50.0, zones=zones),
    ]
    kept = fc._drop_claimed_targets(injected, 1, 10)
    assert [r["zone_id"] for r in kept] == [4]
    # No alternative with at least 5 units: the claimed target stays.
    injected[1]["estimated_quantity"] = 4.0
    kept = fc._drop_claimed_targets(injected, 1, 10)
    assert [r["zone_id"] for r in kept] == [3, 4]


def test_mistaken_move_withdraws_the_claim():
    fc = _controller("channel")
    fc.decisions[0] = fm._Decision(target_zone=3, target_type="CryoCrystal")
    obs = _obs(20, can_send={"bandwidth_remaining": 10, "agents_in_comm_range": [1]})
    assert fc.outgoing(0, obs, "move_to", Move(0, 6), mistaken=True) == []


# --------------------------------------------------------------------------- #
# The seeded-mistake teammate
# --------------------------------------------------------------------------- #
def _drive(injector, turns=400):
    out = []
    for turn in range(turns):
        out.append(injector.apply(1, "move_to", Move(1, 3), 0, range(7),
                                  lambda a, z: Move(a, z)))
    return out


def test_mistake_draws_repeat_for_a_seed_and_differ_across_seeds():
    a = fm.MistakeInjector(1, 0.1, 7)
    b = fm.MistakeInjector(1, 0.1, 7)
    c = fm.MistakeInjector(1, 0.1, 8)
    _drive(a), _drive(b), _drive(c)
    assert a.draws == b.draws and a.draws
    assert a.draws != c.draws
    assert 10 <= a.mistakes <= 80
    for _, zone in a.draws:
        assert zone not in (0, 3)


def test_mistakes_touch_only_the_named_scientist_and_none_at_rate_zero():
    zero = fm.MistakeInjector(1, 0.0, 7)
    assert all(not m for _, _, m in _drive(zero))
    assert zero.mistakes == 0 and zero.turns == 0
    inj = fm.MistakeInjector(1, 1.0, 7)
    name, params, mistaken = inj.apply(0, "gather", "p", 0, range(7), Move)
    assert (name, params, mistaken) == ("gather", "p", False)
    name, params, mistaken = inj.apply(1, "gather", "p", 2, range(7), Move)
    assert mistaken and name == "move_to" and params.target_zone not in (2,)
    with pytest.raises(ValueError):
        fm.MistakeInjector(1, 1.5, 0)


def test_turn_schedule_is_the_first_pass_draw_sequence():
    # The default schedule must reproduce the first phase A pass: one draw per
    # turn, then one for the zone, from random.Random(f"mistake:{seed}").
    inj = fm.MistakeInjector(1, 0.1, 11)
    assert inj.schedule == "turn"
    got = _drive(inj)
    rng = random.Random("mistake:11")
    for name, params, mistaken in got:
        if rng.random() >= 0.1:
            assert not mistaken and name == "move_to" and params.target_zone == 3
            continue
        options = [1, 2, 4, 5, 6]
        assert mistaken and params.target_zone == options[rng.randrange(len(options))]


def _drive_ticks(injector, gap, horizon=18000, phase=0):
    out = []
    for tick in range(phase + 1, horizon, gap):
        name, params, mistaken = injector.apply(
            1, "move_to", Move(1, 3), 0, range(7), lambda a, z: Move(a, z), tick=tick,
        )
        if mistaken:
            out.append((tick, params.target_zone))
    return out


def test_tick_schedule_fixes_mistake_times_whatever_the_turns():
    # Two teams with different decision rhythms face the same mistake times:
    # each mistake is taken at the first turn at or after its time.
    a = fm.MistakeInjector(1, 0.1, 7, schedule="tick", turn_ticks=64)
    b = fm.MistakeInjector(1, 0.1, 7, schedule="tick", turn_ticks=64)
    _drive_ticks(a, 17), _drive_ticks(b, 23, phase=5)
    assert a.dropped == 0 and b.dropped == 0
    assert [t for t, _ in a.taken] == [t for t, _ in b.taken]
    assert all(0 <= turn - t < 17 for t, turn in a.taken)
    assert all(0 <= turn - t < 23 for t, turn in b.taken)
    # The zone draw belongs to the mistake time, not to the turn.
    assert [z for _, z in a.draws] == [z for _, z in b.draws]
    c = fm.MistakeInjector(1, 0.1, 8, schedule="tick", turn_ticks=64)
    _drive_ticks(c, 17)
    assert [t for t, _ in c.taken] != [t for t, _ in a.taken]


def test_tick_schedule_rate_is_per_nominal_turn():
    inj = fm.MistakeInjector(1, 0.1, 3, schedule="tick", turn_ticks=64)
    _drive_ticks(inj, 64, horizon=64 * 20000)
    assert inj.mistake_times == inj.mistakes + inj.dropped
    assert 0.09 <= inj.mistakes / inj.turns <= 0.11
    # Its stream is not the turn schedule's.
    turn = fm.MistakeInjector(1, 0.1, 3)
    _drive(turn, 2000)
    assert turn.draws[:20] != inj.draws[:20]


def test_tick_schedule_arguments_are_checked():
    with pytest.raises(ValueError):
        fm.MistakeInjector(1, 0.1, 0, schedule="tick")
    with pytest.raises(ValueError):
        fm.MistakeInjector(1, 0.1, 0, schedule="daily")
    inj = fm.MistakeInjector(1, 0.1, 0, schedule="tick", turn_ticks=64)
    with pytest.raises(ValueError):
        inj.apply(1, "noop", None, 0, range(7), Move)
    zero = fm.MistakeInjector(1, 0.0, 0, schedule="tick", turn_ticks=64)
    assert _drive_ticks(zero, 10) == [] and zero.turns == 0
    assert inj.stats()["schedule"] == "tick"
    assert "schedule" not in fm.MistakeInjector(1, 0.1, 0).stats()


# --------------------------------------------------------------------------- #
# Sim-backed: heuristic_agent with the flags
# --------------------------------------------------------------------------- #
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

# The action log of heuristic_agent on latstress_1x before --fog-memory
# existed (reboot/manifesto at fab111e4, release sim): 400 dispatches, seed 2,
# lane assignment, global K = 4 with jitter 0.5.
GOLDEN_LATSTRESS_SHA256 = "1182082049f6976c30866f477f3834bf17a1b84e3ee0bfad62323ebc62f09626"


def _run_heuristic(tmp_path, config, seed, max_steps, **kwargs):
    import heuristic_agent

    log = tmp_path / f"{config}_{seed}.jsonl"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        heuristic_agent.run(
            config, 60, max_steps, realtime=False, seed=seed, synchronous=True,
            action_log=str(log), **kwargs,
        )
    result = None
    for line in out.getvalue().splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    rows = [json.loads(x) for x in log.read_text().splitlines() if x]
    return log, rows, result


@requires_sim
def test_fog_memory_off_reproduces_the_existing_trace(tmp_path):
    log, _, result = _run_heuristic(
        tmp_path, "latstress_1x", 2, 400, lane_assignment=True,
        action_interval_ticks=4, action_interval_jitter_cv=0.5,
        fog_memory="off",
    )
    assert hashlib.sha256(log.read_bytes()).hexdigest() == GOLDEN_LATSTRESS_SHA256
    assert "fog" not in result and "mistake" not in result
    assert "fog_memory" not in result["variant"]


@requires_sim
def test_heuristic_mem_under_full_vision_never_explores(tmp_path):
    # fog_open_1x is econ_m133_b50_1x with a messaging budget the world never
    # reads; use the base when the fog configs are not in this checkout.
    config = "fog_open_1x" if (_ROOT / "episodes" / "fog_open_1x.toml").exists() \
        else "econ_m133_b50_1x"
    _, rows, result = _run_heuristic(
        tmp_path, config, 1, 200, lane_assignment=True,
        action_interval_ticks=16, action_interval_jitter_cv=0.5,
        fog_memory="private",
    )
    dispatches = [r for r in rows if "action_name" in r]
    assert dispatches and all(not r["fog"]["explore"] for r in dispatches)
    assert result["fog"]["explore"] == 0 and result["fog"]["memory_moves"] == 0
    assert result["variant"]["fog_memory"] == "private"


@requires_sim
def test_heuristic_mem_under_fog_explores_and_remembers(tmp_path):
    config = "fog_r60_1x"
    if not (_ROOT / "episodes" / f"{config}.toml").exists():
        pytest.skip("fog_r60_1x is generated by WP2 (tools/levels/fog_configs.py)")
    _, rows, result = _run_heuristic(
        tmp_path, config, 1, 150, lane_assignment=True,
        action_interval_ticks=16, action_interval_jitter_cv=0.5,
        fog_memory="private",
    )
    assert result["fog"]["explore"] > 0
    assert any(r.get("fog", {}).get("explore") for r in rows)
    assert result["fog"]["history_gaps"] == 0


@requires_sim
def test_heuristic_comms_sends_and_reads_over_the_side_channel(tmp_path):
    # The channel works the same under full vision, so the base condition
    # stands in until WP2's fog configs are in the checkout.
    config = "fog_r60_1x" if (_ROOT / "episodes" / "fog_r60_1x.toml").exists() \
        else "econ_m133_b50_1x"
    _, rows, result = _run_heuristic(
        tmp_path, config, 1, 200, lane_assignment=True,
        action_interval_ticks=16, action_interval_jitter_cv=0.5,
        fog_memory="channel",
    )
    messages = result["fog"]["messages"]
    # Every send gets a receipt (the WP1 side channel).
    assert sum(messages["receipts"].values()) == sum(messages["sent"].values())
    assert messages["sent"].get("claim", 0) > 0
    assert messages["sent"].get("sighting", 0) > 0
    assert messages["receipts"].get("delivered", 0) > 0
    assert sum(messages["received"].values()) > 0
    assert any(r.get("fog", {}).get("messages") for r in rows)
    receipts = [
        rec for r in rows if r.get("action_name") == "send_message"
        for rec in r["message_receipts"]
    ]
    assert receipts
    assert all(o["status"] in {"delivered", "out_of_range", "no_bandwidth",
                               "too_long", "invalid_target"} for o in receipts)
    assert any(r.get("inbox_rendered") for r in rows)


@requires_sim
def test_mistake_teammate_is_reproducible_in_a_run(tmp_path):
    config = "econ_m133_b50_1x"
    runs = []
    for i in range(2):
        sub = tmp_path / str(i)
        sub.mkdir()
        _, rows, result = _run_heuristic(
            sub, config, 3, 300, lane_assignment=True,
            action_interval_ticks=16, action_interval_jitter_cv=0.5,
            fog_memory="private", mistake_agent=1, mistake_rate=0.5,
        )
        runs.append(([r.get("mistake") for r in rows if "action_name" in r], result))
    assert runs[0][0] == runs[1][0]
    assert any(runs[0][0])
    assert runs[0][1]["mistake"] == runs[1][1]["mistake"]
    assert runs[0][1]["mistake"]["mistakes"] > 0


@requires_sim
def test_tick_mistake_schedule_in_a_run(tmp_path):
    # mem and comms at one seed take different turns, and under the tick
    # schedule which of scientist 1's turns are mistakes depends only on the
    # seed and the turn ticks: replaying the logged turn ticks through a fresh
    # injector gives the same mistake turns.
    config = "econ_m133_b50_1x"
    for memory in ("private", "channel"):
        sub = tmp_path / memory
        sub.mkdir()
        _, rows, result = _run_heuristic(
            sub, config, 3, 300, lane_assignment=True,
            action_interval_ticks=16, action_interval_jitter_cv=0.5,
            fog_memory=memory, mistake_agent=1, mistake_rate=0.5,
            mistake_schedule="tick", mistake_turn_ticks=16,
        )
        stats = result["mistake"]
        assert stats["schedule"] == "tick" and stats["turn_ticks"] == 16
        assert stats["mistakes"] > 0
        # Decision rows carry a step; message rows (send_message, read_inbox)
        # do not.
        turns = [r for r in rows if r.get("step") is not None and r.get("agent_id") == 1]
        replay = fm.MistakeInjector(1, 0.5, 3, schedule="tick", turn_ticks=16)
        flags = [
            replay.apply(1, "noop", None, -1, range(7), Move, tick=r["tick"])[2]
            for r in turns
        ]
        assert flags == [bool(r.get("mistake")) for r in turns]
