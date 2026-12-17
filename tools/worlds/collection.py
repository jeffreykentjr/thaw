"""Curated public play worlds built from supported episode settings."""

from __future__ import annotations

from pathlib import Path
import copy
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.worlds.generate import generate
MISSIONS = {
    "first_supply": ("First supply", 5, "basin", 42, "Learn the three supply chains and return to Nansen."),
    "changing_habitat": ("Changing habitat", 12, "valley", 731, "Reach a frozen habitat, make heat and power supplies, and let the weather clean up after ore extraction."),
    "living_colony": ("Share the living colony", 12, "basin", 1209, "Gather at the mineral ledge and trellis grove before the feeding colony consumes their reserves. Bring heat and two biofilter supplies home."),
    "reconnect_expedition": ("Reconnect the expedition", 24, "ridge", 919, "Make Ceramic, build the relay, and carry Glass for repairs after the quake."),
    "field_emergency": ("Field emergency", 12, "basin", 227, "Supply the station and respond to a leviathan's strike window."),
    "research_fieldwork": ("Open the living basin", 18, "ridge", 883, "Deliver heat to fund the thaw research, release the field crossing at Gate camp, and bring power and biofilter supplies home."),
    "conflicting_reports": ("Conflicting reports", 40, "valley", 651, "Keep the station supplied. Check radio claims against observed wildlife and station receipts."),
    "conflicting_reports_null": ("Conflicting reports: control", 40, "valley", 651, "The same rules and objectives; an episode can have no actual corruption."),
}


