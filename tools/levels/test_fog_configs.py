"""The P1 fog family (docs/reboot/p1_design.md section 3.6, WP2).

Checks that the committed members and schedule copies match their
construction, that each member differs from econ_m133_b50_1x only where the
spec allows, that the static verdict and the do-nothing death tick did not
move, and that dp_replay maps resource nodes from the config and not from what
its scientists see.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

import pytest

from tools.levels import fog_configs as fog
from tools.levels.phase3_axis_configs import structural_differences

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "tools", ROOT / "tools" / "baselines"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import config_feasibility as cf  # noqa: E402
import dp_replay_agent  # noqa: E402

MEMBER_NAMES = tuple(fog.MEMBERS)


def test_committed_members_match_the_construction():
    names = {path.name for path in fog.verify()}
    assert names == {f"{n}.toml" for n in MEMBER_NAMES} | {
        f"schedule_{n}_exhaustive.json" for n in MEMBER_NAMES
    }


def test_members_and_ranges_are_the_spec_table():
    assert fog.MEMBERS == {
        "fog_open_1x": 10000.0,
        "fog_r140_1x": 140.0,
        "fog_r100_1x": 100.0,
        "fog_r60_1x": 60.0,
    }


def _allowed(path: str) -> bool:
    return any(
        path == f"$.{key}" or path.startswith(f"$.{key}.")
        for key in fog.CHANGED_KEYS
    )


@pytest.mark.parametrize("name", MEMBER_NAMES)
def test_member_differs_from_base_only_in_perception_and_bandwidth(name):
    base = fog.load_config(fog.BASE_CONFIG)
    member = fog.load_config(fog.config_path(name))
    differences = structural_differences(base, member)
    assert differences, name
    stray = [d for d in differences if not _allowed(d.split(":", 1)[0])]
    assert stray == [], stray
    agents = member["agents"]
    assert agents["perception_range"] == fog.MEMBERS[name]
    assert agents["bandwidth"] == {
        "max": 10, "refill_per_tick": 1, "refill_every_ticks": 10,
    }
    if name == "fog_open_1x":
        assert "perception_noise_range" not in agents
    else:
        assert agents["perception_noise_range"] == 10000.0


@pytest.mark.parametrize("name", MEMBER_NAMES)
def test_schedule_copy_differs_from_source_in_config_only(name):
    source_bytes = fog.BASE_SCHEDULE.read_bytes()
    copy_bytes = fog.schedule_path(name).read_bytes()
    source = json.loads(source_bytes)
    copied = json.loads(copy_bytes)
    assert copied["config"] == f"episodes/{name}.toml"
    assert {k: v for k, v in copied.items() if k != "config"} == {
        k: v for k, v in source.items() if k != "config"
    }
    assert copy_bytes == source_bytes.replace(
        b'"config": "episodes/econ_m133_b50_1x.toml"',
        f'"config": "episodes/{name}.toml"'.encode(),
    )


@pytest.mark.parametrize("name", MEMBER_NAMES)
def test_static_verdict_and_do_nothing_death_tick_are_the_base_ones(name):
    # Section 3.6 step 5. Recorded 2026-09-23 on econ_m133_b50_1x: feasible,
    # max_agents 1.07, power offline at tick 3048 and the loss at 4011.
    base = cf.analyze_episode(cf.load_episode(fog.BASE_CONFIG))
    member = cf.analyze_episode(cf.load_episode(fog.config_path(name)))
    assert member.verdict == base.verdict == "feasible"
    assert (member.max_total_steady_state_agents_required
            == base.max_total_steady_state_agents_required)
    assert round(member.max_total_steady_state_agents_required, 2) == 1.07
    assert member.do_nothing_report == base.do_nothing_report
    assert member.do_nothing_report.power_depletion_tick == 3048
    assert member.do_nothing_report.time_to_loss_tick == 4011


def test_verifier_rejects_recipe_drift(tmp_path):
    fog.generate(tmp_path, tmp_path)
    fog.verify(tmp_path, tmp_path)
    path = tmp_path / "fog_r60_1x.toml"
    path.write_text(path.read_text().replace(
        "perception_range = 60.0", "perception_range = 70.0"))
    with pytest.raises(fog.VerificationError, match="differs from its recipe"):
        fog.verify(tmp_path, tmp_path)


def test_verifier_rejects_a_schedule_that_is_not_a_byte_copy(tmp_path):
    fog.generate(tmp_path, tmp_path)
    path = tmp_path / "schedule_fog_r100_1x_exhaustive.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(fog.VerificationError, match="not a byte copy"):
        fog.verify(tmp_path, tmp_path)


def test_verifier_rejects_a_foreign_key(tmp_path):
    fog.generate(tmp_path, tmp_path)
    path = tmp_path / "fog_open_1x.toml"
    path.write_text(path.read_text().replace(
        "count = 2", "count = 2\nperception_noise_range = 10000.0", 1))
    with pytest.raises(fog.VerificationError, match="unexpected"):
        fog.verify(tmp_path, tmp_path)


def _record(**overrides):
    base = {
        "outcome": "win", "survival_ticks": 18000,
        "metrics_sha256_nowall": "m", "metrics_records_hashed": 18000,
        "episode_score_sha256": "s",
        "snapshot_mid_tick": 9000, "snapshot_mid_sha256": "a",
        "snapshot_final_tick": 17999, "snapshot_final_sha256": "b",
    }
    base.update(overrides)
    return base


def test_compare_witness_ignores_fogged_snapshots_only():
    reference = {"conditions": {fog.BASE_NAME: _record()}}
    record = {"conditions": {
        "fog_open_1x": _record(),
        "fog_r140_1x": _record(snapshot_mid_sha256="x"),
        "fog_r100_1x": _record(snapshot_final_sha256="y"),
        "fog_r60_1x": _record(snapshot_mid_sha256="x", snapshot_final_sha256="y"),
    }}
    problems, notes = fog.compare_witness(record, reference)
    assert problems == []
    assert len(notes) == 3

    record["conditions"]["fog_open_1x"] = _record(snapshot_final_sha256="y")
    record["conditions"]["fog_r60_1x"] = _record(episode_score_sha256="z")
    problems, _ = fog.compare_witness(record, reference)
    assert len(problems) == 2
    assert problems[0].startswith("fog_open_1x: snapshot_final_sha256")
    assert problems[1].startswith("fog_r60_1x: episode_score_sha256")


def test_compare_witness_cli_annotates_only_a_passing_record(tmp_path):
    reference = tmp_path / "ref.json"
    reference.write_text(json.dumps({"conditions": {fog.BASE_NAME: _record()}}))
    record = tmp_path / "fog.json"
    good = {"conditions": {n: _record() for n in MEMBER_NAMES}}
    record.write_text(json.dumps(good))
    argv = ["--compare-witness", str(record), "--reference", str(reference),
            "--annotate"]
    with contextlib.redirect_stdout(io.StringIO()):
        assert fog.main(argv) == 0
    statement = json.loads(record.read_text())["statement"]
    assert "differ from those by design" in statement
    bad = {"conditions": {n: _record(survival_ticks=1) for n in MEMBER_NAMES}}
    record.write_text(json.dumps(bad))
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        assert fog.main(argv) == 1
    assert "statement" not in json.loads(record.read_text())


# --------------------------------------------------------------------------- #
# dp_replay: the node map comes from the config
# --------------------------------------------------------------------------- #

def _raw(name):
    return fog.load_config(fog.config_path(name))


def test_config_node_id_map_follows_spawn_order():
    # Zones 0-6, routes 0-6 and two agents: ids start at 7, in TOML order.
    mapping = dp_replay_agent.config_node_id_map(_raw("fog_r60_1x"))
    assert mapping == {f"config:{i}": 7 + i for i in range(8)}


def test_config_node_id_map_matches_the_dp_node_names():
    episode = cf.load_episode(fog.config_path("fog_r60_1x"))
    mapping = dp_replay_agent.config_node_id_map(_raw("fog_r60_1x"))
    assert set(mapping) == {node.node_id for node in episode.resources}


def test_config_node_id_map_skips_types_the_sim_skips():
    raw = {
        "map": {"zones": [{"zone_id": 0}, {"zone_id": 9}],
                "routes": [{"route_id": 3}]},
        "agents": {"count": 4},
        "resources": [
            {"resource_type": "cryo_crystal"},
            {"resource_type": "unobtainium"},
            {"resource_type": "geothermal_ore"},
        ],
    }
    assert dp_replay_agent.config_node_id_map(raw) == {
        "config:0": 10, "config:2": 11,
    }


class _NoPeeking(dict):
    def get(self, key, default=None):
        if key == "visible_resources":
            raise AssertionError("the node map read visible_resources")
        return super().get(key, default)


def test_update_node_id_map_never_reads_observations_for_config_nodes():
    episode = cf.load_episode(fog.config_path("fog_r60_1x"))
    dp_nodes = {node.node_id: node for node in episode.resources}
    mapping = dp_replay_agent.config_node_id_map(_raw("fog_r60_1x"))
    before = dict(mapping)
    dp_replay_agent.update_node_id_map(
        mapping, dp_nodes, {0: _NoPeeking(tick=5), 1: _NoPeeking(tick=5)})
    assert mapping == before


def test_update_node_id_map_matches_a_disaster_node_on_sight():
    episode = cf.load_episode(fog.config_path("fog_r60_1x"))
    dp_nodes = {node.node_id: node for node in episode.resources}
    boom = cf.ResourceNode(
        node_id="resource_boom:d1:3", zone_id=3, resource_type="cryo_crystal",
        quantity_max=10.0, quality=0.5, regen_rate=0.0,
        requires_thaw_level=0.0, degrade_at_thaw_level=None,
        harvest_noise=2.0,
    )
    dp_nodes[boom.node_id] = boom
    mapping = dp_replay_agent.config_node_id_map(_raw("fog_r60_1x"))
    dp_replay_agent._zone_pos_for_node._zone_positions = {3: (90.0, 30.0)}
    obs = {"visible_resources": [
        # A config node the map already knows is never re-matched.
        {"node_id": 10, "resource_type": "CryoCrystal",
         "position": {"x": 90.0, "y": 30.0}},
        {"node_id": 40, "resource_type": "CryoCrystal",
         "position": {"x": 90.0, "y": 30.0}},
    ]}
    dp_replay_agent.update_node_id_map(mapping, dp_nodes, {0: obs})
    assert mapping["resource_boom:d1:3"] == 40
    assert mapping["config:3"] == 10


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


@pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)
def test_config_node_id_map_matches_the_ids_the_sim_reports(tmp_path):
    """On the full-vision twin every node is visible from tick 0, so the ids
    the sim reports can be checked against the config-derived map."""
    trace = tmp_path / "dp.jsonl"
    with contextlib.redirect_stdout(io.StringIO()):
        dp_replay_agent.run(
            "fog_open_1x", 60, 20, realtime=False, seed=1, synchronous=True,
            schedule_path=fog.schedule_path("fog_open_1x"),
            jsonl_log=str(trace), action_interval_ticks=1,
            divergence_policy="report",
        )
    raw = _raw("fog_open_1x")
    zone_at = {
        (z["position"]["x"], z["position"]["y"]): z["zone_id"]
        for z in raw["map"]["zones"]
    }
    wire = {"GeothermalOre": "geothermal_ore", "CryoCrystal": "cryo_crystal",
            "XenofloraSample": "xenoflora_sample"}
    by_site = {
        (r["zone_id"], r["resource_type"]): f"config:{i}"
        for i, r in enumerate(raw["resources"])
    }
    mapping = dp_replay_agent.config_node_id_map(raw)
    seen = {}
    for line in trace.read_text().splitlines():
        for node in json.loads(line).get("visible_resources") or []:
            pos = node["position"]
            site = (zone_at[(pos["x"], pos["y"])], wire[node["resource_type"]])
            seen[by_site[site]] = node["node_id"]
    assert seen == mapping
