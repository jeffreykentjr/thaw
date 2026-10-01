"""Shared public-map and filtered-seat mapping for 22 discrete actions."""

from __future__ import annotations

import math

import numpy as np
from gymnasium import spaces

from openreward.pettingzoo_parallel import ACTION_NAMES, RESOURCE_TYPES

ZONE_CAPACITY = 16
GATHER_START = 1 + ZONE_CAPACITY
PROCESS_SLOT = GATHER_START + len(RESOURCE_TYPES)
DEPOSIT_SLOT = PROCESS_SLOT + 1
ACTION_COUNT = DEPOSIT_SLOT + 1
INTERACT_START = ACTION_COUNT
# Authored controls are appended to the basic PettingZoo action list. The
# discrete candidate index is separate from the wrapped action's verb code.
INTERACT_VERB = len(ACTION_NAMES)


def episode_interaction_count(config: str) -> int:
    """Number of configured controls, used to size the discrete action space."""
    from openreward.sim_manager import SimManager

    parsed = SimManager(config, tick_rate=None, realtime=False)._parsed_config
    return len(parsed.get("interactions", []))


def discrete_observation_space(base_space: spaces.Dict,
                               action_count: int = ACTION_COUNT) -> spaces.Dict:
    return spaces.Dict({
        **base_space.spaces,
        "zone_ids": spaces.Box(0, np.iinfo(np.uint32).max,
                               shape=(ZONE_CAPACITY,), dtype=np.uint32),
        "zone_xy": spaces.Box(-np.inf, np.inf,
                              shape=(ZONE_CAPACITY, 2), dtype=np.float32),
        "zone_mask": spaces.MultiBinary(ZONE_CAPACITY),
        "zone_links": spaces.MultiBinary((ZONE_CAPACITY, ZONE_CAPACITY)),
        "outpost_zone_mask": spaces.MultiBinary(ZONE_CAPACITY),
        "current_zone_index": spaces.Box(-1, ZONE_CAPACITY - 1,
                                          shape=(1,), dtype=np.int32),
        "route_destination_index": spaces.Box(-1, ZONE_CAPACITY - 1,
                                               shape=(1,), dtype=np.int32),
        "visible_open_neighbor_mask": spaces.MultiBinary(ZONE_CAPACITY),
        "action_mask": spaces.MultiBinary(action_count),
    })


def _action(verb: int, *, xy=(0.0, 0.0), entity_id: int = 0,
            slot: int = 0) -> dict:
    return {
        "verb": verb,
        "target_xy": np.asarray(xy, dtype=np.float32),
        "entity_id": entity_id,
        "slot": slot,
    }


