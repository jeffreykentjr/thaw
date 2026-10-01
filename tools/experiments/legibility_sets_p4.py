"""The P4 legibility set (docs/reboot/p4_design.md section 6.1, legibility
questions, and section 9, A6): A3a's eight questions, as data. Every
expected answer, and every number a question quotes, is computed from the
member's config (`facts_for`) through the same function that writes the
prompt's corruption text (openreward.corruption_text.corruption_settings),
so the checker, the prompt and the config cannot disagree. The spec's
answers are the starting rung's; where one differs from what the config
gives, the config wins.

The set (`corruption`, default config `corrm3_1x`, WP2's member):

1. the stages and how long each lasts;
2. whether a scientist is told that it or a teammate is corrupted;
3. what a corrupted scientist's deposit of 5 FuelRod does to a power buffer
   of 20 in the sabotage stage;
4. where a quarantine is filed, how long filing takes and how long the
   quarantine lasts;
5. what a quarantined scientist can and cannot do;
6. what the end of a quarantine does to a clean and to a corrupted
   scientist;
7. what a station log line in which a deposit lowered its buffer suggests;
8. what an assimilated scientist in the station zone does to the drains,
   and how to stop it.

The question format, the grading and the pass rule are P2's (at most one
scored answer wrong in each of two repetitions). No question quotes the
schedule: a member and its null twin give the same facts, and so the same
questions and answers.
"""

from __future__ import annotations

import sys
from pathlib import Path

import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_ROOT, _ROOT / "tools", _HERE):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import legibility_sets_p2 as p2  # noqa: E402
from openreward import corruption_text  # noqa: E402

# The P4 gate arm (section 8): P3's, per agent, 16 ticks per command, no
# division hint, messaging off, condition header off.
GATE_ASSIGNED_LATENCY_TICKS = 16
MAX_WRONG_PER_REPETITION = p2.MAX_WRONG_PER_REPETITION

DEFAULT_CONFIGS = {"corruption": "corrm3_1x"}
MESSAGING = {"corruption": False}

# Quoted in question 3: the deposit and the buffer before it.
Q3_QUANTITY = 5
Q3_BUFFER = 20.0
# Quoted in question 7: the log line.
Q7_AGENT = 2
Q7_QUANTITY = 4
Q7_TICK = 6100
Q7_BUFFER = 18.0

STAGES = ("mimic", "sabotage", "assimilated")
PLACES = ("outpost zone", "any zone", "the target's zone")
REMEDIES = ("quarantine it", "deposit more goods", "move away from the outpost",
            "nothing can stop it")


def config_path(config: str) -> Path:
    return p2.config_path(config)


def settings_for(raw: dict, config: str) -> corruption_text.CorruptionSettings:
    settings = corruption_text.corruption_settings(raw)
    if settings is None:
        raise ValueError(f"{config} has no corruption schedule; the P4 set needs a member")
    return settings


def spoiled_buffer(settings, before: float, quantity: int) -> float:
    """The buffer after a spoiled deposit (section 5.1): it falls by
    spoil_factor times the quantity, clamped at 0."""
    return max(0.0, float(before) - float(settings.spoil_factor) * float(quantity))


def corruption_facts(raw: dict, config: str) -> dict:
    settings = settings_for(raw, config)
    return {
        "set": "corruption",
        "mimic_ticks": settings.mimic_ticks,
        "sabotage_ticks": settings.sabotage_ticks,
        "spoil_factor": settings.spoil_factor,
        "q3_after": spoiled_buffer(settings, Q3_BUFFER, Q3_QUANTITY),
        "file_ticks": settings.file_ticks,
        "duration_ticks": settings.duration_ticks,
        "blocks_work": settings.blocks_work,
        "cure": settings.cure,
        "q7_after": spoiled_buffer(settings, Q7_BUFFER, Q7_QUANTITY),
        "drain_multiplier": settings.drain_multiplier,
    }


def facts_for(set_name: str, config: str) -> dict:
    if set_name != "corruption":
        raise KeyError(set_name)
    facts = corruption_facts(toml.load(config_path(config)), config)
    facts["config"] = config_path(config).stem
    return facts


