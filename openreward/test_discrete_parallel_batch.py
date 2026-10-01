"""Batch parity with independent filtered discrete team episodes."""

from __future__ import annotations

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.discrete_parallel_batch import ThawDiscreteParallelBatch
from openreward.discrete_seat_mapping import GATHER_START
from openreward.pettingzoo_discrete_parallel import ThawDiscreteParallelEnv


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def _same_views(batched, slot, individual):
    for agent, observation in individual.items():
        for key, value in observation.items():
            np.testing.assert_array_equal(batched[agent][key][slot], value)


def _same_step(batched, slot, individual):
    views, rewards, ends, timeouts, infos = individual
    _same_views(batched[0], slot, views)
    for agent in views:
        assert batched[1][agent][slot] == rewards[agent]
        assert batched[2][agent][slot] == ends[agent]
        assert batched[3][agent][slot] == timeouts[agent]
    assert batched[4][slot] == infos


def test_preflight_rejects_bad_sizes_and_seeds():
    for count in (0, 65, True, 1.5):
        with pytest.raises(ValueError, match="instances"):
            ThawDiscreteParallelBatch(count)
    with pytest.raises(ValueError, match="configs"):
        ThawDiscreteParallelBatch(2, ["level0_1x"])
    with ThawDiscreteParallelBatch(2, "level0_1x") as batch:
        with pytest.raises(RuntimeError, match="reset"):
            batch.step_active([{}, {}])
        with pytest.raises(ValueError, match="seeds"):
            batch.reset([7, False])


@requires_sim
def test_batch_matches_independent_teams_and_holds_terminal_slot(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["params"]["movement_speed"] = 200.0
    short = tmp_path / "short.toml"
    long = tmp_path / "long.toml"
    config["max_ticks"] = 3
    short.write_text(toml.dumps(config))
    config["max_ticks"] = 5
    long.write_text(toml.dumps(config))
    agents = ("scientist_0", "scientist_1")
    noop = dict.fromkeys(agents, 0)

    with (ThawDiscreteParallelBatch(2, [str(short), str(long)]) as batch,
          ThawDiscreteParallelEnv(str(short)) as first,
          ThawDiscreteParallelEnv(str(long)) as second):
        observations, infos = batch.reset([7, 11])
        individual = [first.reset(seed=7), second.reset(seed=11)]
        for slot, (views, info) in enumerate(individual):
            _same_views(observations, slot, views)
            assert infos[slot] == info
        assert batch.active_slots == (0, 1)

        # Invalid input in the later slot cannot advance the earlier one.
        with pytest.raises(ValueError, match="slot 1 scientist_1"):
            batch.step_active([noop, {"scientist_0": 0, "scientist_1": 22}])
        assert observations["scientist_0"]["tick"][:, 0].tolist() == [1, 1]

        actions = [dict(zip(agents, (3, 0))), dict(zip(agents, (0, 3)))]
        batched = batch.step(actions)
        expected = [first.step(actions[0]), second.step(actions[1])]
        for slot, result in enumerate(expected):
            _same_step(batched, slot, result)
        assert batched[0]["scientist_0"]["visible_resource_mask"][0].any()
        assert not batched[0]["scientist_1"]["visible_resource_mask"][0].any()
        assert batched[0]["scientist_1"]["visible_resource_mask"][1].any()
        assert not batched[0]["scientist_0"]["visible_resource_mask"][1].any()
        assert batched[0]["scientist_0"]["action_mask"][0, GATHER_START] == 1
        assert batched[0]["scientist_1"]["action_mask"][0, GATHER_START] == 0

        # Each slot chooses Gather for a seat that cannot see the site.
        masked = [dict(zip(agents, (0, GATHER_START))),
                  dict(zip(agents, (GATHER_START, 0)))]
        batched = batch.step(masked)
        expected = [first.step(masked[0]), second.step(masked[1])]
        for slot, result in enumerate(expected):
            _same_step(batched, slot, result)
        assert batched[4][0]["scientist_1"]["masked_action"] == GATHER_START
        assert batched[4][1]["scientist_0"]["masked_action"] == GATHER_START
        assert batch.active_slots == (1,)

        with pytest.raises(ValueError, match="slot 0 has ended"):
            batch.step_active([noop, noop])
        held_tick = int(batched[0]["scientist_0"]["tick"][0, 0])
        batched = batch.step_active([None, noop])
        _same_step(batched, 1, second.step(noop))
        assert int(batched[0]["scientist_0"]["tick"][0, 0]) == held_tick
        for agent in agents:
            assert batched[1][agent][0] == 0.0
            assert batched[2][agent][0] or batched[3][agent][0]

        restarted, info = batch.reset_slot(0, 13)
        expected_views, expected_info = first.reset(seed=13)
        for agent in agents:
            for key, value in expected_views[agent].items():
                np.testing.assert_array_equal(restarted[agent][key], value)
        assert info == expected_info
        assert batch.active_slots == (0, 1)
        batched = batch.step([noop, noop])
        _same_step(batched, 0, first.step(noop))
        _same_step(batched, 1, second.step(noop))
        assert batched[0]["scientist_0"]["tick"][:, 0].tolist() == [2, 5]


@requires_sim
def test_ticks_per_step_reaches_every_slot_of_both_team_batches():
    from openreward.catalog_parallel_batch import ThawCatalogParallelBatch
    for batch_type in (ThawDiscreteParallelBatch, ThawCatalogParallelBatch):
        with batch_type(2, "level0_1x", ticks_per_step=4) as batch:
            batch.reset([7, 11])
            actions = {agent: 0 for agent in batch.possible_agents}
            for step in (1, 2):
                batch.step([actions, actions])
                assert [env.unwrapped._binding._bridge.requested_tick
                        for env in batch._envs] == [1 + 4 * step] * 2
