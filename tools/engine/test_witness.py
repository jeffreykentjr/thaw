"""Tests for the pure parts of tools/engine/witness.py: condition discovery,
the metrics hash on a synthetic log, and baseline comparison.

    python -m pytest tools/engine/test_witness.py -q
"""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

import msgpack

from tools.engine import witness


def write_metrics(path: Path, records: list[list]) -> None:
    """[u32 LE length][msgpack positional TickMetrics array] per record."""
    with path.open("wb") as handle:
        for record in records:
            payload = msgpack.packb(record)
            handle.write(struct.pack("<I", len(payload)))
            handle.write(payload)


def tick_record(tick: int, wall_ms: float, latency_us: int, health: float) -> list:
    agent = [0, "noop", 0, 1.0, 2.0, 100.0, 0.0, "clean", 0, 0, 0]
    return [tick, tick / 60.0, wall_ms, health, 0.0, [agent], 0.0, 0, 3, 2,
            0, latency_us, []]


def test_discover_conditions_reads_exhaustive_schedules(tmp_path):
    for name in ("schedule_a_1x_exhaustive.json", "schedule_b_1x_exhaustive.json",
                 "schedule_c_first_feasible.json", "notes.txt"):
        (tmp_path / name).write_text("{}")
    assert witness.discover_conditions(tmp_path) == ["a_1x", "b_1x"]


def test_repo_has_the_exhaustive_conditions():
    # The 16 conditions of the Bevy 0.18 baseline, the four P1 fog members,
    # the four P2 axis members, the ping condition, the short fauna fixture and
    # the exposure treatment fixture.
    conditions = witness.discover_conditions()
    assert len(conditions) == 27
    assert "ping_latshort_1x" in conditions
    assert "stkm2_witness_1x_dev" in conditions
    assert "latstress_1x" in conditions and "scale4_1x" in conditions
    assert {"fog_open_1x", "fog_r140_1x", "fog_r100_1x", "fog_r60_1x"} <= set(conditions)
    assert {"deplete_1x", "scalem3_1x", "scalem4_1x", "frontfog_1x"} <= set(conditions)


def test_development_witness_uses_the_base_tick_schedule_and_tolerance():
    condition = "stkm2_witness_1x_dev"
    assert witness.rlm.schedule_path(condition).name == f"schedule_{condition}_exhaustive.json"
    assert witness.rlm.overrun_tolerance_ticks(condition) == 0


def test_the_ping_condition_is_latshort_with_scripted_pings():
    """ping_latshort_1x replays latshort_1x's exhaustive schedule, round for
    round, plus the scripted pings dp_replay sends (docs/play/pings.md), on a
    config that differs only by agents.bandwidth.ping_cost."""
    import tomllib
    sys.path.insert(0, str(witness.ROOT / "tools" / "baselines"))
    import dp_replay_agent

    schedules = witness.ROOT / "episodes" / "schedules"
    ping = json.loads((schedules / "schedule_ping_latshort_1x_exhaustive.json").read_text())
    base = json.loads((schedules / "schedule_latshort_1x_exhaustive.json").read_text())
    assert ping["rounds"] == base["rounds"]
    assert ping["config"] == "episodes/ping_latshort_1x.toml"
    episodes = witness.ROOT / "episodes"
    member = tomllib.loads((episodes / "ping_latshort_1x.toml").read_text())
    twin = tomllib.loads((episodes / "latshort_1x.toml").read_text())
    assert member["agents"]["bandwidth"].pop("ping_cost") == 2
    assert member == twin
    pings = dp_replay_agent.schedule_pings(schedules / "schedule_ping_latshort_1x_exhaustive.json")
    assert [p["tick"] for p in pings] == sorted(p["tick"] for p in pings)
    first = pings[0]["action"]["SendMessage"]
    assert first["message"]["payload"]["Ping"] == {
        "kind": "look", "zone_id": 0, "position": {"x": 4.0, "y": -3.0}}
    assert first["target"] == "Broadcast"
    assert dp_replay_agent.schedule_pings(None) == []


