"""Gymnasium control of one Thaw scientist with scripted teammates."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy

import gymnasium as gym
import numpy as np

from openreward.gymnasium_team import ThawTeamEnv

ADAPTER_VERSION = 1


def noop_partner(_seat: str, _observation: dict) -> dict:
    """Replace a teammate's standing action with Noop each step."""
    return {"verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
            "entity_id": 0, "slot": 0}


class ThawSingleSeatEnv(gym.Env):
    """Expose one filtered seat while a policy acts for each other seat.

    The partner policy receives only its own previous filtered observation.
    All seats act before the same step advances (``ticks_per_step`` simulator
    ticks, default 1). Reward and end flags are the shared team outcome,
    never an individual score.
    """

    metadata = {"render_modes": []}

    def __init__(
        self,
        config: str = "level0_12x",
        *,
        seat: str = "scientist_0",
        default_seed: int = 0,
        partner_policy: Callable[[str, dict], dict] = noop_partner,
        extended_actions: bool = False,
        numeric_resources: bool = False,
        action_mask: bool = False,
        task_board_actions: bool = False,
        raw_cache_actions: bool = False,
        direct_raw_handoff_actions: bool = False,
        ticks_per_step: int = 1,
    ):
        super().__init__()
        self._team = ThawTeamEnv(
            config, default_seed=default_seed, extended_actions=extended_actions,
            numeric_resources=numeric_resources, action_mask=action_mask,
            task_board_actions=task_board_actions,
            raw_cache_actions=raw_cache_actions,
            direct_raw_handoff_actions=direct_raw_handoff_actions,
            ticks_per_step=ticks_per_step,
        )
        self.ticks_per_step = ticks_per_step
        if seat not in self._team.possible_agents:
            raise ValueError(f"unknown scientist seat: {seat!r}")
        if not callable(partner_policy):
            raise TypeError("partner_policy must be callable")
        self.seat = seat
        self.partner_seats = tuple(
            agent for agent in self._team.possible_agents if agent != seat
        )
        self.partner_policy = partner_policy
        self.extended_actions = extended_actions
        self.observation_space = self._team.observation_space[seat]
        self.action_space = self._team.action_space[seat]
        self._observations: dict | None = None
        self._done = False

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        self._observations = None
        self._done = False
        observations, info = self._team.reset(seed=seed, options=options)
        self._observations = observations
        return observations[self.seat], info

    def step(self, action: dict):
        if self._observations is None:
            raise RuntimeError("reset must be called before step")
        if self._done:
            raise RuntimeError("episode has ended; call reset")
        if not self.action_space.contains(action):
            raise ValueError("action is outside the declared scientist action space")
        actions = {self.seat: action}
        try:
            for agent in self.partner_seats:
                # A policy may mutate its input. Do not let it alter a seat's
                # stored view or another policy's input.
                partner_action = self.partner_policy(
                    agent, deepcopy(self._observations[agent])
                )
                if self.extended_actions and self.partner_policy is noop_partner:
                    partner_action = {**partner_action, "structure_type": 0,
                                      "message_target": 0, "message_text": ""}
                if not self._team.action_space[agent].contains(partner_action):
                    raise ValueError(f"partner policy returned invalid action for {agent}")
                actions[agent] = partner_action
            observations, reward, terminated, truncated, info = self._team.step(actions)
            self._observations = observations
            self._done = terminated or truncated
            return observations[self.seat], reward, terminated, truncated, info
        except Exception:
            self.close()
            raise

    def render(self):
        return self._team.render()

    def close(self):
        self._team.close()
        self._observations = None
        self._done = False

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
