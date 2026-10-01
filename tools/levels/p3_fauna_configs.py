#!/usr/bin/env python3
"""Generate and verify the P3 fauna members (docs/reboot/p3_design.md, WP2).

Every member starts from a certified condition and changes only the fields
its card declares:

* ``levm3_1x`` (B3b, section 6.1): ``scalem3_1x`` with
  ``fauna.natural_spawns = false`` and a ``[fauna.schedule_draw]`` of
  leviathans in zone 3. The draw's count, window and departure time are the
  rung the section 6.1 rule accepted (``LEV_RUNG``), recorded in
  docs/reboot/p3_calibration.md.
* ``stkm2_1x`` (B3a, section 6.2): ``econ_m133_b50_1x`` with
  ``fauna.natural_spawns = false``, two ``[[fauna.schedule]]`` stalkers from
  tick 1 (zone 3, the near cryo, and zone 1, geothermal and xenoflora), and
  the stationary threshold and strike damage of the rung the section 6.2 rule
  accepted (``STK_RUNG``). Built only when the rule accepted a rung; under
  the fallback (B3a certified as a working mechanic with no gate run) the
  member is the fallback's recorded rung, or absent when ``STK_RUNG`` is None.
* ``foglev_1x`` (A1 amendment, section 6.3): ``levm3_1x`` with
  ``agents.perception_range = 60`` and ``agents.perception_noise_range =
  10000`` (P1's fog fields). The messaging budget stays the three-scientist
  map's (10 units, refilling 1 per tick), as the A1 legibility set states.
* ``fogm3_1x`` (A1's map twin): ``scalem3_1x`` with the same two fog fields,
  so it is ``foglev_1x`` without leviathans.
* ``levm4_1x``, ``foglev4_1x`` and ``fogm4_1x`` (E5, the four-scientist
  port, docs/reboot/four_scientist_setup.md): the same three constructions
  on ``scalem4_1x``, the four-scientist member of P2's matched scale ladder,
  with the rung the E5 calibration accepted (``LEV4_RUNG``). Built only when
  that rung is set.

No member gets a schedule file. The DP certifies each member's economy
through its fauna-free twin, and the witness replays the twin's certified
schedule on the member with ``witness.py --replay-schedule-of`` (decision 9),
so no copy can read as a certificate the DP never gave.

``candidate`` writes an uncommitted ladder member for calibration,
``episodes/zz_probe_p3lev_*.toml`` or ``episodes/zz_probe_p3stk_*.toml``.

  .venv/bin/python tools/levels/p3_fauna_configs.py generate
  .venv/bin/python tools/levels/p3_fauna_configs.py verify
  .venv/bin/python tools/levels/p3_fauna_configs.py candidate lev 1800 2
  .venv/bin/python tools/levels/p3_fauna_configs.py candidate stk 45 25
"""

from __future__ import annotations

import argparse
import copy
import sys
import tomllib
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
TIGHT = "econ_m133_b50_1x"

LEV_ZONE = 3
# Section 6.1's ladder: (departure, count, first_tick, last_tick, min_gap).
LEV_LADDER = (
    (900, 2, 2000, 14000, 2000),
    (1800, 2, 2000, 14000, 2000),
    (3600, 2, 2000, 14000, 2000),
)
# Added before the ladder runs when B3b's cadence falls back to K = 16
# (review R17), and the one extension rung if no rung passes (review R1).
LEV_K16_RUNG = (3600, 3, 1000, 16000, 2000)
LEV_EXTENSION_RUNG = (7200, 2, 2000, 14000, 2000)

# Section 6.2's ladder: stationary threshold by strike damage (percent of
# max energy), stalkers in zone 3 and zone 1 from tick 1.
STK_ZONES = (3, 1)
STK_THRESHOLDS = (45, 60)
STK_DAMAGES = (25, 40)

FOG_RANGE = 60.0
FOG_NOISE_RANGE = 10000.0

