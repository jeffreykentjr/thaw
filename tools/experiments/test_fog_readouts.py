"""Tests for tools/experiments/fog_readouts.py (P1, WP5).

Every readout is checked against the hand-built fixture in
tools/experiments/fixtures/fog/: a five-zone map (outpost 0 at the origin,
zone 1 east with a CryoCrystal node, zone 2 west with GeothermalOre and
XenofloraSample, zone 3 north and empty, zone 4 far east with a thaw-gated
node), two scientists whose positions are scripted tick by tick in
episode_tracks.json, and the LLM trace trace_r60.jsonl. The expected values
below are worked out by hand from those files; the comments say how.
"""

from __future__ import annotations

import json
import shutil
import struct
from pathlib import Path

import msgpack
import pytest

from tools.experiments import behavioral_readouts as br
from tools.experiments import fog_readouts as fr

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "fog"


def _config(name):
    return fr.load_config(FIXTURES / f"{name}.toml")


def _fmap(name="fog_tiny_r60"):
    return fr.fog_map(_config(name))


def _records():
    """Expand episode_tracks.json into per-tick metrics records, with
    bandwidth_used from the sim's rule: refill on ticks divisible by
    refill_every_ticks (capped at max), then debit that tick's charges."""
    spec = json.loads((FIXTURES / "episode_tracks.json").read_text())
    cap, per, every = 10, 1, 10
    remaining = {aid: cap for aid in spec["agents"]}
    records = []
    for tick in range(spec["end_tick"] + 1):
        per_agent = []
        for aid, agent in sorted(spec["agents"].items()):
            seg = next(s for s in agent["segments"] if s[0] <= tick <= s[1])
            t0, t1, x0, y0, x1, y1, action = seg
            f = 0.0 if t1 == t0 else (tick - t0) / (t1 - t0)
            if tick % every == 0:
                remaining[aid] = min(cap, remaining[aid] + per)
            remaining[aid] -= agent["charges"].get(str(tick), 0)
            per_agent.append({
                "agent_id": int(aid),
                "action_type": action,
                "position_x": x0 + f * (x1 - x0),
                "position_y": y0 + f * (y1 - y0),
                "messages_sent": agent["sent"].get(str(tick), 0),
                "messages_received": agent["received"].get(str(tick), 0),
                "bandwidth_used": cap - remaining[aid],
            })
        records.append({"tick": tick, "per_agent": per_agent})
    return records


def _trace_rows():
    return [
        json.loads(line)
        for line in (FIXTURES / "trace_r60.jsonl").read_text().splitlines()
        if line.strip()
    ]


def _events():
    return fr.events_from_rows(_trace_rows(), source="trace")


def _readout(name="fog_tiny_r60"):
    return fr.episode_fog_readout(_fmap(name), _records(), _events())


