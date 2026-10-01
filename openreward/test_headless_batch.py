"""Free deterministic multi-instance checks for the headless batch API."""

import pytest
import toml

from openreward import sim_manager
from openreward.headless_batch import ThawBatch
from openreward.python_api import ThawMultiSeat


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
def test_batch_matches_two_independent_runs_and_preflights_every_slot():
    with ThawBatch(2) as batch:
        initial = batch.reset("fog_r60_1x", [7, 11])
        assert [turn.tick for turn in initial] == [1, 1]
        assert batch.agent_ids == ((0, 1), (0, 1))
        with pytest.raises(ValueError, match="slot 1 has unknown seat"):
            batch.step(({0: "Noop"}, {7: "Noop"}))
        assert [env._bridge.actions_sent for env in batch._envs] == [0, 0]
        commands = ({0: "Noop", 1: "Noop"},
                    {0: "Noop", 1: "Noop"})
        batched = batch.step(commands)
        assert [turn.tick for turn in batched] == [2, 2]
        assert [env._bridge.actions_sent for env in batch._envs] == [2, 2]
        for slot, seed in enumerate((7, 11)):
            with ThawMultiSeat() as serial:
                assert serial.reset("fog_r60_1x", seed).observations \
                    == initial[slot].observations
                assert serial.step(commands[slot]).observations \
                    == batched[slot].observations
    assert batch.agent_ids == ((), ())


def test_batch_rejects_invalid_sizes_without_a_sim():
    for bad in (0, 65, True, 1.2):
        with pytest.raises(ValueError, match="instances"):
            ThawBatch(bad)
    with ThawBatch(1) as batch:
        with pytest.raises(RuntimeError, match="reset"):
            batch.step(({},))
        with pytest.raises(ValueError, match="seeds"):
            batch.reset("fog_r60_1x", [False])


@requires_sim
def test_finished_slot_restarts_without_restarting_its_neighbor(tmp_path):
    from pathlib import Path

    source = Path(__file__).resolve().parents[1] / "episodes" / "level0_12x.toml"
    short = tmp_path / "short.toml"
    short.write_text(source.read_text().replace("max_ticks = 1500", "max_ticks = 3", 1))
    with ThawBatch(2) as batch:
        batch.reset(str(short), [7, 11])
        neighbor = batch.reset_slot(1, "level0_1x", 11)
        assert neighbor.tick == 1
        batch.step(({0: "Noop"}, {1: "Noop"}))
        ended, neighbor = batch.step(({}, {}))
        assert ended.terminated and ended.tick == 3
        assert not neighbor.terminated and neighbor.tick == 3
        with pytest.raises(RuntimeError, match="terminated"):
            batch.step(({}, {}))
        restarted = batch.reset_slot(0, str(short), 13)
        assert restarted.tick == 1
        restarted, neighbor = batch.step(({0: "Noop"}, {1: "Noop"}))
        assert [restarted.tick, neighbor.tick] == [2, 4]
        with ThawMultiSeat() as serial:
            expected = serial.reset("level0_1x", 11)
            for actions in ({1: "Noop"}, {}, {1: "Noop"}):
                expected = serial.step(actions)
            assert neighbor == expected
        with ThawMultiSeat() as serial:
            expected = serial.reset(str(short), 13)
            expected = serial.step({0: "Noop"})
            assert restarted == expected


@requires_sim
def test_active_slots_match_independent_episodes_across_termination_and_reset(tmp_path):
    from pathlib import Path

    source = Path(__file__).resolve().parents[1] / "episodes" / "level0_12x.toml"
    config = toml.load(source)
    short = tmp_path / "short.toml"
    long = tmp_path / "long.toml"
    config["max_ticks"] = 3
    short.write_text(toml.dumps(config))
    config["max_ticks"] = 8
    long.write_text(toml.dumps(config))

    with ThawBatch(2) as batch, ThawMultiSeat() as first, ThawMultiSeat() as second:
        batched = batch.reset(str(short), [7, 11])
        batched = (batched[0], batch.reset_slot(1, str(long), 11))
        individual = (first.reset(str(short), 7), second.reset(str(long), 11))
        assert batched == individual
        assert batch.active_slots == (0, 1)

        schedule = (({0: "Noop"}, {1: "Noop"}), ({}, {}))
        for commands in schedule:
            batched = batch.step_active(commands)
            individual = (first.step(commands[0]), second.step(commands[1]))
            assert batched == individual
        assert batched[0].terminated and not batched[1].terminated
        assert batch.active_slots == (1,)
        terminal = batched[0]
        sent = batch._envs[1]._bridge.actions_sent
        with pytest.raises(ValueError, match="slot 0 has terminated"):
            batch.step_active(({0: "Noop"}, {1: "Noop"}))
        assert batch._envs[1]._bridge.actions_sent == sent

        for commands in ((None, {0: "Noop"}), ({}, {})):
            batched = batch.step_active(commands)
            individual = (terminal, second.step(commands[1]))
            assert batched == individual
            assert batched[0] is terminal
        assert [turn.tick for turn in batched] == [3, 5]

        restarted = batch.reset_slot(0, str(short), 13)
        assert restarted == first.reset(str(short), 13)
        assert batch.active_slots == (0, 1)
        batched = batch.step_active(({1: "Noop"}, {}))
        individual = (first.step({1: "Noop"}), second.step({}))
        assert batched == individual
        while batch.active_slots:
            active = batch.active_slots
            commands = tuple({} if slot in active else None for slot in range(2))
            batched = batch.step_active(commands)
            individual = (first.step({}) if 0 in active else individual[0],
                          second.step({}) if 1 in active else individual[1])
            assert batched == individual
        assert all(turn.terminated for turn in batched)
        assert batch.step_active((None, {})) is batched


