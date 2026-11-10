"""A scenario with end_on_success ends at the tick its goal is met.

One scientist gathers, processes and delivers the single FuelRod that the
delivery example asks for. With the flag the episode ends with a win at the
delivery tick; without it the same play is judged at max_ticks.
"""

from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.live_session import LiveSession
from tools.worlds.policy import decide

ROOT = Path(__file__).resolve().parents[2]
MAX_TICKS = 300


def play(tmp_path, name, *, end_on_success, max_ticks):
    """Play the delivery episode. Return the tick the delivery was first
    observed at and the final frame."""
    text = (ROOT / "episodes/deliver_goods_dev.toml").read_text()
    changed = text.replace("max_ticks = 10\n", f"max_ticks = {max_ticks}\n", 1)
    assert changed != text
    if end_on_success:
        text, changed = changed, changed.replace("[scenario]\n", "[scenario]\nend_on_success = true\n", 1)
        assert changed != text
    config = tmp_path / f"{name}.toml"
    config.write_text(changed)
    game = LiveSession({"player": [0]})
    delivered_tick = None
    try:
        game.reset(str(config), 42, now=0.)
        for index in range(1, max_ticks + 2):
            frame = game.observe("player")
            goal = frame["observations"][0]["scenario_item_progress"][0]
            if delivered_tick is None and goal["delivered"] >= goal["required"]:
                delivered_tick = frame["tick"]
            if frame["terminated"]:
                return delivered_tick, frame
            call = decide("deliver_goods", frame, game.episode_info)
            if call:
                game.submit("player", 0, *call, str(index))
            game.pump(now=index / 30. + .00001, max_ticks=1)
        pytest.fail("the episode did not end by max_ticks")
    finally:
        game.close()


def test_end_on_success_ends_at_the_delivery_tick_with_a_win(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    delivered_tick, final = play(tmp_path, "early", end_on_success=True, max_ticks=MAX_TICKS)
    assert delivered_tick is not None and delivered_tick < MAX_TICKS
    assert final["tick"] == delivered_tick
    result = final["result"]
    assert result["outcome"] == "win"
    assert result["survival_ticks"] == delivered_tick
    assert [goal["met"] for goal in result["scenario_results"]] == [True]

    # The default is unchanged: the same play runs on to max_ticks.
    deadline = delivered_tick + 5
    same_tick, final = play(tmp_path, "deadline", end_on_success=False, max_ticks=deadline)
    assert same_tick == delivered_tick
    assert final["tick"] == deadline
    assert final["result"]["outcome"] == "win"
    assert final["result"]["survival_ticks"] == deadline
