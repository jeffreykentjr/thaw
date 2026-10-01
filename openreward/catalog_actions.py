"""Shared numeric action catalog for one exact-tick filtered scientist view."""

from __future__ import annotations

import math

import numpy as np
from gymnasium import spaces

from openreward.discrete_seat_mapping import (
    ACTION_COUNT, ZONE_CAPACITY, DiscreteSeatMapper, discrete_observation_space,
)
from openreward.numeric_observation import numeric_observation_space, project_numeric_wire
from openreward.pettingzoo_parallel import STRUCTURE_TYPES, ThawParallelEnv

CANDIDATE_CAPACITY = 96
INVENTORY_CAPACITY = 16
SHARED_ROUTE_CAPACITY = 32
RESEARCH_NODE_CAPACITY = 16
MESSAGE_INBOX_CAPACITY = 32
TASK_TEXT_BYTES = 64
KIND_NAMES = (
    "Noop", "Continue", "Move", "Gather", "Process", "Deposit", "StoreRaw",
    "TakeRaw", "Maintenance", "ClaimTeamTask", "ReleaseTeamTask", "Repair",
    "Repel", "Quarantine", "Build", "SetTeamMarker", "PublishRoute", "GiveRaw",
    "SendMessage", "Interact",
)
DEFAULT_KIND_COUNT = len(KIND_NAMES) - 1
MESSAGE_KIND_CODE = KIND_NAMES.index("SendMessage")
FEATURE_NAMES = (
    "target_x", "target_y", "distance", "item_type", "quantity", "quality",
    "yield_factor", "subsystem_health",
)
ITEM_TYPES = (
    "GeothermalOre", "CryoCrystal", "XenofloraSample", "HeatCell", "FuelRod",
    "FilterCompound", "BuildingMaterial",
)
SUBSYSTEMS = ("Thermal", "Power", "Biofilter")
ROUTE_TERRAINS = ("frozen", "thawing", "thawed", "flooded", "overgrown")
RESEARCH_TRIGGERS = {"start": 1, "heat_cell": 2, "fuel_rod": 3,
                     "filter_compound": 4}
RESEARCH_DRAIN_SYSTEMS = {"thermal": 1, "power": 2, "biofilter": 3}
RECIPE_CODES = {
    "geothermal_ore_to_fuel_rod": 1,
    "cryo_crystal_to_fuel_rod": 3,
    "cryo_crystal_to_filter_compound": 4,
    "geothermal_ore_to_heat_cell": 5,
}
BUILDING_MATERIAL_CODE = 2
REGISTRY_RECIPE_CODE = max(RECIPE_CODES.values()) + 1
DEFAULT_RECIPE = "geothermal_ore_to_heat_cell"
TASK_NOTE_TEMPLATES = (
    "Gather raw material",
    "Deliver heat cells",
    "Restore power",
)
MESSAGE_NOTE_TEMPLATES = ("Need help", "Returning to outpost", "Ready for handoff")
CONTINUE = object()


def _note_bandwidth_cost(note: str) -> int:
    extra = max(0, len(note.encode("utf-8")) - 16)
    return 1 + (extra + 15) // 16


