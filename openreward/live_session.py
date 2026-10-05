"""Local continuous controller session with one clock and replayable orders.

The host owns grants and drives ``pump`` from one monotonic scheduler. Client
submission and observation never advance the world. The simulator remains on
its manual clock so every landed atomic action can be replayed exactly.
"""

from __future__ import annotations

import copy
from collections import deque
from dataclasses import dataclass
import json
import math
from pathlib import Path
import threading
import time

from openreward.granted_session import GrantedMultiScientistSession
from openreward.macro_actions import (
    BuildRelay, CancelOrder, MaintainSubsystem, RepeatDeposit, RepeatGather,
    RepeatProcess, SupplyTrip,
)

SESSION_VERSION = 3


@dataclass(frozen=True)
class PendingCommand:
    controller: str
    scientist: int
    command_id: str
    tool: str
    arguments: dict


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def offered_action(tool: str, args: dict, obs: dict, info: dict, *, scientist: int):
    """Resolve a player tool using its own filtered observation and public map."""
    aa = obs.get("available_actions") or {}
    own = obs["self_state"]
    if tool == "cancel_order":
        return CancelOrder()
    if tool == "send_message":
        from openreward.server import SendMessageParams, plan_message
        plan = plan_message(SendMessageParams(agent_id=scientist, **args),
                            episode_info=info, agent_count=info["agent_count"], tick=obs["tick"],
                            bandwidth_remaining=(aa.get("can_send_message") or {}).get("bandwidth_remaining"),
                            fauna_kinds=True, corruption_kinds="quarantined_until" in obs)
        if len(plan.actions) != 1:
            raise ValueError("send a separate note after a sighting or claim")
        return plan.actions[0]
    if tool == "standing_order":
        kind = args.get("kind")
        if kind == "supply_trip" and args.get("lane") in ("thermal", "power", "biofilter"):
            return SupplyTrip(args["lane"])
        if kind == "build_relay":
            return BuildRelay()
        if kind == "maintain" and args.get("subsystem") in ("Thermal", "Power", "Biofilter"):
            return MaintainSubsystem(args["subsystem"])
        for name, key, offer_key, offer_id, factory in (
            ("gather", "node_id", "can_gather", "node_id", RepeatGather),
            ("process", "station_id", "can_process", "station_id", RepeatProcess),
            ("deposit", "target_id", "can_deposit", "target_id", RepeatDeposit),
        ):
            if kind == name and type(args.get(key)) is int and any(
                row.get(offer_id) == args[key] for row in aa.get(offer_key, [])
            ):
                return factory(args[key])
        raise ValueError("this standing order is not offered")
    if tool == "move_to" and aa.get("can_move"):
        target = args.get("target_zone")
        if type(target) is int:
            zone = next((z for z in info.get("zones", []) if z["zone_id"] == target), None)
            if zone:
                return {"Move": {"target": zone["position"]}}
        route = next((r for r in info.get("routes", [])
                      if type(args.get("target_route")) is int
                      and r["route_id"] == args["target_route"]), None)
        if route and own["current_zone"] in (route["zone_a"], route["zone_b"]):
            target = route["zone_b"] if own["current_zone"] == route["zone_a"] else route["zone_a"]
            return offered_action("move_to", {"target_zone": target}, obs, info, scientist=scientist)
    elif tool == "gather":
        if type(args.get("resource_node")) is int and any(
            row.get("node_id") == args["resource_node"] for row in aa.get("can_gather", [])
        ):
            return {"Gather": {"resource_node": args["resource_node"]}}
    elif tool == "process":
        station = next((r for r in aa.get("can_process", [])
                        if type(args.get("station")) is int and r["station_id"] == args["station"]), None)
        slot = args.get("input_slot")
        material = args.get("building_material", False)
        if type(material) is not bool:
            raise ValueError("building_material must be a boolean")
        if station and type(slot) is int and slot in station["processable_inventory_slots"]:
            if args.get("recipe_id") is not None and not any(
                r["recipe_id"] == args["recipe_id"] and r["input_slot"] == slot
                for r in station.get("recipes", [])
            ):
                raise ValueError("recipe is not offered for this slot")
            if material and not any(r["slot_index"] == slot and r["item_type"] == "GeothermalOre"
                                    for r in own["inventory"]):
                raise ValueError("construction material needs raw ore")
            params = {"input_slot": slot, "station": args["station"], "building_material": material}
            if args.get("recipe_id") is not None:
                params["recipe_id"] = args["recipe_id"]
            return {"Process": params}
    elif tool == "deposit":
        if type(args.get("slot")) is int and any(
            r["target_id"] == args.get("target") and args["slot"] in r["depositable_inventory_slots"]
            for r in aa.get("can_deposit", [])
        ):
            return {"Deposit": {"target": args["target"], "slot": args["slot"]}}
    elif tool == "repair":
        if type(args.get("target")) is int and any(
            r["structure_id"] == args["target"] for r in aa.get("can_repair", [])
        ):
            return {"Repair": {"target": args["target"]}}
    elif tool == "build":
        if all(_number(args.get(key)) for key in ("x", "y")) and any(
            r["structure_type"] == args.get("structure_type") and r["can_afford"] and r.get("unlocked", True)
            for r in (aa.get("can_build") or {}).get("buildable", [])
        ):
            return {"Build": {"structure_type": args["structure_type"],
                              "position": {"x": args["x"], "y": args["y"]}}}
    elif tool == "maintain":
        subsystem = str(args.get("subsystem", "")).capitalize()
        if subsystem in aa.get("can_maintain", []):
            return {"Maintenance": {"subsystem": subsystem}}
    elif tool == "interact":
        if type(args.get("interaction_id")) is int and any(
            r["interaction_id"] == args["interaction_id"] and r["available"]
            for r in aa.get("can_interact", [])
        ):
            return {"Interact": {"interaction_id": args["interaction_id"]}}
    elif tool == "quarantine":
        if type(args.get("target")) is int and args["target"] in (aa.get("can_quarantine") or {}).get("targets", []):
            return {"Quarantine": {"target": args["target"]}}
    elif tool == "repel":
        if type(args.get("zone")) is int and (aa.get("can_repel") or {}).get("in_leviathan_zone") is True and aa["can_repel"].get("leviathan_zone") == args["zone"]:
            return {"Repel": {"zone": args["zone"]}}
    raise ValueError(f"{tool} is not currently offered to this scientist")


