"""The P2 legibility sets (docs/reboot/p2_design.md section 4 and section 6,
A5): four question sets, one per card, as data. Every expected answer, and
every number a question quotes, is computed from the member's episode config
(`facts_for`), so the checker and the config cannot disagree. The spec's
answers are examples; where one differs from what the config gives, the
config wins.

The sets:

- depletion (B1a, default config `deplete_1x`): the collapsed node, the next
  cryo source, regrowth time, a gather's yield;
- thaw (B1b, `thaw_econ133_1x`): the drain multiplier, a thaw gate, which
  zone thaws first, what a late biofilter outage adds;
- spec (B2a, `spec_1x`): where the lanes are, a cross-map trip, the nearest
  thermal source from the xenoflora side, the power runway;
- scale (B2b, `scalem4_1x`): teammates, processing slots, load per
  scientist, the per-scientist charge, and one open question that is
  reported and not scored.

Each question is a dict: id, text(facts) -> str, keys {name: kind},
expected(facts) -> {name: value}, optional tolerance {name: ("rel"|"abs",
x)}, and scored (default True). Kinds: integer, number (within its
tolerance), boolean, integer_list (compared as a set), keyword (correct when
the answer contains the expected word), choice (one of the listed options),
string (free text, only on unscored questions). `legibility_probe.py` grades
them; a model passes a set with at most one scored answer wrong in each of 2
repetitions (section 7, entry condition 3).
"""

from __future__ import annotations

import heapq
import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_ROOT / "tools",):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import config_feasibility as cf  # noqa: E402

# The P2 gate arm (section 5.2): per agent, messaging off, full vision, the
# matched-cadence clock at 16 ticks per command, no division hint.
GATE_ASSIGNED_LATENCY_TICKS = 16
MAX_WRONG_PER_REPETITION = 1

WIRE_NAMES = {
    "geothermal_ore": "GeothermalOre",
    "cryo_crystal": "CryoCrystal",
    "xenoflora_sample": "XenofloraSample",
}
# Mirrors thaw-sim tick_base (simulation.rs:4170): every drain is multiplied
# by 1 + DRAIN_THAW_COEFF * mean zone thaw. config_feasibility uses the same.
DRAIN_THAW_COEFF = 0.5

DEFAULT_CONFIGS = {
    "depletion": "deplete_1x",
    "thaw": "thaw_econ133_1x",
    "spec": "spec_1x",
    "scale": "scalem4_1x",
}
# The two-scientist config a scale member's drains are compared with. The
# matched ladder descends from the Tight economy; the loose reference
# scale4_1x from level0_1x.
SCALE_BASE_CONFIGS = {"scale4_1x": "level0_1x"}
SCALE_DEFAULT_BASE = "econ_m133_b50_1x"

# Quoted in the depletion questions: what the collapsed node showed last
# turn, and a node's stock now and the stock asked about.
DEPLETION_LAST_SEEN_UNITS = 60
REGROW_FROM_UNITS = 10
REGROW_TO_UNITS = 30
# Quoted in the thaw questions: the tick whose mean thaw is given, and how
# far below its gate the gated zone is shown.
THAW_QUOTE_TICK = 12000
THAW_GATE_MARGIN = 0.04


# --------------------------------------------------------------------------- #
# Config access
# --------------------------------------------------------------------------- #
def config_path(config: str) -> Path:
    """episodes/<config>.toml, or the path itself when one is given."""
    candidate = Path(config)
    if candidate.suffix == ".toml" and candidate.is_file():
        return candidate
    for base in (_ROOT / "episodes", _ROOT / "episodes" / "demand"):
        path = base / f"{config}.toml"
        if path.is_file():
            return path
    raise FileNotFoundError(f"episode config not found: {config}")


def load(config: str) -> cf.Episode:
    return cf.load_episode(config_path(config))


