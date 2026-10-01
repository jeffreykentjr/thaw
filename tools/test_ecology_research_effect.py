"""A research unlock boosts xenoflora recovery through season and pollution."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import toml

from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.python_api import ThawMultiSeat

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes/ecology_research_regrowth_dev.toml"


def _binary() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def _run_to(env: ThawMultiSeat, state, tick: int):
    while state.tick < tick:
        state = env.step()
    return state


def _rate(observation: dict, node_id: int) -> float:
    resource = next(row for row in observation["visible_resources"]
                    if row["node_id"] == node_id)
    return resource["regen_rate"]


def _zone_pollution(observation: dict, zone_id: int) -> float:
    zone = next(row for row in observation["visible_zones"]
                if row["zone_id"] == zone_id)
    return zone["extraction_pollution"]


def _play(path: Path, *, monkeypatch) -> tuple[float, float, dict]:
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    config = toml.loads(EPISODE.read_text())
    if path.name == "without-effect.toml":
        config["tech_tree"]["nodes"][2].pop("effects")
    path.write_text(toml.dumps(config))

    with ThawMultiSeat() as env:
        state = env.reset(str(path), seed=config["seed"])
        state = _run_to(env, state, 1)
        state = env.step({0: {"Gather": {"resource_node": 8}}})
        state = _run_to(env, state, 4)
        state = env.step({0: {"Process": {"input_slot": 0, "station": 0}}})
        state = _run_to(env, state, 7)
        state = env.step({0: {"Deposit": {"target": 0, "slot": 1}}})
        assert "xenoflora_recovery" in state.observations[0]["research_unlocked"]

        saved = env.save_snapshot()
        next_state = env.step()
        assert env.restore_snapshot(saved) == state
        assert env.step() == next_state
        state = next_state

        state = _run_to(env, state, 12)
        state = env.step({0: {"Gather": {"resource_node": 7}}})
        state = _run_to(env, state, 15)
        assert _zone_pollution(state.observations[0], 1) == pytest.approx(0.25)
        wet_season_rate = _rate(state.observations[0], 8)
        state = _run_to(env, state, 21)
        dry_season_rate = _rate(state.observations[0], 8)
        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] == "win"
        assert state.result["scenario_results"][0]["met"] is True
        return wet_season_rate, dry_season_rate, state.result


def test_research_benefit_multiplies_seasonal_pollution_adjusted_regrowth(
        tmp_path, monkeypatch):
    enabled = _play(tmp_path / "with-effect.toml", monkeypatch=monkeypatch)
    disabled = _play(tmp_path / "without-effect.toml", monkeypatch=monkeypatch)

    # At ticks 15 and 21 the seasons use factors 1.5 and 0.5. Pollution is
    # 0.25 and suppresses growth by 20 percent in both paired episodes.
    assert enabled[0] == pytest.approx(2 * disabled[0])
    assert enabled[1] == pytest.approx(2 * disabled[1])
    assert (enabled[0], disabled[0]) == pytest.approx((0.00864, 0.00432))
    assert (enabled[1], disabled[1]) == pytest.approx((0.00288, 0.00144))


def test_numeric_catalog_exposes_xenoflora_research_benefit(monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    with ThawCatalogSeatEnv(str(EPISODE)) as env:
        observation, _ = env.reset(seed=42)
        assert env.observation_space.contains(observation)
        assert observation["research_drain_system"][:3].tolist() == [0, 1, 3]
        assert observation["research_drain_multiplier"][:3].tolist() == [0.0, 0.5, 0.5]
        assert observation["research_xenoflora_regrowth_multiplier"][:3].tolist() == [
            0.0, 0.0, 2.0,
        ]
