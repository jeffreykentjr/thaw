"""Playable legal-action paths from generated creator map and hazard starts."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import tomllib

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _play_generated_start(layout: str, hazard: str, output_dir: Path) -> dict:
    from tools import map_hazard_generator as g2
    from tools import seeded_world_generator as worlds
    from tools import check_g2_supply as supply
    from openreward.python_api import ThawMultiSeat

    config, report = worlds.generate("train", "creator-demo-01", layout, hazard)
    if layout == "crater" and hazard == "route_storm":
        episode = ROOT / "episodes/seeded_crater_storm_dev.toml"
        assert tomllib.loads(episode.read_text()) == config
    else:
        episode = output_dir / f"generated_{layout}_{hazard}.toml"
        episode.write_text(g2.toml.dumps(config))

    with ThawMultiSeat() as env:
        state = env.reset(str(episode.resolve()), seed=config["seed"])
        reference = supply.SupplyReference(env.episode_layout, env.outpost_location)
        slowed_routes_seen = set()
        while state.tick < 1800 and not state.terminated and reference.phase != "done":
            slowed_routes_seen.update(
                route["route_id"] for route in
                state.observations[0].get("visible_routes", [])
                if route.get("movement_speed_multiplier", 1.0) < 1.0)
            command = reference.observe(state.observations[0])
            state = env.step({0: command} if command else None)
        assert reference.phase == "done", {
            "layout": layout, "hazard": hazard,
            "phase": reference.phase, "tick": state.tick, "report": report,
        }
        assert reference.buffer_after > reference.buffer_before
        if hazard == "route_storm":
            assert reference.deposit_tick < report["hazard"]["end_tick"]
            assert set(report["hazard"]["route_ids"]) <= reference.navigation.routes_seen
            assert set(report["hazard"]["route_ids"]) <= slowed_routes_seen
    return {"layout": layout, "hazard": hazard, "deposit_tick": reference.deposit_tick}


def test_all_generated_layout_hazard_starts_complete_legal_supply_trips(
        tmp_path, monkeypatch):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))

    combinations = [(layout, hazard) for layout in ("crater", "ridge")
                    for hazard in ("plague", "route_storm")]
    output_dirs = [tmp_path / f"{layout}_{hazard}" for layout, hazard in combinations]
    for output_dir in output_dirs:
        output_dir.mkdir()
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(_play_generated_start, layout, hazard, output_dir)
                   for (layout, hazard), output_dir in zip(combinations, output_dirs)]
        for (layout, hazard), future in zip(combinations, futures):
            result = future.result()
            assert result["layout"] == layout
            assert result["hazard"] == hazard