# The rungs the calibration rules accepted (docs/reboot/p3_calibration.md).
# None until the rule has run; a member whose rung is None is not built.
# B3b: the redesign round's candidate (c), leviathans in the station zone
# (zone 0), declared at per-scientist K = 16, passed the section 6.1 rule
# with the minimum effect on departure 1800 (docs/reboot/p3_calibration.md).
# Candidate (b) passed only at the ceiling and was not accepted.
LEV_RUNG: tuple[int, int, int, int, int] | None = (1800, 2, 2000, 14000, 2000)
# The leviathan zone of the accepted member.
LEV_MEMBER_ZONE = 0
# The minimum joint-action value a pass needs (coordinator, 2026-09-25): R
# minus W must be above zero with its interval and at least this large, so
# that model runs at 10 seeds can see the effect.
MIN_JOINT_ACTION_VALUE = 0.03
# B3a fell back (no rung eligible); the coordinator certified threshold 45,
# damage 40 (the largest threat cost) as the working member, 2026-09-24.
STK_RUNG: tuple[int, int] | None = (45, 40)
# E5, the four-scientist port (docs/reboot/four_scientist_setup.md): the
# rung the section 6.1 rule (choosing oracle, minimum effect) accepted on
# scalem4_1x at per-scientist K = 16, in LEV4_ZONE, with the repel quorum
# LEV4_QUORUM (None keeps the base's repel_threshold). Accepted 2026-09-28:
# twin 1.000, choosing oracle 1.000 (30 of 30 at the horizon), wait-out cost
# +0.331 [+0.257, +0.413], R minus W +0.136 [+0.066, +0.217], at the base's
# quorum of three (docs/reboot/e5_calib/lev4_q3_rule.txt).
LEV4_RUNG: tuple[int, int, int, int, int] | None = (1800, 2, 2000, 14000, 2000)
LEV4_ZONE = 0
LEV4_QUORUM: int | None = None


class VerificationError(ValueError):
    """A committed P3 file differs from its declared construction."""


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def base_config(name: str) -> dict[str, Any]:
    return load_config(EPISODES / f"{name}.toml")


def slack(rung) -> int:
    """The spacing draw's slack (section 5.1): negative means the rung
    cannot be drawn."""
    departure, count, first, last, gap = rung
    return (last - first) - (count - 1) * (departure + gap)


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def build_leviathan_member(base: dict[str, Any], rung, zone: int = LEV_ZONE,
                           quorum: int | None = None) -> dict[str, Any]:
    """base plus natural_spawns = false and a schedule_draw of leviathans in
    zone (3 by default) with the rung's departure, count, window and gap.
    quorum, when given, replaces fauna.repel_threshold (E5's all-scientist
    variant); None keeps the base's."""
    departure, count, first, last, gap = (int(v) for v in rung)
    if slack(rung) < 0:
        raise VerificationError(f"rung {rung} cannot be drawn (negative slack)")
    threshold = int(base["fauna"]["repel_threshold"]) if quorum is None else int(quorum)
    if int(base["agents"]["count"]) < threshold or threshold < 1:
        raise VerificationError("the team cannot repel a leviathan")
    fauna = base["fauna"]
    if fauna.get("schedule") or fauna.get("schedule_draw"):
        raise VerificationError("the leviathan base already schedules fauna")
    result = copy.deepcopy(base)
    result["fauna"]["natural_spawns"] = False
    if quorum is not None:
        result["fauna"]["repel_threshold"] = threshold
    result["fauna"]["schedule_draw"] = {
        "kind": "leviathan",
        "zones": [int(zone)],
        "count": count,
        "first_tick": first,
        "last_tick": last,
        "min_gap": gap,
        "departure_ticks": departure,
    }
    return result


def build_stalker_member(base: dict[str, Any], threshold: int, damage: int) -> dict[str, Any]:
    """base plus natural_spawns = false, one scheduled stalker from tick 1 in
    each of STK_ZONES, and the rung's threshold and strike damage."""
    fauna = base["fauna"]
    if fauna.get("schedule") or fauna.get("schedule_draw"):
        raise VerificationError("the stalker base already schedules fauna")
    result = copy.deepcopy(base)
    result["fauna"]["natural_spawns"] = False
    result["fauna"]["stalker_stationary_threshold"] = int(threshold)
    result["fauna"]["stalker_strike_damage"] = float(damage)
    result["fauna"]["schedule"] = [
        {"kind": "stalker", "zone": int(zone), "at_tick": 1} for zone in STK_ZONES
    ]
    return result


def build_fogged(base: dict[str, Any]) -> dict[str, Any]:
    """base with P1's fog fields: perception range 60, noise range 10000."""
    result = copy.deepcopy(base)
    result["agents"]["perception_range"] = FOG_RANGE
    result["agents"]["perception_noise_range"] = FOG_NOISE_RANGE
    return result


def lev_transform(rung, zone: int = LEV_ZONE, quorum: int | None = None) -> str:
    departure, count, first, last, gap = rung
    return (
        "fauna.natural_spawns = false; [fauna.schedule_draw] kind leviathan, "
        f"zones [{int(zone)}], count {count}, arrivals in [{first}, {last}], "
        f"min_gap {gap}, departure_ticks {departure}"
        + ("" if quorum is None else f"; fauna.repel_threshold = {int(quorum)}")
    )


