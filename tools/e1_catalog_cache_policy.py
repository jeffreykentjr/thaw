"""Fixture-specific two-scientist cache handoff using numeric catalog rows."""

from __future__ import annotations

import os
from pathlib import Path
import tempfile

import toml

from openreward.catalog_actions import FEATURE_NAMES, ITEM_TYPES, KIND_NAMES
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from tools.e1_shared_cache_handoff import build_episode, load_fixture


TASK = (
    (0, "Gather", "GeothermalOre"),
    (0, "StoreRaw", "GeothermalOre"),
    (1, "TakeRaw", "GeothermalOre"),
    (1, "Process", "GeothermalOre"),
    (1, "Deposit", "HeatCell"),
)
ITEM_COLUMN = FEATURE_NAMES.index("item_type")
DISTANCE_COLUMN = FEATURE_NAMES.index("distance")


def _choice(view: dict, kind: str, item: str) -> int | None:
    kind_code = KIND_NAMES.index(kind)
    item_code = ITEM_TYPES.index(item) + 1
    rows = [index for index, enabled in enumerate(view["candidate_mask"])
            if enabled and view["candidate_kinds"][index] == kind_code
            and view["candidate_features"][index, ITEM_COLUMN] == item_code
            and (kind != "Process" or view["candidate_recipe_codes"][index] == 0)]
    if not rows:
        return None
    return min(rows, key=lambda index: (
        float(view["candidate_features"][index, DISTANCE_COLUMN]),
        int(view["candidate_target_ids"][index]),
        int(view["candidate_slots"][index]),
    ))


def _wire_action(view: dict, index: int, kind: str) -> dict:
    """Encode only the chosen, masked public candidate for the task verifier."""
    if not view["candidate_mask"][index] or KIND_NAMES[int(view["candidate_kinds"][index])] != kind:
        raise ValueError("chosen task row is unavailable")
    target = int(view["candidate_target_ids"][index])
    slot = int(view["candidate_slots"][index])
    if kind == "Gather":
        return {kind: {"resource_node": target}}
    if kind == "StoreRaw":
        return {kind: {"slot": slot}}
    if kind == "TakeRaw":
        return {kind: {"cache_slot": slot}}
    if kind == "Process":
        return {kind: {"input_slot": slot, "station": target}}
    if kind == "Deposit":
        return {kind: {"target": target, "slot": slot}}
    raise ValueError(f"unsupported task action: {kind}")


def play(binary: Path) -> list[dict]:
    """Select one public handoff on the fixture and return verifier action rows."""
    fixture = load_fixture()
    previous_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    try:
        with tempfile.TemporaryDirectory(prefix="thaw-catalog-handoff-") as directory:
            episode = Path(directory) / "episode.toml"
            episode.write_text(toml.dumps(build_episode(fixture)))
            with ThawCatalogParallelEnv(str(episode)) as env:
                views, _ = env.reset(seed=fixture["seed"])
                actions = []
                stage = 0
                while env.agents and stage < len(TASK):
                    seat, kind, item = TASK[stage]
                    agent = f"scientist_{seat}"
                    selected = _choice(views[agent], kind, item)
                    choices = {name: 0 for name in env.agents}
                    if selected is not None:
                        actions.append({
                            "tick": int(views[agent]["tick"][0]), "seat": seat,
                            "action": _wire_action(views[agent], selected, kind),
                        })
                        choices[agent] = selected
                        stage += 1
                    elif stage in (1, 4):
                        # Keep the gather or process action active until its next offer.
                        choices[agent] = 1
                    views, _, _, _, _ = env.step(choices)
                if stage != len(TASK):
                    raise RuntimeError(f"catalog handoff stopped after {stage} of {len(TASK)} actions")
                return actions
    finally:
        if previous_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = previous_binary