@requires_sim
def test_invalid_slot_reset_does_not_touch_any_simulator():
    with ThawBatch(2) as batch:
        batch.reset("level0_1x", [7, 11])
        processes = [env._sim._proc for env in batch._envs]
        for slot, config, seed in ((True, "level0_1x", 13),
                                   (2, "level0_1x", 13),
                                   (0, "", 13),
                                   (0, "level0_1x", False)):
            with pytest.raises(ValueError):
                batch.reset_slot(slot, config, seed)
        assert [env._sim._proc for env in batch._envs] == processes
        assert [turn.tick for turn in batch.step(({}, {}))] == [2, 2]


def test_failed_slot_reset_closes_every_slot_and_keeps_original_error(monkeypatch):
    batch = ThawBatch(2)
    batch._ready = True
    batch._last = (None, None)
    closed = []

    def fail_reset(_config, _seed):
        raise ValueError("slot reset failed")

    monkeypatch.setattr(batch._envs[0], "reset", fail_reset)
    monkeypatch.setattr(batch._envs[0], "close", lambda: closed.append(0))
    monkeypatch.setattr(batch._envs[1], "close", lambda: closed.append(1))
    with pytest.raises(ValueError, match="slot reset failed"):
        batch.reset_slot(0, "level0_1x", 13)
    assert closed == [0, 1]
    with pytest.raises(RuntimeError, match="closed"):
        batch.reset("level0_1x", [7, 11])


def test_failed_step_keeps_original_error_and_closes_later_slots(monkeypatch):
    batch = ThawBatch(2)
    closed = []

    def fail_step(_):
        raise ValueError("step failed")

    def fail_close():
        closed.append(0)
        raise RuntimeError("close failed")

    monkeypatch.setattr(batch._envs[0], "step", fail_step)
    monkeypatch.setattr(batch._envs[1], "step", lambda _: None)
    monkeypatch.setattr(batch._envs[0], "close", fail_close)
    monkeypatch.setattr(batch._envs[1], "close", lambda: closed.append(1))
    with pytest.raises(ValueError, match="step failed"):
        batch._run("step", ({}, {}))
    assert closed == [0, 1]


@requires_sim
def test_close_stops_every_live_slot_after_one_bridge_close_error(monkeypatch):
    batch = ThawBatch(2)
    try:
        batch.reset("fog_r60_1x", [7, 11])
        processes = [env._sim._proc for env in batch._envs]
        original_close = batch._envs[0]._bridge.close

        def fail_bridge_close():
            original_close()
            raise RuntimeError("bridge close failed")

        monkeypatch.setattr(batch._envs[0]._bridge, "close", fail_bridge_close)
        with pytest.raises(RuntimeError, match="bridge close failed"):
            batch.close()
        assert all(proc.poll() is not None for proc in processes)
    finally:
        batch.close()


@requires_sim
def test_multi_tick_batch_matches_independent_multi_tick_runs():
    commands = ({0: {"Move": {"target": {"x": -120.0, "y": 60.0}}}, 1: "Noop"},
                {0: "Noop", 1: "Noop"})
    with ThawBatch(2, ticks_per_step=4) as batch:
        assert batch.ticks_per_step == 4
        batch.reset("level0_1x", [7, 11])
        batched = batch.step(commands)
        assert [turn.tick for turn in batched] == [5, 5]
        batched = batch.step_active(({}, {}))
        assert [turn.tick for turn in batched] == [9, 9]
    for slot, seed in enumerate((7, 11)):
        with ThawMultiSeat(ticks_per_step=4) as serial:
            serial.reset("level0_1x", seed)
            serial.step(commands[slot])
            assert serial.step({}).observations == batched[slot].observations


def test_batch_rejects_invalid_ticks_per_step_without_a_sim():
    with pytest.raises(ValueError, match="ticks_per_step"):
        ThawBatch(2, ticks_per_step=0)
    with pytest.raises(TypeError, match="ticks_per_step"):
        ThawBatch(2, ticks_per_step=2.5)
