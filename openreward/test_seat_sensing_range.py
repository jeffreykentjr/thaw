"""A scout and a limited-sight scientist receive different live seat views."""

import sys
from pathlib import Path
from types import SimpleNamespace

import toml
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "baselines"))
from human_seat import HumanSeatRun, build_seat_episode
from llm_agent import fog_strategy_hint
from openreward.observation import (format_observation, is_fogged_episode,
                                    render_observation_json)
from openreward.python_api import ThawMultiSeat
from openreward.server import ThawEnvironment
from tools.seat.replay_views import _hello as replay_hello


def _episode(tmp_path, ranges):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 12
    config["agents"]["perception_ranges"] = ranges
    config["shared_routes"] = {"ttl_ticks": 20, "max_entries": 8}
    path = tmp_path / "seat_sensing.toml"
    path.write_text(toml.dumps(config))
    return str(path)


def test_scout_sees_far_site_route_and_offer_while_same_position_teammate_does_not(tmp_path):
    config = _episode(tmp_path, [160.0, 20.0])
    with ThawMultiSeat() as env:
        turn = env.reset(config, seed=7)
        assert env.episode_info["fogged_seat_present"] is True
        assert is_fogged_episode(env.episode_info)
        scout, limited = turn.observations[0], turn.observations[1]
        assert scout["self_state"]["position"] == limited["self_state"]["position"]
        assert scout["own_perception_range"] == 160.0
        assert limited["own_perception_range"] == 20.0
        assert 1 in {zone["zone_id"] for zone in scout["visible_zones"]}
        assert 1 not in {zone["zone_id"] for zone in limited["visible_zones"]}
        assert 1 in {node["zone_id"] for node in scout["visible_resources"]}
        assert not limited["visible_resources"]
        assert 2 in {route["route_id"] for route in scout["visible_routes"]}
        assert 2 not in {route["route_id"] for route in limited["visible_routes"]}
        assert 2 in scout["available_actions"]["can_publish_route"]
        assert 2 not in limited["available_actions"]["can_publish_route"]

        scout_text = format_observation(0, scout, {0: scout}, env.episode_info)
        limited_text = format_observation(1, limited, {1: limited}, env.episode_info)
        assert "Sight range: 160 units" in scout_text
        assert "Sight range: 20 units" in limited_text
        scout_json = render_observation_json(0, scout, {0: scout}, env.episode_info)
        limited_json = render_observation_json(1, limited, {1: limited}, env.episode_info)
        assert scout_json["agent"]["perception_range"] == 160.0
        assert limited_json["agent"]["perception_range"] == 20.0
        assert all("perception_range" not in teammate for teammate in limited_json["team"])
        assert all("perception_range" not in teammate for teammate in scout_json["team"])
        assert build_seat_episode(
            env.episode_info, own_perception_range=limited["own_perception_range"]
        )["perception_range"] == 20.0
        assert build_seat_episode(
            env.episode_info, own_perception_range=scout["own_perception_range"]
        )["perception_range"] == 160.0

        saved = env.save_snapshot()
        rejected = env.step({1: {"PublishRoute": {"route_id": 2}}})
        assert rejected.observations[1]["last_action_outcome"]["result"] != "success"
        assert not rejected.observations[0].get("shared_routes")
        published = env.step({0: {"PublishRoute": {"route_id": 2}}})
        assert [r["route"]["route_id"] for r in published.observations[0]["shared_routes"]] == [2]
        assert env.restore_snapshot(saved) == turn
        assert env.step({1: {"PublishRoute": {"route_id": 2}}}) == rejected
        assert env.step({0: {"PublishRoute": {"route_id": 2}}}) == published


def test_runner_prompt_hides_node_directory_from_limited_seat(tmp_path):
    config = _episode(tmp_path, [160.0, 20.0])
    with_capacity = toml.load(config)
    with_capacity["agents"]["inventory_slots_by_agent"] = [1, 3]
    Path(config).write_text(toml.dumps(with_capacity))
    env = ThawEnvironment({"config": config, "synchronous": True, "seed": 7})
    try:
        env.setup()
        env.configure_fog_views(per_agent=True)
        assert env.fogged
        limited_prompt = env.get_prompt(1)[0].text
        scout_prompt = env.get_prompt(0)[0].text
        assert "NODE DIRECTORY" not in limited_prompt
        assert "NODE DIRECTORY" not in scout_prompt
        assert "AGENT 0 (you commanded this agent)" not in limited_prompt
        assert "AGENT 1 (you commanded this agent)" not in scout_prompt
        assert "Sight range: 20 units" in limited_prompt
        assert "Sight range: 160 units" in scout_prompt
        assert "own configured sight range" in fog_strategy_hint(
            env.episode_info, per_agent=False
        )
        for seat_id, expected_range, expected_slots in ((0, 160.0, 1), (1, 20.0, 3)):
            hello = {}
            seat = HumanSeatRun.__new__(HumanSeatRun)
            seat.args = SimpleNamespace(seat_disclose_teammates="off")
            seat.env = env
            seat.seat = seat_id
            seat.agent_count = 2
            seat.loop = SimpleNamespace(
                ctx=SimpleNamespace(system_msg={"content": "test"}), tools=[])
            seat.session = SimpleNamespace(set_hello=lambda **value: hello.update(value))
            seat.set_hello(scripted_seats={}, model="test")
            assert hello["episode_map"]["perception_range"] == expected_range
            assert hello["episode_map"]["inventory_slots"] == expected_slots
            replay_episode = replay_hello(env, {}, seat_id, "a" * 64)["episode"]
            assert replay_episode["perception_range"] == expected_range
            assert replay_episode["inventory_slots"] == expected_slots
    finally:
        env.teardown()