def stk_transform(threshold, damage) -> str:
    zones = " and ".join(str(z) for z in STK_ZONES)
    return (
        "fauna.natural_spawns = false; one [[fauna.schedule]] stalker from "
        f"tick 1 in zone {zones}; stalker_stationary_threshold = {threshold}; "
        f"stalker_strike_damage = {damage}"
    )


def members() -> dict[str, dict[str, Any]]:
    """name -> {base, transform, role, design} for every built member."""
    out: dict[str, dict[str, Any]] = {}
    if LEV_RUNG is not None:
        out["levm3_1x"] = {
            "base": SCALEM3,
            "transform": lev_transform(LEV_RUNG, LEV_MEMBER_ZONE),
            "role": ("B3b joint action member, leviathans in the station zone, declared "
                     "at per-scientist K = 16; the rung is the section 6.1 rule's"),
            "design": "docs/reboot/p3_design.md section 6.1",
        }
        out["foglev_1x"] = {
            "base": "levm3_1x",
            "transform": (
                f"agents.perception_range = {FOG_RANGE:g}; "
                f"agents.perception_noise_range = {FOG_NOISE_RANGE:g}"
            ),
            "role": "A1 amendment: the leviathan member under fog",
            "design": "docs/reboot/p3_design.md section 6.3",
        }
    out["fogm3_1x"] = {
        "base": SCALEM3,
        "transform": (
            f"agents.perception_range = {FOG_RANGE:g}; "
            f"agents.perception_noise_range = {FOG_NOISE_RANGE:g}"
        ),
        "role": "A1 map twin: foglev_1x without leviathans",
        "design": "docs/reboot/p3_design.md section 6.3",
    }
    if LEV4_RUNG is not None:
        e5 = "docs/reboot/four_scientist_setup.md"
        out["levm4_1x"] = {
            "base": SCALEM4,
            "transform": lev_transform(LEV4_RUNG, LEV4_ZONE, LEV4_QUORUM),
            "role": ("E5 four-scientist port of levm3_1x, declared at per-scientist "
                     "K = 16; the rung is the section 6.1 rule's on this base"),
            "design": e5,
        }
        out["foglev4_1x"] = {
            "base": "levm4_1x",
            "transform": (
                f"agents.perception_range = {FOG_RANGE:g}; "
                f"agents.perception_noise_range = {FOG_NOISE_RANGE:g}"
            ),
            "role": "E5 four-scientist port of foglev_1x: the leviathan member under fog",
            "design": e5,
        }
        out["fogm4_1x"] = {
            "base": SCALEM4,
            "transform": (
                f"agents.perception_range = {FOG_RANGE:g}; "
                f"agents.perception_noise_range = {FOG_NOISE_RANGE:g}"
            ),
            "role": "E5 four-scientist port of fogm3_1x: foglev4_1x without leviathans",
            "design": e5,
        }
    if STK_RUNG is not None:
        out["stkm2_1x"] = {
            "base": TIGHT,
            "transform": stk_transform(*STK_RUNG),
            "role": ("B3a threat response member, certified as a working mechanic "
                     "with no gate run (section 6.2 fallback)"),
            "design": "docs/reboot/p3_design.md section 6.2",
        }
    return out


def expected_config(name: str) -> dict[str, Any]:
    if name == "levm3_1x":
        if LEV_RUNG is None:
            raise VerificationError("levm3_1x is not built: no accepted rung")
        return build_leviathan_member(base_config(SCALEM3), LEV_RUNG, LEV_MEMBER_ZONE)
    if name == "foglev_1x":
        return build_fogged(expected_config("levm3_1x"))
    if name == "fogm3_1x":
        return build_fogged(base_config(SCALEM3))
    if name == "levm4_1x":
        if LEV4_RUNG is None:
            raise VerificationError("levm4_1x is not built: no accepted rung")
        return build_leviathan_member(base_config(SCALEM4), LEV4_RUNG, LEV4_ZONE, LEV4_QUORUM)
    if name == "foglev4_1x":
        return build_fogged(expected_config("levm4_1x"))
    if name == "fogm4_1x":
        if LEV4_RUNG is None:
            raise VerificationError("fogm4_1x is not built: no accepted LEV4 rung")
        return build_fogged(base_config(SCALEM4))
    if name == "stkm2_1x":
        if STK_RUNG is None:
            raise VerificationError("stkm2_1x is not built: no accepted rung")
        return build_stalker_member(base_config(TIGHT), *STK_RUNG)
    raise VerificationError(f"unknown P3 member: {name}")


def twin_of(name: str) -> str:
    """The fauna-free twin whose certified schedule the member replays."""
    return {"levm3_1x": SCALEM3, "foglev_1x": SCALEM3, "fogm3_1x": SCALEM3,
            "stkm2_1x": TIGHT, "levm4_1x": SCALEM4, "foglev4_1x": SCALEM4,
            "fogm4_1x": SCALEM4}[name]