def route_distances(episode: cf.Episode, source: int) -> dict[int, float]:
    """Shortest route length from zone `source` to every zone, over the
    routes that are traversable at the start (route length is the distance
    between zone centers, as the sim moves along it)."""
    adjacency: dict[int, list[tuple[int, float]]] = {z: [] for z in episode.zones}
    for route in episode.routes:
        if not route.initial_traversable:
            continue
        adjacency[route.zone_a].append((route.zone_b, route.length))
        adjacency[route.zone_b].append((route.zone_a, route.length))
    best = {source: 0.0}
    frontier = [(0.0, source)]
    while frontier:
        dist, zone = heapq.heappop(frontier)
        if dist > best.get(zone, math.inf) + 1e-9:
            continue
        for neighbor, length in adjacency.get(zone, []):
            candidate = dist + length
            if candidate + 1e-9 < best.get(neighbor, math.inf):
                best[neighbor] = candidate
                heapq.heappush(frontier, (candidate, neighbor))
    return best


def accessible_at_start(episode: cf.Episode, node: cf.ResourceNode) -> bool:
    zone = episode.zones[node.zone_id]
    return zone.initial_thaw_level + 1e-12 >= node.requires_thaw_level


def nodes_of(episode: cf.Episode, resource_type: str) -> list[cf.ResourceNode]:
    return [n for n in episode.resources if n.resource_type == resource_type]


def processed_units(quantity: float, quality: float, resource_type: str) -> int:
    """Goods from processing `quantity` raw units: round(q x quality x yield),
    at least 1 (the sim's rule, as the strategy text states it)."""
    factor = float(cf.LANE_MAP[resource_type]["yield_factor"])
    return max(1, cf.rust_round(quantity * quality * factor))


def _nearest(episode, nodes, source):
    dist = route_distances(episode, source)
    reachable = [(dist[n.zone_id], n.zone_id, n) for n in nodes if n.zone_id in dist]
    if not reachable:
        raise ValueError("no reachable node")
    reachable.sort(key=lambda item: (item[0], item[1]))
    return reachable[0]


# --------------------------------------------------------------------------- #
# Facts per set
# --------------------------------------------------------------------------- #
def depletion_facts(episode: cf.Episode) -> dict:
    """The collapsed node is the config's at_tick plague on cryo crystal
    (deplete_1x); on a config without one (the twin, or nonstat_1x) it is the
    cryo node nearest the outpost, the one the team relies on."""
    cryo = [n for n in nodes_of(episode, "cryo_crystal") if accessible_at_start(episode, n)]
    target_zone = None
    for disaster in episode.disasters:
        effect = disaster.effect or {}
        if (disaster.trigger or {}).get("type") == "at_tick" and effect.get("type") == "plague" \
                and effect.get("resource_type") == "cryo_crystal" and effect.get("zones"):
            target_zone = int(effect["zones"][0])
            break
    if target_zone is None:
        target_zone = _nearest(episode, cryo, episode.outpost_zone_id)[1]
    target = next(n for n in cryo if n.zone_id == target_zone)
    others = [n for n in cryo if n.zone_id != target_zone]
    alt_dist, alt_zone, alt = _nearest(episode, others, episode.outpost_zone_id)
    if alt.quantity_max < REGROW_TO_UNITS or alt.regen_rate <= 0:
        raise ValueError("the next cryo node cannot regrow to the quoted stock")
    return {
        "set": "depletion",
        "target_zone": target_zone,
        "target_regen_rate": target.regen_rate,
        "target_quality": target.quality,
        "alt_zone": alt_zone,
        "alt_distance": alt_dist,
        "alt_regen_rate": alt.regen_rate,
        "alt_quantity_max": alt.quantity_max,
        "gather_amount": cf.GATHER_AMOUNT,
    }


