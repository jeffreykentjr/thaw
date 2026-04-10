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

# Split assignments: config name -> split name
_SPLIT_MAP = {
    "or_standard": "train",
    "standard": "train",
    "baseline": "train",
    "validation": "train",
    "corruption_onset": "test",
    "flood_cascade": "test",
    "full_gauntlet": "test",
    "single_plague": "test",
    "late_game_crisis": "test",
    "trust_inference": "test",
    "or_flood_cascade": "test",
    "or_single_plague": "test",
    "or_trust_inference": "test",
    "validation_corruption": "validation",
    "validation_drain": "validation",
    "validation_energy": "validation",
    "validation_extraction": "validation",
}

_TASK_DESCRIPTIONS = {
    "baseline": (
        "No disasters, no corruption. Controlled large-map logistics "
        "baseline with real sustainment pressure. If your agent scores "
        "poorly here, the architecture has fundamental coordination problems."
    ),
    "or_standard": (
        "Compact map designed for tool-calling agents. The canonical OR "
        "benchmark config, tuned to require sustained thermal, power, and biofilter work."
    ),
    "standard": (
        "Original large-map endurance config with scheduled disasters and "
        "forced sustainment. Designed for ZMQ agents that command every tick."
    ),
    "single_plague": (
        "Tests adaptation to resource loss under real sustainment pressure. "
        "A cryo-crystal plague forces a post-plague power pivot."
    ),
    "flood_cascade": (
        "Tests spatial reasoning under route disruption. Progressive floods "
        "cut routes and force the supply chain to consolidate onto surviving lanes."
    ),
    "corruption_onset": (
        "Tests trust inference under active sustainment pressure. Agents start "
        "getting corrupted while still needing to keep core subsystems supplied."
    ),
    "late_game_crisis": (
        "Compound late-game pressure: scarce crystals, active biosphere, "
        "corruption risk on xenoflora gathering."
    ),
    "full_gauntlet": (
        "Everything at once. The stress test. Multiple disaster types, "
        "high corruption pressure, route disruption."
    ),
    "trust_inference": (
        "Corruption detection under sustained logistics pressure. Guaranteed "
        "corruption events while the team still has to keep the outpost running."
    ),
    "or_flood_cascade": (
        "Compact map with progressive route severance. Three floods cut routes "
        "at ticks 500, 1000, 1500. Tests spatial adaptation on a small map."
    ),
    "or_single_plague": (
        "Compact map with a cryo crystal plague at tick 500. Tests supply chain "
        "pivoting when a key resource is destroyed on a small map."
    ),
    "or_trust_inference": (
        "Compact map with aggressive corruption onset. Zone 1 starts thawed "
        "with a biosphere surge. Tests corruption detection on a small map."
    ),
    "validation": (
        "Held-out compact endurance sanity check for generalization testing. "
        "Still requires real gather/process/deposit work."
    ),
    "validation_corruption": (
        "Held-out corruption scenario for generalization testing, with "
        "corruption pressure happening during active sustainment."
    ),
    "validation_drain": (
        "Held-out subsystem sustainment boundary. Still exercises drain pressure, "
        "but is tuned to remain statically feasible."
    ),
    "validation_energy": (
        "Held-out energy management scenario for generalization testing. "
        "Agents can exhaust themselves while thermal hauling is still required."
    ),
    "validation_extraction": (
        "Held-out extraction-mode coupling check. Deadline and quotas are small "
        "enough to stay feasible while still exercising joint scheduling."
    ),
}

_CONDITION_SPECS = {
    "eval_continuous_no_sop": {
        "condition_id": "A",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 2Hz evaluation on or_standard with the default prompt.",
    },
    "eval_continuous_no_sop_legacy_surface": {
        "condition_id": "A_LEGACY",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "grounded_observation": False,
        "include_send_message_in_observation": True,
        "legacy_early_game_hint": True,
        "description": "Continuous 2Hz evaluation on or_standard with the legacy lean observation surface used by earlier successful A/B runs.",
    },
    "eval_continuous_no_sop_grounded_messaging": {
        "condition_id": "A_GROUNDED_MSG",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "grounded_observation": True,
        "include_send_message_in_observation": True,
        "legacy_early_game_hint": True,
        "description": "Continuous 2Hz evaluation on or_standard with grounded observations plus restored messaging cues.",
    },
    "eval_continuous_sop": {
        "condition_id": "B",
        "config": "or_standard",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 2Hz evaluation on or_standard with the SOP rulebook prompt.",
    },
    "eval_synchronous_no_sop": {
        "condition_id": "C",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on or_standard with the default prompt.",
    },
    "eval_synchronous_sop": {
        "condition_id": "D",
        "config": "or_standard",
        "prompt_variant": "sop",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on or_standard with the SOP rulebook prompt.",
    },
    "eval_validation_synchronous_sop": {
        "condition_id": "validation_sync_sop",
        "config": "validation",
        "prompt_variant": "sop",
        "synchronous": True,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Manual-step synchronous evaluation on validation with the SOP rulebook prompt.",
    },
    "eval_continuous_no_sop_60hz": {
        "condition_id": "A60",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 60,
        "task_seeds": [42, 123, 456],
        "description": "Continuous 60Hz fast-clock evaluation on or_standard with the default prompt.",
    },
    "rl_validation_no_sop": {
        "condition_id": "rl_vanilla",
        "config": "validation",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "description": "Validation-only PPO training without the SOP rulebook.",
    },
    "rl_validation_sop": {
        "condition_id": "rl_sop",
        "config": "validation",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "description": "Validation-only PPO training with the SOP rulebook in context.",
    },
    "eval_validation_no_sop": {
        "condition_id": "validation_eval_default",
        "config": "validation",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456, 789, 1337],
        "description": "Deterministic zero-shot or checkpoint evaluation on validation with the default prompt.",
    },
    "eval_validation_sop": {
        "condition_id": "validation_eval_sop",
        "config": "validation",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456, 789, 1337],
        "description": "Deterministic zero-shot or checkpoint evaluation on validation with the SOP prompt.",
    },
    "eval_transfer_or_standard_no_sop": {
        "condition_id": "transfer_or_standard_default",
        "config": "or_standard",
        "prompt_variant": "default",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Deterministic transfer evaluation on or_standard with the default prompt.",
    },
    "eval_transfer_or_standard_sop": {
        "condition_id": "transfer_or_standard_sop",
        "config": "or_standard",
        "prompt_variant": "sop",
        "synchronous": False,
        "tick_rate": 2,
        "task_seeds": [42, 123, 456],
        "description": "Deterministic transfer evaluation on or_standard with the SOP prompt.",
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
        "include_send_message_in_observation",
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
