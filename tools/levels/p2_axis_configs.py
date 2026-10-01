#!/usr/bin/env python3
"""Generate and verify the P2 axis members (docs/reboot/p2_design.md, WP1).

Every member starts from a certified condition and changes only the fields
its card declares:

* ``deplete_1x`` (B1a, section 4.1): ``econ_m133_b50_1x`` plus one
  ``[[disasters]]`` entry, an ``at_tick`` plague on the zone-3 cryo node with
  ``convert_to_xenoflora = false``. The tick is chosen by the pre-declared rule
  of section 4.1 and is ``DEPLETE_TICK`` below; when no candidate tick passes
  the rule (fallback (b)) the member is not built and ``DEPLETE_TICK`` is
  None. ``candidate`` writes the ladder's uncommitted probe members.
* ``scalem3_1x`` and ``scalem4_1x`` (B2b, section 4.4): ``econ_m133_b50_1x``
  with N scientists, and the three drains, every node's ``quantity_max`` and
  ``regen_rate``, every subsystem's ``initial_buffer`` and ``buffer_max`` and
  ``outpost.processing_slots`` (rounded) multiplied by N / 2, so the load, the
  runway and the processing capacity per scientist match the base.
* ``frontfog_1x`` (B1b's optional composite, section 4.2): ``fog_r60_1x`` with
  the ``[thaw]`` block of ``thaw_econ133_1x``. Its schedule is a byte copy of
  ``thaw_econ133_1x``'s with its own ``config`` field, as for the P1 fog
  members, because fog changes nothing a planned schedule does.

The deplete and ladder schedules come from the DP searches of section 8. A
search that finishes is committed as the optimizer wrote it; one stopped by
its wall-clock budget is rebuilt with ``schedule-from-progress`` from the best
schedule in its progress trace, re-verified by the optimizer, and marked with
``optimality_status = "budget_exhausted"`` and its stop reason and states
visited.

  .venv/bin/python tools/levels/p2_axis_configs.py generate
  .venv/bin/python tools/levels/p2_axis_configs.py verify
  .venv/bin/python tools/levels/p2_axis_configs.py candidate 6000
  .venv/bin/python tools/levels/p2_axis_configs.py compare-witness OUT.json
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.levels.phase3_axis_configs import structural_differences  # noqa: E402

EPISODES = ROOT / "episodes"
SCHEDULES = EPISODES / "schedules"
TIGHT = "econ_m133_b50_1x"
THAW = "thaw_econ133_1x"
FOG_R60 = "fog_r60_1x"
LANES = ("thermal", "power", "biofilter")

# Section 4.1: the candidate ticks of the pre-declared ladder.
PLAGUE_LADDER = (3000, 4500, 6000, 7500, 9000, 12000, 15000)
PLAGUE_ZONE = 3
PLAGUE_RESOURCE = "cryo_crystal"
# The tick the rule accepted, or None under fallback (b). Set from the WP1 run
# recorded in docs/reboot/p2_wp1/plague_rule.md.
DEPLETE_TICK: int | None = 12000

SCALE_MEMBERS = {"scalem3_1x": 3, "scalem4_1x": 4}


class VerificationError(ValueError):
    """A committed P2 file differs from its declared construction."""


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def base_config(name: str) -> dict[str, Any]:
    return load_config(EPISODES / f"{name}.toml")


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def plague_entry(tick: int) -> dict[str, Any]:
    return {
        "id": 0,
        "trigger": {"type": "at_tick", "tick": int(tick)},
        "effect": {
            "type": "plague",
            "resource_type": PLAGUE_RESOURCE,
            "zones": [PLAGUE_ZONE],
            "convert_to_xenoflora": False,
        },
    }


def build_plague_member(base: dict[str, Any], tick: int) -> dict[str, Any]:
    """base plus one at_tick plague on the zone-3 cryo node at tick."""
    if base.get("disasters"):
        raise VerificationError("the plague base already has disasters")
    nodes = [
        n for n in base["resources"]
        if n["zone_id"] == PLAGUE_ZONE and n["resource_type"] == PLAGUE_RESOURCE
    ]
    if len(nodes) != 1:
        raise VerificationError(
            f"the plague base must have exactly one zone-{PLAGUE_ZONE} "
            f"{PLAGUE_RESOURCE} node"
        )
    if not 0 < int(tick) < int(base["max_ticks"]):
        raise VerificationError(f"plague tick {tick} outside the horizon")
    result = copy.deepcopy(base)
    result["disasters"] = [plague_entry(tick)]
    return result


def build_scale_member(base: dict[str, Any], n: int) -> dict[str, Any]:
    """base with n scientists and drains, supply, buffers and processing
    slots scaled by n / base count (section 4.4)."""
    result = copy.deepcopy(base)
    base_count = int(base["agents"]["count"])
    factor = n / base_count
    result["agents"]["count"] = int(n)
    outpost = result["outpost"]
    for lane in LANES:
        for key in ("drain_rate", "initial_buffer", "buffer_max"):
            outpost[lane][key] *= factor
    outpost["processing_slots"] = round(outpost["processing_slots"] * factor)
    for node in result["resources"]:
        node["quantity_max"] *= factor
        node["regen_rate"] *= factor
    return result


def build_frontfog(fog: dict[str, Any], thaw: dict[str, Any]) -> dict[str, Any]:
    """fog_r60_1x with thaw_econ133_1x's [thaw] block."""
    result = copy.deepcopy(fog)
    result["thaw"] = copy.deepcopy(thaw["thaw"])
    return result