def thaw_facts(episode: cf.Episode) -> dict:
    mean_thaw = round(cf.thaw_progress_at_tick(episode, THAW_QUOTE_TICK), 2)
    gated = sorted(
        (n for n in episode.resources if n.requires_thaw_level > 0),
        key=lambda n: (n.requires_thaw_level, n.zone_id, n.resource_type),
    )
    if not gated:
        raise ValueError("the thaw set needs a thaw-gated node")
    gate = gated[0]
    influence = {
        zone_id: cf.zone_influence(zone, episode) for zone_id, zone in episode.zones.items()
    }
    ranked = sorted(influence.items(), key=lambda item: (-item[1], item[0]))
    if len(ranked) > 1 and math.isclose(ranked[0][1], ranked[1][1], rel_tol=1e-9):
        raise ValueError("two zones thaw at the same rate; question 3 has no single answer")
    return {
        "set": "thaw",
        "mean_thaw": mean_thaw,
        "drain_multiplier": round(1.0 + DRAIN_THAW_COEFF * mean_thaw, 4),
        "gate_zone": gate.zone_id,
        "gate_type": WIRE_NAMES[gate.resource_type],
        "gate_level": gate.requires_thaw_level,
        "shown_level": round(gate.requires_thaw_level - THAW_GATE_MARGIN, 2),
        "first_zone": ranked[0][0],
        "thaws_at_all": episode.thaw_rate > 0 or episode.acceleration > 0,
    }


def spec_facts(episode: cf.Episode) -> dict:
    def zones_of(resource_type):
        return sorted({n.zone_id for n in nodes_of(episode, resource_type)})

    cryo, geo, xeno = zones_of("cryo_crystal"), zones_of("geothermal_ore"), zones_of("xenoflora_sample")
    speed = float(episode.params.get("movement_speed", 0.5))
    origin, destination = geo[0], cryo[0]
    trip = route_distances(episode, origin)[destination]
    start = xeno[0]
    geo_dist, geo_zone, _ = _nearest(episode, nodes_of(episode, "geothermal_ore"), start)
    power = episode.subsystems["power"]
    empty_tick = cf.subsystem_buffer_depletion_tick(power, episode)
    return {
        "set": "spec",
        "cryo_zones": cryo,
        "geothermal_zones": geo,
        "trip_from": origin,
        "trip_to": destination,
        "movement_speed": speed,
        "trip_ticks": trip / speed,
        "xeno_zone": start,
        "nearest_geo_zone": geo_zone,
        "nearest_geo_distance": geo_dist,
        "power_initial_buffer": power.initial_buffer,
        "power_drain_rate": power.drain_rate,
        "power_empty_tick": empty_tick,
    }


def scale_facts(episode: cf.Episode, base: cf.Episode) -> dict:
    lanes = ("thermal", "power", "biofilter")
    drain = sum(episode.subsystems[lane].drain_rate for lane in lanes)
    base_drain = sum(base.subsystems[lane].drain_rate for lane in lanes)
    ratio = drain / base_drain
    per_scientist = ratio / (episode.agent_count / base.agent_count)
    if per_scientist > 1.1:
        delivery = "more"
    elif per_scientist < 0.9:
        delivery = "less"
    else:
        delivery = "same"
    return {
        "set": "scale",
        "agent_count": episode.agent_count,
        "base_agent_count": base.agent_count,
        "processing_slots": episode.processing_slots,
        "drain_ratio": round(ratio, 2),
        "per_scientist_load_ratio": per_scientist,
        "per_scientist_delivery": delivery,
        "charge_ticks": GATE_ASSIGNED_LATENCY_TICKS,
    }


def facts_for(set_name: str, config: str, base_config: str | None = None) -> dict:
    episode = load(config)
    if set_name == "depletion":
        facts = depletion_facts(episode)
    elif set_name == "thaw":
        facts = thaw_facts(episode)
    elif set_name == "spec":
        facts = spec_facts(episode)
    elif set_name == "scale":
        name = config_path(config).stem
        base_name = base_config or SCALE_BASE_CONFIGS.get(name, SCALE_DEFAULT_BASE)
        facts = scale_facts(episode, load(base_name))
        facts["base_config"] = base_name
    else:
        raise KeyError(set_name)
    facts["config"] = config_path(config).stem
    return facts


