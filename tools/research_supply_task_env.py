"""Gymnasium team task for the public research-and-fuel onramp."""

from __future__ import annotations

import tempfile
from pathlib import Path

import gymnasium as gym
import toml

from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from tools import g3_two_stage_recipe as task


class ResearchSupplyTaskEnv(gym.Env):
    """Score six ordered supply stages from scientist 0's filtered wire view.

    Actions and observations use the standard numeric catalog team spaces.
    Reward is one point per verified stage. Completing all six ends the task;
    reaching the episode deadline without completion truncates it.
    """

    metadata = {"render_modes": []}

    def __init__(self, *, default_seed: int = 0):
        super().__init__()
        task.first_delivery(default_seed)
        self.default_seed = default_seed
        self._directory = tempfile.TemporaryDirectory(prefix="thaw-research-supply-gym-")
        self._config = Path(self._directory.name) / "episode.toml"
        config = task.build_episode(default_seed)
        self._config.write_text(toml.dumps(config))
        try:
            self._team = ThawCatalogTeamEnv(str(self._config), default_seed=default_seed)
        except Exception:
            self._directory.cleanup()
            raise
        self.action_space = self._team.action_space
        self.observation_space = self._team.observation_space
        self.possible_agents = self._team.possible_agents
        self._seed = default_seed
        self._deadline = config["max_ticks"]
        self._milestones = dict.fromkeys(task.STAGES)
        self._started = False
        self._done = False

    def _task_info(self, tick: int) -> dict:
        return {"tick": tick, "task_success": all(value is not None
                                                    for value in self._milestones.values()),
                "completion_tick": self._milestones["power_deposit"],
                "milestones": self._milestones.copy(),
                "first_missing_step": next((stage for stage in task.STAGES
                                            if self._milestones[stage] is None), None)}

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        if options is not None and options != {}:
            raise ValueError("reset options are unsupported")
        chosen_seed = self.default_seed if seed is None else seed
        task.first_delivery(chosen_seed)
        config = task.build_episode(chosen_seed)
        self._config.write_text(toml.dumps(config))
        observations, info = self._team.reset(seed=chosen_seed)
        self._seed = chosen_seed
        self._deadline = config["max_ticks"]
        self._milestones = dict.fromkeys(task.STAGES)
        self._started = True
        self._done = False
        return observations, self._task_info(info["tick"])

    def step(self, action):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("task has ended; call reset")
        before = self._team.filtered_seat_views[0]
        observations, _, sim_terminated, sim_truncated, info = self._team.step(action)
        after = self._team.filtered_seat_views[0]
        completed_before = sum(value is not None for value in self._milestones.values())
        task._score(before, after, self._milestones, self._seed)
        completed_after = sum(value is not None for value in self._milestones.values())
        reward = float(completed_after - completed_before)
        task_info = self._task_info(info["tick"])
        if sim_terminated or sim_truncated:
            result = info.get("team_result")
            if (not isinstance(result, dict)
                    or result.get("survival_ticks") != info["tick"]):
                raise RuntimeError("simulator end lacks an aligned terminal result")
        # An early simulator end is an episode failure, not a time limit.
        # At the deadline, an unfinished task is time limited unless the
        # simulator reports a natural loss on that same tick.
        natural_end = sim_terminated and (
            info["tick"] < self._deadline or info["team_result"]["outcome"] == "loss")
        terminated = task_info["task_success"] or natural_end
        truncated = not terminated and (sim_terminated or sim_truncated)
        self._done = terminated or truncated
        return observations, reward, terminated, truncated, task_info

    def render(self):
        return None

    def close(self):
        self._team.close()
        self._directory.cleanup()
        self._started = False
        self._done = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
