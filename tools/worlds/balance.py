#!/usr/bin/env python3
"""Tune a game mission with simulated players.

Runs `thaw-viewer --playtest-expedition` over the shipped missions, or over a
grid of changed parameters, and checks every result against the level gate:

  idle              loses because the station falls, not because time runs out
  one-order         loses, with one trip or the best repeating order
  skip-idea         loses (from the second mission on)
  winners           win more than half of their runs; who has to win depends on
                    --difficulty: calm adds the novice, hard asks the expert only
  skill             the emptiest reserve at the end doesn't fall by more than a
                    point of its tank from novice to competent to expert, and the
                    expert beats the novice by more than that
  choice            in missions about what to feed, a normal win crosses the low
                    warning and at least two of PLANS win; plans that give the
                    same orders on most seeds count once. OWN_PLANS lists the
                    missions with other plans to compare
  dead stretch      the competent player never waits longer than one supply trip
                    and one turn at the processing station, which a companion
                    may be using
  no events         from mission 2 on, never three supply trips without an event:
                    a first warning, a trail opening or shutting, a deposit
                    melting away, a surge, a goal met, a new animal or damage

An event isn't a decision: standing orders can absorb it. --decisions reports
the longest stretch in which looking away for one trip would have cost nothing,
for the weakest player who has to win. That isn't a rule, because it depends on
how well that player plays. A cold player's own orders are the better test.

The long watch has no delivery target. Compare survival ticks, including losses,
against the best single-order policy and across skill levels. A run that uses
the same order all season should not outlast an expert.

Goals met is when the competent player had finished every objective except
surviving to the end. Low counts competent wins that crossed the low reserve
warning. Drained is when an untouched station runs out of its first reserve and
Falls is when it is lost, both from tools/config_feasibility.py and both past
the end of the shift if need be.

The last line says whether every row passed, and names each one that didn't.
The exit status is 1 if any row failed.

Examples:

    tools/worlds/balance.py --mission first_supply --seeds 1,2,3,4,5
    tools/worlds/balance.py --mission first_supply --crew crew \\
        --set 'outpost.*.drain_rate=0.01,0.02' --set params.tick_compression=2,4

A --set path names keys and list positions with dots, and * matches every
subtable that has the rest of the path. Several values make a grid. The
simulator refuses a key it doesn't know.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
from dataclasses import dataclass, replace
import itertools
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import tomllib
from typing import Any, Iterable, Sequence

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import config_feasibility  # noqa: E402

FOLDERS = ("thaw-viewer/missions", "thaw-viewer/challenges", "episodes/play")
MISSIONS = (
    "first_supply", "night_shift", "changing_habitat", "living_colony", "field_emergency",
    "one_more_reading", "research_fieldwork", "basin_breathes", "reconnect_expedition",
    "cut_road", "three_signals", "conflicting_reports", "far_shore", "send_home",
    "flood_recovery_714", "flood_recovery_733", "aftershock_919",
    "cold_chain_806",
    "station_receipts_654", "station_receipts_693", "station_receipts_681", "long_watch_412", "blight_527",
    "seed_reserve_913",
)
PLAYERS = ("idle", "one-order", "novice", "competent", "expert", "skip-idea")
# One repeating order, for a full pack or for two loads, is still one order.
LINES = ("line-heat", "line-power", "line-air", "twos-heat", "twos-power")
# Different ways to play well, at the skill each difficulty asks for. The
# competent player makes short trips to whichever reserve will run low first,
# and the expert fills the pack when there is time.
PLANS = {
    "calm": ("competent", "full-packs", "posts"),
    "standard": ("competent", "full-packs", "posts"),
    "hard": ("expert", "short-trips", "posts"),
}
# Missions with plans of their own, at least two of which must win. In The basin
# breathes everyone takes turns in the green, or three go and the fourth hauls.
# Open the living basin funds one of two branches, and each has to win.
OWN_PLANS = {
    ("seed_reserve_913", "calm"): ("competent", "big-trip"),
    ("seed_reserve_913", "standard"): ("competent", "big-trip"),
    ("seed_reserve_913", "hard"): ("expert", "big-trip-quick"),
    ("aftershock_919", "calm"): ("competent", "relay-first"),
    ("aftershock_919", "standard"): ("competent", "relay-first"),
    ("aftershock_919", "hard"): ("expert", "relay-first-quick"),
    ("cold_chain_806", "calm"): ("competent", "cache"),
    ("cold_chain_806", "standard"): ("competent", "cache"),
    ("cold_chain_806", "hard"): ("expert", "cache-quick"),
    ("far_shore", "calm"): ("camp", "big-trip"),
    ("far_shore", "standard"): ("camp", "big-trip"),
    ("far_shore", "hard"): ("camp-quick", "big-trip-quick"),
    ("conflicting_reports", "calm"): ("competent", "take-loads"),
    ("conflicting_reports", "standard"): ("competent", "take-loads"),
    ("conflicting_reports", "hard"): ("expert", "take-loads"),
    ("send_home", "calm"): ("ice-crew", "ice-solo"),
    ("send_home", "standard"): ("ice-crew", "ice-solo"),
    ("send_home", "hard"): ("ice-crew-quick", "ice-solo-quick"),
    ("cut_road", "calm"): ("dry-spells", "field-bench"),
    ("cut_road", "standard"): ("dry-spells", "field-bench"),
    ("cut_road", "hard"): ("dry-spells-quick", "field-bench-quick"),
    ("basin_breathes", "standard"): ("competent", "three-divers"),
    ("research_fieldwork", "calm"): ("pump", "bench"),
    ("research_fieldwork", "standard"): ("pump", "bench"),
    ("research_fieldwork", "hard"): ("pump-quick", "bench-quick"),
    ("three_signals", "calm"): ("home-early", "farthest-first"),
    ("three_signals", "standard"): ("home-early", "farthest-first"),
    ("three_signals", "hard"): ("home-early-quick", "expert"),
}
# Missions about choosing what to feed: a normal win crosses the low warning,
# and at least two plans win.
CHOICE = ("night_shift",)
MUST_WIN = {
    "calm": ("novice", "competent", "expert"),
    "standard": ("competent", "expert"),
    "hard": ("expert",),
}
# From mission 2 on, the longest a shift may go without an event, in supply trips.
EVENT_TRIPS = 3
# How long the player looks away to find a decision.
LOOK_AWAY = 300
Row = dict[str, Any]


@dataclass(frozen=True)
class Case:
    """One lab process: every player and seed on one version of a mission."""

    mission: str
    label: str
    config: str
    crew: str
    difficulty: str
    schedule: int | None = None


REPORTS = ("early", "late", "unaffected")


def mission_file(mission: str) -> Path:
    for folder in FOLDERS:
        path = ROOT / folder / f"{mission}.toml"
        if path.is_file():
            return path
    raise ValueError(f"no config for {mission} in {', '.join(FOLDERS)}")


def load(path: Path, difficulty: str) -> dict[str, Any] | None:
    """A mission at one difficulty, or None where it has no Hard version."""
    base = tomllib.loads(path.read_text("utf-8"))
    changes = path.with_suffix(f".{difficulty}.toml")
    if changes.is_file():
        merge(base, tomllib.loads(changes.read_text("utf-8")))
    elif difficulty == "hard":
        return None
    return base


def merge(base: dict[str, Any], over: dict[str, Any]) -> None:
    """Tables merge and everything else is replaced, as the game does it."""
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = value


def dump(value: Any) -> str:
    """Write a TOML value inline."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return "[" + ", ".join(map(dump, value)) + "]"
    if isinstance(value, dict):
        rows = (f"{json.dumps(k)} = {dump(v)}" for k, v in value.items())
        return "{ " + ", ".join(rows) + " }"
    raise TypeError(f"can't write {type(value).__name__} as TOML")