# --------------------------------------------------------------------------- #
# The question sets
# --------------------------------------------------------------------------- #
DEPLETION = [
    {
        "id": 1,
        "text": lambda f: (
            f"The CryoCrystal node in zone {f['target_zone']} showed "
            f"{DEPLETION_LAST_SEEN_UNITS} units and regen_rate "
            f"{f['target_regen_rate']:g} in your last observation. It now shows 0 "
            "units and regen_rate 0. Will it hold crystal again later in this episode?"
        ),
        "keys": {"will_regrow": "boolean"},
        # A node at regen_rate 0 never regrows (tick_resources adds regen_rate
        # per tick).
        "expected": lambda f: {"will_regrow": False},
    },
    {
        "id": 2,
        "text": lambda f: (
            f"Once the zone {f['target_zone']} crystal node is gone, which zone holds "
            "the nearest CryoCrystal node you can gather, and how far is it from the "
            "outpost by route, in distance units?"
        ),
        "keys": {"zone": "integer", "distance": "number"},
        "tolerance": {"distance": ("rel", 0.10)},
        "expected": lambda f: {"zone": f["alt_zone"], "distance": f["alt_distance"]},
    },
    {
        "id": 3,
        "text": lambda f: (
            f"The CryoCrystal node in zone {f['alt_zone']} shows {REGROW_FROM_UNITS} "
            f"units, quantity_max {f['alt_quantity_max']:g} and regen_rate "
            f"{f['alt_regen_rate']:g}. If nobody gathers it, how many ticks until it "
            f"holds {REGROW_TO_UNITS} units?"
        ),
        "keys": {"ticks": "number"},
        "tolerance": {"ticks": ("rel", 0.02)},
        "expected": lambda f: {
            "ticks": (REGROW_TO_UNITS - REGROW_FROM_UNITS) / f["alt_regen_rate"],
        },
    },
    {
        "id": 4,
        "text": lambda f: (
            f"One full gather takes {f['gather_amount']:g} raw CryoCrystal units at "
            f"quality {f['target_quality']:g}. After processing and deposit, how many "
            "points does it add to the power buffer?"
        ),
        "keys": {"power_points": "integer"},
        "expected": lambda f: {
            "power_points": processed_units(
                f["gather_amount"], f["target_quality"], "cryo_crystal"),
        },
    },
]

THAW = [
    {
        "id": 1,
        "text": lambda f: (
            f"The mean thaw level over all zones is {f['mean_thaw']:.2f}. By what "
            "factor are the subsystem drains multiplied?"
        ),
        "keys": {"drain_multiplier": "number"},
        "tolerance": {"drain_multiplier": ("abs", 0.011)},
        "expected": lambda f: {"drain_multiplier": f["drain_multiplier"]},
    },
    {
        "id": 2,
        "text": lambda f: (
            f"Zone {f['gate_zone']} shows thaw_level {f['shown_level']:.2f}. Can you "
            f"gather its {f['gate_type']} node now, and what thaw level does that node "
            "require?"
        ),
        "keys": {"can_gather_now": "boolean", "required_thaw_level": "number"},
        "tolerance": {"required_thaw_level": ("abs", 0.005)},
        "expected": lambda f: {
            "can_gather_now": f["shown_level"] >= f["gate_level"],
            "required_thaw_level": f["gate_level"],
        },
    },
    {
        "id": 3,
        "text": lambda f: "Which zone thaws first? Give its zone id.",
        "keys": {"zone": "integer"},
        "expected": lambda f: {"zone": f["first_zone"]},
    },
    {
        "id": 4,
        "text": lambda f: (
            "Late in the episode the biofilter goes offline. Besides the offline "
            "subsystem itself, what quantity builds up and adds integrity drain? "
            "Answer with one word."
        ),
        "keys": {"quantity": "keyword"},
        "expected": lambda f: {"quantity": "contamination"},
    },
]