def header(name: str) -> str:
    info = members()[name]
    return (
        "# Generated by tools/levels/p3_fauna_configs.py. Do not hand-edit.\n"
        f"# P3 member of {info['base']}: {info['role']}.\n"
        f"# Transform: {info['transform']}.\n"
        f"# Design: {info['design']}\n\n"
    )


def config_path(name: str, output_dir: Path = EPISODES) -> Path:
    return output_dir / f"{name}.toml"


# --------------------------------------------------------------------------- #
# Candidates (calibration ladder members, never committed)
# --------------------------------------------------------------------------- #
def lev_candidate_name(rung, base: str = SCALEM3, zone: int = LEV_ZONE,
                       quorum: int | None = None) -> str:
    """zz_probe_p3lev_d<D>_c<count>[_w<first>_<last>_g<gap>][_m<N>][_z<zone>]
    [_q<quorum>]; the base suffix is m<N> for scalem<N>_1x other than
    scalem3_1x, and _q<quorum> marks a changed repel threshold."""
    departure, count, first, last, gap = rung
    name = f"zz_probe_p3lev_d{departure}_c{count}"
    if (first, last, gap) != (2000, 14000, 2000):
        name += f"_w{first}_{last}_g{gap}"
    if base != SCALEM3:
        name += "_" + base.replace("scale", "").replace("_1x", "")
    if int(zone) != LEV_ZONE:
        name += f"_z{int(zone)}"
    if quorum is not None:
        name += f"_q{int(quorum)}"
    return name


def stk_candidate_name(threshold, damage) -> str:
    return f"zz_probe_p3stk_t{int(threshold)}_s{int(damage)}"


def write_lev_candidate(rung, output_dir: Path = EPISODES, fogged: bool = False,
                        base: str = SCALEM3, zone: int = LEV_ZONE,
                        quorum: int | None = None) -> Path:
    config = build_leviathan_member(base_config(base), rung, zone, quorum)
    name = lev_candidate_name(rung, base, zone, quorum)
    if fogged:
        config = build_fogged(config)
        name += "_fog"
    path = output_dir / f"{name}.toml"
    path.write_text(
        f"# P3 B3b ladder candidate: {base} with {lev_transform(rung, zone, quorum)}"
        + ("; fogged" if fogged else "") + ". Do not commit.\n\n" + toml.dumps(config),
        encoding="utf-8",
    )
    return path


def fog_candidate_name(base: str) -> str:
    """zz_probe_p3fog_<m<N>>: a base with P1's fog fields and no fauna, the
    A1 map twin of a leviathan candidate on that base."""
    return "zz_probe_p3fog_" + base.replace("scale", "").replace("_1x", "")


def write_fog_candidate(base: str, output_dir: Path = EPISODES) -> Path:
    path = output_dir / f"{fog_candidate_name(base)}.toml"
    path.write_text(
        f"# P3 A1 map twin candidate: {base} with agents.perception_range = "
        f"{FOG_RANGE:g}; agents.perception_noise_range = {FOG_NOISE_RANGE:g}. "
        "Do not commit.\n\n" + toml.dumps(build_fogged(base_config(base))),
        encoding="utf-8",
    )
    return path


def write_stk_candidate(threshold, damage, output_dir: Path = EPISODES,
                        fogged: bool = False) -> Path:
    config = build_stalker_member(base_config(TIGHT), threshold, damage)
    name = stk_candidate_name(threshold, damage)
    if fogged:
        config = build_fogged(config)
        name += "_fog"
    path = output_dir / f"{name}.toml"
    path.write_text(
        f"# P3 B3a ladder candidate: {TIGHT} with {stk_transform(threshold, damage)}"
        + ("; fogged" if fogged else "") + ". Do not commit.\n\n" + toml.dumps(config),
        encoding="utf-8",
    )
    return path


# --------------------------------------------------------------------------- #
# The calibration rules (sections 6.1 and 6.2)
# --------------------------------------------------------------------------- #
HOLD_MEDIAN = 0.9
RULE_SCOPE = "per_agent"


def _survival(rows, config: str, controller: str, k: int) -> dict[int, float]:
    return {
        int(r["seed"]): float(r["survival_fraction"])
        for r in rows
        if r.get("config") == config and r.get("controller") == controller
        and r.get("scope") == RULE_SCOPE and int(r.get("k", -1)) == k
        and r.get("survival_fraction") is not None and "error" not in r
    }


