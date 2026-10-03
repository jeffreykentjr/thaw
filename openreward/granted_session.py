"""Controller-scoped access to a shared Thaw multi-seat episode.

This is a local lockstep wrapper, not a realtime or network session. A trusted
host submits the commands collected from controllers together; each controller
receives only the filtered scientist observations granted to it.
"""

from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass, field

from openreward.python_api import ThawMultiSeat, Transition


@dataclass(frozen=True)
class ControllerTransition:
    """One shared tick, filtered to a single controller's scientist grants."""

    tick: int
    observations: dict[int, dict]
    terminated: bool
    result: dict | None
    orders: dict[int, dict] = field(default_factory=dict)
    order_events: tuple[dict, ...] = ()


class GrantedMultiScientistSession:
    """Restrict commands and filtered observations by controller grant.

    ``grants`` maps stable controller names to scientist IDs. Each scientist
    can have at most one controller. Scientists omitted from the map continue
    their current simulator actions but cannot be observed or commanded through
    this wrapper.

    ``step`` accepts one command map per controller, validates every command
    before sending any of them, advances the underlying simulator once, and
    returns a separate filtered frame for each controller.
    """

    def __init__(self, grants: Mapping[str, tuple[int, ...] | list[int]], *,
                 ticks_per_step: int = 1, orders: bool = False):
        if not isinstance(grants, Mapping) or not grants:
            raise ValueError("grants must map controller names to scientist IDs")
        normalized: dict[str, tuple[int, ...]] = {}
        owners: dict[int, str] = {}
        for controller, scientists in grants.items():
            if not isinstance(controller, str) or not controller.strip():
                raise ValueError("controller names must be non-empty strings")
            if not isinstance(scientists, (tuple, list)) or not scientists:
                raise ValueError(f"controller {controller!r} must have at least one scientist grant")
            ids = []
            for scientist in scientists:
                if type(scientist) is not int or scientist < 0:
                    raise ValueError("scientist IDs must be non-negative integers")
                if scientist in ids:
                    raise ValueError(f"scientist {scientist} is repeated for {controller!r}")
                if scientist in owners:
                    raise ValueError(
                        f"scientist {scientist} is already granted to {owners[scientist]!r}"
                    )
                owners[scientist] = controller
                ids.append(scientist)
            normalized[controller] = tuple(ids)

        self._grants = normalized
        if orders:
            if ticks_per_step != 1:
                raise ValueError("standing orders require one-tick steps")
            from openreward.macro_actions import ThawMacroEpisode
            self._sim = ThawMacroEpisode()
        else:
            self._sim = ThawMultiSeat(ticks_per_step=ticks_per_step)
        self._current: Transition | None = None

    @property
    def controllers(self) -> tuple[str, ...]:
        """Controller names configured for this local session."""
        return tuple(self._grants)

    def scientists_for(self, controller: str) -> tuple[int, ...]:
        """Return the scientist IDs granted to one controller."""
        return self._grant(controller)

    @property
    def episode_info(self) -> dict | None:
        """Public registration metadata, with no live spectator state."""
        return self._sim.episode_info

    @property
    def dispatched(self) -> dict:
        """Atomic actions that landed on the last shared tick."""
        return copy.deepcopy(getattr(self._current, "dispatched", {}))

    def reset(self, config: str, seed: int, *, tick_rate: float | None = None
              ) -> dict[str, ControllerTransition]:
        """Start an episode and return a separately filtered frame per controller."""
        self._current = None
        turn = self._sim.reset(config, seed, tick_rate=tick_rate)
        missing = sorted(set(self._owners()) - set(self._sim.agent_ids))
        if missing:
            self._sim.close()
            raise ValueError(f"grants refer to scientists absent from the episode: {missing}")
        self._current = turn
        return self._frames(turn)

    def observe(self, controller: str) -> ControllerTransition:
        """Return only the current filtered observations granted to a controller."""
        self._grant(controller)
        if self._current is None:
            raise RuntimeError("reset must be called before observe")
        return self._frame(controller, self._current)

    def step(self, commands: Mapping[str, Mapping[int, str | dict]] | None = None
             ) -> dict[str, ControllerTransition]:
        """Validate grants, send one shared command batch, and advance one tick step.

        A controller may omit commands for its granted scientists. No command
        can be sent for an ungranted or unknown scientist. Authorization errors
        are raised before any action reaches the simulator or the clock advances.
        """
        if self._current is None:
            raise RuntimeError("reset must be called before step")
        if commands is None:
            commands = {}
        if not isinstance(commands, Mapping):
            raise TypeError("commands must map controller names to scientist commands")

        sim_commands: dict[int, str | dict] = {}
        for controller, seat_commands in commands.items():
            granted = self._grant(controller)
            if not isinstance(seat_commands, Mapping):
                raise TypeError(f"commands for {controller!r} must map scientist IDs to actions")
            for scientist, action in seat_commands.items():
                if type(scientist) is not int or scientist not in granted:
                    raise ValueError(
                        f"controller {controller!r} has no grant for scientist {scientist!r}"
                    )
                if scientist in sim_commands:
                    raise ValueError(f"scientist {scientist} received more than one command")
                sim_commands[scientist] = action

        turn = self._sim.step(sim_commands)
        self._current = turn
        return self._frames(turn)

    def close(self) -> None:
        self._sim.close()
        self._current = None

    def __enter__(self) -> GrantedMultiScientistSession:
        return self

    def __exit__(self, _type, _value, _traceback) -> None:
        self.close()

    def _grant(self, controller: str) -> tuple[int, ...]:
        try:
            return self._grants[controller]
        except (KeyError, TypeError):
            raise ValueError(f"unknown controller: {controller!r}") from None

    def _owners(self) -> dict[int, str]:
        return {scientist: controller
                for controller, scientists in self._grants.items()
                for scientist in scientists}

    def _frames(self, turn: Transition) -> dict[str, ControllerTransition]:
        return {controller: self._frame(controller, turn)
                for controller in self._grants}

    def _frame(self, controller: str, turn: Transition) -> ControllerTransition:
        scientists = self._grant(controller)
        observations = {scientist: copy.deepcopy(turn.observations[scientist])
                        for scientist in scientists}
        return ControllerTransition(
            tick=turn.tick,
            observations=observations,
            terminated=turn.terminated,
            result=copy.deepcopy(turn.result),
            orders={seat: copy.deepcopy(order) for seat, order in
                    getattr(turn, "active", {}).items() if seat in scientists},
            order_events=tuple(copy.deepcopy(event) for event in
                               getattr(turn, "events", ()) if event.get("seat") in scientists),
        )
