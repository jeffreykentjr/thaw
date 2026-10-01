"""Centralized Gymnasium control of the filtered numeric scientist catalog."""

from __future__ import annotations

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from openreward.catalog_actions import CANDIDATE_CAPACITY
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.python_api import TeamSnapshot


class ThawCatalogTeamEnv(gym.Env):
    """Choose one catalog row per scientist, then advance exactly one tick."""

    metadata = {"render_modes": []}

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 message_actions: bool = False,
                 own_role_features: bool = False):
        super().__init__()
        self._parallel = ThawCatalogParallelEnv(
            config, default_seed=default_seed, message_actions=message_actions,
            own_role_features=own_role_features)
        self.possible_agents = tuple(self._parallel.possible_agents)
        self.action_space = spaces.MultiDiscrete(
            np.full(len(self.possible_agents), CANDIDATE_CAPACITY, dtype=np.int64)
        )
        self.observation_space = spaces.Dict({
            agent: self._parallel.observation_space(agent)
            for agent in self.possible_agents
        })
        self._started = False
        self._done = False

    @property
    def filtered_seat_views(self) -> dict[int, dict]:
        """Return read-only copies of each seat's latest filtered wire view."""
        if not self._started:
            raise RuntimeError("reset must be called before reading seat views")
        return self._parallel.filtered_seat_views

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

    def step(self, action):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("episode has ended; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action must contain one catalog row per scientist")
        actions = {agent: int(action[seat])
                   for seat, agent in enumerate(self.possible_agents)}
        try:
            observations, rewards, terminations, truncations, infos = (
                self._parallel.step(actions)
            )
            tick = self._check_observations(observations)
            if any(set(rows) != set(self.possible_agents)
                   for rows in (rewards, terminations, truncations)):
                raise RuntimeError("Parallel adapter returned an incomplete team transition")
            if any(len(set(rows.values())) != 1
                   for rows in (rewards, terminations, truncations)):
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

    def save_snapshot(self) -> TeamSnapshot:
        """Save the running team at its current catalog tick."""
        if not self._started:
            raise RuntimeError("reset must be called before save_snapshot")
        return self._parallel.save_snapshot()

    def restore_snapshot(self, snapshot: TeamSnapshot):
        """Restore every scientist's catalog and reopen a saved live team."""
        if not self._started:
            raise RuntimeError("reset must be called before restore_snapshot")
        try:
            observations, infos = self._parallel.restore_snapshot(snapshot)
            tick = self._check_observations(observations)
            info = self._info(infos, tick)
            self._done = False
            return observations, info
        except Exception:
            self.close()
            raise

    def _check_observations(self, observations: dict) -> int:
        if not self.observation_space.contains(observations):
            raise RuntimeError("team observation left its declared space")
        ticks = {int(observation["tick"][0]) for observation in observations.values()}
        if len(ticks) != 1:
            raise RuntimeError("scientist observations are not tick aligned")
        return ticks.pop()

    def _info(self, infos: dict, tick: int) -> dict:
        if set(infos) != set(self.possible_agents):
            raise RuntimeError("Parallel adapter returned incomplete seat information")
        if {info["tick"] for info in infos.values()} != {tick}:
            raise RuntimeError("scientist information is not tick aligned")
        results = [info["team_result"] for info in infos.values()
                   if "team_result" in info]
        if results and (len(results) != len(self.possible_agents)
                        or any(result != results[0] for result in results)):
            raise RuntimeError("scientists disagree on the terminal score")
        masked = {agent: info["masked_action"] for agent, info in infos.items()
                  if "masked_action" in info}
        return {"tick": tick,
                **({"team_result": results[0]} if results else {}),
                **({"masked_actions": masked} if masked else {})}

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
