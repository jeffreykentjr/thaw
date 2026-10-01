"""G2 generator determinism, validation, and a real sim load check."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import map_hazard_generator as g2  # noqa: E402
from tools import check_g2_gameplay as gameplay  # noqa: E402
from tools import generate_spatial_episode as spatial  # noqa: E402
from tools import check_g2_navigation as navigation  # noqa: E402
from tools import check_g2_supply as supply  # noqa: E402
from tools import seeded_world_generator as worlds  # noqa: E402


def test_named_seeds_are_reproducible_and_profiles_are_separate():
    first, report = g2.generate("train", "sample-01")
    again, repeat = g2.generate("train", "sample-01")
    heldout, heldout_report = g2.generate("heldout", "public-smoke-01")
    assert first == again and report == repeat
    assert first != heldout
    assert report["sim_seed"] != heldout_report["sim_seed"]
    assert len(first["map"]["routes"]) == 8
    assert len(heldout["map"]["routes"]) == 7
    assert report["benchmark_admitted"] is False
    assert report["certification_status"] == "development_only"
    assert heldout_report["heldout_evaluation_eligible"] is False
    assert report["check"]["status"] == "reachable"
    assert len(report["sources"]["base_episode"]["sha256"]) == 64
    assert len(report["sources"]["manifest"]["sha256"]) == 64
    assert len(report["sources"]["generator"]["sha256"]) == 64


def test_structural_check_rejects_disconnected_and_invalid_hazard():
    config, _ = g2.generate("train", "sample-02")
    disconnected = copy.deepcopy(config)
    disconnected["map"]["routes"] = [
        route for route in disconnected["map"]["routes"]
        if 6 not in (route["zone_a"], route["zone_b"])
    ]
    for index, route in enumerate(disconnected["map"]["routes"]):
        route["route_id"] = index
    with pytest.raises(g2.GeneratorError, match="unreachable zones"):
        g2.structural_check(disconnected)
    bad_hazard = copy.deepcopy(config)
    bad_hazard["disasters"][0]["effect"]["zones"] = [99]
    with pytest.raises(g2.GeneratorError, match="hazard placement"):
        g2.structural_check(bad_hazard)
    sole_supply = copy.deepcopy(config)
    sole_supply["resources"] = [node for node in sole_supply["resources"]
                                if node["resource_type"] != "cryo_crystal"
                                or node["zone_id"] == 3]
    sole_supply["disasters"][0]["effect"].update(
        resource_type="cryo_crystal", zones=[3])
    with pytest.raises(g2.GeneratorError, match="removes a reachable resource lane"):
        g2.structural_check(sole_supply)


def test_bad_seed_profile_and_manifest_are_rejected(tmp_path):
    with pytest.raises(g2.GeneratorError, match="lowercase name"):
        g2.generate("train", "UPPER")
    with pytest.raises(g2.GeneratorError, match="profile must"):
        g2.generate("evaluation", "seed-1")
    root = tmp_path / "repo"
    (root / "generators").mkdir(parents=True)
    spec = root / "generators/spec.toml"
    spec.write_text((g2.DEFAULT_SPEC).read_text().replace(
        'base_episode = "episodes/level0_1x.toml"',
        'base_episode = "../../outside.toml"'))
    with pytest.raises(g2.GeneratorError, match="inside the repository"):
        g2.load_spec(spec, root=root)
    spec.write_text((g2.DEFAULT_SPEC).read_text().replace(
        "hazard_tick_min = 3000", "hazard_tick_min = 8000"))
    with pytest.raises(g2.GeneratorError, match="invalid hazard tick bounds"):
        g2.load_spec(spec, root=root)
    spec.write_text((g2.DEFAULT_SPEC).read_text().replace(
        "schema_version = 1", "schema_version = true"))
    with pytest.raises(g2.GeneratorError, match="schema_version 1"):
        g2.load_spec(spec, root=root)
    (root / "episodes").mkdir()
    (root / "episodes/level0_1x.toml").write_bytes(
        (ROOT / "episodes/level0_1x.toml").read_bytes())
    spec.write_text((g2.DEFAULT_SPEC).read_text().replace(
        "max_route_length = 210.0", "max_route_length = 1.0"))
    with pytest.raises(g2.GeneratorError, match="cannot connect"):
        g2.generate("train", "seed-1", spec_path=spec, root=root)


def test_cli_writes_matching_config_and_source_hashes(tmp_path):
    episode = tmp_path / "generated.toml"
    report_file = tmp_path / "report.json"
    result = subprocess.run([
        sys.executable, str(ROOT / "tools/map_hazard_generator.py"),
        "--profile", "heldout", "--seed", "public-smoke-03",
        "--output", str(episode), "--report", str(report_file),
    ], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(report_file.read_text())
    config = tomllib.loads(episode.read_text())
    assert report["episode_toml_sha256"] == hashlib.sha256(episode.read_bytes()).hexdigest()
    assert report["sources"]["base_episode"]["sha256"] == hashlib.sha256(
        (ROOT / "episodes/level0_1x.toml").read_bytes()).hexdigest()
    assert report["config_sha256"] == g2._canonical_sha(
        {"schema_version": 1, "config": config})
    assert g2.structural_check(config) == report["check"]
    assert report["heldout_evaluation_eligible"] is False
    assert json.loads(result.stdout) == report
    duplicate = tmp_path / "duplicate.toml"
    duplicate_report = tmp_path / "duplicate.json"
    rerun = subprocess.run([
        sys.executable, str(ROOT / "tools/map_hazard_generator.py"),
        "--profile", "heldout", "--seed", "public-smoke-03",
        "--output", str(duplicate), "--report", str(duplicate_report),
    ], capture_output=True, text=True, check=False)
    assert rerun.returncode == 0
    assert duplicate.read_bytes() == episode.read_bytes()
    assert duplicate_report.read_bytes() == report_file.read_bytes()


@pytest.mark.parametrize("profile", ["train", "heldout"])
def test_generated_episode_loads_and_advances_in_sim(tmp_path, monkeypatch, profile):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge

    seed = "public-smoke-04" if profile == "heldout" else "sample-04"
    config, report = g2.generate(profile, seed)
    assert report["heldout_evaluation_eligible"] is False
    episode = tmp_path / "generated.toml"
    episode.write_text(g2.toml.dumps(config))
    sim = SimManager(str(episode), tick_rate=60, realtime=False, synchronous=True)
    sim.start()
    bridge = None
    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        assert bridge.request_advance_ticks(1)["status"] == "ok"
        bridge.wait_for_requested_tick(timeout=15)
        assert bridge.request_snapshot()["status"] == "ok"
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_gameplay_report_pins_seed_config_build_and_controller(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_bytes(b"pinned test build")
    calls = []

    def fake_run(command, _binary, _log, _timeout):
        calls.append(command)
        return {"outcome": "win", "survival_ticks": 18000, "wall_seconds": 0.01}

    monkeypatch.setattr(gameplay, "run_scripted", fake_run)
    report = gameplay.run_sample(binary, tmp_path / "out", ["public-smoke-train-11"],
                                 ["public-smoke-heldout-11"])
    assert len(calls) == len(report["runs"]) == 2
    assert report["assessment"]["status"] == "sample_all_win"
    assert report["heldout_evaluation_eligible"] is False
    assert report["sim_binary"]["sha256"] == hashlib.sha256(binary.read_bytes()).hexdigest()
    assert report["controller_sources"]["tools/baselines/heuristic_agent.py"] == hashlib.sha256(
        (ROOT / "tools/baselines/heuristic_agent.py").read_bytes()).hexdigest()
    assert report["measurement_sources"]["tools/check_g2_gameplay.py"] == hashlib.sha256(
        (ROOT / "tools/check_g2_gameplay.py").read_bytes()).hexdigest()
    for row in report["runs"]:
        assert row["config_sha256"] == g2.generate(row["profile"], row["named_seed"])[1][
            "config_sha256"]
        assert row["episode_toml_sha256"] == hashlib.sha256(
            Path(row["episode"]).read_bytes()).hexdigest()
        assert row["structural_check"]["status"] == "reachable"
    assert json.loads((tmp_path / "out/report.json").read_text()) == report


def test_scripted_assessment_flags_a_failed_reference_run():
    rows = [{"profile": "train", "named_seed": "sample-a", "outcome": "win"},
            {"profile": "heldout", "named_seed": "public-smoke-b", "outcome": "loss"}]
    assessment = gameplay.assess(rows)
    assert assessment["status"] == "scripted_counterexample"
    assert assessment["scripted_win_fraction"] == 0.5
    assert assessment["failed_reference_runs"] == [
        {"profile": "heldout", "named_seed": "public-smoke-b", "outcome": "loss"}]
    assert assessment["claim"] == "development_sample_only"


@pytest.mark.parametrize("profile", ["train", "heldout"])
def test_remote_spawn_generation_is_repeatable_and_checks_actual_sites(profile, tmp_path):
    config, check = spatial.generate(profile, "sample-04")
    assert (config, check) == spatial.generate(profile, "sample-04")
    assert check["spawn_zone"] != check["outpost_zone"]
    assert set(check["resource_zones"]) == {
        node["zone_id"] for node in config["resources"]}
    assert check["reachable_zones"] == len(config["map"]["zones"])
    episode = tmp_path / "remote_spawn.toml"
    result = subprocess.run([
        sys.executable, str(ROOT / "tools/generate_spatial_episode.py"),
        "--profile", profile, "--seed", "sample-04", "--output", str(episode),
    ], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert tomllib.loads(episode.read_text()) == config


def test_remote_spawn_check_rejects_real_travel_failures():
    config, _ = spatial.generate("train", "sample-04")
    absent_spawn = copy.deepcopy(config)
    absent_spawn["agents"]["spawn_zone"] = 99
    with pytest.raises(g2.GeneratorError, match="spawn zone is absent"):
        spatial.check_travel(absent_spawn, 210.0)
    misplaced_outpost = copy.deepcopy(config)
    misplaced_outpost["outpost"]["position"]["x"] = 99.0
    with pytest.raises(g2.GeneratorError, match="outpost position"):
        spatial.check_travel(misplaced_outpost, 210.0)
    missing_site = copy.deepcopy(config)
    missing_site["resources"][0]["zone_id"] = 99
    with pytest.raises(g2.GeneratorError, match="resource site has no map zone"):
        spatial.check_travel(missing_site, 210.0)
    blocked = copy.deepcopy(config)
    blocked["map"]["routes"] = [route for route in blocked["map"]["routes"]
                                if config["agents"]["spawn_zone"] not in
                                (route["zone_a"], route["zone_b"])]
    for index, route in enumerate(blocked["map"]["routes"]):
        route["route_id"] = index
    with pytest.raises(g2.GeneratorError, match="unreachable from spawn"):
        spatial.check_travel(blocked, 210.0)
    with pytest.raises(g2.GeneratorError, match="route exceeds profile"):
        spatial.check_travel(config, 100.0)


def test_generated_remote_spawn_can_travel_to_outpost_and_resource(tmp_path, monkeypatch):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    for seed in ("sample-04", "local-nav-01"):
        row = navigation.run_one("train", seed, tmp_path)
        assert row["status"] == "arrived", row
        assert row["spawn_zone"] not in (row["outpost_zone"], row["resource_zone"])
        assert row["outpost_tick"] < row["resource_tick"] < 1800
        assert row["routes_traversed"]
    control = navigation.run_noop_control("train", "sample-04", tmp_path, 30)
    assert control["start_zone"] != control["outpost_zone"]
    assert control["end_location"] == {
        "kind": "in_zone", "zone_id": control["start_zone"]}


def test_generated_remote_spawn_completes_filtered_supply_trip(tmp_path, monkeypatch):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    for seed in ("sample-04", "local-nav-02"):
        row = supply.run_one(seed, tmp_path)
        assert row["status"] == "deposited", row
        assert row["spawn_zone"] not in (row["outpost_zone"], row["resource_zone"])
        assert (row["outpost_tick"] < row["resource_tick"] < row["gather_tick"]
                < row["return_tick"] < row["process_tick"] < row["deposit_tick"] < 1800)
        assert row["raw_quantity"] > 0 and row["good_quantity"] > 0
        assert row["buffer_after"] > row["buffer_before"]
        assert row["routes_traversed"]
        config, _ = spatial.generate("train", seed)
        control = supply.run_noop_control(Path(row["episode"]), row["deposit_tick"],
                                          config["seed"])
        assert control["stop_tick"] == row["deposit_tick"]
        assert control["end_location"] == control["start_location"]
        assert control["inventory"] == []
        assert control["buffer"][row["buffer"]]["buffer"] < row["buffer_after"]


def test_navigation_reference_chooses_only_seen_resources_and_public_routes():
    layout = {
        "zones": [{"zone_id": zone, "position": {"x": float(zone * 10), "y": 0.0}}
                  for zone in range(4)],
        "routes": [{"route_id": index, "zone_a": a, "zone_b": b,
                    "initial_traversable": True}
                   for index, (a, b) in enumerate(((0, 1), (1, 2), (0, 3)))],
    }
    reference = navigation.NavigationReference(layout, {"zone_id": 0})

    def obs(tick, zone=None, route=None, resources=()):
        location = ({"kind": "in_zone", "zone_id": zone} if route is None else
                    {"kind": "on_route", "route_id": route})
        return {"tick": tick, "self_state": {"location": location},
                "visible_resources": list(resources)}

    assert reference.observe(obs(1, zone=2)) == {
        "Move": {"target": {"x": 0.0, "y": 0.0}}}
    assert reference.observe(obs(2, route=1)) is None
    assert reference.observe(obs(3, zone=1)) is None
    assert reference.observe(obs(4, route=0)) is None
    with pytest.raises(navigation.NavigationError, match="no other resource site"):
        reference.observe(obs(5, zone=0))
    assert reference.observe(obs(6, zone=0, resources=(
        {"zone_id": 2, "accessible": True, "estimated_quantity": 5},
        {"zone_id": 3, "accessible": True, "estimated_quantity": 5},
        {"zone_id": 1, "accessible": False, "estimated_quantity": 5},
    ))) == {"Move": {"target": {"x": 30.0, "y": 0.0}}}
    assert reference.observe(obs(7, route=2)) is None
    assert reference.observe(obs(8, zone=3, resources=(
        {"zone_id": 3, "accessible": True},))) is None
    assert reference.phase == "done"
    assert reference.routes_seen == {0, 1, 2}
    assert (reference.spawn_zone, reference.site_zone,
            reference.outpost_tick, reference.site_tick) == (2, 3, 6, 8)


def test_navigation_reference_rejects_unreachable_outpost():
    layout = {"zones": [{"zone_id": zone, "position": {"x": float(zone), "y": 0.0}}
                        for zone in (0, 1)], "routes": []}
    reference = navigation.NavigationReference(layout, {"zone_id": 0})
    with pytest.raises(navigation.NavigationError, match="unreachable"):
        reference.observe({"tick": 1, "self_state": {
            "location": {"kind": "in_zone", "zone_id": 1}}})


def test_structurally_valid_but_economically_infeasible_map_is_detected(
        tmp_path, monkeypatch):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    config, _ = g2.generate("train", "public-smoke-infeasible")
    for lane in ("thermal", "power", "biofilter"):
        config["outpost"][lane]["drain_rate"] = 20.0
    assert g2.structural_check(config)["status"] == "reachable"
    episode = tmp_path / "infeasible.toml"
    episode.write_text(g2.toml.dumps(config))
    log = tmp_path / "infeasible.log"
    command = [sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
               "--config", str(episode), "--seed", str(config["seed"]),
               "--tick-rate", "60", "--no-realtime", "--synchronous",
               "--max-steps", "100", "--lane-assignment", "--priority",
               "runway", "--commit-window"]
    result = gameplay.run_scripted(command, binary.resolve(), log, 30)
    assert result["outcome"] == "loss"
    assert gameplay.assess([{"profile": "train", "named_seed": "public-smoke-infeasible",
                             "outcome": result["outcome"]}])["status"] == \
        "scripted_counterexample"


def test_creator_layouts_and_hazards_are_seeded_and_connected():
    generated = {}
    for layout in ("crater", "ridge"):
        for hazard in ("plague", "route_storm"):
            config, report = worlds.generate("train", "layout-demo-01", layout, hazard)
            again, repeated_report = worlds.generate("train", "layout-demo-01", layout, hazard)
            assert (config, report) == (again, repeated_report)
            assert report["benchmark_admitted"] is False
            assert len(config["map"]["zones"]) == report["check"].get(
                "reachable_zones", report["check"].get("zones_reached"))
            if hazard == "plague":
                assert report["check"]["status"] == "reachable"
                assert not config["map"]["route_storms"]
            else:
                assert not config["disasters"]
                assert report["hazard"]["route_ids"]
                assert report["hazard"]["end_tick"] < config["max_ticks"]
            generated[(layout, hazard)] = config

    crater = generated[("crater", "plague")]
    ridge = generated[("ridge", "plague")]
    assert [zone["position"] for zone in crater["map"]["zones"]] != [
        zone["position"] for zone in ridge["map"]["zones"]]
