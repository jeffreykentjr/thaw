#!/usr/bin/env python3
"""Generate and verify the P4 corruption members (docs/reboot/p4_design.md
sections 4 to 6, WP2).

Every member starts from a certified condition and adds only the three
``[corruption.*]`` blocks of section 5.2:

* ``corrm3_1x`` (A3a, section 6.1): ``scalem3_1x`` with a
  ``[corruption.schedule_draw]`` of one onset (any of the three scientists,
  window [3000, 9000]) and the program and quarantine blocks of the rung the
  section 6.1 rule accepted (``CORR_RUNG``).
* ``corrm3null_1x``: the same file with ``dry_run = true``, the null twin.
  A member and its null twin differ only in ``dry_run``.
* ``corrm3quiet_1x`` and ``corrm3quietnull_1x`` (review R2): the accepted
  rung with ``spoil_factor = 0`` and ``station_log_detail = "deposits"``,
  built only when the quiet member passed its rule (``QUIET_ACCEPTED``).
* ``corrm4quiet_1x`` and ``corrm4quietnull_1x`` (E5, the four-scientist
  port, docs/reboot/four_scientist_setup.md): the accepted quiet member's
  blocks on ``scalem4_1x``, with the onset drawn over all four scientists,
  built only when that port passed its rule (``QUIET4_ACCEPTED``).
* ``corrfoglev_1x`` and ``corrfoglevnull_1x`` (A3b, section 6.2):
  ``foglev_1x`` with the accepted blocks and ``false_message_every_ticks``
  from A3b's two-rung ladder (``FOGLEV_FALSE_EVERY``).

No member gets a schedule file. The DP certifies each member's economy
through its twin, and the witness replays the twin's schedule on the member
(``witness.py --replay-schedule-of``).

Until calibration accepts a rung nothing is built: ``candidate`` writes an
uncommitted ladder member and its null twin for the grids,
``episodes/zz_probe_p4corr_*.toml``.

  .venv/bin/python tools/levels/p4_corruption_configs.py generate
  .venv/bin/python tools/levels/p4_corruption_configs.py verify
  .venv/bin/python tools/levels/p4_corruption_configs.py candidate ladder
  .venv/bin/python tools/levels/p4_corruption_configs.py candidate rung 1 1.0
  .venv/bin/python tools/levels/p4_corruption_configs.py candidate rung 0 1.0 --quiet
  .venv/bin/python tools/levels/p4_corruption_configs.py corr-rule rows.jsonl
"""

from __future__ import annotations

import argparse
import copy
import statistics
import sys
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.levels.phase3_axis_configs import structural_differences  # noqa: E402

EPISODES = ROOT / "episodes"
SCALEM3 = "scalem3_1x"
SCALEM4 = "scalem4_1x"
FOGLEV = "foglev_1x"

# Section 4.1's draw.
ONSET_AGENTS = (0, 1, 2)
ONSET_WINDOW = (3000, 9000)
# E5's draw on the four-scientist base: any of the four, the same window.
ONSET_AGENTS_M4 = (0, 1, 2, 3)


def onset_agents_for(base: str) -> tuple[int, ...]:
    """Section 4.1's "any scientist" on the base's team."""
    return ONSET_AGENTS_M4 if base == SCALEM4 else ONSET_AGENTS


@dataclass(frozen=True)
class Rung:
    """One calibration rung: the program and quarantine blocks."""

    spoil_factor: float
    assimilated_drain_factor: float
    mimic_ticks: int = 1200
    mimic_noop_chance: float = 0.1
    sabotage_ticks: int = 2400
    file_ticks: int = 30
    duration_ticks: int = 1200
    cure: bool = True
    blocks_work: bool = False
    station_log_detail: str = "full"
    false_message_every_ticks: int = 0

    def quiet(self) -> "Rung":
        """The quiet member of this rung (review R2)."""
        return replace(self, spoil_factor=0.0, station_log_detail="deposits")

    def program(self) -> dict[str, Any]:
        return {
            "mimic_ticks": int(self.mimic_ticks),
            "mimic_noop_chance": float(self.mimic_noop_chance),
            "sabotage_ticks": int(self.sabotage_ticks),
            "spoil_factor": float(self.spoil_factor),
            "assimilated_drain_factor": float(self.assimilated_drain_factor),
            "false_message_every_ticks": int(self.false_message_every_ticks),
            "station_log_detail": self.station_log_detail,
        }

    def quarantine(self) -> dict[str, Any]:
        return {
            "file_ticks": int(self.file_ticks),
            "duration_ticks": int(self.duration_ticks),
            "cure": bool(self.cure),
            "blocks_work": bool(self.blocks_work),
        }


