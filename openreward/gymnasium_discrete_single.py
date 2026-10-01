"""Bounded discrete actions over one scientist's numeric Gymnasium view."""

from __future__ import annotations

import json
from collections.abc import Callable

import gymnasium as gym
from gymnasium import spaces

from openreward.discrete_seat_mapping import (
    ACTION_COUNT, DEPOSIT_SLOT, GATHER_START, PROCESS_SLOT,
    ZONE_CAPACITY, DiscreteSeatMapper, discrete_observation_space,
    episode_interaction_count,
)
from openreward.gymnasium_numeric_single import ThawNumericSeatEnv
from openreward.gymnasium_single import noop_partner


class ThawDiscreteSeatEnv(gym.Env):
    """Control one numeric seat with zone moves and offered work actions.

    Zone locations and topology come from the public registration layout.
    Dynamic route and work offers come only from this seat's filtered wire.
    The underlying parameterized single-seat adapter remains available.
    """

    metadata = {"render_modes": []}

    def __init__(self, config: str = "level0_12x", *, seat: str = "scientist_0",
                 default_seed: int = 0,
                 partner_policy: Callable[[str, dict], dict] = noop_partner,
                 own_role_features: bool = False, ticks_per_step: int = 1):
        super().__init__()
        self.env = ThawNumericSeatEnv(
            config, seat=seat, default_seed=default_seed,
            partner_policy=partner_policy,
            own_role_features=own_role_features, ticks_per_step=ticks_per_step,
        )
        self.interaction_count = episode_interaction_count(config)
        self.action_count = ACTION_COUNT + self.interaction_count
        self.action_space = spaces.Discrete(self.action_count)
        self.observation_space = discrete_observation_space(
            self.env.observation_space, self.action_count,
        )
        self._mapper: DiscreteSeatMapper | None = None
        self._candidates: list[dict | None] = [None] * self.action_count
        self._done = False
        self._started = False

    def _wire(self) -> dict:
        single = self.env.env
        return json.loads(single._observations[single.seat]["wire_json"])

    def _observation(self, numeric: dict, wire: dict, *, done: bool) -> dict:
        result, self._candidates = self._mapper.project(
            numeric, wire, space=self.observation_space, done=done,
        )
        return result

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        self._started = False
        self._done = False
        try:
            numeric, info = self.env.reset(seed=seed, options=options)
            binding = self.env.env._team._parallel._binding
            self._mapper = DiscreteSeatMapper(
                binding.episode_layout, binding.outpost_location,
                self.env.action_space, self.interaction_count,
            )
            result = self._observation(numeric, self._wire(), done=False)
            self._started = True
            return result, info
        except Exception:
            self.close()
            raise

    def step(self, action: int):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("episode has ended; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action is outside the discrete action space")
        selected = self._candidates[int(action)]
        masked = selected is None
        if masked:
            selected = self._candidates[0]
        try:
            numeric, reward, terminated, truncated, info = self.env.step(selected)
            self._done = terminated or truncated
            result = self._observation(numeric, self._wire(), done=self._done)
            return result, reward, terminated, truncated, {
                **info, **({"masked_action": int(action)} if masked else {}),
            }
        except Exception:
            self.close()
            raise

    def render(self):
        return self.env.render()

    def close(self):
        self.env.close()
        self._mapper = None
        self._candidates = [None] * self.action_count
        self._started = False
        self._done = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