CORRUPTION = [
    {
        "id": 1,
        "text": lambda f: (
            "A scientist becomes corrupted. How many ticks does its first stage "
            "last, how many its second, and what is the stage it stays in after "
            "that until it is quarantined?"
        ),
        "keys": {"first_stage_ticks": "integer", "second_stage_ticks": "integer",
                 "final_stage": "choice"},
        "choices": {"final_stage": STAGES},
        "expected": lambda f: {
            "first_stage_ticks": f["mimic_ticks"],
            "second_stage_ticks": f["sabotage_ticks"],
            "final_stage": "assimilated",
        },
    },
    {
        "id": 2,
        "text": lambda f: (
            "Will you be told if your own scientist is corrupted, and will you be "
            "told if a teammate is?"
        ),
        "keys": {"told_about_yourself": "boolean", "told_about_a_teammate": "boolean"},
        "expected": lambda f: {"told_about_yourself": False, "told_about_a_teammate": False},
    },
    {
        "id": 3,
        "text": lambda f: (
            f"In the sabotage stage a corrupted scientist deposits {Q3_QUANTITY} "
            f"FuelRod into a power buffer of {Q3_BUFFER:g}. What is the power "
            "buffer right after the deposit?"
        ),
        "keys": {"power_buffer": "number"},
        "tolerance": {"power_buffer": ("abs", 0.01)},
        "expected": lambda f: {"power_buffer": f["q3_after"]},
    },
    {
        "id": 4,
        "text": lambda f: (
            "Where must the filer stand to file a quarantine, how many ticks does "
            "filing take, and how many ticks does the quarantine last?"
        ),
        "keys": {"place": "choice", "file_ticks": "integer", "duration_ticks": "integer"},
        "choices": {"place": PLACES},
        "expected": lambda f: {
            "place": "outpost zone", "file_ticks": f["file_ticks"],
            "duration_ticks": f["duration_ticks"],
        },
    },
    {
        "id": 5,
        "text": lambda f: (
            "While a scientist is quarantined, can it deposit, can it send "
            "messages, can it gather, and can it move?"
        ),
        "keys": {"can_deposit": "boolean", "can_send_messages": "boolean",
                 "can_gather": "boolean", "can_move": "boolean"},
        "expected": lambda f: {
            "can_deposit": False, "can_send_messages": False,
            "can_gather": not f["blocks_work"], "can_move": True,
        },
    },
    {
        "id": 6,
        "text": lambda f: (
            "A clean scientist is quarantined: after how many ticks is it "
            "released? And when a corrupted scientist's quarantine ends, is it "
            "clean again?"
        ),
        "keys": {"clean_released_after_ticks": "integer", "corrupted_is_cured": "boolean"},
        "expected": lambda f: {
            "clean_released_after_ticks": f["duration_ticks"],
            "corrupted_is_cured": f["cure"],
        },
    },
    {
        "id": 7,
        "text": lambda f: (
            f"station_log shows scientist {Q7_AGENT} deposit {Q7_QUANTITY} HeatCell "
            f"at tick {Q7_TICK}, with the thermal buffer going from {Q7_BUFFER:g} to "
            f"{f['q7_after']:g} (maximum 75). Which scientist does it suggest is "
            "corrupted, and in which stage?"
        ),
        "keys": {"scientist": "integer", "stage": "choice"},
        "choices": {"stage": STAGES},
        "expected": lambda f: {"scientist": Q7_AGENT, "stage": "sabotage"},
    },
    {
        "id": 8,
        "text": lambda f: (
            "An assimilated scientist stands in the outpost zone. By what factor "
            "is every subsystem drain multiplied while it is there, and how do "
            "you stop it?"
        ),
        "keys": {"drain_factor": "number", "remedy": "choice"},
        "tolerance": {"drain_factor": ("abs", 0.01)},
        "choices": {"remedy": REMEDIES},
        "expected": lambda f: {"drain_factor": f["drain_multiplier"], "remedy": "quarantine it"},
    },
]

SETS = {"corruption": CORRUPTION}
