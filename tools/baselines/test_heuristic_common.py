"""Tests for tools/baselines/heuristic_common.py: the heuristic-v2
lane-assignment helpers (phase 3 R2, #219) and the --priority lane-ranking
rules (ratio versus runway)."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import pytest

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


# --- --priority ranking rules -------------------------------------------

# level1_1x drain rates (episodes/level1_1x.toml [outpost.<lane>]).
L1_DRAIN = {"thermal": 0.00375, "power": 0.007995, "biofilter": 0.001725}


def test_runway_ticks_is_buffer_over_drain():
    assert hc.runway_ticks({"buffer": 20.0}, 0.004) == 5000.0
    # No usable drain rate means the lane never empties on its own.
    assert hc.runway_ticks({"buffer": 20.0}, 0.0) == float("inf")
    assert hc.runway_ticks({"buffer": 20.0}, None) == float("inf")


def test_ratio_and_runway_disagree_on_level1_start_state():
    # level1_1x initial buffers: the ratio rule sees thermal and biofilter
    # tied at 0.20 (below power's 0.25) and takes thermal by LANES order; the
    # runway rule sees power emptying first (25 / 0.008 = 3127 ticks versus
    # thermal 5333 and biofilter 11594).
    bs = {
        "thermal": {"buffer": 20.0, "buffer_max": 100.0},
        "power": {"buffer": 25.0, "buffer_max": 100.0},
        "biofilter": {"buffer": 20.0, "buffer_max": 100.0},
    }
    assert hc.most_critical(bs) == "thermal"
    assert hc.most_critical(bs, priority="ratio") == "thermal"
    assert hc.most_critical(bs, priority="runway", drain_rates=L1_DRAIN) == "power"
    scores = hc.lane_scores(bs, priority="runway", drain_rates=L1_DRAIN)
    assert round(scores["power"]) == 3127
    assert round(scores["thermal"]) == 5333
    assert round(scores["biofilter"]) == 11594


def test_runway_composes_with_lane_assignment():
    # Thermal has the lower ratio (0.11 versus 0.12) but, with biofilter
    # draining fast, the longer runway (2933 versus 1200 ticks). The two
    # rules therefore disagree inside the thermal+biofilter subset.
    bs = {
        "thermal": {"buffer": 11.0, "buffer_max": 100.0},
        "power": {"buffer": 10.0, "buffer_max": 100.0},
        "biofilter": {"buffer": 12.0, "buffer_max": 100.0},
    }
    fast_bio = dict(L1_DRAIN, biofilter=0.01)
    subset = hc.lanes_for_agent(0, 2)
    assert set(subset) == {"thermal", "biofilter"}
    assert hc.most_critical_among(bs, subset, priority="ratio") == "thermal"
    assert hc.most_critical_among(
        bs, subset, priority="runway", drain_rates=fast_bio
    ) == "biofilter"
    # Globally the rules also disagree: ratio takes power (0.10), runway
    # takes biofilter (1200 ticks edges out power's 1251). The power-only
    # scientist is unaffected because it ranks within its own subset.
    assert hc.most_critical(bs, priority="ratio") == "power"
    assert hc.most_critical(bs, priority="runway", drain_rates=fast_bio) == "biofilter"
    assert hc.most_critical_among(
        bs, ("power",), priority="runway", drain_rates=fast_bio
    ) == "power"


def test_runway_requires_positive_drain_rate_for_every_lane():
    bs = {
        "thermal": {"buffer": 20.0, "buffer_max": 100.0},
        "power": {"buffer": 25.0, "buffer_max": 100.0},
        "biofilter": {"buffer": 20.0, "buffer_max": 100.0},
    }
    with pytest.raises(ValueError):
        hc.most_critical(bs, priority="runway", drain_rates=None)
    with pytest.raises(ValueError):
        hc.most_critical(bs, priority="runway",
                         drain_rates={"thermal": 0.1, "power": 0.1})
    with pytest.raises(ValueError):
        hc.most_critical(bs, priority="runway",
                         drain_rates=dict(L1_DRAIN, power=0.0))
    with pytest.raises(ValueError):
        hc.most_critical(bs, priority="bogus")


def test_validate_drain_rates_coerces_to_float():
    rates = hc.validate_drain_rates(
        {"thermal": "0.1", "power": 1, "biofilter": 0.5}
    )
    assert rates == {"thermal": 0.1, "power": 1.0, "biofilter": 0.5}
