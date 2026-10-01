"""Filtered numeric role features for scientist policies."""

from __future__ import annotations

import numpy as np
import pytest
import toml
from gymnasium.utils.env_checker import check_env
from pettingzoo.test import parallel_api_test

from openreward import sim_manager
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from openreward.gymnasium_catalog_team_vector import ThawCatalogTeamVectorEnv
from openreward.gymnasium_catalog_vector import ThawCatalogVectorEnv
from openreward.gymnasium_discrete_single import ThawDiscreteSeatEnv
from openreward.gymnasium_numeric_single import ThawNumericSeatEnv
from openreward.numeric_observation import (
    OWN_ROLE_FEATURES, numeric_observation_space, project_numeric_wire,
)
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.pettingzoo_catalog_aec import make_catalog_aec_env
from openreward.pettingzoo_discrete_parallel import ThawDiscreteParallelEnv
from openreward.pettingzoo_numeric_parallel import ThawNumericParallelEnv
from openreward.pettingzoo_parallel import ThawParallelEnv
from openreward.catalog_parallel_batch import ThawCatalogParallelBatch


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def _wire():
    return {
        "self_state": {
            "position": {"x": 0.0, "y": 0.0},
            "velocity": {"x": 0.0, "y": 0.0},
            "energy": 100.0, "max_energy": 100.0, "is_exhausted": False,
            "inventory": [{"slot_index": 0}, {"slot_index": 1}],
        },
        "base_status": {
            "integrity": 100.0,
            **{name: {"buffer": 1.0, "buffer_max": 2.0, "health": 100.0}
               for name in ("thermal", "power", "biofilter")},
        },
        "own_movement_speed": 6.0,
    }


def _resources():
    return {
        "visible_resource_ids": np.zeros(32, dtype=np.uint64),
        "visible_resource_features": np.zeros((32, 8), dtype=np.float32),
        "visible_resource_mask": np.zeros(32, dtype=np.int8),
    }


def test_role_projection_presence_and_invalid_values():
    assert OWN_ROLE_FEATURES == (
        "movement_speed", "inventory_slots", "perception_range", "gather_duration_ticks")
    default_space = numeric_observation_space()
    role_space = numeric_observation_space(own_role_features=True)
    assert "own_role_features" not in default_space.spaces
    wire = _wire()
    wire["visible_agents"] = [{"agent_id": 1, "movement_speed": 999.0,
                                "inventory_slots": 16, "perception_range": 999.0,
                                "gather_duration_ticks": 999.0}]
    default = project_numeric_wire(wire, 1, _resources(), space=default_space)
    assert set(default) == set(default_space.spaces)
    role = project_numeric_wire(wire, 1, _resources(), space=role_space)
    assert role_space.contains(role)
    assert role["own_role_mask"].tolist() == [1, 1, 0, 0]
    assert role["own_role_features"].tolist() == [6.0, 2.0, 0.0, 0.0]
    assert "own_role_features" not in default
    assert all(np.array_equal(default[key], role[key]) for key in default)

    wire["own_perception_range"] = 40.0
    role = project_numeric_wire(wire, 1, _resources(), space=role_space)
    assert role["own_role_mask"].tolist() == [1, 1, 1, 0]
    assert role["own_role_features"].tolist() == [6.0, 2.0, 40.0, 0.0]

    wire["own_gather_duration_ticks"] = 3
    role = project_numeric_wire(wire, 1, _resources(), space=role_space)
    assert role["own_role_mask"].tolist() == [1, 1, 1, 1]
    assert role["own_role_features"].tolist() == [6.0, 2.0, 40.0, 3.0]

    wire["self_state"]["is_exhausted"] = True
    tired = project_numeric_wire(wire, 1, _resources(), space=role_space)
    assert tired["own_role_features"].tolist() == [3.0, 2.0, 40.0, 3.0]

    wire["self_state"] = None
    absent = project_numeric_wire(wire, 1, _resources(), space=role_space)
    assert absent["own_role_mask"].tolist() == [0, 0, 0, 0]
    assert absent["own_role_features"].tolist() == [0.0, 0.0, 0.0, 0.0]

    for field, value in (("own_movement_speed", float("nan")),
                         ("own_movement_speed", float("inf")),
                         ("own_perception_range", 1e100),
                         ("own_gather_duration_ticks", float("inf"))):
        bad = _wire()
        bad[field] = value
        with pytest.raises(ValueError, match="nonfinite float32"):
            project_numeric_wire(bad, 1, _resources(), space=role_space)
    with pytest.raises(TypeError, match="own_role_features must be a boolean"):
        numeric_observation_space(own_role_features=1)


