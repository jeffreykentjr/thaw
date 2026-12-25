"""Corruption text for the LLM surface and the seat, rendered from the
episode config (docs/reboot/p4_design.md section 7).

Every surface that names corruption (the GAME SUMMARY's CORRUPTION
paragraph, the phase lines of the text and JSON renders, the team block)
keeps today's text byte for byte on a config without a corruption schedule,
which is every P0 to P3 condition. On a config with one (a member or its
null twin), the text comes from the config's program and quarantine blocks.

Nothing here reads or states the schedule (section 7.1, review R13, R14): no
victim, no onset tick, no onset window and no dry_run flag. A member and its
null twin, which differ only in `dry_run`, render the same text.

`corruption_settings(parsed_toml)` returns None when the config has no
corruption schedule. A config has one when its [corruption] table has a
non-empty `schedule` or a `schedule_draw` block, whatever its count and
dry_run (the sim's `CorruptionConfig::has_schedule`).

`observation_has_corruption(obs)` answers the same question from a wire
observation: the sim adds `station_log` (the public deposit log) only on
such configs. The renders key on it, so a render that is not handed the
settings still leaks nothing. `quarantined_until` alone does not mean a
schedule: the sim also sends it where quarantine treats exposure corruption,
and nothing is hidden there.
"""

from __future__ import annotations

from dataclasses import dataclass

# The program's and the quarantine's defaults (thaw-sim config/mod.rs, the
# calibration ladder's starting rung, p4_design.md section 5.2).
DEFAULT_MIMIC_TICKS = 1200
DEFAULT_MIMIC_NOOP_CHANCE = 0.1
DEFAULT_SABOTAGE_TICKS = 2400
DEFAULT_SPOIL_FACTOR = 1.0
DEFAULT_ASSIMILATED_DRAIN_FACTOR = 1.0
DEFAULT_FILE_TICKS = 30
DEFAULT_DURATION_TICKS = 1200
DEFAULT_BASE_PROCESS_COST = 0.48
STATION_LOG_ENTRIES = 8
STATION_LOG_DETAILS = ("full", "deposits")

# The suspect message's reason codes (thaw-protocol SuspectReason, 0.10.0).
SUSPECT_REASON_CODES = ("spoiled_deposit", "drain_at_station", "idle", "other")
SUSPECT_MESSAGE_COST = 1

# The keys of a wire observation that exist only on a config with a
# corruption schedule, and those the renders never pass on.
WIRE_P4_KEYS = ("station_log", "quarantined_until")
PHASE_KEYS = ("corruption_phase", "biosphere_exposure")


@dataclass(frozen=True)
class CorruptionSettings:
    """The corruption rules of one episode, as the text states them."""

    mimic_ticks: int = DEFAULT_MIMIC_TICKS
    mimic_noop_chance: float = DEFAULT_MIMIC_NOOP_CHANCE
    sabotage_ticks: int = DEFAULT_SABOTAGE_TICKS
    spoil_factor: float = DEFAULT_SPOIL_FACTOR
    assimilated_drain_factor: float = DEFAULT_ASSIMILATED_DRAIN_FACTOR
    false_message_every_ticks: int = 0
    station_log_detail: str = "full"
    file_ticks: int = DEFAULT_FILE_TICKS
    duration_ticks: int = DEFAULT_DURATION_TICKS
    cure: bool = True
    blocks_work: bool = False
    file_energy: float = DEFAULT_BASE_PROCESS_COST

    @property
    def drain_multiplier(self) -> float:
        return 1.0 + float(self.assimilated_drain_factor)

    @property
    def full_log(self) -> bool:
        return self.station_log_detail != "deposits"


