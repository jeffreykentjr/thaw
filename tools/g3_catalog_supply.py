#!/usr/bin/env python3
"""Free supply trip using only one scientist's numeric catalog observation."""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.gymnasium_catalog_single import CANDIDATE_CAPACITY, ThawCatalogSeatEnv  # noqa: E402
from tools import g3_verify_supply as supply  # noqa: E402


class CatalogSupplyPolicy:
    """Gather offered ore at spawn, then deliver its processed HeatCells."""

    def __init__(self):
        self.phase = "gather"
        self.buffer_before = None

    @staticmethod
    def choices(view: dict, kind: int) -> list[int]:
        return [i for i in range(CANDIDATE_CAPACITY)
                if view["candidate_mask"][i] and view["candidate_kinds"][i] == kind]

    @staticmethod
    def quantity(view: dict, item_code: int) -> float:
        return float(sum(row[1] for row in view["inventory_items"]
                         if row[0] == item_code))

    @staticmethod
    def next_zone(view: dict) -> int:
        start = int(view["current_zone_index"][0])
        goal = next((i for i, flag in enumerate(view["outpost_zone_mask"]) if flag), -1)
        if start < 0 or goal < 0:
            raise RuntimeError("catalog has no current or outpost zone")
        if start == goal:
            return goal
        distance = {goal: 0.0}
        queue = [(0.0, goal)]
        while queue:
            cost, here = heapq.heappop(queue)
            if cost > distance[here]:
                continue
            for neighbor, linked in enumerate(view["zone_links"][here]):
                if not linked:
                    continue
                edge = math.dist(view["zone_xy"][here], view["zone_xy"][neighbor])
                candidate = cost + edge
                if candidate < distance.get(neighbor, math.inf):
                    distance[neighbor] = candidate
                    heapq.heappush(queue, (candidate, neighbor))
        reachable = [i for i in range(len(view["zone_mask"]))
                     if view["visible_open_neighbor_mask"][i] and i in distance]
        if not reachable:
            raise RuntimeError("no visible open route toward the outpost")
        return min(reachable, key=lambda i: (distance[i], i))

    def choose(self, view: dict) -> int:
        if self.phase == "gather":
            offered = [i for i in self.choices(view, 3)
                       if view["candidate_features"][i, 3] == 1
                       and view["candidate_features"][i, 4] >= 2]
            if not offered:
                raise RuntimeError("no accessible GeothermalOre offer at spawn")
            self.phase = "wait_gather"
            return min(offered, key=lambda i: int(view["candidate_target_ids"][i]))
        if self.phase == "wait_gather":
            if self.quantity(view, 1) < 2:
                return 1  # Continue the in-flight Gather.
            self.phase = "return"
        if self.phase == "return":
            if int(view["route_destination_index"][0]) >= 0:
                return 1
            current = int(view["current_zone_index"][0])
            if view["outpost_zone_mask"][current]:
                self.phase = "process"
            else:
                destination = self.next_zone(view)
                row = 2 + destination
                if not view["candidate_mask"][row]:
                    raise RuntimeError("public route has no offered Move candidate")
                return row
        if self.phase == "process":
            offered = [i for i in self.choices(view, 4)
                       if view["candidate_recipe_codes"][i] == 0
                       and view["candidate_features"][i, 3] == 1]
            if not offered:
                raise RuntimeError("no default HeatCell process offer at outpost")
            self.phase = "wait_process"
            return min(offered, key=lambda i: (int(view["candidate_target_ids"][i]),
                                                int(view["candidate_slots"][i])))
        if self.phase == "wait_process":
            if self.quantity(view, 4) < 2:
                return 1
            self.phase = "deposit"
        if self.phase == "deposit":
            offered = [i for i in self.choices(view, 5)
                       if view["candidate_target_ids"][i] == 0
                       and view["candidate_features"][i, 3] == 4
                       and view["candidate_features"][i, 4] >= 2]
            if not offered:
                raise RuntimeError("no offered outpost HeatCell deposit")
            self.buffer_before = float(view["base_features"][1])
            self.phase = "wait_deposit"
            return min(offered, key=lambda i: int(view["candidate_slots"][i]))
        if self.phase == "wait_deposit":
            if (self.quantity(view, 4) == 0
                    and float(view["base_features"][1]) > self.buffer_before):
                self.phase = "done"
            return 1
        return 1


