"""ZmqBridge.wait_for_requested_tick without a sim: it returns only when
every scientist's observation of the requested tick is in (or the episode
ended), and raises instead of returning a stale view."""

from __future__ import annotations

import threading
import time
import subprocess
import sys

import pytest

from openreward import zmq_bridge
from openreward.zmq_bridge import ObservationWaitTimeout, ZmqBridge


def test_close_does_not_hang_with_an_undeliverable_action():
    code = '''
import socket
import zmq
from openreward.zmq_bridge import ZmqBridge
s = socket.socket()
s.bind(("127.0.0.1", 0))
p = s.getsockname()[1]
bridge = ZmqBridge({"obs": p, "act": p, "ctrl": p, "state": p})
bridge._act.send(b"undelivered", flags=zmq.NOBLOCK)
bridge.close()
bridge.close()
'''
    result = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr


def _bridge(ticks, requested, final_score=None):
    bridge = ZmqBridge.__new__(ZmqBridge)
    bridge._obs_sockets = {aid: None for aid in ticks}
    bridge._obs_buffers = {aid: {"tick": t} for aid, t in ticks.items()}
    bridge._requested_tick = requested
    bridge._obs_cond = threading.Condition()
    bridge.episode_finished = False
    bridge.terminal_data = None
    bridge.final_score_calls = 0

    def request_final_score():
        bridge.final_score_calls += 1
        return final_score

    bridge.request_final_score = request_final_score
    return bridge


def _arrive(bridge, aid, tick, after_s):
    def run():
        time.sleep(after_s)
        with bridge._obs_cond:
            bridge._obs_buffers[aid] = {"tick": tick}
            bridge._obs_cond.notify_all()
    thread = threading.Thread(target=run)
    thread.start()
    return thread


def test_returns_at_once_when_every_scientist_is_at_the_tick():
    bridge = _bridge({0: 5, 1: 5}, requested=5)
    assert bridge.wait_for_requested_tick(timeout=0.5) == 5


def test_waits_for_the_last_scientist_however_late_within_the_bound():
    # Scientist 1's observation arrives 0.3 s late: far past the old 50 ms
    # settle bound, well inside the safety timeout.
    bridge = _bridge({0: 7, 1: 6}, requested=7)
    thread = _arrive(bridge, 1, 7, 0.3)
    start = time.monotonic()
    bridge.wait_for_requested_tick(timeout=5)
    thread.join()
    assert time.monotonic() - start >= 0.25
    assert bridge._obs_buffers[1]["tick"] == 7


def test_a_missing_observation_raises_instead_of_returning_stale(monkeypatch):
    bridge = _bridge({0: 9, 1: 8}, requested=9)
    with pytest.raises(ObservationWaitTimeout, match="tick 9"):
        bridge.wait_for_requested_tick(timeout=0.2)
    # It asked the sim whether the episode had ended before failing.
    assert bridge.final_score_calls >= 1


def test_the_episode_end_ends_the_wait():
    bridge = _bridge({0: 3, 1: 3}, requested=50)

    def finish():
        time.sleep(0.1)
        with bridge._obs_cond:
            bridge.episode_finished = True
            bridge._obs_cond.notify_all()
    thread = threading.Thread(target=finish)
    thread.start()
    assert bridge.wait_for_requested_tick(timeout=5) == 50
    thread.join()


def test_a_dropped_terminal_message_is_found_on_the_control_socket(monkeypatch):
    # No observations and no terminal message: after a second without
    # progress the wait asks the control socket, which says the episode
    # ended, so it returns long before the safety timeout.
    bridge = _bridge({0: 3, 1: 3}, requested=50, final_score={"outcome": "loss"})
    start = time.monotonic()
    bridge.wait_for_requested_tick(timeout=5)
    assert time.monotonic() - start < 3
    assert bridge.episode_finished and bridge.terminal_data == {"outcome": "loss"}


def test_the_default_bound_is_generous():
    assert zmq_bridge.OBSERVATION_WAIT_TIMEOUT_S >= 10
