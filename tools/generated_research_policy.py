#!/usr/bin/env python3
"""Play public generated research graphs from one scientist's filtered view."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat  # noqa: E402
from tools.generate_tech_graph import generate  # noqa: E402
from tools.generate_tech_graph import make_witness  # noqa: E402

TRAIN = ROOT / "generator_configs/tech_train_v1.json"
PUBLIC_HELDOUT_DEV = ROOT / "generator_configs/tech_heldout_v1.json"
BRANCHES = ROOT / "generator_configs/tech_branches_v1.json"
GOODS = {"heat_cell": ("GeothermalOre", "HeatCell"),
         "fuel_rod": ("CryoCrystal", "FuelRod"),
         "filter_compound": ("XenofloraSample", "FilterCompound")}


class ResearchPolicyError(RuntimeError):
    """The public graph or filtered view cannot support the next action."""


def deposit_plan(tree: dict, goal_nodes: list[str], goal_mode: str) -> list[str]:
    """Find legal deposits for the episode's all-node or choice goal."""
    # Registration includes explicit null fields for optional E2 data; the
    # generator's own schema omits those fields when they have no value.
    generator_tree = {
        "schema_version": tree["schema_version"],
        "nodes": [{key: value for key, value in node.items()
                   if key in {"id", "prerequisites", "trigger", "effect",
                              "choice_group"}
                   and value is not None}
                  for node in tree["nodes"]],
    }
    try:
        witness = make_witness(generator_tree, goal_nodes, goal_mode)
    except ValueError as exc:
        raise ResearchPolicyError(f"public graph has no reachable goal: {exc}") from exc
    return [deposit["item"] for deposit in witness["deposits"]]


