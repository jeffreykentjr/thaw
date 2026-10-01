#!/usr/bin/env python3
"""Replay a bounded generated supply claim against simulator observations."""

from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import os
import re
import sys
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat  # noqa: E402
from tools import check_g2_navigation, check_g2_supply, generate_spatial_episode  # noqa: E402

SPECS = {
    "heat_cell": ROOT / "generators/g3_supply_delivery_v1.json",
    "filter_compound": ROOT / "generators/g3_filter_delivery_v1.json",
}
CLAIM_FIELDS = {"schema_version", "named_seed", "task_sha256", "binary_sha256",
                "claimed_result", "actions"}
ACTION_FIELDS = {"tick", "seat", "action"}
MAX_ACTIONS = 64


class SupplyVerificationError(ValueError):
    """A task or submitted supply transcript is invalid."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_sha(data: dict) -> str:
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":"),
                          allow_nan=False).encode())


def load_spec(goal: str = "heat_cell") -> dict:
    if not isinstance(goal, str) or goal not in SPECS:
        raise SupplyVerificationError(f"unsupported supply goal: {goal}")
    spec = json.loads(SPECS[goal].read_text())
    common = {
        "schema_version": 1,
        "source_generator": "tools/generate_spatial_episode.py",
        "profile": "train",
        "minimum_quantity": 2,
        "deadline_tick": 900,
    }
    goods = {
        "heat_cell": ("seat_0_delivers_two_heat_cells_to_outpost",
                      "HeatCell", "GeothermalOre", "thermal"),
        "filter_compound": ("seat_0_delivers_two_filter_compounds_to_outpost",
                            "FilterCompound", "XenofloraSample", "biofilter"),
    }
    objective, good, raw, subsystem = goods[goal]
    expected = {**common, "goal": objective, "good": good,
                "raw": raw, "subsystem": subsystem}
    if (not isinstance(spec, dict)
            or type(spec.get("schema_version")) is not int
            or type(spec.get("deadline_tick")) is not int
            or type(spec.get("minimum_quantity")) is not int
            or spec != expected):
        raise SupplyVerificationError("unsupported supply task specification")
    return spec


def build_task(named_seed: str, goal: str = "heat_cell") -> tuple[dict, dict]:
    spec = load_spec(goal)
    config, check = generate_spatial_episode.generate(spec["profile"], named_seed)
    config["max_ticks"] = spec["deadline_tick"]
    _open_spawn_raw_for_infeasible_static_task(config, spec)
    task_sha = canonical_sha({"spec": spec, "named_seed": named_seed, "config": config})
    return config, {"schema_version": 1, "named_seed": named_seed,
                    "task_sha256": task_sha, "sim_seed": config["seed"],
                    "travel_check": check, "benchmark_admitted": False,
                    "sample_role": "public_development_only"}


def _open_spawn_raw_for_infeasible_static_task(config: dict, spec: dict) -> None:
    """Make a gated spawn source usable when no raw-material trip fits the task.

    This changes only the generated supply task, not its source spatial map.
    A moving thaw front or a feasible alternate source keeps the original gate.
    """
    thaw = config["thaw"]
    if (thaw["thaw_rate"] != 0 or thaw["acceleration"] != 0
            or task_admission_rejection(config, spec) is None):
        return
    spawn = config["agents"]["spawn_zone"]
    initial_thaw = next(zone["initial_thaw_level"] for zone in config["map"]["zones"]
                        if zone["zone_id"] == spawn)
    raw = re.sub(r"(?<!^)(?=[A-Z])", "_", spec["raw"]).lower()
    for resource in config["resources"]:
        if (resource["zone_id"] == spawn and resource["resource_type"] == raw
                and resource["quantity_max"] > 0
                and resource["requires_thaw_level"] > initial_thaw):
            resource["requires_thaw_level"] = initial_thaw
            return


def task_admission_rejection(config: dict, spec: dict) -> str | None:
    """Reject only when an optimistic source trip alone misses the deadline.

    All mapped routes are treated as usable, even if initially closed. This
    understates travel if a route is blocked. A source whose thaw can change
    before the deadline is also treated as accessible from the start.
    """
    zones = {zone["zone_id"]: zone for zone in config["map"]["zones"]}
    graph: dict[int, list[tuple[float, int]]] = {zone: [] for zone in zones}
    for route in config["map"]["routes"]:
        a, b = route["zone_a"], route["zone_b"]
        pa, pb = zones[a]["position"], zones[b]["position"]
        length = math.hypot(pa["x"] - pb["x"], pa["y"] - pb["y"])
        graph[a].append((length, b))
        graph[b].append((length, a))

    def distances(start: int) -> dict[int, float]:
        best = {start: 0.0}
        pending = [(0.0, start)]
        while pending:
            distance, zone = heapq.heappop(pending)
            if distance > best[zone]:
                continue
            for length, neighbor in graph[zone]:
                candidate = distance + length
                if candidate < best.get(neighbor, math.inf):
                    best[neighbor] = candidate
                    heapq.heappush(pending, (candidate, neighbor))
        return best

    deadline = spec["deadline_tick"]
    thaw = config["thaw"]
    static_thaw = thaw["thaw_rate"] == 0 and thaw["acceleration"] == 0
    no_early_disaster = all(
        event["trigger"].get("type") == "at_tick"
        and event["trigger"]["tick"] > deadline
        for event in config.get("disasters", []))
    raw = re.sub(r"(?<!^)(?=[A-Z])", "_", spec["raw"]).lower()
    from_spawn = distances(config["agents"]["spawn_zone"])
    outpost_position = config["outpost"]["position"]
    deposit_zones = [zone_id for zone_id, zone in zones.items()
                     if math.hypot(zone["position"]["x"] - outpost_position["x"],
                                   zone["position"]["y"] - outpost_position["y"])
                     <= config["params"]["interact_range"]]
    from_gather: dict[int, dict[int, float]] = {}
    source_trips = []
    for resource in config["resources"]:
        if resource["resource_type"] != raw or resource["quantity_max"] <= 0:
            continue
        zone = resource["zone_id"]
        if (static_thaw and no_early_disaster
                and zones[zone]["initial_thaw_level"]
                < resource["requires_thaw_level"]):
            continue
        position = zones[zone]["position"]
        for gather_zone, gather_position in zones.items():
            center = gather_position["position"]
            if math.hypot(center["x"] - position["x"],
                          center["y"] - position["y"]) > config["params"]["gather_range"]:
                continue
            if gather_zone not in from_gather:
                from_gather[gather_zone] = distances(gather_zone)
            for deposit_zone in deposit_zones:
                if (gather_zone in from_spawn
                        and deposit_zone in from_gather[gather_zone]):
                    source_trips.append(from_spawn[gather_zone]
                                        + from_gather[gather_zone][deposit_zone])
    speed = config["params"]["movement_speed"]
    if not source_trips or speed <= 0:
        return None  # This travel-only bound cannot decide the task.
    ticks = min(source_trips) / speed
    if ticks <= deadline:
        return None
    return (f"optimistic {spec['raw']} source trip needs at least "
            f"{ticks:.1f} movement ticks; deadline is {deadline}")


def admit_task(named_seed: str, goal: str = "heat_cell") -> tuple[dict, dict]:
    """Generate a public supply task only if the travel screen permits it."""
    config, task = build_task(named_seed, goal)
    rejection = task_admission_rejection(config, load_spec(goal))
    if rejection is not None:
        raise SupplyVerificationError(f"generated supply task rejected: {rejection}")
    return config, task


def validate_claim(claim: dict, deadline: int, seat_count: int) -> None:
    if (not isinstance(claim, dict)
            or set(claim) not in (CLAIM_FIELDS, CLAIM_FIELDS | {"goal"})
            or type(claim["schema_version"]) is not int or claim["schema_version"] != 1
            or not isinstance(claim["named_seed"], str)
            or claim["claimed_result"] != "delivered"
            or not isinstance(claim["task_sha256"], str)
            or not isinstance(claim["binary_sha256"], str)
            or not isinstance(claim["actions"], list)
            or len(claim["actions"]) > MAX_ACTIONS):
        raise SupplyVerificationError("claim needs a bounded version 1 delivery transcript")
    previous = (-1, -1)
    for row in claim["actions"]:
        if not isinstance(row, dict) or set(row) != ACTION_FIELDS:
            raise SupplyVerificationError("action has missing or unknown fields")
        tick, seat, action = row["tick"], row["seat"], row["action"]
        if (type(tick) is not int or not 1 <= tick < deadline
                or type(seat) is not int or not 0 <= seat < seat_count
                or (tick, seat) <= previous or not isinstance(action, (str, dict))):
            raise SupplyVerificationError("actions need unique ordered tick and seat")
        try:
            json.dumps(action, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise SupplyVerificationError("action is not finite JSON") from exc
        previous = tick, seat


def quantity(obs: dict, item_type: str) -> int:
    return sum(slot["quantity"] for slot in obs["self_state"]["inventory"]
               if slot.get("item_type") == item_type)


def score_transition(before: dict, after: dict, spec: dict,
                     progress: dict) -> None:
    """Consume simulator-resolved action outcomes, not claimed milestones."""
    outcome = after.get("last_action_outcome") or {}
    if outcome.get("result") != "success" or outcome.get("outcome_tick") != after["tick"]:
        return
    action = (outcome.get("action_submitted") or {}).get("action_type")
    if (action == "gather" and progress["gather_tick"] is None
            and quantity(after, spec["raw"]) > quantity(before, spec["raw"])):
        progress["gather_tick"] = after["tick"]
    elif (action == "process" and progress["gather_tick"] is not None
          and progress["process_tick"] is None
          and quantity(after, spec["good"]) >= spec["minimum_quantity"]
          and quantity(after, spec["good"]) > quantity(before, spec["good"])
          and quantity(after, spec["raw"]) < quantity(before, spec["raw"])):
        progress["process_tick"] = after["tick"]
    elif (action == "deposit" and progress["process_tick"] is not None
          and progress["deposit_tick"] is None
          and quantity(before, spec["good"]) >= spec["minimum_quantity"]
          and quantity(before, spec["good"]) - quantity(after, spec["good"])
          >= spec["minimum_quantity"]
          and after["base_status"][spec["subsystem"]]["buffer"]
          > before["base_status"][spec["subsystem"]]["buffer"]):
        progress["deposit_tick"] = after["tick"]
        progress["buffer_before"] = before["base_status"][spec["subsystem"]]["buffer"]
        progress["buffer_after"] = after["base_status"][spec["subsystem"]]["buffer"]


def run_episode(episode: Path, seed: int, actions: list[dict], binary: Path,
                deadline: int, spec: dict) -> dict:
    old_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        progress = {"gather_tick": None, "process_tick": None, "deposit_tick": None,
                    "buffer_before": None, "buffer_after": None}
        with ThawMultiSeat() as env:
            state = env.reset(str(episode.resolve()), seed=seed)
            cursor = 0
            while state.tick < deadline and not state.terminated:
                commands = {}
                while cursor < len(actions) and actions[cursor]["tick"] == state.tick:
                    row = actions[cursor]
                    commands[row["seat"]] = row["action"]
                    cursor += 1
                before = state.observations[0]
                state = env.step(commands)
                score_transition(before, state.observations[0], spec, progress)
            return {**progress, "stop_tick": state.tick,
                    "terminal_outcome": state.result["outcome"] if state.result else None,
                    "delivered": progress["deposit_tick"] is not None
                    and progress["deposit_tick"] <= deadline}
    finally:
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def record_reference_attempt(named_seed: str, binary: Path,
                             out_dir: Path,
                             desired_good: str | None = None,
                             gather_at_spawn: bool = False,
                             goal: str = "heat_cell") -> tuple[dict, dict]:
    """Record a filtered-seat policy schedule even when the goal is missed."""
    config, task = build_task(named_seed, goal)
    spec = load_spec(goal)
    if desired_good is None and goal != "heat_cell":
        desired_good = spec["good"]
    out_dir.mkdir(parents=True, exist_ok=True)
    episode = out_dir / "reference.toml"
    episode.write_text(toml.dumps(config))
    old_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        actions = []
        with ThawMultiSeat() as env:
            state = env.reset(str(episode.resolve()), seed=config["seed"])
            policy = check_g2_supply.SupplyReference(env.episode_layout,
                                                     env.outpost_location,
                                                     desired_good=desired_good,
                                                     gather_at_spawn=gather_at_spawn)
            reason = None
            while state.tick < config["max_ticks"] and not state.terminated:
                try:
                    command = policy.observe(state.observations[0])
                except (check_g2_supply.SupplyError,
                        check_g2_navigation.NavigationError) as exc:
                    reason = f"policy_error: {exc}"
                    break
                if policy.phase == "done":
                    break
                if command is not None:
                    actions.append({"tick": state.tick, "seat": 0, "action": command})
                state = env.step({0: command} if command is not None else None)
            if reason is None and policy.phase != "done":
                try:
                    policy.observe(state.observations[0])
                except (check_g2_supply.SupplyError,
                        check_g2_navigation.NavigationError) as exc:
                    reason = f"policy_error: {exc}"
            if reason is None and policy.phase != "done":
                reason = ("terminal_before_delivery" if state.tick < config["max_ticks"]
                          else "deadline_before_delivery") + f": {policy.phase}"
            if reason is None and policy.good_type != spec["good"]:
                reason = f"wrong_good: {policy.good_type}"
            attempt = {"phase": policy.phase, "stop_tick": state.tick,
                       "raw_type": policy.raw_type, "good_type": policy.good_type,
                       "reason": reason}
        claim = {"schema_version": 1, "named_seed": named_seed,
                 "task_sha256": task["task_sha256"],
                 "binary_sha256": sha(binary.read_bytes()),
                 "claimed_result": "delivered", "actions": actions}
        if goal != "heat_cell":
            claim["goal"] = goal
        validate_claim(claim, config["max_ticks"], config["agents"]["count"])
        return claim, attempt
    finally:
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def reference_claim(named_seed: str, binary: Path, out_dir: Path,
                    desired_good: str | None = None,
                    gather_at_spawn: bool = False,
                    goal: str = "heat_cell") -> dict:
    """Record a successful reference trip for a single-claim example."""
    claim, attempt = record_reference_attempt(named_seed, binary, out_dir,
                                              desired_good=desired_good,
                                              gather_at_spawn=gather_at_spawn,
                                              goal=goal)
    if attempt["reason"] is not None:
        raise SupplyVerificationError(attempt["reason"])
    return claim


def verify(claim: dict, binary: Path, out_dir: Path) -> dict:
    if not isinstance(claim, dict) or set(claim) not in (CLAIM_FIELDS,
                                                        CLAIM_FIELDS | {"goal"}):
        raise SupplyVerificationError("claim has missing or unknown fields")
    goal = claim.get("goal", "heat_cell")
    config, task = build_task(claim["named_seed"], goal)
    validate_claim(claim, config["max_ticks"], config["agents"]["count"])
    binary = binary.resolve()
    if not binary.is_file():
        raise SupplyVerificationError("simulator binary is missing")
    binary_sha = sha(binary.read_bytes())
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {**task, "binary_sha256": binary_sha,
              "actions": claim["actions"], "claimed_result": claim["claimed_result"],
              "actual_result": None}
    if goal != "heat_cell":
        report["goal"] = goal
    if claim["task_sha256"] != task["task_sha256"]:
        report.update(status="rejected", reason="task_hash_mismatch")
    elif claim["binary_sha256"] != binary_sha:
        report.update(status="rejected", reason="binary_hash_mismatch")
    else:
        episode = out_dir / "task.toml"
        episode.write_text(toml.dumps(config))
        result = run_episode(episode, config["seed"], claim["actions"], binary,
                             config["max_ticks"], load_spec(goal))
        report["actual_result"] = result
        report.update(status="accepted" if result["delivered"] else "rejected",
                      reason="authoritative_delivery" if result["delivered"]
                      else "authoritative_non_delivery")
    (out_dir / "verification.json").write_text(json.dumps(report, indent=2,
                                                           sort_keys=True) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", type=Path)
    parser.add_argument("--reference-seed")
    parser.add_argument("--goal", choices=sorted(SPECS), default="heat_cell")
    parser.add_argument("--reference-good",
                        choices=sorted(check_g2_supply.SupplyReference.RAW_FOR_GOOD))
    parser.add_argument("--gather-at-spawn", action="store_true")
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    if (args.claim is None) == (args.reference_seed is None):
        parser.error("give exactly one of --claim or --reference-seed")
    if args.claim is not None and args.reference_good is not None:
        parser.error("--reference-good requires --reference-seed")
    if args.claim is not None and args.goal != "heat_cell":
        parser.error("--goal is read from --claim")
    if args.gather_at_spawn and args.reference_good is None and args.goal == "heat_cell":
        parser.error("--gather-at-spawn requires --reference-good or --goal filter_compound")
    try:
        claim = (json.loads(args.claim.read_text()) if args.claim else
                 reference_claim(args.reference_seed, args.sim_binary, args.out_dir,
                                 desired_good=args.reference_good,
                                 gather_at_spawn=args.gather_at_spawn,
                                 goal=args.goal))
        if args.reference_seed:
            (args.out_dir / "reference_claim.json").write_text(
                json.dumps(claim, indent=2, sort_keys=True) + "\n")
        report = verify(claim, args.sim_binary, args.out_dir)
    except (SupplyVerificationError, OSError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}))
        return 2
    print(json.dumps({"status": report["status"], "reason": report["reason"],
                      "report": str(args.out_dir / "verification.json")}))
    return 0 if report["status"] == "accepted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