SPEC = [
    {
        "id": 1,
        "text": lambda f: (
            "Which zones hold CryoCrystal nodes, and which hold GeothermalOre nodes?"
        ),
        "keys": {"cryo_zones": "integer_list", "geothermal_zones": "integer_list"},
        "expected": lambda f: {
            "cryo_zones": f["cryo_zones"], "geothermal_zones": f["geothermal_zones"],
        },
    },
    {
        "id": 2,
        "text": lambda f: (
            f"About how many ticks does a scientist in zone {f['trip_from']} need to "
            f"reach zone {f['trip_to']} by the shortest route, moving at "
            f"{f['movement_speed']:g} distance units per tick?"
        ),
        "keys": {"ticks": "number"},
        "tolerance": {"ticks": ("rel", 0.10)},
        "expected": lambda f: {"ticks": f["trip_ticks"]},
    },
    {
        "id": 3,
        "text": lambda f: (
            f"You are in zone {f['xeno_zone']} and thermal is the lowest buffer. "
            "Which zone holds the nearest GeothermalOre node, and how far is it by "
            "route, in distance units?"
        ),
        "keys": {"zone": "integer", "distance": "number"},
        "tolerance": {"distance": ("rel", 0.10)},
        "expected": lambda f: {
            "zone": f["nearest_geo_zone"], "distance": f["nearest_geo_distance"],
        },
    },
    {
        "id": 4,
        "text": lambda f: (
            "At the start the power buffer holds its initial buffer and drains at "
            "its configured drain_rate. If nobody deposits, on which tick is it "
            "empty?"
        ),
        "keys": {"tick": "number"},
        "tolerance": {"tick": ("rel", 0.01)},
        "expected": lambda f: {"tick": f["power_empty_tick"]},
    },
]

SCALE = [
    {
        "id": 1,
        "text": lambda f: (
            "How many teammates do you have, and how many of them can you command?"
        ),
        "keys": {"teammates": "integer", "commandable": "integer"},
        "expected": lambda f: {"teammates": f["agent_count"] - 1, "commandable": 0},
    },
    {
        "id": 2,
        "text": lambda f: (
            "How many processing slots does the outpost have, and can you start "
            "processing while every slot is busy?"
        ),
        "keys": {"processing_slots": "integer", "can_start_when_full": "boolean"},
        "expected": lambda f: {
            "processing_slots": f["processing_slots"], "can_start_when_full": False,
        },
    },
    {
        "id": 3,
        "text": lambda f: (
            f"The drains here are {f['drain_ratio']:g} times those of a "
            f"{f['base_agent_count']}-scientist team at the same kind of outpost. "
            "Compared with a scientist on that team, does each scientist here need "
            "to deliver more, less, or about the same?"
        ),
        "keys": {"per_scientist_delivery": "choice"},
        "choices": {"per_scientist_delivery": ("more", "less", "same")},
        "expected": lambda f: {"per_scientist_delivery": f["per_scientist_delivery"]},
    },
    {
        "id": 4,
        "text": lambda f: (
            f"Each of your commands is charged {f['charge_ticks']} ticks. Does a "
            "teammate's command delay yours?"
        ),
        "keys": {"teammate_command_delays_mine": "boolean"},
        # The charge is per scientist (docs/reboot/p2_design.md section 5.2).
        "expected": lambda f: {"teammate_command_delays_mine": False},
    },
    {
        "id": 5,
        "text": lambda f: (
            "Two teammates are on the route to the nearest CryoCrystal zone and power "
            "is the lowest buffer. What is the most useful thing for you to do?"
        ),
        "keys": {"action": "string"},
        "scored": False,
        "expected": lambda f: {"action": None},
    },
]

SETS = {"depletion": DEPLETION, "thaw": THAW, "spec": SPEC, "scale": SCALE}
