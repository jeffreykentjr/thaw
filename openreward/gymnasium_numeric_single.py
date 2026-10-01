"""Numeric-only Gymnasium view of one filtered Thaw scientist seat."""

from __future__ import annotations

from collections.abc import Callable

import gymnasium as gym

from openreward.gymnasium_single import ThawSingleSeatEnv, noop_partner
from openreward.numeric_observation import (
    BASE_FEATURES, SELF_FEATURES, numeric_observation_space, project_numeric_observation,
)


class ThawNumericSeatEnv(gym.ObservationWrapper):
    """Project one seat's filtered wire view into fixed numeric arrays.

    The wrapped single-seat environment retains its default action space,
    scripted partner policy, exact-tick clock, and team reward. Resource rows
    use that adapter's 32-row capacity and fail when the visible count exceeds
    it; no visible row is silently discarded.
    """

    def __init__(
        self,
        config: str = "level0_12x",
        *,
        seat: str = "scientist_0",
        default_seed: int = 0,
        partner_policy: Callable[[str, dict], dict] = noop_partner,
        direct_raw_handoff_actions: bool = False,
        own_role_features: bool = False,
        ticks_per_step: int = 1,
    ):
        super().__init__(ThawSingleSeatEnv(
            config, seat=seat, default_seed=default_seed,
            partner_policy=partner_policy, numeric_resources=True,
            direct_raw_handoff_actions=direct_raw_handoff_actions,
            ticks_per_step=ticks_per_step,
        ))
        self.observation_space = numeric_observation_space(
            own_role_features=own_role_features)

    def observation(self, observation: dict) -> dict:
        """Read only the controlled seat's already filtered observation."""
        return project_numeric_observation(observation, space=self.observation_space)

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