def team_summary(values: dict[int, float]) -> dict[str, Any] | None:
    """Mean with its 95 percent bootstrap interval, median, seeds and the
    count at the horizon."""
    import statistics

    from tools.levels.p2_axis_configs import bootstrap_interval

    if not values:
        return None
    v = [values[s] for s in sorted(values)]
    lo, hi = bootstrap_interval(v)
    return {"seeds": len(v), "mean": statistics.mean(v), "lo": lo, "hi": hi,
            "median": statistics.median(v), "at_horizon": sum(1 for x in v if x >= 1.0)}


def paired(a: dict[int, float], b: dict[int, float]) -> dict[str, Any] | None:
    """a minus b, paired by seed, with its 95 percent bootstrap interval."""
    import statistics

    from tools.levels.p2_axis_configs import bootstrap_interval

    seeds = sorted(set(a) & set(b))
    if not seeds:
        return None
    diffs = [a[s] - b[s] for s in seeds]
    lo, hi = bootstrap_interval(diffs)
    return {"seeds": len(seeds), "mean": statistics.mean(diffs), "lo": lo, "hi": hi}


def choosing_oracle(rows, name: str, k: int, w: dict[int, float]) -> dict[int, float]:
    """The oracle that chooses per leviathan between rallying and waiting
    (redesign round, 2026-09-24): per seed, the best of W (wait on every
    one) and every oracle plan run (O rallies on every one; O:<plan> rallies
    on the leviathans marked R). Only seeds with every plan present count."""
    plans = {c for r in rows if r.get("config") == name
             for c in [r.get("controller")] if c == "O" or str(c).startswith("O:")}
    runs = [_survival(rows, name, c, k) for c in sorted(plans)] + [w]
    seeds = set.intersection(*(set(r) for r in runs)) if runs else set()
    return {s: max(r[s] for r in runs) for s in seeds}


def lev_rule(rows, rungs, *, twin: str = SCALEM3, k: int = 32,
             seeds: int = 30, base: str = SCALEM3, zone: int = LEV_ZONE,
             choosing: bool = False, min_effect: float = 0.0,
             quorum: int | None = None) -> dict[str, Any]:
    """Section 6.1: a rung is eligible when the twin holds under v1 (median
    at least 0.9), O holds on the member (median at least 0.9) and the
    wait-out cost (twin under v1 minus member under W, seed-paired) has an
    interval above zero. Among eligible rungs the one with the largest
    joint-action value (R minus W on the member) is picked, and accepted if
    that interval is above zero. With choosing, O is the oracle that picks
    per leviathan between rallying and waiting (choosing_oracle)."""
    twin_v1 = _survival(rows, twin, "v1", k)
    twin_cell = team_summary(twin_v1)
    twin_holds = bool(twin_cell and twin_cell["median"] >= HOLD_MEDIAN)
    table = {}
    for rung in rungs:
        name = lev_candidate_name(rung, base, zone, quorum)
        teams = {c: _survival(rows, name, c, k) for c in ("W", "R", "O")}
        if choosing:
            teams["O_always"] = teams["O"]
            teams["O"] = choosing_oracle(rows, name, k, teams["W"])
        for c, vals in teams.items():
            if vals and seeds is not None and len(vals) != seeds:
                raise VerificationError(f"{name} {c}: {len(vals)} seeds, the rule needs {seeds}")
        cell = {c: team_summary(v) for c, v in teams.items()}
        cell["wait_out_cost"] = paired(twin_v1, teams["W"])
        cell["joint_action_value"] = paired(teams["R"], teams["W"])
        cell["oracle_gap"] = paired(teams["O"], teams["R"])
        cell["witness_holds"] = bool(cell["O"] and cell["O"]["median"] >= HOLD_MEDIAN)
        cell["eligible"] = bool(
            twin_holds and cell["witness_holds"] and cell["wait_out_cost"]
            and cell["wait_out_cost"]["lo"] > 0.0
        )
        table[rung] = cell
    eligible = [r for r in rungs if table[r]["eligible"]]
    verdict: dict[str, Any] = {"twin": twin_cell, "twin_holds": twin_holds,
                               "table": table, "eligible": eligible}
    if not eligible:
        verdict.update(picked=None, accepted=False, reason="no eligible rung")
        return verdict
    picked = max(eligible, key=lambda r: table[r]["joint_action_value"]["mean"])
    value = table[picked]["joint_action_value"]
    above = value["lo"] > 0.0
    large = value["mean"] >= min_effect
    verdict.update(
        picked=picked, accepted=above and large,
        reason=("accepted" if above and large
                else "the picked rung's joint-action value interval is not above zero"
                if not above else
                f"the picked rung's joint-action value is below the minimum {min_effect:+.3f}"),
    )
    return verdict


