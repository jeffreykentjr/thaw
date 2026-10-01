"""The public sim command can load a creator-supplied Lua rule file."""

from __future__ import annotations

from pathlib import Path
import shlex

import pytest
import toml

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat


def _sim_binary_available() -> bool:
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def _xenoflora_rates() -> dict[int, float]:
    with ThawMultiSeat() as env:
        turn = env.reset("route_phased", seed=7)
        visible = turn.observations[0]["visible_resources"]
        return {
            item["node_id"]: item["regen_rate"]
            for item in visible
            if item["resource_type"].lower() == "xenoflorasample"
        }


@requires_sim
def test_creator_lua_changes_observed_xenoflora_regrowth(monkeypatch):
    monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
    vanilla = _xenoflora_rates()
    script = (
        Path(__file__).resolve().parents[1]
        / "thaw-sim"
        / "content"
        / "lua_xenoflora_regrowth.lua"
    )
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--lua-mod {shlex.quote(str(script))}")
    scripted = _xenoflora_rates()

    assert vanilla
    assert set(scripted) == set(vanilla)
    assert all(rate in {2.0, 3.0} for rate in scripted.values())
    assert all(scripted[node_id] != vanilla[node_id] for node_id in vanilla)


def _process_cryo(tmp_path: Path, monkeypatch, script: Path | None) -> tuple[float, int]:
    root = Path(__file__).resolve().parents[1]
    config = toml.load(root / "episodes/level0_1x.toml")
    config["resources"] = [{
        "zone_id": 0,
        "resource_type": "cryo_crystal",
        "quantity_max": 20.0,
        "quality": 0.3,
        "regen_rate": 0.0,
        "requires_thaw_level": 0.0,
        "harvest_noise": 1.0,
    }]
    config["agents"]["count"] = 1
    config["params"]["gather_duration"] = 1
    config["params"]["process_duration"] = 1
    episode = tmp_path / "cryo_quality.toml"
    episode.write_text(toml.dumps(config))
    if script is None:
        monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
    else:
        monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--lua-mod {shlex.quote(str(script))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        node_id = next(row["node_id"] for row in
                       state.observations[0]["available_actions"]["can_gather"]
                       if row["resource_type"] == "CryoCrystal")
        state = env.step({0: {"Gather": {"resource_node": node_id}}})
        for _ in range(4):
            raw = next((slot for slot in state.observations[0]["self_state"]["inventory"]
                        if slot["item_type"] == "CryoCrystal"), None)
            if raw is not None:
                break
            state = env.step()
        assert raw is not None
        state = env.step({0: {"Process": {
            "input_slot": raw["slot_index"], "station": 0}}})
        for _ in range(4):
            product = next((slot for slot in state.observations[0]["self_state"]["inventory"]
                            if slot["item_type"] == "FuelRod"), None)
            if product is not None:
                break
            state = env.step()
        assert product is not None
        return raw["quality"], product["quantity"]


@requires_sim
def test_creator_lua_quality_changes_processed_fuel_yield(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    script = root / "thaw-sim/content/lua_high_grade_cryo.lua"
    baseline_quality, baseline_fuel = _process_cryo(tmp_path, monkeypatch, None)
    scripted_quality, scripted_fuel = _process_cryo(tmp_path, monkeypatch, script)

    assert baseline_quality == pytest.approx(0.3)
    assert scripted_quality == pytest.approx(1.0)
    assert baseline_fuel == 1
    assert scripted_fuel == 3
