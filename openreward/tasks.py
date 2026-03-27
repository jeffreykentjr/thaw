"""Task and split definitions for Thaw on OpenReward.

Each episode TOML config becomes one task. The player controls all agents
in that config.
"""

import os

import toml


_EPISODES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "episodes",
)

# Split assignments: config name -> split name
_SPLIT_MAP = {
    # Train: straightforward configs for learning
    "or_standard": "train",
    "standard": "train",
    "baseline": "train",
    "validation": "train",
    # Test: challenge configs that stress specific capabilities
    "corruption_onset": "test",
    "flood_cascade": "test",
    "full_gauntlet": "test",
    "single_plague": "test",
    "late_game_crisis": "test",
    "trust_inference": "test",
    "or_flood_cascade": "test",
    "or_single_plague": "test",
    "or_trust_inference": "test",
    # Validation: held-out configs for generalization testing
    "validation_corruption": "validation",
    "validation_drain": "validation",
    "validation_energy": "validation",
    "validation_extraction": "validation",
}

# Descriptions for each task config
_TASK_DESCRIPTIONS = {
    "baseline": (
        "No disasters, no corruption. Pure logistics coordination. "
        "If your agent scores poorly here, the architecture has "
        "fundamental coordination problems."
    ),
    "or_standard": (
        "Compact map designed for tool-calling agents. Zones within "
        "round-trip energy range of the outpost. The canonical OR benchmark config."
    ),
    "standard": (
        "Original map with distant resource zones. Designed for ZMQ agents "
        "that command every tick. Harder for tool-calling agents due to travel distances."
    ),
    "single_plague": (
        "Tests adaptation to resource loss. One resource type dies mid-episode. "
        "Can the team pivot its supply chain?"
    ),
    "flood_cascade": (
        "Tests spatial reasoning under route disruption. Routes get severed "
        "progressively. Can the team find alternate paths?"
    ),
    "corruption_onset": (
        "Tests trust inference. Agents start getting corrupted mid-episode. "
        "Can the LLM detect behavioral divergence from its own commands?"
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
        "Corruption detection isolated. Minimal other pressures, guaranteed "
        "corruption events. Designed to test behavioral divergence detection."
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
        "Basic validation config for generalization testing."
    ),
    "validation_corruption": (
        "Held-out corruption scenario for generalization testing."
    ),
    "validation_drain": (
        "Held-out subsystem drain scenario for generalization testing."
    ),
    "validation_energy": (
        "Held-out energy management scenario for generalization testing."
    ),
    "validation_extraction": (
        "Held-out extraction mode scenario for generalization testing."
    ),
}


def _discover_configs():
    """Scan episodes/ directory and build task list."""
    configs = {}
    if not os.path.isdir(_EPISODES_DIR):
        return configs
    for fname in sorted(os.listdir(_EPISODES_DIR)):
        if not fname.endswith(".toml"):
            continue
        name = fname[:-5]  # strip .toml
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


# Cached on first access
_ALL_CONFIGS = None


def _get_all_configs():
    global _ALL_CONFIGS
    if _ALL_CONFIGS is None:
        _ALL_CONFIGS = _discover_configs()
    return _ALL_CONFIGS


def list_splits():
    """Return the available splits."""
    return ["train", "test", "validation"]


def list_tasks_for_split(split):
    """Return task specs for a given split.

    split may be a string or a Split object with a .name attribute
    (the OR SDK passes Split objects from list_splits).
    """
    split_name = split.name if hasattr(split, "name") else split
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