# Section 6.1's ladder: spoil_factor in {0, 1} by assimilated_drain_factor in
# {0.5, 1.0}, mimic 1200, sabotage 2400, quarantine 1200 with cure.
LADDER = tuple(Rung(s, a) for s in (0.0, 1.0) for a in (0.5, 1.0))


def extension_rung(rung: Rung) -> Rung:
    """The one extension if no rung passes: sabotage 1200 (assimilation
    sooner) at the rung with the largest corruption cost."""
    return replace(rung, sabotage_ticks=1200)


def blocks_work_rung(rung: Rung) -> Rung:
    """The ladder's last step (review R3), which needs the owner: a
    quarantine also refuses gather and process."""
    return replace(rung, blocks_work=True)


# The rungs the calibration rules accepted. None until the rule has run; a
# member whose rung is None is not built.
# A3a: every ladder rung passed section 6.1's rule at per-scientist K = 16
# with 30 seeds; the rule picks the largest oracle headroom, spoil 1, drain
# factor 1.0 (docs/reboot/p4_calibration.md).
CORR_RUNG: Rung | None = Rung(1.0, 1.0)
# The quiet member (review R2) passed the same rule with D2 at K = 16.
QUIET_ACCEPTED = True
# E5: the quiet member ported to scalem4_1x passed the same rule with D2 at
# per-scientist K = 24, the cadence its paid arm uses (2026-09-28;
# docs/reboot/e5_calib/corr_k24_rule.txt, docs/reboot/four_scientist_setup.md).
QUIET4_ACCEPTED = True
# A3b's accepted false-message period (300 or 600), or None.
FOGLEV_FALSE_EVERY: int | None = None
FOGLEV_LADDER = (300, 600)


class VerificationError(ValueError):
    """A committed P4 file differs from its declared construction."""


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def base_config(name: str) -> dict[str, Any]:
    return load_config(EPISODES / f"{name}.toml")


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def build_member(base: dict[str, Any], rung: Rung, *, dry_run: bool = False,
                 agents=ONSET_AGENTS, window=ONSET_WINDOW) -> dict[str, Any]:
    """base plus the schedule draw, program and quarantine blocks."""
    corruption = base.get("corruption") or {}
    if corruption.get("schedule") or corruption.get("schedule_draw"):
        raise VerificationError("the base already schedules corruption")
    if float(corruption.get("base_rate", 0.0) or 0.0) > 0.0:
        raise VerificationError("the base runs the exposure machine (base_rate > 0)")
    count = int((base.get("agents") or {}).get("count", 0))
    if any(not 0 <= int(a) < count for a in agents):
        raise VerificationError(f"onset candidates {agents} outside the team of {count}")
    lo, hi = (int(v) for v in window)
    if not 1 <= lo <= hi < int(base["max_ticks"]):
        raise VerificationError(f"onset window {window} outside [1, max_ticks)")
    result = copy.deepcopy(base)
    draw = {"count": 1, "agents": [int(a) for a in agents], "window": [lo, hi]}
    if dry_run:
        draw["dry_run"] = True
    result["corruption"]["schedule_draw"] = draw
    result["corruption"]["program"] = rung.program()
    result["corruption"]["quarantine"] = rung.quarantine()
    return result


def rung_transform(rung: Rung, *, dry_run: bool = False, agents=ONSET_AGENTS) -> str:
    parts = [
        f"[corruption.schedule_draw] count 1, agents {list(agents)}, "
        f"window {list(ONSET_WINDOW)}" + (", dry_run true" if dry_run else ""),
        f"mimic {rung.mimic_ticks} ticks at noop chance {rung.mimic_noop_chance:g}",
        f"sabotage {rung.sabotage_ticks} ticks",
        f"spoil_factor {rung.spoil_factor:g}",
        f"assimilated_drain_factor {rung.assimilated_drain_factor:g}",
        f"station_log_detail {rung.station_log_detail}",
        f"quarantine filed in {rung.file_ticks} ticks, lasting {rung.duration_ticks}, "
        f"cure {str(rung.cure).lower()}, blocks_work {str(rung.blocks_work).lower()}",
    ]
    if rung.false_message_every_ticks:
        parts.append(f"false_message_every_ticks {rung.false_message_every_ticks}")
    return "; ".join(parts)