class GeneratedResearchPolicy:
    """Make offered actions for one seat; the other scientist is passive."""

    def __init__(self, tree: dict, outpost: dict, inventory_slots: int,
                 goal_nodes: list[str], goal_mode: str):
        self.plan = deposit_plan(tree, goal_nodes, goal_mode)
        self.goal = set(goal_nodes)
        self.goal_mode = goal_mode
        if inventory_slots < 1:
            raise ResearchPolicyError("scientist has no inventory slots")
        self.inventory_slots = inventory_slots
        self.staged = len(self.plan) > inventory_slots
        self.required = Counter() if self.staged else Counter(self.plan)
        self.outpost = outpost
        self.raw_items = [item for item in GOODS if self.required[item]]
        self.raw_index = 0
        self.deposit_index = 0
        self.phase = "plan" if self.staged else "site"
        self.phase_tick = 0
        self.node = None
        self.before = 0
        self.actions = []
        self.batches = []

    @staticmethod
    def _inventory(obs: dict, item: str) -> list[dict]:
        return [slot for slot in obs["self_state"]["inventory"]
                if slot["item_type"] == item]

    def _send(self, obs: dict, action: dict) -> dict:
        name, arguments = next(iter(action.items()))
        self.actions.append({"tick": obs["tick"], "action": name,
                             "arguments": arguments})
        return action

    def _prepare_batch(self, obs: dict, item: str) -> None:
        occupied = sum(bool(slot["item_type"])
                       for slot in obs["self_state"]["inventory"])
        free = self.inventory_slots - occupied
        if free < 1:
            raise ResearchPolicyError(
                f"no inventory slot for next {item} deposit at tick {obs['tick']}")
        count = min(self.plan[self.deposit_index:].count(item), free)
        self.required = Counter({item: count})
        self.raw_items = [item]
        self.raw_index = 0
        self.phase, self.phase_tick = "site", obs["tick"]
        self.batches.append({"tick": obs["tick"], "item": item, "count": count})

    def choose(self, obs: dict) -> dict | None:
        unlocked = set(obs["research_unlocked"])
        if ((self.goal <= unlocked) if self.goal_mode == "all"
                else bool(self.goal & unlocked)):
            self.phase = "done"
            return None
        if obs["tick"] - self.phase_tick > 800:
            raise ResearchPolicyError(f"stalled in {self.phase} at tick {obs['tick']}")
        offers = obs["available_actions"]
        if self.phase == "plan":
            if self.deposit_index >= len(self.plan):
                raise ResearchPolicyError("all deposits sent but research is incomplete")
            item = self.plan[self.deposit_index]
            if self._inventory(obs, GOODS[item][1]):
                self.phase, self.phase_tick = "deposit", obs["tick"]
            else:
                self._prepare_batch(obs, item)
            return self.choose(obs)
        if self.raw_index < len(self.raw_items):
            item = self.raw_items[self.raw_index]
            raw, good = GOODS[item]
            count = self.required[item]
            if self.phase == "site":
                candidates = [node for node in obs["visible_resources"]
                              if node["resource_type"] == raw and node.get("accessible")
                              and node.get("estimated_quantity", 0) > 0]
                if not candidates:
                    raise ResearchPolicyError(f"no visible accessible {raw} node")
                self.node = min(candidates, key=lambda node: (
                    (node["position"]["x"] - self.outpost["position"]["x"]) ** 2
                    + (node["position"]["y"] - self.outpost["position"]["y"]) ** 2,
                    node["node_id"]))
                self.phase, self.phase_tick = "travel", obs["tick"]
                return self._send(obs, {"Move": {"target": self.node["position"]}})
            if self.phase == "travel":
                if not any(offer["node_id"] == self.node["node_id"]
                           for offer in offers["can_gather"]):
                    return None
                self.phase, self.phase_tick = "gather", obs["tick"]
            if self.phase == "gather":
                carried = len(self._inventory(obs, raw))
                if carried >= count:
                    self.phase, self.phase_tick = "return", obs["tick"]
                    return self._send(obs, {"Move": {"target": self.outpost["position"]}})
                if not any(offer["node_id"] == self.node["node_id"]
                           for offer in offers["can_gather"]):
                    raise ResearchPolicyError(f"lost Gather offer for {raw}")
                self.before = carried
                self.phase, self.phase_tick = "wait_gather", obs["tick"]
                return self._send(obs, {"Gather": {"resource_node": self.node["node_id"]}})
            if self.phase == "wait_gather":
                if len(self._inventory(obs, raw)) <= self.before:
                    return None
                self.phase, self.phase_tick = "gather", obs["tick"]
                return self.choose(obs)
            if self.phase == "return":
                if obs["self_state"]["current_zone"] != self.outpost["zone_id"]:
                    return None
                self.phase, self.phase_tick = "process", obs["tick"]
            if self.phase == "process":
                raw_slots = self._inventory(obs, raw)
                if not raw_slots:
                    if len(self._inventory(obs, good)) < count:
                        raise ResearchPolicyError(f"processed {good} stack missing")
                    self.raw_index += 1
                    self.phase, self.phase_tick = "site" if self.raw_index < len(self.raw_items) else "deposit", obs["tick"]
                    return self.choose(obs)
                slot = raw_slots[0]["slot_index"]
                station = next((offer["station_id"] for offer in offers["can_process"]
                                if slot in offer["processable_inventory_slots"]), None)
                if station is None:
                    return None
                self.before = len(raw_slots)
                self.phase, self.phase_tick = "wait_process", obs["tick"]
                return self._send(obs, {"Process": {"input_slot": slot, "station": station}})
            if self.phase == "wait_process":
                if len(self._inventory(obs, raw)) >= self.before:
                    return None
                self.phase, self.phase_tick = "process", obs["tick"]
                return self.choose(obs)
        if self.phase == "deposit":
            if self.deposit_index >= len(self.plan):
                raise ResearchPolicyError("all deposits sent but research is incomplete")
            item = self.plan[self.deposit_index]
            good = GOODS[item][1]
            slots = self._inventory(obs, good)
            if not slots:
                if self.staged:
                    self.phase, self.phase_tick = "plan", obs["tick"]
                    return self.choose(obs)
                raise ResearchPolicyError(f"missing {good} for deposit")
            slot = slots[0]["slot_index"]
            target = next((offer["target_id"] for offer in offers["can_deposit"]
                           if offer["target_type"] == "outpost"
                           and good in offer["accepts"]
                           and slot in offer["depositable_inventory_slots"]), None)
            if target is None:
                return None
            self.before = len(obs["research_unlocked"])
            self.phase, self.phase_tick = "wait_deposit", obs["tick"]
            return self._send(obs, {"Deposit": {"target": target, "slot": slot}})
        if self.phase == "wait_deposit":
            if len(obs["research_unlocked"]) <= self.before:
                return None
            self.deposit_index += 1
            self.phase, self.phase_tick = "deposit", obs["tick"]
            return self.choose(obs)
        return None


