"""Discrete PettingZoo Parallel actions for separately filtered scientists."""

from __future__ import annotations

from collections.abc import Mapping

from gymnasium import spaces
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper

from openreward.discrete_seat_mapping import (
    ACTION_COUNT, DiscreteSeatMapper, discrete_observation_space,
    episode_interaction_count,
)
from openreward.pettingzoo_numeric_parallel import ThawNumericParallelEnv


class ThawDiscreteParallelEnv(BaseParallelWrapper):
    """Apply the shared 22-slot mapping independently to each live seat."""

    metadata = ThawNumericParallelEnv.metadata

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 own_role_features: bool = False, ticks_per_step: int = 1):
        super().__init__(ThawNumericParallelEnv(
            config, default_seed=default_seed,
            own_role_features=own_role_features, ticks_per_step=ticks_per_step))
        self.possible_agents = self.env.possible_agents
        self._seat_ids = {agent: seat for seat, agent in enumerate(self.possible_agents)}
        self.interaction_count = episode_interaction_count(config)
        self.action_count = ACTION_COUNT + self.interaction_count
        action_space = spaces.Discrete(self.action_count)
        observation_space = discrete_observation_space(
            self.env.observation_space(self.possible_agents[0]), self.action_count,
        )
        self.action_spaces = {agent: action_space for agent in self.possible_agents}
        self.observation_spaces = {
            agent: observation_space for agent in self.possible_agents
        }
        self._mapper: DiscreteSeatMapper | None = None
        self._candidates: dict[str, list[dict | None]] = {}
        self._started = False

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def action_space(self, agent):
        return self.action_spaces[agent]

    def _project(self, observations: dict, *, done: bool) -> dict:
        result = {}
        candidates = {}
        for agent, numeric in observations.items():
            seat = self._seat_ids[agent]
            # The underlying adapter stores one exact-tick filtered wire per
            # seat. An absent row is an error, never a reason to use a peer.
            wire = self.env.env._last_wires[seat]
            if wire["tick"] != int(numeric["tick"][0]):
                raise RuntimeError(f"seat {seat} numeric and filtered ticks differ")
            result[agent], candidates[agent] = self._mapper.project(
                numeric, wire, space=self.observation_space(agent), done=done,
            )
        self._candidates = candidates
        return result

    def reset(self, seed: int | None = None, options: dict | None = None):
        self._started = False
        try:
            observations, infos = self.env.reset(seed=seed, options=options)
            binding = self.env.env._binding
            self._mapper = DiscreteSeatMapper(
                binding.episode_layout, binding.outpost_location,
                self.env.action_space(self.possible_agents[0]),
                self.interaction_count,
            )
            result = self._project(observations, done=False)
            self._started = True
            return result, infos
        except Exception:
            self.close()
            raise

    def step(self, actions: Mapping[str, int]):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if not self.agents:
            if actions:
                raise ValueError("episode has ended; call reset")
            return {}, {}, {}, {}, {}
        if not isinstance(actions, Mapping) or set(actions) != set(self.agents):
            raise ValueError("actions must include exactly the live agents")
        selected = {}
        masked = {}
        for agent in self.agents:
            choice = actions[agent]
            if not self.action_space(agent).contains(choice):
                raise ValueError(f"action is outside {agent}'s discrete action space")
            candidate = self._candidates[agent][int(choice)]
            if candidate is None:
                masked[agent] = int(choice)
                candidate = self._candidates[agent][0]
            selected[agent] = candidate
        try:
            observations, rewards, ends, timeouts, infos = self.env.step(selected)
            result = self._project(observations, done=not self.agents)
            infos = {agent: {
                **info, **({"masked_action": masked[agent]} if agent in masked else {}),
            } for agent, info in infos.items()}
            return result, rewards, ends, timeouts, infos
        except Exception:
            self.close()
            raise

    def close(self):
        self.env.close()
        self._mapper = None
        self._candidates = {}
        self._started = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
