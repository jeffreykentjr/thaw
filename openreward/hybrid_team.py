"""A cadence-limited team planner with per-tick filtered-seat executors.

This is a free local architecture reference. Planner calls happen on the
paused manual clock; it does not model model latency or issue LLM requests.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from openreward.python_api import ThawMultiSeat, Transition

RESOURCE_TYPES = frozenset({"GeothermalOre", "CryoCrystal", "XenofloraSample"})


@dataclass(frozen=True)
class Goal:
    """Hold position, or harvest one raw resource type for the outpost."""

    mode: str
    resource_type: str | None = None

    def __post_init__(self):
        if self.mode == "hold" and self.resource_type is None:
            return
        if self.mode == "harvest" and self.resource_type in RESOURCE_TYPES:
            return
        raise ValueError("goal must be hold or harvest with a known resource type")


Planner = Callable[[int, Mapping[int, dict]], Mapping[int, Goal]]


def _distance(a: dict, b: dict) -> float:
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def _move(target: dict) -> dict:
    return {"Move": {"target": {"x": float(target["x"]), "y": float(target["y"])}}}


def _execute(obs: dict, goal: Goal, home: dict) -> str | dict:
    """Choose an atomic action using this scientist's filtered view only."""
    own = obs.get("self_state") or {}
    position = own.get("position")
    if position is None or goal.mode == "hold":
        return "Noop"
    available = obs.get("available_actions") or {}
    inventory = [slot for slot in own.get("inventory", []) if slot.get("item_type")]

    # Deliver and process carried items before collecting more. Each target
    # and slot below comes from this seat's current legal-action offers.
    for offer in available.get("can_deposit", []):
        slots = set(offer.get("depositable_inventory_slots", []))
        accepted = set(offer.get("accepts", []))
        for item in inventory:
            if item["slot_index"] in slots and item["item_type"] in accepted:
                return {"Deposit": {"target": offer["target_id"],
                                    "slot": item["slot_index"]}}
    for offer in available.get("can_process", []):
        slots = set(offer.get("processable_inventory_slots", []))
        for item in inventory:
            if item["slot_index"] in slots:
                return {"Process": {"station": offer["station_id"],
                                    "input_slot": item["slot_index"]}}

    carrying = bool(inventory)
    empty = any(not slot.get("item_type") for slot in own.get("inventory", []))
    if carrying and (not empty or not available.get("can_gather")):
        if available.get("can_move") and _distance(position, home) > 2:
            return _move(home)
        return "Noop"

    offers = [offer for offer in available.get("can_gather", [])
              if offer.get("resource_type") == goal.resource_type]
    if offers and empty:
        chosen = min(offers, key=lambda offer: (
            _distance(position, offer["position"]), offer["node_id"],
        ))
        return {"Gather": {"resource_node": chosen["node_id"]}}

    if available.get("can_move") and empty:
        resources = [resource for resource in obs.get("visible_resources", [])
                     if resource.get("resource_type") == goal.resource_type
                     and resource.get("accessible")
                     and resource.get("estimated_quantity", 0) > 0]
        if resources:
            chosen = min(resources, key=lambda resource: (
                _distance(position, resource["position"]), resource["node_id"],
            ))
            if _distance(position, chosen["position"]) > 2:
                return _move(chosen["position"])
    return "Noop"


class HybridTeam:
    """Plan every ``planner_interval_ticks``; execute for every seat each tick.

    The planner receives only a copy of the filtered seat observations. It
    may aggregate them, but each executor receives only its own observation.
    The first plan is made at reset's tick 1. A new plan is made after every
    interval and affects the following action batch.
    """

    def __init__(self, planner: Planner, *, planner_interval_ticks: int = 30,
                 binding: ThawMultiSeat | None = None):
        if not callable(planner):
            raise TypeError("planner must be callable")
        if type(planner_interval_ticks) is not int or planner_interval_ticks < 2:
            raise ValueError("planner interval must be at least two ticks")
        self.planner = planner
        self.planner_interval_ticks = planner_interval_ticks
        self.binding = binding if binding is not None else ThawMultiSeat()
        self.state: Transition | None = None
        self.goals: dict[int, Goal] = {}
        self.home: dict[int, dict] = {}
        self.last_commands: dict[int, str | dict] = {}
        self.plan_ticks: list[int] = []

    def reset(self, config: str, seed: int) -> Transition:
        self.state = None
        self.goals = {}
        self.home = {}
        self.last_commands = {}
        self.plan_ticks = []
        try:
            state = self.binding.reset(config, seed)
            if state.terminated:
                raise RuntimeError("episode ended before the first action")
            self.state = state
            self.home = {
                seat: copy.deepcopy(obs["self_state"]["position"])
                for seat, obs in state.observations.items()
            }
            self._plan()
            return state
        except Exception:
            self.close()
            raise

    def _plan(self) -> None:
        state = self.state
        proposed = self.planner(state.tick, copy.deepcopy(state.observations))
        if not isinstance(proposed, Mapping) or set(proposed) != set(state.observations):
            raise ValueError("planner must return one goal for every scientist")
        if any(not isinstance(goal, Goal) for goal in proposed.values()):
            raise TypeError("planner goals must be Goal instances")
        self.goals = dict(proposed)
        self.plan_ticks.append(state.tick)

    def step(self) -> Transition:
        state = self.state
        if state is None:
            raise RuntimeError("reset must be called before step")
        if state.terminated:
            raise RuntimeError("episode has ended; call reset")
        commands = {}
        for seat, obs in state.observations.items():
            outcome = obs.get("last_action_outcome") or {}
            in_flight = (outcome.get("result") in {"started", "pending"}
                         and outcome.get("action_executed", {}).get("action_type")
                         in {"gather", "process", "deposit"})
            if in_flight:
                continue
            action = _execute(obs, self.goals[seat], self.home[seat])
            # A Move sent while another Move is pending is reported but does
            # not redirect the current route. Cancel on this tick, then send
            # the new destination on the next tick.
            if (outcome.get("result") == "pending"
                    and outcome.get("action_executed", {}).get("action_type") == "move"
                    and action != self.last_commands.get(seat)):
                action = "Noop"
            if (outcome.get("result") == "pending"
                    and action == self.last_commands.get(seat)):
                continue
            commands[seat] = action
        try:
            self.state = self.binding.step(commands)
            self.last_commands = {**self.last_commands, **copy.deepcopy(commands)}
            if (not self.state.terminated
                    and (self.state.tick - self.plan_ticks[0]) % self.planner_interval_ticks == 0):
                self._plan()
            return self.state
        except Exception:
            self.close()
            raise

    def close(self) -> None:
        self.binding.close()
        self.state = None
        self.goals = {}
        self.home = {}
        self.last_commands = {}
        self.plan_ticks = []

    def __enter__(self) -> HybridTeam:
        return self

    def __exit__(self, _type, _value, _trace) -> None:
        self.close()
