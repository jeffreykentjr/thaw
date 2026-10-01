"""PettingZoo Parallel task for the public research-and-fuel episode."""

from __future__ import annotations

import tempfile
from pathlib import Path

import toml
from pettingzoo import ParallelEnv

from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from tools import g3_two_stage_recipe as task


class ResearchSupplyParallelEnv(ParallelEnv):
    """Give both scientists shared rewards for six verified supply stages."""

    metadata = {"name": "thaw_research_supply_parallel_v1", "render_modes": [],
                "is_parallelizable": True}

    def __init__(self, *, default_seed: int = 0):
        task.first_delivery(default_seed)
        self.default_seed = default_seed
        self._directory = tempfile.TemporaryDirectory(prefix="thaw-research-supply-pz-")
        self._config = Path(self._directory.name) / "episode.toml"
        config = task.build_episode(default_seed)
        self._config.write_text(toml.dumps(config))
        try:
            self._team = ThawCatalogParallelEnv(str(self._config),
                                                default_seed=default_seed)
        except Exception:
            self._directory.cleanup()
            raise
        self.possible_agents = self._team.possible_agents
        self.agents = []
        self.action_spaces = self._team.action_spaces
        self.observation_spaces = self._team.observation_spaces
        self._seed = default_seed
        self._deadline = config["max_ticks"]
        self._milestones = dict.fromkeys(task.STAGES)
        self._started = False

    def action_space(self, agent):
        return self._team.action_space(agent)

    def observation_space(self, agent):
        return self._team.observation_space(agent)

    def _task_info(self, tick: int) -> dict:
        return {"tick": tick,
                "task_success": all(value is not None
                                    for value in self._milestones.values()),
                "completion_tick": self._milestones["power_deposit"],
                "milestones": self._milestones.copy(),
                "first_missing_step": next((stage for stage in task.STAGES
                                            if self._milestones[stage] is None), None)}

    def reset(self, seed: int | None = None, options: dict | None = None):
        chosen_seed = self.default_seed if seed is None else seed
        task.first_delivery(chosen_seed)
        config = task.build_episode(chosen_seed)
        self._config.write_text(toml.dumps(config))
        observations, infos = self._team.reset(seed=chosen_seed, options=options)
        self._seed = chosen_seed
        self._deadline = config["max_ticks"]
        self._milestones = dict.fromkeys(task.STAGES)
        self._started = True
        self.agents = list(self._team.agents)
        return observations, {agent: self._task_info(infos[agent]["tick"])
                              for agent in self.agents}

    def step(self, actions):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if not self.agents:
            if actions:
                raise ValueError("task has ended; call reset")
            return {}, {}, {}, {}, {}

        before = self._team.filtered_seat_views[0]
        observations, _, sim_ends, sim_timeouts, sim_infos = self._team.step(actions)
        after = self._team.filtered_seat_views[0]
        completed_before = sum(value is not None for value in self._milestones.values())
        task._score(before, after, self._milestones, self._seed)
        completed_after = sum(value is not None for value in self._milestones.values())
        reward = float(completed_after - completed_before)
        tick = sim_infos["scientist_0"]["tick"]
        info = self._task_info(tick)

        sim_end = sim_ends["scientist_0"] or sim_timeouts["scientist_0"]
        if sim_end:
            result = sim_infos["scientist_0"].get("team_result")
            if (not isinstance(result, dict)
                    or result.get("survival_ticks") != tick):
                raise RuntimeError("simulator end lacks an aligned terminal result")
        natural_end = sim_ends["scientist_0"] and (
            tick < self._deadline or result["outcome"] == "loss")
        terminated = info["task_success"] or natural_end
        truncated = not terminated and sim_end
        live_agents = self.agents
        self.agents = [] if terminated or truncated else list(self._team.agents)
        rewards = {agent: reward for agent in live_agents}
        terminations = {agent: terminated for agent in live_agents}
        truncations = {agent: truncated for agent in live_agents}
        infos = {agent: {**self._task_info(tick),
                         **({"masked_action": sim_infos[agent]["masked_action"]}
                            if "masked_action" in sim_infos[agent] else {})}
                 for agent in live_agents}
        return observations, rewards, terminations, truncations, infos

    def render(self):
        return None

    def close(self):
        self._team.close()
        self._directory.cleanup()
        self.agents = []
        self._started = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
