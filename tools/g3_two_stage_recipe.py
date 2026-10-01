#!/usr/bin/env python3
"""Replay a small generated research-then-supply task in the live simulator."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat  # noqa: E402

FUEL_RECIPE = "geothermal_ore_to_fuel_rod"
STAGES = ("first_gather", "first_process", "research_deposit",
          "second_gather", "fuel_process", "power_deposit")


class TaskError(ValueError):
    """Invalid public task or submitted action schedule."""


def first_delivery(seed: int) -> tuple[str, str, str]:
    if type(seed) is not int or not 0 <= seed <= 2**63 - 1:
        raise TaskError("seed must be a nonnegative TOML i64")
    return (("GeothermalOre", "HeatCell", "thermal") if seed % 2 == 0
            else ("XenofloraSample", "FilterCompound", "biofilter"))


def build_episode(seed: int) -> dict:
    _, good, _ = first_delivery(seed)
    episode = toml.load(ROOT / "episodes/level0_1x.toml")
    zone = next(zone for zone in episode["map"]["zones"] if zone["zone_id"] == 1)
    episode["seed"] = seed
    episode["max_ticks"] = 20
    episode["agents"]["spawn_zone"] = 1
    episode["outpost"]["zone_id"] = 1
    episode["outpost"]["position"] = zone["position"]
    episode["params"]["gather_duration"] = 2
    episode["params"]["process_duration"] = 2
    episode["params"]["geothermal_fuel_recipe"] = True
    episode["tech_tree"] = {"schema_version": 1, "nodes": [
        {"id": "survey", "trigger": {"type": "start"}},
        {"id": "fuel_recipe", "prerequisites": ["survey"],
         "trigger": {"type": "station_deposit", "item":
                     {"HeatCell": "heat_cell", "FilterCompound": "filter_compound"}[good]},
         "effect": {"type": "unlock_recipe", "recipe_id": FUEL_RECIPE}},
    ]}
    return episode


def _stack(obs: dict, item: str) -> dict | None:
    return next((slot for slot in obs["self_state"]["inventory"]
                 if slot["item_type"] == item and slot["quantity"] > 0), None)


def _quantity(obs: dict, item: str) -> int:
    stack = _stack(obs, item)
    return stack["quantity"] if stack else 0


def _success(obs: dict, kind: str) -> bool:
    outcome = obs.get("last_action_outcome") or {}
    return (outcome.get("result") == "success"
            and outcome.get("outcome_tick") == obs["tick"]
            and (outcome.get("action_executed") or {}).get("action_type") == kind)


def _score(before: dict, after: dict, milestones: dict, seed: int) -> None:
    stage = next((name for name in STAGES if milestones[name] is None), None)
    if stage is None:
        return
    raw, good, subsystem = first_delivery(seed)
    tick = after["tick"]
    if stage == "first_gather" and _success(after, "gather"):
        valid = _quantity(before, raw) == 0 and _quantity(after, raw) > 0
    elif stage == "first_process" and _success(after, "process"):
        valid = (_quantity(before, raw) > _quantity(after, raw)
                 and _quantity(before, good) == 0 and _quantity(after, good) > 0)
    elif stage == "research_deposit" and _success(after, "deposit"):
        valid = (_quantity(before, good) > _quantity(after, good)
                 and after["base_status"][subsystem]["buffer"]
                 > before["base_status"][subsystem]["buffer"]
                 and any(event["event_type"] == "tech_committed"
                         and event["data"].get("node") == "fuel_recipe"
                         for event in after["events"]))
    elif stage == "second_gather" and _success(after, "gather"):
        valid = (_quantity(before, "GeothermalOre") == 0
                 and _quantity(after, "GeothermalOre") > 0)
    elif stage == "fuel_process" and _success(after, "process"):
        valid = (_quantity(before, "GeothermalOre")
                 > _quantity(after, "GeothermalOre")
                 and _quantity(before, "FuelRod") == 0
                 and _quantity(after, "FuelRod") > 0)
    elif stage == "power_deposit" and _success(after, "deposit"):
        valid = (_quantity(before, "FuelRod") > _quantity(after, "FuelRod")
                 and after["base_status"]["power"]["buffer"]
                 > before["base_status"]["power"]["buffer"])
    else:
        valid = False
    if valid:
        milestones[stage] = tick


def _validate(actions: list[dict]) -> None:
    if not isinstance(actions, list) or len(actions) > 32:
        raise TaskError("actions must be a list of at most 32 rows")
    previous = 0
    for row in actions:
        if not isinstance(row, dict) or set(row) != {"tick", "seat", "action"}:
            raise TaskError("each action needs tick, seat, and action")
        tick = row["tick"]
        if (type(tick) is not int or not previous < tick < 20
                or type(row["seat"]) is not int or row["seat"] != 0):
            raise TaskError("actions need increasing ticks for scientist 0")
        action = row["action"]
        if action != "Noop" and (not isinstance(action, dict) or len(action) != 1):
            raise TaskError("action must be Noop or one wire action")
        json.dumps(action, allow_nan=False)
        previous = tick


def verify(seed: int, actions: list[dict], binary: Path) -> dict:
    first_delivery(seed)
    _validate(actions)
    binary = binary.resolve()
    if not binary.is_file():
        raise TaskError("simulator binary is missing")
    milestones = dict.fromkeys(STAGES)
    old_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    try:
        with tempfile.TemporaryDirectory(prefix="thaw-two-stage-") as directory:
            path = Path(directory) / "episode.toml"
            path.write_text(toml.dumps(build_episode(seed)))
            with ThawMultiSeat() as env:
                state = env.reset(str(path), seed=seed)
                if env.agent_ids != (0, 1):
                    raise TaskError("task requires two scientist seats")
                cursor = 0
                while state.tick < 20 and not state.terminated:
                    commands = {}
                    if cursor < len(actions) and actions[cursor]["tick"] == state.tick:
                        commands[0] = actions[cursor]["action"]
                        cursor += 1
                    before = state.observations[0]
                    state = env.step(commands)
                    _score(before, state.observations[0], milestones, seed)
                return {"status": "accepted" if all(milestones.values()) else "rejected",
                        "milestones": milestones, "stop_tick": state.tick}
    finally:
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def reference_actions(seed: int) -> list[dict]:
    raw, _, _ = first_delivery(seed)
    first_node = 7 if raw == "GeothermalOre" else 8
    return [
        {"tick": 1, "seat": 0, "action": {"Gather": {"resource_node": first_node}}},
        {"tick": 4, "seat": 0, "action": {"Process": {"input_slot": 0, "station": 0}}},
        {"tick": 7, "seat": 0, "action": {"Deposit": {"target": 0, "slot": 1}}},
        {"tick": 8, "seat": 0, "action": {"Gather": {"resource_node": 7}}},
        {"tick": 11, "seat": 0, "action": {"Process": {
            "input_slot": 0, "station": 0, "recipe_id": FUEL_RECIPE}}},
        {"tick": 14, "seat": 0, "action": {"Deposit": {"target": 0, "slot": 1}}},
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--actions", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.actions:
            result = verify(args.seed, json.loads(args.actions.read_text()), args.sim_binary)
            ok = result["status"] == "accepted"
        else:
            reference = verify(args.seed, reference_actions(args.seed), args.sim_binary)
            passive = verify(args.seed, [], args.sim_binary)
            result = {"reference": reference, "passive_control": passive}
            ok = reference["status"] == "accepted" and passive["status"] == "rejected"
    except (TaskError, OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"two-stage task failed: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