def wire_action(view: dict, index: int) -> str | dict | None:
    """Encode a chosen public candidate row for the verifier's wire schedule."""
    kind = int(view["candidate_kinds"][index])
    target = int(view["candidate_target_ids"][index])
    slot = int(view["candidate_slots"][index])
    if kind == 1:
        return None
    if kind == 2:
        return {"Move": {"target": {"x": float(view["candidate_features"][index, 0]),
                                    "y": float(view["candidate_features"][index, 1])}}}
    if kind == 3:
        return {"Gather": {"resource_node": target}}
    if kind == 4 and view["candidate_recipe_codes"][index] == 0:
        return {"Process": {"input_slot": slot, "station": target}}
    if kind == 5:
        return {"Deposit": {"target": target, "slot": slot}}
    raise ValueError(f"policy selected unsupported candidate kind: {kind}")


def record_catalog_attempt(named_seed: str, binary: Path,
                           out_dir: Path) -> tuple[dict, dict]:
    """Record numeric choices; the unchanged verifier judges their outcome."""
    config, task = supply.build_task(named_seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    episode = out_dir / "task.toml"
    episode.write_text(toml.dumps(config))
    previous_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        policy = CatalogSupplyPolicy()
        actions = [{"tick": 1, "seat": seat, "action": "Noop"}
                   for seat in range(1, config["agents"]["count"])]
        with ThawCatalogSeatEnv(str(episode)) as env:
            view, _ = env.reset(seed=config["seed"])
            ended = False
            while int(view["tick"][0]) < config["max_ticks"] and not ended:
                index = policy.choose(view)
                if policy.phase == "done":
                    break
                command = wire_action(view, index)
                if command is not None:
                    actions.append({"tick": int(view["tick"][0]), "seat": 0,
                                    "action": command})
                view, _, terminated, truncated, _ = env.step(index)
                ended = terminated or truncated
            stop_tick = int(view["tick"][0])
        actions.sort(key=lambda row: (row["tick"], row["seat"]))
        claim = {"schema_version": 1, "named_seed": named_seed,
                 "task_sha256": task["task_sha256"],
                 "binary_sha256": supply.sha(binary.read_bytes()),
                 "claimed_result": "delivered", "actions": actions}
        supply.validate_claim(claim, config["max_ticks"], config["agents"]["count"])
        return claim, {"phase": policy.phase, "stop_tick": stop_tick}
    finally:
        if previous_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = previous_binary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default="supply-train-04")
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    claim, attempt = record_catalog_attempt(args.seed, args.sim_binary,
                                             args.out_dir / "catalog")
    (args.out_dir / "catalog_claim.json").write_text(json.dumps(claim, indent=2) + "\n")
    result = supply.verify(claim, args.sim_binary, args.out_dir / "verified")
    passive = {**claim, "actions": [
        {"tick": 1, "seat": seat, "action": "Noop"}
        for seat in range(supply.build_task(args.seed)[0]["agents"]["count"])]}
    control = supply.verify(passive, args.sim_binary, args.out_dir / "passive")
    print(f"catalog: {result['status']} at tick "
          f"{result['actual_result']['deposit_tick']}; "
          f"policy {attempt['phase']} at tick {attempt['stop_tick']}")
    print(f"passive: {control['status']}")
    return 0 if result["status"] == "accepted" and control["status"] == "rejected" else 1


if __name__ == "__main__":
    raise SystemExit(main())
