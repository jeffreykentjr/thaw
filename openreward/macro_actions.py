"""One tick at a time expansion of client macros into ordinary wire actions.

The expander reads only the acting scientist's filtered observation and the
public outpost location. The returned dispatches are the exact replayable
atomic command schedule. No sim command or spectator state is added.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping
from dataclasses import dataclass

from openreward.python_api import TeamSnapshot, ThawMultiSeat, Transition

MACRO_VERSION = 1
LANE_RESOURCE = {
    "thermal": "GeothermalOre",
    "power": "CryoCrystal",
    "biofilter": "XenofloraSample",
}
LANE_GOOD = {
    "thermal": "HeatCell",
    "power": "FuelRod",
    "biofilter": "FilterCompound",
}


@dataclass(frozen=True)
class SupplyTrip:
    """Gather a full inventory for a lane, then process and deposit it."""

    lane: str


@dataclass(frozen=True)
class BuildRelay:
    """Gather visible raw material, process it, and build one CommRelay."""


@dataclass(frozen=True)
class MaintainSubsystem:
    """Make material from visible raw, then maintain one damaged subsystem."""

    subsystem: str


@dataclass(frozen=True)
class RepeatGather:
    """Keep gathering a currently reachable, visible node until stopped."""

    node_id: int


@dataclass(frozen=True)
class RepeatProcess:
    """Process each eligible raw slot at a currently offered station."""

    station_id: int


@dataclass(frozen=True)
class RepeatDeposit:
    """Deposit each eligible good at a currently offered target."""

    target_id: int


@dataclass(frozen=True)
class RepeatStoreRaw:
    """Store offered raw inventory slots in the shared outpost cache."""


@dataclass(frozen=True)
class RepeatTakeRaw:
    """Take offered raw cache slots into this scientist's inventory."""


@dataclass(frozen=True)
class CancelOrder:
    """Cancel this seat's order and interrupt its in-flight action."""


@dataclass(frozen=True)
class MacroSnapshot:
    """Simulator snapshot with the adapter's pending per-seat work."""

    team: TeamSnapshot
    _work: dict[int, _Trip | _MaterialWork | _GatherOrder | _ProcessOrder
                     | _DepositOrder | _StoreRawOrder | _TakeRawOrder]


@dataclass(frozen=True)
class MacroTransition:
    tick: int
    observations: dict[int, dict]
    terminated: bool
    result: dict | None
    dispatched: dict[int, str | dict]
    events: tuple[dict, ...]
    active: dict[int, dict]


@dataclass
class _Trip:
    lane: str
    node_id: int
    zone_id: int
    node_position: dict
    started_tick: int
    phase: str = "outbound"
    move_issued: bool = False
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None


@dataclass
class _MaterialWork:
    node_id: int
    zone_id: int
    node_position: dict
    resource_type: str
    started_tick: int
    macro: str = "build_relay"
    subsystem: str | None = None
    phase: str = "outbound"
    move_issued: bool = False
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None


@dataclass
class _GatherOrder:
    node_id: int
    started_tick: int
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None
    phase: str = "gathering"


@dataclass
class _ProcessOrder:
    station_id: int
    started_tick: int
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None
    phase: str = "processing"


@dataclass
class _DepositOrder:
    target_id: int
    started_tick: int
    accepted_goods: tuple[str, ...] = tuple(LANE_GOOD.values())
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None
    phase: str = "depositing"


@dataclass
class _StoreRawOrder:
    started_tick: int
    unit_capacity: int | None
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None
    phase: str = "storing"
    completion_reason: str = "no_eligible_raw_slot"


@dataclass
class _TakeRawOrder:
    started_tick: int
    pending: str | None = None
    issued_tick: int = 0
    failure: str | None = None
    phase: str = "taking"
    completion_reason: str = "cache_empty"


