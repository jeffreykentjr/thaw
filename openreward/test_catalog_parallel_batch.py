"""Catalog team batch parity and filtered mask isolation."""

from __future__ import annotations

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.catalog_actions import CANDIDATE_CAPACITY
from openreward.catalog_parallel_batch import ThawCatalogParallelBatch
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv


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


def _move_to_zone(view, zone_id):
    return next(index for index in range(CANDIDATE_CAPACITY)
                if view["candidate_mask"][index]
                and view["candidate_kinds"][index] == 2
                and view["candidate_target_ids"][index] == zone_id)


def test_preflight_rejects_invalid_batch_shape():
    with pytest.raises(ValueError, match="configs"):
        ThawCatalogParallelBatch(2, ["level0_1x"])
    with ThawCatalogParallelBatch(2, "level0_1x") as batch:
        assert batch.single_action_space.n == CANDIDATE_CAPACITY
        with pytest.raises(RuntimeError, match="reset"):
            batch.step_active([{}, {}])
        with pytest.raises(ValueError, match="seeds"):
            batch.reset([7, False])


@requires_sim
def test_batch_matches_independent_teams_without_mask_leakage(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["params"]["movement_speed"] = 200.0
    short = tmp_path / "catalog_short.toml"
    long = tmp_path / "catalog_long.toml"
    config["max_ticks"] = 3
    short.write_text(toml.dumps(config))
    config["max_ticks"] = 5
    long.write_text(toml.dumps(config))
    agents = ("scientist_0", "scientist_1")
    noop = dict.fromkeys(agents, 0)

    with (ThawCatalogParallelBatch(2, [str(short), str(long)]) as batch,
          ThawCatalogParallelEnv(str(short)) as first,
          ThawCatalogParallelEnv(str(long)) as second):
        observations, infos = batch.reset([7, 11])
        individuals = [first.reset(seed=7), second.reset(seed=11)]
        for slot, (views, info) in enumerate(individuals):
            _same_views(observations, slot, views)
            assert infos[slot] == info
        assert batch.active_slots == (0, 1)
        assert observations["scientist_0"]["candidate_mask"].shape == (2, 96)
        assert observations["scientist_1"]["candidate_features"].shape[:2] == (2, 96)

        # The second slot's bad choice cannot advance the first simulator.
        with pytest.raises(ValueError, match="slot 1 scientist_1"):
            batch.step_active([noop, {"scientist_0": 0, "scientist_1": 96}])
        actions = [
            {"scientist_0": _move_to_zone(individuals[0][0]["scientist_0"], 2),
             "scientist_1": 0},
            {"scientist_0": 0,
             "scientist_1": _move_to_zone(individuals[1][0]["scientist_1"], 2)},
        ]
        batched = batch.step(actions)
        for slot, env in enumerate((first, second)):
            _same_step(batched, slot, env.step(actions[slot]))

        views = batched[0]
        assert views["scientist_0"]["visible_resource_mask"][0].any()
        assert not views["scientist_1"]["visible_resource_mask"][0].any()
        assert views["scientist_1"]["visible_resource_mask"][1].any()
        assert not views["scientist_0"]["visible_resource_mask"][1].any()
        assert views["scientist_0"]["candidate_mask"][0, 18] == 1
        assert views["scientist_1"]["candidate_mask"][0, 18] == 0
        assert views["scientist_1"]["candidate_mask"][1, 18] == 1
        assert views["scientist_0"]["candidate_mask"][1, 18] == 0
        for agent in agents:
            np.testing.assert_array_equal(views[agent]["zone_ids"][0],
                                          views[agent]["zone_ids"][1])

        # A hidden Gather is masked in its own slot and seat only.
        masked = [{"scientist_0": 1, "scientist_1": 18},
                  {"scientist_0": 18, "scientist_1": 1}]
        batched = batch.step(masked)
        _same_step(batched, 0, first.step(masked[0]))
        _same_step(batched, 1, second.step(masked[1]))
        assert batched[4][0]["scientist_1"]["masked_action"] == 18
        assert batched[4][1]["scientist_0"]["masked_action"] == 18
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
        expected, expected_info = first.reset(seed=13)
        for agent in agents:
            for key, value in expected[agent].items():
                np.testing.assert_array_equal(restarted[agent][key], value)
        assert info == expected_info
        batched = batch.step([noop, noop])
        _same_step(batched, 0, first.step(noop))
        _same_step(batched, 1, second.step(noop))
        assert batched[0]["scientist_0"]["tick"][:, 0].tolist() == [2, 5]