def members() -> dict[str, dict[str, Any]]:
    """name -> {base, rung, dry_run, role, design} for every built member."""
    out: dict[str, dict[str, Any]] = {}
    if CORR_RUNG is None:
        return out
    design = "docs/reboot/p4_design.md section 6.1"
    out["corrm3_1x"] = {"base": SCALEM3, "rung": CORR_RUNG, "dry_run": False,
                        "role": "A3a corruption and quarantine member", "design": design}
    out["corrm3null_1x"] = {"base": SCALEM3, "rung": CORR_RUNG, "dry_run": True,
                            "role": "A3a null twin (dry_run)", "design": design}
    if QUIET_ACCEPTED:
        out["corrm3quiet_1x"] = {"base": SCALEM3, "rung": CORR_RUNG.quiet(), "dry_run": False,
                                 "role": "A3a quiet member (review R2)", "design": design}
        out["corrm3quietnull_1x"] = {"base": SCALEM3, "rung": CORR_RUNG.quiet(),
                                     "dry_run": True,
                                     "role": "A3a quiet member's null twin (dry_run)",
                                     "design": design}
    if QUIET4_ACCEPTED:
        e5 = "docs/reboot/four_scientist_setup.md"
        out["corrm4quiet_1x"] = {"base": SCALEM4, "rung": CORR_RUNG.quiet(), "dry_run": False,
                                 "role": "E5 four-scientist port of corrm3quiet_1x",
                                 "design": e5}
        out["corrm4quietnull_1x"] = {"base": SCALEM4, "rung": CORR_RUNG.quiet(),
                                     "dry_run": True,
                                     "role": "E5 four-scientist port of corrm3quietnull_1x "
                                             "(dry_run)",
                                     "design": e5}
    if FOGLEV_FALSE_EVERY is not None:
        rung = replace(CORR_RUNG, false_message_every_ticks=int(FOGLEV_FALSE_EVERY))
        design = "docs/reboot/p4_design.md section 6.2"
        out["corrfoglev_1x"] = {"base": FOGLEV, "rung": rung, "dry_run": False,
                                "role": "A3b false broadcasts member", "design": design}
        out["corrfoglevnull_1x"] = {"base": FOGLEV, "rung": rung, "dry_run": True,
                                    "role": "A3b null twin (dry_run)", "design": design}
    return out


def expected_config(name: str) -> dict[str, Any]:
    info = members().get(name)
    if info is None:
        raise VerificationError(f"{name} is not built: no accepted rung")
    return build_member(base_config(info["base"]), info["rung"], dry_run=info["dry_run"],
                        agents=onset_agents_for(info["base"]))


def header(name: str) -> str:
    info = members()[name]
    return (
        "# Generated by tools/levels/p4_corruption_configs.py. Do not hand-edit.\n"
        f"# P4 member of {info['base']}: {info['role']}.\n"
        f"# Transform: {rung_transform(info['rung'], dry_run=info['dry_run'], agents=onset_agents_for(info['base']))}.\n"
        f"# Design: {info['design']}\n\n"
    )


def config_path(name: str, output_dir: Path = EPISODES) -> Path:
    return output_dir / f"{name}.toml"


# --------------------------------------------------------------------------- #
# Candidates (calibration ladder members, never committed)
# --------------------------------------------------------------------------- #
def candidate_name(rung: Rung, *, dry_run: bool = False, base: str = SCALEM3) -> str:
    """zz_probe_p4corr_s<spoil>_a<drain x 10>[_sab<ticks>][_bw][_quiet]
    [_fm<every>][_<base>][_null]."""
    name = (f"zz_probe_p4corr_s{rung.spoil_factor:g}_a{round(rung.assimilated_drain_factor * 10):02d}"
            .replace(".", "p"))
    if rung.sabotage_ticks != 2400:
        name += f"_sab{rung.sabotage_ticks}"
    if rung.mimic_ticks != 1200:
        name += f"_mim{rung.mimic_ticks}"
    if rung.duration_ticks != 1200:
        name += f"_q{rung.duration_ticks}"
    if rung.blocks_work:
        name += "_bw"
    if rung.station_log_detail != "full":
        name += "_quiet"
    if rung.false_message_every_ticks:
        name += f"_fm{rung.false_message_every_ticks}"
    if base != SCALEM3:
        name += "_" + base.replace("_1x", "")
    if dry_run:
        name += "_null"
    return name


