"""Unit tests for the compression-scaled executor timing helpers shared by
the scripted baselines (phase-1 heuristic-at-K1 blocker fix)."""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from tools.baselines.heuristic_agent import (
    move_arrival_tick,
    move_poll_interval_for as heuristic_poll,
    MOVE_POLL_INTERVAL,
    MOVE_POLL_BASE_MOVEMENT_SPEED,
    MOVE_POLL_FLOOR_TICKS,
)
from tools.baselines.dp_replay_agent import (
    move_poll_interval_for as dp_poll,
)


@pytest.mark.parametrize("poll", [heuristic_poll, dp_poll])
class TestMovePollIntervalFor:
    def test_base_speed_is_the_base_interval(self, poll):
        # movement_speed the constant was tuned for -> unchanged cadence.
        assert poll(MOVE_POLL_BASE_MOVEMENT_SPEED) == MOVE_POLL_INTERVAL

    def test_scales_inversely_with_speed(self, poll):
        # 6x movement_speed (3.0) -> ~1/6 the poll; 12x (6.0) -> ~1/12.
        assert poll(3.0) == round(MOVE_POLL_INTERVAL * 0.5 / 3.0)  # 10
        assert poll(6.0) == round(MOVE_POLL_INTERVAL * 0.5 / 6.0)  # 5

    def test_never_below_floor(self, poll):
        # An extreme speed cannot drive the poll below the floor.
        assert poll(1000.0) == MOVE_POLL_FLOOR_TICKS

    @pytest.mark.parametrize("bad", [None, 0.0, -1.0, "x"])
    def test_missing_or_nonpositive_speed_falls_back(self, poll, bad):
        # No config value, or a nonsensical one, keeps the safe base cadence
        # rather than crashing or returning a zero/negative poll.
        assert poll(bad) == MOVE_POLL_INTERVAL

    def test_result_is_always_a_positive_int(self, poll):
        for speed in (0.1, 0.5, 3.0, 6.0, 50.0, None, 0.0, -3.0):
            value = poll(speed)
            assert isinstance(value, int)
            assert value >= 1


def test_move_arrival_tick_includes_dispatch_visibility_tick():
    assert move_arrival_tick(
        {"x": 0.0, "y": 0.0},
        {"Move": {"target": {"x": 80.0, "y": 0.0}}},
        dispatched_tick=1,
        movement_speed=3.0,
        fallback_interval=10,
    ) == 29
