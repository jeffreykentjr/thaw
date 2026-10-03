"""Generated layouts load as connected worlds with arbitrary zone labels."""

from pathlib import Path

import pytest
import toml

from tools.worlds.generate import generate
from openreward.python_api import ThawMultiSeat
from openreward import sim_manager


@pytest.mark.parametrize("count", [5, 12, 24, 40])
@pytest.mark.parametrize("layout", ["basin", "ridge", "valley"])
def test_connected_repeatable_layouts_do_not_treat_ids_as_indices(count, layout):
    ids = [17 + i * 11 for i in range(count)]
    config = generate(751, zones=count, layout=layout, zone_ids=ids)
    assert config == generate(751, zones=count, layout=layout, zone_ids=ids)
    assert config != generate(752, zones=count, layout=layout, zone_ids=ids)
    assert config["outpost"]["zone_id"] == 17
    edges = config["map"]["routes"]
    reached = {17}
    while True:
        old = reached.copy()
        for route in edges:
            if route["zone_a"] in reached or route["zone_b"] in reached:
                reached.update([route["zone_a"], route["zone_b"]])
        if old == reached:
            break
    assert reached == set(ids)
    assert len(edges) <= 256
    assert {r["resource_type"] for r in config["resources"]} == {
        "geothermal_ore", "cryo_crystal", "xenoflora_sample"}
    assert all(r["zone_id"] in reached for r in config["resources"])


@pytest.mark.parametrize("count", [5, 12, 24, 40])
def test_simulator_registers_every_noncontiguous_zone(tmp_path: Path, count):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    ids = [9 + 7 * i for i in range(count)]
    config = generate(841, zones=count, zone_ids=ids)
    path = tmp_path / "world.toml"
    path.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        state = env.reset(str(path), seed=841)
        assert {z["zone_id"] for z in env.episode_info["zones"]} == set(ids)
        assert all(o["self_state"]["current_zone"] == 9 for o in state.observations.values())


def test_unsupported_capacity_and_invalid_ids_are_rejected():
    with pytest.raises(ValueError, match="128"):
        generate(42, zones=129)
    with pytest.raises(ValueError, match="unique"):
        generate(42, zones=3, zone_ids=[1, 1, 3])
