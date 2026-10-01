"""Numeric task-note templates and a two-scientist post and claim path."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.catalog_actions import (
    CANDIDATE_CAPACITY, KIND_NAMES, TASK_NOTE_TEMPLATES,
)
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.python_api import Transition


def _choices(view, kind):
    code = KIND_NAMES.index(kind)
    return [index for index in range(CANDIDATE_CAPACITY)
            if view["candidate_mask"][index]
            and view["candidate_kinds"][index] == code]


def _text(view, index):
    length = int(view["candidate_task_text_lengths"][index])
    return bytes(view["candidate_task_text_bytes"][index, :length]).decode("utf-8")


def _requires_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


def _episode(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 20
    config["team_markers"] = {"ttl_ticks": 15}
    path = tmp_path / "catalog_task_notes.toml"
    path.write_text(toml.dumps(config))
    return str(path)


def test_two_scientists_post_and_claim_with_numeric_rows(tmp_path):
    _requires_sim()
    with ThawCatalogParallelEnv(_episode(tmp_path)) as env:
        views, _ = env.reset(seed=4)
        first = views["scientist_0"]
        post = next(index for index in _choices(first, "SetTeamMarker")
                    if first["candidate_task_template_codes"][index] == 2)
        assert _text(first, post) == TASK_NOTE_TEMPLATES[1] == "Deliver heat cells"
        assert len(_choices(views["scientist_1"], "SetTeamMarker")) == 3
        views, _, _, _, infos = env.step({"scientist_0": post, "scientist_1": 0})
        assert infos["scientist_0"]["tick"] == 2

        second = views["scientist_1"]
        claim = next(index for index in _choices(second, "ClaimTeamTask")
                     if second["candidate_target_ids"][index] == 0)
        assert _text(second, claim) == TASK_NOTE_TEMPLATES[1]
        assert second["candidate_task_template_codes"][claim] == 0
        assert second["candidate_task_updated_ticks"][claim] == 2
        views, _, _, _, _ = env.step({"scientist_0": 0, "scientist_1": claim})
        wire = env._binding._bridge.get_observation_at_tick(
            1, int(views["scientist_1"]["tick"][0]))
        assert wire["team_markers"][0]["claimed_by"] == 1
        assert wire["team_markers"][0]["text"] == TASK_NOTE_TEMPLATES[1]


def test_template_offers_are_seat_filtered_and_quarantine_masks_them(tmp_path):
    _requires_sim()
    with ThawCatalogParallelEnv(_episode(tmp_path)) as env:
        env.reset(seed=4)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        wires[1]["available_actions"]["can_set_team_marker"] = None
        views = env._views(Transition(1, wires, False, None))
        first, second = views["scientist_0"], views["scientist_1"]
        assert [int(first["candidate_task_template_codes"][index])
                for index in _choices(first, "SetTeamMarker")] == [1, 2, 3]
        assert not _choices(second, "SetTeamMarker")
        assert not second["candidate_task_template_codes"].any()

        wires[1]["available_actions"]["can_set_team_marker"] = {
            "ttl_ticks": 15, "max_text_bytes": 15,
        }
        after = env._views(Transition(1, wires, False, None))
        for field in first:
            np.testing.assert_array_equal(first[field], after["scientist_0"][field])
        offered = _choices(after["scientist_1"], "SetTeamMarker")
        assert [int(after["scientist_1"]["candidate_task_template_codes"][index])
                for index in offered] == [3]

        wires[1]["quarantined_until"] = [{"agent_id": 1, "until_tick": 30}]
        wires[1]["team_markers"] = [{
            "owner": 0, "zone_id": 0, "text": "Restore power",
            "updated_tick": 1, "age_ticks": 0, "ticks_remaining": 15,
        }]
        after = env._views(Transition(1, wires, False, None))
        assert not _choices(after["scientist_1"], "SetTeamMarker")
        assert not _choices(after["scientist_1"], "ClaimTeamTask")
        assert len(_choices(after["scientist_0"], "SetTeamMarker")) == 3