def test_the_treatment_condition_scripts_its_quarantines():
    sys.path.insert(0, str(witness.ROOT / "tools" / "baselines"))
    import dp_replay_agent

    schedules = witness.ROOT / "episodes" / "schedules"
    filings = dp_replay_agent.schedule_quarantines(
        schedules / "schedule_exposure_treatment_1x_dev_exhaustive.json")
    assert [(q["tick"], q["agent"], q["action"]) for q in filings] == [
        (260, 2, {"Quarantine": {"target": 0}}),
        (300, 2, {"Quarantine": {"target": 1}}),
    ]
    assert dp_replay_agent.schedule_quarantines(
        schedules / "schedule_latshort_1x_exhaustive.json") == []
    assert dp_replay_agent.schedule_quarantines(None) == []


def test_witness_command_matches_certification_cell():
    cmd = witness.build_command(witness.witness_cell("scale4_1x"), witness.SEED)
    text = witness.display_command(cmd)
    assert text.startswith("python tools/baselines/dp_replay_agent.py ")
    for flag in ("--synchronous", "--no-realtime", "--seed 1",
                 "--schedule episodes/schedules/schedule_scale4_1x_exhaustive.json",
                 "--action-interval-ticks 1", "--action-interval-jitter-cv 0.0",
                 "--max-steps 40000", "--divergence-policy gate",
                 "--overrun-tolerance-ticks 12"):
        assert flag in text
    latstress = witness.display_command(witness.build_command(
        witness.witness_cell("latstress_1x"), witness.SEED))
    assert "--overrun-tolerance-ticks 0" in latstress


def test_metrics_hash_ignores_wall_clock_and_trailing_ticks(tmp_path):
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    write_metrics(a, [tick_record(t, 10.0 * t, 5, 100.0) for t in (1, 2, 3)])
    write_metrics(b, [tick_record(t, 99.0 * t, 777, 100.0) for t in (1, 2, 3, 4)])
    hash_a, hashed_a, total_a = witness.metrics_hash_nowall(a, up_to_tick=3)
    hash_b, hashed_b, total_b = witness.metrics_hash_nowall(b, up_to_tick=3)
    assert hash_a == hash_b
    assert (hashed_a, total_a, hashed_b, total_b) == (3, 3, 3, 4)


def test_metrics_hash_is_sha256_of_sorted_json_lines(tmp_path):
    path = tmp_path / "m.bin"
    write_metrics(path, [tick_record(1, 1.0, 1, 50.0)])
    digest, _, _ = witness.metrics_hash_nowall(path, up_to_tick=None)
    expected = {
        "tick": 1, "sim_time": 1 / 60.0, "base_health": 50.0,
        "throughput_rate": 0.0, "thaw_progress": 0.0, "fauna_count": 0,
        "accessible_resource_nodes": 3, "traversable_routes": 2,
        "goods_delivered_this_tick": 0, "active_disasters": [],
        "per_agent": [{
            "agent_id": 0, "action_type": "noop", "action_staleness": 0,
            "position_x": 1.0, "position_y": 2.0, "energy": 100.0,
            "exposure": 0.0, "corruption_state": "clean", "messages_sent": 0,
            "messages_received": 0, "bandwidth_used": 0,
        }],
    }
    line = json.dumps(expected, sort_keys=True).encode() + b"\n"
    assert digest == hashlib.sha256(line).hexdigest()


def test_metrics_hash_sees_a_state_change(tmp_path):
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    write_metrics(a, [tick_record(1, 0.0, 0, 100.0)])
    write_metrics(b, [tick_record(1, 0.0, 0, 99.5)])
    assert (witness.metrics_hash_nowall(a)[0]
            != witness.metrics_hash_nowall(b)[0])


def test_metrics_hash_missing_file(tmp_path):
    assert witness.metrics_hash_nowall(tmp_path / "none.bin") == (None, 0, 0)


def record(outcome="win", survival=3500, digest="aa", hashed=3500, **extra):
    base = {"outcome": outcome, "survival_ticks": survival,
            "metrics_sha256_nowall": digest, "metrics_records_hashed": hashed}
    base.update(extra)
    return base


def test_compare_passes_on_equal_compared_fields():
    baseline = {"x": record(returncode=0, command="old")}
    observed = {"x": record(returncode=0, command="new", wall_seconds=9.0)}
    assert witness.compare(baseline, observed) == []