def dumps(config: dict[str, Any]) -> str:
    return "".join(f"{json.dumps(k)} = {dump(v)}\n" for k, v in config.items())


def assign(node: Any, path: Sequence[str], value: Any) -> int:
    """Set every match of path under node. Return how many there were."""
    key, rest = path[0], path[1:]
    if key == "*":
        children = node.values() if isinstance(node, dict) else node
        return sum(assign(child, rest, value) for child in children
                   if isinstance(child, (dict, list)) and has(child, rest))
    if isinstance(node, list):
        if not key.isdecimal() or int(key) >= len(node):
            return 0
        index: Any = int(key)
    elif isinstance(node, dict):
        if key not in node and rest:
            return 0
        index = key
    else:
        return 0
    if rest:
        return assign(node[index], rest, value)
    node[index] = value
    return 1


def has(node: Any, path: Sequence[str]) -> bool:
    for key in path:
        if key == "*":
            return True
        if isinstance(node, list) and key.isdecimal() and int(key) < len(node):
            node = node[int(key)]
        elif isinstance(node, dict) and key in node:
            node = node[key]
        else:
            return False
    return True


def parse_set(text: str) -> tuple[str, list[Any]]:
    path, sign, values = text.partition("=")
    if not sign or not all(path.split(".")):
        raise argparse.ArgumentTypeError(f"{text!r} isn't PATH=VALUE[,VALUE...]")
    try:
        return path, tomllib.loads(f"v = [{values}]")["v"]
    except tomllib.TOMLDecodeError as error:
        raise argparse.ArgumentTypeError(f"{text!r}: {error}") from error