def members() -> dict[str, dict[str, Any]]:
    """name -> {base, transform text, design section} for every built member."""
    out: dict[str, dict[str, Any]] = {}
    if DEPLETE_TICK is not None:
        out["deplete_1x"] = {
            "base": TIGHT,
            "transform": (
                f"one [[disasters]] entry, an at_tick plague on the zone-{PLAGUE_ZONE} "
                f"{PLAGUE_RESOURCE} node at tick {DEPLETE_TICK}, "
                "convert_to_xenoflora = false"
            ),
            "role": "B1a depletion member; the tick is the section 4.1 rule's",
            "design": "docs/reboot/p2_design.md section 4.1",
        }
    for name, n in SCALE_MEMBERS.items():
        out[name] = {
            "base": TIGHT,
            "transform": (
                f"agents.count = {n}; the three drains, every initial_buffer and "
                f"buffer_max, every node's quantity_max and regen_rate x {n / 2:g}; "
                f"outpost.processing_slots = round(2 x {n / 2:g})"
            ),
            "role": f"B2b matched scale ladder, N = {n}",
            "design": "docs/reboot/p2_design.md section 4.4",
        }
    out["frontfog_1x"] = {
        "base": FOG_R60,
        "transform": f"[thaw] block of {THAW}",
        "role": "B1b composite: the thaw ramp under fog with the fog messaging budget",
        "design": "docs/reboot/p2_design.md section 4.2",
    }
    return out


def expected_config(name: str) -> dict[str, Any]:
    if name == "deplete_1x":
        if DEPLETE_TICK is None:
            raise VerificationError("deplete_1x is not built (fallback (b))")
        return build_plague_member(base_config(TIGHT), DEPLETE_TICK)
    if name in SCALE_MEMBERS:
        return build_scale_member(base_config(TIGHT), SCALE_MEMBERS[name])
    if name == "frontfog_1x":
        return build_frontfog(base_config(FOG_R60), base_config(THAW))
    raise VerificationError(f"unknown P2 member: {name}")


def header(name: str) -> str:
    info = members()[name]
    return (
        "# Generated by tools/levels/p2_axis_configs.py. Do not hand-edit.\n"
        f"# P2 member of {info['base']}: {info['role']}.\n"
        f"# Transform: {info['transform']}.\n"
        f"# Design: {info['design']}\n\n"
    )


