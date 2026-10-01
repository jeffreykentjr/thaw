"""Numeric catalog notes use filtered recipients and bandwidth."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.catalog_actions import (
    KIND_NAMES, MESSAGE_INBOX_CAPACITY, MESSAGE_NOTE_TEMPLATES,
)
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.python_api import Transition


def _requires_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


def _messages(view, *, broadcast=False):
    broadcast_rows = view.get("candidate_message_broadcast")
    return [row for row in np.flatnonzero(view["candidate_mask"])
            if view["candidate_kinds"][row] == KIND_NAMES.index("SendMessage")
            and bool(broadcast_rows[row] if broadcast_rows is not None else 0)
            == broadcast]


def _episode(tmp_path, *, count=2):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 12
    config["agents"]["count"] = count
    config["agents"]["bandwidth"]["delivery_delay_ticks"] = 2
    path = tmp_path / "catalog_messages.toml"
    path.write_text(toml.dumps(config))
    return str(path)


def test_broadcast_note_reaches_two_filtered_inboxes_and_replays(tmp_path):
    _requires_sim()
    config = _episode(tmp_path, count=3)
    with ThawCatalogParallelEnv(config, message_actions=True) as env:
        views, _ = env.reset(seed=4)
        first = views["scientist_0"]
        directed = _messages(first)
        broadcast = _messages(first, broadcast=True)
        assert len(directed) == 6
        assert {int(first["candidate_target_ids"][row]) for row in directed} == {1, 2}
        assert [int(first["candidate_message_template_codes"][row])
                for row in broadcast] == [1, 2, 3]
        assert all(first["candidate_target_ids"][row] == 0 for row in broadcast)
        assert all(env.observation_space(agent).contains(view)
                   for agent, view in views.items())
        saved = env.save_snapshot()

        def send_and_wait():
            deliveries = []
            for step in range(3):
                local, _, _, _, _ = env.step({
                    "scientist_0": broadcast[0] if step == 0 else 0,
                    "scientist_1": 0, "scientist_2": 0,
                })
                rows = []
                for seat in range(3):
                    view = local[f"scientist_{seat}"]
                    tick = int(view["tick"][0])
                    wire = env._binding._bridge.get_observation_at_tick(seat, tick)
                    matching = [msg for msg in wire["messages"] if
                                msg["payload"] == {"Note": {
                                    "text": MESSAGE_NOTE_TEMPLATES[0]}}]
                    inbox = np.flatnonzero(view["message_inbox_mask"])
                    assert len(inbox) == len(matching)
                    rows.append([(int(view["message_inbox_senders"][row]),
                                  int(view["message_inbox_template_codes"][row]),
                                  int(view["message_inbox_delivery_ticks"][row]),
                                  int(view["message_inbox_age_ticks"][row]))
                                 for row in inbox])
                deliveries.append(rows)
            return deliveries

        first_delivery = send_and_wait()
        assert first_delivery[:2] == [[[], [], []], [[], [], []]]
        assert first_delivery[-1] == [[], [(0, 1, 4, 2)], [(0, 1, 4, 2)]]
        restored, _ = env.restore_snapshot(saved)
        for seat in range(3):
            agent = f"scientist_{seat}"
            for field in views[agent]:
                np.testing.assert_array_equal(views[agent][field], restored[agent][field])
        assert send_and_wait() == first_delivery
        env.restore_snapshot(saved)
        for _ in range(3):
            control, _, _, _, _ = env.step({agent: 0 for agent in env.agents})
            assert all(not view["message_inbox_mask"].any()
                       for view in control.values())

    with ThawCatalogTeamEnv(config, message_actions=True) as team:
        gym_views, _ = team.reset(seed=4)
        gym_broadcast = _messages(gym_views["scientist_0"], broadcast=True)[0]
        gym_views, _, _, _, _ = team.step([gym_broadcast, 0, 0])
        for _ in range(2):
            gym_views, _, _, _, _ = team.step([0, 0, 0])
        assert [int(gym_views[f"scientist_{seat}"]["message_inbox_mask"].sum())
                for seat in range(3)] == [0, 1, 1]


def test_directed_note_delays_and_replays_from_team_snapshot(tmp_path):
    _requires_sim()
    config = _episode(tmp_path)
    with ThawCatalogParallelEnv(config, message_actions=True) as env:
        views, _ = env.reset(seed=4)
        first = views["scientist_0"]
        rows = _messages(first)
        assert [int(first["candidate_message_template_codes"][row])
                for row in rows] == [1, 2, 3]
        assert {int(first["candidate_target_ids"][row]) for row in rows} == {1}
        assert first["message_bandwidth_remaining"][0] == 10
        assert all(env.observation_space(agent).contains(view)
                   for agent, view in views.items())
        saved = env.save_snapshot()
        selected = rows[0]

        def send_and_wait():
            local, _, _, _, _ = env.step({"scientist_0": selected,
                                           "scientist_1": 0})
            inbox = []
            for _ in range(3):
                tick = int(local["scientist_1"]["tick"][0])
                wire = env._binding._bridge.get_observation_at_tick(1, tick)
                view = local["scientist_1"]
                rows = np.flatnonzero(view["message_inbox_mask"])
                inbox.append([(int(view["message_inbox_senders"][row]),
                               int(view["message_inbox_template_codes"][row]),
                               int(view["message_inbox_delivery_ticks"][row]),
                               int(view["message_inbox_age_ticks"][row]))
                              for row in rows])
                assert not local["scientist_0"]["message_inbox_mask"].any()
                assert len(rows) == len([
                    row for row in wire["messages"]
                    if row["payload"] == {"Note": {
                        "text": MESSAGE_NOTE_TEMPLATES[0]}}])
                local, _, _, _, _ = env.step({"scientist_0": 0,
                                               "scientist_1": 0})
            return inbox

        first_delivery = send_and_wait()
        assert not first_delivery[0]
        assert sum(len(messages) for messages in first_delivery) == 1
        assert first_delivery[-1] == [(0, 1, 4, 2)]
        restored, _ = env.restore_snapshot(saved)
        for field in first:
            np.testing.assert_array_equal(first[field], restored["scientist_0"][field])
        assert _messages(restored["scientist_0"]) == rows
        assert send_and_wait() == first_delivery
        env.restore_snapshot(saved)
        for _ in range(4):
            control, _, _, _, _ = env.step({"scientist_0": 0,
                                             "scientist_1": 0})
            assert all(not view["message_inbox_mask"].any()
                       for view in control.values())


def test_offers_use_each_seats_filtered_range_and_budget(tmp_path):
    _requires_sim()
    config = _episode(tmp_path)
    with ThawCatalogParallelEnv(config, message_actions=True) as env:
        env.reset(seed=4)
        wires = {seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
                 for seat in (0, 1)}
        wires[0]["available_actions"]["can_send_message"] = {
            "bandwidth_remaining": 1, "agents_in_comm_range": [1]}
        wires[1]["available_actions"]["can_send_message"] = {
            "bandwidth_remaining": 10, "agents_in_comm_range": []}
        views = env._views(Transition(1, wires, False, None))
        first, second = views["scientist_0"], views["scientist_1"]
        assert [int(first["candidate_message_template_codes"][row])
                for row in _messages(first)] == [1]
        assert [int(first["candidate_message_template_codes"][row])
                for row in _messages(first, broadcast=True)] == [1]
        assert not _messages(second)
        assert not _messages(second, broadcast=True)
        assert first["message_bandwidth_remaining"][0] == 1
        assert second["message_bandwidth_remaining"][0] == 10
        wires[0]["available_actions"]["can_send_message"]["bandwidth_remaining"] = 0
        blocked = env._views(Transition(1, wires, False, None))["scientist_0"]
        assert not _messages(blocked)
        assert not _messages(blocked, broadcast=True)
        assert blocked["message_bandwidth_remaining"][0] == 0
        wires[0]["available_actions"]["can_send_message"]["bandwidth_remaining"] = 10
        wires[0]["quarantined_until"] = [{"agent_id": 0, "until_tick": 8}]
        quarantined = env._views(Transition(1, wires, False, None))["scientist_0"]
        assert not _messages(quarantined)
        assert not _messages(quarantined, broadcast=True)
        wires[0]["messages"] = [
            {"sender": 1, "tick": 1,
             "payload": {"Note": {"text": MESSAGE_NOTE_TEMPLATES[0]}}}
            for _ in range(MESSAGE_INBOX_CAPACITY + 1)
        ]
        with pytest.raises(RuntimeError, match="message inbox exceeds catalog capacity"):
            env._views(Transition(1, wires, False, None))

    with ThawCatalogParallelEnv(config) as default:
        default_view = default.reset(seed=4)[0]["scientist_0"]
        assert "candidate_message_template_codes" not in default_view
        assert "message_bandwidth_remaining" not in default_view
        assert "message_inbox_mask" not in default_view
        assert "candidate_message_broadcast" not in default_view
        assert not _messages(default_view)
    with ThawCatalogSeatEnv(config, message_actions=True) as single:
        view, _ = single.reset(seed=4)
        assert _messages(view)
    with ThawCatalogTeamEnv(config, message_actions=True) as team:
        views, _ = team.reset(seed=4)
        assert _messages(views["scientist_0"])

    no_bandwidth = toml.load(config)
    no_bandwidth["agents"]["bandwidth"].update(max=0, refill_per_tick=0)
    blocked_path = tmp_path / "catalog_no_bandwidth.toml"
    blocked_path.write_text(toml.dumps(no_bandwidth))
    with ThawCatalogParallelEnv(str(blocked_path), message_actions=True) as env:
        views, _ = env.reset(seed=4)
        assert all(view["message_bandwidth_remaining"][0] == 0
                   and not _messages(view)
                   and not _messages(view, broadcast=True)
                   for view in views.values())
