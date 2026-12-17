"""K4 scenario resolution, admission, and same-build state replay."""

from __future__ import annotations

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

from tools.certify import CertificationError  # noqa: E402
from tools import scenario_manifest as scenario  # noqa: E402

PARENT = ROOT / "scenarios/p2_b1a.toml"
CHILD = ROOT / "scenarios/p2_b1a_short_dev.toml"


def _mini_root(tmp_path: Path) -> Path:
    root = tmp_path / "mini"
    (root / "episodes").mkdir(parents=True)
    (root / "thaw-sim/content").mkdir(parents=True)
    (root / "episodes/deplete_1x.toml").write_bytes(
        (ROOT / "episodes/deplete_1x.toml").read_bytes())
    (root / "thaw-sim/content/registry_v1.toml").write_bytes(
        (ROOT / "thaw-sim/content/registry_v1.toml").read_bytes())
    return root


def test_b1a_admission_guard_and_explicit_development_override():
    with pytest.raises(CertificationError, match="P2 B1a is not benchmark admitted"):
        scenario.resolve(PARENT)
    parent = scenario.resolve(PARENT, allow_unadmitted_dev=True)
    assert parent["card_status"] == "matched"
    assert parent["benchmark_admitted"] is False
    assert parent["development_override"] is True
    assert parent["config"] == tomllib.loads((ROOT / "episodes/deplete_1x.toml").read_text())
    sources = parent["sources"]
    assert sources["manifests"][0]["path"] == "scenarios/p2_b1a.toml"
    assert sources["episode"]["sha256"] == hashlib.sha256(
        (ROOT / "episodes/deplete_1x.toml").read_bytes()).hexdigest()
    assert len(sources["certification_card"]["sha256"]) == 64


def test_parent_child_precedence_hash_and_card_boundary(tmp_path):
    inherited = scenario.resolve(CHILD, allow_unadmitted_dev=True)
    mini = _mini_root(tmp_path)
    flat = mini / "flat.toml"
    flat.write_text('schema_version = 1\nid = "flat"\n'
                    'episode = "episodes/deplete_1x.toml"\n'
                    '[overrides]\nmax_ticks = 60\nplague_tick = 30\n')
    direct = scenario.resolve(flat, root=mini, allow_unadmitted_dev=True)
    assert inherited["config"] == direct["config"]
    assert inherited["config_sha256"] == direct["config_sha256"]
    assert inherited["card_status"] == "effective_config_differs_from_card"
    assert inherited["config"]["seed"] == 42
    assert inherited["config"]["disasters"][0]["trigger"]["tick"] == 30
    with pytest.raises(CertificationError, match="not benchmark admitted"):
        scenario.resolve(CHILD)
    output = tmp_path / "resolved.toml"
    scenario.materialize(inherited, output)
    assert tomllib.loads(output.read_text()) == inherited["config"]


def test_child_override_wins_and_seed_changes_hash(tmp_path):
    mini = _mini_root(tmp_path)
    parent = mini / "parent.toml"
    parent.write_text('schema_version = 1\nid = "parent"\n'
                      'episode = "episodes/deplete_1x.toml"\n'
                      '[overrides]\nmax_ticks = 80\nseed = 51\n')
    child = mini / "child.toml"
    child.write_text('schema_version = 1\nid = "child"\n'
                     'extends = "parent.toml"\n'
                     '[overrides]\nmax_ticks = 60\n')
    inherited = scenario.resolve(child, root=mini, allow_unadmitted_dev=True)
    assert inherited["config"]["max_ticks"] == 60
    assert inherited["seed"] == 51
    child.write_text('schema_version = 1\nid = "child"\n'
                     'extends = "parent.toml"\n'
                     '[overrides]\nmax_ticks = 60\nseed = 52\n')
    changed = scenario.resolve(child, root=mini, allow_unadmitted_dev=True)
    assert changed["seed"] == 52
    assert changed["config_sha256"] != inherited["config_sha256"]


