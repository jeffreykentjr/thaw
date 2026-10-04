"""A conservative winning witness that decides from granted observations.

Every emitted command is resolved by the same offered-action validator as
local human play. This verifies feasibility; it does not measure human skill.
"""

from __future__ import annotations

SOURCES = {"HeatCell": "GeothermalOre", "FuelRod": "CryoCrystal", "FilterCompound": "XenofloraSample",
           "ceramic": "obsidian", "glass": "silica"}


def slot_for(obs, item):
    return next((r["slot_index"] for r in obs["self_state"]["inventory"]
                 if r["item_type"] and r["item_type"].casefold() == item.casefold() and r["quantity"] > 0), None)


def make_good(obs, info, item, *, target_zone=None):
    aa = obs["available_actions"]
    raw = SOURCES[item]
    slot = slot_for(obs, raw)
    if slot is not None:
        for station in aa["can_process"]:
            recipe = next((r for r in station.get("recipes", [])
                           if r["input_slot"] == slot and r["output_item"].casefold() == item.casefold()), None)
            if not station.get("recipes") and slot in station["processable_inventory_slots"] and item in ("HeatCell", "FuelRod", "FilterCompound"):
                return "process", {"input_slot": slot, "station": station["station_id"]}
            if recipe:
                return "process", {"input_slot": slot, "station": station["station_id"], "recipe_id": recipe["recipe_id"]}
        return "move_to", {"target_zone": info["outpost"]["zone_id"]}
    candidates = [r for r in obs.get("visible_resources", [])
                  if r["resource_type"].casefold() == raw.casefold()
                  and (target_zone is None or r["zone_id"] == target_zone)]
    offered = {r["node_id"] for r in aa["can_gather"]}
    for node in candidates:
        if node["node_id"] in offered:
            return "gather", {"resource_node": node["node_id"]}
    own = obs["self_state"]["position"]
    if candidates:
        node = min(candidates, key=lambda n: (n["position"]["x"] - own["x"]) ** 2 + (n["position"]["y"] - own["y"]) ** 2)
        return "move_to", {"target_zone": node["zone_id"]}
    if target_zone is not None:
        return "move_to", {"target_zone": target_zone}
    return None


def decide(name, frame, info):
    obs = frame["observations"][0]
    if (obs.get("last_action_outcome") or {}).get("result") in ("started", "pending"):
        return None
    aa = obs["available_actions"]
    own = obs["self_state"]
    power_done = any(g["item"] == "FuelRod" and g["delivered"] >= g["required"]
                     for g in obs.get("scenario_item_progress", []))
    if name == "research_fieldwork" and not power_done and "thermal_focus" in obs.get("research_unlocked", []):
        entry = next(z["zone_id"] for z in info["zones"] if z["name"] == "Gate camp")
        crystal = next(z["zone_id"] for z in info["zones"] if z["name"] == "Crystal crossing")
        crossing = next((r for r in obs.get("visible_routes", [])
                         if {r["zone_a"], r["zone_b"]} == {entry, crystal}), None)
        if not crossing or not crossing["traversable"]:
            control = next((r for r in aa.get("can_interact", []) if r["available"]), None)
            if control:
                return "interact", {"interaction_id": control["interaction_id"]}
            return "move_to", {"target_zone": entry}
    if name == "field_emergency" and (aa.get("can_repel") or {}).get("in_leviathan_zone"):
        return "repel", {"zone": aa["can_repel"]["leviathan_zone"]}
    if name == "reconnect_expedition":
        progress = obs["scenario_structure_progress"][0]
        if progress["built"]:
            if aa["can_repair"]:
                return "repair", {"target": aa["can_repair"][0]["structure_id"]}
            return None
        for item in ("ceramic", "glass"):
            if slot_for(obs, item) is None:
                return make_good(obs, info, item)
        if own["current_zone"] != progress["zone_id"]:
            return "move_to", {"target_zone": progress["zone_id"]}
        build = next((r for r in (aa.get("can_build") or {}).get("buildable", [])
                      if r["structure_type"] == "CommRelay" and r["can_afford"]), None)
        if build:
            return "build", {"structure_type": "CommRelay", **own["position"]}
        return None
    for goal in obs.get("scenario_item_progress", []):
        if goal["delivered"] >= goal["required"]:
            continue
        item = goal["item"]
        slot = slot_for(obs, item)
        if slot is not None:
            for target in aa["can_deposit"]:
                if slot in target["depositable_inventory_slots"] and item in target["accepts"]:
                    return "deposit", {"target": target["target_id"], "slot": slot}
            return "move_to", {"target_zone": info["outpost"]["zone_id"]}
        habitat = next(g["zone_id"] for g in info["scenario_criteria"] if g["type"] == "clean_zone_pollution") if name == "changing_habitat" else None
        if name == "research_fieldwork" and item == "FilterCompound":
            habitat = next(z["zone_id"] for z in info["zones"] if z["name"] == "Living basin")
        return make_good(obs, info, item, target_zone=habitat)
    return None
