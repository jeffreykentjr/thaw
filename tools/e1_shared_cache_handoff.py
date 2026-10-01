#!/usr/bin/env python3
"""Verify a short public two-scientist cache handoff in the live simulator."""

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

FIXTURE = ROOT / "tools/fixtures/shared_cache_handoff_public.json"
ROLES = {0: {"Gather", "StoreRaw"}, 1: {"TakeRaw", "Process", "Deposit"}}
STEPS = ("gather", "store_raw", "take_raw", "process", "deposit")


class HandoffError(ValueError):
    """The action schedule cannot be replayed as this public task."""


def load_fixture() -> dict:
    return json.loads(FIXTURE.read_text())


def build_episode(fixture: dict) -> dict:
    config = toml.load(ROOT / fixture["base_episode"])
    zone = next(zone for zone in config["map"]["zones"]
                if zone["zone_id"] == fixture["outpost_zone"])
    config["seed"] = fixture["seed"]
    config["max_ticks"] = fixture["deadline_tick"]
    config["outpost"]["zone_id"] = fixture["outpost_zone"]
    config["outpost"]["position"] = zone["position"]
    config["outpost"]["raw_cache_slots"] = fixture["raw_cache_slots"]
    config["agents"]["spawn_zone"] = fixture["outpost_zone"]
    config["params"]["gather_duration"] = fixture["gather_duration"]
    config["params"]["process_duration"] = fixture["process_duration"]
    return config


def action_kind(action: str | dict) -> str:
    if action == "Noop":
        return "Noop"
    if not isinstance(action, dict) or len(action) != 1:
        raise HandoffError("action must be Noop or one wire action")
    return next(iter(action))