def stk_rule(rows, rungs, *, twin: str = TIGHT, k: int = 32,
             seeds: int = 30) -> dict[str, Any]:
    """Section 6.2: a rung is eligible when the twin holds under v2 (median
    at least 0.9), T or TO holds on the member, and the threat cost (twin
    under v2 minus member under B, the fauna-blind v2) has an interval
    above zero. The eligible rung with the largest T minus B is picked,
    and accepted if that interval is above zero."""
    twin_v2 = _survival(rows, twin, "v2", k)
    twin_cell = team_summary(twin_v2)
    twin_holds = bool(twin_cell and twin_cell["median"] >= HOLD_MEDIAN)
    table = {}
    for rung in rungs:
        name = stk_candidate_name(*rung)
        teams = {"B": _survival(rows, name, "v2", k), "T": _survival(rows, name, "T", k),
                 "TO": _survival(rows, name, "TO", k)}
        for c, vals in teams.items():
            if vals and seeds is not None and len(vals) != seeds:
                raise VerificationError(f"{name} {c}: {len(vals)} seeds, the rule needs {seeds}")
        cell = {c: team_summary(v) for c, v in teams.items()}
        cell["threat_cost"] = paired(twin_v2, teams["B"])
        cell["threat_value"] = paired(teams["T"], teams["B"])
        cell["oracle_gap"] = paired(teams["TO"], teams["T"])
        cell["witness_holds"] = any(
            cell[c] and cell[c]["median"] >= HOLD_MEDIAN for c in ("T", "TO"))
        cell["eligible"] = bool(
            twin_holds and cell["witness_holds"] and cell["threat_cost"]
            and cell["threat_cost"]["lo"] > 0.0
        )
        table[rung] = cell
    eligible = [r for r in rungs if table[r]["eligible"]]
    verdict: dict[str, Any] = {"twin": twin_cell, "twin_holds": twin_holds,
                               "table": table, "eligible": eligible}
    if not eligible:
        verdict.update(picked=None, accepted=False,
                       reason="no eligible rung: B3a falls back (section 6.2)")
        return verdict
    picked = max(eligible, key=lambda r: table[r]["threat_value"]["mean"])
    above = table[picked]["threat_value"]["lo"] > 0.0
    verdict.update(
        picked=picked, accepted=above,
        reason=("accepted" if above else
                "the picked rung's T minus B interval is not above zero: B3a falls back"),
    )
    return verdict


def _fmt(cell, signed=False) -> str:
    if not cell:
        return "-"
    spec = "+.3f" if signed else ".3f"
    return f"{format(cell['mean'], spec)} [{format(cell['lo'], spec)}, {format(cell['hi'], spec)}]"


def _team(cell) -> str:
    if not cell:
        return "-"
    return f"{_fmt(cell)}, median {cell['median']:.3f}, {cell['at_horizon']} at horizon"


def print_lev_verdict(verdict) -> None:
    twin = verdict["twin"]
    print(f"B3b ladder, {verdict.get('label', 'scalem3_1x, per-scientist K = 32')}, "
          "30 seeds; 95 percent percentile "
          "bootstrap, 10,000 resamples, RNG seed 0; differences paired by seed")
    print(f"twin under v1: {_team(twin)}; holds: {verdict['twin_holds']}")
    choosing = any("O_always" in cell for cell in verdict["table"].values())
    if choosing:
        print("O is the choosing oracle (best of W and every rally plan per seed); "
              "O always = the oracle that rallies on every leviathan")
    print("| rung | W | R | O | wait-out cost (twin - W) | R - W | O - R | O holds | eligible |"
          + (" O always |" if choosing else ""))
    print("|---|---|---|---|---|---|---|---|---|" + ("---|" if choosing else ""))
    for rung, cell in verdict["table"].items():
        extra = f" {_team(cell.get('O_always'))} |" if choosing else ""
        print(f"| D{rung[0]} c{rung[1]} | {_team(cell['W'])} | {_team(cell['R'])} "
              f"| {_team(cell['O'])} | {_fmt(cell['wait_out_cost'], True)} "
              f"| {_fmt(cell['joint_action_value'], True)} "
              f"| {_fmt(cell['oracle_gap'], True)} | {cell['witness_holds']} "
              f"| {cell['eligible']} |" + extra)
    print(f"eligible: {verdict['eligible']}; picked: {verdict['picked']}; {verdict['reason']}")