def config_path(name: str, output_dir: Path = EPISODES) -> Path:
    return output_dir / f"{name}.toml"


def schedule_path(name: str, schedule_dir: Path = SCHEDULES) -> Path:
    return schedule_dir / f"schedule_{name}_exhaustive.json"


def config_field(name: str) -> str:
    return f'"config": "episodes/{name}.toml"'


def frontfog_schedule_bytes() -> bytes:
    """thaw_econ133_1x's schedule, byte for byte, with its config field renamed."""
    source = schedule_path(THAW).read_bytes()
    old = config_field(THAW).encode()
    if source.count(old) != 1:
        raise VerificationError(f"schedule of {THAW} must name its config once")
    return source.replace(old, config_field("frontfog_1x").encode())


# --------------------------------------------------------------------------- #
# Generate and verify
# --------------------------------------------------------------------------- #
def generate(
    output_dir: Path = EPISODES, schedule_dir: Path = SCHEDULES
) -> tuple[Path, ...]:
    """Write every member config and the frontfog_1x schedule copy. The DP
    schedules of the other members are search results and are not written
    here."""
    output_dir.mkdir(parents=True, exist_ok=True)
    schedule_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in members():
        path = config_path(name, output_dir)
        path.write_text(header(name) + toml.dumps(expected_config(name)),
                        encoding="utf-8")
        written.append(path)
    frontfog = schedule_path("frontfog_1x", schedule_dir)
    frontfog.write_bytes(frontfog_schedule_bytes())
    written.append(frontfog)
    return tuple(written)


