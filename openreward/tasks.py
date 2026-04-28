"""Task and split definitions for Thaw on OpenReward.

Standard splits expose the raw episode configs.
Synthetic splits expose the fixed 2x2 evaluation conditions and the
validation-only RL conditions needed for the extended experiments.
"""

import os

import toml


_EPISODES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "episodes",
)

# Split assignments: config name -> split name.
# Only route_phased and route_interconnected are exposed; legacy configs
# (or_standard, validation, baseline, ...) live under episodes/old/ and are
# intentionally unreachable from the loader.
_SPLIT_MAP = {
    "route_interconnected": "train",
    "route_phased": "validation",
}

_TASK_DESCRIPTIONS = {
    "route_interconnected": (
        "11-zone interconnected graph with multi-type zones, mid combos that "
        "unlock at thaw 0.3, and far rich resources that unlock at thaw 0.5/0.7. "
        "4 agents, 36k ticks. The canonical compact tool-calling benchmark "
        "under the route-graph topology."
    ),
    "route_phased": (
        "7-zone Y-shaped graph with thaw-gated lower zones. 2 agents over "
        "18k ticks. Power is the binding lane and one agent is usually "
        "dedicated to power hauling. Held-out for generalization checks."
    ),
}

_CONDITION_SPECS = {
    "eval_continuous_no_sop": {
        "condition_id": "A",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 2Hz evaluation on route_interconnected with the default prompt.",
    },
    "eval_continuous_no_sop_legacy_surface": {
        "condition_id": "A_LEGACY",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "grounded_observation": False,
        "legacy_early_game_hint": True,
        "description": "Continuous 2Hz evaluation on route_interconnected with the legacy lean observation surface used by earlier successful A/B runs.",
    },
    "eval_continuous_no_sop_grounded_messaging": {
        "condition_id": "A_GROUNDED_MSG",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "grounded_observation": True,
        "legacy_early_game_hint": True,
        "description": "Continuous 2Hz evaluation on route_interconnected with grounded observations plus restored messaging cues.",
    },
    "eval_continuous_sop": {
        "condition_id": "B",
        "config": "route_interconnected",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 2Hz evaluation on route_interconnected with the SOP rulebook prompt.",
    },
    "eval_synchronous_no_sop": {
        "condition_id": "C",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on route_interconnected with the default prompt.",
    },
    "eval_synchronous_sop": {
        "condition_id": "D",
        "config": "route_interconnected",
        "prompt_variant": "sop",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on route_interconnected with the SOP rulebook prompt.",
    },
    "eval_validation_synchronous_sop": {
        "condition_id": "validation_sync_sop",
        "config": "route_phased",
        "prompt_variant": "sop",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on route_phased with the SOP rulebook prompt.",
    },
    "eval_continuous_no_sop_60hz": {
        "condition_id": "A60",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 60,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 60Hz fast-clock evaluation on route_interconnected with the default prompt.",
    },
    "rl_validation_no_sop": {
        "condition_id": "rl_vanilla",
        "config": "route_phased",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "description": "PPO training on route_phased without the SOP rulebook.",
    },
    "rl_validation_sop": {
        "condition_id": "rl_sop",
        "config": "route_phased",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "description": "PPO training on route_phased with the SOP rulebook in context.",
    },
    "eval_validation_no_sop": {
        "condition_id": "validation_eval_default",
        "config": "route_phased",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456, 789, 1337],
        "description": "Deterministic zero-shot or checkpoint evaluation on route_phased with the default prompt.",
    },
    "eval_validation_sop": {
        "condition_id": "validation_eval_sop",
        "config": "route_phased",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456, 789, 1337],
        "description": "Deterministic zero-shot or checkpoint evaluation on route_phased with the SOP prompt.",
    },
    "eval_transfer_or_standard_no_sop": {
        "condition_id": "transfer_or_standard_default",
        "config": "route_interconnected",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Deterministic transfer evaluation on route_interconnected with the default prompt.",
    },
    "eval_transfer_or_standard_sop": {
        "condition_id": "transfer_or_standard_sop",
        "config": "route_interconnected",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Deterministic transfer evaluation on route_interconnected with the SOP prompt.",
    },
}

# Cached on first access
_ALL_CONFIGS = None


def _discover_configs():
    configs = {}
    if not os.path.isdir(_EPISODES_DIR):
        return configs
    for fname in sorted(os.listdir(_EPISODES_DIR)):
        if not fname.endswith(".toml"):
            continue
        name = fname[:-5]
        path = os.path.join(_EPISODES_DIR, fname)
        try:
            with open(path) as f:
                parsed = toml.load(f)
        except Exception:
            continue
        agent_count = parsed.get("agents", {}).get("count", 4)
        mode = parsed.get("mode", "endurance")
        configs[name] = {
            "config": name,
            "agent_count": agent_count,
            "mode": mode,
            "description": _TASK_DESCRIPTIONS.get(name, ""),
            "split": _SPLIT_MAP.get(name, "test"),
        }
    return configs


def _get_all_configs():
    global _ALL_CONFIGS
    if _ALL_CONFIGS is None:
        _ALL_CONFIGS = _discover_configs()
    return _ALL_CONFIGS


def _synthetic_task(split_name, seed=None):
    spec = _CONDITION_SPECS[split_name]
    configs = _get_all_configs()
    base = configs[spec["config"]]
    task = {
        "config": spec["config"],
        "agent_count": base["agent_count"],
        "mode": base["mode"],
        "description": spec["description"],
        "condition_id": spec["condition_id"],
        "prompt_variant": spec["prompt_variant"],
        "synchronous": spec["synchronous"],
        "tick_rate": spec.get("tick_rate", 2),
    }
    for key in (
        "grounded_observation",
        "legacy_early_game_hint",
    ):
        if key in spec:
            task[key] = spec[key]
    if seed is not None:
        task["seed"] = seed
    return task


def list_splits():
    return [
        "train",
        "test",
        "validation",
        "eval_continuous_no_sop",
        "eval_continuous_no_sop_legacy_surface",
        "eval_continuous_no_sop_grounded_messaging",
        "eval_continuous_sop",
        "eval_synchronous_no_sop",
        "eval_synchronous_sop",
        "eval_validation_synchronous_sop",
        "eval_continuous_no_sop_60hz",
        "rl_validation_no_sop",
        "rl_validation_sop",
        "eval_validation_no_sop",
        "eval_validation_sop",
        "eval_transfer_or_standard_no_sop",
        "eval_transfer_or_standard_sop",
    ]


def list_split_objects(SplitCls):
    """Return Split objects for all supported raw and synthetic splits."""
    split_types = {
        "train": "train",
        "test": "test",
        "validation": "validation",
    }
    objects = []
    for name in list_splits():
        objects.append(SplitCls(name=name, type=split_types.get(name, "test")))
    return objects


def list_tasks_for_split(split):
    split_name = split.name if hasattr(split, "name") else split
    if split_name in _CONDITION_SPECS:
        spec = _CONDITION_SPECS[split_name]
        task_seeds = spec.get("task_seeds")
        if task_seeds:
            return [_synthetic_task(split_name, seed=seed) for seed in task_seeds]
        return [_synthetic_task(split_name)]

    configs = _get_all_configs()
    tasks = []
    for name, info in configs.items():
        if info["split"] == split_name:
            tasks.append({
                "config": name,
                "agent_count": info["agent_count"],
                "mode": info["mode"],
                "description": info["description"],
            })
    return tasks