def print_stk_verdict(verdict) -> None:
    twin = verdict["twin"]
    print("B3a ladder, per-scientist K = 32, 30 seeds; 95 percent percentile "
          "bootstrap, 10,000 resamples, RNG seed 0; differences paired by seed")
    print(f"twin econ_m133_b50_1x under v2: {_team(twin)}; holds: {verdict['twin_holds']}")
    print("| rung | B (v2) | T | TO | threat cost (twin - B) | T - B | TO - T "
          "| T or TO holds | eligible |")
    print("|---|---|---|---|---|---|---|---|---|")
    for rung, cell in verdict["table"].items():
        print(f"| t{rung[0]} s{rung[1]} | {_team(cell['B'])} | {_team(cell['T'])} "
              f"| {_team(cell['TO'])} | {_fmt(cell['threat_cost'], True)} "
              f"| {_fmt(cell['threat_value'], True)} | {_fmt(cell['oracle_gap'], True)} "
              f"| {cell['witness_holds']} | {cell['eligible']} |")
    print(f"eligible: {verdict['eligible']}; picked: {verdict['picked']}; {verdict['reason']}")


def a1_rule(rows, *, member: str = "foglev_1x", twin: str = "fogm3_1x",
            cadences=(("per_agent", 16), ("global", 16))) -> dict[str, Any]:
    """Section 6.3: at one declared cadence, comms (Rc) minus each silent
    team (Wm, avoid with memory; Rm, rally with memory) on the fogged member,
    seed-paired, has an interval above zero, and comms minus Rm on the
    fogged twin does not lie above the member's (its lower bound is not
    above the member's upper bound)."""
    out: dict[str, Any] = {}
    for scope, k in cadences:
        def surv(config, team):
            return {
                int(r["seed"]): float(r["survival_fraction"]) for r in rows
                if r.get("config") == config and r.get("controller") == team
                and r.get("scope") == scope and int(r.get("k", -1)) == k
            }
        cell: dict[str, Any] = {}
        for config in (member, twin):
            cell[config] = {t: team_summary(surv(config, t)) for t in ("Wm", "Rm", "Rc", "Rs")}
        cell["rc_minus_wm"] = paired(surv(member, "Rc"), surv(member, "Wm"))
        cell["rc_minus_rm"] = paired(surv(member, "Rc"), surv(member, "Rm"))
        cell["twin_rc_minus_rm"] = paired(surv(twin, "Rc"), surv(twin, "Rm"))
        a, b, t = cell["rc_minus_wm"], cell["rc_minus_rm"], cell["twin_rc_minus_rm"]
        cell["passes"] = bool(a and b and t and a["lo"] > 0 and b["lo"] > 0
                              and not t["lo"] > b["hi"])
        out[f"{scope} K = {k}"] = cell
    out["passes"] = any(c["passes"] for c in out.values() if isinstance(c, dict))
    return out