def test_compare_lists_every_differing_condition():
    baseline = {"x": record(), "y": record(), "z": record()}
    observed = {"x": record(digest="bb"),
                "y": record(outcome="loss", survival=100),
                "z": record()}
    problems = witness.compare(baseline, observed)
    assert len(problems) == 2
    assert problems[0].startswith("x: metrics_sha256_nowall 'aa' -> 'bb'")
    assert problems[1].startswith("y: outcome 'win' -> 'loss'; survival_ticks")


def test_compare_reports_one_sided_conditions():
    problems = witness.compare({"x": record()}, {"y": record()})
    assert problems == ["x: in the baseline, not replayed",
                        "y: replayed, not in the baseline"]


def test_agreed_needs_two_matching_replays():
    assert witness.agreed([record(digest="a")]) is None
    assert witness.agreed([record(digest="a"), record(digest="b")]) is None
    settled = witness.agreed([record(digest="a"), record(digest="b"),
                              record(digest="b", wall_seconds=1.0)])
    assert settled["metrics_sha256_nowall"] == "b"


def test_parse_conditions():
    assert witness.parse_conditions(None) is None
    assert witness.parse_conditions("a_1x, b_1x c_1x") == ["a_1x", "b_1x", "c_1x"]


# -- Score and snapshot fields --


def score_result(**changes):
    result = {
        "outcome": "win", "mode": "endurance", "survival_ticks": 3500,
        "extraction_completion": None, "peak_throughput": 8.0,
        "mean_throughput": 1.98, "throughput_stability": 1.28,
        "total_messages_sent": 0, "total_energy_spent": 1228.29,
        "communication_efficiency": 0.0, "energy_efficiency": 0.094,
        "action_staleness_mean": 28.5, "decision_latency_p50": 683333.3,
        "decision_latency_p95": 4483333.0, "decision_latency_p99": 5833499.6,
        "adaptation_events": [], "corruption_events": [],
        "scenario_results": None,
        # Harness fields around the score.
        "steps": 413, "total_reward": 54.0,
        "gate": {"missed_boundary_redraws": 0, "jitter_seed": 1},
        "tick_rate": 60.0,
    }
    result.update(changes)
    return result


def test_score_hash_ignores_timing_and_harness_fields():
    base = witness.score_hash(score_result())
    assert base is not None
    assert witness.score_hash(score_result(
        action_staleness_mean=1.0, decision_latency_p50=1.0,
        decision_latency_p95=2.0, decision_latency_p99=3.0,
        steps=9, total_reward=0.0, gate={"missed_boundary_redraws": 7},
        tick_rate=30.0,
    )) == base


def test_score_hash_sees_a_score_change():
    base = witness.score_hash(score_result())
    assert witness.score_hash(score_result(total_energy_spent=1228.3)) != base
    assert witness.score_hash(score_result(mean_throughput=2.0)) != base
    assert witness.score_hash(score_result(corruption_events=[{"t": 1}])) != base


def test_score_hash_without_a_score():
    assert witness.score_hash(None) is None
    assert witness.score_hash({"outcome": "incomplete", "steps": 3}) is None


def world(entity_base, *, protocol="0.6.0", fingerprint=1, fauna_target="agent",
          resource_order=("a", "b")):
    """A small snapshot in the sim's layout with entity ids from entity_base."""
    zone = entity_base + 1
    agent = entity_base + 2
    fauna = entity_base + 3
    target = {"agent": agent, "gone": entity_base + 99, None: None}[fauna_target]
    resources = {"tick": 10, "counters": {}}
    for key in resource_order:
        resources["counters"][key] = 1
    return {
        "format_version": 1, "protocol_version": protocol,
        "config_fingerprint": fingerprint, "seed": 1, "tick": 10,
        "archetype_order": ["Zone", "Agent", "Fauna"],
        "resources": resources,
        "entities": {
            "zones": [{"entity": zone, "components": {"zone_id": 0}}],
            "agents": [{"entity": agent, "components": {"agent_id": 0}}],
            "acting_agents": [],
            "fauna": [{"entity": fauna,
                       "components": {"fauna_id": 0, "target": target}}],
        },
    }


def canonical(snapshot: dict) -> bytes:
    return witness.canonical_snapshot(msgpack.packb(snapshot))