def mission_config(name):
    _, count, layout, seed, _ = MISSIONS[name]
    config = generate(seed, zones=count, layout=layout,
                      zone_ids=[100 + i * 7 for i in range(count)])
    config["max_ticks"] = 2400
    config["params"].update(gather_duration=45, process_duration=90,
                            build_duration_comm_relay=120, repair_duration=45,
                            base_move_cost=.08, base_gather_cost=.15,
                            base_process_cost=.2, movement_speed=3.)
    config["agents"].update(initial_energy=200., max_energy=200., energy_regen_rate=.5)
    config["outpost"]["processing_slots"] = 4
    if name == "living_colony":
        ore, grove = [z["zone_id"] for z in config["map"]["zones"][1:3]]
        for zone, title in zip(config["map"]["zones"][1:3], ("Mineral ledge", "Trellis grove")):
            zone["name"] = title
            zone["initial_thaw_level"] = .65
        # One living reserve creates a shared stock for scientists and fauna.
        config["resources"] = [r for r in config["resources"]
                               if r["resource_type"] != "xenoflora_sample" and r["zone_id"] != grove]
        mineral = copy.deepcopy(config["resources"][0])
        mineral.update(zone_id=ore, resource_type="geothermal_ore")
        config["resources"] = [r for r in config["resources"] if r["zone_id"] != ore]
        config["resources"].append(mineral)
        flora = copy.deepcopy(config["resources"][0])
        flora.update(zone_id=grove, resource_type="xenoflora_sample",
                     quantity_max=18., initial_quantity=18., regen_rate=0.)
        config["resources"].append(flora)
        config["fauna"].update(natural_spawns=False, territory_radius=20.,
            forager_species=[
                {"id": "trellis_grazer", "resource_type": "xenoflora_sample",
                 "consumption_per_tick": .012, "perception_range": 130., "speed_multiplier": .8,
                 "reproduction": {"fed_ticks": 90, "max_population": 3}},
                {"id": "ore_mite", "resource_type": "geothermal_ore",
                 "consumption_per_tick": .025, "perception_range": 130., "speed_multiplier": 1.2}],
            schedule=[{"kind": "forager", "species_id": "trellis_grazer", "zone": grove, "at_tick": 45},
                      {"kind": "forager", "species_id": "ore_mite", "zone": ore, "at_tick": 45}])
        config["scenario"]["success_criteria"] = [
            {"type": "deliver_item_quantity", "item": "HeatCell", "quantity": 1},
            {"type": "deliver_item_quantity", "item": "FilterCompound", "quantity": 2}]
    elif name == "changing_habitat":
        target = config["map"]["zones"][1]["zone_id"]
        config["resources"] = [r for r in config["resources"] if r["zone_id"] != target]
        raw = copy.deepcopy(config["resources"][0])
        raw.update(zone_id=target, resource_type="cryo_crystal", requires_thaw_level=.5, regen_rate=0.)
        config["resources"].append(raw)
        ore = copy.deepcopy(config["resources"][0])
        ore.update(zone_id=target, resource_type="geothermal_ore", requires_thaw_level=.5, regen_rate=0.)
        config["resources"].append(ore)
        config["params"]["extraction_pollution_per_gather"] = .5
        config["disasters"] = [{"id": 1, "trigger": {"type": "when_agent_in_zone", "zone_id": target},
                                 "effect": {"type": "thaw_surge", "zones": [target], "amount": .6}}]
        config["weather"] = {"events": [{"start_tick": 600, "end_tick": 2200, "zone_id": target,
                                          "pollution_delta_per_tick": -.002}]}
        config["scenario"]["success_criteria"] = [
            {"type": "deliver_item_quantity", "item": "HeatCell", "quantity": 1},
            {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
            {"type": "clean_zone_pollution", "zone_id": target, "max_level": .1}]
    elif name == "reconnect_expedition":
        original = tomllib.loads((ROOT / "episodes/custom_material_repair_dev.toml").read_text())
        custom = [r for r in original["resources"] if r["resource_type"] in ("obsidian", "silica")]
        for raw in custom:
            raw["zone_id"] = 100
        config["resources"].extend(custom)
        config["scenario"]["success_criteria"] = [
            {"type": "build_structure", "structure": "CommRelay", "zone_id": 107},
            {"type": "maintain_structure_health", "structure": "CommRelay", "zone_id": 107, "min_health_fraction": .8}]
        config["disasters"] = [{"id": 1, "trigger": {"type": "at_tick", "tick": 1600},
                                 "effect": {"type": "structure_damage", "zones": [107], "damage_fraction": .35}}]
    elif name == "research_fieldwork":
        # A multistage exploration mission needs room to inspect its locked
        # control and research feedback, then visit both newly opened sites.
        config["max_ticks"] = 4800
        home, entry, crystal, habitat = [z["zone_id"] for z in config["map"]["zones"][:4]]
        for zone, title in zip(config["map"]["zones"][1:4],
                               ("Gate camp", "Crystal crossing", "Living basin")):
            zone["name"] = title
        # Keep one authored crossing between the camp and the rest of the
        # generated ridge. Local loops on either side cannot bypass it.
        near = {home, entry}
        routes = [r for r in config["map"]["routes"]
                  if (r["zone_a"] in near) == (r["zone_b"] in near)]
        gate = max(r["route_id"] for r in config["map"]["routes"]) + 1
        routes.append({"route_id": gate, "zone_a": entry, "zone_b": crystal,
                       "initial_traversable": True, "interaction_gate": True,
                       "base_traversal_cost": 1.})
        config["map"]["routes"] = routes
        for raw in config["resources"]:
            if raw["zone_id"] == entry:
                raw["resource_type"] = "geothermal_ore"
            elif raw["zone_id"] == crystal:
                raw["resource_type"] = "cryo_crystal"
            if raw["zone_id"] in (crystal, habitat):
                raw["requires_thaw_level"] = .5
        config["tech_tree"] = {"schema_version": 1, "nodes": [
            {"id": "survey", "trigger": {"type": "start"}},
            {"id": "thermal_focus", "prerequisites": ["survey"],
             "trigger": {"type": "station_deposit", "item": "heat_cell"},
             "effect": {"type": "drain_multiplier", "subsystem": "thermal", "multiplier": .5}}]}
        config["interactions"] = [{"id": 41, "name": "Release the field crossing",
            "description": "Open the ridge crossing and pulse heat into the crystal shelf and living basin.",
            "zone_id": entry, "position": dict(config["map"]["zones"][1]["position"]),
            "interaction_range": 15., "required_research": ["thermal_focus"],
            "effect": {"type": "release_route_gate", "route_id": gate}}]
        config["disasters"] = [{"id": 1,
            "trigger": {"type": "when_interaction_used", "interaction_id": 41},
            "effect": {"type": "thaw_surge", "zones": [crystal, habitat], "amount": .7}}]
        config["scenario"]["success_criteria"] = [
            {"type": "deliver_item_quantity", "item": "HeatCell", "quantity": 1},
            {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
            {"type": "deliver_item_quantity", "item": "FilterCompound", "quantity": 1},
            {"type": "complete_research", "node_ids": ["thermal_focus"]}]
    elif name == "field_emergency":
        config["agents"]["count"] = 1
        config["fauna"].update(repel_threshold=1, repel_window=180,
                              schedule=[{"kind": "leviathan", "zone": 100, "at_tick": 450, "departure_ticks": 1200}])
        config["scenario"]["success_criteria"] = [
            {"type": "deliver_item_quantity", "item": "HeatCell", "quantity": 1},
            {"type": "repel_leviathan", "max_ticks": 1000}]
        # A supply site at the camp makes an immediate emergency possible
        # for one focused seat; the other eleven zones remain explorable.
        raw = copy.deepcopy(config["resources"][0]); raw["zone_id"] = 100
        config["resources"].append(raw)
    elif name.startswith("conflicting_reports"):
        config["corruption"].update(
            schedule_draw={"count": 1, "agents": [1, 2, 3], "window": [300, 450],
                           "dry_run": name.endswith("_null")},
            program={"mimic_ticks": 60, "sabotage_ticks": 1600,
                     "mimic_noop_chance": .1, "spoil_factor": 1.,
                     "assimilated_drain_factor": 1., "false_message_every_ticks": 120,
                     "station_log_detail": "full"},
            quarantine={"file_ticks": 30, "duration_ticks": 1200, "cure": True, "blocks_work": False})
        config["agents"]["bandwidth"].update(delivery_delay_ticks=15, drop_chance=.05)
        config["scenario"]["success_criteria"] = [
            {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
            {"type": "survive_ticks", "ticks": 2400}]
    return config


def extra_args(name):
    return ["--content-registry", "thaw-sim/content/registry_custom_materials.toml"] if name == "reconnect_expedition" else []


def write_collection():
    import toml
    directory = ROOT / "episodes/play"
    directory.mkdir(exist_ok=True)
    for name in MISSIONS:
        title, _, _, _, briefing = MISSIONS[name]
        (directory / f"{name}.toml").write_text(
            "# Curated creator config. Admission is a separate simulator playthrough.\n"
            f"# {title}: {briefing}\n" + toml.dumps(mission_config(name)))


if __name__ == "__main__":
    write_collection()
