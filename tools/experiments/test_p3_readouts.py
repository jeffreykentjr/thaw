"""P3 readouts (tools/experiments/p3_readouts.py) on hand-built episodes with
known answers, and the P3 hook in behavioral_readouts.py.

The map is fixtures/p3/lev_map.toml (a stalker den in zone 1, leviathans in
zone 3, the far cryo zone 4 behind it). The fauna logs are hand-written in
the section 5.3 format: fauna_joint.jsonl (a leviathan repelled with a
40-tick arrival spread after a wasted solo repel, then one that departs),
fauna_threat.jsonl (a hunt that ends without a strike, a strike followed by
a 12-tick reaction, an exhaustion) and fauna_channel.jsonl (a short stay for
the rally uptake). Metrics logs are built tick by tick from segments; the
controller rows are scripted action log rows. No sim is started.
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
import p3_readouts as p3  # noqa: E402

FIXTURES = _HERE / "fixtures" / "p3"
MAP = FIXTURES / "lev_map.toml"


def _cfg(path=MAP):
    with Path(path).open("rb") as handle:
        return tomllib.load(handle)


def records(cfg, agents, end, energy=None):
    """Metrics records for ticks 0..end. agents: {id: [(t0, t1, where,
    action)]}, where a zone (held at its center) or (zone_a, zone_b) (moving
    from a's center at t0 toward b's, reaching it at t1). A tick no segment
    covers holds the agent at the outpost with a noop. energy(agent, tick)
    adds the energy field."""
    centers = {
        int(z["zone_id"]): (float(z["position"]["x"]), float(z["position"]["y"]))
        for z in cfg["map"]["zones"]
    }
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
            entry = {"agent_id": agent, "position_x": x, "position_y": y,
                     "action_type": action}
            if energy is not None:
                entry["energy"] = energy(agent, tick)
            per_agent.append(entry)
        out.append({"tick": tick, "per_agent": per_agent})
    return out


def act(agent, tick, action, params=None, **extra):
    """A scripted action log row (heuristic_agent.py --action-log)."""
    return {"agent_id": agent, "tick": tick, "action_name": action,
            "params": params or {}, **extra}


def lev(zone=3, fauna_id=41):
    return [{"fauna_id": fauna_id, "fauna_type": "leviathan", "zone_id": zone,
             "behavior_state": "patrolling", "apparent_target": None}]


# --------------------------------------------------------------------------- #
# The joint-action episode
# --------------------------------------------------------------------------- #
JOINT_TRACKS = {
    # Scientist 2 walks in alone, repels (wasted), goes home, then rallies.
    2: [(1000, 1050, (0, 3), "move"), (1050, 1081, 3, "repel"),
        (1081, 1130, (3, 0), "move"), (1130, 1180, 0, "noop"),
        (1180, 1240, (0, 3), "move"), (1240, 1300, 3, "repel"),
        (1300, 1400, 3, "gather")],
    # Scientists 0 and 1 rally and arrive 40 and 20 ticks before 2.
    0: [(1150, 1200, (0, 3), "move"), (1200, 1300, 3, "repel"),
        (1300, 1400, 3, "gather"),
        # Later it passes through zone 3 on its way to zone 4.
        (3200, 3250, (0, 3), "move"), (3250, 3300, (3, 4), "move"),
        (3300, 3700, 4, "gather")],
    1: [(1170, 1220, (0, 3), "move"), (1220, 1300, 3, "repel"),
        (1300, 1400, 3, "gather"),
        # A dry trip to the blocked zone during the second stay.
        (3100, 3150, (0, 3), "move"), (3150, 3160, 3, "noop"),
        (3160, 3210, (3, 0), "move")],
}


def joint_rows():
    return [
        act(0, 900, "gather", {"resource_node": 7}, resource_type="CryoCrystal",
            accepted=True),
        act(1, 950, "gather", {"resource_node": 5}, resource_type="GeothermalOre",
            accepted=True),
        act(2, 1000, "move_to", {"target_zone": 3}),
        act(2, 1050, "repel", {"zone": 3}, visible_fauna=lev()),
        act(2, 1081, "move_to", {"target_zone": 0}),
        act(1, 1100, "gather", {"resource_node": 5}, resource_type="GeothermalOre",
            accepted=True),
        act(0, 1150, "move_to", {"target_zone": 3}),
        act(1, 1170, "move_to", {"target_zone": 3}),
        act(2, 1180, "move_to", {"target_zone": 3}),
        act(0, 1190, "wait", {}, visible_fauna=lev()),
        act(0, 1200, "repel", {"zone": 3}),
        act(1, 1220, "repel", {"zone": 3}, visible_fauna=lev()),
        act(2, 1240, "repel", {"zone": 3}, visible_fauna=lev()),
        act(0, 1300, "gather", {"resource_node": 7}, resource_type="CryoCrystal",
            accepted=True),
        act(1, 1310, "gather", {"resource_node": 7}, resource_type="CryoCrystal",
            accepted=True),
        act(1, 3100, "move_to", {"target_zone": 3}),
        act(1, 3160, "move_to", {"target_zone": 0}),
        act(0, 3200, "move_to", {"target_zone": 4}),
    ]


@pytest.fixture(scope="module")
def joint():
    cfg = _cfg()
    fauna = p3.read_fauna_log(FIXTURES / "fauna_joint.jsonl")
    recs = records(cfg, JOINT_TRACKS, end=3700)
    return p3.episode_p3_readout(cfg, fauna, recs, joint_rows(), "action_log")


def test_the_fauna_log_parses_with_its_aliases():
    rows = p3.read_fauna_log(FIXTURES / "fauna_joint.jsonl")
    assert [r["event"] for r in rows].count("repel_complete") == 4
    assert {r["event"] for r in rows} >= {"spawn", "repelled", "departed"}
    repelled = next(r for r in rows if r["event"] == "repelled")
    assert repelled["contributors"] == [0, 1, 2]
    assert p3.normalize_fauna_row({"tick": 5, "event_type": "fauna_struck",
                                   "kind": "stalker", "target": 1})["kind"] == "stalker"
    assert p3.normalize_fauna_row({"event": "spawn"}) is None
    assert p3.read_fauna_log(FIXTURES / "missing.jsonl") is None


def test_arrivals_departures_repels_and_blocked_ticks(joint):
    j = joint["joint"]
    assert (j["arrivals"], j["repels"], j["departures"]) == (2, 1, 1)
    assert j["blocked_ticks"] == 270 + 600


def test_a_repel_with_a_forty_tick_arrival_spread(joint):
    first = joint["joint"]["per_arrival"][0]
    assert first["how"] == "repelled"
    assert first["repellers"] == [0, 1, 2]
    assert first["arrivals"] == {"0": 1200, "1": 1220, "2": 1240}
    assert first["arrival_spread"] == 40
    assert first["rally_latency"] == 270
    # 70 + 50 + 30 ticks in the zone at 1/3 energy per tick.
    assert first["waiting_energy_lost"] == pytest.approx(50.0)
    assert first["waiting_energy_source"] == "modeled"
    assert first["first_move_toward"] == {"0": 1150, "1": 1170, "2": 1000}
    assert first["first_repel_start"] == {"0": 1200, "1": 1220, "2": 1050}
    assert first["first_sighting"] == {"0": 1190, "1": 1220, "2": 1050}


def test_a_wasted_solo_repel(joint):
    first = joint["joint"]["per_arrival"][0]
    assert first["wasted"] == [{"agent": 2, "tick": 1080}]
    assert first["started_alone"] == 1
    assert joint["joint"]["wasted_completions"] == 1
    assert joint["joint"]["started_alone"] == 1


def test_a_departed_leviathan_wastes_nothing_it_was_not_given(joint):
    second = joint["joint"]["per_arrival"][1]
    assert second["how"] == "departed"
    assert second["rally_latency"] is None
    assert second["repellers"] == [] and second["waiting_energy_lost"] is None
    assert second["first_move_toward"]["1"] == 3100


def test_dry_trips_and_transits_are_counted_apart(joint):
    j = joint["joint"]
    assert j["dry_trips"] == 1
    assert j["dry_trip_items"] == [{"agent": 1, "tick": 3100, "zone": 3}]
    assert j["transits"] == 1


def test_the_power_lane_share_around_the_block(joint):
    share = joint["joint"]["power_share"][0]
    assert share == {"fauna_id": 41, "before": 0.5, "during": 0.0, "after": 1.0}


def test_energy_from_the_metrics_log_wins_over_the_model():
    cfg = _cfg()
    fauna = p3.read_fauna_log(FIXTURES / "fauna_joint.jsonl")

    def energy(agent, tick):
        # Half a unit per tick in the zone from each arrival.
        arrival = {0: 1200, 1: 1220, 2: 1240}[agent]
        return 100.0 - 0.5 * max(0, min(tick, 1270) - arrival) if tick >= arrival else 100.0

    recs = records(cfg, JOINT_TRACKS, end=1400, energy=energy)
    out = p3.episode_p3_readout(cfg, fauna, recs, joint_rows(), "action_log")
    first = out["joint"]["per_arrival"][0]
    assert first["waiting_energy_source"] == "metrics"
    assert first["waiting_energy_lost"] == pytest.approx(0.5 * (70 + 50 + 30))


def test_full_vision_sees_the_leviathan_on_its_spawn():
    cfg = _cfg()
    cfg["agents"]["perception_range"] = 10000.0
    fauna = p3.read_fauna_log(FIXTURES / "fauna_joint.jsonl")
    out = p3.episode_p3_readout(cfg, fauna, None, [], "action_log")
    assert out["joint"]["per_arrival"][0]["first_sighting"] == {"0": 1000, "1": 1000, "2": 1000}


def test_without_a_fauna_log_the_fauna_readouts_are_none():
    out = p3.episode_p3_readout(_cfg(), None, None, joint_rows(), "action_log")
    assert out["joint"] is None and out["threat"] is None
    assert out["fauna_log"] is False


# --------------------------------------------------------------------------- #
# The threat episode
# --------------------------------------------------------------------------- #
THREAT_TRACKS = {
    0: [(50, 100, (0, 1), "move"), (100, 190, 1, "gather"), (190, 240, (1, 0), "move")],
    1: [(100, 150, (0, 1), "move"), (150, 181, 1, "gather"), (181, 230, (1, 0), "move"),
        (350, 400, (0, 1), "move"), (400, 513, 1, "gather"), (513, 560, (1, 0), "move")],
}


def threat_rows():
    return [
        act(0, 50, "move_to", {"target_zone": 1}),
        act(1, 100, "move_to", {"target_zone": 1}),
        act(1, 181, "move_to", {"target_zone": 0}),
        act(0, 190, "move_to", {"target_zone": 0}),
        act(1, 350, "move_to", {"target_zone": 1}),
        act(1, 512, "move_to", {"target_zone": 0}),
    ]


@pytest.fixture(scope="module")
def threat():
    cfg = _cfg()
    fauna = p3.read_fauna_log(FIXTURES / "fauna_threat.jsonl")
    recs = records(cfg, THREAT_TRACKS, end=900)
    return p3.episode_p3_readout(cfg, fauna, recs, threat_rows(), "action_log")["threat"]


def test_a_strike_followed_by_a_twelve_tick_reaction(threat):
    assert threat["strikes"] == 1
    assert threat["strikes_by_kind"] == {"stalker": 1}
    assert threat["energy_lost"] == 25.0
    struck = [r for r in threat["reaction_latencies"] if r["from"] == "strike"]
    assert struck == [{"agent": 1, "from": "strike", "start": 500, "move": 512,
                       "source": "decision", "latency": 12}]


def test_a_hunt_is_timed_from_its_start_and_counts_as_a_disengagement(threat):
    hunted = [r for r in threat["reaction_latencies"] if r["from"] == "hunt"]
    assert hunted == [{"agent": 0, "from": "hunt", "start": 160, "move": 190,
                       "source": "decision", "latency": 30}]
    assert threat["hunts"] == 1
    assert threat["disengagements"] == 1
    assert threat["median_reaction_latency"] == 21


def test_exhaustion_loitering_and_pair_ups(threat):
    assert threat["ticks_exhausted"] == 137
    assert threat["ticks_exhausted_by_agent"] == {"1": 137}
    assert threat["exhausted_source"] == "fauna_log"
    # Scientist 0 holds still 90 ticks and scientist 1 113 ticks in the den
    # (threshold 60); its 31-tick visit does not count.
    assert threat["loiter_exposures"] == 2
    # Both stand in the den from 150 to 180.
    assert threat["pair_ups"] == 1


def test_exhaustion_is_read_from_energy_without_log_rows():
    cfg = _cfg()
    fauna = [r for r in p3.read_fauna_log(FIXTURES / "fauna_threat.jsonl")
             if r["event"] not in ("exhausted", "recovered")]

    def energy(agent, tick):
        if agent != 1 or tick < 700:
            return 50.0
        # Empty at 700, back above 20 at 700 + 21 ticks of 1 per tick.
        return max(0.0, float(tick - 700))

    recs = records(cfg, THREAT_TRACKS, end=900, energy=energy)
    out = p3.episode_p3_readout(cfg, fauna, recs, threat_rows(), "action_log")["threat"]
    assert out["exhausted_source"] == "metrics"
    assert out["ticks_exhausted"] == 21


def test_hunts_come_from_the_trace_when_the_log_has_none():
    views = [
        {"agent": 0, "tick": 100, "fauna_id": 7, "kind": "stalker", "zone": 1, "target": None},
        {"agent": 0, "tick": 101, "fauna_id": 7, "kind": "stalker", "zone": 1, "target": 0},
        {"agent": 0, "tick": 102, "fauna_id": 7, "kind": "stalker", "zone": 1, "target": 0},
        {"agent": 0, "tick": 140, "fauna_id": 7, "kind": "stalker", "zone": 1, "target": None},
        {"agent": 0, "tick": 170, "fauna_id": 7, "kind": "stalker", "zone": 1, "target": 0},
    ]
    assert [h["tick"] for h in p3.hunts_from_views(views)] == [101, 170]


# --------------------------------------------------------------------------- #
# Rally uptake (A1)
# --------------------------------------------------------------------------- #
def channel_rows():
    return [
        act(2, 1010, "send_message", {"to": "all", "kind": "threat", "zone": 3,
                                      "fauna_type": "leviathan"},
            message_receipt={"tick": 1011, "kind": "FaunaAlert", "status": "delivered",
                             "cost": 1, "delivered_to": [0, 1]}),
        act(2, 1012, "send_message", {"to": "all", "kind": "rally", "zone": 3,
                                      "at_tick": 1200},
            message_receipt={"tick": 1013, "kind": "Rally", "status": "delivered",
                             "cost": 2, "delivered_to": [0, 1]}),
        act(0, 1015, "wait", {}, inbox_rendered=[[2, 1011, 0], [2, 1013, 0]]),
        act(1, 1020, "wait", {}, inbox_rendered=[[2, 1011, 0], [2, 1013, 0]]),
        act(0, 1030, "move_to", {"target_zone": 3}),
        act(1, 1040, "move_to", {"target_zone": 4}),
    ]


def test_rally_uptake_beside_its_placebo():
    cfg = _cfg()
    fauna = p3.read_fauna_log(FIXTURES / "fauna_channel.jsonl")
    out = p3.episode_p3_readout(cfg, fauna, None, channel_rows(), "action_log")
    uptake = out["rally_uptake"]
    assert uptake["threat"] == {"rendered": 2, "taken_up": 1, "uptake": 0.5}
    assert uptake["rally"] == {"rendered": 2, "taken_up": 1, "uptake": 0.5}
    assert uptake["uptake"] == 0.5
    # Over the 100 ticks the leviathan held zone 3, only scientist 0's move at
    # 1030 follows a tick within 120: ticks 1000 to 1030, of 3 x 100 pairs.
    assert uptake["placebo_uptake"] == pytest.approx(31 / 300)


def test_threat_wakes_are_counted_by_reason():
    rows = [
        {"record_type": "step", "agent_id": 0, "action_name": "wake_on_threat",
         "scientist": 0, "tick": 50, "threat": "leviathan_seen", "ticks_cut": 30},
        {"record_type": "step", "agent_id": 1, "action_name": "wake_on_threat",
         "provider_extra": {"scientist": 1, "tick": 60, "threat": "targeted",
                            "ticks_cut": 5}},
    ]
    assert p3.threat_wakes(rows) == {
        "wakes": 2, "by_threat": {"leviathan_seen": 1, "targeted": 1}, "ticks_cut": 35}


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


def _run_dir(tmp_path, family, config=MAP):
    run = tmp_path / f"run_{family or 'none'}"
    run.mkdir()
    if family:
        (run / "manifest.json").write_text(json.dumps({"family": family}))
    cfg = _cfg(config)
    cond = run / "levcell"
    (cond / "actions").mkdir(parents=True)
    (cond / "actions" / "levcell_s1_a1.jsonl").write_text(
        "\n".join(json.dumps(r) for r in joint_rows()) + "\n")
    (cond / "fauna").mkdir()
    (cond / "fauna" / "levcell_s1_a1.jsonl").write_text(
        (FIXTURES / "fauna_joint.jsonl").read_text())
    _write_bin(cond / "metrics" / "levcell_s1_a1.bin", records(cfg, JOINT_TRACKS, end=3700))
    (run / "summary.jsonl").write_text(json.dumps(
        {"condition_id": "levcell", "config": str(config), "seed": 1}) + "\n")
    return run


def test_behavioral_readouts_prints_the_p3_block_for_a_p3_run_directory(tmp_path):
    run = _run_dir(tmp_path, "fauna")
    report = br.build_report(run)
    block = report["p3"]["conditions"]["levcell"]
    assert block["aggregate"]["n"] == 1
    assert block["aggregate"]["arrival_spread"] == 40
    assert block["aggregate"]["dry_trips"] == 1
    md = br.render_markdown(report)
    assert "## P3 readouts" in md and "| levcell |" in md
    without = br.build_report(run, p3=False)
    assert "p3" not in without
    assert {k: v for k, v in report.items() if k != "p3"} == without


def test_a_scheduled_fauna_config_marks_the_run_directory(tmp_path):
    run = _run_dir(tmp_path, None)
    assert "p3" in br.build_report(run)


def test_other_run_directories_are_unchanged(tmp_path):
    cfg_text = MAP.read_text().replace("natural_spawns = false", "")
    start = cfg_text.index("[[fauna.schedule]]")
    end = cfg_text.index("[params]")
    plain = tmp_path / "plain_map.toml"
    plain.write_text(cfg_text[:start] + cfg_text[end:])
    run = _run_dir(tmp_path, "fog", config=plain)
    report = br.build_report(run)
    assert "p3" not in report
    assert "## P3 readouts" not in br.render_markdown(report)
    assert p3.p3_report(run, force=True) is None
