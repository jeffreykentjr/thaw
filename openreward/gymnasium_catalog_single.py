"""Bounded numeric action catalog for one filtered scientist seat."""

from __future__ import annotations

import gymnasium as gym
from gymnasium import spaces

from openreward.catalog_actions import (
    CANDIDATE_CAPACITY, CONTINUE, FEATURE_NAMES, CatalogMapper,
    catalog_observation_space,
)
from openreward.pettingzoo_parallel import TEAM_REWARD
from openreward.python_api import TeamSnapshot, ThawMultiSeat
from openreward.sim_manager import SimManager


class ThawCatalogSeatEnv(gym.Env):
    """Choose one offered wire action from a fixed numeric candidate table.

    Only the controlled scientist's exact-tick filtered wire is used for
    dynamic candidates. Public map coordinates come from registration.
    Other scientists receive Noop on each step. A step advances
    ``ticks_per_step`` ticks (default 1).
    """

    metadata = {"render_modes": []}

    def __init__(self, config: str = "level0_12x", *, seat: str = "scientist_0",
                 default_seed: int = 0, message_actions: bool = False,
                 own_role_features: bool = False, ticks_per_step: int = 1):
        super().__init__()
        if type(message_actions) is not bool:
            raise TypeError("message_actions must be a boolean")
        count = SimManager(config, tick_rate=None, realtime=False).agent_count
        seats = tuple(f"scientist_{i}" for i in range(count))
        if seat not in seats:
            raise ValueError(f"unknown scientist seat: {seat!r}")
        self.config = config
        self.seat = seat
        self.seat_id = seats.index(seat)
        self._seat_count = count
        self.default_seed = default_seed
        self.message_actions = message_actions
        self.own_role_features = own_role_features
        self._binding = ThawMultiSeat(ticks_per_step=ticks_per_step)
        self.ticks_per_step = ticks_per_step
        self._mapper: CatalogMapper | None = None
        self._commands: list[object | None] = [None] * CANDIDATE_CAPACITY
        self._started = False
        self._done = False
        self.action_space = spaces.Discrete(CANDIDATE_CAPACITY)
        self.observation_space = catalog_observation_space(
            message_actions=message_actions,
            own_role_features=own_role_features)

    def _view(self, transition):
        observation, self._commands = self._mapper.project(
            transition.observations[self.seat_id], transition.tick,
            transition.terminated, seat_id=self.seat_id,
        )
        return observation

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        if options is not None and options != {}:
            raise ValueError("clock and reset options are unsupported")
        self._started = self._done = False
        try:
            transition = self._binding.reset(
                self.config, self.default_seed if seed is None else seed,
            )
            if self._binding.agent_ids != tuple(range(self._seat_count)):
                raise RuntimeError("simulator changed the declared scientist seats")
            if transition.terminated:
                raise RuntimeError("episode ended before the first action")
            self._mapper = CatalogMapper(
                self._binding.episode_layout, self._binding.outpost_location,
                self._binding.episode_info, message_actions=self.message_actions,
                own_role_features=self.own_role_features,
            )
            observation = self._view(transition)
            self._started = True
            return observation, {"tick": transition.tick}
        except Exception:
            self.close()
            raise

    def step(self, action: int):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("episode has ended; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action is outside the catalog action space")
        command = self._commands[int(action)]
        masked = command is None
        if masked:
            command = "Noop"
        commands = {seat: "Noop" for seat in self._binding.agent_ids
                    if seat != self.seat_id}
        if command is not CONTINUE:
            commands[self.seat_id] = command
        try:
            transition = self._binding.step(commands)
            self._done = transition.terminated
            observation = self._view(transition)
            if transition.terminated:
                outcome = transition.result["outcome"]
                if outcome not in TEAM_REWARD:
                    raise RuntimeError(f"unsupported terminal outcome: {outcome!r}")
                reward = TEAM_REWARD[outcome]
                terminated, truncated = outcome != "timeout", outcome == "timeout"
            else:
                reward, terminated, truncated = 0.0, False, False
            info = {"tick": transition.tick,
                    **({"team_result": transition.result} if transition.terminated else {}),
                    **({"masked_action": int(action)} if masked else {})}
            return observation, reward, terminated, truncated, info
        except Exception:
            self.close()
            raise

    def save_snapshot(self) -> TeamSnapshot:
        """Save the running team at the current catalog tick."""
        if not self._started:
            raise RuntimeError("reset must be called before save_snapshot")
        return self._binding.save_snapshot()

    def restore_snapshot(self, snapshot: TeamSnapshot):
        """Restore a team and rebuild this seat's filtered catalog choices."""
        if not self._started:
            raise RuntimeError("reset must be called before restore_snapshot")
        try:
            transition = self._binding.restore_snapshot(snapshot)
            observation = self._view(transition)
            self._done = False
            return observation, {"tick": transition.tick}
        except Exception:
            self.close()
            raise

    def render(self):
        return None

    def close(self):
        self._binding.close()
        self._mapper = None
        self._commands = [None] * CANDIDATE_CAPACITY
        self._started = self._done = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