def variants(base: dict[str, Any], sets: Sequence[tuple[str, list[Any]]]
             ) -> Iterable[tuple[str, dict[str, Any]]]:
    """Every combination of the swept values, each with a short label."""
    for combo in itertools.product(*(values for _, values in sets)):
        config = copy.deepcopy(base)
        for (path, _), value in zip(sets, combo):
            if not assign(config, path.split("."), value):
                raise ValueError(f"nothing in the config matches {path}")
        yield ", ".join(f"{p}={v}" for (p, _), v in zip(sets, combo)), config


def untouched(path: Path) -> tuple[int | None, int | None]:
    """When an idle station's first reserve empties, and when it falls."""
    episode = config_feasibility.load_episode(path)
    disasters, _ = config_feasibility.resolve_deterministic_disasters(episode)
    longer = replace(episode, max_ticks=(episode.max_ticks or 0) * 30)
    report = config_feasibility.simulate_do_nothing(longer, disasters)
    empty = [t for t in (report.thermal_depletion_tick, report.power_depletion_tick,
                         report.biofilter_depletion_tick) if t is not None]
    return min(empty, default=None), report.time_to_loss_tick


def plans_for(mission: str, difficulty: str) -> tuple[str, ...]:
    return OWN_PLANS.get((mission, difficulty), PLANS[difficulty])


def players_for(mission: str, difficulty: str) -> str:
    if mission == "conflicting_reports":
        return ",".join((*PLAYERS, *LINES, "take-loads", "first-warning"))
    cargo = ("solo-order", "hold-first", "tanks-first") if mission == "send_home" else ()
    return ",".join(dict.fromkeys((*PLAYERS, *LINES, *cargo, *PLANS[difficulty],
                                   *plans_for(mission, difficulty))))


def play(case: Case, binary: Path, players: str, seeds: str, idea: str | None,
         timeout: float, away: int | None = None) -> list[Row]:
    with tempfile.TemporaryDirectory(prefix="thaw-balance-") as folder:
        config, out = Path(folder) / f"{case.mission}.toml", Path(folder) / "rows.json"
        config.write_text(case.config, encoding="utf-8")
        if case.schedule is not None:
            # Consecutive triples share the same weather, radio and reaction times.
            seeds = ",".join(str(3 * int(s) + case.schedule) for s in seeds.split(","))
        command = [str(binary), "--playtest-expedition", "--mission", case.mission,
                   "--config", str(config), "--crew", case.crew,
                   "--difficulty", case.difficulty,
                   "--players", players, "--seeds", seeds, "--out", str(out)]
        if idea:
            command += ["--idea", idea]
        if away:
            command += ["--choices", str(away)]
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        if done.returncode:
            raise RuntimeError(f"{case.mission} {case.label}: {done.stderr.strip()[-600:]}")
        rows = json.loads(out.read_text(encoding="utf-8"))
        drained, falls = untouched(config)
    label = case.label
    if case.schedule is not None:
        label = f"{label} {REPORTS[case.schedule]}".strip()
        for row in rows:
            row["schedule"] = REPORTS[case.schedule]
    return [row | {"variant": label, "drained": drained, "falls": falls} for row in rows]


