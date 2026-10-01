#!/usr/bin/env python3
"""Play a generated supply delivery through its scheduled hazard and terminal tick."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat  # noqa: E402
from tools import check_g2_supply, g3_verify_supply  # noqa: E402
from tools.baselines import heuristic_agent as heuristic  # noqa: E402

FULL_HORIZON = 18000
DELIVERY_DEADLINE = g3_verify_supply.load_spec()["deadline_tick"]
MAINTENANCE_POLL_TICKS = 20


def maintenance_action(obs: dict, seat: int, outpost_zone: int,
                       zones: dict[int, dict]) -> str | dict | None:
    """Use the existing seat-local survival policy after the supply trip."""
    critical = heuristic.select_critical_lane(obs["base_status"], seat)
    raw = heuristic.SUBSYSTEM_TO_RAW[critical]
    inventory = heuristic.inv_items(obs)
    offered = obs["available_actions"].get("can_gather") or []
    own = obs["self_state"]
    energy_fraction = own["energy"] / own["max_energy"] if own["max_energy"] > 0 else 0
    if (not inventory and energy_fraction >= heuristic.LOW_ENERGY_FRACTION
            and offered
            and not any(item["resource_type"] == raw for item in offered)):
        position = own["position"]
        visible = [item for item in obs["visible_resources"]
                   if item["resource_type"] == raw and item.get("accessible")
                   and item.get("estimated_quantity", 0) > 0]
        if visible:
            target = min(visible, key=lambda item: heuristic.dist(
                position["x"], position["y"], item["position"]["x"],
                item["position"]["y"]))
            zone = target.get("zone_id")
            if zone in zones and zone != own["location"].get("zone_id"):
                return {"Move": {"target": zones[zone]}}
    name, params = heuristic.pick_action(obs, seat, outpost_zone, zones)
    if name == "move_to":
        return {"Move": {"target": zones[params.target_zone]}}
    if name == "gather":
        return {"Gather": {"resource_node": params.resource_node}}
    if name == "process":
        return {"Process": {"input_slot": params.input_slot,
                            "station": params.station}}
    if name == "deposit":
        return {"Deposit": {"target": params.target, "slot": params.slot}}
    if name == "repel":
        return {"Repel": {"zone": params.zone}}
    if name == "quarantine":
        return {"Quarantine": {"target": params.target}}
    if name == "noop":
        return "Noop"
    if name == "observe":
        return None
    raise ValueError(f"unsupported maintenance action: {name}")


def run_one(binary: Path, named_seed: str, out_dir: Path, *, passive: bool = False,
            max_ticks: int | None = None) -> dict:
    """Score delivery from seat zero's resolved outcomes and survival at termination."""
    if not binary.is_file():
        raise ValueError("simulator binary is missing")
    config, _ = g3_verify_supply.build_task(named_seed)
    config["max_ticks"] = FULL_HORIZON if max_ticks is None else max_ticks
    if type(config["max_ticks"]) is not int or config["max_ticks"] <= DELIVERY_DEADLINE:
        raise ValueError("full episode must extend past the delivery deadline")
    if config["max_ticks"] <= config["disasters"][0]["trigger"]["tick"]:
        raise ValueError("episode must continue past the generated hazard")
    out_dir.mkdir(parents=True, exist_ok=True)
    episode = out_dir / "episode.toml"
    episode.write_text(toml.dumps(config))
    old_binary = os.environ.get("THAW_SIM_BINARY")
    old_policy = (heuristic._LANE_ASSIGNMENT_ENABLED, heuristic._AGENT_COUNT,
                  heuristic._PRIORITY, heuristic._DRAIN_RATES)
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        with ThawMultiSeat() as env:
            state = env.reset(str(episode.resolve()), seed=config["seed"])
            zones = {zone["zone_id"]: zone["position"] for zone in env.episode_layout["zones"]}
            outpost_zone = env.outpost_location["zone_id"]
            heuristic._LANE_ASSIGNMENT_ENABLED = True
            heuristic._AGENT_COUNT = config["agents"]["count"]
            heuristic._PRIORITY = "runway"
            heuristic._DRAIN_RATES = heuristic.validate_drain_rates({
                lane: config["outpost"][lane]["drain_rate"] for lane in heuristic.LANES})
            supply = check_g2_supply.SupplyReference(
                env.episode_layout, env.outpost_location,
                desired_good="HeatCell", gather_at_spawn=True)
            progress = {"gather_tick": None, "process_tick": None,
                        "deposit_tick": None, "buffer_before": None,
                        "buffer_after": None}
            actions = []
            next_maintenance_tick = {seat: 0 for seat in state.observations}
            while not state.terminated and state.tick < config["max_ticks"]:
                commands = {}
                if not passive:
                    for seat, obs in state.observations.items():
                        if (seat == 0 and state.tick < DELIVERY_DEADLINE
                                and supply.phase != "done"):
                            command = supply.observe(obs)
                        elif state.tick < next_maintenance_tick[seat]:
                            command = None
                        else:
                            command = maintenance_action(obs, seat, outpost_zone, zones)
                            next_maintenance_tick[seat] = state.tick + MAINTENANCE_POLL_TICKS
                        if command is not None:
                            commands[seat] = command
                            actions.append({"tick": state.tick, "seat": seat,
                                            "action": command})
                before = state.observations[0]
                state = env.step(commands)
                g3_verify_supply.score_transition(
                    before, state.observations[0], g3_verify_supply.load_spec(), progress)
            result = {
                "named_seed": named_seed, "passive": passive,
                "hazard_tick": config["disasters"][0]["trigger"]["tick"],
                "stop_tick": state.tick,
                "terminal_outcome": state.result["outcome"] if state.result else None,
                "final_base_status": state.observations[0]["base_status"],
                "delivered_by_deadline": progress["deposit_tick"] is not None
                and progress["deposit_tick"] <= DELIVERY_DEADLINE,
                **progress,
                "commands": len(actions),
            }
            if not passive:
                (out_dir / "actions.json").write_text(json.dumps(actions) + "\n")
            (out_dir / "result.json").write_text(json.dumps(result, indent=2) + "\n")
            return result
    finally:
        (heuristic._LANE_ASSIGNMENT_ENABLED, heuristic._AGENT_COUNT,
         heuristic._PRIORITY, heuristic._DRAIN_RATES) = old_policy
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default="sample-04")
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    reference = run_one(args.sim_binary, args.seed, args.out_dir / "reference")
    passive = run_one(args.sim_binary, args.seed, args.out_dir / "passive", passive=True)
    print(json.dumps({"reference": reference, "passive": passive}, indent=2))
    return 0 if (reference["delivered_by_deadline"]
                 and reference["terminal_outcome"] == "win"
                 and passive["terminal_outcome"] != "win") else 1


if __name__ == "__main__":
    raise SystemExit(main())
