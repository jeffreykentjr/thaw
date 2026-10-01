#!/usr/bin/env python3
"""Play or verify a short two-scientist supply route in the live simulator."""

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
from tools.e1_shared_cache_handoff import (  # noqa: E402
    STEPS, HandoffError, action_kind, score_tick,
)

SEED = 42
SPEED = 60.0
WORK_TICKS = 6
# A roughly 134-unit route takes 3 ticks each way at 60 units/tick. The two
# specialist jobs take 3 ticks each; the transfer and dispatch need several
# more ticks. Twenty ticks leaves a small margin for the reference policy.
DEADLINE = 20
ALLOWED = {0: {"Move", "Gather", "StoreRaw"},
           1: {"TakeRaw", "Process", "Deposit"}}


def build_episode(specialists: bool) -> dict:
    config = toml.load(ROOT / "episodes/level0_1x.toml")
    config["seed"] = SEED
    config["max_ticks"] = DEADLINE
    config["outpost"]["raw_cache_slots"] = 1
    config["params"]["movement_speed"] = SPEED
    config["params"]["gather_duration"] = WORK_TICKS
    config["params"]["process_duration"] = WORK_TICKS
    if specialists:
        config["agents"]["gather_speed_multipliers"] = [2.0, 1.0]
        config["agents"]["process_speed_multipliers"] = [1.0, 2.0]
    return config