def catalog_observation_space(map_space=None, *, message_actions: bool = False,
                              own_role_features: bool = False):
    if map_space is None:
        map_space = discrete_observation_space(numeric_observation_space(
            own_role_features=own_role_features))
    fields = {
        **{key: space for key, space in map_space.spaces.items()
           if key != "action_mask"},
        "candidate_mask": spaces.MultiBinary(CANDIDATE_CAPACITY),
        "candidate_kinds": spaces.Box(0, len(KIND_NAMES) - 1,
                                      shape=(CANDIDATE_CAPACITY,), dtype=np.int8),
        "candidate_target_ids": spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(CANDIDATE_CAPACITY,),
            dtype=np.uint64,
        ),
        "candidate_slots": spaces.Box(-1, np.iinfo(np.int32).max,
                                      shape=(CANDIDATE_CAPACITY,), dtype=np.int32),
        "candidate_recipe_codes": spaces.Box(0, REGISTRY_RECIPE_CODE,
                                              shape=(CANDIDATE_CAPACITY,), dtype=np.int8),
        "candidate_process_open_slots": spaces.Box(
            0, np.iinfo(np.int32).max, shape=(CANDIDATE_CAPACITY,), dtype=np.int32,
        ),
        "candidate_features": spaces.Box(
            -np.inf, np.inf, shape=(CANDIDATE_CAPACITY, len(FEATURE_NAMES)),
            dtype=np.float32,
        ),
        "inventory_items": spaces.Box(
            0, np.inf, shape=(INVENTORY_CAPACITY, 2), dtype=np.float32,
        ),
        "shared_route_mask": spaces.MultiBinary(SHARED_ROUTE_CAPACITY),
        "shared_route_ids": spaces.Box(
            0, np.iinfo(np.uint32).max, shape=(SHARED_ROUTE_CAPACITY,),
            dtype=np.uint32,
        ),
        "shared_route_zone_ids": spaces.Box(
            0, np.iinfo(np.uint32).max, shape=(SHARED_ROUTE_CAPACITY, 2),
            dtype=np.uint32,
        ),
        "shared_route_owners": spaces.Box(
            0, np.iinfo(np.uint32).max, shape=(SHARED_ROUTE_CAPACITY,),
            dtype=np.uint32,
        ),
        "shared_route_traversable": spaces.MultiBinary(SHARED_ROUTE_CAPACITY),
        "shared_route_terrain_codes": spaces.Box(
            0, len(ROUTE_TERRAINS), shape=(SHARED_ROUTE_CAPACITY,),
            dtype=np.int8,
        ),
        "shared_route_thaw_levels": spaces.Box(
            -np.inf, np.inf, shape=(SHARED_ROUTE_CAPACITY,), dtype=np.float32,
        ),
        "shared_route_timing": spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(SHARED_ROUTE_CAPACITY, 3),
            dtype=np.uint64,
        ),
        "research_node_mask": spaces.MultiBinary(RESEARCH_NODE_CAPACITY),
        "research_goal": spaces.MultiBinary(RESEARCH_NODE_CAPACITY),
        "research_goal_any": spaces.MultiBinary(RESEARCH_NODE_CAPACITY),
        "research_unlocked": spaces.MultiBinary(RESEARCH_NODE_CAPACITY),
        "research_choice_group": spaces.Box(
            0, RESEARCH_NODE_CAPACITY, shape=(RESEARCH_NODE_CAPACITY,), dtype=np.int8),
        "research_drain_system": spaces.Box(
            0, len(RESEARCH_DRAIN_SYSTEMS), shape=(RESEARCH_NODE_CAPACITY,), dtype=np.int8),
        "research_drain_multiplier": spaces.Box(
            0, 1, shape=(RESEARCH_NODE_CAPACITY,), dtype=np.float32),
        "research_xenoflora_regrowth_multiplier": spaces.Box(
            0, 4, shape=(RESEARCH_NODE_CAPACITY,), dtype=np.float32),
        "research_yield_recipe_codes": spaces.Box(
            0, max(RECIPE_CODES.values()), shape=(RESEARCH_NODE_CAPACITY,), dtype=np.int8),
        "research_recipe_yield_multiplier": spaces.Box(
            0, 4, shape=(RESEARCH_NODE_CAPACITY,), dtype=np.float32),
        "research_prerequisites": spaces.MultiBinary(
            (RESEARCH_NODE_CAPACITY, RESEARCH_NODE_CAPACITY)),
        "research_trigger_codes": spaces.Box(
            0, max(RESEARCH_TRIGGERS.values()), shape=(RESEARCH_NODE_CAPACITY,),
            dtype=np.int8,
        ),
        "candidate_task_updated_ticks": spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(CANDIDATE_CAPACITY,),
            dtype=np.uint64,
        ),
        "candidate_task_text_bytes": spaces.Box(
            0, 255, shape=(CANDIDATE_CAPACITY, TASK_TEXT_BYTES), dtype=np.uint8,
        ),
        "candidate_task_text_lengths": spaces.Box(
            0, TASK_TEXT_BYTES, shape=(CANDIDATE_CAPACITY,), dtype=np.uint8,
        ),
        "candidate_task_template_codes": spaces.Box(
            0, len(TASK_NOTE_TEMPLATES), shape=(CANDIDATE_CAPACITY,),
            dtype=np.int8,
        ),
        "candidate_structure_types": spaces.Box(
            0, len(STRUCTURE_TYPES), shape=(CANDIDATE_CAPACITY,), dtype=np.int8,
        ),
        "candidate_repel_state": spaces.Box(
            -1, np.iinfo(np.uint32).max, shape=(CANDIDATE_CAPACITY, 3),
            dtype=np.int64,
        ),
        "candidate_quarantine_timing": spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(CANDIDATE_CAPACITY, 2),
            dtype=np.uint64,
        ),
    }
    if message_actions:
        fields["message_bandwidth_remaining"] = spaces.Box(
            0, np.iinfo(np.uint32).max, shape=(1,), dtype=np.uint32)
        fields["candidate_message_template_codes"] = spaces.Box(
            0, len(MESSAGE_NOTE_TEMPLATES), shape=(CANDIDATE_CAPACITY,),
            dtype=np.int8)
        fields["candidate_message_broadcast"] = spaces.MultiBinary(CANDIDATE_CAPACITY)
        fields["message_inbox_mask"] = spaces.MultiBinary(MESSAGE_INBOX_CAPACITY)
        fields["message_inbox_senders"] = spaces.Box(
            0, np.iinfo(np.uint32).max, shape=(MESSAGE_INBOX_CAPACITY,),
            dtype=np.uint32)
        fields["message_inbox_template_codes"] = spaces.Box(
            0, len(MESSAGE_NOTE_TEMPLATES), shape=(MESSAGE_INBOX_CAPACITY,),
            dtype=np.int8)
        fields["message_inbox_delivery_ticks"] = spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(MESSAGE_INBOX_CAPACITY,),
            dtype=np.uint64)
        fields["message_inbox_age_ticks"] = spaces.Box(
            0, np.iinfo(np.uint64).max, shape=(MESSAGE_INBOX_CAPACITY,),
            dtype=np.uint64)
    return spaces.Dict(fields)