def test_role_option_reaches_discrete_and_catalog_training_spaces():
    with ThawDiscreteSeatEnv(own_role_features=True) as env:
        assert "own_role_features" in env.observation_space.spaces
    with ThawDiscreteParallelEnv(own_role_features=True) as env:
        assert "own_role_features" in env.observation_space("scientist_0").spaces
    with ThawCatalogTeamEnv(own_role_features=True) as env:
        assert "own_role_features" in env.observation_space["scientist_0"].spaces
    with ThawCatalogVectorEnv(1, own_role_features=True) as env:
        assert "own_role_features" in env.single_observation_space.spaces
    with ThawCatalogTeamVectorEnv(1, own_role_features=True) as env:
        assert "own_role_features" in env.single_observation_space["scientist_0"].spaces
    with ThawCatalogParallelBatch(1, own_role_features=True) as batch:
        assert "own_role_features" in batch.single_observation_space.spaces
    env = make_catalog_aec_env(own_role_features=True)
    try:
        assert "own_role_features" in env.observation_space("scientist_0").spaces
    finally:
        env.close()


@requires_sim
def test_live_speed_and_carry_roles_are_seat_local_across_adapters(tmp_path):
    config = toml.load("episodes/level0_12x.toml")
    config["max_ticks"] = 30
    config["agents"]["movement_speed_multipliers"] = [1.0, 2.0]
    config["agents"]["inventory_slots_by_agent"] = [1, 3]
    path = tmp_path / "numeric_roles.toml"
    path.write_text(toml.dumps(config))

    with ThawNumericParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=9)
        assert all(env.observation_space(seat).contains(view)
                   for seat, view in views.items())
        assert [views[seat]["own_role_features"].tolist()[:2]
                for seat in env.possible_agents] == [[6.0, 1.0], [12.0, 3.0]]
        assert all(view["own_role_mask"].tolist() == [1, 1, 0, 0]
                   for view in views.values())
        actions = {seat: {"verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
                          "entity_id": 0, "slot": 0}
                   for seat in env.possible_agents}
        next_views, *_ = env.step(actions)
        assert all(np.array_equal(views[seat]["own_role_features"],
                                      next_views[seat]["own_role_features"])
                   for seat in env.possible_agents)

    with ThawCatalogParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=9)
        assert [views[seat]["own_role_features"].tolist()[:2]
                for seat in env.possible_agents] == [[6.0, 1.0], [12.0, 3.0]]
        assert all(env.observation_space(seat).contains(view)
                   for seat, view in views.items())
        snapshot = env.save_snapshot()
        advanced, *_ = env.step({seat: 0 for seat in env.possible_agents})
        restored, _ = env.restore_snapshot(snapshot)
        assert all(np.array_equal(views[seat]["own_role_features"],
                                      restored[seat]["own_role_features"])
                   for seat in env.possible_agents)
        replayed, *_ = env.step({seat: 0 for seat in env.possible_agents})
        assert all(np.array_equal(advanced[seat]["own_role_features"],
                                      replayed[seat]["own_role_features"])
                   for seat in env.possible_agents)

    with ThawParallelEnv(str(path)) as env:
        raw, _ = env.reset(seed=9)
        assert all("own_role_features" not in row for row in raw.values())
        assert all("own_role_features" not in env.observation_space(seat).spaces
                   for seat in env.possible_agents)