def test_invalid_manifest_and_registry_references_fail(tmp_path):
    mini = _mini_root(tmp_path)
    cyclic = mini / "cycle.toml"
    cyclic.write_text('schema_version = 1\nid = "cycle"\nextends = "cycle.toml"\n')
    with pytest.raises(scenario.ScenarioError, match="cycle"):
        scenario.resolve(cyclic, root=mini, allow_unadmitted_dev=True)
    bad = mini / "bad.toml"
    bad.write_text('schema_version = 1\nid = "bad"\n'
                   'episode = "episodes/deplete_1x.toml"\n'
                   '[overrides]\nplague_tick = -1\n')
    with pytest.raises(scenario.ScenarioError, match="nonnegative"):
        scenario.resolve(bad, root=mini, allow_unadmitted_dev=True)
    bad.write_text('schema_version = 1\nid = "bad"\n'
                   'episode = "episodes/deplete_1x.toml"\n'
                   '[overrides]\nplague_enabled = "false"\n')
    with pytest.raises(scenario.ScenarioError, match="boolean"):
        scenario.resolve(bad, root=mini, allow_unadmitted_dev=True)
    outside = mini / "outside.toml"
    outside.write_text('schema_version = 1\nid = "outside"\n'
                       'extends = "../../outside.toml"\n')
    with pytest.raises(scenario.ScenarioError, match="inside the repository"):
        scenario.resolve(outside, root=mini, allow_unadmitted_dev=True)
    config = tomllib.loads((ROOT / "episodes/deplete_1x.toml").read_text())
    config["disasters"][0]["effect"]["resource_type"] = "unknown"
    with pytest.raises(scenario.ScenarioError, match="plague target"):
        scenario._validate_registered_plague(config, ROOT)


def test_cli_materializes_only_with_development_override(tmp_path):
    output = tmp_path / "episode.toml"
    command = [sys.executable, str(ROOT / "tools/scenario_manifest.py"),
               str(CHILD), "--output", str(output)]
    refused = subprocess.run(command, capture_output=True, text=True, check=False)
    assert refused.returncode == 1
    assert not output.exists()
    assert "not benchmark admitted" in json.loads(refused.stdout)["error"]
    allowed = subprocess.run([*command, "--allow-unadmitted-dev"],
                             capture_output=True, text=True, check=False)
    assert allowed.returncode == 0, allowed.stdout + allowed.stderr
    summary = json.loads(allowed.stdout)
    assert summary["benchmark_admitted"] is False
    assert summary["development_override"] is True
    assert len(summary["config_sha256"]) == 64
    assert output.is_file()


def _sim_binary() -> Path | None:
    explicit = os.environ.get("THAW_SIM_BINARY")
    candidates = [Path(explicit)] if explicit else [
        ROOT / "target/release/thaw-sim", ROOT / "target/debug/thaw-sim",
    ]
    return next((path for path in candidates if path.is_file()), None)


def _state_trace(config: Path) -> tuple[str, ...]:
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge
    from tools.engine.witness import canonical_snapshot

    sim = SimManager(str(config), tick_rate=60, realtime=False, synchronous=True)
    sim.start()
    bridge = None
    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        hashes = []
        for advance in (10, 25, 10):
            assert bridge.request_advance_ticks(advance)["status"] == "ok"
            bridge.wait_for_requested_tick(timeout=15)
            snapshot = bridge.request_snapshot()
            assert snapshot["status"] == "ok"
            hashes.append(hashlib.sha256(canonical_snapshot(snapshot["snapshot"])).hexdigest())
        return tuple(hashes)
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_parent_child_override_replays_same_state_trace(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    inherited = scenario.resolve(CHILD, allow_unadmitted_dev=True)
    mini = _mini_root(tmp_path)
    flat = mini / "flat.toml"
    flat.write_text('schema_version = 1\nid = "flat"\n'
                    'episode = "episodes/deplete_1x.toml"\n'
                    '[overrides]\nmax_ticks = 60\nplague_tick = 30\n')
    direct = scenario.resolve(flat, root=mini, allow_unadmitted_dev=True)
    assert inherited["config_sha256"] == direct["config_sha256"]
    first = tmp_path / "inherited.toml"
    second = tmp_path / "direct.toml"
    scenario.materialize(inherited, first)
    scenario.materialize(direct, second)
    trace = _state_trace(first)
    assert len(set(trace)) == 3
    assert trace == _state_trace(second)