def validate_actions(actions: list[dict]) -> None:
    if not isinstance(actions, list) or len(actions) > 2 * DEADLINE:
        raise HandoffError("actions must be a list with at most two rows per tick")
    previous = (-1, -1)
    used = set()
    for row in actions:
        if not isinstance(row, dict) or set(row) != {"tick", "seat", "action"}:
            raise HandoffError("each action needs tick, seat, and action")
        tick, seat = row["tick"], row["seat"]
        if (type(tick) is not int or not 1 <= tick < DEADLINE
                or type(seat) is not int or seat not in ALLOWED
                or (tick, seat) <= previous):
            raise HandoffError("actions need ordered, unique tick and seat")
        kind = action_kind(row["action"])
        if kind != "Noop":
            if kind not in ALLOWED[seat]:
                raise HandoffError(f"seat {seat} cannot submit {kind} in this task")
            if kind != "Move" and kind in used:
                raise HandoffError(f"{kind} may be submitted only once")
            used.add(kind)
        try:
            json.dumps(row["action"], allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise HandoffError("action must be finite JSON") from exc
        previous = tick, seat


def _offer_action(observation: dict, stage: str) -> dict | None:
    offers = observation["available_actions"]
    inventory = observation["self_state"]["inventory"]
    if stage == "gather":
        if observation["self_state"]["current_zone"] != 1:
            return None
        target = next((row for row in offers["can_gather"]
                       if row["resource_type"] == "GeothermalOre"), None)
        return {"Gather": {"resource_node": target["node_id"]}} if target else None
    if stage == "store_raw":
        if observation["self_state"]["current_zone"] != 0:
            return None
        slot = next((slot for slot in offers["can_store_raw"]
                     if inventory[slot]["item_type"] == "GeothermalOre"), None)
        return {"StoreRaw": {"slot": slot}} if slot is not None else None
    if stage == "take_raw":
        slots = offers["can_take_raw"]
        return {"TakeRaw": {"cache_slot": slots[0]}} if slots else None
    if stage == "process":
        raw = next((slot for slot in inventory
                    if slot["item_type"] == "GeothermalOre"), None)
        station = next((row for row in offers["can_process"] if raw is not None
                        and raw["slot_index"] in row["processable_inventory_slots"]), None)
        return ({"Process": {"input_slot": raw["slot_index"],
                             "station": station["station_id"]}}
                if station else None)
    if stage == "deposit":
        good = next((slot for slot in inventory if slot["item_type"] == "HeatCell"), None)
        target = next((row for row in offers["can_deposit"] if good is not None
                       and good["slot_index"] in row["depositable_inventory_slots"]
                       and row["target_type"] == "outpost"), None)
        return ({"Deposit": {"target": target["target_id"], "slot": good["slot_index"]}}
                if target else None)
    return None


def _choose(observations: dict[int, dict], milestones: dict, sent: set[str],
            outpost: dict) -> dict[int, dict]:
    stage = next((step for step in STEPS if milestones[step] is None), None)
    if stage is None:
        return {}
    seat = 0 if stage in ("gather", "store_raw") else 1
    own = observations[seat]
    if stage == "gather" and "outbound" not in sent:
        node = next((node for node in own["visible_resources"]
                     if node["resource_type"] == "GeothermalOre"
                     and node["zone_id"] == 1), None)
        if node:
            sent.add("outbound")
            return {seat: {"Move": {"target": node["position"]}}}
    if stage == "store_raw" and "return" not in sent:
        sent.add("return")
        return {seat: {"Move": {"target": outpost["position"]}}}
    if stage not in sent:
        action = _offer_action(own, stage)
        if action is not None:
            sent.add(stage)
            return {seat: action}
    return {}


def run(binary: Path, *, specialists: bool, actions: list[dict] | None = None,
        passive: bool = False, capture_observations: bool = False) -> dict:
    """Run the reference policy, a submitted schedule, or an idle control."""
    binary = binary.resolve()
    if not binary.is_file():
        raise HandoffError("simulator binary is missing")
    if actions is not None:
        validate_actions(actions)
    previous_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    try:
        with tempfile.TemporaryDirectory(prefix="thaw-role-supply-") as directory:
            episode = Path(directory) / "episode.toml"
            episode.write_text(toml.dumps(build_episode(specialists)))
            with ThawMultiSeat() as env:
                state = env.reset(str(episode), seed=SEED)
                if env.agent_ids != (0, 1) or env.outpost_location is None:
                    raise HandoffError("task requires two seats and a public outpost")
                milestones = {step: None for step in STEPS}
                raw_stack = None
                sent: set[str] = set()
                trace: list[dict] = []
                observations = [state.observations] if capture_observations else None
                cursor = 0
                while state.tick < DEADLINE and not state.terminated:
                    if actions is not None:
                        commands = {}
                        while cursor < len(actions) and actions[cursor]["tick"] == state.tick:
                            row = actions[cursor]
                            commands[row["seat"]] = row["action"]
                            cursor += 1
                    elif passive:
                        commands = {seat: "Noop" for seat in (0, 1)} if state.tick == 1 else {}
                    else:
                        commands = _choose(state.observations, milestones, sent,
                                           env.outpost_location)
                    trace.extend({"tick": state.tick, "seat": seat, "action": action}
                                 for seat, action in sorted(commands.items()))
                    before = state.observations
                    state = env.step(commands)
                    raw_stack = score_tick(before, state.observations, milestones, raw_stack)
                    if observations is not None:
                        observations.append(state.observations)
                result = {"status": "accepted" if all(milestones.values()) else "rejected",
                          "milestones": milestones, "stop_tick": state.tick,
                          "terminal_outcome": state.result["outcome"] if state.result else None,
                          "actions": trace}
                if observations is not None:
                    result["observations"] = observations
                return result
    finally:
        if previous_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = previous_binary


def sample(binary: Path) -> dict:
    return {
        "specialists": run(binary, specialists=True),
        "ordinary_roles": run(binary, specialists=False),
        "passive_control": run(binary, specialists=True, passive=True),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--actions", type=Path, help="JSON list of tick/seat/wire-action rows")
    parser.add_argument("--ordinary-roles", action="store_true",
                        help="use base Gather and Process durations with --actions")
    args = parser.parse_args(argv)
    try:
        result = (run(args.sim_binary, specialists=not args.ordinary_roles,
                      actions=json.loads(args.actions.read_text()))
                  if args.actions else sample(args.sim_binary))
    except (HandoffError, OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"role supply challenge failed: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    if args.actions:
        return 0 if result["status"] == "accepted" else 1
    return 0 if (result["specialists"]["status"] == "accepted"
                 and result["passive_control"]["status"] == "rejected") else 1


if __name__ == "__main__":
    raise SystemExit(main())
