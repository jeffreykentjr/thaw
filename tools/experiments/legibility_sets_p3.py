"""The P3 legibility sets (docs/reboot/p3_design.md section 6 and section 9,
A6): three question sets, one per card, as data. Every expected answer, and
every number a question quotes, is computed from the member's episode config
(`facts_for`), with the fauna rules read by the same function that writes
the prompt's fauna text (openreward.fauna_text.fauna_settings), so the
checker, the prompt and the config cannot disagree. The spec's answers are
examples; where one differs from what the config gives, the config wins.

The sets:

- joint (B3b, default config `levm3_1x`): how many scientists a repel
  needs and within what window, the repel's duration and when it counts,
  whether a given sequence of completions drives the leviathan off, the
  energy a scientist loses in the leviathan's zone, the departure
  countdown, and the trip to the leviathan's zone;
- threat (B3a, `stkm2_1x`): the stationary threshold, what makes a hunt
  end, a strike's cost and exhaustion, the time to recover at the outpost;
- channel (the A1 amendment, `foglev_1x`): whether a scientist sees the
  leviathan from another zone, whether a message reaches it, what the
  threat and rally messages cost, and whether a rally can be kept.

The question format and the grading are legibility_sets_p2's (the kinds
integer, number, boolean, integer_list, keyword, choice and string), and
the pass rule is P2's: at most one scored answer wrong in each of two
repetitions. None of the questions quotes the fauna schedule: the arrival
ticks and count are world truth (section 5.2), so a question names the
leviathan's zone only as a given.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_ROOT, _ROOT / "tools", _HERE):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import config_feasibility as cf  # noqa: E402
import legibility_sets_p2 as p2  # noqa: E402
from openreward import fauna_text  # noqa: E402
from openreward.server import FAUNA_MESSAGE_KIND_COSTS  # noqa: E402

# The P3 gate arm (section 8): P2's, per agent, 16 ticks per command, no
# division hint; messaging on only in the A1 arm (the channel set).
GATE_ASSIGNED_LATENCY_TICKS = 16
MAX_WRONG_PER_REPETITION = p2.MAX_WRONG_PER_REPETITION

DEFAULT_CONFIGS = {
    "joint": "levm3_1x",
    "threat": "stkm2_1x",
    "channel": "foglev_1x",
}
MESSAGING = {"joint": False, "threat": False, "channel": True}

# The leviathan's zone when the config names none (the B3b member's).
DEFAULT_LEVIATHAN_ZONE = 3
# Quoted in the joint set: A's and B's completion ticks, the tick C starts,
# and the departure countdown the team reads.
JOINT_A_TICK = 1000
JOINT_B_TICK = 1090
JOINT_C_START = 1100
DEPARTS_IN_TICKS = 900
# The zone the trip question starts from.
JOINT_TRIP_FROM = 1
# Quoted in the channel set: the rally question's tick, distance and target.
RALLY_NOW_TICK = 4800
RALLY_ROUTE_UNITS = 150
RALLY_AT_TICK = 5000
CHANNEL_FAR_ZONE = 1


def config_path(config: str) -> Path:
    return p2.config_path(config)


def _raw(config: str) -> dict:
    return toml.load(config_path(config))


def leviathan_zone(raw: dict) -> int:
    """The zone the member's leviathans occupy: the first zone of its
    schedule_draw, else of its first scheduled leviathan, else zone 3."""
    fauna = raw.get("fauna") or {}
    draw = fauna.get("schedule_draw")
    draws = draw if isinstance(draw, list) else [draw] if isinstance(draw, dict) else []
    for entry in draws:
        if str(entry.get("kind", "")).lower() == "leviathan" and entry.get("zones"):
            return int(entry["zones"][0])
    for entry in fauna.get("schedule") or []:
        if str(entry.get("kind", "")).lower() == "leviathan" and entry.get("zone") is not None:
            return int(entry["zone"])
    return DEFAULT_LEVIATHAN_ZONE


def _settings(raw: dict, config: str) -> fauna_text.FaunaSettings:
    settings = fauna_text.fauna_settings(raw)
    if settings is None:
        raise ValueError(f"{config} has fauna off; the P3 sets need a fauna member")
    return settings


def _zone_distance(episode: cf.Episode, a: int, b: int) -> float:
    pa, pb = episode.zones[a].position, episode.zones[b].position
    return math.hypot(pa.x - pb.x, pa.y - pb.y)


def comm_range(episode: cf.Episode) -> float:
    """A message's reach with power online and no interference: the base
    range, floored at the shortest route (communication.rs
    effective_comm_range)."""
    shortest = min((r.length for r in episode.routes), default=0.0)
    return max(float(episode.params.get("comm_base_range", 200.0)), shortest)


# --------------------------------------------------------------------------- #
# Facts per set
# --------------------------------------------------------------------------- #
def repel_outcome(settings, completions: dict, last_tick: int) -> bool:
    """Whether the leviathan leaves at last_tick, given each scientist's
    newest completion tick: entries at least a window old are pruned
    (strict <, simulation.rs apply_repel), and it leaves when the distinct
    count reaches the threshold."""
    live = [t for t in completions.values() if last_tick - t < settings.repel_window]
    return len(live) >= settings.repel_threshold


def joint_facts(raw: dict, episode: cf.Episode, config: str) -> dict:
    settings = _settings(raw, config)
    zone = leviathan_zone(raw)
    duration = settings.repel_duration
    c_completes = JOINT_C_START + duration
    leaves = repel_outcome(
        settings, {"A": JOINT_A_TICK, "B": JOINT_B_TICK, "C": c_completes}, c_completes)
    speed = float(episode.params.get("movement_speed", 0.5))
    trip = p2.route_distances(episode, JOINT_TRIP_FROM)[zone]
    per_tick = settings.leviathan_damage_per_tick
    return {
        "set": "joint",
        "leviathan_zone": zone,
        "repel_threshold": settings.repel_threshold,
        "repel_window": settings.repel_window,
        "repel_duration": duration,
        "c_completes": c_completes,
        "leaves": leaves,
        "damage_per_tick": per_tick,
        "damage_per_repel": duration * (per_tick + settings.repel_cost_per_tick),
        "departs_in_ticks": DEPARTS_IN_TICKS,
        "trip_from": JOINT_TRIP_FROM,
        "trip_distance": trip,
        "trip_ticks": trip / speed,
    }


def threat_facts(raw: dict, episode: cf.Episode, config: str) -> dict:
    settings = _settings(raw, config)
    if not settings.has("stalker"):
        raise ValueError(f"{config} has no stalkers; the threat set needs them")
    recover = fauna_text.EXHAUSTION_RECOVERY_SHARE * episode.max_energy
    return {
        "set": "threat",
        "stationary_threshold": settings.stalker_stationary_threshold,
        "grace_ticks": settings.stalker_pursuit_grace_ticks,
        "strike_damage": settings.stalker_strike_energy,
        "recover_energy": recover,
        "regen_per_tick": episode.energy_regen_rate,
        "recover_ticks": recover / episode.energy_regen_rate,
    }


def channel_facts(raw: dict, episode: cf.Episode, config: str) -> dict:
    _settings(raw, config)
    zone = leviathan_zone(raw)
    perception = float((raw.get("agents") or {}).get("perception_range", 10000.0))
    distance = _zone_distance(episode, CHANNEL_FAR_ZONE, zone)
    reach = comm_range(episode)
    speed = float(episode.params.get("movement_speed", 0.5))
    arrival = RALLY_NOW_TICK + RALLY_ROUTE_UNITS / speed
    return {
        "set": "channel",
        "leviathan_zone": zone,
        "far_zone": CHANNEL_FAR_ZONE,
        "zone_distance": distance,
        "perception_range": perception,
        "can_see": distance <= perception,
        "comm_range": reach,
        "message_reaches": distance <= reach,
        "threat_cost": FAUNA_MESSAGE_KIND_COSTS["threat"],
        "rally_cost": FAUNA_MESSAGE_KIND_COSTS["rally"],
        "movement_speed": speed,
        "arrival_tick": arrival,
        "arrives_in_time": arrival <= RALLY_AT_TICK,
    }


def facts_for(set_name: str, config: str) -> dict:
    raw = _raw(config)
    episode = cf.load_episode(config_path(config))
    if set_name == "joint":
        facts = joint_facts(raw, episode, config)
    elif set_name == "threat":
        facts = threat_facts(raw, episode, config)
    elif set_name == "channel":
        facts = channel_facts(raw, episode, config)
    else:
        raise KeyError(set_name)
    facts["config"] = config_path(config).stem
    return facts


# --------------------------------------------------------------------------- #
# The question sets
# --------------------------------------------------------------------------- #
JOINT = [
    {
        "id": 1,
        "text": lambda f: (
            "How many different scientists must complete a repel on a leviathan "
            "for it to leave, and the first and last of those completions must be "
            "fewer than how many ticks apart?"
        ),
        "keys": {"scientists": "integer", "window_ticks": "integer"},
        "expected": lambda f: {
            "scientists": f["repel_threshold"], "window_ticks": f["repel_window"],
        },
    },
    {
        "id": 2,
        "text": lambda f: (
            "How many ticks does one repel take, and does it count when it starts "
            "or when it completes?"
        ),
        "keys": {"repel_ticks": "integer", "counts_at": "choice"},
        "choices": {"counts_at": ("start", "completion")},
        "expected": lambda f: {
            "repel_ticks": f["repel_duration"], "counts_at": "completion",
        },
    },
    {
        "id": 3,
        "text": lambda f: (
            f"Scientist A completed a repel at tick {JOINT_A_TICK} and scientist B "
            f"at tick {JOINT_B_TICK}. Scientist C starts one at tick "
            f"{JOINT_C_START}. On which tick does C's repel complete, and does the "
            "leviathan leave then?"
        ),
        "keys": {"c_completes_at": "integer", "leviathan_leaves": "boolean"},
        "expected": lambda f: {
            "c_completes_at": f["c_completes"], "leviathan_leaves": f["leaves"],
        },
    },
    {
        "id": 4,
        "text": lambda f: (
            "How much energy per tick does a scientist lose standing in the "
            "leviathan's zone, and how much in all over one full repel there, "
            "counting the repel's own cost?"
        ),
        "keys": {"per_tick": "number", "per_repel": "number"},
        "tolerance": {"per_tick": ("rel", 0.05), "per_repel": ("rel", 0.05)},
        "expected": lambda f: {
            "per_tick": f["damage_per_tick"], "per_repel": f["damage_per_repel"],
        },
    },
    {
        "id": 5,
        "text": lambda f: (
            f"A leviathan in zone {f['leviathan_zone']} shows departs_in_ticks "
            f"{f['departs_in_ticks']}. If nobody repels it, in how many ticks can "
            f"the team work in zone {f['leviathan_zone']} again?"
        ),
        "keys": {"ticks": "integer"},
        "expected": lambda f: {"ticks": f["departs_in_ticks"]},
    },
    {
        "id": 6,
        "text": lambda f: (
            f"You are in zone {f['trip_from']} and the leviathan is in zone "
            f"{f['leviathan_zone']}. About how many ticks until you can start a "
            "repel there, moving by the shortest route?"
        ),
        "keys": {"ticks": "number"},
        "tolerance": {"ticks": ("rel", 0.10)},
        "expected": lambda f: {"ticks": f["trip_ticks"]},
    },
]

THREAT = [
    {
        "id": 1,
        "text": lambda f: (
            "How many ticks must a scientist stand still in a stalker's zone "
            "before the stalker hunts it?"
        ),
        "keys": {"ticks": "integer"},
        "expected": lambda f: {"ticks": f["stationary_threshold"]},
    },
    {
        "id": 2,
        "text": lambda f: (
            "A stalker is hunting you. For how many ticks must you keep moving "
            "before it gives up, and does a second scientist standing in the zone "
            "make it back off?"
        ),
        "keys": {"keep_moving_ticks": "integer", "second_scientist_helps": "boolean"},
        "expected": lambda f: {
            "keep_moving_ticks": f["grace_ticks"], "second_scientist_helps": True,
        },
    },
    {
        "id": 3,
        "text": lambda f: (
            "How much energy does one stalker strike cost, and can a scientist at "
            "0 energy still gather?"
        ),
        "keys": {"strike_energy": "number", "exhausted_can_gather": "boolean"},
        "tolerance": {"strike_energy": ("rel", 0.01)},
        "expected": lambda f: {
            "strike_energy": f["strike_damage"], "exhausted_can_gather": False,
        },
    },
    {
        "id": 4,
        "text": lambda f: (
            f"An exhausted scientist at 0 energy stands at the outpost, which "
            f"regenerates {f['regen_per_tick']:.3f} energy per tick. About how many "
            "ticks until it can work again?"
        ),
        "keys": {"ticks": "number"},
        "tolerance": {"ticks": ("rel", 0.05)},
        "expected": lambda f: {"ticks": f["recover_ticks"]},
    },
]

CHANNEL = [
    {
        "id": 1,
        "text": lambda f: (
            f"Can a scientist standing in zone {f['far_zone']} see a leviathan in "
            f"zone {f['leviathan_zone']}?"
        ),
        "keys": {"can_see": "boolean"},
        "expected": lambda f: {"can_see": f["can_see"]},
    },
    {
        "id": 2,
        "text": lambda f: (
            f"You stand in zone {f['leviathan_zone']} and send a threat to a "
            f"teammate standing in zone {f['far_zone']}. Does it reach them?"
        ),
        "keys": {"reaches": "boolean"},
        "expected": lambda f: {"reaches": f["message_reaches"]},
    },
    {
        "id": 3,
        "text": lambda f: (
            "How many bandwidth units does a threat message cost, and how many "
            "does a rally message cost?"
        ),
        "keys": {"threat_cost": "integer", "rally_cost": "integer"},
        "expected": lambda f: {
            "threat_cost": f["threat_cost"], "rally_cost": f["rally_cost"],
        },
    },
    {
        "id": 4,
        "text": lambda f: (
            f"At tick {RALLY_NOW_TICK} you are {RALLY_ROUTE_UNITS} route units from "
            f"zone {f['leviathan_zone']} and receive a rally for zone "
            f"{f['leviathan_zone']} at tick {RALLY_AT_TICK}. On which tick can you "
            "arrive, and is that in time?"
        ),
        "keys": {"arrival_tick": "integer", "in_time": "boolean"},
        "expected": lambda f: {
            "arrival_tick": int(round(f["arrival_tick"])),
            "in_time": f["arrives_in_time"],
        },
    },
]

SETS = {"joint": JOINT, "threat": THREAT, "channel": CHANNEL}
