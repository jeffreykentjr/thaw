"""PettingZoo Parallel teams with one filtered action catalog per scientist."""

from __future__ import annotations

import copy
from collections.abc import Mapping

from gymnasium import spaces
from pettingzoo import ParallelEnv

from openreward.catalog_actions import (
    CANDIDATE_CAPACITY, CONTINUE, CatalogMapper, catalog_observation_space,
)
from openreward.pettingzoo_parallel import TEAM_REWARD
from openreward.python_api import TeamSnapshot, ThawMultiSeat
from openreward.sim_manager import SimManager


class ThawCatalogParallelEnv(ParallelEnv):
    """Run one exact-tick team with separate catalogs from filtered seat wires."""

    metadata = {"name": "thaw_catalog_parallel_v1", "render_modes": [],
                "is_parallelizable": True}

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 message_actions: bool = False,
                 own_role_features: bool = False, ticks_per_step: int = 1):
        if type(message_actions) is not bool:
            raise TypeError("message_actions must be a boolean")
        count = SimManager(config, tick_rate=None, realtime=False).agent_count
        self.config = config
        self.default_seed = default_seed
        self.message_actions = message_actions
        self.own_role_features = own_role_features
        self.possible_agents = [f"scientist_{seat}" for seat in range(count)]
        self.agents = []
        self.action_spaces = {
            agent: spaces.Discrete(CANDIDATE_CAPACITY)
            for agent in self.possible_agents
        }
        self.observation_spaces = {
            agent: catalog_observation_space(
                message_actions=message_actions,
                own_role_features=own_role_features)
            for agent in self.possible_agents
        }
        self._binding = ThawMultiSeat(ticks_per_step=ticks_per_step)
        self.ticks_per_step = ticks_per_step
        self._mapper: CatalogMapper | None = None
        self._commands: dict[str, list[object | None]] = {}
        self._filtered_seat_views: dict[int, dict] = {}
        self._started = False

    @property
    def filtered_seat_views(self) -> dict[int, dict]:
        """Return copies of the latest exact-tick filtered scientist wires."""
        if not self._started:
            raise RuntimeError("reset must be called before reading seat views")
        return copy.deepcopy(self._filtered_seat_views)

    def action_space(self, agent):
        return self.action_spaces[agent]

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def _views(self, transition):
        observations = {}
        commands = {}
        self._filtered_seat_views = copy.deepcopy(transition.observations)
        for seat, agent in enumerate(self.possible_agents):
            observations[agent], commands[agent] = self._mapper.project(
                transition.observations[seat], transition.tick,
                transition.terminated, seat_id=seat,
            )
        self._commands = commands
        return observations

    def reset(self, seed: int | None = None, options: dict | None = None):
        if options is not None and not isinstance(options, dict):
            raise TypeError("options must be a dictionary or None")
        if options and ("clock_mode" in options or "tick_rate" in options):
            raise ValueError("clock options are unsupported")
        self._started = False
        try:
            transition = self._binding.reset(
                self.config, self.default_seed if seed is None else seed,
            )
            if self._binding.agent_ids != tuple(range(len(self.possible_agents))):
                raise RuntimeError("simulator changed the declared scientist seats")
            if transition.terminated:
                raise RuntimeError("episode ended before the first action")
            self._mapper = CatalogMapper(
                self._binding.episode_layout, self._binding.outpost_location,
                self._binding.episode_info, message_actions=self.message_actions,
                own_role_features=self.own_role_features,
            )
            observations = self._views(transition)
            self.agents = list(self.possible_agents)
            self._started = True
            return observations, {
                agent: {"tick": transition.tick} for agent in self.possible_agents
            }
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
            raise ValueError("actions must include exactly the live scientists")
        commands = {}
        masked = {}
        for seat, agent in enumerate(self.agents):
            choice = actions[agent]
            if not self.action_space(agent).contains(choice):
                raise ValueError(f"action is outside {agent}'s catalog action space")
            command = self._commands[agent][int(choice)]
            if command is None:
                masked[agent] = int(choice)
                command = "Noop"
            if command is not CONTINUE:
                commands[seat] = command
        try:
            transition = self._binding.step(commands)
            observations = self._views(transition)
            if transition.terminated:
                outcome = transition.result["outcome"]
                if outcome not in TEAM_REWARD:
                    raise RuntimeError(f"unsupported terminal outcome: {outcome!r}")
                reward = TEAM_REWARD[outcome]
                terminated, truncated = outcome != "timeout", outcome == "timeout"
                self.agents = []
            else:
                reward, terminated, truncated = 0.0, False, False
            rewards = {agent: reward for agent in self.possible_agents}
            terminations = {agent: terminated for agent in self.possible_agents}
            truncations = {agent: truncated for agent in self.possible_agents}
            infos = {
                agent: {
                    "tick": transition.tick,
                    **({"team_result": transition.result} if transition.terminated else {}),
                    **({"masked_action": masked[agent]} if agent in masked else {}),
                }
                for agent in self.possible_agents
            }
            return observations, rewards, terminations, truncations, infos
        except Exception:
            self.close()
            raise

    def save_snapshot(self) -> TeamSnapshot:
        """Save the running team at the current catalog tick."""
        if not self._started:
            raise RuntimeError("reset must be called before save_snapshot")
        return self._binding.save_snapshot()

    def restore_snapshot(self, snapshot: TeamSnapshot):
        """Restore a team and rebuild every scientist's filtered catalog."""
        if not self._started:
            raise RuntimeError("reset must be called before restore_snapshot")
        try:
            transition = self._binding.restore_snapshot(snapshot)
            observations = self._views(transition)
            self.agents = list(self.possible_agents)
            return observations, {
                agent: {"tick": transition.tick} for agent in self.possible_agents
            }
        except Exception:
            self.close()
            raise

    def close(self):
        self._binding.close()
        self._mapper = None
        self._commands = {}
        self._filtered_seat_views = {}
        self._started = False
        self.agents = []

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