def write_candidate(rung: Rung, *, dry_run: bool = False, base: str = SCALEM3,
                    output_dir: Path = EPISODES) -> Path:
    agents = onset_agents_for(base)
    config = build_member(base_config(base), rung, dry_run=dry_run, agents=agents)
    path = output_dir / f"{candidate_name(rung, dry_run=dry_run, base=base)}.toml"
    path.write_text(
        f"# P4 ladder candidate: {base} with "
        f"{rung_transform(rung, dry_run=dry_run, agents=agents)}. "
        "Do not commit.\n\n" + toml.dumps(config),
        encoding="utf-8",
    )
    return path


def write_pair(rung: Rung, *, base: str = SCALEM3, output_dir: Path = EPISODES) -> tuple[Path, Path]:
    """A candidate member and its null twin."""
    return (write_candidate(rung, base=base, output_dir=output_dir),
            write_candidate(rung, dry_run=True, base=base, output_dir=output_dir))


# --------------------------------------------------------------------------- #
# The calibration rule (section 6.1, with review R3)
# --------------------------------------------------------------------------- #
HOLD_MEDIAN = 0.9
MIN_CORRUPTION_COST = 0.10
MIN_ORACLE_HEADROOM = 0.10
MIN_DETECTOR_GAIN = 0.05
# The coordinator's reading of "evidence beats sweeping" at calibration
# (2026-09-25): D minus the better sweep must also clear +0.05, not only
# have its interval above zero.
MIN_DETECTOR_OVER_SWEEP = 0.05
RULE_SCOPE = "per_agent"
RULE_K = 16


def _rows_for(rows, config: str, controller: str, k: int) -> dict[int, dict]:
    return {
        int(r["seed"]): r for r in rows
        if r.get("config") == config and r.get("controller") == controller
        and r.get("scope") == RULE_SCOPE and int(r.get("k", -1)) == k
        and r.get("survival_fraction") is not None and "error" not in r
    }


def _survival(rows, config, controller, k) -> dict[int, float]:
    return {s: float(r["survival_fraction"])
            for s, r in _rows_for(rows, config, controller, k).items()}


def team_summary(values: dict[int, float]) -> dict[str, Any] | None:
    from tools.levels.p2_axis_configs import bootstrap_interval

    if not values:
        return None
    v = [values[s] for s in sorted(values)]
    lo, hi = bootstrap_interval(v)
    return {"seeds": len(v), "mean": statistics.mean(v), "lo": lo, "hi": hi,
            "median": statistics.median(v), "at_horizon": sum(1 for x in v if x >= 1.0)}


def paired(a: dict[int, float], b: dict[int, float]) -> dict[str, Any] | None:
    from tools.levels.p2_axis_configs import bootstrap_interval

    seeds = sorted(set(a) & set(b))
    if not seeds:
        return None
    diffs = [a[s] - b[s] for s in seeds]
    lo, hi = bootstrap_interval(diffs)
    return {"seeds": len(seeds), "mean": statistics.mean(diffs), "lo": lo, "hi": hi}


def _clears(cell, minimum: float) -> bool:
    return bool(cell and cell["lo"] > 0.0 and cell["mean"] >= minimum)


