#!/usr/bin/env python3
"""Play a generated research choice using one scientist's numeric catalog."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.catalog_actions import FEATURE_NAMES, ITEM_TYPES, KIND_NAMES  # noqa: E402
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv  # noqa: E402
from tools.generate_research_choice import build_episode  # noqa: E402

ITEM_COLUMN = FEATURE_NAMES.index("item_type")
KIND = {name: index for index, name in enumerate(KIND_NAMES)}
# The catalog's public research trigger codes identify the deposited product.
ROUTES = {2: ("GeothermalOre", "HeatCell"),
          4: ("XenofloraSample", "FilterCompound")}
SYSTEM = {"thermal": 1, "biofilter": 3}


class ResearchChoicePolicy:
    """Choose offered actions from numeric arrays; teammates remain idle."""

    def __init__(self, protect: str, first_view: dict):
        system_code = SYSTEM[protect]
        goals = [i for i, enabled in enumerate(first_view["research_goal_any"])
                 if enabled and first_view["research_drain_system"][i] == system_code]
        if len(goals) != 1:
            raise RuntimeError(f"expected one public research goal protecting {protect}")
        self.goal = goals[0]
        trigger = int(first_view["research_trigger_codes"][self.goal])
        if trigger not in ROUTES:
            raise RuntimeError(f"unsupported research trigger code: {trigger}")
        self.raw, self.product = ROUTES[trigger]
        self.stage = "gather"

    @staticmethod
    def _carried(view: dict, item: str) -> bool:
        code = ITEM_TYPES.index(item) + 1
        return any(int(row[0]) == code and row[1] > 0
                   for row in view["inventory_items"])

    @staticmethod
    def _offer(view: dict, kind: str, item: str) -> int | None:
        item_code = ITEM_TYPES.index(item) + 1
        choices = [i for i, enabled in enumerate(view["candidate_mask"])
                   if enabled and int(view["candidate_kinds"][i]) == KIND[kind]
                   and int(view["candidate_features"][i, ITEM_COLUMN]) == item_code
                   and (kind != "Process" or
                        int(view["candidate_recipe_codes"][i]) == 0)
                   and (kind != "Deposit" or
                        int(view["candidate_target_ids"][i]) == 0)]
        return min(choices, key=lambda i: (int(view["candidate_target_ids"][i]),
                                           int(view["candidate_slots"][i]))) if choices else None

    def choose(self, view: dict) -> int:
        if view["research_unlocked"][self.goal]:
            self.stage = "done"
            return KIND["Continue"]
        if self.stage == "gather":
            choice = self._offer(view, "Gather", self.raw)
            if choice is None:
                raise RuntimeError(f"no offered {self.raw} gather action")
            self.stage = "wait_raw"
            return choice
        if self.stage == "wait_raw" and self._carried(view, self.raw):
            self.stage = "process"
        if self.stage == "process":
            choice = self._offer(view, "Process", self.raw)
            if choice is None:
                raise RuntimeError(f"no offered {self.raw} process action")
            self.stage = "wait_product"
            return choice
        if self.stage == "wait_product" and self._carried(view, self.product):
            self.stage = "deposit"
        if self.stage == "deposit":
            choice = self._offer(view, "Deposit", self.product)
            if choice is None:
                raise RuntimeError(f"no offered {self.product} outpost deposit")
            self.stage = "wait_commit"
            return choice
        return KIND["Continue"]


def play(seed: int, protect: str, *, noop: bool = False) -> dict:
    """Run one free generated episode; policy input is only the catalog view."""
    if protect not in SYSTEM:
        raise ValueError(f"unknown subsystem: {protect}")
    with TemporaryDirectory(prefix="thaw-research-choice-") as directory:
        episode_path = Path(directory) / "episode.toml"
        episode_path.write_text(toml.dumps(build_episode(seed)))
        with ThawCatalogSeatEnv(str(episode_path)) as env:
            view, _ = env.reset(seed=seed)
            policy = ResearchChoicePolicy(protect, view)
            selected = []
            while True:
                action = KIND["Noop"] if noop else policy.choose(view)
                if action not in (KIND["Noop"], KIND["Continue"]):
                    selected.append({"tick": int(view["tick"][0]),
                                     "kind": KIND_NAMES[int(view["candidate_kinds"][action])]})
                view, _, terminated, truncated, info = env.step(action)
                if terminated or truncated:
                    return {"seed": seed, "protect": protect,
                            "route": policy.product if not noop else None,
                            "outcome": info["team_result"]["outcome"],
                            "goal_committed": bool(view["research_unlocked"][policy.goal]),
                            "tick": info["tick"], "actions": selected}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--protect", choices=tuple(SYSTEM), default="thermal")
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--noop", action="store_true", help="run the passive control")
    args = parser.parse_args(argv)
    if not args.sim_binary.is_file():
        parser.error(f"sim binary does not exist: {args.sim_binary}")
    os.environ["THAW_SIM_BINARY"] = str(args.sim_binary.resolve())
    result = play(args.seed, args.protect, noop=args.noop)
    print(json.dumps(result, sort_keys=True))
    expected = (result["outcome"] == "partial" and not result["goal_committed"]
                if args.noop else result["outcome"] == "win" and result["goal_committed"])
    return 0 if expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