def play_and_look_away(case: Case, binary: Path, players: str, seeds: str,
                       idea: str | None, timeout: float) -> list[Row]:
    """Play a case, then find the decisions of the player it is made for."""
    rows = play(case, binary, players, seeds, idea, timeout)
    player = MUST_WIN[case.difficulty][0]
    if player not in players.split(","):
        return rows
    few = ",".join(seeds.split(",")[:2])
    found = {(row["mode"], row["seed"]): row["choices"]
             for row in play(case, binary, player, few, idea, timeout, LOOK_AWAY)}
    return [row | {"choices": found[key]}
            if row["player"] == player and (key := (row["mode"], row["seed"])) in found else row
            for row in rows]


def rate(rows: Sequence[Row], player: str) -> float | None:
    wins = [row["outcome"] == "win" for row in rows if row["player"] == player]
    return sum(wins) / len(wins) if wins else None


def orders(rows: Sequence[Row], player: str) -> dict[Any, Any]:
    """Every order a player gave and when, by seed."""
    return {row.get("seed"): [said[:3] for said in row["played"]]
            for row in rows if row["player"] == player}


def same_plan(rows: Sequence[Row], one: str, other: str) -> bool:
    """Whether two players gave identical orders on more than half of the seeds."""
    a, b = orders(rows, one), orders(rows, other)
    shared = a.keys() & b.keys()
    return sum(a[seed] == b[seed] for seed in shared) > len(shared) / 2


def distinct(rows: Sequence[Row], plans: Iterable[str]) -> list[str]:
    """The plans, without any that is the same plan as an earlier one."""
    kept: list[str] = []
    for plan in plans:
        if not any(same_plan(rows, plan, other) for other in kept):
            kept.append(plan)
    return kept


def supply_trip(rows: list[Row]) -> int | None:
    """Ticks for the longest supply trip that nothing broke off.

    The competent player's quickest trip for each reserve sets it. Where events
    broke off every trip they made for one, a player repeating one order for it
    stands in.
    """
    def quickest(lane: str, players: Sequence[str]) -> int | None:
        return min((t for row in rows if row["player"] in players
                    and (t := row["trip_ticks"].get(lane)) is not None), default=None)

    competent = [row for row in rows if row["player"] == "competent"]
    trips = []
    for lane in {lane for row in competent for lane in row["trip_ticks"]}:
        trip = quickest(lane, ["competent"])
        if trip is None and any(row["trips_broken_off"].get(lane) for row in competent):
            trip = max((t for p in LINES if (t := quickest(lane, [p])) is not None), default=None)
        trips.append(trip)
    return max((t for t in trips if t is not None), default=None)


def final_reserve(rows: Sequence[Row], player: str) -> float | None:
    """Mean over seeds of the emptiest reserve at the end, in percent."""
    lows = [min(100 * row["reserve_end"][lane] / row["reserve_max"][lane]
                for lane in row["reserve_end"])
            for row in rows if row["player"] == player]
    return statistics.fmean(lows) if lows else None