class ThawMacroEpisode:
    """Manual-clock team episode with interruptible, per-seat macros.

    `step` accepts a macro, standing order, CancelOrder, or wire action for each
    seat. A new request interrupts that seat's running work. Omitted seats
    keep executing their work, if any. Each call advances one sim tick.
    """

    macro_version = MACRO_VERSION

    def __init__(self, *, max_macro_ticks: int = 3000):
        if type(max_macro_ticks) is not int or max_macro_ticks <= 0:
            raise ValueError("max_macro_ticks must be a positive integer")
        self._binding = ThawMultiSeat()
        self._max_macro_ticks = max_macro_ticks
        self._last: Transition | None = None
        self._trips: dict[int, _Trip | _MaterialWork | _GatherOrder | _ProcessOrder
                          | _DepositOrder | _StoreRawOrder | _TakeRawOrder] = {}

    @property
    def agent_ids(self) -> tuple[int, ...]:
        return self._binding.agent_ids

    @property
    def episode_info(self) -> dict | None:
        return self._binding.episode_info

    def reset(self, config: str, seed: int, *, tick_rate: float | None = None) -> MacroTransition:
        self._trips.clear()
        self._last = self._binding.reset(config, seed, tick_rate=tick_rate)
        return self._result(self._last, {}, ())

    def step(self, requests: Mapping[int, SupplyTrip | BuildRelay | MaintainSubsystem
                                     | RepeatGather | RepeatProcess | RepeatDeposit
                                     | RepeatStoreRaw | RepeatTakeRaw
                                     | CancelOrder | str | dict]
             | None = None) -> MacroTransition:
        previous = self._last
        if previous is None:
            raise RuntimeError("reset must be called before step")
        if previous.terminated:
            raise RuntimeError("episode has ended; call reset")
        if requests is None:
            requests = {}
        if not isinstance(requests, Mapping):
            raise TypeError("requests must map seat IDs to macros or wire actions")
        for seat, request in requests.items():
            if type(seat) is not int or seat not in self._binding.agent_ids:
                raise ValueError(f"unknown seat ID: {seat!r}")
            if isinstance(request, SupplyTrip):
                if request.lane not in LANE_RESOURCE:
                    raise ValueError(f"unsupported supply lane: {request.lane!r}")
            elif isinstance(request, MaintainSubsystem):
                if request.subsystem not in ("Thermal", "Power", "Biofilter"):
                    raise ValueError(f"unsupported maintenance subsystem: {request.subsystem!r}")
            elif isinstance(request, RepeatGather):
                if type(request.node_id) is not int or request.node_id < 0:
                    raise ValueError("RepeatGather node_id must be a nonnegative integer")
            elif isinstance(request, RepeatProcess):
                if type(request.station_id) is not int or request.station_id < 0:
                    raise ValueError("RepeatProcess station_id must be a nonnegative integer")
            elif isinstance(request, RepeatDeposit):
                if type(request.target_id) is not int or request.target_id < 0:
                    raise ValueError("RepeatDeposit target_id must be a nonnegative integer")
            elif not isinstance(request, (BuildRelay, RepeatStoreRaw, RepeatTakeRaw,
                                          CancelOrder, str, dict)):
                raise TypeError(f"seat {seat}: expected an order, macro, or wire action")

        commands: dict[int, str | dict] = {}
        events: list[dict] = []
        for seat, request in sorted(requests.items()):
            if isinstance(request, CancelOrder):
                commands[seat] = "Noop"
                if seat in self._trips:
                    del self._trips[seat]
                    commands[seat] = "Noop"
                    events.append({"seat": seat, "status": "canceled"})
                continue
            if isinstance(request, dict) and "SendMessage" in request:
                commands[seat] = request
                continue
            if seat in self._trips:
                del self._trips[seat]
                events.append({"seat": seat, "status": "interrupted"})
            if isinstance(request, RepeatGather):
                obs = previous.observations[seat]
                visible = next((node for node in obs.get("visible_resources", [])
                                if node.get("node_id") == request.node_id
                                and node.get("accessible")), None)
                offered = any(option.get("node_id") == request.node_id
                              for option in (obs.get("available_actions") or {})
                              .get("can_gather", []))
                if visible is None or not offered:
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "node_not_visible_or_reachable"})
                    continue
                self._trips[seat] = _GatherOrder(
                    node_id=request.node_id, started_tick=previous.tick)
                events.append({"seat": seat, "status": "started",
                               "order": "repeat_gather", "node_id": request.node_id})
            elif isinstance(request, RepeatProcess):
                obs = previous.observations[seat]
                offered = any(item.get("station_id") == request.station_id
                              for item in (obs.get("available_actions") or {})
                              .get("can_process", []))
                if not offered:
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "station_not_offered"})
                    continue
                self._trips[seat] = _ProcessOrder(
                    station_id=request.station_id, started_tick=previous.tick)
                events.append({"seat": seat, "status": "started",
                               "order": "repeat_process", "station_id": request.station_id})
            elif isinstance(request, RepeatDeposit):
                obs = previous.observations[seat]
                offer = next((item for item in (obs.get("available_actions") or {})
                              .get("can_deposit", [])
                              if item.get("target_id") == request.target_id), None)
                if offer is None:
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "target_not_offered"})
                    continue
                self._trips[seat] = _DepositOrder(
                    target_id=request.target_id, started_tick=previous.tick,
                    accepted_goods=tuple(offer.get("accepts", [])))
                events.append({"seat": seat, "status": "started",
                               "order": "repeat_deposit", "target_id": request.target_id})
            elif isinstance(request, RepeatStoreRaw):
                obs = previous.observations[seat]
                if not (obs.get("available_actions") or {}).get("can_store_raw"):
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "store_not_offered"})
                    continue
                outpost = (self._binding.episode_info or {}).get("outpost") or {}
                self._trips[seat] = _StoreRawOrder(
                    started_tick=previous.tick,
                    unit_capacity=outpost.get("raw_cache_unit_capacity"))
                events.append({"seat": seat, "status": "started",
                               "order": "repeat_store_raw"})
            elif isinstance(request, RepeatTakeRaw):
                obs = previous.observations[seat]
                if not (obs.get("available_actions") or {}).get("can_take_raw"):
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "take_not_offered"})
                    continue
                self._trips[seat] = _TakeRawOrder(started_tick=previous.tick)
                events.append({"seat": seat, "status": "started",
                               "order": "repeat_take_raw"})
            elif isinstance(request, SupplyTrip):
                obs = previous.observations[seat]
                if any(slot.get("item_type") is not None
                       for slot in obs["self_state"]["inventory"]):
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "inventory_not_empty"})
                    continue
                node = _nearest_visible_node(obs, LANE_RESOURCE[request.lane])
                if node is None:
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "no_visible_accessible_node"})
                    continue
                self._trips[seat] = _Trip(
                    lane=request.lane,
                    node_id=node["node_id"],
                    zone_id=node["zone_id"],
                    node_position=copy.deepcopy(node["position"]),
                    started_tick=previous.tick,
                )
                events.append({"seat": seat, "status": "started",
                               "lane": request.lane, "node_id": node["node_id"]})
            elif isinstance(request, (BuildRelay, MaintainSubsystem)):
                obs = previous.observations[seat]
                if isinstance(request, MaintainSubsystem):
                    status = (obs.get("base_status") or {}).get(request.subsystem.lower())
                    if not isinstance(status, dict) or "health" not in status:
                        events.append({"seat": seat, "status": "failed",
                                       "reason": "subsystem_not_visible"})
                        continue
                    if status["health"] >= 100:
                        events.append({"seat": seat, "status": "failed",
                                       "reason": "subsystem_not_damaged"})
                        continue
                if any(slot.get("item_type") is not None
                       for slot in obs["self_state"]["inventory"]):
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "inventory_not_empty"})
                    continue
                node = _nearest_visible_node(obs, tuple(LANE_RESOURCE.values()))
                if node is None:
                    events.append({"seat": seat, "status": "failed",
                                   "reason": "no_visible_accessible_raw_node"})
                    continue
                macro = ("maintain_subsystem" if isinstance(request, MaintainSubsystem)
                         else "build_relay")
                self._trips[seat] = _MaterialWork(
                    node_id=node["node_id"], zone_id=node["zone_id"],
                    node_position=copy.deepcopy(node["position"]),
                    resource_type=node["resource_type"], started_tick=previous.tick,
                    macro=macro,
                    subsystem=request.subsystem if isinstance(request, MaintainSubsystem) else None,
                )
                event = {"seat": seat, "status": "started", "macro": macro,
                         "node_id": node["node_id"]}
                if isinstance(request, MaintainSubsystem):
                    event["subsystem"] = request.subsystem
                events.append(event)
            else:
                commands[seat] = request

        for seat, trip in sorted(self._trips.items()):
            if seat in commands:
                continue
            if not isinstance(trip, (_GatherOrder, _ProcessOrder, _DepositOrder,
                                     _StoreRawOrder, _TakeRawOrder)) and (
                    previous.tick - trip.started_tick >= self._max_macro_ticks):
                trip.failure = "tick_limit"
            else:
                if isinstance(trip, _Trip):
                    next_action = self._next_action
                elif isinstance(trip, _GatherOrder):
                    next_action = self._next_gather_action
                elif isinstance(trip, _ProcessOrder):
                    next_action = self._next_process_action
                elif isinstance(trip, _DepositOrder):
                    next_action = self._next_deposit_action
                elif isinstance(trip, _StoreRawOrder):
                    next_action = self._next_store_raw_action
                elif isinstance(trip, _TakeRawOrder):
                    next_action = self._next_take_raw_action
                else:
                    next_action = self._next_material_action
                command = next_action(trip, previous.observations[seat], previous.tick,
                                      self._binding.outpost_location)
                if command is not None:
                    commands[seat] = command
            if trip.failure:
                events.append({"seat": seat, "status": "failed",
                               "reason": trip.failure})
            elif trip.phase == "done":
                if isinstance(trip, _Trip):
                    events.append({"seat": seat, "status": "completed",
                                   "lane": trip.lane})
                elif isinstance(trip, _GatherOrder):
                    events.append({"seat": seat, "status": "completed",
                                   "order": "repeat_gather", "reason": "node_depleted"})
                elif isinstance(trip, _ProcessOrder):
                    events.append({"seat": seat, "status": "completed",
                                   "order": "repeat_process", "reason": "no_eligible_raw_slot"})
                elif isinstance(trip, _DepositOrder):
                    events.append({"seat": seat, "status": "completed",
                                   "order": "repeat_deposit", "reason": "no_eligible_good_slot"})
                elif isinstance(trip, _StoreRawOrder):
                    events.append({"seat": seat, "status": "completed",
                                   "order": "repeat_store_raw",
                                   "reason": trip.completion_reason})
                elif isinstance(trip, _TakeRawOrder):
                    events.append({"seat": seat, "status": "completed",
                                   "order": "repeat_take_raw",
                                   "reason": trip.completion_reason})
                else:
                    event = {"seat": seat, "status": "completed", "macro": trip.macro}
                    if trip.subsystem is not None:
                        event["subsystem"] = trip.subsystem
                    events.append(event)
        for event in events:
            if event["status"] in ("failed", "completed"):
                self._trips.pop(event["seat"], None)

        try:
            self._last = self._binding.step(commands)
        except Exception:
            self.close()
            raise
        if self._last.terminated:
            for seat in sorted(self._trips):
                events.append({"seat": seat, "status": "episode_ended"})
            self._trips.clear()
        return self._result(self._last, commands, tuple(events))

    @staticmethod
    def _next_action(trip: _Trip, obs: dict, tick: int, outpost: dict):
        own = obs["self_state"]
        inventory = own["inventory"]
        location = own["location"]
        in_zone = location.get("kind") == "in_zone"
        zone = location.get("zone_id") if in_zone else None
        available = obs["available_actions"]
        expected_items = {LANE_RESOURCE[trip.lane], LANE_GOOD[trip.lane], None}
        if any(slot.get("item_type") not in expected_items for slot in inventory):
            trip.failure = "unexpected_inventory_item"
            return None

        if not ThawMacroEpisode._finished_pending(trip, obs):
            return None

        for _ in range(5):
            if trip.phase == "outbound":
                if in_zone and zone == trip.zone_id:
                    trip.phase = "gathering"
                    continue
                if not trip.move_issued:
                    trip.move_issued = True
                    trip.pending, trip.issued_tick = "move", tick
                    return {"Move": {"target": copy.deepcopy(trip.node_position)}}
                return None

            if trip.phase == "gathering":
                empty = [slot for slot in inventory if slot.get("item_type") is None]
                if not empty:
                    trip.phase = "returning"
                    trip.move_issued = False
                    continue
                gather = next((item for item in available.get("can_gather", [])
                               if item.get("node_id") == trip.node_id), None)
                if gather is None:
                    trip.failure = "node_unavailable_before_full"
                    return None
                trip.pending, trip.issued_tick = "gather", tick
                return {"Gather": {"resource_node": trip.node_id}}

            if trip.phase == "returning":
                if in_zone and zone == outpost["zone_id"]:
                    trip.phase = "processing"
                    continue
                if not trip.move_issued:
                    trip.move_issued = True
                    trip.pending, trip.issued_tick = "move", tick
                    return {"Move": {"target": copy.deepcopy(outpost["position"])}}
                return None

            if trip.phase == "processing":
                raw = next((slot for slot in inventory
                            if slot.get("item_type") == LANE_RESOURCE[trip.lane]), None)
                if raw is None:
                    trip.phase = "depositing"
                    continue
                station = next((item for item in available.get("can_process", [])
                                if raw["slot_index"] in item.get("processable_inventory_slots", [])),
                               None)
                if station is None:
                    trip.failure = "processing_unavailable"
                    return None
                trip.pending, trip.issued_tick = "process", tick
                return {"Process": {"input_slot": raw["slot_index"],
                                    "station": station["station_id"]}}

            if trip.phase == "depositing":
                goods = next((slot for slot in inventory
                              if slot.get("item_type") == LANE_GOOD[trip.lane]), None)
                if goods is None:
                    trip.phase = "done"
                    return None
                target = next((item for item in available.get("can_deposit", [])
                               if item.get("target_type") == "outpost"
                               and goods["slot_index"] in item.get("depositable_inventory_slots", [])),
                              None)
                if target is None:
                    trip.failure = "deposit_unavailable"
                    return None
                trip.pending, trip.issued_tick = "deposit", tick
                return {"Deposit": {"target": target["target_id"],
                                    "slot": goods["slot_index"]}}
        raise RuntimeError("supply trip did not settle within five phase transitions")

    @staticmethod
    def _finished_pending(trip: _Trip | _MaterialWork | _GatherOrder | _ProcessOrder
                          | _DepositOrder | _StoreRawOrder | _TakeRawOrder,
                          obs: dict) -> bool:
        if trip.pending is None:
            return True
        outcome = obs.get("last_action_outcome") or {}
        outcome_tick = outcome.get("outcome_tick")
        if type(outcome_tick) is not int or outcome_tick <= trip.issued_tick:
            return False
        submitted = (outcome.get("action_submitted") or {}).get("action_type")
        if submitted != trip.pending or outcome.get("result") in ("started", "pending"):
            return False
        if outcome.get("result") != "success":
            trip.failure = f"{trip.pending}_{outcome.get('result', 'failed')}"
            return False
        trip.pending = None
        return True

    @staticmethod
    def _next_gather_action(order: _GatherOrder, obs: dict, tick: int,
                            _outpost: dict):
        if not ThawMacroEpisode._finished_pending(order, obs):
            return None
        inventory = obs["self_state"]["inventory"]
        if not any(slot.get("item_type") is None for slot in inventory):
            order.failure = "inventory_full"
            return None
        node = next((item for item in obs.get("visible_resources", [])
                     if item.get("node_id") == order.node_id), None)
        if node is None:
            order.failure = "node_not_visible"
            return None
        if not node.get("accessible"):
            order.failure = "node_inaccessible"
            return None
        if not any(item.get("node_id") == order.node_id
                   for item in (obs.get("available_actions") or {}).get("can_gather", [])):
            if float(node.get("estimated_quantity") or 0) <= 0:
                order.phase = "done"
            else:
                order.failure = "gather_unavailable"
            return None
        order.pending, order.issued_tick = "gather", tick
        return {"Gather": {"resource_node": order.node_id}}

    @staticmethod
    def _next_process_action(order: _ProcessOrder, obs: dict, tick: int,
                             _outpost: dict):
        if not ThawMacroEpisode._finished_pending(order, obs):
            return None
        inventory = obs["self_state"]["inventory"]
        raw_slots = {slot["slot_index"] for slot in inventory
                     if slot.get("item_type") in LANE_RESOURCE.values()}
        if not raw_slots:
            order.phase = "done"
            return None
        station = next((item for item in (obs.get("available_actions") or {})
                        .get("can_process", [])
                        if item.get("station_id") == order.station_id), None)
        if station is None:
            order.failure = "station_unavailable"
            return None
        eligible = raw_slots.intersection(station.get("processable_inventory_slots", []))
        if not eligible:
            order.phase = "done"
            return None
        order.pending, order.issued_tick = "process", tick
        return {"Process": {"input_slot": min(eligible), "station": order.station_id}}

    @staticmethod
    def _next_deposit_action(order: _DepositOrder, obs: dict, tick: int,
                             _outpost: dict):
        if not ThawMacroEpisode._finished_pending(order, obs):
            return None
        inventory = obs["self_state"]["inventory"]
        good_slots = {slot["slot_index"] for slot in inventory
                      if slot.get("item_type") in order.accepted_goods
                      and slot.get("item_type") in LANE_GOOD.values()}
        if not good_slots:
            order.phase = "done"
            return None
        target = next((item for item in (obs.get("available_actions") or {})
                       .get("can_deposit", [])
                       if item.get("target_id") == order.target_id), None)
        if target is None:
            order.failure = "target_unavailable"
            return None
        eligible = good_slots.intersection(target.get("depositable_inventory_slots", []))
        if not eligible:
            order.phase = "done"
            return None
        order.pending, order.issued_tick = "deposit", tick
        return {"Deposit": {"target": order.target_id, "slot": min(eligible)}}

    @staticmethod
    def _next_store_raw_action(order: _StoreRawOrder, obs: dict, tick: int,
                               _outpost: dict):
        if not ThawMacroEpisode._finished_pending(order, obs):
            return None
        raw_slots = {slot["slot_index"] for slot in obs["self_state"]["inventory"]
                     if slot.get("item_type") in LANE_RESOURCE.values()}
        if not raw_slots:
            order.phase = "done"
            return None
        cache = obs.get("raw_cache") or {}
        slots = cache.get("slots") or []
        full_slots = bool(slots) and all(slot.get("item_type") is not None
                                         for slot in slots)
        full_units = (order.unit_capacity is not None
                      and sum(slot.get("quantity", 0) for slot in slots)
                      >= order.unit_capacity)
        if full_slots or full_units:
            order.phase = "done"
            order.completion_reason = "cache_full"
            return None
        offered = (obs.get("available_actions") or {}).get("can_store_raw", [])
        eligible = raw_slots.intersection(offered)
        if not eligible:
            order.failure = "store_unavailable"
            return None
        order.pending, order.issued_tick = "store_raw", tick
        return {"StoreRaw": {"slot": min(eligible)}}

    @staticmethod
    def _next_take_raw_action(order: _TakeRawOrder, obs: dict, tick: int,
                              _outpost: dict):
        if not ThawMacroEpisode._finished_pending(order, obs):
            return None
        if not any(slot.get("item_type") is None
                   for slot in obs["self_state"]["inventory"]):
            order.phase = "done"
            order.completion_reason = "inventory_full"
            return None
        cache = obs.get("raw_cache") or {}
        occupied = {slot["slot_index"] for slot in cache.get("slots") or []
                    if slot.get("item_type") in LANE_RESOURCE.values()}
        if not occupied:
            order.phase = "done"
            return None
        offered = (obs.get("available_actions") or {}).get("can_take_raw", [])
        eligible = occupied.intersection(offered)
        if not eligible:
            order.failure = "take_unavailable"
            return None
        order.pending, order.issued_tick = "take_raw", tick
        return {"TakeRaw": {"cache_slot": min(eligible)}}

    @staticmethod
    def _next_material_action(trip: _MaterialWork, obs: dict, tick: int, outpost: dict):
        own = obs["self_state"]
        inventory = own["inventory"]
        location = own["location"]
        in_zone = location.get("kind") == "in_zone"
        zone = location.get("zone_id") if in_zone else None
        available = obs["available_actions"]
        expected_items = {trip.resource_type, "BuildingMaterial", None}
        if any(slot.get("item_type") not in expected_items for slot in inventory):
            trip.failure = "unexpected_inventory_item"
            return None
        previous_action = trip.pending
        if not ThawMacroEpisode._finished_pending(trip, obs):
            return None
        if previous_action in ("build", "maintenance"):
            trip.phase = "done"
            return None

        for _ in range(6):
            if trip.phase == "outbound":
                if in_zone and zone == trip.zone_id:
                    trip.phase = "gathering"
                    continue
                if not trip.move_issued:
                    trip.move_issued = True
                    trip.pending, trip.issued_tick = "move", tick
                    return {"Move": {"target": copy.deepcopy(trip.node_position)}}
                return None

            if trip.phase == "gathering":
                if any(slot.get("item_type") == trip.resource_type for slot in inventory):
                    trip.phase = "returning"
                    trip.move_issued = False
                    continue
                gather = next((item for item in available.get("can_gather", [])
                               if item.get("node_id") == trip.node_id), None)
                if gather is None:
                    trip.failure = "node_unavailable"
                    return None
                trip.pending, trip.issued_tick = "gather", tick
                return {"Gather": {"resource_node": trip.node_id}}

            if trip.phase == "returning":
                if in_zone and zone == outpost["zone_id"]:
                    trip.phase = "processing"
                    continue
                if not trip.move_issued:
                    trip.move_issued = True
                    trip.pending, trip.issued_tick = "move", tick
                    return {"Move": {"target": copy.deepcopy(outpost["position"])}}
                return None

            if trip.phase == "processing":
                raw = next((slot for slot in inventory
                            if slot.get("item_type") == trip.resource_type), None)
                if raw is None:
                    if not any(slot.get("item_type") == "BuildingMaterial"
                               for slot in inventory):
                        trip.failure = "building_material_missing"
                        return None
                    trip.phase = ("maintaining" if trip.subsystem is not None
                                  else "building")
                    continue
                station = next((item for item in available.get("can_process", [])
                                if raw["slot_index"] in item.get(
                                    "processable_inventory_slots", [])), None)
                if station is None:
                    trip.failure = "processing_unavailable"
                    return None
                trip.pending, trip.issued_tick = "process", tick
                return {"Process": {"input_slot": raw["slot_index"],
                                    "station": station["station_id"],
                                    "building_material": True}}

            if trip.phase == "building":
                build = available.get("can_build") or {}
                relay = next((row for row in build.get("buildable", [])
                              if row.get("structure_type") == "CommRelay"
                              and row.get("unlocked", True) is True), None)
                if relay is None:
                    trip.failure = "relay_build_unavailable"
                    return None
                if relay.get("can_afford") is not True:
                    trip.failure = "relay_unaffordable"
                    return None
                trip.pending, trip.issued_tick = "build", tick
                return {"Build": {"structure_type": "CommRelay",
                                  "position": copy.deepcopy(own["position"])}}

            if trip.phase == "maintaining":
                if trip.subsystem not in available.get("can_maintain", []):
                    trip.failure = "maintenance_unavailable"
                    return None
                trip.pending, trip.issued_tick = "maintenance", tick
                return {"Maintenance": {"subsystem": trip.subsystem}}

            if trip.phase == "done":
                return None
        raise RuntimeError("material work did not settle within six phase transitions")

    def _result(self, transition: Transition, dispatched: dict,
                events: tuple[dict, ...]) -> MacroTransition:
        active = {}
        for seat, trip in sorted(self._trips.items()):
            if isinstance(trip, _Trip):
                label = {"lane": trip.lane}
            elif isinstance(trip, _GatherOrder):
                label = {"order": "repeat_gather", "pending": trip.pending}
            elif isinstance(trip, _ProcessOrder):
                label = {"order": "repeat_process", "pending": trip.pending}
            elif isinstance(trip, _DepositOrder):
                label = {"order": "repeat_deposit", "pending": trip.pending}
            elif isinstance(trip, _StoreRawOrder):
                label = {"order": "repeat_store_raw", "pending": trip.pending}
            elif isinstance(trip, _TakeRawOrder):
                label = {"order": "repeat_take_raw", "pending": trip.pending}
            else:
                label = {"macro": trip.macro}
            active[seat] = {**label, "phase": trip.phase,
                            "started_tick": trip.started_tick}
            if isinstance(trip, _ProcessOrder):
                active[seat]["station_id"] = trip.station_id
            elif isinstance(trip, _DepositOrder):
                active[seat]["target_id"] = trip.target_id
            elif not isinstance(trip, (_StoreRawOrder, _TakeRawOrder)):
                active[seat]["node_id"] = trip.node_id
            if isinstance(trip, _MaterialWork) and trip.subsystem is not None:
                active[seat]["subsystem"] = trip.subsystem
        return MacroTransition(
            tick=transition.tick,
            observations=copy.deepcopy(transition.observations),
            terminated=transition.terminated,
            result=copy.deepcopy(transition.result),
            dispatched=copy.deepcopy(dispatched),
            events=copy.deepcopy(events),
            active=active,
        )

    def save_snapshot(self) -> MacroSnapshot:
        """Save the world and pending adapter work at the same observed tick."""
        return MacroSnapshot(self._binding.save_snapshot(), copy.deepcopy(self._trips))

    def restore_snapshot(self, snapshot: MacroSnapshot) -> MacroTransition:
        """Resume from saved filtered views and pending adapter work."""
        if type(snapshot) is not MacroSnapshot:
            raise TypeError("snapshot must be a MacroSnapshot")
        restored = self._binding.restore_snapshot(snapshot.team)
        self._last = restored
        self._trips = copy.deepcopy(snapshot._work)
        return self._result(restored, {}, ())

    def close(self) -> None:
        self._binding.close()
        self._last = None
        self._trips.clear()

    def __enter__(self) -> ThawMacroEpisode:
        return self

    def __exit__(self, _type, _value, _trace) -> None:
        self.close()


def _nearest_visible_node(obs: dict, resource_type: str | tuple[str, ...]) -> dict | None:
    resource_types = ({resource_type} if isinstance(resource_type, str)
                      else set(resource_type))
    own_position = (obs.get("self_state") or {}).get("position") or {}
    try:
        x, y = float(own_position["x"]), float(own_position["y"])
    except (KeyError, TypeError, ValueError):
        return None
    choices = []
    for node in obs.get("visible_resources") or []:
        if (node.get("resource_type") not in resource_types
                or not node.get("accessible")
                or float(node.get("estimated_quantity") or 0) < 1):
            continue
        position = node.get("position") or {}
        if (type(node.get("node_id")) is not int
                or type(node.get("zone_id")) is not int
                or not all(isinstance(position.get(axis), (int, float))
                           and math.isfinite(position[axis]) for axis in ("x", "y"))):
            continue
        distance = math.hypot(float(position["x"]) - x, float(position["y"]) - y)
        choices.append((distance, node["node_id"], node))
    return min(choices, default=(None, None, None))[2]