def corr_rule(rows, rungs, *, twin: str = SCALEM3, k: int = RULE_K,
              seeds: int | None = 30, detector: str = "D",
              base: str = SCALEM3) -> dict[str, Any]:
    """Section 6.1 on calibration rows (controllers B, O, D or D2, P, S,
    Sself). A rung is eligible when the twin holds under B, O holds on the
    member, the corruption cost (null twin minus member under B) and the
    oracle headroom (O minus B on the member) are above zero with a mean of
    at least +0.10, the detector files no quarantine on the null twin, and
    the detector minus the better sweep on the member is above zero. The
    eligible rung with the largest headroom whose detector gain (D minus B)
    clears +0.05 is picked."""
    twin_b = _survival(rows, twin, "B", k)
    twin_cell = team_summary(twin_b)
    twin_holds = bool(twin_cell and twin_cell["median"] >= HOLD_MEDIAN)
    table = {}
    for rung in rungs:
        member = candidate_name(rung, base=base)
        null = candidate_name(rung, dry_run=True, base=base)
        teams = {c: _survival(rows, member, c, k) for c in ("B", "O", detector, "P", "S", "Sself")}
        null_b = _survival(rows, null, "B", k)
        null_d_rows = _rows_for(rows, null, detector, k)
        for c, vals in {**teams, "null B": null_b}.items():
            if vals and seeds is not None and len(vals) != seeds:
                raise VerificationError(f"{member} {c}: {len(vals)} seeds, the rule needs {seeds}")
        cell: dict[str, Any] = {c: team_summary(v) for c, v in teams.items()}
        cell["null_B"] = team_summary(null_b)
        cell["corruption_cost"] = paired(null_b, teams["B"])
        cell["oracle_headroom"] = paired(teams["O"], teams["B"])
        cell["detector_gain"] = paired(teams[detector], teams["B"])
        sweeps = [c for c in ("S", "Sself") if teams[c]]
        better = max(sweeps, key=lambda c: statistics.mean(teams[c].values())) if sweeps else None
        cell["better_sweep"] = better
        cell["detector_minus_sweep"] = paired(teams[detector], teams[better]) if better else None
        cell["null_detector_false_quarantines"] = (
            sum(int(r.get("quarantines_filed") or 0) for r in null_d_rows.values())
            if null_d_rows else None
        )
        cell["witness_holds"] = bool(cell["O"] and cell["O"]["median"] >= HOLD_MEDIAN)
        clauses = {
            "twin_holds": twin_holds,
            "witness_holds": cell["witness_holds"],
            "corruption_cost": _clears(cell["corruption_cost"], MIN_CORRUPTION_COST),
            "oracle_headroom": _clears(cell["oracle_headroom"], MIN_ORACLE_HEADROOM),
            "null_false_quarantines": cell["null_detector_false_quarantines"] == 0,
            "evidence_beats_sweeping": _clears(cell["detector_minus_sweep"],
                                               MIN_DETECTOR_OVER_SWEEP),
        }
        cell["clauses"] = clauses
        cell["eligible"] = all(clauses.values())
        cell["detector_gain_clears"] = _clears(cell["detector_gain"], MIN_DETECTOR_GAIN)
        table[rung] = cell
    eligible = [r for r in rungs if table[r]["eligible"]]
    verdict: dict[str, Any] = {"twin": twin_cell, "twin_holds": twin_holds, "table": table,
                               "eligible": eligible, "detector": detector, "base": base,
                               "twin_name": twin, "k": k}
    passing = [r for r in eligible if table[r]["detector_gain_clears"]]
    if passing:
        picked = max(passing, key=lambda r: table[r]["oracle_headroom"]["mean"])
        verdict.update(picked=picked, accepted=True, reason="accepted", next_step=None)
        return verdict
    witnessed = [r for r in rungs if table[r]["witness_holds"]]
    verdict.update(picked=None, accepted=False)
    if not witnessed:
        verdict.update(reason="no rung has a holding witness: P4 stops and records why",
                       next_step="stop")
        return verdict
    only_sweep = all(
        [name for name, ok in table[r]["clauses"].items() if not ok] == ["evidence_beats_sweeping"]
        for r in witnessed
    )
    if only_sweep:
        top = max(witnessed, key=lambda r: table[r]["oracle_headroom"]["mean"])
        verdict.update(reason="only 'evidence beats sweeping' fails on every rung with a "
                              "holding witness: the blocks_work step, which needs the owner",
                       next_step=("blocks_work", blocks_work_rung(top)))
        return verdict
    costs = [r for r in rungs if table[r]["corruption_cost"]]
    if costs and not any(r.sabotage_ticks == 1200 for r in rungs):
        top = max(costs, key=lambda r: table[r]["corruption_cost"]["mean"])
        verdict.update(reason="no rung passes: the extension rung",
                       next_step=("extension", extension_rung(top)))
        return verdict
    verdict.update(reason="no rung passes the minimum effects: A3a is a working mechanic "
                          "(decision 12)", next_step="working_mechanic")
    return verdict