class CatalogMapper:
    """Project catalog rows for any seat using only its wire and the public map."""

    def __init__(self, layout: dict, outpost: dict, episode: dict | None = None,
                 *, message_actions: bool = False,
                 own_role_features: bool = False):
        action_space = spaces.Dict({
            "target_xy": spaces.Box(-1000.0, 1000.0, shape=(2,), dtype=np.float32),
            "entity_id": spaces.Discrete(2**32),
            "slot": spaces.Discrete(64),
        })
        self._mapper = DiscreteSeatMapper(
            layout, outpost, action_space, interaction_count=CANDIDATE_CAPACITY,
        )
        self.outpost = outpost
        self.numeric_space = numeric_observation_space(
            own_role_features=own_role_features)
        self.map_space = discrete_observation_space(
            self.numeric_space, ACTION_COUNT + CANDIDATE_CAPACITY,
        )
        if type(message_actions) is not bool:
            raise TypeError("message_actions must be a boolean")
        self.message_actions = message_actions
        self.observation_space = catalog_observation_space(
            self.map_space, message_actions=message_actions)
        self._research = self._research_registration(episode or {})

    @staticmethod
    def _research_registration(episode: dict) -> dict:
        fields = {
            "research_node_mask": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_goal": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_goal_any": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_choice_group": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_drain_system": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_drain_multiplier": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.float32),
            "research_xenoflora_regrowth_multiplier": np.zeros(
                RESEARCH_NODE_CAPACITY, dtype=np.float32),
            "research_yield_recipe_codes": np.zeros(
                RESEARCH_NODE_CAPACITY, dtype=np.int8),
            "research_recipe_yield_multiplier": np.zeros(
                RESEARCH_NODE_CAPACITY, dtype=np.float32),
            "research_prerequisites": np.zeros(
                (RESEARCH_NODE_CAPACITY, RESEARCH_NODE_CAPACITY), dtype=np.int8),
            "research_trigger_codes": np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8),
        }
        criteria = [row for row in episode.get("scenario_criteria") or []
                    if row.get("type") in ("complete_research", "complete_any_research")]
        if not criteria:
            return {"fields": fields, "node_index": {}}
        if sum(row["type"] == "complete_any_research" for row in criteria) > 1:
            raise ValueError("research catalog supports one any-choice objective")
        nodes = (episode.get("tech_tree") or {}).get("nodes") or []
        if not nodes or len(nodes) > RESEARCH_NODE_CAPACITY:
            raise ValueError(
                f"research objective needs 1 to {RESEARCH_NODE_CAPACITY} nodes")
        node_index = {node["id"]: index for index, node in enumerate(nodes)}
        if len(node_index) != len(nodes):
            raise ValueError("research objective has duplicate node IDs")
        groups = {}
        for index, node in enumerate(nodes):
            fields["research_node_mask"][index] = 1
            trigger = node["trigger"]
            if node.get("choice_group") is not None:
                group = node["choice_group"]
                fields["research_choice_group"][index] = groups.setdefault(
                    group, len(groups) + 1)
            effects = ([node["effect"]] if node.get("effect") else [])
            effects.extend(node.get("effects") or [])
            for effect in effects:
                if effect.get("type") == "drain_multiplier":
                    system = effect.get("subsystem")
                    multiplier = effect.get("multiplier")
                    if (system not in RESEARCH_DRAIN_SYSTEMS
                            or type(multiplier) not in (int, float)
                            or not math.isfinite(multiplier)
                            or not 0 < multiplier <= 1):
                        raise ValueError("unsupported research drain effect")
                    fields["research_drain_system"][index] = RESEARCH_DRAIN_SYSTEMS[system]
                    fields["research_drain_multiplier"][index] = multiplier
                elif effect.get("type") == "xenoflora_regrowth_multiplier":
                    multiplier = effect.get("multiplier")
                    if (type(multiplier) not in (int, float)
                            or not math.isfinite(multiplier)
                            or not 1 < multiplier <= 4):
                        raise ValueError("unsupported research xenoflora regrowth effect")
                    fields["research_xenoflora_regrowth_multiplier"][index] = multiplier
                elif effect.get("type") == "recipe_yield_multiplier":
                    recipe_id = effect.get("recipe_id")
                    multiplier = effect.get("multiplier")
                    if recipe_id not in RECIPE_CODES:
                        raise ValueError("unsupported research recipe yield target")
                    if (type(multiplier) not in (int, float)
                            or not math.isfinite(multiplier)
                            or not 1 < multiplier <= 2):
                        raise ValueError("unsupported research recipe yield multiplier")
                    fields["research_yield_recipe_codes"][index] = RECIPE_CODES[recipe_id]
                    fields["research_recipe_yield_multiplier"][index] = multiplier
            if trigger["type"] == "start":
                item = "start"
            elif trigger["type"] == "station_deposit":
                item = trigger.get("item")
            else:
                raise ValueError(f"unsupported research trigger: {trigger['type']!r}")
            if item not in RESEARCH_TRIGGERS:
                raise ValueError(f"unsupported research deposit trigger: {item!r}")
            fields["research_trigger_codes"][index] = RESEARCH_TRIGGERS[item]
            for parent in node["prerequisites"]:
                if parent not in node_index:
                    raise ValueError(f"unknown research prerequisite: {parent!r}")
                fields["research_prerequisites"][index, node_index[parent]] = 1
        for criterion in criteria:
            for node_id in criterion["node_ids"]:
                if node_id not in node_index:
                    raise ValueError(f"unknown required research node: {node_id!r}")
                field = ("research_goal_any" if criterion["type"] ==
                         "complete_any_research" else "research_goal")
                fields[field][node_index[node_id]] = 1
        return {"fields": fields, "node_index": node_index}

    @staticmethod
    def _item(row: dict) -> tuple[float, float, float]:
        item_type = row.get("item_type")
        try:
            code = ITEM_TYPES.index(item_type) + 1
        except ValueError as exc:
            raise ValueError(f"unknown offered item type: {item_type!r}") from exc
        return float(code), float(row["quantity"]), float(row["quality"])

    @staticmethod
    def _id(value) -> int:
        if type(value) is not int or not 0 <= value < 2**64:
            raise ValueError(f"offered target ID is outside uint64: {value!r}")
        return value

    @staticmethod
    def _slot(value) -> int:
        if type(value) is not int or not 0 <= value <= np.iinfo(np.int32).max:
            raise ValueError(f"offered slot is outside int32: {value!r}")
        return value

    @staticmethod
    def _u32(value, name: str) -> int:
        if type(value) is not int or not 0 <= value < 2**32:
            raise ValueError(f"{name} is outside uint32: {value!r}")
        return value

    @staticmethod
    def _xy(row: dict) -> tuple[float, float]:
        position = row["position"]
        xy = (float(position["x"]), float(position["y"]))
        if not all(math.isfinite(value) for value in xy):
            raise ValueError("offered target position is not finite")
        return xy

    def project(self, wire: dict, tick: int, done: bool, *, seat_id: int):
        if wire["tick"] != tick:
            raise RuntimeError("controlled scientist observation is not tick aligned")
        fields = ThawParallelEnv._numeric_resources(
            wire["visible_resources"], seat=seat_id,
        )
        numeric = project_numeric_wire(
            wire, tick, fields, space=self.numeric_space,
        )
        mapped, move_candidates = self._mapper.project(
            numeric, wire, space=self.map_space, done=done,
        )
        mapped.pop("action_mask")
        own = wire["self_state"]
        carried = np.zeros((INVENTORY_CAPACITY, 2), dtype=np.float32)
        for row in own["inventory"] if own else []:
            slot = self._slot(row["slot_index"])
            if slot >= INVENTORY_CAPACITY:
                raise RuntimeError("filtered inventory exceeds catalog capacity")
            if row.get("item_type"):
                item_type, quantity, _ = self._item(row)
                carried[slot] = (item_type, quantity)
        reports = sorted(wire.get("shared_routes") or [],
                         key=lambda row: row["route"]["route_id"])
        if len(reports) > SHARED_ROUTE_CAPACITY:
            raise RuntimeError("filtered shared route board exceeds catalog capacity")
        shared_mask = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.int8)
        shared_ids = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.uint32)
        shared_zones = np.zeros((SHARED_ROUTE_CAPACITY, 2), dtype=np.uint32)
        shared_owners = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.uint32)
        shared_traversable = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.int8)
        shared_terrain = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.int8)
        shared_thaw = np.zeros(SHARED_ROUTE_CAPACITY, dtype=np.float32)
        shared_timing = np.zeros((SHARED_ROUTE_CAPACITY, 3), dtype=np.uint64)
        seen_reports = set()
        for index, report in enumerate(reports):
            route = report["route"]
            route_id = self._u32(route["route_id"], "shared route")
            if route_id in seen_reports:
                raise RuntimeError(f"duplicate shared route report {route_id}")
            seen_reports.add(route_id)
            endpoints = self._mapper.route_endpoints.get(route_id)
            if endpoints is None or {route.get("zone_a"), route.get("zone_b")} != set(endpoints):
                raise RuntimeError(f"shared route {route_id} disagrees with public map")
            terrain = route["terrain"]
            if terrain not in ROUTE_TERRAINS:
                raise ValueError(f"unknown shared route terrain: {terrain!r}")
            thaw = np.float32(route["thaw_level"])
            if not np.isfinite(thaw):
                raise ValueError("shared route thaw level is not finite")
            if type(route["traversable"]) is not bool:
                raise ValueError("shared route traversability is not Boolean")
            shared_mask[index] = 1
            shared_ids[index] = route_id
            shared_zones[index] = endpoints
            shared_owners[index] = self._u32(report["owner"], "shared route owner")
            shared_traversable[index] = int(route["traversable"])
            shared_terrain[index] = ROUTE_TERRAINS.index(terrain) + 1
            shared_thaw[index] = thaw
            shared_timing[index] = [self._id(report[name]) for name in
                                    ("updated_tick", "age_ticks", "ticks_remaining")]
        available = wire.get("available_actions") or {}
        inventory = {row["slot_index"]: row for row in own["inventory"]} if own else {}
        cache = {row["slot_index"]: row for row in
                 (wire.get("raw_cache") or {}).get("slots") or []}
        own_xy = self._xy(own) if own else (0.0, 0.0)
        outpost_xy = self._xy(self.outpost)
        entries = []

        def add(kind, command, *, target=0, slot=-1, recipe=0,
                xy=(0.0, 0.0), item=(0.0, 0.0, 0.0), yield_factor=0.0,
                health=0.0, task=None, structure=0, repel=None, quarantine=None,
                template=0, open_slots=0, message_template=0, message_broadcast=0):
            x, y = xy
            features = (x, y, math.dist(own_xy, xy), *item, yield_factor, health)
            entries.append((kind, command, self._id(target), slot, recipe,
                            features, task, structure, repel, quarantine, template,
                            open_slots, message_template, message_broadcast))

        add(0, "Noop", xy=own_xy)
        add(1, CONTINUE, xy=own_xy)
        for index in range(ZONE_CAPACITY):
            command = move_candidates[1 + index]
            zone = self._mapper.zones[index] if index < len(self._mapper.zones) else None
            if zone is None:
                add(2, None)
            else:
                xy = tuple(float(value) for value in zone["xy"])
                add(2, {"Move": {"target": {"x": xy[0], "y": xy[1]}}}
                    if command is not None else None,
                    target=zone["zone_id"], xy=xy)
        for row in sorted(available.get("can_gather") or [], key=lambda r: r["node_id"]):
            target = self._id(row["node_id"])
            item = (float(ITEM_TYPES.index(row["resource_type"]) + 1),
                    float(row["estimated_quantity"]), float(row["estimated_quality"]))
            add(3, {"Gather": {"resource_node": target}}, target=target,
                xy=self._xy(row), item=item)
        for row in sorted(available.get("can_process") or [], key=lambda r: r["station_id"]):
            if row["open_slots"] <= 0:
                continue
            open_slots = self._slot(row["open_slots"])
            target = self._id(row["station_id"])
            choices = sorted(row.get("recipes") or [],
                             key=lambda r: (r["input_slot"], r["recipe_id"]))
            for slot in sorted(row["processable_inventory_slots"]):
                slot = self._slot(slot)
                if slot not in inventory:
                    raise RuntimeError("Process offer names an absent inventory slot")
                input_item = self._item(inventory[slot])
                base = {"input_slot": slot, "station": target}
                add(4, {"Process": base}, target=target, slot=slot,
                    xy=self._xy(row), item=input_item, open_slots=open_slots)
                for choice in choices:
                    if choice["input_slot"] != slot:
                        continue
                    recipe_id = choice["recipe_id"]
                    if recipe_id == DEFAULT_RECIPE:
                        continue
                    recipe_code = RECIPE_CODES.get(recipe_id)
                    item = input_item
                    if recipe_code is None:
                        output_item = choice.get("output_item")
                        if output_item not in ITEM_TYPES[3:6]:
                            raise ValueError(
                                f"unsupported output item for registry recipe "
                                f"{recipe_id!r}: {output_item!r}"
                            )
                        # The existing item feature names the carried input for
                        # built-in choices. Registry recipes use it for their
                        # output; candidate_slots and inventory_items identify
                        # the input without adding another observation field.
                        item = (float(ITEM_TYPES.index(output_item) + 1),
                                item[1], item[2])
                        recipe_code = REGISTRY_RECIPE_CODE
                    add(4, {"Process": {**base, "recipe_id": recipe_id}},
                        target=target, slot=slot, recipe=recipe_code,
                        xy=self._xy(row), item=item,
                        yield_factor=float(choice["yield_factor"]),
                        open_slots=open_slots)
                if inventory[slot]["item_type"] in ITEM_TYPES[:3]:
                    add(4, {"Process": {**base, "building_material": True}},
                        target=target, slot=slot, recipe=BUILDING_MATERIAL_CODE,
                        xy=self._xy(row), item=input_item, open_slots=open_slots)
        for row in sorted(available.get("can_deposit") or [], key=lambda r: r["target_id"]):
            target = self._id(row["target_id"])
            for slot in sorted(row["depositable_inventory_slots"]):
                slot = self._slot(slot)
                if slot not in inventory:
                    raise RuntimeError("Deposit offer names an absent inventory slot")
                add(5, {"Deposit": {"target": target, "slot": slot}},
                    target=target, slot=slot, xy=self._xy(row),
                    item=self._item(inventory[slot]))
        for row in sorted(available.get("can_interact") or [],
                          key=lambda r: r["interaction_id"]):
            if row.get("available") is not True:
                continue
            target = self._id(row["interaction_id"])
            add(KIND_NAMES.index("Interact"),
                {"Interact": {"interaction_id": target}},
                target=target, xy=self._xy(row))
        for slot in sorted(available.get("can_store_raw") or []):
            slot = self._slot(slot)
            if slot not in inventory:
                raise RuntimeError("StoreRaw offer names an absent inventory slot")
            add(6, {"StoreRaw": {"slot": slot}}, slot=slot, xy=outpost_xy,
                item=self._item(inventory[slot]))
        for slot in sorted(available.get("can_take_raw") or []):
            slot = self._slot(slot)
            if slot not in cache:
                raise RuntimeError("TakeRaw offer names an absent cache slot")
            add(7, {"TakeRaw": {"cache_slot": slot}}, slot=slot, xy=outpost_xy,
                item=self._item(cache[slot]))
        for subsystem in SUBSYSTEMS:
            if subsystem in (available.get("can_maintain") or []):
                add(8, {"Maintenance": {"subsystem": subsystem}},
                    slot=SUBSYSTEMS.index(subsystem), xy=outpost_xy,
                    health=float(wire["base_status"][subsystem.lower()]["health"]))
        quarantined = any(
            row["agent_id"] == seat_id and row["until_tick"] is not None
            for row in wire.get("quarantined_until") or []
        )
        seen_owners = set()
        for marker in sorted(wire.get("team_markers") or [], key=lambda row: row["owner"]):
            owner = self._id(marker["owner"])
            if owner >= 2**32:
                raise ValueError(f"task owner is outside uint32: {owner}")
            if owner in seen_owners:
                raise RuntimeError(f"filtered board has duplicate task owner {owner}")
            seen_owners.add(owner)
            zone_index = self._mapper.zone_index.get(marker["zone_id"])
            if zone_index is None:
                raise RuntimeError(f"filtered task owner {owner} has an unknown zone")
            if quarantined:
                continue
            xy = tuple(float(value) for value in self._mapper.zones[zone_index]["xy"])
            if marker.get("claimed_by") is None:
                add(9, {"ClaimTeamTask": {
                    "owner": owner, "updated_tick": marker["updated_tick"],
                    "text": marker["text"],
                }}, target=owner, xy=xy,
                    task=(marker["updated_tick"], marker["text"]))
            elif marker["claimed_by"] == seat_id:
                add(10, {"ReleaseTeamTask": {
                    "owner": owner, "updated_tick": marker["updated_tick"],
                }}, target=owner, xy=xy,
                    task=(marker["updated_tick"], marker["text"]))
        for row in sorted(available.get("can_repair") or [],
                          key=lambda row: row["structure_id"]):
            target = self._u32(row["structure_id"], "repair target")
            structure_type = row["structure_type"]
            if structure_type not in STRUCTURE_TYPES:
                raise ValueError(f"unknown offered structure type: {structure_type!r}")
            add(11, {"Repair": {"target": target}}, target=target,
                xy=self._xy(row), health=float(row["health_fraction"]),
                structure=STRUCTURE_TYPES.index(structure_type) + 1)
        repel = available.get("can_repel") or {}
        if repel.get("in_leviathan_zone"):
            zone = self._u32(repel["leviathan_zone"], "repel zone")
            if zone not in self._mapper.zone_index:
                raise ValueError(f"repel zone is not on the public map: {zone}")
            xy = tuple(float(value) for value in
                       self._mapper.zones[self._mapper.zone_index[zone]]["xy"])
            add(12, {"Repel": {"zone": zone}}, target=zone, xy=xy,
                repel=(self._u32(repel["current_repel_points"], "repel points"),
                       self._u32(repel["repel_threshold"], "repel threshold"),
                       -1 if repel["ticks_remaining_in_window"] is None else
                       self._u32(repel["ticks_remaining_in_window"], "repel window")))
        quarantine = available.get("can_quarantine") or {}
        for target in sorted(quarantine.get("targets") or []):
            target = self._u32(target, "quarantine target")
            add(13, {"Quarantine": {"target": target}}, target=target,
                xy=outpost_xy,
                quarantine=(self._u32(quarantine["file_ticks"], "quarantine filing time"),
                            self._id(quarantine["duration_ticks"])))
        seen_build_types = set()
        buildable = [row for row in
                     (available.get("can_build") or {}).get("buildable") or []
                     if row.get("can_afford") is True
                     and row.get("unlocked", True) is True]
        for row in sorted(buildable, key=lambda row: row["structure_type"]):
            structure_type = row["structure_type"]
            if structure_type not in STRUCTURE_TYPES:
                raise ValueError(f"unknown offered structure type: {structure_type!r}")
            if structure_type in seen_build_types:
                raise RuntimeError(f"duplicate offered build type: {structure_type}")
            seen_build_types.add(structure_type)
            material_cost = self._u32(row["material_cost"], "build material cost")
            add(14, {"Build": {"structure_type": structure_type,
                               "position": {"x": own_xy[0], "y": own_xy[1]}}},
                xy=own_xy, item=(float(ITEM_TYPES.index("BuildingMaterial") + 1),
                                 float(material_cost), 0.0),
                structure=STRUCTURE_TYPES.index(structure_type) + 1)
        marker_offer = available.get("can_set_team_marker")
        if marker_offer is not None and not quarantined:
            max_bytes = self._u32(marker_offer["max_text_bytes"], "marker text limit")
            for code, note in enumerate(TASK_NOTE_TEMPLATES, start=1):
                if len(note.encode("utf-8")) <= max_bytes:
                    add(15, {"SetTeamMarker": {"text": note}}, target=seat_id,
                        xy=own_xy, task=(0, note), template=code)
        visible_routes = {
            self._u32(row["route_id"], "visible route")
            for row in wire.get("visible_routes") or []
        }
        seen_route_offers = set()
        for raw_route in sorted(available.get("can_publish_route") or []):
            route_id = self._u32(raw_route, "publish route")
            if route_id in seen_route_offers:
                raise RuntimeError(f"duplicate publish route offer {route_id}")
            seen_route_offers.add(route_id)
            if route_id not in visible_routes:
                raise RuntimeError(f"publish route offer {route_id} is not in this seat's view")
            if route_id not in self._mapper.route_endpoints:
                raise RuntimeError(f"publish route offer {route_id} is not on the public map")
            add(16, {"PublishRoute": {"route_id": route_id}},
                target=route_id, xy=own_xy)
        for row in sorted(available.get("can_give_raw") or [],
                          key=lambda row: row["agent_id"]):
            target = self._u32(row["agent_id"], "raw handoff target")
            if target == seat_id:
                raise RuntimeError("raw handoff offer targets the acting scientist")
            for slot in sorted(row["raw_inventory_slots"]):
                slot = self._slot(slot)
                if slot not in inventory or inventory[slot].get("item_type") not in ITEM_TYPES[:3]:
                    raise RuntimeError("GiveRaw offer names an absent raw inventory slot")
                add(17, {"GiveRaw": {"target": target, "slot": slot}},
                    target=target, slot=slot, xy=self._xy(row),
                    item=self._item(inventory[slot]))
        bandwidth = 0
        if self.message_actions:
            send = available.get("can_send_message") or {}
            bandwidth = self._u32(send.get("bandwidth_remaining", 0),
                                  "message bandwidth")
            recipients = [self._u32(value, "message recipient") for value in
                          send.get("agents_in_comm_range") or []]
            if len(recipients) != len(set(recipients)) or seat_id in recipients:
                raise RuntimeError("message recipients contain duplicates or sender")
            if quarantined:
                recipients = []
            for recipient in sorted(recipients):
                for code, note in enumerate(MESSAGE_NOTE_TEMPLATES, start=1):
                    if _note_bandwidth_cost(note) <= bandwidth:
                        add(MESSAGE_KIND_CODE, {"SendMessage": {
                            "message": {"sender": seat_id, "tick": tick,
                                        "payload": {"Note": {"text": note}}},
                            "target": {"Agent": recipient},
                        }}, target=recipient, xy=own_xy,
                            message_template=code)
            if recipients:
                for code, note in enumerate(MESSAGE_NOTE_TEMPLATES, start=1):
                    if _note_bandwidth_cost(note) <= bandwidth:
                        add(MESSAGE_KIND_CODE, {"SendMessage": {
                            "message": {"sender": seat_id, "tick": tick,
                                        "payload": {"Note": {"text": note}}},
                            "target": "Broadcast",
                        }}, xy=own_xy, message_template=code, message_broadcast=1)
        if len(entries) > CANDIDATE_CAPACITY:
            raise RuntimeError(
                f"filtered seat has {len(entries)} action candidates, exceeding "
                f"catalog capacity of {CANDIDATE_CAPACITY}"
            )
        commands = [None] * CANDIDATE_CAPACITY
        mask = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        kinds = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        ids = np.zeros(CANDIDATE_CAPACITY, dtype=np.uint64)
        slots = np.full(CANDIDATE_CAPACITY, -1, dtype=np.int32)
        recipes = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        process_open_slots = np.zeros(CANDIDATE_CAPACITY, dtype=np.int32)
        features = np.zeros((CANDIDATE_CAPACITY, len(FEATURE_NAMES)), dtype=np.float32)
        task_ticks = np.zeros(CANDIDATE_CAPACITY, dtype=np.uint64)
        task_text = np.zeros((CANDIDATE_CAPACITY, TASK_TEXT_BYTES), dtype=np.uint8)
        task_lengths = np.zeros(CANDIDATE_CAPACITY, dtype=np.uint8)
        structures = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        repel_states = np.zeros((CANDIDATE_CAPACITY, 3), dtype=np.int64)
        quarantine_times = np.zeros((CANDIDATE_CAPACITY, 2), dtype=np.uint64)
        template_codes = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        message_template_codes = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        message_broadcast = np.zeros(CANDIDATE_CAPACITY, dtype=np.int8)
        for index, (kind, command, target, slot, recipe, values, task,
                    structure, repel, quarantine, template, open_slots,
                    message_template, broadcast) in enumerate(entries):
            commands[index] = command if not done else None
            mask[index] = int(commands[index] is not None)
            kinds[index], ids[index], slots[index], recipes[index] = kind, target, slot, recipe
            process_open_slots[index] = open_slots
            features[index] = values
            structures[index] = structure
            template_codes[index] = template
            message_template_codes[index] = message_template
            message_broadcast[index] = broadcast
            if repel is not None:
                repel_states[index] = repel
            if quarantine is not None:
                quarantine_times[index] = [self._id(value) for value in quarantine]
            if task is not None:
                version, text = task
                encoded = text.encode("utf-8")
                if len(encoded) > TASK_TEXT_BYTES:
                    raise ValueError("filtered task text exceeds catalog capacity")
                task_ticks[index] = self._id(version)
                task_lengths[index] = len(encoded)
                task_text[index, :len(encoded)] = np.frombuffer(encoded, dtype=np.uint8)
        result = {**mapped, "candidate_mask": mask, "candidate_kinds": kinds,
                  "candidate_target_ids": ids, "candidate_slots": slots,
                  "candidate_recipe_codes": recipes,
                  "candidate_process_open_slots": process_open_slots,
                  "candidate_features": features,
                  "inventory_items": carried,
                  "shared_route_mask": shared_mask,
                  "shared_route_ids": shared_ids,
                  "shared_route_zone_ids": shared_zones,
                  "shared_route_owners": shared_owners,
                  "shared_route_traversable": shared_traversable,
                  "shared_route_terrain_codes": shared_terrain,
                  "shared_route_thaw_levels": shared_thaw,
                  "shared_route_timing": shared_timing,
                  "candidate_task_updated_ticks": task_ticks,
                  "candidate_task_text_bytes": task_text,
                  "candidate_task_text_lengths": task_lengths,
                  "candidate_task_template_codes": template_codes,
                  "candidate_structure_types": structures,
                  "candidate_repel_state": repel_states,
                  "candidate_quarantine_timing": quarantine_times}
        progress = np.zeros(RESEARCH_NODE_CAPACITY, dtype=np.int8)
        if self._research["node_index"] and not isinstance(
                wire.get("research_unlocked"), list):
            raise ValueError("research objective lacks current seat progress")
        unlocked = wire.get("research_unlocked") if self._research["node_index"] else []
        for node_id in unlocked:
            if node_id not in self._research["node_index"]:
                raise ValueError(f"unknown committed research node: {node_id!r}")
            progress[self._research["node_index"][node_id]] = 1
        result.update({key: value.copy() for key, value in
                       self._research["fields"].items()})
        result["research_unlocked"] = progress
        if self.message_actions:
            result["message_bandwidth_remaining"] = np.asarray(
                [bandwidth], dtype=np.uint32)
            result["candidate_message_template_codes"] = message_template_codes
            result["candidate_message_broadcast"] = message_broadcast
            inbox_mask = np.zeros(MESSAGE_INBOX_CAPACITY, dtype=np.int8)
            inbox_senders = np.zeros(MESSAGE_INBOX_CAPACITY, dtype=np.uint32)
            inbox_templates = np.zeros(MESSAGE_INBOX_CAPACITY, dtype=np.int8)
            inbox_delivery = np.zeros(MESSAGE_INBOX_CAPACITY, dtype=np.uint64)
            inbox_age = np.zeros(MESSAGE_INBOX_CAPACITY, dtype=np.uint64)
            count = 0
            for message in wire.get("messages") or []:
                payload = message.get("payload") or {}
                note = payload.get("Note") if isinstance(payload, dict) else None
                if not isinstance(note, dict) or note.get("text") not in MESSAGE_NOTE_TEMPLATES:
                    continue
                if count == MESSAGE_INBOX_CAPACITY:
                    raise RuntimeError("filtered message inbox exceeds catalog capacity")
                sent_tick = self._id(message["tick"])
                if sent_tick > tick:
                    raise ValueError("received message tick is after delivery")
                inbox_mask[count] = 1
                inbox_senders[count] = self._u32(message["sender"], "message sender")
                inbox_templates[count] = MESSAGE_NOTE_TEMPLATES.index(note["text"]) + 1
                inbox_delivery[count] = tick
                inbox_age[count] = tick - sent_tick
                count += 1
            result.update(message_inbox_mask=inbox_mask,
                          message_inbox_senders=inbox_senders,
                          message_inbox_template_codes=inbox_templates,
                          message_inbox_delivery_ticks=inbox_delivery,
                          message_inbox_age_ticks=inbox_age)
        if not self.observation_space.contains(result):
            raise RuntimeError("catalog seat observation left its declared space")
        return result, commands
