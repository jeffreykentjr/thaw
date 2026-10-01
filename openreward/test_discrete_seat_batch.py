"""Live training-batch checks against independent discrete seat episodes."""

from __future__ import annotations

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.discrete_seat_batch import ThawDiscreteSeatBatch
from openreward.gymnasium_discrete_single import ThawDiscreteSeatEnv


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def _same_view(batched, slot, single):
    for key, value in single.items():
        np.testing.assert_array_equal(batched[key][slot], value)


def test_preflight_rejects_bad_sizes_and_seeds():
    for count in (0, 65, True, 1.5):
        with pytest.raises(ValueError, match="instances"):
            ThawDiscreteSeatBatch(count)
    with pytest.raises(ValueError, match="configs"):
        ThawDiscreteSeatBatch(2, ["level0_1x"])
    with ThawDiscreteSeatBatch(2, "level0_1x") as batch:
        with pytest.raises(RuntimeError, match="reset"):
            batch.step_active([0, 0])
        with pytest.raises(ValueError, match="seeds"):
            batch.reset([7, False])


@requires_sim
def test_batch_matches_independent_seats_with_masks_and_slot_restart(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    short = tmp_path / "short.toml"
    long = tmp_path / "long.toml"
    config["max_ticks"] = 3
    short.write_text(toml.dumps(config))
    config["max_ticks"] = 6
    long.write_text(toml.dumps(config))

    with (ThawDiscreteSeatBatch(2, [str(short), str(long)]) as batch,
          ThawDiscreteSeatEnv(str(short)) as first,
          ThawDiscreteSeatEnv(str(long)) as second):
        observations, infos = batch.reset([7, 11])
        individual = [first.reset(seed=7), second.reset(seed=11)]
        for slot, (view, info) in enumerate(individual):
            _same_view(observations, slot, view)
            assert infos[slot] == info
            assert observations["action_mask"][slot].shape == (22,)
        assert batch.active_slots == (0, 1)
        with pytest.raises(ValueError, match="slot 1 action"):
            batch.step_active([0, 22])
        assert batch.active_slots == (0, 1)

        # Slot 0 deliberately selects a masked Move; slot 1 follows Noop.
        for actions in ([1, 0], [0, 0]):
            batched = batch.step_active(actions)
            individual = [first.step(actions[0]), second.step(actions[1])]
            if actions[0] == 1:
                assert batched[4][0]["masked_action"] == 1
            for slot, (view, reward, terminated, truncated, info) in enumerate(individual):
                _same_view(batched[0], slot, view)
                assert batched[1][slot] == reward
                assert batched[2][slot] == terminated
                assert batched[3][slot] == truncated
                assert batched[4][slot] == info
        assert batch.active_slots == (1,)
        held_tick = int(batched[0]["tick"][0, 0])
        with pytest.raises(ValueError, match="slot 0 has ended"):
            batch.step_active([0, 0])
        batched = batch.step_active([None, 0])
        second_result = second.step(0)
        _same_view(batched[0], 1, second_result[0])
        assert int(batched[0]["tick"][0, 0]) == held_tick
        assert batched[1][0] == 0.0
        assert batched[2][0] or batched[3][0]

        restarted, info = batch.reset_slot(0, 13)
        expected, expected_info = first.reset(seed=13)
        for key, value in expected.items():
            np.testing.assert_array_equal(restarted[key], value)
        assert info == expected_info
        assert batch.active_slots == (0, 1)
        batched = batch.step([0, 0])
        a = first.step(0)
        b = second.step(0)
        _same_view(batched[0], 0, a[0])
        _same_view(batched[0], 1, b[0])
        assert batched[0]["tick"][:, 0].tolist() == [2, 5]
