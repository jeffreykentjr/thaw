"""P2 readouts (tools/experiments/p2_readouts.py) on hand-built episodes with
known answers, and the P2 hook in behavioral_readouts.py.

The maps are fixtures/p2/cross_map.toml (two clusters and a plague at tick
1000) and fixtures/p2/thaw_map.toml (one gated node that unlocks on tick
2048). Metrics logs are built tick by tick from segments; trace rows are
written the way llm_agent writes them. No sim is started.
"""

from __future__ import annotations

import json
import struct
import sys
import tomllib
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for path in (_HERE, _HERE.parent, _ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import behavioral_readouts as br  # noqa: E402
import p2_readouts as p2  # noqa: E402

FIXTURES = _HERE / "fixtures" / "p2"
CROSS = FIXTURES / "cross_map.toml"
THAW = FIXTURES / "thaw_map.toml"
# cross_map node ids (past max(zone 4, route 3, agents 2)).
GEO_Z1, XENO_Z2, CRYO_Z3, CRYO_Z4 = 5, 6, 7, 8
# thaw_map node ids (past max(zone 3, route 2, agents 2)).
T_GEO_Z1, T_CRYO_Z2, T_XENO_Z2, T_CRYO_Z3 = 4, 5, 6, 7


def _cfg(path):
    with Path(path).open("rb") as handle:
        return tomllib.load(handle)


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def _centers(cfg):
    return {
        int(z["zone_id"]): (float(z["position"]["x"]), float(z["position"]["y"]))
        for z in cfg["map"]["zones"]
    }


def records(cfg, agents, end, per_tick=None):
    """Metrics records for ticks 0..end. agents: {id: [(t0, t1, where,
    action)]}, where a zone (held at its center) or (zone_a, zone_b) (moving
    from a's center at t0 toward b's, reaching it at t1). A tick no segment
    covers holds the agent at the outpost with a noop. per_tick(tick) adds
    record fields."""
    centers = _centers(cfg)
    out = []
    for tick in range(end + 1):
        per_agent = []
        for agent, segments in agents.items():
            x, y, action = 0.0, 0.0, "noop"
            for t0, t1, where, act in segments:
                if t0 <= tick < t1:
                    if isinstance(where, tuple):
                        (ax, ay), (bx, by) = centers[where[0]], centers[where[1]]
                        f = (tick - t0) / (t1 - t0)
                        x, y = ax + f * (bx - ax), ay + f * (by - ay)
                    else:
                        x, y = centers[where]
                    action = act
                    break
            per_agent.append({"agent_id": agent, "position_x": x, "position_y": y,
                              "action_type": action})
        rec = {"tick": tick, "per_agent": per_agent, "goods_delivered_this_tick": 0,
               "thaw_progress": 0.0, "accessible_resource_nodes": 4}
        if per_tick:
            rec.update(per_tick(tick))
        out.append(rec)
    return out


def row(agent, tick, action, args=None, result="started", node=None, **extra):
    """A trace step row as llm_agent writes it."""
    meta = {"action_type": action, "action_result": result}
    if node is not None:
        meta["gather_node_id"] = node
    out = {
        "record_type": "step", "agent_id": agent, "tick_before": tick,
        "tick_after": tick + 1, "action_name": action,
        "tool_args_json": json.dumps(args or {}), "action_result": result,
        "action_valid": True, "tool_metadata": meta,
    }
    out.update(extra)
    return out


def snapshot_row(tick, **buffers):
    return {
        "record_type": "step", "agent_id": 0, "tick_before": tick - 1, "tick_after": tick,
        "action_name": "observe", "tool_args_json": "{}", "action_result": "ok",
        "buffer_snapshot": {lane: {"buffer": value, "operational": value > 0}
                            for lane, value in buffers.items()},
    }


def gather(agent, tick, lane):
    return {"agent": agent, "tick": tick, "action": "gather", "lane": lane,
            "accepted": True, "zone": None, "type": None}


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
def test_node_ids_follow_spawn_world_as_dp_replay_does():
    from baselines.dp_replay_agent import config_node_id_map

    for name in ("econ_m133_b50_1x", "spec_1x", "thaw_econ133_1x", "level1_1x"):
        cfg = _cfg(_ROOT / "episodes" / f"{name}.toml")
        ours = {f"config:{index}": node for node, index in p2.config_node_ids(cfg).items()}
        assert ours == config_node_id_map(cfg), name
    assert sorted(p2.config_node_ids(_cfg(CROSS))) == [GEO_Z1, XENO_Z2, CRYO_Z3, CRYO_Z4]


def test_the_map_knows_clusters_plagues_and_unlocks():
    cross = p2.p2_map(_cfg(CROSS))
    assert cross["clusters"][1] == cross["clusters"][2] != cross["clusters"][3] == cross["clusters"][4]
    assert cross["clusters"][0] is None
    assert cross["plagues"] == [{"tick": 1000, "type": "CryoCrystal", "zones": [3]}]
    assert cross["node_by_id"][CRYO_Z4]["zone"] == 4 and not cross["thaws"]
    thaw = p2.p2_map(_cfg(THAW))
    gated = [n for n in thaw["nodes"] if n["requires_thaw_level"] > 0]
    assert [(n["node_id"], n["unlock_tick"]) for n in gated] == [(T_CRYO_Z3, 2048)]
    assert thaw["thaws"] and thaw["zone_types"][2] == ["CryoCrystal", "XenofloraSample"]


# --------------------------------------------------------------------------- #
# B2a and B2b readouts
# --------------------------------------------------------------------------- #
def test_division_score_is_the_mean_over_pairs():
    two = [gather(0, 1, "thermal"), gather(0, 2, "power"), gather(1, 3, "power")]
    # shares: 0 = {thermal .5, power .5}, 1 = {power 1}; overlap .5
    assert p2.division_score(two)["division_score"] == pytest.approx(0.5)
    four = [gather(0, 1, "thermal"), gather(1, 1, "thermal"),
            gather(2, 1, "power"), gather(3, 1, "power")]
    # pairs (0,1) and (2,3) share a lane (0); the four cross pairs are disjoint (1)
    result = p2.division_score(four)
    assert result["pairs"] == 6
    assert result["division_score"] == pytest.approx(4 / 6)
    assert p2.division_score([gather(0, 1, "power")])["division_score"] is None


def _old_two_scientist_division(steps):
    """behavioral_readouts.division_of_labor before the N-scientist fix."""
    from collections import Counter

    per_agent = {}
    node_map = br.node_resource_map(steps)
    for s in steps:
        lane = br._gather_lane(s, node_map)
        if lane is None or not isinstance(s.get("agent_id"), int) or s["agent_id"] < 0:
            continue
        per_agent.setdefault(s["agent_id"], Counter())[lane] += 1
    shares = {a: {lane: c.get(lane, 0) / sum(c.values()) for lane in br.LANE_KEYS}
              for a, c in per_agent.items()}
    active = [a for a, c in per_agent.items() if sum(c.values())]
    if len(active) < 2:
        return None
    a, b = active[0], active[1]
    return 1.0 - sum(min(shares[a][lane], shares[b][lane]) for lane in br.LANE_KEYS)


def _typed_gather(agent, tick, kind):
    return row(agent, tick, "gather", {"resource_type": kind})


def test_behavioral_division_equals_the_old_score_for_two_and_averages_pairs_for_four():
    two = [_typed_gather(0, 1, "GeothermalOre"), _typed_gather(0, 2, "CryoCrystal"),
           _typed_gather(0, 3, "CryoCrystal"), _typed_gather(1, 4, "CryoCrystal"),
           _typed_gather(1, 5, "XenofloraSample")]
    old = _old_two_scientist_division(two)
    assert br.division_of_labor(two)["division_score"] == pytest.approx(old)
    assert old == pytest.approx(1 - (0 + 0.5 + 0))  # shares {1/3, 2/3, 0} vs {0, .5, .5}
    four = [_typed_gather(0, 1, "GeothermalOre"), _typed_gather(1, 1, "GeothermalOre"),
            _typed_gather(2, 1, "CryoCrystal"), _typed_gather(3, 1, "CryoCrystal")]
    assert br.division_of_labor(four)["division_score"] == pytest.approx(4 / 6)


def test_effective_agents_is_the_inverse_simpson_of_dispatch_shares():
    equal = [{"agent": a, "tick": t} for a in range(4) for t in range(3)]
    assert p2.effective_agents(equal, 4)["effective_agents"] == pytest.approx(4.0)
    two_of_four = [{"agent": a, "tick": t} for a in (0, 1) for t in range(5)]
    result = p2.effective_agents(two_of_four, 4)
    assert result["effective_agents"] == pytest.approx(2.0)
    assert result["dispatch_share"] == {"0": 0.5, "1": 0.5, "2": 0.0, "3": 0.0}
    assert p2.effective_agents([], 4)["effective_agents"] is None


def test_lane_assignment_error_against_the_dp_rounds():
    schedule = {"rounds": [
        {"start_tick": 0, "end_tick": 1000, "assignment": {"thermal": 1, "power": 1}},
        {"start_tick": 1000, "end_tick": 2000, "assignment": {"power": 2}},
        {"start_tick": 2000, "end_tick": 3000, "assignment": {"combo:biofilter+thermal": 1,
                                                              "idle": 1}},
    ]}
    gathers = [gather(0, 100, "thermal"), gather(1, 200, "power"),
               gather(0, 1100, "thermal"), gather(1, 1200, "power"),
               gather(0, 2100, "thermal"), gather(0, 2200, "biofilter")]
    result = p2.lane_assignment_error(gathers, schedule, 2, 3000)
    # round 1 matches (0); round 2 has one scientist off lane (0.5); round 3
    # is the combo and an idle scientist, as the DP planned (0)
    assert [r["error"] for r in result["per_round"]] == [0.0, 0.5, 0.0]
    assert result["per_round"][2]["team"] == {"combo:biofilter+thermal": 1, "idle": 1}
    assert result["error"] == pytest.approx(0.5 / 3)
    # An episode that ends at tick 1500 weighs round 2 by 500 ticks.
    short = p2.lane_assignment_error(gathers, schedule, 2, 1500)
    assert short["rounds"] == 2
    assert short["error"] == pytest.approx(0.5 * 500 / 1500)
    assert p2.lane_assignment_error(gathers, None, 2, 3000) is None


def test_crossings_and_busy_fraction_from_the_metrics_log():
    cfg = _cfg(CROSS)
    recs = records(cfg, {
        0: [(0, 100, 1, "gather"), (100, 200, (1, 0), "move"), (200, 300, (0, 3), "move"),
            (300, 400, 3, "gather"), (400, 500, (3, 0), "move"), (500, 600, (0, 1), "move"),
            (600, 1001, 1, "noop")],
        1: [(0, 300, 1, "noop"), (300, 400, (1, 2), "move"), (400, 1001, 2, "noop")],
    }, end=1000)
    pmap = p2.p2_map(cfg)
    from fog_readouts import agent_tracks

    tracks = agent_tracks(recs)
    result = p2.crossings(tracks, pmap, 1000)
    assert result["per_agent"] == {"0": 2, "1": 0}
    assert result["per_agent_per_ktick"] == {"0": 2.0, "1": 0.0}
    assert result["per_scientist_per_ktick"] == pytest.approx(1.0)
    busy = p2.busy_fraction(tracks, 2)
    assert busy["per_agent"]["0"] == pytest.approx(600 / 1001)
    assert busy["per_agent"]["1"] == pytest.approx(100 / 1001)
    assert busy["sum"] == pytest.approx(700 / 1001)


def test_processing_contention_counts_refusals_and_waits():
    cfg = _cfg(CROSS)
    cfg["agents"]["count"] = 3
    recs = records(cfg, {
        0: [(100, 130, 0, "process")],
        1: [(100, 130, 0, "process")],
        2: [(100, 130, 0, "noop"), (130, 160, 0, "process")],
    }, end=200)
    rows = [
        row(2, 100, "process", {"slot": 0}, result="failed_precondition",
            tool_metadata={"action_type": "process",
                           "detail": "all processing slots occupied"}),
        row(2, 130, "process", {"slot": 0}, result="started"),
    ]
    out = p2.episode_p2_readout(cfg, recs, rows, "trace")
    assert out["contention"] == {
        "slot_refusals": 1, "slot_refusals_per_ktick": pytest.approx(5.0),
        "slot_wait_ticks": 30,
    }


def test_a_refusal_is_read_from_the_rendered_outcome_too():
    content = json.dumps({"agent": {"last_action_outcome": {
        "result": "failed_precondition", "detail": "all processing slots occupied"}}})
    r = row(0, 5, "process", {"slot": 1}, result="failed_precondition",
            tool_result_content=content)
    assert p2.outcome_detail(r) == "all processing slots occupied"


def test_lane_coverage_counts_short_lanes_nobody_serves():
    cfg = _cfg(CROSS)
    rows = [
        row(0, 50, "gather", {"resource_type": "GeothermalOre"}, node=GEO_Z1),
        snapshot_row(100, thermal=40.0, power=10.0, biofilter=40.0),
        row(1, 200, "move_to", {"target_zone": 3}, result="ok"),
        row(1, 250, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z3),
        snapshot_row(300, thermal=40.0, power=30.0, biofilter=40.0),
        row(0, 400, "deposit", {"slot": 0}, result="success"),
    ]
    out = p2.episode_p2_readout(cfg, None, rows, "trace")
    # power is below 12.5 (25 percent of 50) from 100 to 300; nobody is on
    # power until scientist 1's move at 200, whose next gather is crystal
    assert out["lane_coverage"]["short_ticks"] == {"thermal": 0, "power": 200, "biofilter": 0}
    assert out["lane_coverage"]["uncovered_ticks"]["power"] == 100
    assert out["lane_coverage"]["uncovered_total"] == 100
    assert p2.episode_p2_readout(cfg, None, [r for r in rows if "buffer_snapshot" not in r],
                                 "trace")["lane_coverage"] is None


def test_duplicate_trips_pair_two_scientists_on_one_crystal_trip():
    cfg = _cfg(CROSS)
    recs = records(cfg, {
        0: [(0, 100, (0, 3), "move"), (100, 150, 3, "gather")],
        1: [(10, 110, (0, 3), "move"), (110, 160, 3, "gather")],
    }, end=200)
    rows = [
        row(0, 0, "move_to", {"target_zone": 3}, result="ok"),
        row(1, 10, "move_to", {"target_zone": 3}, result="ok"),
        row(0, 100, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z3),
        row(1, 110, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z3),
    ]
    out = p2.episode_p2_readout(cfg, recs, rows, "trace")
    assert out["duplicate_trips"]["trips"] == 2
    assert out["duplicate_trips"]["duplicate_pairs"] == 1


# --------------------------------------------------------------------------- #
# B1a depletion
# --------------------------------------------------------------------------- #
def _depletion_rows():
    return [
        row(0, 100, "move_to", {"target_zone": 3}, result="ok"),
        row(0, 300, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z3),
        row(0, 400, "move_to", {"target_zone": 0}, result="ok"),
        row(0, 500, "process", {"slot": 0}, result="started"),
        row(0, 600, "deposit", {"slot": 0}, result="success"),
        row(1, 100, "move_to", {"target_zone": 1}, result="ok"),
        row(1, 200, "gather", {"resource_type": "GeothermalOre"}, node=GEO_Z1),
        row(1, 300, "move_to", {"target_zone": 0}, result="ok"),
        row(1, 400, "process", {"slot": 0}, result="started"),
        row(1, 500, "deposit", {"slot": 0}, result="success"),
        # after the collapse at 1000
        row(0, 1050, "move_to", {"target_zone": 3}, result="ok"),
        row(0, 1150, "gather", {"resource_node": CRYO_Z3}, result="failed_precondition",
            node=CRYO_Z3),
        row(0, 1200, "move_to", {"target_zone": 4}, result="ok"),
        row(0, 1400, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z4),
        row(1, 1100, "move_to", {"target_zone": 1}, result="ok"),
        row(1, 1200, "gather", {"resource_node": GEO_Z1}, node=GEO_Z1),
    ]


DEPLETION_SCHEDULE = {"rounds": [
    {"start_tick": 0, "end_tick": 800, "assignment": {"power": 1, "thermal": 1},
     "trip_dispatches": [{"kind": "lane", "lane": "power", "node_id": "config:2"},
                         {"kind": "lane", "lane": "thermal", "node_id": "config:0"}]},
    {"start_tick": 800, "end_tick": 1600, "assignment": {"power": 1, "thermal": 1},
     "trip_dispatches": [{"kind": "lane", "lane": "power", "node_id": "config:3"},
                         {"kind": "lane", "lane": "thermal", "node_id": "config:0"}]},
]}


def test_depletion_readouts_on_a_known_collapse():
    out = p2.episode_p2_readout(_cfg(CROSS), None, _depletion_rows(), "trace",
                                DEPLETION_SCHEDULE)
    d = out["depletion"]
    assert d["collapse_tick"] == 1000 and d["collapsed_zones"] == [3]
    # scientist 0 heads for zone 4 at 1200; scientist 1 never serves crystal
    assert d["first_aware_after"] == {"0": 200, "1": None}
    assert d["reassignment_lag"] == 400
    assert d["reassignment_lag_per_agent"] == {"0": 400, "1": None}
    # the DP planned its switch to zone 4 at 800, 200 ticks before the collapse
    assert d["dp_switch_lag"] == -200
    assert d["lag_minus_dp"] == 600
    assert (d["dry_moves"], d["dry_gathers"]) == (1, 1)
    # before: 5 of 10 attributed dispatches on power; after: 3 of 5 (the
    # refused gather has no lane)
    assert d["lane_share_before"] == pytest.approx(0.5)
    assert d["lane_share_after"] == pytest.approx(0.6)
    # the whole-episode readouts on the same rows
    assert out["division"]["division_score"] == pytest.approx(1.0)
    assert out["gathers"] == 4


def test_depletion_is_none_without_a_plague():
    cfg = _cfg(CROSS)
    cfg["disasters"] = []
    assert p2.episode_p2_readout(cfg, None, _depletion_rows(), "trace")["depletion"] is None


def test_the_action_log_names_the_node_by_resource_node():
    cfg = _cfg(CROSS)
    rows = [
        {"agent_id": 0, "tick": 1200, "action_name": "move_to", "params": {"target_zone": 4}},
        {"agent_id": 0, "tick": 1400, "action_name": "gather",
         "params": {"agent_id": 0, "resource_node": CRYO_Z4}},
    ]
    out = p2.episode_p2_readout(cfg, None, rows, "action_log")
    assert out["source"] == "action_log"
    assert out["depletion"]["reassignment_lag"] == 400
    assert out["supply_rate"]["power"] == pytest.approx(1000 / 1400)


def test_a_trace_gather_by_type_is_resolved_by_gather_node_id():
    pmap = p2.p2_map(_cfg(CROSS))
    by_type = row(0, 10, "gather", {"resource_type": "CryoCrystal"}, node=CRYO_Z4)
    top_level = row(0, 20, "gather", {"resource_type": "CryoCrystal"})
    top_level["gather_node_id"] = CRYO_Z3
    decisions = p2.decisions_from_rows([by_type, top_level], "trace", pmap)
    assert [(d["node"], d["zone"], d["type"], d["lane"]) for d in decisions] == [
        (CRYO_Z4, 4, "CryoCrystal", "power"), (CRYO_Z3, 3, "CryoCrystal", "power")]


# --------------------------------------------------------------------------- #
# B1b thaw front
# --------------------------------------------------------------------------- #
def _thaw_records(cfg):
    goods = {500: 1, 700: 1, 1500: 1, 2200: 1, 2400: 1, 2600: 1}

    def per_tick(tick):
        return {
            "accessible_resource_nodes": 3 if tick < 2048 else 4,
            "thaw_progress": 0.2 if tick < 1000 else (0.4 if tick < 2000 else 0.6),
            "goods_delivered_this_tick": goods.get(tick, 0),
        }
    return records(cfg, {0: [], 1: []}, end=3000, per_tick=per_tick)


def test_thaw_front_readouts_on_a_known_unlock():
    cfg = _cfg(THAW)
    rows = [
        row(1, 1500, "gather", {"resource_type": "CryoCrystal"}, node=T_CRYO_Z2),
        snapshot_row(500, thermal=30.0, power=20.0, biofilter=40.0),
        snapshot_row(1500, thermal=30.0, power=5.0, biofilter=40.0),
        row(0, 2098, "gather", {"resource_type": "CryoCrystal"}, node=T_CRYO_Z3),
        snapshot_row(2500, thermal=30.0, power=20.0, biofilter=3.0),
        row(1, 2500, "gather", {"resource_type": "GeothermalOre"}, node=T_GEO_Z1),
    ]
    pmap = p2.p2_map(cfg)
    recs = _thaw_records(cfg)
    from fog_readouts import agent_tracks

    decisions = p2.decisions_from_rows(rows, "trace", pmap, agent_tracks(recs))
    result = p2.thaw_front(p2.accepted_gathers(decisions), recs, pmap,
                           p2.snapshots_from_rows(rows), 3000, phase_bounds=(1000, 2000))
    assert result["unlocks"] == [{"zone": 3, "type": "CryoCrystal", "unlock_tick": 2048,
                                  "config_unlock_tick": 2048, "uptake_lag": 50}]
    assert result["median_uptake_lag"] == 50
    assert result["late_supply_from_unlocked"] == pytest.approx(0.5)
    phases = result["phases"]
    assert [(p["start"], p["end"]) for p in phases] == [(0, 999), (1000, 1999), (2000, 3000)]
    assert [p["goods_per_ktick"] for p in phases] == pytest.approx([2.0, 1.0, 3000 / 1001])
    assert [p["drain_multiplier"] for p in phases] == pytest.approx([1.1, 1.2, 1.3])
    assert [(p["lowest_buffer"], p["lowest_lane"]) for p in phases] == [
        (20.0, "power"), (5.0, "power"), (3.0, "biofilter")]
    # The episode readout uses the card's phases and finds the same unlock.
    out = p2.episode_p2_readout(cfg, recs, rows, "trace")
    assert out["thaw_front"]["unlocks"][0]["uptake_lag"] == 50
    assert out["depletion"] is None


def test_the_config_unlock_tick_stands_in_when_the_metrics_log_disagrees():
    cfg = _cfg(THAW)
    pmap = p2.p2_map(cfg)
    rows = [row(0, 2100, "gather", {"resource_type": "CryoCrystal"}, node=T_CRYO_Z3)]
    decisions = p2.decisions_from_rows(rows, "trace", pmap)
    result = p2.thaw_front(p2.accepted_gathers(decisions), None, pmap, [], 3000)
    assert result["unlocks"][0]["unlock_tick"] == 2048
    assert result["unlocks"][0]["uptake_lag"] == 52


def test_metrics_only_gathers_are_typed_where_the_zone_has_one_type():
    cfg = _cfg(THAW)
    recs = records(cfg, {
        0: [(100, 115, 1, "gather"), (115, 116, 1, "noop"), (116, 131, 1, "gather")],
        1: [(100, 115, 2, "gather")],
    }, end=200)
    out = p2.episode_p2_readout(cfg, recs, None, None)
    assert out["source"] == "metrics"
    assert out["gathers"] == 3 and out["gathers_untyped"] == 1
    assert out["supply_rate"]["thermal"] == pytest.approx(10.0)
    assert out["effective_agents"]["source"] == "metrics"
    # scientist 0 starts two gathers, scientist 1 one
    assert out["effective_agents"]["dispatch_share"] == {
        "0": pytest.approx(2 / 3), "1": pytest.approx(1 / 3)}


# --------------------------------------------------------------------------- #
# Run directory and the behavioral_readouts hook
# --------------------------------------------------------------------------- #
def _write_bin(path, recs):
    import msgpack

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        for rec in recs:
            payload = msgpack.packb(rec, use_bin_type=True)
            handle.write(struct.pack("<I", len(payload)))
            handle.write(payload)


def _run_dir(tmp_path, family):
    run = tmp_path / f"run_{family or 'none'}"
    run.mkdir()
    if family:
        (run / "manifest.json").write_text(json.dumps({"family": family}))
    cfg = _cfg(CROSS)
    summary = []
    # An LLM condition with a trace and a metrics log.
    trace = run / "llmcell" / "traces" / "llmcell_s1_a1.jsonl"
    trace.parent.mkdir(parents=True)
    rows = _depletion_rows() + [{"record_type": "step", "agent_id": -1, "tick_before": 1500,
                                 "tick_after": 1500, "action_name": "terminal_state",
                                 "terminal": True}]
    trace.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    _write_bin(run / "llmcell" / "metrics" / "llmcell_s1_a1.bin",
               records(cfg, {0: [], 1: []}, end=1500))
    summary.append({"condition_id": "llmcell", "config": str(CROSS), "seed": 1})
    # A scripted condition with a metrics log only.
    _write_bin(run / "scriptcell" / "metrics" / "scriptcell_s1_a1.bin", records(cfg, {
        0: [(100, 115, 1, "gather")], 1: [(100, 115, 4, "gather")]}, end=1500))
    summary.append({"condition_id": "scriptcell", "config": str(CROSS), "seed": 1})
    (run / "summary.jsonl").write_text("\n".join(json.dumps(r) for r in summary) + "\n")
    return run


def test_behavioral_readouts_prints_the_p2_block_for_a_p2_run_directory(tmp_path):
    run = _run_dir(tmp_path, "scalem")
    report = br.build_report(run)
    block = report["p2"]["conditions"]
    assert set(block) == {"llmcell", "scriptcell"}
    assert block["llmcell"]["aggregate"]["reassignment_lag"] == 400
    assert block["scriptcell"]["aggregate"]["n"] == 1
    assert block["scriptcell"]["episodes"][0]["source"] == "metrics"
    assert block["scriptcell"]["episodes"][0]["supply_rate"]["power"] == pytest.approx(
        1000 / 1500)
    md = br.render_markdown(report)
    assert "## P2 readouts" in md and "| llmcell |" in md
    # The existing readouts are the ones a report without the block has.
    without = br.build_report(run, p2=False)
    assert "p2" not in without
    assert {k: v for k, v in report.items() if k != "p2"} == without


def test_other_run_directories_are_unchanged(tmp_path):
    run = _run_dir(tmp_path, "fog")
    report = br.build_report(run)
    assert "p2" not in report
    assert "## P2 readouts" not in br.render_markdown(report)
    assert br.build_report(run, p2=True)["p2"]["conditions"]
    plain = _run_dir(tmp_path, None)
    assert "p2" not in br.build_report(plain)


def test_a_p2_member_config_marks_the_run_directory():
    assert p2.is_p2_run(Path("/nonexistent"), ["scalem4_1x"])
    assert not p2.is_p2_run(Path("/nonexistent"), ["econ_m133_b50_1x", "fog_r60_1x"])


def test_the_aggregate_is_the_median_over_episodes():
    eps = [{"division": {"division_score": v}, "depletion": {"reassignment_lag": lag}}
           for v, lag in ((0.2, 100), (0.4, None), (0.9, 300))]
    agg = p2.aggregate(eps)
    assert agg["n"] == 3
    assert agg["division_score"] == pytest.approx(0.4)
    assert agg["reassignment_lag"] == pytest.approx(200)
    assert agg["effective_agents"] is None