class LiveSession:
    """One fixed-pace local game; disconnected controllers do not pause it.

    ``pump`` must have one host owner. ``submit`` and ``observe`` can be called
    concurrently by transport threads. Queued commands are revalidated when
    they land, since movement, weather, and teammates can change an offer.
    """

    def __init__(self, grants: dict, *, pace_tps: float = 30., queue_limit: int = 64):
        if not _number(pace_tps) or not 0 < pace_tps <= 240:
            raise ValueError("pace_tps must be finite and in (0, 240]")
        if type(queue_limit) is not int or not 1 <= queue_limit <= 256:
            raise ValueError("queue_limit must be in [1, 256]")
        self._session = GrantedMultiScientistSession(grants, orders=True)
        self.pace_tps = pace_tps
        self.queue_limit = queue_limit
        self._lock = threading.RLock()
        self._queue: deque[PendingCommand] = deque()
        self._receipts: dict[tuple[str, str], dict] = {}
        self._deadline: float | None = None
        self._owner: int | None = None
        self._frames = None
        self._record = None
        self._known = {c: {} for c in self._session.controllers}
        self._seen = {c: set() for c in self._session.controllers}
        self._events = {c: deque(maxlen=32) for c in self._session.controllers}
        self._world_events = {c: deque(maxlen=64) for c in self._session.controllers}
        self._radio = {c: deque(maxlen=128) for c in self._session.controllers}
        self._radio_seen = {c: set() for c in self._session.controllers}

    @property
    def episode_info(self):
        return self._session.episode_info

    def reset(self, config: str, seed: int, *, now: float | None = None, record: Path | None = None,
              start_immediately: bool = True):
        with self._lock:
            if self._frames is not None:
                raise RuntimeError("create a new session for another episode")
            self.config_text = Path(config).read_text()
            self._frames = self._session.reset(config, seed)
            self._remember()
            self._deadline = ((time.monotonic() if now is None else now) + 1 / self.pace_tps
                              if start_immediately else None)
            if record:
                from openreward.live_record import inputs
                record.parent.mkdir(parents=True, exist_ok=True)
                self._record = record.open("x")
                self._write({"type": "header", "version": SESSION_VERSION,
                             **inputs(config, seed),
                             "grants": {c: list(self._session.scientists_for(c)) for c in self._session.controllers},
                             "pace_tps": self.pace_tps})
            return copy.deepcopy(self._frames)

    def start_clock(self, *, now: float | None = None):
        """Start once after the local ready screen. There is no pause operation."""
        with self._lock:
            if self._frames is None or self._deadline is not None:
                raise RuntimeError("clock can start once, after reset")
            self._deadline = (time.monotonic() if now is None else now) + 1 / self.pace_tps

    @property
    def started(self):
        return self._deadline is not None

    def submit(self, controller, scientist, tool, arguments, command_id):
        with self._lock:
            if scientist not in self._session.scientists_for(controller) or type(scientist) is not int:
                raise ValueError("controller has no grant for this scientist")
            if not isinstance(command_id, str) or not 1 <= len(command_id) <= 96:
                raise ValueError("command_id must contain 1 to 96 characters")
            if not isinstance(arguments, dict) or len(json.dumps(arguments, allow_nan=False)) > 4096:
                raise ValueError("arguments must be a bounded JSON object")
            key = controller, command_id
            fingerprint = {"scientist": scientist, "tool": tool, "arguments": arguments}
            previous = self._receipts.get(key)
            if previous:
                if previous["request"] != fingerprint:
                    raise ValueError("command_id reused for a different request")
                return copy.deepcopy(previous)
            frame = self._session.observe(controller)
            if frame.terminated:
                raise RuntimeError("episode has ended")
            offered_action(tool, arguments, frame.observations[scientist], self.episode_info, scientist=scientist)
            if len(self._queue) >= self.queue_limit:
                raise ValueError("command queue is full")
            receipt = {"command_id": command_id, "status": "queued", "received_tick": frame.tick,
                       "request": copy.deepcopy(fingerprint)}
            self._receipts[key] = receipt
            self._queue.append(PendingCommand(controller, scientist, command_id, tool, copy.deepcopy(arguments)))
            # Bounded deduplication history, including pending requests.
            if len(self._receipts) > 4096:
                oldest = next(k for k, v in self._receipts.items() if v["status"] != "queued")
                del self._receipts[oldest]
            return copy.deepcopy(receipt)

    def observe(self, controller):
        with self._lock:
            frame = self._session.observe(controller)
            return {"version": SESSION_VERSION, "clock": "continuous", "pace_tps": self.pace_tps,
                    "tick": frame.tick, "terminated": frame.terminated, "result": frame.result,
                    "scientists": list(self._session.scientists_for(controller)),
                    "observations": frame.observations, "orders": frame.orders,
                    "order_events": list(frame.order_events),
                    "radio": copy.deepcopy(list(self._radio[controller])),
                    "known_nodes": copy.deepcopy(list(self._known[controller].values())),
                    "unseen_zones": sorted(z["zone_id"] for z in self.episode_info["zones"]
                                           if z["zone_id"] not in self._seen[controller]),
                    "order_history": copy.deepcopy(list(self._events[controller])),
                    "world_events": copy.deepcopy(list(self._world_events[controller])),
                    "receipts": [copy.deepcopy(r) for (c, _), r in self._receipts.items() if c == controller]}

    def pump(self, *, now: float | None = None, max_ticks: int = 4):
        """Advance due ticks, never skip them. Return the number actually run."""
        with self._lock:
            if self._deadline is None:
                raise RuntimeError("reset must be called before pump")
            thread = threading.get_ident()
            if self._owner is not None and self._owner != thread:
                raise RuntimeError("only the scheduler owner may advance this session")
            self._owner = thread
            now = time.monotonic() if now is None else now
            if not _number(now) or type(max_ticks) is not int or max_ticks < 1:
                raise ValueError("invalid scheduler time or tick budget")
            count = 0
            while self._deadline <= now and count < max_ticks and not next(iter(self._frames.values())).terminated:
                commands = {}
                used = set()
                retained = deque()
                for command in self._queue:
                    if command.scientist in used:
                        retained.append(command)
                        continue
                    used.add(command.scientist)
                    receipt = self._receipts[(command.controller, command.command_id)]
                    obs = self._session.observe(command.controller).observations[command.scientist]
                    try:
                        action = offered_action(command.tool, command.arguments, obs, self.episode_info, scientist=command.scientist)
                        commands.setdefault(command.controller, {})[command.scientist] = action
                        receipt.update(status="landed", land_tick=next(iter(self._frames.values())).tick + 1)
                    except ValueError as exc:
                        receipt.update(status="rejected", reason=str(exc))
                self._queue = retained
                self._frames = self._session.step(commands)
                self._remember()
                for controller, transition in self._frames.items():
                    for observation in transition.observations.values():
                        for message in observation.get("messages", []):
                            key = json.dumps(message, sort_keys=True)
                            if key not in self._radio_seen[controller]:
                                self._radio[controller].append({**copy.deepcopy(message),
                                                                "received_tick": transition.tick})
                                self._radio_seen[controller].add(key)
                    # Keep deduplication bounded along with the retained inbox.
                    self._radio_seen[controller] = {
                        json.dumps({k: v for k, v in row.items() if k != "received_tick"}, sort_keys=True)
                        for row in self._radio[controller]
                    }
                frame = next(iter(self._frames.values()))
                self._write({"type": "tick", "tick": frame.tick, "actions": self._session.dispatched})
                if frame.terminated:
                    self._checkpoint("end")
                self._deadline += 1 / self.pace_tps
                count += 1
            return count

    def _remember(self):
        from openreward.live_events import observed_events
        for controller, frame in self._frames.items():
            # Capture every fixed tick, including ticks between UI refreshes.
            self._world_events[controller].extend(observed_events(frame.observations, frame.tick))
            for scientist, obs in frame.observations.items():
                for message in obs.get("message_receipts", []):
                    # One atomic command per scientist per fixed tick. The
                    # simulator stamps this receipt with that exact send tick,
                    # including its later delivery update.
                    matches = [r for (c, _), r in self._receipts.items()
                               if c == controller and r["request"]["scientist"] == scientist
                               and r["request"]["tool"] == "send_message"
                               and r.get("land_tick") == message["tick"]]
                    if len(matches) == 1:
                        history = matches[0].setdefault("message_receipts", [])
                        if not any(row["receipt"] == message for row in history):
                            history.append({"observed_tick": frame.tick,
                                            "receipt": copy.deepcopy(message)})
                            del history[:-8]
                self._seen[controller].update(z["zone_id"] for z in obs.get("visible_zones", []))
                for node in obs.get("visible_resources", []):
                    self._known[controller][node["node_id"]] = {
                        "node_id": node["node_id"], "zone": node["zone_id"],
                        "type": node["resource_type"], "quantity": node["estimated_quantity"],
                        "quantity_max": node.get("quantity_max"), "regen_rate": node.get("regen_rate"),
                        "accessible": node["accessible"], "known_at_tick": frame.tick, "source": "seen",
                    }
            for event in frame.order_events:
                self._events[controller].append({"tick": frame.tick, **event})

    def _write(self, row):
        if self._record:
            self._record.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
            self._record.flush()

    def _checkpoint(self, kind):
        from openreward.live_record import digest
        observations = {str(k): obs for frame in self._frames.values() for k, obs in frame.observations.items()}
        # Replay observes exactly the granted scientists. Ungranted streams
        # do not belong to a player's checkpoint.
        self._write({"type": kind, "tick": next(iter(self._frames.values())).tick,
                     "result": next(iter(self._frames.values())).result,
                     "observations_sha256": digest(observations)})

    def close(self):
        with self._lock:
            if self._frames is not None and self._record:
                self._checkpoint("checkpoint")
            self._session.close()
            if self._record:
                self._record.close()
                self._record = None
