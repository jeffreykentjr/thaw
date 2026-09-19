"""ThawEnvironment rejections that send no sim command carry metadata naming
the failed_precondition and its text (harness_fixes_2026_09_10, defect 2)."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openreward.server import GatherParams, MoveParams, ThawEnvironment  # noqa: E402


class _Bridge:
    def __init__(self, obs):
        self._obs = obs

    def get_latest_observation(self, agent_id):
        return self._obs


def _env(can_gather):
    env = ThawEnvironment.__new__(ThawEnvironment)
    ThawEnvironment.__init__(env, task_spec={})
    env._agent_count = 2
    env.bridge = _Bridge({
        "tick": 982,
        "self_state": {"current_zone": 0, "location": {"kind": "in_zone", "zone_id": 0}},
        "available_actions": {"can_gather": can_gather},
    })
    env.episode_info = {"zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
                        "routes": []}
    return env


def test_no_match_gather_is_a_failed_precondition_with_detail():
    env = _env(can_gather=[])
    out = asyncio.run(env.gather(GatherParams(agent_id=0, resource_type="CryoCrystal")))
    text = out.blocks[0].text
    assert text.startswith("No CryoCrystal node available to agent 0")
    assert out.reward == -0.01 and out.finished is False
    meta = out.metadata
    assert meta["action_result"] == "failed_precondition"
    assert meta["action_type"] == "gather"
    assert meta["acting_agent_id"] == 0
    assert meta["detail"] == text
    assert "tick_after" not in meta
    assert env.command_history()[-1][2].startswith("gather(CryoCrystal) -> no_match")


def test_invalid_move_target_is_a_failed_precondition_with_detail():
    env = _env(can_gather=[])
    out = asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=99)))
    text = out.blocks[0].text
    assert text.startswith("Invalid move target:")
    assert out.reward == -0.01
    assert out.metadata["action_result"] == "failed_precondition"
    assert out.metadata["action_type"] == "move_to"
    assert out.metadata["detail"] == text