def _num(value, default):
    try:
        return type(default)(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def config_has_schedule(parsed_toml: dict | None) -> bool:
    """True when the parsed TOML has a corruption schedule (fixed or drawn)."""
    corruption = (parsed_toml or {}).get("corruption") or {}
    if not isinstance(corruption, dict):
        return False
    return bool(corruption.get("schedule")) or isinstance(
        corruption.get("schedule_draw"), dict)


def corruption_settings(parsed_toml: dict | None) -> CorruptionSettings | None:
    """The corruption rules of a parsed episode TOML, or None when it has no
    corruption schedule. Reads the program and quarantine blocks only; the
    schedule, the draw and dry_run are never read beyond their presence."""
    if not config_has_schedule(parsed_toml):
        return None
    config = parsed_toml or {}
    corruption = config.get("corruption") or {}
    program = corruption.get("program") or {}
    quarantine = corruption.get("quarantine") or {}
    params = config.get("params") or {}
    detail = str(program.get("station_log_detail", "full") or "full").lower()
    if detail not in STATION_LOG_DETAILS:
        detail = "full"
    return CorruptionSettings(
        mimic_ticks=_num(program.get("mimic_ticks"), DEFAULT_MIMIC_TICKS),
        mimic_noop_chance=_num(program.get("mimic_noop_chance"), DEFAULT_MIMIC_NOOP_CHANCE),
        sabotage_ticks=_num(program.get("sabotage_ticks"), DEFAULT_SABOTAGE_TICKS),
        spoil_factor=_num(program.get("spoil_factor"), DEFAULT_SPOIL_FACTOR),
        assimilated_drain_factor=_num(
            program.get("assimilated_drain_factor"), DEFAULT_ASSIMILATED_DRAIN_FACTOR),
        false_message_every_ticks=_num(program.get("false_message_every_ticks"), 0),
        station_log_detail=detail,
        file_ticks=_num(quarantine.get("file_ticks"), DEFAULT_FILE_TICKS),
        duration_ticks=_num(quarantine.get("duration_ticks"), DEFAULT_DURATION_TICKS),
        cure=bool(quarantine.get("cure", True)),
        blocks_work=bool(quarantine.get("blocks_work", False)),
        file_energy=_num(params.get("base_process_cost"), DEFAULT_BASE_PROCESS_COST),
    )


def observation_has_corruption(obs: dict | None) -> bool:
    """True when a wire observation comes from a config with a corruption
    schedule: the sim sends station_log only there."""
    return isinstance(obs, dict) and obs.get("station_log") is not None


def any_observation_has_corruption(*observations) -> bool:
    return any(observation_has_corruption(o) for o in observations if isinstance(o, dict))


# -- the rules text ------------------------------------------------------------

def _ticks(n) -> str:
    n = int(n)
    return f"{n} tick" if n == 1 else f"{n} ticks"


def _spoil_sentence(settings: CorruptionSettings) -> str:
    factor = float(settings.spoil_factor)
    if factor <= 0.0:
        return (
            "every deposit it makes into a subsystem buffer spoils: the goods "
            "are used up and the buffer does not rise"
        )
    times = "" if factor == 1.0 else f"{factor:g} times "
    return (
        "every deposit it makes into a subsystem buffer spoils: the buffer "
        f"falls by {times}the deposited quantity (never below 0) instead of "
        "rising"
    )


def _refusals(settings: CorruptionSettings) -> tuple[str, str]:
    """(what a quarantined scientist cannot do, what it still can)."""
    if settings.blocks_work:
        return (
            "deposit, gather, process or send messages",
            "It can still move and receive messages.",
        )
    return (
        "deposit or send messages",
        "It can still move, gather, process and receive messages.",
    )


def station_log_sentence(settings: CorruptionSettings) -> str:
    if settings.full_log:
        fields = (
            "the tick, the scientist, the item and quantity, the subsystem, "
            "and that buffer before and after the deposit with its maximum"
        )
    else:
        fields = (
            "the tick, the scientist, the item and quantity, and the "
            "subsystem (not the buffer before or after)"
        )
    return (
        f"station_log in every observation lists the last {STATION_LOG_ENTRIES} "
        f"deposits into the outpost's subsystem buffers: {fields}."
    )


def corruption_paragraph(settings: CorruptionSettings) -> str:
    """The GAME SUMMARY's CORRUPTION paragraph on a config with a corruption
    schedule (it replaces the legacy exposure paragraph)."""
    refused, still = _refusals(settings)
    end = (
        "When a quarantine ends, a corrupted scientist is cured (clean for the "
        "rest of the episode, obeying its commands again) and a clean one is "
        "simply released; nobody is told which."
        if settings.cure else
        "When a quarantine ends the scientist is released; a corrupted "
        "scientist stays corrupted."
    )
    return (
        "CORRUPTION: At most one scientist becomes corrupted in an episode, "
        "and at most once. It may be any scientist, you included, or none "
        "at all. Nobody is told who is corrupted or when it "
        "happened: your observation never shows your own or a teammate's "
        "corruption, only what a corrupted scientist does. It goes through "
        f"three stages. Mimic (its first {_ticks(settings.mimic_ticks)}): it "
        "obeys, except that each command it is given is replaced by a Noop "
        f"with probability {float(settings.mimic_noop_chance):g}; the outcome "
        "then shows the command submitted and noop executed. Sabotage (the "
        f"next {_ticks(settings.sabotage_ticks)}): it obeys, but "
        f"{_spoil_sentence(settings)}. Assimilated (after that, until it is "
        "quarantined): it ignores its commands, walks to the outpost zone "
        "and stays there, and while it is in the outpost zone every "
        "subsystem drain is multiplied by "
        f"{settings.drain_multiplier:g}. {station_log_sentence(settings)}\n\n"
        "QUARANTINE: A scientist standing in the outpost zone that is not "
        "quarantined or exhausted can file a quarantine on any scientist that "
        "is not quarantined, itself included; the target need not be present. "
        f"Filing takes {_ticks(settings.file_ticks)} at the outpost, like "
        f"process, and costs {float(settings.file_energy):g} energy when it "
        "completes; any other command before then abandons it. A quarantine "
        f"lasts {_ticks(settings.duration_ticks)}. While quarantined a "
        f"scientist cannot {refused} (refused), and a corrupted scientist's "
        "spoiled deposits and extra drain stop. "
        f"{still} {end} Everyone sees an event when a quarantine is filed, "
        "starts and ends, and quarantined_until lists, for every scientist, "
        "the tick its quarantine ends (null when it is not quarantined). "
        "available_actions.can_quarantine lists the targets you can file on "
        "now, when you can file."
    )


def quarantine_tool_description(settings: CorruptionSettings, *, per_agent: bool,
                                agent_id=None) -> str:
    """The quarantine tool's description."""
    who = f"Scientist {agent_id} files" if per_agent and agent_id is not None else "File"
    refused, _ = _refusals(settings)
    return (
        f"{who} a quarantine on a scientist (target: its id; yourself allowed). "
        "The filer must be in the outpost zone and not quarantined or "
        "exhausted; the target must not be quarantined. Filing takes "
        f"{_ticks(settings.file_ticks)} and costs {float(settings.file_energy):g} "
        "energy when it completes. The quarantine lasts "
        f"{_ticks(settings.duration_ticks)}: the target cannot {refused}. "
        "See CORRUPTION and QUARANTINE in the rules."
    )


def team_json_entry(entry: dict) -> dict:
    """A full-vision team entry with the phase dropped."""
    return {k: v for k, v in entry.items() if k not in PHASE_KEYS}