def verify(
    output_dir: Path = EPISODES, schedule_dir: Path = SCHEDULES
) -> tuple[Path, ...]:
    checked = []
    for name in members():
        path = config_path(name, output_dir)
        if not path.is_file():
            raise VerificationError(f"missing generated config: {path}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith(header(name)):
            raise VerificationError(f"{path.name} has a stale or missing header")
        differences = structural_differences(
            expected_config(name), tomllib.loads(text)
        )
        if differences:
            preview = "\n".join(f"- {item}" for item in differences[:20])
            raise VerificationError(
                f"{path.name} differs from its recipe:\n{preview}"
            )
        checked.append(path)
        schedule = schedule_path(name, schedule_dir)
        if not schedule.is_file():
            raise VerificationError(f"missing schedule: {schedule}")
        if name == "frontfog_1x":
            if schedule.read_bytes() != frontfog_schedule_bytes():
                raise VerificationError(
                    f"{schedule.name} is not a byte copy of {THAW}'s schedule "
                    "with its config field renamed"
                )
        else:
            payload = json.loads(schedule.read_text())
            if payload.get("config") != f"episodes/{name}.toml":
                raise VerificationError(
                    f"{schedule.name} names {payload.get('config')!r}"
                )
            if int(payload.get("agents", -1)) != int(
                expected_config(name)["agents"]["count"]
            ):
                raise VerificationError(f"{schedule.name} has the wrong team size")
        checked.append(schedule)
    stale = [
        n for n in ("deplete_1x",)
        if n not in members() and config_path(n, output_dir).exists()
    ]
    if stale:
        raise VerificationError(f"configs present but not built: {stale}")
    return tuple(checked)


def write_candidate(tick: int, output_dir: Path = EPISODES) -> Path:
    """An uncommitted plague ladder member, episodes/zz_probe_p2plague_t<T>.toml."""
    path = output_dir / f"zz_probe_p2plague_t{int(tick)}.toml"
    path.write_text(
        f"# P2 plague ladder candidate: {TIGHT} with an at_tick plague on the "
        f"zone-{PLAGUE_ZONE} cryo node at tick {int(tick)}. Do not commit.\n\n"
        + toml.dumps(build_plague_member(base_config(TIGHT), tick)),
        encoding="utf-8",
    )
    return path


# --------------------------------------------------------------------------- #
# Schedules from a budget-stopped search
# --------------------------------------------------------------------------- #
STATES_RE = re.compile(r"states: (\d+),")
VERIFY_RE = re.compile(r"(FEASIBLE|INFEASIBLE)\S*\s+dp_min=\S+\s+verified_min=([0-9.]+)")


def last_states_logged(log_text: str) -> int | None:
    """The optimizer prints its state count every 100000 states; the last one
    printed is a lower bound on the states the search visited."""
    found = STATES_RE.findall(log_text)
    return int(found[-1]) if found else None


def schedule_from_progress(
    config: Path,
    progress: Path,
    log: Path,
    out: Path,
    *,
    config_name: str,
    wall_seconds: float,
    budget_seconds: float,
    seeded_from: str | None,
) -> dict[str, Any]:
    """Rebuild the best schedule of a stopped search and verify it.

    The progress trace holds every improvement the search found; its last
    record is the best complete schedule. The optimizer re-simulates it in
    --verify-only mode, which writes the same per-round trace a finished
    search writes, and the solver metadata is set to what the search did.
    """
    records = [json.loads(line) for line in progress.read_text().splitlines()
               if line.strip()]
    if not records:
        raise VerificationError(f"{progress}: the search found no schedule")
    best = records[-1]
    with tempfile.TemporaryDirectory() as tmp:
        rounds_path = Path(tmp) / "rounds.json"
        rounds_path.write_text(json.dumps({"rounds": best["rounds"]}))
        trace_path = Path(tmp) / "trace.json"
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "dp_schedule_optimizer.py"),
             str(config), "--verify-only", str(rounds_path),
             "--trace-out", str(trace_path)],
            cwd=ROOT, capture_output=True, text=True, timeout=600,
        )
        if proc.returncode != 0:
            raise VerificationError(proc.stderr[-2000:])
        payload = json.loads(trace_path.read_text())
    if payload["verdict"] != "feasible":
        raise VerificationError(f"{progress}: best schedule does not verify")
    states = last_states_logged(log.read_text())
    ordered: dict[str, Any] = {}
    for key, value in payload.items():
        ordered[key] = value
    ordered["config"] = f"episodes/{config_name}.toml"
    ordered["dp_min"] = float(best["best_overall_min"])
    ordered["solver_mode"] = "exhaustive_max_min"
    ordered["objective"] = "maximize_minimum_subsystem_buffer"
    ordered["optimality_status"] = "budget_exhausted"
    ordered["stop_reason"] = "wall_clock_budget"
    ordered["states_visited"] = states
    ordered["states_visited_note"] = (
        "last count the optimizer logged (every 100000 states) before the "
        "budget stopped it; a lower bound"
    )
    ordered["solve_wall_seconds"] = float(wall_seconds)
    ordered["search_budget_seconds"] = float(budget_seconds)
    ordered["best_found_at_wall_seconds"] = float(best["wall_elapsed_s"])
    ordered["best_found_at_states"] = int(best["states_visited"])
    if seeded_from:
        ordered["seeded_from"] = seeded_from
    for key in ("objective_ceiling", "objective_upper_bound"):
        if ordered.get(key) is None:
            ordered.pop(key, None)
    out.write_text(json.dumps(ordered, indent=2, default=str))
    return ordered


def finished_schedule(trace: Path, out: Path, *, config_name: str,
                      seeded_from: str | None) -> dict[str, Any]:
    """A finished search's --trace-out file with its config field set."""
    payload = json.loads(trace.read_text())
    payload["config"] = f"episodes/{config_name}.toml"
    if seeded_from:
        payload["seeded_from"] = seeded_from
    out.write_text(json.dumps(payload, indent=2, default=str))
    return payload