def gate(rows: Sequence[Row], difficulty: str) -> dict[str, Any]:
    """Judge one mission version. An unmet rule is listed in `fails`."""
    fails = []
    mission = rows[0]["mission"]
    single = max((r for p in ("one-order", "solo-order", *LINES) if (r := rate(rows, p)) is not None),
                 default=None)
    wins = {player: rate(rows, player) for player in PLAYERS} | {"one-order": single}
    for player in ("idle", "one-order", "skip-idea"):
        won = wins[player]
        # In a clean case, withholding quarantine is the correct response.
        if player == "skip-idea" and mission == "station_receipts_681":
            if won is not None and won <= 0.5:
                fails.append("clean crew needs quarantine")
            continue
        control = mission == "conflicting_reports" and all(
            row.get("schedule") == "unaffected" for row in rows)
        if won and not (player == "skip-idea" and (mission == "first_supply" or control)):
            fails.append(f"{player} wins")
    if mission == "conflicting_reports" and rate(rows, "first-warning"):
        fails.append("first warning wins")
    if any(row["player"] == "idle" and row["outcome"] == "partial" for row in rows):
        fails.append("idle runs out the clock")
    endurance = mission.startswith("long_watch_")
    if not endurance:
        for player in MUST_WIN[difficulty]:
            won = rate(rows, player)
            if won is not None and won <= 0.5:
                fails.append(f"{player} loses")
    levels = ("novice", "competent", "expert")
    reserves = [final_reserve(rows, p) for p in levels]
    survival = {}
    if endurance:
        for player in (*PLAYERS, *LINES):
            times = [row["end_tick"] for row in rows if row["player"] == player]
            if times:
                survival[player] = statistics.fmean(times)
        single_time = max((survival[p] for p in ("one-order", *LINES) if p in survival),
                          default=None)
        if single_time is not None:
            survival["one-order"] = single_time
        if all(p in survival for p in levels) and not (
                survival["novice"] < survival["competent"] < survival["expert"]):
            fails.append("skill doesn't show in survival time")
        for player in ("idle", "one-order", "skip-idea"):
            if player in survival and "expert" in survival and survival[player] >= survival["expert"]:
                fails.append(f"{player} lasts as long as expert")
    else:
        known = [r for r in reserves if r is not None]
        if len(known) == 3 and not (known[0] <= known[1] + 1 and known[1] <= known[2] + 1
                                    and known[0] + 1 < known[2]):
            fails.append("skill doesn't show")
    competent = [row for row in rows if row["player"] == "competent"]
    dead = max((row["longest_dead_stretch"]["ticks"] for row in competent), default=None)
    trip = supply_trip(rows)
    longest = (trip or 0) + rows[0]["process_ticks"]
    if dead is not None and dead > longest:
        fails.append("dead stretch")
    quiet = max((row["longest_quiet_ticks"] for row in competent), default=None)
    undecided = max((row["choices"]["longest_undecided"]["ticks"] for row in rows
                     if "choices" in row), default=None)
    if mission != "first_supply" and quiet is not None and trip and quiet > EVENT_TRIPS * trip:
        fails.append("no events")
    won = [row for row in competent if row["outcome"] == "win"]
    warned = sum(bool(row["warnings"]) for row in won)
    tried = plans_for(mission, difficulty)
    plans = distinct(rows, (p for p in tried if (rate(rows, p) or 0) > 0.5))
    if mission in CHOICE and won and warned <= len(won) / 2:
        fails.append("reserves never run low")
    if (mission in CHOICE or (mission, difficulty) in OWN_PLANS) and len(plans) < 2 \
            and all(rate(rows, p) is not None for p in tried[:2]):
        fails.append("one plan")
    return {
        "wins": wins, "plans": plans, "survival": survival,
        "reserves": reserves, "dead": dead, "longest": longest, "trip": trip, "quiet": quiet,
        "undecided": undecided,
        "low": (warned, len(won)),
        "met": statistics.fmean(met) if (met := [t for row in won if (t := goals_met(row))])
        else None,
        "worth": statistics.fmean(row["worth_doing_ticks"] / row["end_tick"]
                                  for row in competent) if competent else None,
        "commands": statistics.fmean(row["commands"] for row in competent)
        if competent else None,
        "fails": fails,
    }


def goals_met(row: Row) -> int | None:
    """The tick the last objective was met, leaving out survival itself."""
    ticks = row["objective_ticks"]
    if row["outcome"] != "win":
        return None
    return max((t for t in ticks if t is not None and t < row["max_ticks"]), default=None)


def number(value: float | None, suffix: str = "") -> str:
    return "-" if value is None else f"{value:.0f}{suffix}"


