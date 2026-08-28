"""Tests for tools/baselines/heuristic_common.py, focused on the
heuristic-v2 lane-assignment helpers (phase 3 R2, #219)."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import heuristic_common as hc


def test_lanes_for_agent_two_agents_disjoint():
    a0 = set(hc.lanes_for_agent(0, 2))
    a1 = set(hc.lanes_for_agent(1, 2))
    # Disjoint partition: the two scientists never share a lane, so they
    # cannot duplicate work on the same lane.
    assert a0 & a1 == set()
    # Every lane is covered by exactly one scientist.
    assert a0 | a1 == set(hc.LANES)
    # The power (binding) lane is dedicated to the second scientist.
    assert a1 == {"power"}
    assert a0 == {"thermal", "biofilter"}


def test_lanes_for_agent_single_agent_gets_all():
    assert set(hc.lanes_for_agent(0, 1)) == set(hc.LANES)


def test_lanes_for_agent_never_empty():
    # No agent id / count combination leaves a scientist with no lane.
    for n in (1, 2, 3, 4):
        for aid in range(n):
            assert len(hc.lanes_for_agent(aid, n)) >= 1


def test_most_critical_among_restricts_to_subset():
    bs = {
        "thermal": {"buffer": 5.0, "buffer_max": 100.0},   # ratio 0.05 (lowest)
        "power": {"buffer": 40.0, "buffer_max": 100.0},     # ratio 0.40
        "biofilter": {"buffer": 30.0, "buffer_max": 100.0}, # ratio 0.30
    }
    # Global most-critical is thermal, but a power-only scientist services power.
    assert hc.most_critical(bs) == "thermal"
    assert hc.most_critical_among(bs, ("power",)) == "power"
    # Among {power, biofilter}, biofilter is more critical than power.
    assert hc.most_critical_among(bs, ("power", "biofilter")) == "biofilter"


def test_most_critical_among_empty_falls_back_to_global():
    bs = {
        "thermal": {"buffer": 5.0, "buffer_max": 100.0},
        "power": {"buffer": 40.0, "buffer_max": 100.0},
        "biofilter": {"buffer": 30.0, "buffer_max": 100.0},
    }
    assert hc.most_critical_among(bs, ()) == hc.most_critical(bs)
