"""Fauna text for the LLM surface, rendered from the episode config
(docs/reboot/p3_design.md section 4, D10, and review R3).

Every surface that names fauna (the GAME SUMMARY's ACTIONS and FAUNA
paragraphs, the repel tool description, the strategy lines) keeps today's
text byte for byte when fauna is off, which is every P0 to P2 condition. Only
when the config switches fauna on does the text come from the config: the
repel threshold, window and duration, the leviathan's area damage per tick
and its departure time, and the stalker and grazer rules for the kinds that
are on.

Nothing here reads or states the fauna schedule (section 5.2): no arrival
tick, zone or count. The text names which kinds appear and how they behave.

`fauna_settings(parsed_toml)` returns None when fauna is off. Fauna is on
when the [fauna] table has a non-empty `schedule` or a `schedule_draw`
(the P3 direct trigger), or when natural spawns are on (the default) and a
kind's natural gate is set to something other than its off value:
`leviathan_spawn_chance_per_tick` above 0, `stalker_biosphere_threshold`
below 1 (activity never exceeds 1) with a stationary threshold below
999999999, or `grazer_noise_threshold` below 999999.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Mirrors thaw-sim (simulation.rs LEVIATHAN_DAMAGE_FRACTION): a leviathan
# drains max_energy * 0.10 / 60 * tick_compression per tick from every
# scientist standing in its zone.
LEVIATHAN_DAMAGE_FRACTION = 0.10 / 60.0
# The grazer strike (5 percent of max energy) and the defaults WP1 gives the
# new fields (p3_design.md section 4, D3, D4 and the #28 note).
# stalker_strike_damage is in percent of max energy (FaunaConfig).
GRAZER_STRIKE_FRACTION = 0.05
DEFAULT_STALKER_STRIKE_DAMAGE = 25.0
DEFAULT_STALKER_RETREAT_TICKS = 120
DEFAULT_GRAZER_STRIKE_COOLDOWN_TICKS = 60
DEFAULT_STALKER_SPEED_MULTIPLIER = 1.2
DEFAULT_STALKER_PURSUIT_GRACE_TICKS = 15
# A stalker is shown only within this share of the perception range unless
# it is attacking or retreating (output.rs).
STALKER_VISIBILITY_SHARE = 0.3
# Exhausted until energy is back above this share of max energy.
EXHAUSTION_RECOVERY_SHARE = 0.2

# The off values every P0 to P2 config uses.
_GRAZER_OFF_NOISE = 999999.0
_STALKER_OFF_STATIONARY = 999999999
FAUNA_KINDS = ("leviathan", "stalker", "grazer")

# Today's text, kept byte for byte for fauna-off conditions (R3).
LEGACY_REPEL_ACTION = "Repel (cooperative leviathan defense, needs 3 agents)"
LEGACY_FAUNA_PARAGRAPH = (
    "FAUNA: Grazers (attracted by harvesting noise, pack attacks), Stalkers "
    "(ambush stationary agents, hard to detect), Leviathans (zone-wide threat, "
    "requires 3 agents to repel cooperatively)."
)
LEGACY_STRATEGY_FAUNA_LINE = "- Watch for fauna threats and low energy.\n"
LEGACY_STRATEGY_FOCUS_LINE = (
    "- Focus on observe, move_to, gather, process, deposit, and get_rules.\n"
)


@dataclass(frozen=True)
class FaunaSettings:
    """The fauna rules of one episode, as the text states them."""

    kinds: tuple = ()
    repel_threshold: int = 3
    repel_window: int = 120
    repel_duration: int = 30
    repel_cost_per_tick: float = 0.025
    leviathan_damage_per_tick: float = 0.0
    departure_ticks: tuple = ()
    stalker_stationary_threshold: int = 0
    # Energy one stalker strike takes (the config's percent of max energy).
    stalker_strike_energy: float = DEFAULT_STALKER_STRIKE_DAMAGE
    stalker_retreat_ticks: int = DEFAULT_STALKER_RETREAT_TICKS
    stalker_speed_multiplier: float = DEFAULT_STALKER_SPEED_MULTIPLIER
    stalker_pursuit_grace_ticks: int = DEFAULT_STALKER_PURSUIT_GRACE_TICKS
    grazer_strike_damage: float = 0.0
    grazer_strike_cooldown_ticks: int = DEFAULT_GRAZER_STRIKE_COOLDOWN_TICKS
    max_energy: float = 100.0
    scheduled: bool = False
    extra: dict = field(default_factory=dict)

    def has(self, kind: str) -> bool:
        return kind in self.kinds


def _num(value, default):
    try:
        return type(default)(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def _schedule_kinds(fauna: dict) -> tuple[set, list]:
    """Kinds named by the direct trigger and the departure times it sets."""
    kinds, departures = set(), []
    default_departure = _num(fauna.get("leviathan_departure_ticks"), 300)
    for entry in fauna.get("schedule") or []:
        if not isinstance(entry, dict):
            continue
        kind = str(entry.get("kind", "")).lower()
        if kind in FAUNA_KINDS:
            kinds.add(kind)
        if kind == "leviathan":
            departures.append(_num(entry.get("departure_ticks"), default_departure))
    draw = fauna.get("schedule_draw")
    draws = draw if isinstance(draw, list) else [draw] if isinstance(draw, dict) else []
    for entry in draws:
        kind = str(entry.get("kind", "")).lower()
        if kind in FAUNA_KINDS and _num(entry.get("count"), 1) > 0:
            kinds.add(kind)
            if kind == "leviathan":
                departures.append(_num(entry.get("departure_ticks"), default_departure))
    return kinds, departures


def _natural_kinds(fauna: dict) -> set:
    if fauna.get("natural_spawns", True) is False:
        return set()
    kinds = set()
    if _num(fauna.get("leviathan_spawn_chance_per_tick"), 0.0) > 0.0:
        kinds.add("leviathan")
    if (_num(fauna.get("stalker_biosphere_threshold"), 999.0) < 1.0
            and _num(fauna.get("stalker_stationary_threshold"), _STALKER_OFF_STATIONARY)
            < _STALKER_OFF_STATIONARY):
        kinds.add("stalker")
    if _num(fauna.get("grazer_noise_threshold"), _GRAZER_OFF_NOISE) < _GRAZER_OFF_NOISE:
        kinds.add("grazer")
    return kinds


def fauna_settings(parsed_toml: dict | None) -> FaunaSettings | None:
    """The fauna rules of a parsed episode TOML, or None when fauna is off."""
    config = parsed_toml or {}
    fauna = config.get("fauna") or {}
    if not isinstance(fauna, dict) or not fauna:
        return None
    scheduled, departures = _schedule_kinds(fauna)
    kinds = scheduled | _natural_kinds(fauna)
    if not kinds:
        return None
    params = config.get("params") or {}
    agents = config.get("agents") or {}
    max_energy = _num(agents.get("max_energy"), 100.0)
    tick_compression = _num(params.get("tick_compression"), 1.0)
    if "leviathan" in _natural_kinds(fauna):
        departures.append(_num(fauna.get("leviathan_departure_ticks"), 300))
    return FaunaSettings(
        kinds=tuple(k for k in FAUNA_KINDS if k in kinds),
        repel_threshold=_num(fauna.get("repel_threshold"), 3),
        repel_window=_num(fauna.get("repel_window"), 120),
        repel_duration=_num(params.get("repel_duration"), 30),
        repel_cost_per_tick=_num(params.get("base_repel_cost"), 0.025),
        leviathan_damage_per_tick=max_energy * LEVIATHAN_DAMAGE_FRACTION * tick_compression,
        departure_ticks=tuple(sorted(set(int(d) for d in departures))),
        stalker_stationary_threshold=_num(fauna.get("stalker_stationary_threshold"), 60),
        stalker_strike_energy=_num(
            fauna.get("stalker_strike_damage"), DEFAULT_STALKER_STRIKE_DAMAGE)
        / 100.0 * max_energy,
        stalker_retreat_ticks=_num(
            fauna.get("stalker_retreat_ticks"), DEFAULT_STALKER_RETREAT_TICKS),
        stalker_speed_multiplier=_num(
            fauna.get("stalker_speed_multiplier"), DEFAULT_STALKER_SPEED_MULTIPLIER),
        stalker_pursuit_grace_ticks=_num(
            fauna.get("stalker_pursuit_grace_ticks"), DEFAULT_STALKER_PURSUIT_GRACE_TICKS),
        grazer_strike_damage=max_energy * GRAZER_STRIKE_FRACTION,
        grazer_strike_cooldown_ticks=_num(
            fauna.get("grazer_strike_cooldown_ticks"), DEFAULT_GRAZER_STRIKE_COOLDOWN_TICKS),
        max_energy=max_energy,
        scheduled=bool(scheduled),
    )


def _plural(n: int, one: str, many: str) -> str:
    return one if int(n) == 1 else many


def _departure_phrase(settings: FaunaSettings) -> str:
    ticks = settings.departure_ticks
    if not ticks:
        return "after a fixed time"
    if len(ticks) == 1:
        return f"{ticks[0]} ticks after it arrives"
    return f"{ticks[0]} to {ticks[-1]} ticks after it arrives"


def repel_action_text(settings: FaunaSettings | None) -> str:
    """The Repel entry of the GAME SUMMARY's ACTIONS paragraph."""
    if settings is None:
        return LEGACY_REPEL_ACTION
    n = settings.repel_threshold
    repeat = " and repeats until the order is replaced or cannot continue" if settings.has("leviathan") else ""
    return (
        f"Repel (cooperative leviathan defense: {n} different "
        f"{_plural(n, 'scientist', 'scientists')} must each complete a repel in "
        f"the leviathan's zone, first to last fewer than {settings.repel_window} "
        f"ticks apart; takes {settings.repel_duration} ticks{repeat})"
    )