def play(seed: int, *, passive: bool = False,
         config: Path = TRAIN, goal_node: str | None = None) -> dict:
    """Generate one public graph and return its actual terminal result."""
    started = time.monotonic()
    with TemporaryDirectory(prefix="thaw-generated-research-") as directory:
        report = generate(config, seed, Path(directory))
        with ThawMultiSeat(ticks_per_step=10 if not passive else 200) as env:
            state = env.reset(report["episode"], seed)
            criterion = env.episode_info["scenario_criteria"][0]
            goal_mode = "any" if criterion["type"] == "complete_any_research" else "all"
            if goal_node is not None and (goal_mode != "any" or goal_node not in criterion["node_ids"]):
                raise ResearchPolicyError("selected goal must be one of the episode's alternative goals")
            policy = GeneratedResearchPolicy(
                env.episode_info["tech_tree"], env.outpost_location,
                len(state.observations[0]["self_state"]["inventory"]),
                [goal_node] if goal_node is not None else criterion["node_ids"], goal_mode)
            goal_tick = None
            goal_tick_window = None
            steps = 0
            while not state.terminated:
                command = None if passive else policy.choose(state.observations[0])
                previous_tick = state.tick
                state = env.step({0: command} if command else None)
                steps += 1
                if command:
                    sent = next(iter(command))
                    observation = state.observations[0]
                    outcome = observation.get("last_action_outcome") or {}
                    executed = outcome.get("action_executed") or {}
                    result = outcome.get("result")
                    if executed.get("action_type") != sent.lower():
                        raise ResearchPolicyError(
                            f"{sent} sent at tick {previous_tick} was not acknowledged; "
                            f"last executed action was {executed.get('action_type')!r}")
                    if result not in {"success", "started", "pending"}:
                        detail = outcome.get("detail") or "no simulator detail"
                        raise ResearchPolicyError(
                            f"{sent} sent at tick {previous_tick} was rejected "
                            f"({result!r}): {detail}")
                unlocked = set(state.observations[0]["research_unlocked"])
                reached = ((policy.goal <= unlocked) if policy.goal_mode == "all"
                           else bool(policy.goal & unlocked))
                if goal_tick is None and reached:
                    goal_tick = state.tick
                    goal_tick_window = [previous_tick + 1, state.tick]
            result = state.result
            return {"seed": seed, "control": "passive" if passive else "policy",
                    "tick": state.tick, "outcome": result["outcome"],
                    "total_energy_spent": result["total_energy_spent"],
                    "goal_tick": goal_tick, "goal_tick_window": goal_tick_window,
                    "goal_node_count": len(policy.goal),
                    "goal_nodes": sorted(policy.goal),
                    "goal_mode": policy.goal_mode,
                    "research": result["scenario_results"][0],
                    "unlocked": state.observations[0]["research_unlocked"],
                    "tree_sha256": report["tree_sha256"],
                    "episode_sha256": report["episode_sha256"],
                    "steps": steps, "wall_seconds": round(time.monotonic() - started, 3),
                    "deposit_plan": policy.plan if not passive else [],
                    "batches": policy.batches if not passive else [],
                    "actions": policy.actions if not passive else []}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--seeds", default="0,1,2,3,7,42",
                        help="comma-separated public train seeds")
    args = parser.parse_args(argv)
    if not args.sim_binary.is_file():
        parser.error(f"missing sim binary: {args.sim_binary}")
    os.environ["THAW_SIM_BINARY"] = str(args.sim_binary.resolve())
    seeds = [int(value) for value in args.seeds.split(",")]
    failed = False
    for seed in seeds:
        for passive in (False, True):
            try:
                row = play(seed, passive=passive)
                failed |= row["outcome"] != ("partial" if passive else "win")
            except (ResearchPolicyError, ValueError, RuntimeError) as exc:
                row = {"seed": seed, "control": "passive" if passive else "policy",
                       "error": str(exc)}
                failed = True
            print(json.dumps(row, sort_keys=True), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