class DiscreteSeatMapper:
    """Map one filtered seat view using a public registration layout.

    The mapper retains only static public map data. Dynamic candidates are
    returned to the caller, which must keep a separate list for each seat.
    """

    def __init__(self, layout: dict, outpost: dict, action_space: spaces.Dict,
                 interaction_count: int = 0):
        self.action_space = action_space
        if type(interaction_count) is not int or interaction_count < 0:
            raise ValueError("interaction_count must be a nonnegative integer")
        self.interaction_count = interaction_count
        self.action_count = ACTION_COUNT + interaction_count
        if not isinstance(layout, dict) or not isinstance(layout.get("zones"), list):
            raise RuntimeError("simulator did not report a public zone layout")
        zones = layout["zones"]
        if len(zones) > ZONE_CAPACITY:
            raise RuntimeError(
                f"public map has {len(zones)} zones, exceeding discrete zone capacity "
                f"of {ZONE_CAPACITY}"
            )
        seen = set()
        prepared = []
        for zone in zones:
            zone_id = zone["zone_id"]
            position = zone["position"]
            if (type(zone_id) is not int or not 0 <= zone_id < 2**32
                    or zone_id in seen):
                raise ValueError(f"invalid or duplicate public zone ID: {zone_id!r}")
            seen.add(zone_id)
            xy = np.asarray([position["x"], position["y"]], dtype=np.float32)
            if (not np.isfinite(xy).all()
                    or not action_space["target_xy"].contains(xy)):
                raise ValueError(f"public zone {zone_id} is outside Move target space")
            prepared.append({"zone_id": zone_id, "xy": xy})
        prepared.sort(key=lambda zone: zone["zone_id"])
        self.zones = prepared
        self.zone_index = {zone["zone_id"]: i for i, zone in enumerate(prepared)}
        if not isinstance(outpost, dict) or outpost.get("zone_id") not in self.zone_index:
            raise ValueError("public outpost zone is absent from the map")
        self.outpost_zone = outpost["zone_id"]
        route_endpoints = {}
        for route in layout.get("routes", []):
            route_id = route["route_id"]
            a, b = route["zone_a"], route["zone_b"]
            if (type(route_id) is not int or route_id in route_endpoints
                    or a not in self.zone_index or b not in self.zone_index
                    or a == b):
                raise ValueError(f"invalid or duplicate public route: {route_id!r}")
            route_endpoints[route_id] = (a, b)
        self.route_endpoints = route_endpoints

    def candidates_for(self, wire: dict) -> tuple[list[dict | None], np.ndarray]:
        candidates: list[dict | None] = [None] * self.action_count
        candidates[0] = _action(0)
        neighbors = np.zeros(ZONE_CAPACITY, dtype=np.int8)
        own = wire["self_state"]
        if own is None:
            return candidates, neighbors
        current = own["current_zone"]
        available = wire.get("available_actions") or {}
        if available.get("can_move") is True:
            for route in wire.get("visible_routes") or []:
                if route.get("traversable") is not True:
                    continue
                route_id = route.get("route_id")
                endpoints = self.route_endpoints.get(route_id)
                if endpoints is None:
                    continue
                a, b = endpoints
                if {route.get("zone_a"), route.get("zone_b")} != {a, b}:
                    raise RuntimeError(f"filtered route {route_id} disagrees with public map")
                destination = b if current == a else a if current == b else None
                if destination is not None:
                    index = self.zone_index[destination]
                    neighbors[index] = 1
                    candidates[1 + index] = _action(1, xy=self.zones[index]["xy"])
        position = own["position"]

        def distance(row):
            xy = row["position"]
            return math.hypot(xy["x"] - position["x"],
                              xy["y"] - position["y"])

        entity_space = self.action_space["entity_id"]
        slot_space = self.action_space["slot"]
        for offset, resource_type in enumerate(RESOURCE_TYPES):
            offers = [row for row in available.get("can_gather") or []
                      if row.get("resource_type") == resource_type
                      and entity_space.contains(row.get("node_id"))]
            if offers:
                chosen = min(offers, key=lambda row: (distance(row), row["node_id"]))
                candidates[GATHER_START + offset] = _action(
                    2, entity_id=chosen["node_id"])
        process = sorted((row["station_id"], slot)
                         for row in available.get("can_process") or []
                         if row.get("open_slots", 0) > 0
                         and entity_space.contains(row.get("station_id"))
                         for slot in row.get("processable_inventory_slots") or []
                         if slot_space.contains(slot))
        if process:
            station, slot = process[0]
            candidates[PROCESS_SLOT] = _action(3, entity_id=station, slot=slot)
        deposit = sorted((row["target_id"], slot)
                         for row in available.get("can_deposit") or []
                         if entity_space.contains(row.get("target_id"))
                         for slot in row.get("depositable_inventory_slots") or []
                         if slot_space.contains(slot))
        if deposit:
            target, slot = deposit[0]
            candidates[DEPOSIT_SLOT] = _action(4, entity_id=target, slot=slot)
        interactions = sorted(
            (row for row in available.get("can_interact") or []
             if row.get("available") is True
             and entity_space.contains(row.get("interaction_id"))),
            key=lambda row: row["interaction_id"],
        )
        if len(interactions) > self.interaction_count:
            raise RuntimeError("seat sees more interactions than the configured action space")
        for offset, row in enumerate(interactions):
            candidates[INTERACT_START + offset] = _action(
                INTERACT_VERB, entity_id=row["interaction_id"])
        return candidates, neighbors

    def project(self, numeric: dict, wire: dict, *, space: spaces.Dict,
                done: bool) -> tuple[dict, list[dict | None]]:
        zone_ids = np.zeros(ZONE_CAPACITY, dtype=np.uint32)
        zone_xy = np.zeros((ZONE_CAPACITY, 2), dtype=np.float32)
        zone_mask = np.zeros(ZONE_CAPACITY, dtype=np.int8)
        outpost_mask = np.zeros(ZONE_CAPACITY, dtype=np.int8)
        links = np.zeros((ZONE_CAPACITY, ZONE_CAPACITY), dtype=np.int8)
        for index, zone in enumerate(self.zones):
            zone_ids[index] = zone["zone_id"]
            zone_xy[index] = zone["xy"]
            zone_mask[index] = 1
        outpost_mask[self.zone_index[self.outpost_zone]] = 1
        for a, b in self.route_endpoints.values():
            i, j = self.zone_index[a], self.zone_index[b]
            links[i, j] = links[j, i] = 1
        own = wire["self_state"]
        current = self.zone_index.get(own["current_zone"], -1) if own else -1
        destination = -1
        if own and own["location"]["kind"] == "on_route":
            a, b = self.route_endpoints[own["location"]["route_id"]]
            if own["current_zone"] not in (a, b):
                raise RuntimeError("filtered route location disagrees with public map")
            destination = self.zone_index[b if own["current_zone"] == a else a]
        candidates, neighbors = self.candidates_for(wire)
        if done:
            candidates = [None] * self.action_count
            neighbors[:] = 0
        result = {
            **numeric,
            "zone_ids": zone_ids,
            "zone_xy": zone_xy,
            "zone_mask": zone_mask,
            "zone_links": links,
            "outpost_zone_mask": outpost_mask,
            "current_zone_index": np.asarray([current], dtype=np.int32),
            "route_destination_index": np.asarray([destination], dtype=np.int32),
            "visible_open_neighbor_mask": neighbors,
            "action_mask": np.asarray([item is not None for item in candidates],
                                      dtype=np.int8),
        }
        if not space.contains(result):
            raise RuntimeError("discrete seat observation left its declared space")
        return result, candidates