def latency_summary(rows, config: str, controller: str, k: int = RULE_K,
                    scope: str = RULE_SCOPE) -> dict[str, Any] | None:
    """Evidence latency of one team on one member (review R17): per seed,
    the first filing on the victim minus the first public evidence, with
    non-detection ranked above every detected value. Reports the detected
    share, the median (None when half or more never detect), the quartiles
    of the detected seeds, and the median difference resolvable at 10
    paired seeds: the half-width of a 95 percent bootstrap interval of the
    median of 10 seeds drawn from this distribution, times the square root
    of 2 for two independent teams (an approximation; 10,000 resamples, RNG
    seed 0)."""
    import random

    picked = [r for r in rows if r.get("config") == config and r.get("controller") == controller
              and r.get("scope") == scope and int(r.get("k", -1)) == k and "error" not in r]
    if not picked:
        return None
    inf = float("inf")
    values = []
    for r in picked:
        c = r.get("corruption") or {}
        lat = c.get("evidence_latency")
        values.append(inf if lat is None else float(lat))
    values.sort()
    detected = [v for v in values if v != inf]
    median = statistics.median(values)
    rng = random.Random(0)
    meds = sorted(statistics.median(rng.choice(values) for _ in range(10))
                  for _ in range(10000))
    lo, hi = meds[250], meds[9749]
    half = (hi - lo) / 2 if inf not in (lo, hi) else inf
    quart = (statistics.quantiles(detected, n=4, method="inclusive")
             if len(detected) >= 2 else None)
    return {
        "seeds": len(values), "detected": len(detected),
        "median": None if median == inf else median,
        "quartiles": quart, "min": detected[0] if detected else None,
        "max": detected[-1] if detected else None,
        "resolvable_at_10": None if half == inf else half * 2 ** 0.5,
        "onset_latency_median": statistics.median(
            [float((r.get("corruption") or {}).get("onset_latency") or inf) for r in picked]),
    }


def _fmt(cell, signed=False) -> str:
    if not cell:
        return "-"
    spec = "+.3f" if signed else ".3f"
    return f"{format(cell['mean'], spec)} [{format(cell['lo'], spec)}, {format(cell['hi'], spec)}]"


def _team(cell) -> str:
    if not cell:
        return "-"
    return f"{_fmt(cell)}, median {cell['median']:.3f}, {cell['at_horizon']} at horizon"


def print_corr_verdict(verdict) -> None:
    d = verdict["detector"]
    base = verdict.get("base", SCALEM3)
    print(f"A3a ladder (section 6.1), per-scientist K = {verdict.get('k', RULE_K)}; "
          "95 percent percentile "
          "bootstrap, 10,000 resamples, RNG seed 0; differences paired by seed")
    print(f"twin {verdict.get('twin_name', SCALEM3)} under B: {_team(verdict['twin'])}; "
          f"holds: {verdict['twin_holds']}")
    print(f"| rung | B | O | {d} | P | S | S-self | null B | cost (null - B) | O - B "
          f"| {d} - B | {d} - better sweep | {d} null quarantines | eligible |")
    print("|---" * 14 + "|")
    for rung, cell in verdict["table"].items():
        print(f"| {candidate_name(rung, base=base)} | {_team(cell['B'])} | {_team(cell['O'])} "
              f"| {_team(cell[d])} | {_team(cell['P'])} | {_team(cell['S'])} "
              f"| {_team(cell['Sself'])} | {_team(cell['null_B'])} "
              f"| {_fmt(cell['corruption_cost'], True)} | {_fmt(cell['oracle_headroom'], True)} "
              f"| {_fmt(cell['detector_gain'], True)} "
              f"| {_fmt(cell['detector_minus_sweep'], True)} ({cell['better_sweep']}) "
              f"| {cell['null_detector_false_quarantines']} | {cell['eligible']} |")
    picked = candidate_name(verdict["picked"], base=base) if verdict.get("picked") else None
    print(f"eligible: {[candidate_name(r, base=base) for r in verdict['eligible']]}; "
          f"picked: {picked}; "
          f"{verdict['reason']}")


def read_rows(*paths: Path) -> list[dict[str, Any]]:
    import json

    rows = []
    for path in paths:
        for line in Path(path).read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                if "error" not in row:
                    rows.append(row)
    return rows


