#!/usr/bin/env python3
"""Generate and verify bounded, provisional E2 research graphs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tomllib

import toml

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ("heat_cell", "fuel_rod")
CHOICE_ITEMS = (*ITEMS, "filter_compound")
SUBSYSTEMS = ("thermal", "power", "biofilter")
CONFIG_FIELDS = {"schema_version", "id", "split", "source_episode", "depth",
                 "branching", "prerequisites_per_node", "drain_multiplier",
                 "public_smoke_seeds"}
OPTIONAL_CONFIG_FIELDS = {"choice_level"}


class GeneratorError(ValueError):
    """A generator configuration, graph or witness is invalid."""


def _canonical(data: dict) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _source_path(value: str) -> Path:
    if not isinstance(value, str) or not value:
        raise GeneratorError("source_episode needs a repository-relative path")
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise GeneratorError(f"source_episode is missing or outside repository: {value}")
    return path


def load_config(path: Path) -> dict:
    data = json.loads(path.read_text())
    if (not isinstance(data, dict)
            or set(data) not in (CONFIG_FIELDS, CONFIG_FIELDS | OPTIONAL_CONFIG_FIELDS)):
        raise GeneratorError("generator config has missing or unknown fields")
    data.setdefault("choice_level", None)
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise GeneratorError("generator config schema_version must be 1")
    if not isinstance(data["id"], str) or not re.fullmatch(r"tech_[a-z0-9_]+_v1", data["id"]):
        raise GeneratorError("generator config id must be tech_<name>_v1")
    if data["split"] not in ("train", "held_out"):
        raise GeneratorError("generator split must be train or held_out")
    if (data["split"] == "train") != ("train" in data["id"]):
        raise GeneratorError("generator id and split disagree")
    smoke_seeds = data["public_smoke_seeds"]
    if (not isinstance(smoke_seeds, list)
            or any(type(seed) is not int or not 0 <= seed <= 2**63 - 1
                   for seed in smoke_seeds)
            or len(smoke_seeds) != len(set(smoke_seeds))
            or (data["split"] == "train" and smoke_seeds)
            or (data["split"] == "held_out" and not smoke_seeds)):
        raise GeneratorError("public_smoke_seeds needs distinct held-out TOML i64 seeds")
    _source_path(data["source_episode"])
    for key, cap in (("depth", 5), ("branching", 3),
                     ("prerequisites_per_node", 3)):
        value = data[key]
        if type(value) is not int or not 1 <= value <= cap:
            raise GeneratorError(f"{key} must be an integer from 1 to {cap}")
    value = data["drain_multiplier"]
    if type(value) not in (int, float) or not 0 < value <= 1:
        raise GeneratorError("drain_multiplier must be finite and in (0, 1]")
    if data["source_episode"] != "episodes/tech_choice_dev.toml":
        raise GeneratorError("first G1 slice requires E2 tech_choice_dev source")
    choice_level = data["choice_level"]
    if (choice_level is not None and
            (type(choice_level) is not int or not 1 <= choice_level < data["depth"])):
        raise GeneratorError("choice_level must be null or a level before the final level")
    if choice_level is not None and data["prerequisites_per_node"] != 1:
        raise GeneratorError("choice graphs need one prerequisite per node so branches stay playable")
    if choice_level is not None and data["branching"] < 2:
        raise GeneratorError("choice graphs need at least two nodes per level")
    return data


def _rank(seed: int, config_id: str, node: str, purpose: str, value: str) -> bytes:
    return hashlib.sha256(
        f"g1-v1:{seed}:{config_id}:{node}:{purpose}:{value}".encode()).digest()


def generate_tree(config: dict, seed: int) -> dict:
    if type(seed) is not int or not 0 <= seed <= 2**63 - 1:
        raise GeneratorError("seed must be a nonnegative TOML i64")
    nodes = [{"id": "survey", "prerequisites": [], "trigger": {"type": "start"}}]
    previous = ["survey"]
    for level in range(1, config["depth"] + 1):
        current = []
        for index in range(config["branching"]):
            node_id = f"r{level}_{index}"
            if config["choice_level"] is not None and level > config["choice_level"]:
                # Carry every exclusive route forward instead of allowing the
                # seeded parent draw to strand one choice without a goal.
                prerequisites = [previous[index % len(previous)]]
            elif level == config["choice_level"]:
                # Give every exclusive option the same reachable prerequisite.
                # A deposit that completes it cannot also commit a choice:
                # the simulator reads prerequisites from before the deposit.
                prerequisites = [previous[0]]
            else:
                ranked = sorted(previous, key=lambda parent: _rank(
                    seed, config["id"], node_id, "prerequisite", parent))
                prerequisites = ranked[:min(config["prerequisites_per_node"], len(previous))]
            item = ITEMS[int.from_bytes(_rank(seed, config["id"], node_id,
                                               "item", "")[:8], "big") % len(ITEMS)]
            if level == config["choice_level"]:
                candidates = ITEMS if config["branching"] == 2 else CHOICE_ITEMS
                item = sorted(candidates, key=lambda value: _rank(
                    seed, config["id"], f"r{level}_choice", "choice_item", value))[index]
            subsystem = SUBSYSTEMS[int.from_bytes(_rank(seed, config["id"], node_id,
                                                        "effect", "")[:8], "big")
                                       % len(SUBSYSTEMS)]
            nodes.append({"id": node_id, "prerequisites": sorted(prerequisites),
                          "trigger": {"type": "station_deposit", "item": item},
                          "effect": {"type": "drain_multiplier",
                                     "subsystem": subsystem,
                                     "multiplier": float(config["drain_multiplier"])}})
            if level == config["choice_level"]:
                nodes[-1]["choice_group"] = f"research_level_{level}"
            current.append(node_id)
        previous = current
    return {"schema_version": 1, "nodes": nodes}


def validate_tree(tree: dict) -> None:
    if not isinstance(tree, dict) or set(tree) != {"schema_version", "nodes"} \
            or type(tree["schema_version"]) is not int or tree["schema_version"] != 1 \
            or not isinstance(tree["nodes"], list):
        raise GeneratorError("tech graph needs schema_version 1 and nodes")
    nodes = tree["nodes"]
    if len(nodes) < 2 or nodes[0] != {"id": "survey", "prerequisites": [],
                                      "trigger": {"type": "start"}}:
        raise GeneratorError("tech graph needs survey and at least one research node")
    seen = {"survey"}
    for node in nodes[1:]:
        if (not isinstance(node, dict)
                or set(node) not in ({"id", "prerequisites", "trigger", "effect"},
                                    {"id", "prerequisites", "trigger", "effect", "choice_group"})):
            raise GeneratorError("tech node has missing or unknown fields")
        name = node["id"]
        if not isinstance(name, str) or not re.fullmatch(r"r[1-5]_[0-2]", name) or name in seen:
            raise GeneratorError(f"tech node has duplicate or invalid id {name!r}")
        prerequisites = node["prerequisites"]
        if (not isinstance(prerequisites, list) or not prerequisites
                or any(not isinstance(parent, str) for parent in prerequisites)
                or len(set(prerequisites)) != len(prerequisites)
                or any(parent not in seen for parent in prerequisites)):
            raise GeneratorError(f"tech node {name} has missing, duplicate or forward prerequisite")
        trigger = node["trigger"]
        if not isinstance(trigger, dict) or trigger.get("type") != "station_deposit" \
                or trigger.get("item") not in CHOICE_ITEMS \
                or set(trigger) != {"type", "item"}:
            raise GeneratorError(f"tech node {name} has unsupported trigger")
        effect = node["effect"]
        if not isinstance(effect, dict) or effect.get("type") != "drain_multiplier" \
                or effect.get("subsystem") not in SUBSYSTEMS \
                or type(effect.get("multiplier")) not in (int, float) \
                or not 0 < effect["multiplier"] <= 1 \
                or set(effect) != {"type", "subsystem", "multiplier"}:
            raise GeneratorError(f"tech node {name} has unsupported effect")
        if "choice_group" in node and (not isinstance(node["choice_group"], str)
                                         or not node["choice_group"]):
            raise GeneratorError(f"tech node {name} has an invalid choice group")
        seen.add(name)


def _deposit(tree: dict, unlocked: set[str], item: str,
             choices: dict[str, str]) -> list[str]:
    before = set(unlocked)
    committed = []
    for node in tree["nodes"]:
        if (node["id"] not in unlocked
                and node["trigger"].get("type") == "station_deposit"
                and node["trigger"]["item"] == item
                and all(parent in before for parent in node["prerequisites"])
                and ("choice_group" not in node
                     or node["choice_group"] not in choices)):
            unlocked.add(node["id"])
            if "choice_group" in node:
                choices[node["choice_group"]] = node["id"]
            committed.append(node["id"])
    return committed


def make_witness(tree: dict, goal_nodes: list[str] | None = None,
                 goal_mode: str = "all") -> dict:
    validate_tree(tree)
    unlocked = {"survey"}
    deposits = []
    choices: dict[str, str] = {}
    target = set(goal_nodes or [node["id"] for node in tree["nodes"][1:]])
    known = {node["id"] for node in tree["nodes"]}
    if goal_mode not in ("all", "any"):
        raise GeneratorError("research goal mode must be all or any")
    if not target or not target <= known:
        raise GeneratorError("research goal references no nodes or unknown nodes")
    # A breadth-first search finds the shortest legal sequence of item deposits.
    # It models the simulator's rule that prerequisites are read before a
    # deposit and that the first member committed fixes its choice group.
    from collections import deque

    queue = deque([(unlocked, choices, deposits)])
    visited = set()
    solution = None
    while queue:
        current, selected, plan = queue.popleft()
        state_key = (frozenset(current), tuple(sorted(selected.items())))
        if state_key in visited:
            continue
        visited.add(state_key)
        if ((target <= current) if goal_mode == "all" else bool(target & current)):
            solution = (current, plan)
            break
        for item in CHOICE_ITEMS:
            next_unlocked = set(current)
            next_choices = dict(selected)
            committed = _deposit(tree, next_unlocked, item, next_choices)
            if committed:
                queue.append((next_unlocked, next_choices,
                              plan + [{"item": item, "committed": committed}]))
    if solution is None:
        raise GeneratorError("no legal deposit sequence reaches a research goal")
    unlocked, deposits = solution
    witness = {"schema_version": 1, "kind": "abstract_tech_goal",
                "assumptions": ["successful_station_deposits_available"],
                "tree_sha256": _sha(_canonical(tree)), "deposits": deposits,
               "goal_mode": goal_mode,
               "goal_nodes": sorted(target),
               "goal_unlocked": sorted(target & unlocked)}
    verify_witness(tree, witness, goal_nodes, goal_mode)
    return witness


def verify_witness(tree: dict, witness: dict,
                   goal_nodes: list[str] | None = None,
                   goal_mode: str | None = None) -> None:
    validate_tree(tree)
    if (not isinstance(witness, dict) or set(witness) != {
            "schema_version", "kind", "assumptions", "tree_sha256", "deposits",
            "goal_nodes", "goal_mode", "goal_unlocked"}
            or type(witness["schema_version"]) is not int
            or witness["schema_version"] != 1
            or witness["kind"] != "abstract_tech_goal"
            or witness["assumptions"] != ["successful_station_deposits_available"]
            or witness["tree_sha256"] != _sha(_canonical(tree))
            or not isinstance(witness["deposits"], list)):
        raise GeneratorError("tech witness schema or tree hash differs")
    unlocked = {"survey"}
    choices: dict[str, str] = {}
    for step, deposit in enumerate(witness["deposits"]):
        if (not isinstance(deposit, dict) or set(deposit) != {"item", "committed"}
                or deposit["item"] not in CHOICE_ITEMS):
            raise GeneratorError(f"tech witness deposit {step} is invalid")
        committed = _deposit(tree, unlocked, deposit["item"], choices)
        if not committed or committed != deposit["committed"]:
            raise GeneratorError(f"tech witness deposit {step} commitment differs")
    expected_goals = sorted(witness["goal_nodes"] if goal_nodes is None else goal_nodes)
    expected_mode = witness["goal_mode"] if goal_mode is None else goal_mode
    goal_mode = witness["goal_mode"]
    completed = set(expected_goals) <= unlocked if goal_mode == "all" else bool(
        set(expected_goals) & unlocked)
    if (goal_mode not in ("all", "any")
            or goal_mode != expected_mode
            or witness["goal_nodes"] != expected_goals
            or witness["goal_unlocked"] != sorted(set(expected_goals) & unlocked)
            or not completed):
        raise GeneratorError("tech witness does not unlock a required research goal")


def generate(config_path: Path, seed: int, out_dir: Path) -> dict:
    config = load_config(config_path)
    if config["split"] == "held_out" and out_dir.resolve().is_relative_to(ROOT):
        raise GeneratorError("held-out samples must be written outside the repository")
    tree = generate_tree(config, seed)
    choice_level = config["choice_level"]
    if choice_level is None:
        goal_nodes = [node["id"] for node in tree["nodes"][1:]]
    else:
        goal_nodes = [node["id"] for node in tree["nodes"]
                      if node["id"].startswith(f"r{config['depth']}_")]
    goal_mode = "all" if choice_level is None else "any"
    witness = make_witness(tree, goal_nodes, goal_mode)
    source = _source_path(config["source_episode"])
    episode = tomllib.loads(source.read_text())
    episode["seed"] = seed
    episode["tech_tree"] = tree
    episode["mode"] = "scenario"
    if choice_level is None:
        criterion = {"type": "complete_research", "node_ids": goal_nodes}
    else:
        criterion = {"type": "complete_any_research", "node_ids": goal_nodes}
    episode["scenario"] = {"success_criteria": [criterion]}
    out_dir.mkdir(parents=True, exist_ok=True)
    episode_path = out_dir / "episode.toml"
    witness_path = out_dir / "witness.json"
    episode_bytes = toml.dumps(episode).encode()
    witness_bytes = (json.dumps(witness, indent=2) + "\n").encode()
    episode_path.write_bytes(episode_bytes)
    witness_path.write_bytes(witness_bytes)
    report = {
        "schema_version": 1, "status": "generated_unadmitted",
        "benchmark_admitted": False,
        "heldout_evaluation_eligible": False,
        "seed_exclusion_reason": (
            "public_smoke_fixture" if config["split"] == "held_out"
            and seed in config["public_smoke_seeds"] else None
        ),
        "solvability_scope": "abstract_tech_unlock_under_successful_station_deposits",
        "generator_id": config["id"], "split": config["split"], "seed": seed,
        "depth": config["depth"], "branching": config["branching"],
        "node_count": len(tree["nodes"]), "abstract_deposits": len(witness["deposits"]),
        "generator_config_sha256": _sha(config_path.read_bytes()),
        "generator_source_sha256": _sha(Path(__file__).read_bytes()),
        "source_episode_sha256": _sha(source.read_bytes()),
        "tree_sha256": _sha(_canonical(tree)),
        "episode_sha256": _sha(episode_bytes),
        "witness_sha256": _sha(witness_bytes),
        "episode": str(episode_path), "witness": str(witness_path),
    }
    (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    make = subparsers.add_parser("generate")
    make.add_argument("--config", type=Path, required=True)
    make.add_argument("--seed", type=int, required=True)
    make.add_argument("--out-dir", type=Path, required=True)
    check = subparsers.add_parser("verify")
    check.add_argument("--episode", type=Path, required=True)
    check.add_argument("--witness", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "generate":
            report = generate(args.config, args.seed, args.out_dir)
        else:
            episode = tomllib.loads(args.episode.read_text())
            witness = json.loads(args.witness.read_text())
            criteria = episode.get("scenario", {}).get("success_criteria", [])
            if len(criteria) != 1 or criteria[0].get("type") not in (
                    "complete_research", "complete_any_research"):
                raise GeneratorError("episode needs one supported research goal")
            criterion = criteria[0]
            goal_mode = "any" if criterion["type"] == "complete_any_research" else "all"
            verify_witness(episode["tech_tree"], witness,
                           criterion.get("node_ids"), goal_mode)
            report = {"schema_version": 1, "status": "abstract_witness_valid",
                      "solvability_scope": "abstract_tech_unlock_under_successful_station_deposits",
                      "tree_sha256": _sha(_canonical(episode["tech_tree"]))}
    except (GeneratorError, OSError, ValueError, json.JSONDecodeError,
            tomllib.TOMLDecodeError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
