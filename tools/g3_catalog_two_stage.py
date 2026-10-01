#!/usr/bin/env python3
"""Fixture-specific numeric catalog policy for the public two-stage supply task."""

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

from openreward.catalog_actions import (  # noqa: E402
    FEATURE_NAMES, ITEM_TYPES, KIND_NAMES, RECIPE_CODES,
)
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv  # noqa: E402
from tools import g3_two_stage_recipe as task  # noqa: E402

ITEM_COLUMN = FEATURE_NAMES.index("item_type")
FUEL_CODE = RECIPE_CODES[task.FUEL_RECIPE]


def _choice(view: dict, kind: str, item: str, recipe: int = 0) -> int | None:
    """Use only the acting scientist's masked numeric candidate table."""
    kind_code = KIND_NAMES.index(kind)
    item_code = ITEM_TYPES.index(item) + 1
    rows = [index for index, enabled in enumerate(view["candidate_mask"])
            if enabled and int(view["candidate_kinds"][index]) == kind_code
            and int(view["candidate_features"][index, ITEM_COLUMN]) == item_code
            and (kind != "Process" or
                 int(view["candidate_recipe_codes"][index]) == recipe)
            and (kind != "Deposit" or int(view["candidate_target_ids"][index]) == 0)]
    return min(rows, key=lambda index: (
        int(view["candidate_target_ids"][index]),
        int(view["candidate_slots"][index]),
    )) if rows else None


def _wire_action(view: dict, index: int) -> dict:
    """Reconstruct one selected row solely for submission to the verifier."""
    if not view["candidate_mask"][index]:
        raise ValueError("selected catalog row is masked")
    kind = KIND_NAMES[int(view["candidate_kinds"][index])]
    target = int(view["candidate_target_ids"][index])
    slot = int(view["candidate_slots"][index])
    if kind == "Gather":
        return {kind: {"resource_node": target}}
    if kind == "Process":
        command = {"input_slot": slot, "station": target}
        recipe = int(view["candidate_recipe_codes"][index])
        if recipe == FUEL_CODE:
            command["recipe_id"] = task.FUEL_RECIPE
        elif recipe != 0:
            raise ValueError(f"unsupported task recipe code: {recipe}")
        return {kind: command}
    if kind == "Deposit":
        return {kind: {"target": target, "slot": slot}}
    raise ValueError(f"unsupported task candidate: {kind}")


def play(seed: int, binary: Path) -> list[dict]:
    """Select the six task actions from seat zero's live numeric catalog."""
    first_raw, first_product, _ = task.first_delivery(seed)
    sequence = (
        ("Gather", first_raw, 0),
        ("Process", first_raw, 0),
        ("Deposit", first_product, 0),
        ("Gather", "GeothermalOre", 0),
        ("Process", "GeothermalOre", FUEL_CODE),
        ("Deposit", "FuelRod", 0),
    )
    old_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        with tempfile.TemporaryDirectory(prefix="thaw-catalog-two-stage-") as directory:
            episode = Path(directory) / "episode.toml"
            episode.write_text(toml.dumps(task.build_episode(seed)))
            with ThawCatalogSeatEnv(str(episode)) as env:
                view, _ = env.reset(seed=seed)
                actions = []
                stage = 0
                while stage < len(sequence) and int(view["tick"][0]) < 20:
                    kind, item, recipe = sequence[stage]
                    selected = _choice(view, kind, item, recipe)
                    if selected is None:
                        if not view["candidate_mask"][1]:
                            raise RuntimeError("Continue is unavailable while task work is pending")
                        selected = 1  # Continue pending Gather or Process work.
                    else:
                        actions.append({
                            "tick": int(view["tick"][0]), "seat": 0,
                            "action": _wire_action(view, selected),
                        })
                        stage += 1
                    view, _, terminated, truncated, _ = env.step(selected)
                    if terminated or truncated:
                        break
                if stage != len(sequence):
                    raise RuntimeError(f"catalog completed {stage} of {len(sequence)} task actions")
                return actions
    finally:
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    actions = play(args.seed, args.sim_binary)
    result = task.verify(args.seed, actions, args.sim_binary)
    passive = task.verify(args.seed, [], args.sim_binary)
    print(json.dumps({"catalog": result, "passive_control": passive,
                      "actions": actions}, sort_keys=True))
    return 0 if result["status"] == "accepted" and passive["status"] == "rejected" else 1


if __name__ == "__main__":
    raise SystemExit(main())