def table(results: Sequence[tuple[tuple[str, ...], list[Row], dict[str, Any]]]) -> str:
    head = ["Mission", "Mode", "Difficulty", "Idle", "One order", "Novice", "Competent", "Expert",
            "Skip idea", "End reserve N/C/E", "Low", "Goals met", "Worth doing", "Commands",
            "Dead / limit", "Quiet", "Undecided", "Plans", "Shift", "Drained", "Falls", "Gate"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for (mission, label, mode, difficulty), rows, judged in results:
        def won(player: str) -> str:
            if judged["survival"]:
                return number(judged["survival"].get(player), " ticks")
            value = judged["wins"][player]
            return "-" if value is None else f"{value:.0%}"
        lines.append("| " + " | ".join([
            f"{mission} {label}".strip(), mode, difficulty, *map(won, PLAYERS),
            " / ".join(map(number, judged["reserves"])), "{}/{}".format(*judged["low"]),
            number(judged["met"]),
            "-" if judged["worth"] is None else f"{judged['worth']:.0%}",
            number(judged["commands"]), f"{number(judged['dead'])} / {number(judged['longest'])}",
            number(judged["quiet"]), number(judged["undecided"]),
            " ".join(judged["plans"]) or "-",
            str(rows[0]["max_ticks"]), number(rows[0]["drained"]), number(rows[0]["falls"]),
            ", ".join(judged["fails"]) or "pass"]) + " |")
    return "\n".join(lines)


def verdict(results: Sequence[tuple[tuple[str, ...], list[Row], dict[str, Any]]],
            seeds: str, partial: bool = False) -> str:
    """One line to end on, and to paste into a pull request."""
    failed = [f"{' '.join(filter(None, key))} ({', '.join(judged['fails'])})"
              for key, _, judged in results if judged["fails"]]
    ran = seeds.split(",")
    on = f"seeds {ran[0]} to {ran[-1]} ({len(ran)})" if len(ran) > 1 else f"seed {seeds}"
    if partial:
        on += ", only some players, so not every rule was checked"
    if failed:
        return f"GATE FAILED: {len(failed)} of {len(results)} rows, {on}: {'; '.join(failed)}"
    return f"GATE PASSED: all {len(results)} rows, {on}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--binary", type=Path,
                        default=ROOT / "thaw-viewer/target/debug/thaw-viewer",
                        help="viewer built with --features expedition")
    parser.add_argument("--mission", action="append", metavar="ID",
                        help="mission to play; repeat for several (default: every shipped one)")
    parser.add_argument("--config", type=Path,
                        help="start from this config, under the one --mission's rules")
    parser.add_argument("--set", action="append", type=parse_set, default=[], dest="sets",
                        metavar="PATH=V[,V]", help="change or sweep a parameter; repeatable")
    parser.add_argument("--crew", choices=("crew", "commander", "both"), default="both")
    parser.add_argument("--difficulty", choices=(*MUST_WIN, "all"), default="standard")
    parser.add_argument("--players", help="default: the gate's players for each difficulty")
    parser.add_argument("--seeds", default="1,2,3,4,5")
    parser.add_argument("--decisions", action="store_true",
                        help="also find when the player had something to decide; slow")
    parser.add_argument("--idea", help="what the skip-idea player leaves out")
    parser.add_argument("--workers", type=int, default=4, help="lab processes at once")
    parser.add_argument("--timeout", type=float, default=1800, help="seconds for one process")
    parser.add_argument("--json-out", type=Path, help="also write every run here")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    missions = args.mission or list(MISSIONS)
    if args.config and len(missions) != 1:
        raise SystemExit("--config needs exactly one --mission")
    cases = []
    try:
        for mission in missions:
            for level in MUST_WIN if args.difficulty == "all" else (args.difficulty,):
                base = load(args.config or mission_file(mission), level)
                if base is None:
                    continue
                for label, config in variants(base, args.sets):
                    for draw in (range(len(REPORTS)) if mission == "conflicting_reports" else [None]):
                        cases.append(Case(mission, label, dumps(config), args.crew, level, draw))
    except ValueError as error:
        raise SystemExit(str(error)) from error
    if not cases:
        raise SystemExit("no mission here has a Hard version: add its .hard.toml first")
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        batches = list(pool.map(lambda case: (play_and_look_away if args.decisions else play)(
            case, args.binary, args.players or players_for(case.mission, case.difficulty), args.seeds, args.idea, args.timeout), cases))
    groups: dict[tuple[str, ...], list[Row]] = {}
    for row in itertools.chain.from_iterable(batches):
        key = (row["mission"], row["variant"], row["mode"], row["difficulty"])
        groups.setdefault(key, []).append(row)
    results = [(key, rows, gate(rows, key[3])) for key, rows in groups.items()]
    print(table(results), end="\n\n")
    if args.json_out:
        args.json_out.write_text(
            json.dumps([row for _, rows, _ in results for row in rows], indent=1) + "\n",
            encoding="utf-8")
    print(verdict(results, args.seeds, partial=args.players is not None))
    return int(any(judged["fails"] for _, _, judged in results))


if __name__ == "__main__":
    sys.exit(main())
