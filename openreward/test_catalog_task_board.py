"""Filtered task-board choices in numeric scientist action catalogs."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.catalog_actions import CANDIDATE_CAPACITY
from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.python_api import Transition


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def _choices(view, kind):
    return [index for index in range(CANDIDATE_CAPACITY)
            if view["candidate_mask"][index]
            and view["candidate_kinds"][index] == kind]


def _report(view, route_id):
    return next(index for index, present in enumerate(view["shared_route_mask"])
                if present and view["shared_route_ids"][index] == route_id)


@requires_sim
def test_single_scientist_claims_and_releases_real_board_note(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["team_markers"] = {"ttl_ticks": 20}
    path = tmp_path / "catalog_board.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogSeatEnv(str(path), seat="scientist_1") as env:
        view, _ = env.reset(seed=4)
        assert not _choices(view, 9) and not _choices(view, 10)
        turn = env._binding.step({
            0: {"SetTeamMarker": {"text": "restore power \u03b1"}}, 1: "Noop",
        })
        view = env._view(turn)
        claim = _choices(view, 9)
        assert len(claim) == 1
        assert view["candidate_target_ids"][claim[0]] == 0
        assert view["candidate_task_updated_ticks"][claim[0]] == turn.tick
        text_length = int(view["candidate_task_text_lengths"][claim[0]])
        assert bytes(view["candidate_task_text_bytes"][claim[0], :text_length]).decode(
            "utf-8") == "restore power \u03b1"
        assert not _choices(view, 10)
        assert env._commands[claim[0]] == {"ClaimTeamTask": {
            "owner": 0, "updated_tick": turn.tick, "text": "restore power \u03b1",
        }}

        view, _, _, _, _ = env.step(claim[0])
        wire = env._binding._bridge.get_observation_at_tick(1, int(view["tick"][0]))
        assert wire["team_markers"][0]["claimed_by"] == 1
        assert not _choices(view, 9)
        release = _choices(view, 10)
        assert len(release) == 1
        assert view["candidate_task_updated_ticks"][release[0]] == turn.tick
        assert env._commands[release[0]] == {"ReleaseTeamTask": {
            "owner": 0, "updated_tick": turn.tick,
        }}

        view, _, _, _, _ = env.step(release[0])
        wire = env._binding._bridge.get_observation_at_tick(1, int(view["tick"][0]))
        assert "claimed_by" not in wire["team_markers"][0]
        assert _choices(view, 9) and not _choices(view, 10)


@requires_sim
def test_parallel_scientist_claims_and_releases_real_board_note(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["team_markers"] = {"ttl_ticks": 20}
    path = tmp_path / "catalog_parallel_board.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        env.reset(seed=4)
        turn = env._binding.step({
            0: {"SetTeamMarker": {"text": "restore power \u03b1"}}, 1: "Noop",
        })
        views = env._views(turn)
        claim = _choices(views["scientist_1"], 9)
        assert len(claim) == 1
        views, _, _, _, infos = env.step({
            "scientist_0": 0, "scientist_1": claim[0],
        })
        assert infos["scientist_1"]["tick"] == turn.tick + 1
        wire = env._binding._bridge.get_observation_at_tick(
            1, int(views["scientist_1"]["tick"][0]))
        assert wire["team_markers"][0]["claimed_by"] == 1
        release = _choices(views["scientist_1"], 10)
        assert len(release) == 1
        views, _, _, _, _ = env.step({
            "scientist_0": 0, "scientist_1": release[0],
        })
        wire = env._binding._bridge.get_observation_at_tick(
            1, int(views["scientist_1"]["tick"][0]))
        assert "claimed_by" not in wire["team_markers"][0]
        assert _choices(views["scientist_1"], 9)


@requires_sim
def test_parallel_board_rows_use_only_each_seats_filtered_wire():
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        note = {"owner": 0, "zone_id": 0, "text": "check route",
                "updated_tick": 1, "age_ticks": 0, "ticks_remaining": 20}
        wires[0]["team_markers"] = [note]
        views = env._views(Transition(1, wires, False, None))
        first, second = views["scientist_0"], views["scientist_1"]
        assert len(_choices(first, 9)) == 1
        assert not _choices(second, 9) and not _choices(second, 10)
        assert not second["candidate_task_text_lengths"].any()
        assert not second["candidate_task_updated_ticks"].any()
        assert env._commands["scientist_0"][_choices(first, 9)[0]] == {
            "ClaimTeamTask": {"owner": 0, "updated_tick": 1, "text": "check route"}}

        # A peer's note cannot change the first scientist's candidate table.
        wires[1]["team_markers"] = [{**note, "owner": 1, "claimed_by": 1}]
        after = env._views(Transition(1, wires, False, None))
        for key in first:
            np.testing.assert_array_equal(first[key], after["scientist_0"][key])
        assert len(_choices(after["scientist_1"], 10)) == 1
        assert not _choices(after["scientist_1"], 9)

        wires[1]["quarantined_until"] = [{"agent_id": 1, "until_tick": 30}]
        after = env._views(Transition(1, wires, False, None))
        assert not _choices(after["scientist_1"], 9)
        assert not _choices(after["scientist_1"], 10)
        assert len(_choices(after["scientist_0"], 9)) == 1

        wires[0]["team_markers"] = [note, note]
        with pytest.raises(RuntimeError, match="duplicate task owner"):
            env._views(Transition(1, wires, False, None))
        wires[0]["team_markers"] = [{**note, "owner": owner}
                                      for owner in range(CANDIDATE_CAPACITY)]
        with pytest.raises(RuntimeError, match="exceeding catalog capacity"):
            env._views(Transition(1, wires, False, None))
        wires[0]["team_markers"] = [{**note, "text": "x" * 65}]
        with pytest.raises(ValueError, match="task text exceeds catalog capacity"):
            env._views(Transition(1, wires, False, None))


@requires_sim
def test_route_catalog_requires_the_same_seats_visible_route_offer():
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        route_id = wires[0]["visible_routes"][0]["route_id"]
        wires[0]["available_actions"]["can_publish_route"] = [route_id]
        wires[1]["available_actions"]["can_publish_route"] = []
        views = env._views(Transition(1, wires, False, None))
        offered = _choices(views["scientist_0"], 16)
        assert len(offered) == 1
        assert views["scientist_0"]["candidate_target_ids"][offered[0]] == route_id
        assert env._commands["scientist_0"][offered[0]] == {
            "PublishRoute": {"route_id": route_id}}
        assert not _choices(views["scientist_1"], 16)

        wires[1]["available_actions"]["can_publish_route"] = [route_id]
        wires[1]["visible_routes"] = []
        with pytest.raises(RuntimeError, match="not in this seat's view"):
            env._views(Transition(1, wires, False, None))


@requires_sim
def test_parallel_publishes_hidden_route_as_dated_numeric_report(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 20
    config["agents"]["perception_range"] = 1.0
    config["params"]["movement_speed"] = 10_000.0
    config["shared_routes"] = {"ttl_ticks": 4, "max_entries": 1}
    path = tmp_path / "catalog_shared_routes.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=7)
        assert not views["scientist_0"]["shared_route_mask"].any()
        assert not views["scientist_1"]["shared_route_mask"].any()
        move = next(index for index in _choices(views["scientist_0"], 2)
                    if views["scientist_0"]["candidate_target_ids"][index] == 3)
        for step in range(8):
            views, _, _, _, _ = env.step({
                "scientist_0": move if step == 0 else 1,
                "scientist_1": 0,
            })
            publish = [index for index in _choices(views["scientist_0"], 16)
                       if views["scientist_0"]["candidate_target_ids"][index] == 4]
            if publish:
                break
        else:
            pytest.fail("scientist did not reach the visible route offer")
        assert not any(views["scientist_1"]["candidate_target_ids"][index] == 4
                       for index in _choices(views["scientist_1"], 16))
        assert not views["scientist_1"]["shared_route_mask"].any()
        assert env.observation_space("scientist_0").contains(views["scientist_0"])
        tick = int(views["scientist_0"]["tick"][0])
        with pytest.raises(ValueError, match="outside"):
            env.step({"scientist_0": 96, "scientist_1": 0})

        views, _, _, _, infos = env.step({
            "scientist_0": publish[0], "scientist_1": 95,
        })
        assert int(views["scientist_0"]["tick"][0]) == tick + 1
        assert infos["scientist_1"]["masked_action"] == 95
        for agent in env.possible_agents:
            view = views[agent]
            row = _report(view, 4)
            assert view["shared_route_owners"][row] == 0
            assert view["shared_route_zone_ids"][row].tolist() == [3, 4]
            assert view["shared_route_traversable"][row] == 1
            assert view["shared_route_terrain_codes"][row] == 1
            assert view["shared_route_thaw_levels"][row] == 0.0
            assert view["shared_route_timing"][row].tolist() == [
                int(view["tick"][0]), 0, 4,
            ]
            assert env.observation_space(agent).contains(view)
        hidden = env._binding._bridge.get_observation_at_tick(
            1, int(views["scientist_1"]["tick"][0]))
        assert 4 not in {row["route_id"] for row in hidden["visible_routes"]}
        assert hidden["last_action_outcome"]["action_submitted"]["action_type"] == "noop"

        views, _, _, _, _ = env.step({"scientist_0": 0, "scientist_1": 0})
        row = _report(views["scientist_1"], 4)
        assert views["scientist_1"]["shared_route_timing"][row, 1:].tolist() == [1, 3]


@requires_sim
def test_gymnasium_team_sees_published_numeric_route_report(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 5
    config["shared_routes"] = {"ttl_ticks": 4, "max_entries": 2}
    path = tmp_path / "catalog_team_routes.toml"
    path.write_text(toml.dumps(config))
    with ThawCatalogTeamEnv(str(path)) as env:
        views, _ = env.reset(seed=7)
        first = views["scientist_0"]
        publish = _choices(first, 16)[0]
        route_id = int(first["candidate_target_ids"][publish])
        views, _, _, _, info = env.step([publish, 0])
        assert info["tick"] == 2
        assert _report(views["scientist_1"], route_id) == 0
        assert env.observation_space.contains(views)


@requires_sim
def test_shared_route_rows_use_only_this_seats_filtered_board():
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        route = {**deepcopy(wires[0]["visible_routes"][0]),
                 "traversable": False, "terrain": "flooded"}
        report = {"owner": 1, "route": route, "updated_tick": 1,
                  "age_ticks": 0, "ticks_remaining": 4}
        wires[1]["shared_routes"] = [report]
        wires[1]["visible_routes"] = []
        wires[1]["available_actions"]["can_publish_route"] = []
        views = env._views(Transition(1, wires, False, None))
        assert not views["scientist_0"]["shared_route_mask"].any()
        for key in ("shared_route_ids", "shared_route_zone_ids",
                    "shared_route_owners", "shared_route_traversable",
                    "shared_route_terrain_codes", "shared_route_thaw_levels",
                    "shared_route_timing"):
            assert not views["scientist_0"][key].any()
        row = _report(views["scientist_1"], route["route_id"])
        assert views["scientist_1"]["shared_route_traversable"][row] == 0
        assert views["scientist_1"]["shared_route_terrain_codes"][row] == 4
        first = views["scientist_0"]
        wires[1]["shared_routes"] = []
        after = env._views(Transition(1, wires, False, None))
        for key in first:
            np.testing.assert_array_equal(after["scientist_0"][key], first[key])

        other_route = deepcopy(wires[0]["visible_routes"][1])
        wires[1]["shared_routes"] = [
            {**report, "route": other_route}, report,
        ]
        ordered = env._views(Transition(1, wires, False, None))["scientist_1"]
        assert ordered["shared_route_ids"][ordered["shared_route_mask"].astype(bool)].tolist() == [
            route["route_id"], other_route["route_id"],
        ]

        wires[1]["shared_routes"] = [report, report]
        with pytest.raises(RuntimeError, match="duplicate shared route"):
            env._views(Transition(1, wires, False, None))
        wires[1]["shared_routes"] = [report] * 33
        with pytest.raises(RuntimeError, match="board exceeds catalog capacity"):
            env._views(Transition(1, wires, False, None))
        wires[1]["shared_routes"] = [{**report, "route": {**route, "route_id": 999}}]
        with pytest.raises(RuntimeError, match="disagrees with public map"):
            env._views(Transition(1, wires, False, None))