def repel_requirement_text(settings: FaunaSettings | None, *, per_agent: bool) -> str:
    """The sentence of the repel tool description that states the rule."""
    if settings is None:
        if per_agent:
            return (
                "Requires 3 scientists contributing within a time window to "
                "succeed; teammates decide for themselves."
            )
        return "Requires 3 agents contributing within a time window to succeed."
    n = settings.repel_threshold
    who = "scientists" if per_agent else "agents"
    repeat = ("The order repeats after each completion while it can continue; "
              "another work or movement action replaces it; Observe and messages do not. "
              if settings.has("leviathan") else "")
    text = (
        f"Takes {settings.repel_duration} ticks and counts when it completes. "
        f"The leviathan leaves when {n} different {who} have each completed a "
        f"repel in its zone, first to last fewer than {settings.repel_window} "
        "ticks apart; a newer completion replaces the same scientist's older "
        f"one. {repeat}"
        f"Costs {settings.repel_cost_per_tick:g} energy per tick on top of "
        "the leviathan's damage; an exhausted scientist cannot start one."
    )
    if per_agent:
        text += " Teammates decide for themselves."
    return text


def fauna_paragraph(settings: FaunaSettings | None) -> str:
    """The GAME SUMMARY's FAUNA paragraph."""
    if settings is None:
        return LEGACY_FAUNA_PARAGRAPH
    parts = []
    if settings.has("leviathan"):
        n = settings.repel_threshold
        parts.append(
            "Leviathans: a leviathan occupies one zone. While it stays, no "
            "node in that zone can be gathered, and every scientist standing "
            "in the zone (not on a route) loses "
            f"{settings.leviathan_damage_per_tick:.3f} energy per tick. It "
            f"leaves on its own {_departure_phrase(settings)}; a visible "
            "leviathan shows departs_in_ticks. It leaves at once when "
            f"{n} different {_plural(n, 'scientist', 'scientists')} each "
            f"complete a {settings.repel_duration}-tick repel in its zone, the "
            f"first and last completion fewer than {settings.repel_window} ticks "
            "apart. A repel counts when it completes, costs "
            f"{settings.repel_cost_per_tick:g} energy per tick on top of the "
            "leviathan's damage, and a newer completion replaces the same "
            "scientist's older one. A repel order repeats while it can continue. "
            "A visible leviathan shows repel_points "
            "(completions inside the window) and repel_window_remaining."
        )
    if settings.has("stalker"):
        parts.append(
            "Stalkers: a stalker lurks near its zone's center and hunts a "
            "scientist that has stood still in its zone for "
            f"{settings.stalker_stationary_threshold} ticks. It moves at "
            f"{settings.stalker_speed_multiplier:g} times a scientist's speed, "
            f"strikes for {settings.stalker_strike_energy:g} energy, then "
            f"retreats for {settings.stalker_retreat_ticks} ticks. It gives up "
            "on a scientist that keeps moving for "
            f"{settings.stalker_pursuit_grace_ticks} ticks or leaves the zone, "
            "and backs off when two scientists stand in its zone. It is "
            f"visible only within {int(STALKER_VISIBILITY_SHARE * 100)} percent "
            "of your perception range unless it is attacking or retreating; "
            "strike_ready shows whether it can strike."
        )
    if settings.has("grazer"):
        parts.append(
            "Grazers: heavy harvesting in a zone draws a grazer pack; a grazer "
            f"in contact strikes for {settings.grazer_strike_damage:g} energy "
            f"at most once every {settings.grazer_strike_cooldown_ticks} ticks."
        )
    absent = [k for k in FAUNA_KINDS if not settings.has(k)]
    if absent:
        names = {"leviathan": "leviathans", "stalker": "stalkers", "grazer": "grazers"}
        parts.append(
            "No " + " or ".join(names[k] for k in absent) + " appear in this episode."
        )
    recovery = int(EXHAUSTION_RECOVERY_SHARE * 100)
    parts.append(
        "Fauna damage is lost energy: at 0 energy a scientist is exhausted "
        f"until it is back above {recovery} percent of max energy, and while "
        "exhausted it moves at half speed and cannot gather, process or repel."
    )
    return "FAUNA: " + " ".join(parts)


def strategy_fauna_lines(settings: FaunaSettings | None) -> tuple[str, str]:
    """(fauna line, focus line) of the strategy hints."""
    if settings is None:
        return LEGACY_STRATEGY_FAUNA_LINE, LEGACY_STRATEGY_FOCUS_LINE
    if settings.has("leviathan"):
        fauna_line = (
            "- A leviathan blocks its zone's nodes and drains anyone standing "
            "there. Waiting it out costs the zone until it leaves; driving it "
            f"off takes {settings.repel_threshold} scientists completing repels "
            "there close together, and each one standing in the zone early "
            "loses energy while it waits for the others.\n"
        )
        focus_line = (
            "- Focus on observe, move_to, gather, process, deposit, repel, and "
            "get_rules.\n"
        )
    else:
        fauna_line = (
            "- Watch for fauna threats and low energy: standing still in a "
            "stalker's zone invites a hunt, and moving on ends it.\n"
            if settings.has("stalker") else LEGACY_STRATEGY_FAUNA_LINE
        )
        focus_line = LEGACY_STRATEGY_FOCUS_LINE
    return fauna_line, focus_line
