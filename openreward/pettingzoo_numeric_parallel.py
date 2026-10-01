"""Numeric-only PettingZoo Parallel view of filtered Thaw scientist seats."""

from __future__ import annotations

from collections.abc import Mapping

from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper

from openreward.numeric_observation import (
    numeric_observation_space, project_numeric_observation,
)
from openreward.pettingzoo_parallel import ThawParallelEnv


class ThawNumericParallelEnv(BaseParallelWrapper):
    """Give each seat the same fixed numeric schema from its filtered view.

    The wrapped Parallel adapter retains its action spaces, one-tick clock,
    team rewards, and terminal flags. More than 32 visible resources for any
    seat raises instead of truncating that seat's rows.
    """

    metadata = ThawParallelEnv.metadata

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 extended_actions: bool = False,
                 task_board_actions: bool = False,
                 raw_cache_actions: bool = False,
                 direct_raw_handoff_actions: bool = False,
                 own_role_features: bool = False,
                 ticks_per_step: int = 1):
        super().__init__(ThawParallelEnv(
            config, default_seed=default_seed, numeric_resources=True,
            extended_actions=extended_actions,
            task_board_actions=task_board_actions,
            raw_cache_actions=raw_cache_actions,
            direct_raw_handoff_actions=direct_raw_handoff_actions,
            ticks_per_step=ticks_per_step,
        ))
        self.possible_agents = self.env.possible_agents
        space = numeric_observation_space(own_role_features=own_role_features)
        self.observation_spaces = {agent: space for agent in self.possible_agents}
        self.action_spaces = self.env.action_spaces

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def reset(self, seed: int | None = None, options: dict | None = None):
        observations, infos = self.env.reset(seed=seed, options=options)
        return self._numeric_observations(observations), infos

    def step(self, actions: Mapping[str, dict]):
        observations, rewards, terminations, truncations, infos = self.env.step(actions)
        return (self._numeric_observations(observations), rewards,
                terminations, truncations, infos)

    def _numeric_observations(self, observations: dict) -> dict:
        return {
            agent: project_numeric_observation(
                observation, space=self.observation_space(agent),
            )
            for agent, observation in observations.items()
        }

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