def test_full_sight_per_seat_config_preserves_full_vision_prompt_rule(tmp_path):
    config = _episode(tmp_path, [10000.0, 10000.0])
    roles = toml.load(config)
    roles["agents"]["inventory_slots_by_agent"] = [1, 3]
    roles["agents"]["movement_speed_multipliers"] = [1.0, 2.0]
    Path(config).write_text(toml.dumps(roles))
    with ThawMultiSeat() as env:
        turn = env.reset(config, seed=7)
        assert env.episode_info["fogged_seat_present"] is False
        assert not is_fogged_episode(env.episode_info)
        assert {node["node_id"] for node in turn.observations[0]["visible_resources"]} == {
            node["node_id"] for node in turn.observations[1]["visible_resources"]
        }
    runner = ThawEnvironment({"config": config, "synchronous": True, "seed": 7})
    try:
        runner.setup()
        assert not runner.fogged
        central = runner.get_prompt()[0].text
        assert "NODE DIRECTORY (initial nodes per zone" in central
        assert "You control all 2 agents." in central
        for seat_id, slots in ((0, 1), (1, 3)):
            prompt = runner.get_prompt(seat_id)[0].text
            own = runner.bridge.get_latest_observation(seat_id)
            assert f"You control scientist {seat_id} only." in prompt
            assert "You control all" not in prompt
            assert f"AGENT {seat_id} (you commanded this agent)" in prompt
            assert f"AGENT {1-seat_id} (you commanded this agent)" not in prompt
            assert "NODE DIRECTORY (initial nodes per zone" in prompt
            assert f"Movement speed: {own['own_movement_speed']:.3f} units/tick" in prompt
            inventory_line = next(line for line in prompt.splitlines() if line.startswith("  Inventory:"))
            assert inventory_line.count("empty") == slots
            assert "four slots" not in prompt and "4 inventory slots" not in prompt
    finally:
        runner.teardown()


def test_movement_energy_follows_actual_distance_for_separate_speeds(tmp_path):
    config = toml.load(_episode(tmp_path, [10000.0, 10000.0]))
    config["params"]["movement_speed"] = 2.0
    config["params"]["base_move_cost"] = 0.5
    config["agents"]["movement_speed_multipliers"] = [1.0, 2.0]
    config["map"]["routes"][0]["base_traversal_cost"] = 2.0
    config["weather"] = {"events": [dict(start_tick=1, end_tick=5, route_ids=[0],
                                        travel_speed_multiplier=0.5)]}
    path = tmp_path / "movement_energy.toml"
    path.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        before = env.reset(str(path), seed=9001)
        target = next(z["position"] for z in config["map"]["zones"] if z["zone_id"] == 1)
        after = env.step({i: {"Move": {"target": target}} for i in (0, 1)})
        for seat_id, distance in ((0, 1.0), (1, 2.0)):
            start = before.observations[seat_id]["self_state"]
            end = after.observations[seat_id]["self_state"]
            traveled = ((end["position"]["x"] - start["position"]["x"])**2
                        + (end["position"]["y"] - start["position"]["y"])**2)**0.5
            assert traveled == pytest.approx(distance)
            assert end["location"]["kind"] == "on_route"
            assert start["energy"] - end["energy"] == pytest.approx(0.5 * traveled * 2.0, abs=1e-5)


def test_sight_and_carrying_roles_coexist_without_cross_seat_fields(tmp_path):
    config = toml.load(_episode(tmp_path, [160.0, 20.0]))
    config["agents"]["inventory_slots_by_agent"] = [1, 3]
    path = tmp_path / "sight_and_carrying.toml"
    path.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        turn = env.reset(str(path), seed=7)
        scout, carrier = turn.observations[0], turn.observations[1]
        assert (scout["own_perception_range"], len(scout["self_state"]["inventory"])) == (160, 1)
        assert (carrier["own_perception_range"], len(carrier["self_state"]["inventory"])) == (20, 3)
        assert scout["visible_resources"] and not carrier["visible_resources"]
        scout_json = render_observation_json(0, scout, {0: scout}, env.episode_info)
        carrier_json = render_observation_json(1, carrier, {1: carrier}, env.episode_info)
        assert scout_json["mechanics"]["inventory_slots"] == 1
        assert carrier_json["mechanics"]["inventory_slots"] == 3
        assert all("perception_range" not in member for member in carrier_json["team"])
        saved = env.save_snapshot()
        advanced = env.step({0: "Noop", 1: "Noop"})
        assert env.restore_snapshot(saved) == turn
        assert env.step({0: "Noop", 1: "Noop"}) == advanced