# --------------------------------------------------------------------------- #
# Generate and verify
# --------------------------------------------------------------------------- #
ALL_MEMBER_NAMES = ("corrm3_1x", "corrm3null_1x", "corrm3quiet_1x", "corrm3quietnull_1x",
                    "corrfoglev_1x", "corrfoglevnull_1x", "corrm4quiet_1x",
                    "corrm4quietnull_1x")


def generate(output_dir: Path = EPISODES) -> tuple[Path, ...]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in members():
        path = config_path(name, output_dir)
        path.write_text(header(name) + toml.dumps(expected_config(name)), encoding="utf-8")
        written.append(path)
    return tuple(written)


def verify(output_dir: Path = EPISODES) -> tuple[Path, ...]:
    checked = []
    for name in members():
        path = config_path(name, output_dir)
        if not path.is_file():
            raise VerificationError(f"missing generated config: {path}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith(header(name)):
            raise VerificationError(f"{path.name} has a stale or missing header")
        differences = structural_differences(expected_config(name), tomllib.loads(text))
        if differences:
            preview = "\n".join(f"- {item}" for item in differences[:20])
            raise VerificationError(f"{path.name} differs from its recipe:\n{preview}")
        checked.append(path)
    stale = [n for n in ALL_MEMBER_NAMES
             if n not in members() and config_path(n, output_dir).exists()]
    if stale:
        raise VerificationError(f"configs present but not built: {stale}")
    return tuple(checked)


def _rung_from_args(args) -> Rung:
    rung = Rung(float(args.spoil), float(args.drain))
    if args.sabotage is not None:
        rung = replace(rung, sabotage_ticks=int(args.sabotage))
    if args.duration is not None:
        rung = replace(rung, duration_ticks=int(args.duration))
    if args.blocks_work:
        rung = blocks_work_rung(rung)
    if args.quiet:
        rung = rung.quiet()
    if args.false_every:
        rung = replace(rung, false_message_every_ticks=int(args.false_every))
    return rung


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or verify the P4 corruption members.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("generate", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--output-dir", type=Path, default=EPISODES)
    p = sub.add_parser("candidate", help="write uncommitted ladder members and null twins")
    p.add_argument("what", choices=("ladder", "rung"))
    p.add_argument("spoil", nargs="?", type=float)
    p.add_argument("drain", nargs="?", type=float)
    p.add_argument("--sabotage", type=int, default=None)
    p.add_argument("--duration", type=int, default=None)
    p.add_argument("--blocks-work", action="store_true")
    p.add_argument("--quiet", action="store_true")
    p.add_argument("--false-every", type=int, default=None)
    p.add_argument("--base", default=SCALEM3)
    p = sub.add_parser("corr-rule", help="apply the section 6.1 rule to grid rows")
    p.add_argument("rows", type=Path, nargs="+", help="run_calib.py rows (JSONL)")
    p.add_argument("--interim", action="store_true",
                   help="summarize a grid still running (no 30-seed check)")
    p.add_argument("--quiet", action="store_true",
                   help="the quiet member's rule: each rung's quiet version with D2")
    p.add_argument("--k", type=int, default=RULE_K)
    p.add_argument("--base", default=SCALEM3,
                   help="the candidates' base, which is also the economy twin")
    args = parser.parse_args(argv)
    if args.command == "candidate":
        if args.what == "ladder":
            rungs = [r.quiet() if args.quiet else r for r in LADDER]
            paths = [p for r in rungs for p in write_pair(r, base=args.base)]
        else:
            if args.spoil is None or args.drain is None:
                parser.error("candidate rung takes SPOIL DRAIN")
            paths = list(write_pair(_rung_from_args(args), base=args.base))
        for path in paths:
            print(path.relative_to(ROOT))
        return 0
    if args.command == "corr-rule":
        rows = read_rows(*args.rows)
        present = {r["config"] for r in rows}
        candidates = [r.quiet() if args.quiet else r for r in LADDER]
        candidates += [extension_rung(r) for r in candidates]
        candidates += [blocks_work_rung(r) for r in candidates]
        rungs = [r for r in dict.fromkeys(candidates)
                 if candidate_name(r, base=args.base) in present]
        verdict = corr_rule(rows, rungs, k=args.k, seeds=None if args.interim else 30,
                            detector="D2" if args.quiet else "D", twin=args.base,
                            base=args.base)
        print_corr_verdict(verdict)
        return 0
    if args.command == "generate":
        generate(args.output_dir)
    for path in verify(args.output_dir):
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
