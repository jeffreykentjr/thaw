"""The colony mission wins through offered human tools and observed ecology."""

from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.live_record import replay
from openreward.live_session import LiveSession
from tools.worlds.policy import decide

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.local_validation
def test_one_scientist_wins_beside_two_feeding_species_and_replays(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    record = tmp_path / "colony.jsonl"
    species, births, fed = set(), False, False
    game = LiveSession({"player": [0]})
    try:
        game.reset(str(ROOT / "episodes/play/living_colony.toml"), 1209, now=0., record=record)
        for index in range(1, 2401):
            frame = game.observe("player")
            observation = frame["observations"][0]
            species.update(f["fauna_type"] for f in observation["visible_fauna"])
            events = {e["event_type"] for e in observation["events"]}
            fed |= "forager_fed" in events
            births |= "forager_born" in events
            if frame["terminated"]:
                break
            call = decide("living_colony", frame, game.episode_info)
            if call:
                game.submit("player", 0, *call, str(index))
            game.pump(now=index / 30. + .00001, max_ticks=1)
        final = game.observe("player")
        assert final["terminated"] and final["result"]["outcome"] == "win"
        assert species == {"trellis_grazer", "ore_mite"}
        assert fed and births
    finally:
        game.close()
    checked = replay(record)
    assert checked["outcome"] == "win" and checked["replay"] == "passed"


def test_waiting_consumes_the_groves_finite_supply():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    game = LiveSession({"player": [0]})
    try:
        game.reset(str(ROOT / "episodes/play/living_colony.toml"), 1209, now=0.)
        for index in range(1, 901):
            game.pump(now=index / 30. + .00001, max_ticks=1)
            if index % 30 == 0:
                observation = game.observe("player")["observations"][0]
                flora = next(n for n in observation["visible_resources"]
                             if n["resource_type"] == "XenofloraSample")
                if flora["estimated_quantity"] == 0.0:
                    break
        observation = game.observe("player")["observations"][0]
        flora = next(n for n in observation["visible_resources"]
                     if n["resource_type"] == "XenofloraSample")
        assert flora["estimated_quantity"] == 0.0
        assert sum(f["fauna_type"] == "trellis_grazer"
                   for f in observation["visible_fauna"]) == 3
        assert not any(g["delivered"] for g in observation["scenario_item_progress"])
    finally:
        game.close()