def validate_actions(actions: list[dict], deadline: int) -> None:
    if not isinstance(actions, list) or len(actions) > 32:
        raise HandoffError("action schedule must contain at most 32 rows")
    previous = (-1, -1)
    seen = set()
    for row in actions:
        if not isinstance(row, dict) or set(row) != {"tick", "seat", "action"}:
            raise HandoffError("action row needs tick, seat, and action")
        tick, seat = row["tick"], row["seat"]
        if (type(tick) is not int or not 1 <= tick < deadline
                or type(seat) is not int or seat not in ROLES
                or (tick, seat) <= previous):
            raise HandoffError("actions need ordered unique tick and seat")
        kind = action_kind(row["action"])
        if kind != "Noop":
            if kind not in ROLES[seat]:
                raise HandoffError("only seat 0 may gather/store and seat 1 may take/process/deposit")
            if kind in seen:
                raise HandoffError("each task action may be submitted once")
            seen.add(kind)
        try:
            json.dumps(row["action"], allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise HandoffError("action must be finite JSON") from exc
        previous = tick, seat


def inventory_stack(obs: dict, item_type: str) -> dict | None:
    matches = [slot for slot in obs["self_state"]["inventory"]
               if slot["item_type"] == item_type and slot["quantity"] > 0]
    return matches[0] if len(matches) == 1 else None


def same_stack(left: dict | None, right: dict | None) -> bool:
    return (left is not None and right is not None
            and all(left[key] == right[key]
                    for key in ("item_type", "quantity", "quality")))


def cache_stack(obs: dict) -> dict:
    return obs["raw_cache"]["slots"][0]


def fresh_success(obs: dict, kind: str, tick: int) -> bool:
    outcome = obs.get("last_action_outcome") or {}
    return (outcome.get("result") == "success"
            and outcome.get("outcome_tick") == tick
            and (outcome.get("action_submitted") or {}).get("action_type") == kind
            and (outcome.get("action_executed") or {}).get("action_type") == kind)


def score_tick(before: dict[int, dict], after: dict[int, dict],
               milestones: dict, raw_stack: dict | None) -> dict | None:
    """Advance only on simulator-resolved success and observed stock movement."""
    tick = after[0]["tick"]
    stage = next((step for step in STEPS if milestones[step] is None), None)
    a0, a1 = after[0], after[1]
    b0, b1 = before[0], before[1]
    if stage == "gather" and fresh_success(a0, "gather", tick):
        found = inventory_stack(a0, "GeothermalOre")
        if inventory_stack(b0, "GeothermalOre") is None and found is not None:
            raw_stack = found.copy()
            milestones[stage] = tick
    elif stage == "store_raw" and fresh_success(a0, stage, tick):
        if (same_stack(inventory_stack(b0, "GeothermalOre"), raw_stack)
                and inventory_stack(a0, "GeothermalOre") is None
                and cache_stack(b0)["item_type"] is None
                and same_stack(cache_stack(a0), raw_stack)):
            milestones[stage] = tick
    elif stage == "take_raw" and fresh_success(a1, stage, tick):
        if (same_stack(cache_stack(b1), raw_stack)
                and cache_stack(a1)["item_type"] is None
                and inventory_stack(b1, "GeothermalOre") is None
                and same_stack(inventory_stack(a1, "GeothermalOre"), raw_stack)):
            milestones[stage] = tick
    elif stage == "process" and fresh_success(a1, stage, tick):
        good = inventory_stack(a1, "HeatCell")
        if (same_stack(inventory_stack(b1, "GeothermalOre"), raw_stack)
                and inventory_stack(a1, "GeothermalOre") is None
                and inventory_stack(b1, "HeatCell") is None
                and good is not None and good["quantity"] >= 2):
            milestones[stage] = tick
    elif stage == "deposit" and fresh_success(a1, stage, tick):
        before_good = inventory_stack(b1, "HeatCell")
        after_good = inventory_stack(a1, "HeatCell")
        remaining = after_good["quantity"] if after_good is not None else 0
        if (before_good is not None and before_good["quantity"] >= 2
                and before_good["quantity"] - remaining >= 2
                and a1["base_status"]["thermal"]["buffer"]
                > b1["base_status"]["thermal"]["buffer"]):
            milestones[stage] = tick
    return raw_stack


def verify(actions: list[dict], binary: Path, fixture: dict | None = None) -> dict:
    fixture = load_fixture() if fixture is None else fixture
    validate_actions(actions, fixture["deadline_tick"])
    binary = binary.resolve()
    if not binary.is_file():
        raise HandoffError("simulator binary is missing")
    config = build_episode(fixture)
    milestones = {step: None for step in STEPS}
    raw_stack = None
    previous_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    try:
        with tempfile.TemporaryDirectory(prefix="thaw-cache-handoff-") as directory:
            episode = Path(directory) / "episode.toml"
            episode.write_text(toml.dumps(config))
            with ThawMultiSeat() as env:
                state = env.reset(str(episode), seed=fixture["seed"])
                if env.agent_ids != (0, 1):
                    raise HandoffError("task requires exactly two distinct scientist seats")
                cursor = 0
                while state.tick < fixture["deadline_tick"] and not state.terminated:
                    commands = {}
                    while cursor < len(actions) and actions[cursor]["tick"] == state.tick:
                        row = actions[cursor]
                        commands[row["seat"]] = row["action"]
                        cursor += 1
                    before = state.observations
                    state = env.step(commands)
                    raw_stack = score_tick(before, state.observations, milestones, raw_stack)
                complete = all(tick is not None for tick in milestones.values())
                return {"status": "accepted" if complete else "rejected",
                        "milestones": milestones,
                        "stop_tick": state.tick,
                        "terminal_outcome": state.result["outcome"] if state.result else None,
                        "raw_quantity": raw_stack["quantity"] if raw_stack else None}
    finally:
        if previous_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = previous_binary


def public_sample(binary: Path) -> dict:
    fixture = load_fixture()
    reference = verify(fixture["reference_actions"], binary, fixture)
    passive = verify([{"tick": 1, "seat": seat, "action": "Noop"}
                      for seat in (0, 1)], binary, fixture)
    return {"reference": reference, "passive_control": passive}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--actions", type=Path,
                        help="JSON action rows; omit for the public reference and passive control")
    args = parser.parse_args(argv)
    try:
        if args.actions:
            result = verify(json.loads(args.actions.read_text()), args.sim_binary)
            ok = result["status"] == "accepted"
        else:
            result = public_sample(args.sim_binary)
            ok = (result["reference"]["status"] == "accepted"
                  and result["passive_control"]["status"] == "rejected")
    except (HandoffError, OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"cache handoff failed: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