# --------------------------------------------------------------------------- #
# The section 4.1 rule
# --------------------------------------------------------------------------- #
BOOT_RESAMPLES = 10_000
ELIGIBLE_VERIFIED_MIN = 5.0
HOLD_MEDIAN = 0.9
RULE_CADENCE = ("per_agent", 32)
TIE_CADENCE = ("global", 16)


def bootstrap_interval(values: list[float]) -> tuple[float, float]:
    """95 percent percentile bootstrap of the mean over seeds (10,000
    resamples, RNG seed 0), as tools/probes/p2/summarize.py and p1_phaseA.md."""
    import random

    if len(set(values)) == 1:
        return (values[0], values[0])
    rng = random.Random(0)
    n = len(values)
    means = sorted(
        sum(rng.choice(values) for _ in range(n)) / n for _ in range(BOOT_RESAMPLES)
    )
    return (means[int(0.025 * BOOT_RESAMPLES)], means[int(0.975 * BOOT_RESAMPLES) - 1])


def candidate_name(tick: int) -> str:
    return f"zz_probe_p2plague_t{int(tick)}"


def plague_costs(rows: list[dict[str, Any]], controller: str, scope: str,
                 k: int) -> dict[int, dict[str, Any]]:
    """Seed-paired plague cost (twin minus member) per ladder tick."""
    import statistics

    def surv(config: str) -> dict[int, float]:
        return {
            int(r["seed"]): float(r["survival_fraction"])
            for r in rows
            if r["config"] == config and r["controller"] == controller
            and r["scope"] == scope and int(r["k"]) == k
            and r.get("survival_fraction") is not None
        }

    twin = surv(TIGHT)
    out: dict[int, dict[str, Any]] = {}
    for tick in PLAGUE_LADDER:
        member = surv(candidate_name(tick))
        seeds = sorted(set(twin) & set(member))
        if not seeds:
            continue
        diffs = [twin[s] - member[s] for s in seeds]
        lo, hi = bootstrap_interval(diffs)
        out[tick] = {
            "seeds": len(seeds),
            "twin_mean": statistics.mean(twin[s] for s in seeds),
            "twin_median": statistics.median(twin[s] for s in seeds),
            "member_mean": statistics.mean(member[s] for s in seeds),
            "cost": statistics.mean(diffs),
            "cost_lo": lo,
            "cost_hi": hi,
        }
    return out


def apply_plague_rule(
    rows: list[dict[str, Any]], dp: dict[str, dict[str, Any]], seeds: int = 30
) -> dict[str, Any]:
    """Section 4.1: eligible ticks certify with verified_min at least 5 and a
    winning K = 1 replay; the eligible tick with the largest v1 cost at
    per-scientist K = 32 (ties to the larger cost at global K = 16) is
    accepted if its interval is above zero and the twin holds under v1 at
    that cadence."""
    rule = plague_costs(rows, "v1", *RULE_CADENCE)
    tie = plague_costs(rows, "v1", *TIE_CADENCE)
    for tick, cell in rule.items():
        if cell["seeds"] != seeds:
            raise VerificationError(
                f"tick {tick}: {cell['seeds']} paired seeds, the rule needs {seeds}")
    eligible = [
        t for t in PLAGUE_LADDER
        if t in rule
        and float(dp.get(str(t), {}).get("verified_min") or 0.0) >= ELIGIBLE_VERIFIED_MIN
        and dp.get(str(t), {}).get("replay_win") is True
    ]
    verdict: dict[str, Any] = {"eligible": eligible, "rule": rule, "tie": tie}
    if not eligible:
        verdict.update(picked=None, accepted=False,
                       reason="no eligible tick: fallback (b)")
        return verdict
    picked = max(
        eligible,
        key=lambda t: (round(rule[t]["cost"], 12),
                       round(tie.get(t, {}).get("cost", float("-inf")), 12)),
    )
    cell = rule[picked]
    above = cell["cost_lo"] > 0.0
    holds = cell["twin_median"] >= HOLD_MEDIAN
    verdict.update(
        picked=picked,
        accepted=bool(above and holds),
        reason=(
            "accepted" if above and holds else
            "picked tick's cost interval is not above zero: fallback (b)"
            if not above else
            "the twin does not hold under v1 at per-scientist K = 32: fallback (b)"
        ),
    )
    return verdict


