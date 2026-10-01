"""Deposit credit in a per-agent dispatch batch is apportioned jointly.

Every batch member is resolved against the same pre- and post-batch
observations. Scored one by one, two scientists who each deposit 5 into a
buffer with room for 5 both saw the full 5-unit rise and both earned full
credit; the batch now splits the rise over both deposits. A single dispatch
keeps its own computation. Fakes only, no sim.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openreward import server  # noqa: E402
from openreward.reward import DEPOSIT_REWARD  # noqa: E402
from openreward.server import ThawEnvironment  # noqa: E402


def _obs(agent_id, tick, *, thermal, slot, result=None, action=None):
    inventory = [slot, None, None, None]
    obs = {
        "tick": tick,
        "agent_id": agent_id,
        "self_state": {
            "location": {"kind": "in_zone", "zone_id": 0},
            "current_zone": 0,
            "inventory": inventory,
        },
        "base_status": {
            "thermal": {"buffer": thermal, "buffer_max": 100.0},
            "power": {"buffer": 50.0, "buffer_max": 100.0},
            "biofilter": {"buffer": 50.0, "buffer_max": 100.0},
        },
    }
    if result is not None:
        obs["last_action_outcome"] = {
            "result": result,
            "action_executed": {"action_type": action},
            "action_submitted": {"action_type": action},
            "outcome_tick": tick,
        }
    return obs


class _Bridge:
    """Holds the pre-batch observations until advance, then the post ones."""

    def __init__(self, before, after):
        self.before = before
        self.after = after
        self.current = before
        self.sent = []
        self.episode_finished = False
        self.terminal_data = None

    def get_latest_observation(self, agent_id):
        return self.current.get(agent_id)

    def get_all_latest(self):
        return dict(self.current)

    def send_action(self, agent_id, action):
        self.sent.append((agent_id, action))

    def request_advance_ticks(self, ticks):
        self.current = self.after
        return {"status": "ok"}

    def wait_for_requested_tick(self, timeout=None):
        return None

    def recent_observations(self, agent_id):
        return [self.current[agent_id]]


def _env(before, after):
    env = ThawEnvironment.__new__(ThawEnvironment)
    ThawEnvironment.__init__(env, task_spec={})
    env._agent_count = 2
    env._synchronous = True
    env._sync_action_mode = "nonblocking"
    env.bridge = _Bridge(before, after)
    env.prev_all_obs = before
    env.episode_info = {
        "zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
        "routes": [],
    }
    env._check_finished = lambda: False
    env._debug_show_reward_breakdown = False
    env._tick_rate = 2.0
    return env


@pytest.fixture(autouse=True)
def _plain_observation_text(monkeypatch):
    monkeypatch.setattr(server, "format_observation", lambda *a, **k: "obs")


def _deposit_values(output):
    return [
        e["value"] for e in output.metadata["reward_breakdown"]
        if e["kind"] == "deposit"
    ]


def _heat(quantity):
    return {"item_type": "HeatCell", "quantity": quantity}


def test_two_batched_deposits_split_the_room_that_was_left():
    before = {
        0: _obs(0, 10, thermal=95.0, slot=_heat(5)),
        1: _obs(1, 10, thermal=95.0, slot=_heat(5)),
    }
    # Only 5 fit: the buffer clamps at 100 and both stacks are consumed.
    after = {
        0: _obs(0, 11, thermal=100.0, slot=None, result="success", action="deposit"),
        1: _obs(1, 11, thermal=100.0, slot=None, result="success", action="deposit"),
    }
    env = _env(before, after)
    env._dispatch_batch = [
        (0, {"Deposit": {"target": 0, "slot": 0}}),
        (1, {"Deposit": {"target": 0, "slot": 0}}),
    ]
    outputs = env.commit_dispatch_batch()
    assert len(outputs) == 2
    shares = [_deposit_values(out) for out in outputs]
    assert shares == [[pytest.approx(0.5 * DEPOSIT_REWARD)]] * 2
    team = sum(v for share in shares for v in share)
    assert team == pytest.approx(DEPOSIT_REWARD)
    assert [out.metadata["acting_agent_id"] for out in outputs] == [0, 1]


def test_batched_deposits_into_different_subsystems_keep_full_credit():
    before = {
        0: _obs(0, 10, thermal=50.0, slot=_heat(5)),
        1: _obs(1, 10, thermal=50.0, slot={"item_type": "FuelRod", "quantity": 5}),
    }
    for obs in before.values():
        obs["base_status"]["power"]["buffer"] = 50.0
    after = {
        a: _obs(a, 11, thermal=55.0, slot=None, result="success", action="deposit")
        for a in (0, 1)
    }
    for obs in after.values():
        obs["base_status"]["power"]["buffer"] = 55.0
    env = _env(before, after)
    env._dispatch_batch = [
        (0, {"Deposit": {"target": 0, "slot": 0}}),
        (1, {"Deposit": {"target": 0, "slot": 0}}),
    ]
    outputs = env.commit_dispatch_batch()
    assert [_deposit_values(out) for out in outputs] == [
        [pytest.approx(DEPOSIT_REWARD)], [pytest.approx(DEPOSIT_REWARD)],
    ]


def test_a_batch_member_that_did_not_deposit_gets_no_deposit_credit():
    before = {
        0: _obs(0, 10, thermal=95.0, slot=_heat(5)),
        1: _obs(1, 10, thermal=95.0, slot=_heat(5)),
    }
    after = {
        0: _obs(0, 11, thermal=100.0, slot=None, result="success", action="deposit"),
        1: _obs(1, 11, thermal=100.0, slot=_heat(5), result="started", action="move"),
    }
    env = _env(before, after)
    env._dispatch_batch = [
        (0, {"Deposit": {"target": 0, "slot": 0}}),
        (1, {"Move": {"target_zone": 1}}),
    ]
    outputs = env.commit_dispatch_batch()
    assert _deposit_values(outputs[0]) == [pytest.approx(DEPOSIT_REWARD)]
    assert _deposit_values(outputs[1]) == []


def test_single_dispatch_path_scores_its_own_deposit():
    """The non-batch path (deposit_events=None) is unchanged: one agent's
    deposit is scored against the buffer rise on its own."""
    before = {0: _obs(0, 10, thermal=95.0, slot=_heat(5)),
              1: _obs(1, 10, thermal=95.0, slot=None)}
    after = {0: _obs(0, 11, thermal=100.0, slot=None, result="success", action="deposit"),
             1: _obs(1, 11, thermal=100.0, slot=None)}
    env = _env(before, after)
    env.bridge.current = after
    out = env._resolve_dispatch_locked(0, "deposit", 10, False, after, before)
    assert _deposit_values(out) == [pytest.approx(DEPOSIT_REWARD)]


def test_batch_deposit_events_helper_apportions_by_quantity():
    before = {
        0: _obs(0, 10, thermal=90.0, slot=_heat(10)),
        1: _obs(1, 10, thermal=90.0, slot=_heat(5)),
    }
    after = {
        a: _obs(a, 11, thermal=100.0, slot=None, result="success", action="deposit")
        for a in (0, 1)
    }
    sent = [(0, "deposit", 10), (1, "deposit", 10)]
    events = server._batch_deposit_events(sent, before, after)
    # 10 of the 15 intended landed: each deposit earns fraction 2/3.
    assert sorted(events) == [0, 1]
    for agent_id in (0, 1):
        [event] = events[agent_id]
        assert event["value"] == pytest.approx(DEPOSIT_REWARD * 10 / 15)
