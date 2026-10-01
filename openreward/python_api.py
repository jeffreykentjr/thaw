"""Small synchronous, multi-seat Python binding for a local thaw-sim.

The structured observations come from each scientist's own filtered wire
stream. No spectator or global-state data is exposed by this API.
"""

from __future__ import annotations

import copy
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass, field

from openreward.sim_manager import SimManager
from openreward.zmq_bridge import ZmqBridge

API_VERSION = 1

# Largest ticks_per_step the binding accepts. The bridge keeps each seat's
# last 512 observations, and a step that ends the episode early reads the
# terminal tick's observation from that history.
MAX_TICKS_PER_STEP = 512


def check_ticks_per_step(value) -> int:
    """Return value when it is a valid ticks_per_step, else raise."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("ticks_per_step must be an integer")
    if not 1 <= value <= MAX_TICKS_PER_STEP:
        raise ValueError(f"ticks_per_step must be from 1 to {MAX_TICKS_PER_STEP}")
    return value


@dataclass(frozen=True)
class Transition:
    """One aligned team observation and optional authoritative terminal score."""

    tick: int
    observations: dict[int, dict]
    terminated: bool
    result: dict | None


@dataclass(frozen=True)
class TeamSnapshot:
    """Opaque simulator state and the filtered seat views at its tick."""

    tick: int
    format_version: int
    data: bytes = field(repr=False)
    _observations_json: bytes = field(repr=False)

    @property
    def observations(self) -> dict[int, dict]:
        """Return a fresh copy of each saved filtered seat view."""
        return {int(seat): obs for seat, obs in
                json.loads(self._observations_json).items()}


class ThawMultiSeat:
    """One paused local sim, advanced after each batch of commands.

    Each step advances ``ticks_per_step`` ticks (default 1): the commands
    land on the first of them, the simulator runs the rest with every seat
    continuing its current action, and the step returns the observations of
    the last. A step that ends the episode returns at the terminal tick.
    """

    api_version = API_VERSION

    def __init__(self, *, ticks_per_step: int = 1):
        self._ticks_per_step = check_ticks_per_step(ticks_per_step)
        self._sim: SimManager | None = None
        self._bridge: ZmqBridge | None = None
        self._agent_ids: tuple[int, ...] = ()
        self._terminated = False
        self._clock_parameters: dict | None = None
        self._outpost_location: dict | None = None
        self._episode_layout: dict | None = None
        self._episode_info: dict | None = None
        self._current: Transition | None = None

    @property
    def ticks_per_step(self) -> int:
        """Ticks each step advances. Reset always advances one."""
        return self._ticks_per_step

    @property
    def agent_ids(self) -> tuple[int, ...]:
        return self._agent_ids

    @property
    def clock_parameters(self) -> dict | None:
        """Versioned effective manual-clock contract, available after reset."""
        return copy.deepcopy(self._clock_parameters)

    @property
    def outpost_location(self) -> dict | None:
        """Public static zone and position needed to return to the outpost."""
        return copy.deepcopy(self._outpost_location)

    @property
    def episode_layout(self) -> dict | None:
        """Public zone centers and routes from the registration reply."""
        return copy.deepcopy(self._episode_layout)

    @property
    def episode_info(self) -> dict | None:
        """Public episode metadata from the simulator's info reply."""
        return copy.deepcopy(self._episode_info)

    def reset(self, config: str, seed: int, *, tick_rate: float | None = None) -> Transition:
        """Start a fresh episode and return each seat's tick-1 observation.

        tick_rate=None keeps the TOML config's rate. Manual mode has no
        initial wire observation until its first tick is requested.
        """
        if not isinstance(config, str) or not config:
            raise ValueError("config must be a non-empty episode name")
        if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        if tick_rate is not None and (isinstance(tick_rate, bool)
                                      or not isinstance(tick_rate, (int, float))
                                      or not math.isfinite(tick_rate)
                                      or tick_rate <= 0):
            raise ValueError("tick_rate must be positive or None")
        self.close()
        try:
            self._sim = SimManager(config, tick_rate=tick_rate,
                                   realtime=False, synchronous=True, seed=seed)
            self._sim.start()
            self._bridge = ZmqBridge(self._sim.ports)
            self._agent_ids = tuple(range(self._sim.agent_count))
            self._bridge.register_all(len(self._agent_ids))
            info = self._bridge.request_info()
            episode = info.get("episode") if isinstance(info, dict) else None
            if not isinstance(episode, dict):
                raise RuntimeError("simulator did not report episode information")
            self._episode_info = copy.deepcopy(episode)
            zones, routes = episode.get("zones"), episode.get("routes")
            if not isinstance(zones, list) or not isinstance(routes, list):
                raise RuntimeError("simulator did not report a public map")
            self._episode_layout = {"zones": copy.deepcopy(zones),
                                    "routes": copy.deepcopy(routes)}
            rate = episode.get("tick_rate") if isinstance(episode, dict) else None
            if (isinstance(rate, bool) or not isinstance(rate, (int, float))
                    or not math.isfinite(rate) or rate <= 0):
                raise RuntimeError("simulator did not report a positive effective tick rate")
            outpost = episode.get("outpost")
            location = {
                "zone_id": outpost.get("zone_id"),
                "position": outpost.get("position"),
            } if isinstance(outpost, dict) else None
            if (not isinstance(location, dict)
                    or type(location["zone_id"]) is not int
                    or not isinstance(location["position"], dict)
                    or not all(isinstance(location["position"].get(axis), (int, float))
                               and math.isfinite(location["position"][axis])
                               for axis in ("x", "y"))):
                raise RuntimeError("simulator did not report a valid outpost location")
            self._outpost_location = copy.deepcopy(location)
            self._clock_parameters = {
                "schema_version": 1,
                "mode": "manual_lockstep",
                "tick_rate_hz": float(rate),
                "step_ticks": self._ticks_per_step,
                "action_order": "seat_id_ascending_before_advance",
                "observation_rule": "all_seats_exact_tick",
            }
            self._advance(1)
            turn = self._transition()
            self._current = copy.deepcopy(turn)
            return turn
        except Exception:
            self.close()
            raise

    def step(self, commands: Mapping[int, str | dict] | None = None) -> Transition:
        """Send at most one wire action per seat, then advance ticks_per_step ticks.

        Omitted seats retain the sim's current action. Use the wire action
        shape, such as ``"Noop"`` or ``{"Move": {"target": {"x": 1, "y": 0}}}``.
        Seat IDs, action types, and JSON serialization are checked before any
        command is sent. The simulator validates the wire action schema.
        """
        if self._bridge is None:
            raise RuntimeError("reset must be called before step")
        if self._terminated:
            raise RuntimeError("episode has ended; call reset")
        if commands is None:
            commands = {}
        if not isinstance(commands, Mapping):
            raise TypeError("commands must map seat IDs to wire actions")
        validated = []
        for seat, action in commands.items():
            if isinstance(seat, bool) or not isinstance(seat, int) or seat not in self._agent_ids:
                raise ValueError(f"unknown seat ID: {seat!r}")
            if not isinstance(action, (str, dict)):
                raise TypeError(f"seat {seat}: action must be a wire action string or object")
            json.dumps(action, allow_nan=False)
            validated.append((seat, action))
        try:
            for seat, action in sorted(validated):
                self._bridge.send_action(seat, action)
            self._advance(self._ticks_per_step)
            turn = self._transition()
            self._current = copy.deepcopy(turn)
            return turn
        except Exception:
            self.close()
            raise

    def save_snapshot(self) -> TeamSnapshot:
        """Save this paused episode and its exact-tick filtered seat views."""
        if self._bridge is None or self._current is None:
            raise RuntimeError("reset must be called before save_snapshot")
        if self._terminated:
            raise RuntimeError("episode has ended; call reset")
        reply = self._bridge.request_snapshot()
        if reply.get("status") != "ok":
            raise RuntimeError(f"simulator refused snapshot: {reply}")
        if reply.get("tick") != self._current.tick:
            raise RuntimeError("snapshot tick differs from the last team observation")
        return TeamSnapshot(
            tick=reply["tick"], format_version=reply["format_version"],
            data=reply["snapshot"],
            _observations_json=json.dumps(
                self._current.observations, allow_nan=False).encode("ascii"),
        )

    def restore_snapshot(self, snapshot: TeamSnapshot) -> Transition:
        """Restore a saved state and return its filtered views at the restored tick."""
        if self._bridge is None:
            raise RuntimeError("reset must be called before restore_snapshot")
        if type(snapshot) is not TeamSnapshot:
            raise TypeError("snapshot must be a TeamSnapshot")
        observations = snapshot.observations
        if (type(snapshot.tick) is not int or snapshot.tick < 1
                or type(snapshot.format_version) is not int
                or type(snapshot.data) is not bytes
                or set(observations) != set(self._agent_ids)
                or any(not isinstance(obs, dict) or obs.get("tick") != snapshot.tick
                       for obs in observations.values())):
            raise ValueError("snapshot has invalid team views or metadata")
        reply = self._bridge.request_restore(snapshot.data)
        if reply.get("status") != "ok":
            raise RuntimeError(f"simulator refused restore: {reply}")
        if reply.get("tick") != snapshot.tick:
            self.close()
            raise RuntimeError("restored tick differs from snapshot tick")
        self._bridge.replace_observations_after_restore(copy.deepcopy(observations))
        self._terminated = False
        self._current = Transition(
            tick=snapshot.tick, observations=copy.deepcopy(observations),
            terminated=False, result=None,
        )
        return copy.deepcopy(self._current)

    def _advance(self, ticks: int):
        # A step returns only its last tick's views, so the simulator skips
        # publishing the others.
        reply = self._bridge.request_advance_ticks(
            ticks, observe="last" if ticks > 1 else None)
        if reply.get("status") != "ok":
            raise RuntimeError(f"simulator refused tick advance: {reply}")
        self._bridge.wait_for_requested_tick()

    def _transition(self) -> Transition:
        bridge = self._bridge
        target = bridge.requested_tick
        # The control reply is authoritative and can arrive before the
        # background SUB thread observes the terminal state message.
        score = bridge.terminal_data or bridge.request_final_score()
        if score is not None or bridge.episode_finished:
            if not isinstance(score, dict) or "outcome" not in score:
                raise RuntimeError("episode ended without an authoritative terminal score")
            terminal_tick = score.get("survival_ticks")
            if (type(terminal_tick) is not int or terminal_tick < 0
                    or terminal_tick > target):
                raise RuntimeError("terminal score has an invalid survival tick")
            bridge.wait_for_observations_at_tick(terminal_tick, self._agent_ids)
            observations = {seat: bridge.get_observation_at_tick(seat, terminal_tick)
                            for seat in self._agent_ids}
            self._terminated = True
            return Transition(
                tick=terminal_tick,
                observations={seat: copy.deepcopy(obs) for seat, obs in observations.items()},
                terminated=True,
                result=copy.deepcopy(score),
            )
        observations = {
            seat: bridge.get_observation_at_tick(seat, target)
            for seat in self._agent_ids
        }
        missing = [seat for seat, obs in observations.items() if obs is None]
        if missing:
            raise RuntimeError(f"missing exact-tick observations at {target}: {missing}")
        return Transition(
            tick=target,
            observations={seat: copy.deepcopy(obs) for seat, obs in observations.items()},
            terminated=False,
            result=None,
        )

    def close(self) -> None:
        bridge, sim = self._bridge, self._sim
        self._bridge = None
        self._sim = None
        self._agent_ids = ()
        self._terminated = False
        self._clock_parameters = None
        self._outpost_location = None
        self._episode_layout = None
        self._episode_info = None
        self._current = None
        try:
            if bridge is not None:
                bridge.close()
        finally:
            if sim is not None:
                sim.stop()

    def __enter__(self) -> ThawMultiSeat:
        return self

    def __exit__(self, _type, _value, _trace) -> None:
        self.close()