@requires_sim
def test_live_gather_duration_roles_are_seat_local_and_masked(tmp_path):
    config = toml.load("episodes/level0_12x.toml")
    config["max_ticks"] = 12
    config["params"]["gather_duration"] = 6
    config["agents"]["gather_speed_multipliers"] = [1.0, 2.0]
    path = tmp_path / "numeric_gather_roles.toml"
    path.write_text(toml.dumps(config))

    with ThawNumericParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=9)
        assert [views[seat]["own_role_features"][3] for seat in env.possible_agents] == [6, 3]
        assert all(view["own_role_mask"].tolist() == [0, 1, 0, 1]
                   for view in views.values())
        assert all(env.observation_space(seat).contains(view)
                   for seat, view in views.items())

    with ThawCatalogParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=9)
        assert [views[seat]["own_role_features"][3] for seat in env.possible_agents] == [6, 3]
        assert all(env.observation_space(seat).contains(view)
                   for seat, view in views.items())

    with ThawNumericParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=9)
        assert all("own_role_features" not in view for view in views.values())


@requires_sim
def test_live_scout_and_limited_sight_roles_use_their_own_filtered_views(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 12
    config["agents"]["perception_ranges"] = [160.0, 20.0]
    config["agents"]["movement_speed_multipliers"] = [1.0, 2.0]
    config["agents"]["inventory_slots_by_agent"] = [1, 3]
    path = tmp_path / "numeric_scout_and_limited.toml"
    path.write_text(toml.dumps(config))

    with ThawNumericParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=7)
        scout = views["scientist_0"]
        limited = views["scientist_1"]
        base_speed = config["params"]["movement_speed"]
        np.testing.assert_allclose(scout["own_role_features"],
                                   [base_speed, 1.0, 160.0, 0.0])
        np.testing.assert_allclose(limited["own_role_features"],
                                   [base_speed * 2, 3.0, 20.0, 0.0])
        assert scout["own_role_mask"].tolist() == [1, 1, 1, 0]
        assert limited["own_role_mask"].tolist() == [1, 1, 1, 0]
        assert scout["visible_resource_mask"].sum() > 0
        assert limited["visible_resource_mask"].sum() == 0
        assert all(env.observation_space(seat).contains(view)
                   for seat, view in views.items())
        assert "wire_json" not in limited

    with ThawCatalogParallelEnv(str(path), own_role_features=True) as env:
        views, _ = env.reset(seed=7)
        for seat, expected_range in (("scientist_0", 160.0),
                                     ("scientist_1", 20.0)):
            assert views[seat]["own_role_features"][2] == expected_range
            assert env.observation_space(seat).contains(views[seat])
        assert views["scientist_0"]["visible_resource_mask"].sum() > 0
        assert views["scientist_1"]["visible_resource_mask"].sum() == 0


@requires_sim
def test_official_spaces_accept_opt_in_numeric_and_catalog_roles(tmp_path):
    config = toml.load("episodes/level0_12x.toml")
    config["max_ticks"] = 20
    config["agents"]["movement_speed_multipliers"] = [1.0, 2.0]
    config["agents"]["inventory_slots_by_agent"] = [1, 3]
    path = tmp_path / "role_space_checks.toml"
    path.write_text(toml.dumps(config))

    with ThawNumericSeatEnv(str(path), own_role_features=True) as env:
        check_env(env, skip_render_check=True)
    with ThawCatalogSeatEnv(str(path), own_role_features=True) as env:
        check_env(env, skip_render_check=True)
    parallel_api_test(ThawNumericParallelEnv(str(path), own_role_features=True),
                      num_cycles=3)
    parallel_api_test(ThawCatalogParallelEnv(str(path), own_role_features=True),
                      num_cycles=3)
