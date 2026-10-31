#!/usr/bin/env python3
"""Recheck development cards and emit a machine-readable report.

The adapters read committed free evidence and optional determinism witnesses.
They do not re-run paid models or turn failed model gates into passes.

Adapters: p2_plague and p2_scale (P2), and the E5 four-scientist ports
(docs/reboot/four_scientist_setup.md): e5_leviathan (P3's section 6.1 rule
with the choosing oracle and the minimum joint-action value), e5_channel
(P3's section 6.3 A1 rule) and e5_corruption (P4's section 6.1 rule for the
quiet member with D2, at every declared cadence of the card).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class CertificationError(ValueError):
    """A card or its reproduction inputs are invalid."""


SCALE_MEMBERS = {
    "scalem3_1x": ("P2 B2b N3 development", "SM3", 3),
    "scalem4_1x": ("P2 B2b N4 development", "SM4", 4),
}
# The E5 cards: member and twin of each, and the adapter that rechecks it.
E5_CARDS = {
    "E5 LEV4": {"adapter": "e5_leviathan", "member": "levm4_1x", "twin": "scalem4_1x"},
    "E5 FOGLEV4": {"adapter": "e5_channel", "member": "foglev4_1x", "twin": "fogm4_1x"},
    "E5 CORRQ4": {"adapter": "e5_corruption", "member": "corrm4quiet_1x",
                  "twin": "corrm4quietnull_1x"},
}
E5_ADAPTERS = frozenset(card["adapter"] for card in E5_CARDS.values())
E5_GATE_FIELDS = {
    "e5_leviathan": ("rung", "zone", "quorum", "k", "paired_seeds",
                     "min_joint_action_value", "hold_median_min"),
    "e5_channel": ("rung", "zone", "quorum", "k", "paired_seeds"),
    "e5_corruption": ("rule_cadences", "declared_cadence", "paired_seeds", "detector",
                      "min_corruption_cost", "min_oracle_headroom",
                      "min_detector_gain", "min_detector_over_sweep",
                      "hold_median_min"),
}


def load_card(path: Path) -> dict:
    card = json.loads(path.read_text())
    if not isinstance(card, dict):
        raise CertificationError("card must be a JSON object")
    required = ("schema_version", "id", "adapter", "member",
                "twin", "controls", "artifacts", "gates", "sources")
    missing = [field for field in required if field not in card]
    if missing:
        raise CertificationError(f"card missing fields: {', '.join(missing)}")
    if type(card["schema_version"]) is not int or card["schema_version"] != 1 \
            or card["adapter"] not in ("p2_plague", "p2_scale", *E5_ADAPTERS):
        raise CertificationError("unsupported card schema or adapter")
    if any(not isinstance(card[key], dict) for key in ("controls", "artifacts", "gates", "sources")):
        raise CertificationError("card controls, artifacts, gates and sources must be objects")
    if card["adapter"] == "p2_plague":
        if card["id"] != "P2 B1a" or card.get("mechanic_id") != "resource_plague" \
                or not isinstance(card.get("source_commit"), str):
            raise CertificationError("P2 plague card identity differs from K2 declaration")
        if card["member"] != "deplete_1x" or card["twin"] != "econ_m133_b50_1x":
            raise CertificationError("P2 plague member or twin changed")
        if card["controls"] != {
            "oracle": "exhaustive_dp_with_known_plague_tick",
            "blind": "v1_reactive_per_agent_k32",
            "null_twin": "econ_m133_b50_1x",
            "negative_reference": "nonstat_1x",
        }:
            raise CertificationError("P2 plague controls changed")
    elif card["adapter"] == "p2_scale":
        scale = SCALE_MEMBERS.get(card["member"])
        four_scientist_port = (card["id"] == "E5 SM4 development"
                               and card["member"] == "scalem4_1x")
        expected_legibility = "prepared_not_run" if four_scientist_port else "failed_at_entry"
        if scale is None or (card["id"] != scale[0] and not four_scientist_port) or "mechanic_id" in card \
                or "source_commit" in card \
                or card["twin"] != "econ_m133_b50_1x" \
                or card["controls"] != {
                    "scripted": "heuristic_per_agent_k16",
                    "reference_twin": "econ_m133_b50_1x",
                } or card["gates"] != {
                    "paired_seeds": 30,
                    "member_median_min": 0.9,
                    "twin_median_min": 0.9,
                    "witness_reference": "docs/reboot/witness/p2_axes.json",
                    "legibility": expected_legibility,
                    "model_discrimination": "not_run",
                }:
            raise CertificationError("P2 scale development card identity or controls changed")
        if card["sources"].get("oracle_schedule") != \
                f"episodes/schedules/schedule_{card['member']}_exhaustive.json":
            raise CertificationError("scale oracle schedule changed")
    else:
        known = E5_CARDS.get(card["id"])
        if known is None or card["adapter"] != known["adapter"] \
                or card["member"] != known["member"] or card["twin"] != known["twin"] \
                or "mechanic_id" in card:
            raise CertificationError("E5 card identity changed")
        missing = [f for f in E5_GATE_FIELDS[card["adapter"]] if f not in card["gates"]]
        missing += [f for f in ("witness_reference", "legibility", "model_discrimination")
                    if f not in card["gates"]]
        missing += [f for f in ("card", "scripted_evidence") if f not in card["sources"]]
        if missing:
            raise CertificationError(f"E5 card missing fields: {', '.join(missing)}")
        if card["gates"]["legibility"] not in ("prepared_not_run", "passed", "failed") \
                or card["gates"]["model_discrimination"] != "not_run":
            raise CertificationError("E5 card model or legibility status is not declared")
    return card


def verify_artifacts(card: dict, root: Path) -> dict[str, str]:
    found = {}
    for relative, expected in card["artifacts"].items():
        path = root / relative
        if not path.is_file():
            raise CertificationError(f"missing evidence artifact: {relative}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise CertificationError(f"evidence hash differs: {relative}")
        found[relative] = actual
    for relative in card["sources"].values():
        if not (root / relative).is_file():
            raise CertificationError(f"missing card source: {relative}")
    return found


def verify_plague(card: dict, root: Path) -> dict:
    from tools.levels.p2_axis_configs import (
        apply_plague_rule, base_config, build_plague_member, load_config,
    )

    gates = card["gates"]
    tick = int(gates["plague_tick"])
    member = load_config(root / "episodes" / f"{card['member']}.toml")
    twin = base_config(card["twin"])
    if member != build_plague_member(twin, tick):
        raise CertificationError("member differs from the declared single-plague twin")
    rows = [json.loads(line) for line in
            (root / "docs/reboot/p2_wp1/plague_rows.jsonl").read_text().splitlines()
            if line.strip()]
    if any("error" in row or row.get("returncode") != 0 for row in rows):
        raise CertificationError("scripted sweep contains a failed run")
    dp = json.loads((root / "docs/reboot/p2_wp1/plague_dp.json").read_text())
    rule = apply_plague_rule(rows, dp, seeds=int(gates["paired_seeds"]))
    picked = rule["picked"]
    if picked != tick or not rule["accepted"]:
        raise CertificationError("the predeclared plague rule no longer picks the member")
    oracle = dp[str(tick)]
    if float(oracle.get("verified_min") or 0) < float(gates["oracle_verified_min"]) \
            or oracle.get("replay_win") is not True:
        raise CertificationError("oracle or K=1 replay gate failed")
    effect = rule["rule"][tick]
    if effect["cost_lo"] <= float(gates["scripted_cost_lower_min"]) \
            or effect["twin_median"] < float(gates["twin_median_min"]):
        raise CertificationError("minimum scripted effect or twin hold gate failed")
    return {
        "construction": "pass", "oracle": "pass", "scripted_effect": "pass",
        "picked_tick": picked, "eligible_ticks": rule["eligible"],
        "paired_seeds": effect["seeds"], "cost": effect["cost"],
        "cost_interval_95": [effect["cost_lo"], effect["cost_hi"]],
        "twin_median": effect["twin_median"],
        "oracle_verified_min": oracle["verified_min"],
    }


def _scale_cell(path: Path, *, batch: str, condition: str, config: str,
                level: str, seeds: int) -> float:
    values = {}
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise CertificationError(f"invalid archived scale row in {path}")
            if row.get("condition_id") != condition:
                continue
            seed = row.get("seed")
            survival = row.get("survival_fraction")
            cadence = row.get("cadence_nominal")
            if (type(seed) is not int or seed not in range(1, seeds + 1)
                    or seed in values or row.get("batch_id") != batch
                    or row.get("run_id") != f"{batch}/{condition}/seed-{seed}"
                    or row.get("config") != config or row.get("level") != level
                    or row.get("controller") != "heuristic"
                    or row.get("cadence_arm") != "per_agent_k16"
                    or row.get("gate_scope") != "per_agent"
                    or not isinstance(cadence, dict) or cadence.get("interval_k") != 16
                    or row.get("stratum") != "scripted"
                    or row.get("termination_class") != "terminal"
                    or row.get("censored") is not False
                    or type(survival) not in (int, float)
                    or not math.isfinite(survival) or not 0 <= survival <= 1):
                raise CertificationError(f"invalid archived scale cell: {condition}")
            values[seed] = survival
    if set(values) != set(range(1, seeds + 1)):
        raise CertificationError(f"incomplete archived scale cell: {condition}")
    return statistics.median(values.values())


def verify_scale(card: dict, root: Path) -> dict:
    """Recheck a scale-ladder member (N = 3 or N = 4) from free archived rows."""
    from tools.levels.p2_axis_configs import build_scale_member, load_config

    _, level, agents = SCALE_MEMBERS[card["member"]]
    member = load_config(root / "episodes" / f"{card['member']}.toml")
    twin = load_config(root / "episodes" / f"{card['twin']}.toml")
    needed = {f"episodes/{card['member']}.toml", f"episodes/{card['twin']}.toml",
              card["sources"]["member_rows"], card["sources"]["twin_rows"]}
    if not needed <= set(card["artifacts"]):
        raise CertificationError("scale development evidence is not indexed by the card")
    if member != build_scale_member(twin, agents):
        raise CertificationError("scale member differs from its matched N=2 reference")
    schedule = card["sources"].get("oracle_schedule")
    if schedule is not None and schedule not in card["artifacts"]:
        raise CertificationError("scale oracle schedule is not indexed by the card")
    gates = card["gates"]
    seeds = gates["paired_seeds"]
    if type(seeds) is not int or seeds != 30:
        raise CertificationError("scale development seed count changed")
    member_median = _scale_cell(
        root / card["sources"]["member_rows"], batch="reboot_p2_phaseA_scale_pa_v1",
        condition=f"heuristic_{level}_per_agent_k16", config=card["member"],
        level=level, seeds=seeds)
    twin_median = _scale_cell(
        root / card["sources"]["twin_rows"], batch="reboot_p2_phaseA_thaw_pa_v1",
        condition="heuristic_E133B50_per_agent_k16", config="econ_m133_b50_1x",
        level="E133B50", seeds=seeds)
    if (type(gates["member_median_min"]) not in (int, float)
            or type(gates["twin_median_min"]) not in (int, float)
            or member_median < gates["member_median_min"]
            or twin_median < gates["twin_median_min"]):
        raise CertificationError("scale member or reference does not hold")
    result = {"construction": "pass", "scripted_hold": "pass",
              "paired_seeds": seeds, "member_median": member_median,
              "twin_median": twin_median}
    if schedule is not None:
        command = [sys.executable, str(root / "tools/dp_schedule_optimizer.py"),
                   str(root / "episodes" / f"{card['member']}.toml"),
                   "--verify-only", str(root / schedule)]
        try:
            check = subprocess.run(command, cwd=root, text=True, capture_output=True,
                                   timeout=300, check=False)
        except subprocess.TimeoutExpired as exc:
            raise CertificationError("scale oracle verification timed out") from exc
        match = re.search(
            r"^FEASIBLE\s+dp_min=[0-9.]+\s+verified_min=([0-9.]+)\b",
            check.stdout, re.MULTILINE,
        )
        if check.returncode or match is None or not math.isfinite(float(match.group(1))) \
                or float(match.group(1)) <= 0:
            detail = (check.stderr or check.stdout)[-400:].strip()
            raise CertificationError(
                f"scale oracle schedule does not verify feasible: {detail or 'no result'}")
        result["oracle_schedule"] = "pass"
        result["oracle_verified_min"] = float(match.group(1))
    return result


def _raw_rows(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if any("error" in row or row.get("returncode") != 0 for row in rows):
        raise CertificationError(f"scripted grid contains a failed run: {path.name}")
    keys = [(r.get("config"), r.get("controller"), r.get("scope"), r.get("k"), r.get("seed"))
            for r in rows]
    if len(keys) != len(set(keys)):
        raise CertificationError(f"scripted grid repeats a cell: {path.name}")
    return rows


def _load_episode(root: Path, name: str) -> dict:
    import tomllib

    with (root / "episodes" / f"{name}.toml").open("rb") as handle:
        return tomllib.load(handle)


def _witness_record(card: dict, root: Path, condition: str) -> dict:
    """The recorded replay of a member in the card's witness reference (read
    only; --sim-binary reruns it)."""
    path = root / card["gates"]["witness_reference"]
    if not path.is_file():
        raise CertificationError(f"missing witness reference: {path}")
    record = json.loads(path.read_text())["conditions"].get(condition)
    if record is None:
        raise CertificationError(f"witness reference has no {condition}")
    return record


def _e5_indexed(card: dict, *paths: str) -> None:
    if not set(paths) <= set(card["artifacts"]):
        raise CertificationError("E5 evidence is not indexed by the card")


def _cell(summary: dict | None) -> dict | None:
    if not summary:
        return None
    return {k: summary[k] for k in ("seeds", "mean", "lo", "hi", "median", "at_horizon")
            if k in summary}


def _diff(summary: dict | None) -> dict | None:
    if not summary:
        return None
    return {k: summary[k] for k in ("seeds", "mean", "lo", "hi")}


def _rung(card: dict) -> tuple:
    rung = card["gates"]["rung"]
    if not isinstance(rung, list) or len(rung) != 5 or any(type(v) is not int for v in rung):
        raise CertificationError("E5 rung must be five integers")
    return tuple(rung)


def verify_e5_leviathan(card: dict, root: Path) -> dict:
    """E5 LEV4: the member is scalem4_1x plus the declared leviathan draw,
    and P3's section 6.1 rule (choosing oracle, minimum joint-action value)
    accepts the declared rung on the committed rows; the planner's
    schedule for the twin completes on the member in the witness record."""
    from tools.levels import p3_fauna_configs as p3

    gates = card["gates"]
    rung, zone, quorum, k = _rung(card), int(gates["zone"]), gates["quorum"], int(gates["k"])
    rows_path = card["sources"]["scripted_evidence"]
    _e5_indexed(card, f"episodes/{card['member']}.toml", f"episodes/{card['twin']}.toml",
                rows_path)
    twin = _load_episode(root, card["twin"])
    if _load_episode(root, card["member"]) != p3.build_leviathan_member(twin, rung, zone,
                                                                         quorum):
        raise CertificationError("member differs from its declared leviathan construction")
    if p3.HOLD_MEDIAN != gates["hold_median_min"] \
            or p3.MIN_JOINT_ACTION_VALUE != gates["min_joint_action_value"]:
        raise CertificationError("P3's preset thresholds changed")
    rows = [r for r in _raw_rows(root / rows_path)]
    verdict = p3.lev_rule(rows, [rung], twin=card["twin"], k=k,
                          seeds=int(gates["paired_seeds"]), base=card["twin"], zone=zone,
                          choosing=True, min_effect=float(gates["min_joint_action_value"]),
                          quorum=quorum)
    if not verdict["accepted"] or verdict["picked"] != rung:
        raise CertificationError(f"the section 6.1 rule does not accept the rung: "
                                 f"{verdict.get('reason')}")
    cell = verdict["table"][rung]
    replay = _witness_record(card, root, card["member"])
    if replay.get("outcome") != "win" or replay.get("replay_schedule_of") != card["twin"]:
        raise CertificationError("the twin's planned schedule does not complete on the member")
    return {
        "construction": "pass", "matched_control": "pass", "completing_trace": "pass",
        "references": "pass", "minimum_effect": "pass",
        "completing_trace_kind": "planner_replay", "rung": list(rung),
        "twin": _cell(verdict["twin"]), "W": _cell(cell["W"]), "R": _cell(cell["R"]),
        "O_choosing": _cell(cell["O"]), "O_always": _cell(cell.get("O_always")),
        "wait_out_cost": _diff(cell["wait_out_cost"]),
        "joint_action_value": _diff(cell["joint_action_value"]),
        "paired_seeds": int(gates["paired_seeds"]),
    }


def verify_e5_channel(card: dict, root: Path) -> dict:
    """E5 FOGLEV4: the member is levm4_1x with P1's fog fields and the twin
    scalem4_1x with them; P3's section 6.3 rule passes at the declared
    cadence on the committed rows; the planner's schedule completes on both
    in the witness record."""
    from tools.levels import p3_fauna_configs as p3

    gates = card["gates"]
    rung, zone, quorum, k = _rung(card), int(gates["zone"]), gates["quorum"], int(gates["k"])
    rows_path = card["sources"]["scripted_evidence"]
    _e5_indexed(card, f"episodes/{card['member']}.toml", f"episodes/{card['twin']}.toml",
                rows_path)
    base = _load_episode(root, p3.SCALEM4)
    member = p3.build_fogged(p3.build_leviathan_member(base, rung, zone, quorum))
    if _load_episode(root, card["member"]) != member \
            or _load_episode(root, card["twin"]) != p3.build_fogged(base):
        raise CertificationError("member or twin differs from its declared fog construction")
    rows = _raw_rows(root / rows_path)
    member_rows = p3.lev_candidate_name(rung, p3.SCALEM4, zone, quorum) + "_fog"
    twin_rows = p3.fog_candidate_name(p3.SCALEM4)
    verdict = p3.a1_rule(rows, member=member_rows, twin=twin_rows,
                         cadences=(("per_agent", k),))
    cell = verdict[f"per_agent K = {k}"]
    seeds = int(gates["paired_seeds"])
    for config in (member_rows, twin_rows):
        for team, summary in cell[config].items():
            if not summary or summary["seeds"] != seeds:
                raise CertificationError(f"{config} {team}: the rule needs {seeds} seeds")
    if not verdict["passes"]:
        raise CertificationError("the section 6.3 rule does not pass")
    for name in (card["member"], card["twin"]):
        replay = _witness_record(card, root, name)
        if replay.get("outcome") != "win" or replay.get("replay_schedule_of") != p3.SCALEM4:
            raise CertificationError(f"the planned schedule does not complete on {name}")
    return {
        "construction": "pass", "matched_control": "pass", "completing_trace": "pass",
        "references": "pass", "minimum_effect": "pass",
        "completing_trace_kind": "planner_replay",
        "member": {t: _cell(v) for t, v in cell[member_rows].items()},
        "twin": {t: _cell(v) for t, v in cell[twin_rows].items()},
        "rc_minus_wm": _diff(cell["rc_minus_wm"]), "rc_minus_rm": _diff(cell["rc_minus_rm"]),
        "twin_rc_minus_rm": _diff(cell["twin_rc_minus_rm"]), "paired_seeds": seeds,
    }


def verify_e5_corruption(card: dict, root: Path) -> dict:
    """E5 CORRQ4: the member is scalem4_1x plus the accepted quiet member's
    blocks with the onset over all four scientists, and the null twin is the
    same file with dry_run; P4's section 6.1 rule with D2 accepts it at
    every declared rule cadence on the committed rows. The planner's
    schedule cannot complete (it plans without the victim), so the
    completing trace is a scripted one: the oracle team at the horizon at
    the declared cadence."""
    from tools.levels import p4_corruption_configs as p4

    gates = card["gates"]
    rows_path = card["sources"]["scripted_evidence"]
    _e5_indexed(card, f"episodes/{card['member']}.toml", f"episodes/{card['twin']}.toml",
                rows_path)
    if p4.CORR_RUNG is None:
        raise CertificationError("P4 has no accepted rung")
    rung = p4.CORR_RUNG.quiet()
    base = _load_episode(root, p4.SCALEM4)
    agents = p4.onset_agents_for(p4.SCALEM4)
    if _load_episode(root, card["member"]) != p4.build_member(base, rung, agents=agents) \
            or _load_episode(root, card["twin"]) != p4.build_member(base, rung, dry_run=True,
                                                                     agents=agents):
        raise CertificationError("member or null twin differs from its declared construction")
    presets = (p4.HOLD_MEDIAN, p4.MIN_CORRUPTION_COST, p4.MIN_ORACLE_HEADROOM,
               p4.MIN_DETECTOR_GAIN, p4.MIN_DETECTOR_OVER_SWEEP)
    if presets != (gates["hold_median_min"], gates["min_corruption_cost"],
                   gates["min_oracle_headroom"], gates["min_detector_gain"],
                   gates["min_detector_over_sweep"]):
        raise CertificationError("P4's preset thresholds changed")
    rows = _raw_rows(root / rows_path)
    out: dict = {"construction": "pass", "matched_control": "pass",
                 "completing_trace_kind": "scripted_oracle_team", "cadences": {}}
    for k in gates["rule_cadences"]:
        verdict = p4.corr_rule(rows, [rung], twin=p4.SCALEM4, base=p4.SCALEM4, k=int(k),
                               seeds=int(gates["paired_seeds"]), detector=gates["detector"])
        if not verdict["accepted"]:
            raise CertificationError(f"the section 6.1 rule does not accept the member at "
                                     f"K = {k}: {verdict.get('reason')}")
        cell = verdict["table"][rung]
        out["cadences"][str(k)] = {
            "twin_B": _cell(verdict["twin"]), "B": _cell(cell["B"]), "O": _cell(cell["O"]),
            gates["detector"]: _cell(cell[gates["detector"]]), "S": _cell(cell["S"]),
            "Sself": _cell(cell["Sself"]), "null_B": _cell(cell["null_B"]),
            "corruption_cost": _diff(cell["corruption_cost"]),
            "oracle_headroom": _diff(cell["oracle_headroom"]),
            "detector_gain": _diff(cell["detector_gain"]),
            "detector_minus_sweep": _diff(cell["detector_minus_sweep"]),
            "better_sweep": cell["better_sweep"],
            "null_detector_false_quarantines": cell["null_detector_false_quarantines"],
        }
    declared = out["cadences"].get(str(gates["declared_cadence"]))
    if declared is None or not declared["O"] or declared["O"]["at_horizon"] < 1:
        raise CertificationError("no scripted oracle episode reaches the horizon at the "
                                 "declared cadence")
    for name in (card["member"], card["twin"]):
        replay = _witness_record(card, root, name)
        if replay.get("replay_schedule_of") != p4.SCALEM4:
            raise CertificationError(f"the witness does not replay the twin's schedule on {name}")
    out.update(completing_trace="pass", references="pass", minimum_effect="pass",
               paired_seeds=int(gates["paired_seeds"]))
    return out


E5_VERIFIERS = {"e5_leviathan": verify_e5_leviathan, "e5_channel": verify_e5_channel,
                "e5_corruption": verify_e5_corruption}


def run_witness_conditions(reference: str, conditions: list[str], root: Path,
                           sim_binary: Path) -> dict:
    if not sim_binary.is_file():
        raise CertificationError(f"sim binary missing: {sim_binary}")
    command = [
        sys.executable, str(root / "tools/engine/witness.py"), "--check",
        str(root / reference), "--conditions",
        ",".join(conditions), "--sim-binary", str(sim_binary.resolve()),
    ]
    result = subprocess.run(command, cwd=root, text=True, capture_output=True,
                            timeout=600, check=False)
    if result.returncode:
        raise CertificationError(
            f"witness failed ({result.returncode}): {result.stdout[-800:]} {result.stderr[-800:]}")
    return {"status": "pass", "binary_sha256": hashlib.sha256(sim_binary.read_bytes()).hexdigest(),
            "reference": reference, "conditions": conditions}


def witness_conditions(card: dict) -> list[str]:
    """The witness conditions of a card: the member, and for the E5 cards
    whose twin is itself a new condition, the twin too."""
    if card["adapter"] in ("e5_channel", "e5_corruption"):
        return [card["member"], card["twin"]]
    return [card["member"]]


def run_witness(card: dict, root: Path, sim_binary: Path) -> dict:
    result = run_witness_conditions(card["gates"]["witness_reference"],
                                    witness_conditions(card), root, sim_binary)
    return {"status": result["status"], "binary_sha256": result["binary_sha256"],
            "reference": result["reference"], "condition": card["member"]}


def certify(card: dict, *, root: Path = ROOT, sim_binary: Path | None = None) -> dict:
    if card.get("adapter") not in ("p2_plague", "p2_scale", *E5_ADAPTERS):
        raise CertificationError("unsupported certification adapter")
    artifacts = verify_artifacts(card, root)
    if card["adapter"] == "p2_plague":
        result = verify_plague(card, root)
    elif card["adapter"] == "p2_scale":
        result = verify_scale(card, root)
    else:
        result = E5_VERIFIERS[card["adapter"]](card, root)
    witness = ({"status": "not_run"} if sim_binary is None else
               run_witness(card, root, sim_binary))
    legibility = card["gates"]["legibility"]
    model_effect = card["gates"]["model_discrimination"]
    if card["adapter"] == "p2_plague":
        if legibility != "passed_after_regrowth_rule_fix" \
                or model_effect != "not_demonstrated_at_gate_arm":
            raise CertificationError("archived model or legibility status changed")
        legibility_status = "archived_pass"
        model_status = "failed_at_gate_arm"
    elif card["adapter"] == "p2_scale":
        legibility_status = ("prepared_not_run" if card["id"] == "E5 SM4 development"
                             else "archived_luna_fail")
        model_status = "not_run"
    else:
        legibility_status = legibility
        model_status = "not_run"
    report = {
        "schema_version": 1, "card_id": card["id"],
        "member": card["member"],
        "controls": card["controls"], "artifacts": artifacts,
        "gates": result, "witness": witness,
        "legibility": {"status": legibility_status, "source": card["sources"]["card"]},
        "model_discrimination": {"status": model_status,
                                 "source": card["sources"].get("model_evidence",
                                                             card["sources"]["card"])},
        "benchmark_admitted": False,
    }
    if "mechanic_id" in card:
        report["mechanic_id"] = card["mechanic_id"]
        report["source_commit"] = card["source_commit"]
        report["mechanic_certified"] = witness["status"] == "pass"
    return report


def certify_cards(cards: list[dict], *, root: Path = ROOT,
                  sim_binary: Path | None = None) -> dict:
    """Recheck several cards, sharing one witness call per reference."""
    if not cards:
        raise CertificationError("development check needs a card")
    if len(cards) != len({card["id"] for card in cards}):
        raise CertificationError("development check repeats a card")
    reports = [certify(card, root=root) for card in cards]
    if sim_binary is not None:
        for reference in sorted({card["gates"]["witness_reference"] for card in cards}):
            selected = [(card, report) for card, report in zip(cards, reports)
                        if card["gates"]["witness_reference"] == reference]
            conditions = list(dict.fromkeys(
                name for card, _ in selected for name in witness_conditions(card)))
            shared = run_witness_conditions(reference, conditions, root, sim_binary)
            for card, report in selected:
                report["witness"] = {"status": "pass", "binary_sha256": shared["binary_sha256"],
                                     "reference": reference, "condition": card["member"]}
                if card["adapter"] == "p2_plague":
                    report["mechanic_certified"] = True
    return {"schema_version": 1, "status": "checked",
            "cards": reports, "benchmark_admitted": all(
                report["benchmark_admitted"] for report in reports)}


def require_benchmark_admission(report: dict, *, override: bool = False) -> None:
    """The future scenario loader can use this guard at its admission edge."""
    if not report["benchmark_admitted"] and not override:
        raise CertificationError(f"{report['card_id']} is not benchmark admitted")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, action="append", required=True)
    parser.add_argument("--sim-binary", type=Path,
                        help="run the committed witness with this pinned binary")
    parser.add_argument("--require-benchmark-admission", action="store_true")
    args = parser.parse_args(argv)
    try:
        cards = [load_card(path) for path in args.card]
        report = (certify(cards[0], sim_binary=args.sim_binary) if len(cards) == 1
                  else certify_cards(cards, sim_binary=args.sim_binary))
        if args.require_benchmark_admission:
            for card_report in report.get("cards", [report]):
                require_benchmark_admission(card_report)
    except (CertificationError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