def test_canonical_snapshot_ignores_entity_ids_headers_and_map_order():
    base = canonical(world(1000))
    assert canonical(world(5000)) == base
    assert canonical(world(1000, protocol="0.7.0", fingerprint=2)) == base
    assert canonical(world(1000, resource_order=("b", "a"))) == base
    decoded = msgpack.unpackb(base, raw=False, strict_map_key=False)
    assert set(decoded) == {"seed", "tick", "archetype_order", "resources",
                            "entities"}
    assert [e["entity"] for name in ("zones", "agents", "fauna")
            for e in decoded["entities"][name]] == [0, 1, 2]
    # The fauna's target is the agent: mapped to the agent's ordinal.
    assert decoded["entities"]["fauna"][0]["components"]["target"] == 1


def test_canonical_snapshot_sees_a_state_change():
    base = canonical(world(1000))
    changed = world(1000)
    changed["entities"]["agents"][0]["components"]["agent_id"] = 1
    assert canonical(changed) != base
    # A target outside the snapshot is numbered after the saved entities.
    gone = canonical(world(1000, fauna_target="gone"))
    assert gone != base
    decoded = msgpack.unpackb(gone, raw=False, strict_map_key=False)
    assert decoded["entities"]["fauna"][0]["components"]["target"] == 3
    assert canonical(world(1000, fauna_target=None)) != base


def test_canonical_snapshot_maps_acting_agent_targets():
    snap = world(1000)
    snap["entities"]["acting_agents"] = [{
        "entity": 1004,
        "components": [{"agent_id": 1}, {"target_entity": 1001}],
    }]
    decoded = msgpack.unpackb(canonical(snap), raw=False, strict_map_key=False)
    acting = decoded["entities"]["acting_agents"][0]
    # Shape order: zones, routes, agents, acting_agents, ..., fauna.
    assert acting["entity"] == 2
    assert acting["components"][1]["target_entity"] == 0


def test_snapshot_record(tmp_path):
    path = tmp_path / "w.snapshot"
    assert witness.snapshot_record(path) == (None, None)
    path.write_bytes(msgpack.packb(world(1000)))
    tick, digest = witness.snapshot_record(path)
    assert tick == 10
    assert digest == hashlib.sha256(canonical(world(1000))).hexdigest()


def test_snapshot_ticks_are_mid_and_last_before_terminal():
    assert witness.snapshot_ticks("latstress_1x") == (1750, 3499)
    assert witness.snapshot_ticks("econ_m120_1x") == (9000, 17999)


def test_compare_checks_optional_fields_only_when_both_have_them():
    full = record(episode_score_sha256="s", snapshot_mid_tick=5,
                  snapshot_mid_sha256="m", snapshot_final_tick=9,
                  snapshot_final_sha256="f")
    # A format 1 baseline has none of them: only the metrics fields count.
    assert witness.compare(
        {"x": record()}, {"x": dict(full, snapshot_mid_sha256="z")}) == []
    assert witness.compare({"x": full}, {"x": dict(full)}) == []
    problems = witness.compare(
        {"x": full}, {"x": dict(full, snapshot_mid_sha256="z",
                                episode_score_sha256=None)})
    assert problems == [
        "x: episode_score_sha256 's' -> None; snapshot_mid_sha256 'm' -> 'z'"
    ]


def test_agreed_includes_the_optional_fields():
    a = record(episode_score_sha256="s", snapshot_mid_sha256="m")
    b = record(episode_score_sha256="s", snapshot_mid_sha256="other")
    assert witness.agreed([a, b]) is None
    assert witness.agreed([a, b, dict(b)]) == b


def test_retries_default_to_zero():
    # Since issue #292 was fixed replays of one binary agree, so a
    # difference fails the check instead of being retried away.
    args = witness.build_parser().parse_args(["--check", "baseline.json"])
    assert args.retries == 0
    args = witness.build_parser().parse_args(
        ["--check", "baseline.json", "--retries", "2"])
    assert args.retries == 2


# -- --replay-schedule-of (P3 decision 9) --


def test_parse_replay_schedule_of():
    assert witness.parse_replay_schedule_of(None) == {}
    assert witness.parse_replay_schedule_of("a=b, c=d") == {"a": "b", "c": "d"}
    import pytest

    with pytest.raises(ValueError):
        witness.parse_replay_schedule_of("a")
    with pytest.raises(ValueError):
        witness.parse_replay_schedule_of("a=b,a=c")


