"""The AEC adapter collects a complete catalog action batch per tick."""

import pytest
from pettingzoo.test import api_test

from openreward import sim_manager
from openreward.pettingzoo_catalog_aec import make_catalog_aec_env


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


@requires_sim
def test_catalog_aec_passes_official_checker():
    env = make_catalog_aec_env("level0_12x")
    try:
        api_test(env, num_cycles=4)
    finally:
        env.close()


@requires_sim
def test_simulator_advances_after_every_scientist_acts():
    env = make_catalog_aec_env("level0_12x")
    try:
        env.reset(seed=7)
        assert env.agent_selection == "scientist_0"
        assert int(env.observe("scientist_0")["tick"][0]) == 1
        assert int(env.observe("scientist_1")["tick"][0]) == 1

        env.step(0)
        assert env.agent_selection == "scientist_1"
        assert int(env.observe("scientist_0")["tick"][0]) == 1
        assert int(env.observe("scientist_1")["tick"][0]) == 1

        env.step(0)
        assert env.agent_selection == "scientist_0"
        assert int(env.observe("scientist_0")["tick"][0]) == 2
        assert int(env.observe("scientist_1")["tick"][0]) == 2
        assert env.infos["scientist_0"]["tick"] == 2
        assert env.infos["scientist_1"]["tick"] == 2
    finally:
        env.close()