def print_plague_table(rows: list[dict[str, Any]], dp: dict[str, dict[str, Any]],
                       verdict: dict[str, Any]) -> None:
    def fmt(cell: dict[str, Any] | None) -> str:
        if not cell:
            return "-"
        return f"{cell['cost']:+.3f} [{cell['cost_lo']:+.3f}, {cell['cost_hi']:+.3f}]"

    cells = {
        (c, s, k): plague_costs(rows, c, s, k)
        for c in ("v1", "v2") for s, k in (RULE_CADENCE, TIE_CADENCE)
    }
    print("plague cost = twin minus member, seed-paired; 95 percent percentile "
          "bootstrap, 10,000 resamples, RNG seed 0")
    print("| tick | DP verified_min | DP search | K = 1 replay | v1 per-sci K = 32 "
          "| v1 global K = 16 | v2 per-sci K = 32 | v2 global K = 16 |")
    print("|---|---|---|---|---|---|---|---|")
    for tick in PLAGUE_LADDER:
        d = dp.get(str(tick), {})
        vmin = d.get("verified_min")
        print(
            f"| {tick} | {'none' if vmin is None else f'{vmin:.2f}'} "
            f"| {d.get('search', '-')} "
            f"| {'win' if d.get('replay_win') else '-' if d.get('replay_win') is None else 'loss'} "
            f"| {fmt(cells[('v1', *RULE_CADENCE)].get(tick))} "
            f"| {fmt(cells[('v1', *TIE_CADENCE)].get(tick))} "
            f"| {fmt(cells[('v2', *RULE_CADENCE)].get(tick))} "
            f"| {fmt(cells[('v2', *TIE_CADENCE)].get(tick))} |"
        )
    for c in ("v1", "v2"):
        for s, k in (RULE_CADENCE, TIE_CADENCE):
            any_cell = next(iter(cells[(c, s, k)].values()), None)
            if any_cell:
                print(f"twin {c} {s} K = {k}: mean {any_cell['twin_mean']:.3f}, "
                      f"median {any_cell['twin_median']:.3f}, "
                      f"{any_cell['seeds']} seeds")
    print(f"eligible: {verdict['eligible']}")
    print(f"picked: {verdict['picked']}; {verdict['reason']}")


# --------------------------------------------------------------------------- #
# Witness
# --------------------------------------------------------------------------- #
ECONOMY_FIELDS = ("outcome", "survival_ticks", "metrics_sha256_nowall",
                  "metrics_records_hashed", "episode_score_sha256")


def compare_witness(record: dict[str, Any], reference: dict[str, Any]) -> list[str]:
    """frontfog_1x under dp_replay must play exactly as thaw_econ133_1x:
    same outcome, survival, metrics hash and score hash (section 10). Its
    snapshot hashes differ by design and are not compared."""
    member = record["conditions"].get("frontfog_1x")
    base = reference["conditions"].get(THAW)
    if member is None:
        return ["frontfog_1x: not in the record"]
    if base is None:
        return [f"{THAW}: not in the reference"]
    return [
        f"frontfog_1x: {field} {member.get(field)!r} != {THAW} {base.get(field)!r}"
        for field in ECONOMY_FIELDS
        if member.get(field) != base.get(field)
    ]