def _write_bin(path: Path, records):
    """Write records in the sim's metrics log format: length-prefixed
    MessagePack arrays in TickMetrics and AgentMetrics field order."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as fh:
        for rec in records:
            agents = [
                [a["agent_id"], a["action_type"], 0, a["position_x"],
                 a["position_y"], 100.0, 0.0, "clean", a["messages_sent"],
                 a["messages_received"], a["bandwidth_used"]]
                for a in rec["per_agent"]
            ]
            payload = msgpack.packb(
                [rec["tick"], 0.0, 0, 100.0, 0.0, agents, 0.0, 0, 0, 0, 0, 0, []]
            )
            fh.write(struct.pack("<I", len(payload)) + payload)


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
def test_fog_map_extent_and_fog_flag():
    fmap = _fmap()
    # Zones 2 (-100, 0) and 4 (200, 0) are the farthest pair.
    assert fmap["extent"] == pytest.approx(300.0)
    assert fr.is_fogged(fmap)
    assert not fr.is_fogged(_fmap("fog_tiny_open"))
    assert fmap["bandwidth"] == {"max": 10, "refill_per_tick": 1, "refill_every_ticks": 10}
    assert [n["type"] for n in fmap["nodes"]] == [
        "CryoCrystal", "GeothermalOre", "XenofloraSample", "CryoCrystal",
    ]
    assert [n["accessible"] for n in fmap["nodes"]] == [True, True, True, False]


def test_tight_economy_members_are_classified():
    # The P1 condition family: R 60, 100 and 140 are fogged on the Tight
    # economy map, whose farthest zone pair is about 301 apart; R 10000 is not.
    base = fr.load_config("econ_m133_b50_1x")
    assert base is not None
    assert not fr.is_fogged(fr.fog_map(base))
    for r in (60, 100, 140):
        assert fr.is_fogged(fr.fog_map(base, r))
    assert fr.fog_map(base)["extent"] == pytest.approx(301.496, abs=1e-3)


# --------------------------------------------------------------------------- #
# Map coverage
# --------------------------------------------------------------------------- #
def test_coverage_fogged_known_answer():
    cov = fr.map_coverage(_fmap(), fr.agent_tracks(_records()), ticks=(100, 300, 400))
    # Agent 0 walks east at 1 unit a tick from tick 11 (x = t - 10) and sees
    # zone 1 at x = 40, tick 50; agent 1 (x = t - 20) sees it at tick 60.
    # Zone 3 (agent 0 walking north, y = t - 300) and zone 2 (agent 1 walking
    # west, x = -(t - 300)) come into view at tick 340. Zone 4 never does.
    assert cov["zone_first_seen"] == {"0": 0, "1": 50, "2": 340, "3": 340, "4": None}
    assert cov["team"] == {"100": 0.4, "300": 0.4, "400": 0.8, "end": 0.8}
    assert cov["per_agent"]["0"]["end"] == pytest.approx(0.6)
    assert cov["per_agent"]["1"]["end"] == pytest.approx(0.6)
    assert cov["per_agent"]["0"]["100"] == pytest.approx(0.4)
    assert cov["full_coverage_tick"] is None
    # Node-bearing zones are 1, 2 and 4; 4 is never seen.
    assert cov["discovery_tick"] is None
    # Accessible nodes are in zones 1 and 2.
    assert cov["discovery_tick_accessible"] == 340
    assert fr.coverage_at(cov, 49) == pytest.approx(0.2)
    assert fr.coverage_at(cov, 50) == pytest.approx(0.4)


def test_coverage_full_vision_is_one_from_tick_zero():
    cov = fr.map_coverage(_fmap("fog_tiny_open"), fr.agent_tracks(_records()))
    assert fr.coverage_at(cov, 0) == 1.0
    assert cov["full_coverage_tick"] == 0
    assert cov["discovery_tick"] == 0
    assert cov["team"] == {"1000": 1.0, "2000": 1.0, "4000": 1.0, "end": 1.0}
    for agent in ("0", "1"):
        assert set(cov["per_agent"][agent].values()) == {1.0}
    assert set(cov["zone_first_seen"].values()) == {0}


# --------------------------------------------------------------------------- #
# Revisit efficiency, dry arrivals, latency, duplicate trips
# --------------------------------------------------------------------------- #
def test_stays_skip_transit_through_a_zone():
    stays = fr.stays(_fmap(), fr.agent_tracks(_records())[1])
    # Agent 1 passes the outpost at tick 300 while moving: a stay that never
    # stops. Its arrivals are zone 1 (120 to 200) and zone 2 (400 to 410).
    transit = [s for s in stays if s["zone"] == 0 and s["arrive"] == 300]
    assert transit == [{"zone": 0, "arrive": 300, "leave": 300,
                        "stopped": False, "gathered": False}]
    arrivals = [(s["zone"], s["arrive"], s["leave"], s["gathered"])
                for s in stays if s["stopped"] and s["zone"] != 0]
    assert arrivals == [(1, 120, 200, True), (2, 400, 410, False)]


def test_revisit_efficiency_known_answer():
    rev = fr.revisit_efficiency(_fmap(), fr.agent_tracks(_records()))
    # Each scientist stops at two non-outpost zones and gathers at one:
    # agent 0 at zones 1 (gathers) and 3 (empty), agent 1 at zones 1
    # (gathers) and 2 (its gather is rejected).
    assert rev["arrivals"] == 4
    assert rev["productive"] == 2
    assert rev["efficiency"] == pytest.approx(0.5)
    assert rev["revisits"] == 0
    assert rev["per_agent"]["0"] == {"arrivals": 2, "productive": 1,
                                     "revisits": 0, "efficiency": 0.5}


def test_route_move_resolves_to_its_far_endpoint():
    events = _events()
    fmap = _fmap()
    fr._resolve_moves(fmap, fr.agent_tracks(_records()), events)
    move = next(d for d in events["decisions"] if d["agent"] == 1 and d["tick"] == 410)
    # Agent 1 stands in zone 2; route 1 joins zones 0 and 2.
    assert move["target_zone"] == 0


def test_gather_by_node_id_resolves_through_the_trace_node_map():
    events = _events()
    gather = next(d for d in events["decisions"] if d["agent"] == 1 and d["tick"] == 125)
    assert gather["resource_node"] == 7
    assert gather["resource_type"] == "CryoCrystal"
    assert gather["zone"] == 1
    assert gather["accepted"] is True
    rejected = next(d for d in events["decisions"] if d["tick"] == 405)
    assert rejected["accepted"] is False


def test_dry_arrivals_known_answer():
    dry = _readout()["dry_arrivals"]
    # Trips that arrive: agent 0 to zone 1 (gathers CryoCrystal at 115),
    # agent 1 to zone 1 (gathers node 7 at 125), agent 1 to zone 2 (its
    # GeothermalOre gather at 405 is rejected: dry) and agent 0 to zone 3,
    # which is empty: it arrives at 400 and moves on at 420 with no gather
    # (dry, wanted type "any"). This fixture used to expect 1 of 3: the old
    # readout counted a move as a gather trip only when the next decision was
    # a gather, so a scientist that arrived, found nothing and left was never
    # counted.
    assert dry == {"gather_arrivals": 4, "dry": 2, "dry_fraction": pytest.approx(0.5)}


def test_sighting_to_gather_latency_known_answer():
    lat = _readout()["sighting_to_gather"]
    # Node 0 (zone 1) is first in view at tick 50 and first gathered at 115.
    assert lat["per_node"]["0"]["first_seen"] == 50
    assert lat["per_node"]["0"]["first_gather"] == 115
    assert lat["median_latency"] == 65
    assert lat["n_gathered"] == 1
    # Zone 2's two nodes were seen and never gathered (the ore gather was
    # rejected); zone 4's node was never seen.
    assert lat["n_seen_never_gathered"] == 2
    assert lat["per_node"]["3"]["first_seen"] is None
    # Under full vision the node is in view from tick 0.
    open_lat = _readout("fog_tiny_open")["sighting_to_gather"]
    assert open_lat["median_latency"] == 115


def test_duplicate_trips_known_answer():
    dup = _readout()["duplicate_trips"]
    # Trips to non-outpost zones: agent 0 to 1 (10 to 110) and to 3; agent 1
    # to 1 (20 to 120) and to 2. The two CryoCrystal trips to zone 1 overlap.
    assert dup == {"trips": 4, "duplicate_pairs": 1,
                   "duplicate_rate": pytest.approx(0.25), "trips_in_a_pair": 2}


def _live_shaped_records():
    """A metrics log shaped like the sim's: after a move lands, action_type
    stays "move" until the scientist's next command lands, so a scientist
    that arrives and waits shows no stop in action_type, only in position.

    Agent 0 walks to zone 1 (ticks 1 to 100, x = t), finds nothing and
    waits there to tick 130, walks home (x = 230 - t, home at 230), waits
    to 240, then walks to zone 4 (x = t - 240, arriving at 440), crossing
    zone 1 at tick 340 without stopping. Its gather at zone 4 is rejected
    (the node is thaw-gated) and it waits there to the end, still "move".
    Agent 1 walks to zone 2 (x = -t, arriving at 100), gathers from 106 to
    120 and then idles ("noop", as the sim logs a finished gather)."""
    records = []
    for tick in range(461):
        if tick <= 100:
            x0 = float(tick)
        elif tick <= 130:
            x0 = 100.0
        elif tick <= 230:
            x0 = 230.0 - tick
        elif tick <= 240:
            x0 = 0.0
        elif tick <= 440:
            x0 = float(tick - 240)
        else:
            x0 = 200.0
        a0 = "noop" if tick == 0 else "move"
        x1 = -float(min(tick, 100))
        a1 = "noop" if tick == 0 else ("gather" if 106 <= tick <= 120
                                       else "noop" if tick > 120 else "move")
        records.append({"tick": tick, "per_agent": [
            {"agent_id": 0, "action_type": a0, "position_x": x0, "position_y": 0.0,
             "messages_sent": 0, "messages_received": 0, "bandwidth_used": 0},
            {"agent_id": 1, "action_type": a1, "position_x": x1, "position_y": 0.0,
             "messages_sent": 0, "messages_received": 0, "bandwidth_used": 0},
        ]})
    return records


def _live_shaped_events():
    def step(agent, tick, action, args, result):
        return {"record_type": "step", "agent_id": agent, "tick_before": tick,
                "tick_after": tick + 1, "action_name": action,
                "tool_args_json": json.dumps({"agent_id": agent, **args}),
                "action_result": result}
    rows = [
        step(0, 0, "move_to", {"target_zone": 1}, "pending"),
        step(1, 0, "move_to", {"target_zone": 2}, "pending"),
        step(1, 105, "gather", {"resource_type": "XenofloraSample"}, "success"),
        step(0, 130, "move_to", {"target_zone": 0}, "pending"),
        step(0, 240, "move_to", {"target_zone": 4}, "pending"),
        step(0, 445, "gather", {"resource_type": "CryoCrystal"}, "failed_precondition"),
    ]
    return fr.events_from_rows(rows, source="trace")


def test_arrive_find_nothing_and_leave_is_a_dry_arrival(tmp_path):
    # Regression: on a real metrics log the old readouts saw no arrival here,
    # because action_type never leaves "move" during agent 0's stays, and
    # its trip to zone 1 is followed by a move, not a gather. They read
    # dry_arrivals 0 of 1 and revisit_efficiency 1.0 (agent 1's gather only).
    path = tmp_path / "live.bin"
    _write_bin(path, _live_shaped_records())
    records = fr.read_metrics(path)
    out = fr.episode_fog_readout(_fmap(), records, _live_shaped_events(), items=True)
    dry = out["dry_arrivals"]
    # Arrivals: agent 0 at zone 1 (tick 100, nothing gathered, wanted type
    # unknown: "any") and at zone 4 (tick 440, CryoCrystal rejected), agent
    # 1 at zone 2 (gathers). The trip home is to the outpost and not a trip.
    assert {k: v for k, v in dry.items() if k != "items"} == {
        "gather_arrivals": 3, "dry": 2, "dry_fraction": pytest.approx(2 / 3)}
    assert dry["items"] == [
        {"agent": 0, "zone": 1, "type": "any", "tick": 100, "span": [0, 100],
         "leave": 130},
        {"agent": 0, "zone": 4, "type": "CryoCrystal", "tick": 440,
         "span": [240, 440], "leave": 460},
    ]
    rev = out["revisit_efficiency"]
    # Stops come from position: agent 0 holds still at zone 1 (101 to 130)
    # and zone 4; its crossing of zone 1 at tick 340 is not a stop, so it is
    # neither an arrival nor a revisit.
    assert rev["per_agent"]["0"] == {"arrivals": 2, "productive": 0,
                                     "revisits": 0, "efficiency": 0.0}
    assert rev["per_agent"]["1"] == {"arrivals": 1, "productive": 1,
                                     "revisits": 0, "efficiency": 1.0}
    assert rev["efficiency"] == pytest.approx(1 / 3)
    tracks = fr.agent_tracks(records)
    crossing = [s for s in fr.stays(_fmap(), tracks[0]) if s["arrive"] == 340]
    assert crossing == [{"zone": 1, "arrive": 340, "leave": 340,
                         "stopped": False, "gathered": False}]
    # The trips end at arrival, not at the next move decision.
    dup = fr.duplicate_trips(_fmap(), tracks, _live_shaped_events())
    assert dup["trips"] == 3


# --------------------------------------------------------------------------- #
# Messages, bandwidth, uptake, wakes
# --------------------------------------------------------------------------- #
def test_message_counts_known_answer():
    msgs = _readout()["messages"]
    assert msgs["attempted"] == 8
    assert msgs["charged"] == 7
    assert msgs["cost"] == 10
    assert msgs["by_kind"] == {"claim": 2, "sighting": 4, "note": 2}
    assert msgs["by_status"] == {"delivered": 6, "no_bandwidth": 1, "out_of_range": 1}
    assert msgs["per_agent"]["0"]["sent"] == 5
    assert msgs["per_agent"]["0"]["charged"] == 5
    assert msgs["per_agent"]["0"]["cost"] == 7
    assert msgs["per_agent"]["1"]["by_status"] == {"delivered": 2, "no_bandwidth": 1}
    # The metrics log counts 5 charged sends for agent 0 and 2 for agent 1.
    assert msgs["metrics_charged"] == 7
    assert msgs["crosscheck_ok"] is True


def test_message_crosscheck_flags_a_mismatch():
    records = _records()
    records[12]["per_agent"][0]["messages_sent"] = 0
    msgs = fr.message_counts(_events(), fr.agent_tracks(records))
    assert msgs["metrics_charged"] == 6
    assert msgs["crosscheck_ok"] is False


def test_bandwidth_utilization_known_answer():
    bw = _readout()["bandwidth"]
    # 600 ticks, refill 1 unit on the 60 ticks divisible by 10, plus the
    # starting 10: 70 units available per scientist. Agent 0 is charged
    # 1 + 3 + 2 + 1 = 7, agent 1 is charged 1 + 2 = 3.
    assert bw["per_agent"]["0"]["available"] == 70
    assert bw["per_agent"]["0"]["charged"] == 7
    assert bw["per_agent"]["1"]["charged"] == 3
    assert bw["utilization"] == pytest.approx(10 / 140)
    assert bw["zero_budget_share"] == 0.0
    # The receipts' costs agree with the metrics-derived charge.
    assert _readout()["messages"]["cost"] == bw["charged"]


def test_bandwidth_zero_budget_share():
    fmap = {"bandwidth": {"max": 4, "refill_per_tick": 1, "refill_every_ticks": 10}}
    # Spend all 4 units on tick 1; the budget is empty on ticks 1 to 9 and
    # refills one unit on tick 10.
    tracks = {0: [{"tick": t, "used": 4 if 1 <= t <= 9 else (3 if t >= 10 else 0)}
                  for t in range(0, 20)]}
    bw = fr.bandwidth_utilization(fmap, tracks)
    assert bw["per_agent"]["0"]["charged"] == 4
    # Available: 4 banked plus refills on ticks 0 and 10.
    assert bw["per_agent"]["0"]["available"] == 6
    assert bw["zero_budget_share"] == pytest.approx(9 / 20)


def test_message_uptake_and_placebo_known_answer():
    up = _readout()["uptake"]
    # Sightings, at their first rendering:
    #   zone 1 to agent 1 at 125: next move (200) is to zone 2, not taken up;
    #   zone 2 to agent 1 at 180: next move (200) is to zone 2, taken up;
    #   zone 3 to agent 0 at 290: next move (300) is to zone 3, taken up.
    # (Agent 0's re-rendering of the zone 3 sighting at 300 is ignored.)
    assert up["sighting"]["rendered"] == 3
    assert up["sighting"]["taken_up"] == 2
    # Placebo: each sighting takes the other two zones. Only the zone 1
    # sighting, given zone 2, would count: (0 + 1/2 + 0) / 3.
    assert up["sighting"]["placebo_uptake"] == pytest.approx(1 / 6)
    # Claims: zone 1 to agent 1 at 20, which moves to zone 1 anyway (not
    # taken up); zone 2 to agent 0 at 290, which moves to zone 3 (taken up).
    # With the zones swapped neither recipient moves to the claimed zone.
    assert up["claim"] == {"rendered": 2, "taken_up": 1, "uptake": 0.5,
                           "placebo_uptake": 1.0}
    assert up["rendered"] == 5
    assert up["uptake"] == pytest.approx(3 / 5)
    assert up["placebo_uptake"] == pytest.approx((0 + 0.5 + 0 + 1 + 1) / 5)


def test_uptake_window_bounds_the_next_move():
    up = fr.message_uptake(_fmap(), _events(), window=10)
    # Window [rendered, rendered + 10]: the zone 1 and zone 2 sightings
    # rendered to agent 1 at 125 and 180 see no move of it by 135 and 190, so
    # neither is taken up; the zone 3 sighting rendered to agent 0 at 290 is
    # followed by its move to zone 3 at 300, the window's last tick.
    assert up["sighting"]["taken_up"] == 1
    # The zone 1 claim to agent 1 at 20 meets its move to zone 1 at 20 (not
    # taken up); the zone 2 claim to agent 0 at 290 meets a move to zone 3.
    assert up["claim"]["taken_up"] == 1


def test_wake_events_known_answer():
    wakes = _readout()["wakes"]
    # Wakes: agent 1 at 180 (next command a move to 2 after a gather:
    # changed), agent 0 at 290 (move to 3 after a move to 0: changed), agent
    # 0 at 422 (move to 0 again after a move to 0: not changed), agent 1 at
    # 590 (no command follows).
    assert wakes["wakes"] == 4
    assert wakes["ticks_cut"] == 63
    assert wakes["changed"] == 2
    assert wakes["changed_share"] == pytest.approx(2 / 3)
    assert wakes["per_agent"]["0"] == {"wakes": 2, "ticks_cut": 33,
                                       "followed_by_command": 2, "changed": 1,
                                       "changed_share": 0.5}
    assert wakes["per_agent"]["1"]["followed_by_command"] == 1


def test_power_down_flag_absent_without_snapshots():
    assert _readout()["power_down_unmodeled"] is False


# --------------------------------------------------------------------------- #
# Scripted action log
# --------------------------------------------------------------------------- #
def _action_log_events():
    rows = [
        json.loads(line)
        for line in (FIXTURES / "action_log_r60.jsonl").read_text().splitlines()
        if line.strip()
    ]
    return fr.events_from_rows(rows, source="action_log")


def test_action_log_readouts_known_answer():
    out = fr.episode_fog_readout(_fmap(), _records(), _action_log_events())
    # Declared gather types: agent 1's trip to zone 2 is for XenofloraSample,
    # and the metrics log shows no gather after its 405 gather: dry. Agent
    # 0's undeclared trip to the empty zone 3 is dry too (see
    # test_dry_arrivals_known_answer).
    assert out["dry_arrivals"] == {"gather_arrivals": 4, "dry": 2,
                                   "dry_fraction": pytest.approx(0.5)}
    # Acceptance of the 115 gather comes from the metrics log.
    assert out["sighting_to_gather"]["median_latency"] == 65
    assert out["duplicate_trips"]["duplicate_pairs"] == 1
    assert out["messages"]["attempted"] == 1
    # The claim of zone 1 is rendered to agent 1, whose move to zone 1 for
    # CryoCrystal is issued the same tick: not taken up; no placebo with one.
    assert out["uptake"]["claim"] == {"rendered": 1, "taken_up": 0, "uptake": 0.0,
                                      "placebo_uptake": None}
    assert out["power_down_unmodeled"] is None


def test_readouts_without_events_are_none():
    out = fr.episode_fog_readout(_fmap(), _records(), None)
    assert out["map_coverage"]["available"] is True
    assert out["revisit_efficiency"]["efficiency"] == pytest.approx(0.5)
    for key in ("dry_arrivals", "sighting_to_gather", "messages", "uptake",
                "wakes", "duplicate_trips"):
        assert out[key] is None


# --------------------------------------------------------------------------- #
# Oracle gap and D8-v3
# --------------------------------------------------------------------------- #
def test_d8v3_tolerance_walk():
    # Crossing between K 16 (0.95) and K 24 (0.85): 16 + 0.05 * 8 / 0.1 = 20.
    pts = [(1, 1, 0.2), (8, 8, 1.0), (16, 16, 0.95), (24, 24, 0.85), (32, 32, 0.5)]
    assert fr.d8v3_tolerance(pts)["tolerance"] == pytest.approx(20.0)
    assert fr.d8v3_tolerance(pts)["bracket_lo_k"] == 16
    # Never below 0.9: above the grid.
    assert fr.d8v3_tolerance([(8, 8, 1.0), (16, 16, 0.95)])["reason"] == "above grid"
    # Returns above 0.9 after the crossing: a phase effect, no tolerance.
    back = [(8, 8, 1.0), (16, 16, 0.8), (24, 24, 0.95)]
    assert fr.d8v3_tolerance(back)["tolerance"] is None
    # Two leading points under 0.9: a sub-threshold region below the crossing.
    lead = [(2, 2, 0.5), (4, 4, 0.6), (8, 8, 0.95), (16, 16, 0.5)]
    assert fr.d8v3_tolerance(lead)["tolerance"] is None
    # One leading point under 0.9 keeps the number.
    one = [(4, 4, 0.6), (8, 8, 0.95), (16, 16, 0.5)]
    assert fr.d8v3_tolerance(one)["tolerance"] == pytest.approx(8 + 0.05 * 8 / 0.45)


def _summary_rows():
    # Oracle on fog_tiny_open, twin on fog_tiny_r60, arms k8, k16, k24.
    oracle = {8: [1.0, 1.0, 1.0, 1.0], 16: [1.0, 1.0, 0.9, 1.0], 24: [0.8, 0.9, 0.7, 0.8]}
    twin = {8: [1.0, 1.0, 1.0, 1.0], 16: [0.9, 0.8, 0.9, 0.8], 24: [0.6, 0.7, 0.5, 0.6]}
    rows = []
    for level, config, table in (("TOPEN", "fog_tiny_open", oracle),
                                 ("TR60", "fog_tiny_r60", twin)):
        for k, vals in table.items():
            for seed, v in enumerate(vals, start=1):
                rows.append({
                    "condition_id": f"heuristic_mem_{level}_k{k}",
                    "controller": "heuristic_mem", "level": level,
                    "config": config, "cadence_arm": f"k{k}", "seed": seed,
                    "attempt": 1, "termination_class": "terminal",
                    "survival_fraction": v, "realized_mean_gap": float(k),
                })
    # A superseded attempt and an infrastructure failure are left out.
    rows.append({**rows[4], "attempt": 0, "survival_fraction": 0.0})
    rows.append({**rows[-2], "seed": 9, "termination_class": "infrastructure_failure"})
    return rows


def test_oracle_gap_known_answer():
    fogged = {"fog_tiny_open": False, "fog_tiny_r60": True}
    gaps = {g["arm"]: g for g in fr.oracle_gaps(_summary_rows(), fogged)}
    assert set(gaps) == {"k8", "k16", "k24"}
    # k16: oracle minus twin per seed = 0.1, 0.2, 0.0, 0.2 -> mean 0.125.
    g16 = gaps["k16"]
    assert g16["n_pairs"] == 4
    assert g16["gap_mean"] == pytest.approx(0.125)
    lo, hi = g16["gap_ci"]
    assert 0.0 <= lo <= 0.125 <= hi <= 0.2
    # k8: every difference is 0, so the interval is [0, 0].
    assert gaps["k8"]["gap_mean"] == 0.0
    assert gaps["k8"]["gap_ci"] == [0.0, 0.0]
    # Oracle medians 1.0, 1.0, 0.8 cross between K 16 and 24 at
    # 16 + 0.1 * 8 / 0.2 = 20. Twin medians 1.0, 0.85, 0.6 cross between K 8
    # and 16 at 8 + 0.1 * 8 / 0.15. The shift is the difference.
    assert g16["oracle_tolerance"]["tolerance"] == pytest.approx(20.0)
    assert g16["twin_tolerance"]["tolerance"] == pytest.approx(8 + 0.8 / 0.15)
    assert g16["tolerance_shift"] == pytest.approx(20.0 - (8 + 0.8 / 0.15))


def test_bootstrap_is_deterministic():
    vals = [0.1, 0.2, 0.0, 0.2, 0.05]
    assert fr.bootstrap_mean_ci(vals) == fr.bootstrap_mean_ci(vals)
    assert fr.bootstrap_mean_ci([0.3]) == (0.3, None, None)


# --------------------------------------------------------------------------- #
# Run directory and the behavioral_readouts hook
# --------------------------------------------------------------------------- #
def _run_dir(tmp_path, *, config="fog_tiny_r60", level="TR60", scripted=False):
    run = tmp_path / "run"
    episodes = tmp_path / "episodes"
    episodes.mkdir(exist_ok=True)
    for name in ("fog_tiny_r60", "fog_tiny_open"):
        shutil.copy(FIXTURES / f"{name}.toml", episodes / f"{name}.toml")
    controller = "heuristic_mem" if scripted else "llm_luna"
    cond = f"{controller}_{level}_k16"
    slug = f"{cond}_s1_a1"
    cdir = run / cond
    _write_bin(cdir / "metrics" / f"{slug}.bin", _records())
    if scripted:
        (cdir / "actions").mkdir(parents=True)
        shutil.copy(FIXTURES / "action_log_r60.jsonl", cdir / "actions" / f"{slug}.jsonl")
    else:
        (cdir / "traces").mkdir(parents=True)
        text = (FIXTURES / "trace_r60.jsonl").read_text().replace("fog_tiny_r60", config)
        if config == "fog_tiny_open":
            # The header records the perception range the run used.
            text = text.replace('"perception_range": 60.0', '"perception_range": 10000.0')
        (cdir / "traces" / f"{slug}.jsonl").write_text(text)
    (run / "summary.jsonl").write_text(json.dumps({
        "condition_id": cond, "controller": controller, "level": level,
        "config": config, "cadence_arm": "k16", "seed": 1, "attempt": 1,
        "termination_class": "terminal", "survival_fraction": 1.0,
    }) + "\n")
    return run, episodes, cond


def test_fog_report_on_a_scripted_run_dir(tmp_path):
    run, episodes, cond = _run_dir(tmp_path, scripted=True)
    report = fr.fog_report(run, episodes_dir=episodes)
    assert list(report["conditions"]) == [cond]
    ep = report["conditions"][cond]["episodes"][0]
    assert ep["seed"] == 1
    assert ep["map_coverage"]["team"]["end"] == pytest.approx(0.8)
    assert ep["dry_arrivals"]["dry"] == 2
    agg = report["conditions"][cond]["aggregate"]
    assert agg["n"] == 1
    assert agg["revisit_efficiency"] == pytest.approx(0.5)
    md = fr.render_fog_markdown(report)
    assert "## Fog readouts" in md
    assert f"| {cond} | 60 | 1 |" in md


def test_fog_report_is_none_for_full_vision(tmp_path):
    run, episodes, _ = _run_dir(tmp_path, config="fog_tiny_open", level="TOPEN")
    assert fr.fog_report(run, episodes_dir=episodes) is None


def test_behavioral_readouts_prints_the_fog_block(tmp_path, monkeypatch):
    run, episodes, cond = _run_dir(tmp_path)
    # behavioral_readouts imports fog_readouts by its bare module name, so
    # patch the globals its fog_report reads.
    monkeypatch.setitem(br.fog_report.__globals__, "DEFAULT_EPISODES_DIR", episodes)
    report = br.build_report(run)
    assert cond in report["conditions"]
    assert cond in report["fog"]["conditions"]
    md = br.render_markdown(report)
    assert "## Fog readouts" in md
    ep = report["fog"]["conditions"][cond]["episodes"][0]
    assert ep["messages"]["crosscheck_ok"] is True
    assert ep["uptake"]["uptake"] == pytest.approx(0.6)


def test_behavioral_readouts_unchanged_without_fog(tmp_path, monkeypatch):
    run, episodes, cond = _run_dir(tmp_path, config="fog_tiny_open", level="TOPEN")
    # behavioral_readouts imports fog_readouts by its bare module name, so
    # patch the globals its fog_report reads.
    monkeypatch.setitem(br.fog_report.__globals__, "DEFAULT_EPISODES_DIR", episodes)
    report = br.build_report(run)
    assert set(report) == {"run_dir", "conditions"}
    md = br.render_markdown(report)
    assert "Fog" not in md
    assert md.endswith(
        "1000 ticks; the per-lane servicing supply for the binding lane.\n"
    )


# --------------------------------------------------------------------------- #
# UI-R: power-down in the view rule, per-item lists, public parsers
# --------------------------------------------------------------------------- #
def _power_events():
    rows = [
        json.loads(line)
        for line in (FIXTURES / "trace_r60_power.jsonl").read_text().splitlines()
        if line.strip()
    ]
    return fr.events_from_rows(rows, source="trace")


def test_power_samples_from_buffer_snapshot():
    events = _power_events()
    # trace_r60_power.jsonl is trace_r60.jsonl with a buffer_snapshot on
    # every row: power down on the rows written at ticks 11, 12 and 21
    # (tick_after), up on the rest.
    assert events["power_down_rows"] == 3
    assert [p for p in events["power"] if not p[1]] == [(11, False), (12, False), (21, False)]
    power = events["power"]
    # Up before the first snapshot; the last known status holds between rows.
    assert fr.power_status_at(power, 0) is True
    assert fr.power_status_at(power, 11) is False
    assert fr.power_status_at(power, 60) is False
    assert fr.power_status_at(power, 112) is False
    assert fr.power_status_at(power, 113) is True
    assert fr.perception_range_at(_fmap(), power, 60) == pytest.approx(45.0)
    assert fr.perception_range_at(_fmap(), power, 200) == pytest.approx(60.0)
    assert fr.perception_range_at(_fmap(), [], 60) == pytest.approx(60.0)


def test_coverage_uses_the_power_down_range():
    out = fr.episode_fog_readout(_fmap(), _records(), _power_events())
    cov = out["map_coverage"]
    # Power is down from tick 11 to 112, so R is 45 there instead of 60:
    # agent 0 (x = t - 10) comes within 45 of zone 1 at x = 55, tick 65,
    # where the interpolated x is 54.99999999999999, a hair short, so the
    # first tick in view is 66 instead of 50. Zones 2 and 3 come into view
    # at 340 with power up, as before.
    assert cov["zone_first_seen"] == {"0": 0, "1": 66, "2": 340, "3": 340, "4": None}
    assert fr.coverage_at(cov, 65) == pytest.approx(0.2)
    assert fr.coverage_at(cov, 66) == pytest.approx(0.4)
    lat = out["sighting_to_gather"]
    assert lat["per_node"]["0"]["first_seen"] == 66
    assert lat["median_latency"] == 115 - 66
    assert out["power_down_unmodeled"] is False
    # Everything that does not look at the view is unchanged.
    base = _readout()
    for key in ("dry_arrivals", "messages", "uptake", "wakes", "duplicate_trips",
                "bandwidth", "revisit_efficiency"):
        assert out[key] == base[key], key


def test_power_up_everywhere_changes_nothing():
    events = _power_events()
    events["power"] = [(t, True) for t, _ in events["power"]]
    out = fr.episode_fog_readout(_fmap(), _records(), events)
    assert out["map_coverage"] == _readout()["map_coverage"]
    assert out["sighting_to_gather"] == _readout()["sighting_to_gather"]


def test_action_log_keeps_its_power_flag():
    out = fr.episode_fog_readout(_fmap(), _records(), _action_log_events())
    assert _action_log_events()["power"] == []
    assert out["power_down_unmodeled"] is None
    assert out["map_coverage"] == _readout()["map_coverage"]


def test_items_are_off_by_default():
    out = _readout()
    for key in ("dry_arrivals", "sighting_to_gather", "uptake", "duplicate_trips"):
        assert "items" not in out[key], key


def test_item_lists_add_up_to_the_counts():
    for events in (_events(), _action_log_events(), _power_events()):
        out = fr.episode_fog_readout(_fmap(), _records(), events, items=True)
        assert len(out["dry_arrivals"]["items"]) == out["dry_arrivals"]["dry"]
        lat = out["sighting_to_gather"]
        assert len(lat["items"]) == lat["n_gathered"]
        assert sorted(i["latency"] for i in lat["items"]) == sorted(
            v["latency"] for v in lat["per_node"].values() if v["latency"] is not None)
        dup = out["duplicate_trips"]
        assert len(dup["items"]) == dup["duplicate_pairs"]
        up = out["uptake"]
        assert len(up["items"]) == up["rendered"]
        for kind in fr.UPTAKE_KINDS:
            kind_items = [i for i in up["items"] if i["kind"] == kind]
            assert len(kind_items) == up[kind]["rendered"]
            assert sum(i["taken_up"] for i in kind_items) == up[kind]["taken_up"]
        # The counts are the ones computed without items.
        plain = fr.episode_fog_readout(_fmap(), _records(), events)
        for key in ("dry_arrivals", "sighting_to_gather", "uptake", "duplicate_trips"):
            assert {k: v for k, v in out[key].items() if k != "items"} == plain[key]


def test_item_lists_known_answer():
    out = fr.episode_fog_readout(_fmap(), _records(), _events(), items=True)
    # The dry arrivals: agent 1's trip to zone 2, decided at 200, arriving at
    # 400 for the GeothermalOre its next gather wanted; and agent 0's trip to
    # the empty zone 3, decided at 300, arriving at 400 and leaving at 420.
    assert out["dry_arrivals"]["items"] == [{
        "agent": 1, "zone": 2, "type": "GeothermalOre", "tick": 400,
        "span": [200, 400], "leave": 410,
    }, {
        "agent": 0, "zone": 3, "type": "any", "tick": 400,
        "span": [300, 400], "leave": 420,
    }]
    # Node 0: in view at 50, first gathered by agent 0 at 115.
    assert out["sighting_to_gather"]["items"] == [{
        "node": 0, "zone": 1, "type": "CryoCrystal", "tick": 50,
        "span": [50, 115], "latency": 65, "agents": [0],
    }]
    # The two CryoCrystal trips to zone 1 (10 to 110, 20 to 120) overlap
    # from 20 to 110.
    assert out["duplicate_trips"]["items"] == [{
        "zone": 1, "type": "CryoCrystal", "tick": 20, "span": [20, 110],
        "agents": [0, 1], "trips": [[0, 10, 110], [1, 20, 120]],
    }]
    items = {tuple(i["msg"]) + (i["agent"],): i for i in out["uptake"]["items"]}
    # The zone 2 sighting (0, 160, 0) rendered to agent 1 at 180 is taken up
    # by its move at 200; the zone 1 claim (0, 12, 0) rendered at 20 is not.
    assert items[(0, 160, 0, 1)]["taken_up"] is True
    assert items[(0, 160, 0, 1)]["move_tick"] == 200
    assert items[(0, 12, 0, 1)]["taken_up"] is False
    assert items[(0, 12, 0, 1)]["move_tick"] == 20
    assert items[(0, 12, 0, 1)]["tick"] == 20


def test_public_row_parsers():
    rows = _trace_rows()
    send = next(r for r in rows if isinstance(r.get("message_receipt"), list))
    assert [r["kind"] for r in fr.row_receipts(send)] == ["ResourceSighting", "Note"]
    assert fr.row_args(send)["zone"] == 1
    render = next(r for r in rows if r.get("inbox_rendered") and r["agent_id"] == 0)
    assert fr.row_render_keys(render) == [
        {"from": 1, "tick": 200, "seq": 0}, {"from": 1, "tick": 250, "seq": 0},
    ]
    assert fr.row_tick(send, "trace") == 112
    assert fr.row_tick({"tick": 7}, "action_log") == 7
    assert fr.row_power({"tick_after": 5, "buffer_snapshot": {
        "power": {"operational": False}}}) == (5, False)
    assert fr.row_power({"tick_after": 5}) is None
    # The old private names still resolve to the public parsers.
    assert fr._args is fr.row_args
    assert fr._receipts is fr.row_receipts
    assert fr._render_keys is fr.row_render_keys