def print_a1_verdict(verdict, member="foglev_1x", twin="fogm3_1x") -> None:
    print("A1 amendment (section 6.3), 30 seeds; 95 percent percentile bootstrap, "
          "10,000 resamples, RNG seed 0; differences paired by seed")
    for cadence, cell in verdict.items():
        if not isinstance(cell, dict):
            continue
        print(f"\n{cadence}")
        print("| config | Wm (avoid, memory) | Rm (rally, memory) | Rc (rally, comms) | Rs (shared) |")
        print("|---|---|---|---|---|")
        for config in (member, twin):
            teams = cell[config]
            print(f"| {config} | " + " | ".join(_team(teams[t]) for t in ("Wm", "Rm", "Rc", "Rs"))
                  + " |")
        print(f"Rc - Wm on {member}: {_fmt(cell['rc_minus_wm'], True)}")
        print(f"Rc - Rm on {member}: {_fmt(cell['rc_minus_rm'], True)}")
        print(f"Rc - Rm on {twin}: {_fmt(cell['twin_rc_minus_rm'], True)}")
        print(f"passes: {cell['passes']}")
    print(f"\nA1 pass rule holds at some declared cadence: {verdict['passes']}")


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
def generate(output_dir: Path = EPISODES) -> tuple[Path, ...]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in members():
        path = config_path(name, output_dir)
        path.write_text(header(name) + toml.dumps(expected_config(name)),
                        encoding="utf-8")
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
    stale = [
        n for n in ("levm3_1x", "foglev_1x", "stkm2_1x", "levm4_1x", "foglev4_1x",
                    "fogm4_1x")
        if n not in members() and config_path(n, output_dir).exists()
    ]
    if stale:
        raise VerificationError(f"configs present but not built: {stale}")
    return tuple(checked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or verify the P3 fauna members.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("generate", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--output-dir", type=Path, default=EPISODES)
    p = sub.add_parser("candidate", help="write an uncommitted ladder member")
    p.add_argument("--quorum", type=int, default=None,
                   help="lev: replace fauna.repel_threshold (default: the base's)")
    p.add_argument("card", choices=("lev", "levfog", "stk", "stkfog", "fog"))
    p.add_argument("values", type=int, nargs="*",
                   help="lev: departure count [first last gap]; stk: threshold damage")
    p.add_argument("--base", default=SCALEM3, help="lev: the base (default scalem3_1x)")
    p.add_argument("--zone", type=int, default=LEV_ZONE, help="lev: the leviathan zone")
    p = sub.add_parser("lev-rule", help="apply the section 6.1 rule to grid rows")
    p.add_argument("rows", type=Path, nargs="+", help="run_calib.py rows (JSONL)")
    p.add_argument("--rungs", default="ladder", choices=("ladder", "k16", "extension"),
                   help="ladder: the three rungs; k16: with the K = 16 rung; "
                   "extension: the ladder and the extension rung")
    p.add_argument("--k", type=int, default=32)
    p.add_argument("--interim", action="store_true",
                   help="summarize a grid still running (no 30-seed check)")
    p.add_argument("--base", default=SCALEM3, help="the member's base and twin")
    p.add_argument("--zone", type=int, default=LEV_ZONE)
    p.add_argument("--departures", default=None,
                   help="comma list: rungs (D, 2, 2000, 14000, 2000) instead of --rungs")
    p.add_argument("--choosing-oracle", action="store_true",
                   help="O is the oracle that chooses per leviathan (redesign round)")
    p.add_argument("--min-effect", type=float, default=0.0,
                   help="the minimum R - W a pass needs (redesign round: "
                   f"{MIN_JOINT_ACTION_VALUE})")
    p.add_argument("--quorum", type=int, default=None,
                   help="the candidates' changed repel threshold, if any")
    p = sub.add_parser("stk-rule", help="apply the section 6.2 rule to grid rows")
    p.add_argument("rows", type=Path, nargs="+", help="run_calib.py rows (JSONL)")
    p.add_argument("--interim", action="store_true",
                   help="summarize a grid still running (no 30-seed check)")
    p = sub.add_parser("a1-rule", help="apply the section 6.3 rule to grid rows")
    p.add_argument("rows", type=Path, nargs="+", help="run_calib.py rows (JSONL)")
    p.add_argument("--member", default="foglev_1x")
    p.add_argument("--twin", default="fogm3_1x")
    args = parser.parse_args(argv)
    if args.command == "a1-rule":
        print_a1_verdict(a1_rule(read_rows(*args.rows), member=args.member, twin=args.twin),
                         args.member, args.twin)
        return 0
    if args.command == "lev-rule":
        rungs = list(LEV_LADDER)
        if args.rungs == "k16":
            rungs.append(LEV_K16_RUNG)
        elif args.rungs == "extension":
            rungs.append(LEV_EXTENSION_RUNG)
        if args.departures:
            rungs = [(int(d), 2, 2000, 14000, 2000) for d in args.departures.split(",")]
        rows = read_rows(*args.rows)
        present = {r["config"] for r in rows}
        rungs = [r for r in rungs
                 if lev_candidate_name(r, args.base, args.zone, args.quorum) in present]
        verdict = lev_rule(rows, rungs, k=args.k, seeds=None if args.interim else 30,
                           twin=args.base, base=args.base, zone=args.zone,
                           choosing=args.choosing_oracle, min_effect=args.min_effect,
                           quorum=args.quorum)
        verdict["label"] = (f"{args.base}, zone {args.zone}, per-scientist K = {args.k}"
                            + (f", repel quorum {args.quorum}" if args.quorum else ""))
        print_lev_verdict(verdict)
        return 0
    if args.command == "stk-rule":
        rungs = [(t, d) for t in STK_THRESHOLDS for d in STK_DAMAGES]
        print_stk_verdict(stk_rule(read_rows(*args.rows), rungs,
                                   seeds=None if args.interim else 30))
        return 0
    if args.command == "candidate":
        if args.card == "fog":
            print(write_fog_candidate(args.base).relative_to(ROOT))
            return 0
        if args.card in ("lev", "levfog"):
            values = list(args.values)
            if len(values) == 2:
                values += [2000, 14000, 2000]
            if len(values) != 5:
                parser.error("lev takes departure count [first last gap]")
            path = write_lev_candidate(tuple(values), fogged=args.card == "levfog",
                                       base=args.base, zone=args.zone, quorum=args.quorum)
        else:
            if len(args.values) != 2:
                parser.error("stk takes threshold damage")
            path = write_stk_candidate(*args.values, fogged=args.card == "stkfog")
        print(path.relative_to(ROOT))
        return 0
    if args.command == "generate":
        generate(args.output_dir)
    for path in verify(args.output_dir):
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
