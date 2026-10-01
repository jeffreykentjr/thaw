"""Free verifiers v1 taskset checks against the local simulator."""

from __future__ import annotations

import asyncio
import json
import os
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest
from verifiers.v1.utils.loaders import environment_class, taskset_class

from openreward.python_api import Transition
from openreward.verifiers_team import (
    TEAM_REWARD,
    ThawEnv,
    ThawEnvConfig,
    ThawTaskset,
    ThawTasksetConfig,
    parse_commands,
    seat_views,
)

ROOT = Path(__file__).resolve().parents[1]


class ScriptedTrace:
    def __init__(self):
        self.rewards = {}
        self.info = {}

    def record_reward(self, name, value):
        self.rewards[name] = value


class ScriptedInteraction:
    def __init__(self):
        self.trace = ScriptedTrace()
        self.prompts = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def turn(self, prompt):
        self.prompts.append(prompt)
        views = json.loads(prompt.split("\n", 1)[1])
        return SimpleNamespace(last_reply=json.dumps({seat: "Noop" for seat in views}))


class ScriptedAgent:
    def __init__(self):
        self.session = ScriptedInteraction()

    def interaction(self, _task):
        return self.session


def test_v1_loader_and_action_boundaries():
    assert taskset_class("thaw_verifiers") is ThawTaskset
    assert environment_class("thaw_verifiers") is ThawEnv
    assert parse_commands('{"0":"Noop","1":"Noop"}', (0, 1)) == {
        0: "Noop", 1: "Noop",
    }
    with pytest.raises(ValueError, match="exactly these seats"):
        parse_commands('{"0":"Noop"}', (0, 1))
    with pytest.raises(ValueError, match="JSON object"):
        parse_commands("not JSON", (0, 1))
    with pytest.raises(RuntimeError, match="not aligned"):
        seat_views(Transition(2, {0: {"tick": 2}, 1: {"tick": 1}}, False, None),
                   (0, 1))


@pytest.mark.skipif(
    not any(Path(path).is_file() for path in (
        ROOT / "target/debug/thaw-sim",
        ROOT / "target/release/thaw-sim",
        Path(os.environ.get("THAW_SIM_BINARY", "/nonexistent")),
    )),
    reason="thaw-sim binary not built in this checkout",
)
def test_scripted_verifiers_episode_uses_filtered_views_and_terminal_score():
    source = (ROOT / "episodes/fog_r60_1x.toml").read_text()
    assert "max_ticks = 18000" in source
    name = f"zz_test_verifiers_{uuid.uuid4().hex}"
    config = ROOT / "episodes" / f"{name}.toml"
    config.write_text(source.replace("max_ticks = 18000", "max_ticks = 4", 1))
    try:
        task = ThawTaskset(ThawTasksetConfig(episode=name, seed=9, max_steps=4)).load()[0]
        env = ThawEnv(ThawEnvConfig(taskset={"id": "thaw_verifiers"}))
        agent = ScriptedAgent()
        asyncio.run(env.run(task, SimpleNamespace(player=agent)))
    finally:
        config.unlink(missing_ok=True)
    trace = agent.session.trace
    result = trace.info["thaw"]["team_result"]
    assert trace.rewards == {"team_outcome": TEAM_REWARD[result["outcome"]]}
    assert result["survival_ticks"] == trace.info["thaw"]["tick"] == 4
    assert len(agent.session.prompts) == 3
    for tick, prompt in enumerate(agent.session.prompts, start=1):
        views = json.loads(prompt.split("\n", 1)[1])
        assert set(views) == {"0", "1"}
        assert {view["tick"] for view in views.values()} == {tick}
        assert all(view["visible_resources"] == [] for view in views.values())
        assert all("global_state" not in view and "nodes" not in view
                   for view in views.values())
