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


@pytest.mark.local_validation
def test_research_fieldwork_requires_research_and_control_before_a_legal_win(tmp_path, monkeypatch):
    from openreward.live_record import replay
    from openreward.live_session import LiveSession
    from tools.worlds.collection import ROOT, mission_config
    from tools.worlds.policy import decide
    from tools.seat.continuous import controller_view

    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
    config = ROOT / "episodes/play/research_fieldwork.toml"
    import tomllib
    data = tomllib.loads(config.read_text())
    assert data == mission_config("research_fieldwork")
    record = tmp_path / "fieldwork.jsonl"
    game = LiveSession({"player": [0]})
    saw_locked = saw_open = saw_living_habitat = saw_research_view = False
    requests = []
    try:
        game.reset(str(config), 883, now=0., record=record)
        for index in range(1, data["max_ticks"] + 1):
            frame = game.observe("player")
            if frame["terminated"]:
                break
            obs = frame["observations"][0]
            if "thermal_focus" in obs["research_unlocked"] and not saw_research_view:
                projected = controller_view(frame, 0, game.episode_info)
                assert projected["research_unlocked"] == obs["research_unlocked"]
                saw_research_view = True
            control = next((c for c in obs["available_actions"].get("can_interact", [])
                            if c["interaction_id"] == 41), None)
            if control and not control["available"] and not saw_locked:
                assert "thermal_focus" not in obs["research_unlocked"]
                with pytest.raises(ValueError, match="not currently offered"):
                    game.submit("player", 0, "interact", {"interaction_id": 41}, "locked")
                saw_locked = True
            crossing = next((r for r in obs["visible_routes"]
                             if {r["zone_a"], r["zone_b"]} == {107, 114}), None)
            if crossing and crossing["traversable"]:
                assert "thermal_focus" in obs["research_unlocked"]
                assert "interact" in requests
                saw_open = True
            for zone in obs["visible_zones"]:
                if zone["zone_id"] == 121 and zone["thaw_level"] >= .5:
                    saw_living_habitat = True
            progress = obs.get("scenario_item_progress", [])
            if progress and all(g["delivered"] >= g["required"] for g in progress) and saw_research_view:
                # Keep every remaining simulation tick and its replay record,
                # without repeatedly inspecting completed field mechanics.
                game.pump(now=data["max_ticks"] / 30. + .00001, max_ticks=data["max_ticks"])
                break
            call = decide("research_fieldwork", frame, game.episode_info)
            if call:
                game.submit("player", 0, *call, str(index))
                requests.append(call[0])
            game.pump(now=index / 30. + .00001, max_ticks=1)
        result = game.observe("player")["result"]
        assert result["outcome"] == "win"
        assert all(goal["met"] for goal in result["scenario_results"])
    finally:
        game.close()
    assert saw_locked and saw_open and saw_living_habitat and saw_research_view
    assert requests.index("deposit") < requests.index("interact")
    assert replay(record)["replay"] == "passed"