def witness_statement(reference: Path) -> str:
    """What the P2 witness record claims (docs/reboot/p2_design.md section 10)."""
    return (
        "Each P2 member replays its own exhaustive schedule with dp_replay at "
        "K = 1 and wins with no overrun: deplete_1x (plague at tick "
        f"{DEPLETE_TICK}, section 4.1 rule), scalem3_1x and scalem4_1x (the "
        "matched scale ladder), and frontfog_1x. frontfog_1x's outcome, "
        "survival ticks, metrics hash and score hash equal "
        f"{THAW}'s in {reference.name}, checked by "
        "tools/levels/p2_axis_configs.py compare-witness: fog changes nothing "
        "the planned schedule does. Its snapshot hashes differ from "
        f"{THAW}'s by design: PerceptionRange is a saved component, and the "
        "perception stream advances once per node in view."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate or verify the P2 axis members."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("generate", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--output-dir", type=Path, default=EPISODES)
        p.add_argument("--schedule-dir", type=Path, default=SCHEDULES)
    p = sub.add_parser("candidate", help="write an uncommitted plague ladder member")
    p.add_argument("tick", type=int)
    p = sub.add_parser("schedule-from-progress")
    p.add_argument("config", type=Path)
    p.add_argument("progress", type=Path)
    p.add_argument("log", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--config-name", required=True)
    p.add_argument("--wall-seconds", type=float, required=True)
    p.add_argument("--budget-seconds", type=float, required=True)
    p.add_argument("--seeded-from", default=None)
    p = sub.add_parser("schedule-from-trace")
    p.add_argument("trace", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--config-name", required=True)
    p.add_argument("--seeded-from", default=None)
    p = sub.add_parser("plague-rule", help="apply the section 4.1 rule")
    p.add_argument("rows", type=Path, help="run_grid.py rows (JSONL)")
    p.add_argument("dp", type=Path, help="per-tick DP results (JSON)")
    p = sub.add_parser("compare-witness")
    p.add_argument("record", type=Path)
    p.add_argument("--annotate", action="store_true",
                   help="when the check passes, write the section 10 "
                   "statement into the record")
    p.add_argument("--reference", type=Path,
                   default=ROOT / "docs" / "reboot" / "witness" / "bevy019_full.json")
    args = parser.parse_args(argv)

    if args.command == "candidate":
        print(write_candidate(args.tick).relative_to(ROOT))
        return 0
    if args.command == "schedule-from-progress":
        payload = schedule_from_progress(
            args.config, args.progress, args.log, args.out,
            config_name=args.config_name, wall_seconds=args.wall_seconds,
            budget_seconds=args.budget_seconds, seeded_from=args.seeded_from,
        )
        print(f"{args.out}: verified_min {payload['verified_min']:.2f}, "
              f"dp_min {payload['dp_min']:.2f}")
        return 0
    if args.command == "schedule-from-trace":
        payload = finished_schedule(args.trace, args.out,
                                    config_name=args.config_name,
                                    seeded_from=args.seeded_from)
        print(f"{args.out}: verified_min {payload['verified_min']:.2f}")
        return 0
    if args.command == "plague-rule":
        rows = [json.loads(line) for line in args.rows.read_text().splitlines()
                if line.strip()]
        rows = [r for r in rows if "error" not in r]
        dp = json.loads(args.dp.read_text())
        verdict = apply_plague_rule(rows, dp)
        print_plague_table(rows, dp, verdict)
        return 0
    if args.command == "compare-witness":
        problems = compare_witness(
            json.loads(args.record.read_text()),
            json.loads(args.reference.read_text()),
        )
        if problems:
            for line in problems:
                print(line, file=sys.stderr)
            return 1
        print(f"frontfog_1x plays as {THAW} in {args.reference.name}")
        if args.annotate:
            record = json.loads(args.record.read_text())
            record["statement"] = witness_statement(args.reference)
            args.record.write_text(
                json.dumps(record, indent=2, sort_keys=True) + "\n")
            print(f"annotated {args.record}")
        return 0
    if args.command == "generate":
        generate(args.output_dir, args.schedule_dir)
    paths = verify(args.output_dir, args.schedule_dir)
    for path in paths:
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