def test_a_fog_member_may_replay_its_twin_and_another_economy_may_not():
    # fogm3_1x is scalem3_1x with the two fog fields
    assert witness.replay_twin_differences("fogm3_1x", "scalem3_1x") == []
    # the Tight economy is a different economy (two scientists, other drains)
    problems = witness.replay_twin_differences("econ_m133_b50_1x", "scalem3_1x")
    assert any(p.startswith("$.agents.count") for p in problems)
    import pytest

    with pytest.raises(ValueError, match="economy differs"):
        witness.replay_command("econ_m133_b50_1x", "scalem3_1x")


def test_a_leviathan_candidate_may_replay_its_twin(tmp_path, monkeypatch):
    from tools.levels import p3_fauna_configs as p3

    episodes = tmp_path / "episodes"
    episodes.mkdir()
    path = p3.write_lev_candidate((1800, 2, 2000, 14000, 2000), output_dir=episodes)
    (episodes / "scalem3_1x.toml").write_bytes((p3.EPISODES / "scalem3_1x.toml").read_bytes())
    monkeypatch.setattr(witness, "ROOT", tmp_path)
    assert witness.replay_twin_differences(path.stem, "scalem3_1x") == []
    stalkers = p3.write_stk_candidate(45, 25, output_dir=episodes)
    (episodes / "econ_m133_b50_1x.toml").write_bytes(
        (p3.EPISODES / "econ_m133_b50_1x.toml").read_bytes())
    assert witness.replay_twin_differences(stalkers.stem, "econ_m133_b50_1x") == []


def test_a_corruption_member_and_null_twin_may_replay_their_twin(tmp_path, monkeypatch):
    from tools.levels import p4_corruption_configs as p4

    episodes = tmp_path / "episodes"
    episodes.mkdir()
    member, null = p4.write_pair(p4.Rung(1.0, 1.0), output_dir=episodes)
    (episodes / "scalem3_1x.toml").write_bytes((p4.EPISODES / "scalem3_1x.toml").read_bytes())
    monkeypatch.setattr(witness, "ROOT", tmp_path)
    assert witness.replay_twin_differences(member.stem, "scalem3_1x") == []
    assert witness.replay_twin_differences(null.stem, "scalem3_1x") == []
    exposure = (episodes / "scalem3_1x.toml").read_text().replace(
        "base_rate = 0.0", "base_rate = 0.003")
    (episodes / "zz_exposure_1x.toml").write_text(exposure)
    assert witness.replay_twin_differences("zz_exposure_1x", "scalem3_1x")


def test_the_replay_command_is_the_twins_on_the_members_config():
    cmd = witness.replay_command("fogm3_1x", "scalem3_1x")
    twin = witness.build_command(witness.witness_cell("scalem3_1x"), witness.SEED)
    assert cmd[cmd.index("--config") + 1] == "fogm3_1x"
    assert cmd[cmd.index("--schedule") + 1] == twin[twin.index("--schedule") + 1]
    assert cmd[cmd.index("--schedule") + 1].endswith("schedule_scalem3_1x_exhaustive.json")
    assert (cmd[cmd.index("--overrun-tolerance-ticks") + 1]
            == twin[twin.index("--overrun-tolerance-ticks") + 1] == "12")
    assert cmd[cmd.index("--divergence-policy") + 1] == "report"
    rest = [a for i, a in enumerate(cmd)
            if i not in (cmd.index("--config") + 1, cmd.index("--divergence-policy") + 1)]
    assert rest == [a for i, a in enumerate(twin)
                    if i not in (twin.index("--config") + 1,
                                 twin.index("--divergence-policy") + 1)]


def test_main_refuses_a_twin_whose_economy_differs(capsys):
    import pytest

    import sys

    # Any executable stands in for the sim: the economy check refuses the
    # twin before a sim runs, and CI's Python job has no sim binary here.
    with pytest.raises(SystemExit):
        witness.main(["--record", "/tmp/never.json", "--conditions", "econ_m133_b50_1x",
                      "--replay-schedule-of", "econ_m133_b50_1x=scalem3_1x",
                      "--sim-binary", sys.executable])
    assert "economy" in capsys.readouterr().err
