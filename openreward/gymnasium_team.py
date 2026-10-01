"""Centralized Gymnasium view of one exact-tick Thaw team episode."""

from __future__ import annotations

from collections.abc import Mapping

import gymnasium as gym
from gymnasium import spaces

from openreward.pettingzoo_parallel import ThawParallelEnv

ADAPTER_VERSION = 1


class ThawTeamEnv(gym.Env):
    """One controller supplies an action for every scientist each step.

    A step advances ``ticks_per_step`` simulator ticks (default 1).

    Observations retain the Parallel adapter's separate filtered seat views.
    No spectator state is assembled into the team observation.
    """

    metadata = {"render_modes": []}

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 extended_actions: bool = False,
                 numeric_resources: bool = False,
                 action_mask: bool = False,
                 task_board_actions: bool = False,
                 raw_cache_actions: bool = False,
                 direct_raw_handoff_actions: bool = False,
                 ticks_per_step: int = 1):
        super().__init__()
        self._parallel = ThawParallelEnv(
            config, default_seed=default_seed, extended_actions=extended_actions,
            numeric_resources=numeric_resources, action_mask=action_mask,
            task_board_actions=task_board_actions,
            raw_cache_actions=raw_cache_actions,
            direct_raw_handoff_actions=direct_raw_handoff_actions,
            ticks_per_step=ticks_per_step,
        )
        self.ticks_per_step = ticks_per_step
        self.possible_agents = tuple(self._parallel.possible_agents)
        self.observation_space = spaces.Dict({
            agent: self._parallel.observation_space(agent)
            for agent in self.possible_agents
        })
        self.action_space = spaces.Dict({
            agent: self._parallel.action_space(agent)
            for agent in self.possible_agents
        })
        self._started = False
        self._done = False

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        try:
            observations, infos = self._parallel.reset(seed=seed, options=options)
            tick = self._check_observations(observations)
            info = self._info(infos, tick)
            self._started = True
            self._done = False
            return observations, info
        except Exception:
            self.close()
            raise

    def step(self, action: Mapping[str, dict]):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("episode has ended; call reset")
        if not isinstance(action, Mapping) or set(action) != set(self.possible_agents):
            raise ValueError("action must include exactly every scientist")
        if not self.action_space.contains(action):
            raise ValueError("action is outside the declared team action space")
        try:
            observations, rewards, terminations, truncations, infos = self._parallel.step(action)
            tick = self._check_observations(observations)
            if (set(rewards) != set(self.possible_agents)
                    or set(terminations) != set(self.possible_agents)
                    or set(truncations) != set(self.possible_agents)):
                raise RuntimeError("Parallel adapter returned an incomplete team transition")
            if (len(set(rewards.values())) != 1
                    or len(set(terminations.values())) != 1
                    or len(set(truncations.values())) != 1):
                raise RuntimeError("Parallel adapter returned inconsistent team outcomes")
            reward = float(next(iter(rewards.values())))
            terminated = bool(next(iter(terminations.values())))
            truncated = bool(next(iter(truncations.values())))
            if terminated and truncated:
                raise RuntimeError("team step cannot terminate and truncate together")
            info = self._info(infos, tick)
            self._done = terminated or truncated
            return observations, reward, terminated, truncated, info
        except Exception:
            self.close()
            raise

    def _check_observations(self, observations: dict) -> int:
        if not self.observation_space.contains(observations):
            raise RuntimeError("team observation left its declared space")
        ticks = {int(observation["tick"]) for observation in observations.values()}
        if len(ticks) != 1:
            raise RuntimeError("scientist observations are not tick aligned")
        return ticks.pop()

    def _info(self, infos: dict, observation_tick: int) -> dict:
        if set(infos) != set(self.possible_agents):
            raise RuntimeError("Parallel adapter returned incomplete seat information")
        ticks = {info["tick"] for info in infos.values()}
        if ticks != {observation_tick}:
            raise RuntimeError("scientist information is not tick aligned")
        result = [info["team_result"] for info in infos.values() if "team_result" in info]
        if result and (len(result) != len(self.possible_agents)
                       or any(item != result[0] for item in result)):
            raise RuntimeError("scientists disagree on the terminal score")
        return {"tick": observation_tick,
                **({"team_result": result[0]} if result else {})}

    def render(self):
        return None

    def close(self):
        self._parallel.close()
        self._started = False
        self._done = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
