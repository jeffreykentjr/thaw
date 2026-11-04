"""Coded preflight predicates for a level-matrix run directory.

Each predicate reads the run's summary rows (all attempts), traces, and
per-tick metrics files and answers PASS, FAIL, or SKIP with a detail string
and a per-condition breakdown. The predicates are the mechanical form of
gate G3 in rebuttal/reset8_2hz_rerun_preregistration.md (Amendment 1):

  terminal_or_disclosed_cap     every attempt ended in a terminal outcome or
                                a disclosed cap or infra outcome
  infra_fraction_under_threshold attempt-infra fraction per condition below
                                the preregistered threshold
  cost_within_projection        settled cost per episode within 1.5x the
                                preregistered per-episode estimate
  hash_freeze                   one system prompt and tool schema per
                                condition, one config hash per config
  replay_clock_reconciles       per-row advanced ticks sum to the episode
                                total, and the billed latency reproduces it
  deposits_match                metrics-file deposits equal the trace count
  stateless_cache_band          cached fraction and cache writes per call
                                inside the band measured on the smoke runs
  injected_tool_surface         an injected arm shares the replay arm's tool
                                schema hash

Usage:
  preflight_check.py <run_dir> [--prereg amendment1] [--out-json P] [--out-md P]

Exit status 1 when any predicate FAILs or when the run measured nothing
(overall INCONCLUSIVE: no episode was evaluated by the cost, clock, or
deposits predicates).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parents[1]), str(_HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from episode_metrics import (  # noqa: E402
    _is_step,
    _trace_rows,
    deposits_by_tick,
    deposits_by_tick_from_trace,
    episode_behavior,
    resolve_trace,
)
from prereg import PREREGS, Prereg, episode_cost_estimates, per_call_cost  # noqa: E402

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"
INCONCLUSIVE = "INCONCLUSIVE"
# Predicates whose evaluation count decides whether a run measured anything.
EVIDENCE_PREDICATES = ("cost_within_projection", "replay_clock_reconciles", "deposits_match")
# Compaction budget guard: one turn of growth plus the summary request above
# the budget, and the Bedrock tier above which per-token prices double. Both
# come from the provider so the runtime validation and this check agree.
from llm_providers import (  # noqa: E402
    CONTEXT_BUDGET_SLACK_TOKENS,
    CONTEXT_PRICING_TIER_TOKENS as PRICING_TIER_TOKENS,
    SUMMARY_FALLBACK,
)

TERMINAL_OUTCOMES = frozenset({"win", "loss"})
CAP_OUTCOMES = frozenset({"action_budget_exhausted", "wall_budget_exhausted"})
INFRA_OUTCOMES = frozenset({"infrastructure_failure", "provider_failure"})
OTHER_DISCLOSED = frozenset({"observation_contract_overflow"})

# The projection factor, cache band, and clock tolerance are preregistered
# (prereg.Analysis) and read from the prereg passed to each predicate.


def _load_rows(run_dir: Path) -> list[dict]:
    for candidate in (run_dir / "summary.jsonl", run_dir / "llm" / "summary.jsonl"):
        if candidate.is_file():
            rows = []
            with candidate.open() as handle:
                for line in handle:
                    line = line.strip()
                    if line:
                        rows.append(json.loads(line))
            return rows
    raise FileNotFoundError(f"no summary.jsonl under {run_dir}")


def _latest(rows: list[dict]) -> list[dict]:
    best: dict[tuple, dict] = {}
    for row in rows:
        key = (row.get("condition_id"), row.get("seed"))
        if key not in best or int(row.get("attempt", 0)) > int(best[key].get("attempt", 0)):
            best[key] = row
    return list(best.values())


def _paths(run_dir: Path, row: dict) -> tuple[Path, Path]:
    cond = str(row.get("condition_id"))
    slug = f"{cond}_s{row.get('seed')}_a{row.get('attempt')}"
    base = run_dir / cond
    return resolve_trace(base / "traces" / f"{slug}.jsonl"), base / "metrics" / f"{slug}.bin"


def _predicate(name: str, status: str, detail: str, per_condition: dict | None = None,
               evaluated: int = 0) -> dict:
    return {
        "name": name, "status": status, "detail": detail,
        "per_condition": per_condition or {}, "evaluated": evaluated,
    }


def _is_llm(row: dict) -> bool:
    return row.get("stratum") == "llm"


def check_terminal_or_disclosed_cap(rows: list[dict], **_) -> dict:
    per: dict[str, list] = defaultdict(list)
    bad = 0
    for row in rows:
        outcome = row.get("outcome")
        ok = (
            outcome in TERMINAL_OUTCOMES
            or (row.get("mode") == "scenario" and outcome in {"partial", "timeout"})
            or (outcome in CAP_OUTCOMES and row.get("censored") is True and row.get("censor_reason"))
            or outcome in INFRA_OUTCOMES
            or outcome in OTHER_DISCLOSED
        )
        if not ok:
            bad += 1
            per[str(row.get("condition_id"))].append(
                f"seed {row.get('seed')} attempt {row.get('attempt')}: {outcome!r} "
                f"(censored={row.get('censored')}, reason={row.get('censor_reason')})"
            )
    if not rows:
        return _predicate("terminal_or_disclosed_cap", SKIP, "no rows")
    status = PASS if bad == 0 else FAIL
    return _predicate("terminal_or_disclosed_cap", status, f"{len(rows) - bad}/{len(rows)} attempts disclosed", dict(per))


def check_infra_fraction(rows: list[dict], prereg: Prereg, **_) -> dict:
    threshold = prereg.analysis.infra_invalid_threshold
    attempts: dict[str, int] = defaultdict(int)
    infra: dict[str, int] = defaultdict(int)
    for row in rows:
        if not _is_llm(row):
            continue
        cond = str(row.get("condition_id"))
        attempts[cond] += 1
        if row.get("infra_excluded") or row.get("outcome") in INFRA_OUTCOMES:
            infra[cond] += 1
    if not attempts:
        return _predicate("infra_fraction_under_threshold", SKIP, "no LLM rows")
    per = {}
    failing = []
    for cond, n in sorted(attempts.items()):
        frac = infra[cond] / n
        per[cond] = {"attempts": n, "infra": infra[cond], "fraction": round(frac, 4)}
        if frac >= threshold:
            failing.append(cond)
    status = FAIL if failing else PASS
    detail = f"threshold {threshold}; " + (f"over: {', '.join(failing)}" if failing else "all conditions under")
    return _predicate("infra_fraction_under_threshold", status, detail, per)


def _row_calls(run_dir: Path | None, row: dict):
    """Provider calls for a row: the schema-6 `steps` column, else the trace's
    billed-call count, else None."""
    steps = row.get("steps")
    if isinstance(steps, int) and not isinstance(steps, bool) and steps > 0:
        return steps
    if run_dir is None:
        return None
    trace, _metrics = _paths(run_dir, row)
    if not trace.is_file():
        return None
    behavior = episode_behavior(trace)
    calls = behavior.get("calls") if isinstance(behavior, dict) else None
    return calls if isinstance(calls, int) and calls > 0 else None


def _uncalibrated(rows: list[dict], prereg: Prereg) -> bool:
    """True when the cost and cache calibration in the prereg does not apply
    to the rows: either the prereg's bands are flagged uncalibrated for its
    own instrument, or the rows were produced by a different compaction
    instrument (mode or budget) than the one the prereg pins."""
    llm = [r for r in rows if _is_llm(r)]
    if not llm:
        return False
    if not getattr(prereg.analysis, "bands_calibrated", True):
        return True
    return not _instrument_matches(llm, prereg)


def _instrument_matches(llm_rows: list[dict], prereg: Prereg) -> bool:
    """Every LLM row carries the prereg's compaction mode and, in tokens
    mode, its context budget. Rows without the fields (older schemas) are
    treated as the 8-turn reset instrument."""
    ins = prereg.instrument
    want_mode = getattr(ins, "compaction_mode", "turns") or "turns"
    want_budget = getattr(ins, "context_budget_tokens", None)
    for r in llm_rows:
        mode = r.get("compaction_mode") or "turns"
        if mode != want_mode:
            return False
        if want_mode == "tokens" and int(r.get("context_budget_tokens") or 0) != int(want_budget or 0):
            return False
    return True


def _uncalibrated_reason(rows: list[dict], prereg: Prereg) -> str:
    if not getattr(prereg.analysis, "bands_calibrated", True):
        return "uncalibrated: the prereg bands do not yet apply to its own instrument"
    ins = prereg.instrument
    seen = sorted({f"{r.get('compaction_mode') or 'turns'}/{r.get('context_budget_tokens')}" for r in rows if _is_llm(r)})
    return (f"instrument differs from the prereg ({ins.compaction_mode}/{ins.context_budget_tokens}); "
            f"rows carry {', '.join(seen)}; the bands were calibrated on the prereg instrument")


def _local_pricing(rows: list[dict]) -> bool:
    """True when every priced LLM row uses the zero-cost local basis (a Phase
    A run against a locally served model)."""
    llm = [r for r in rows if _is_llm(r) and not r.get("infra_excluded")]
    return bool(llm) and all(r.get("pricing_basis") == "local" for r in llm)


def check_cost_within_projection(rows: list[dict], prereg: Prereg, run_dir: Path | None = None, **_) -> dict:
    """Per-episode cost against the preregistered limit. Paused arms use the
    per-episode table. Replay and injected arms scale with call count (calls
    scale inversely with provider latency), so their limit is the factor
    times the larger of the table floor and per-call cost times calls."""
    if _local_pricing(rows):
        return _predicate(
            "cost_within_projection", SKIP,
            "local pricing basis: every token is priced at zero, there is no spend to project",
        )
    estimates = episode_cost_estimates(prereg)
    factor = prereg.analysis.cost_projection_factor
    per_call = per_call_cost(prereg)
    per = {}
    failing = []
    evaluated = 0
    for row in _latest(rows):
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        cond = str(row.get("condition_id"))
        mode = row.get("conversation_mode")
        if mode is not None and mode != prereg.instrument.conversation_mode:
            per.setdefault(f"{cond}/s{row.get('seed')}", {
                "status": SKIP,
                "reason": f"conversation_mode {mode!r} is not the preregistered instrument",
            })
            continue
        est = estimates.get(cond)
        cost = row.get("cost_usd")
        if est is None or not isinstance(cost, (int, float)):
            per.setdefault(cond, {"status": SKIP, "reason": "no preregistered estimate" if est is None else "no cost"})
            continue
        evaluated += 1
        table_limit = est * factor
        arm = str(row.get("cadence_arm") or "")
        calls = None
        per_call_limit = None
        if arm != "paused":
            rate = per_call.get(str(row.get("controller")))
            calls = _row_calls(run_dir, row)
            if rate is not None and calls:
                per_call_limit = rate * calls * factor
        limit = max(table_limit, per_call_limit or 0.0)
        entry = per.setdefault(cond, {"estimate_usd": est, "limit_usd": round(table_limit, 4), "episodes": []})
        entry["episodes"].append({
            "seed": row.get("seed"), "cost_usd": round(float(cost), 4), "ok": float(cost) <= limit,
            "calls": calls,
            "table_limit_usd": round(table_limit, 4),
            "per_call_limit_usd": round(per_call_limit, 4) if per_call_limit is not None else None,
            "limit_usd": round(limit, 4),
        })
        if float(cost) > limit:
            failing.append(f"{cond} seed {row.get('seed')} {float(cost):.2f} > {limit:.2f}")
    if evaluated == 0:
        return _predicate("cost_within_projection", SKIP, "no priced episodes with a preregistered estimate", per)
    if _uncalibrated(rows, prereg):
        detail = (_uncalibrated_reason(rows, prereg) + f"; {evaluated} episodes evaluated, "
                  + (f"{len(failing)} above the limit that would apply ({'; '.join(failing)})" if failing
                     else "all within the limit that would apply"))
        return _predicate("cost_within_projection", SKIP, detail, per, evaluated)
    status = FAIL if failing else PASS
    detail = f"factor {factor}; " + ("; ".join(failing) if failing else f"{evaluated} episodes within limit")
    return _predicate("cost_within_projection", status, detail, per, evaluated)


def check_hash_freeze(rows: list[dict], **_) -> dict:
    by_cond: dict[str, dict[str, set]] = defaultdict(lambda: {"system_prompt_sha256": set(), "tool_schema_sha256": set()})
    by_config: dict[str, set] = defaultdict(set)
    for row in rows:
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        cond = str(row.get("condition_id"))
        for key in ("system_prompt_sha256", "tool_schema_sha256"):
            if row.get(key):
                by_cond[cond][key].add(row[key])
        if row.get("config_sha256"):
            by_config[str(row.get("config"))].add(row["config_sha256"])
    if not by_cond:
        return _predicate("hash_freeze", SKIP, "no LLM rows with hashes")
    per = {}
    failing = []
    for cond, hashes in sorted(by_cond.items()):
        per[cond] = {k: sorted(v) for k, v in hashes.items()}
        for key, values in hashes.items():
            if len(values) > 1:
                failing.append(f"{cond}: {len(values)} distinct {key}")
    for config, values in sorted(by_config.items()):
        per[f"config:{config}"] = sorted(values)
        if len(values) > 1:
            failing.append(f"config {config}: {len(values)} distinct config_sha256")
    status = FAIL if failing else PASS
    return _predicate("hash_freeze", status, "; ".join(failing) if failing else "one prompt, schema, and config hash per condition", per)


def _row_latency_ms(step: dict):
    for key in ("injected_latency_ms", "inference_wall_ms"):
        value = step.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    return None


def _row_is_billed_call(step: dict) -> bool:
    """A row that billed the replay clock for one provider call. Rows written
    by the agent since clock_billed exists carry the flag; older traces fall
    back to the measured wall time as the call marker (control rows written
    after the last call copy the draw and the advanced ticks without one)."""
    if "clock_billed" in step:
        return bool(step.get("clock_billed"))
    wall = step.get("inference_wall_ms")
    return isinstance(wall, (int, float)) and not isinstance(wall, bool)


def check_replay_clock(rows: list[dict], run_dir: Path, prereg: Prereg, **_) -> dict:
    per = {}
    failing = []
    evaluated = 0
    tol_base = prereg.analysis.clock_tick_tolerance_base
    tol_per_call = prereg.analysis.clock_tick_tolerance_per_call
    for row in _latest(rows):
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        rate = row.get("latency_replay_rate")
        if not isinstance(rate, (int, float)) or not rate:
            continue
        cond = str(row.get("condition_id"))
        trace, _metrics = _paths(run_dir, row)
        if not trace.is_file():
            per[f"{cond}/s{row.get('seed')}"] = {"status": SKIP, "reason": "trace missing"}
            continue
        steps = [s for s in _trace_rows(trace) if _is_step(s)]
        # A row advances the clock only when a provider call happened on it
        # (it carries a latency). Control rows written after the last call,
        # such as final_state, repeat the last call's advanced ticks and must
        # not be counted twice.
        # The measured wall time marks a real call; the draw (injected arms)
        # is the value billed to the clock. Control rows copy the last draw
        # without a wall time and are excluded by this marker.
        billed_rows = [(_row_latency_ms(s), s) for s in steps if _row_is_billed_call(s)]
        # Every billed row's advancement counts toward the total. A billed row
        # without a recorded latency (the terminal_state row when the last
        # call's advance ended the episode) contributes its ticks directly to
        # the expected total since its seconds are not on the row.
        called = [(ms, s) for ms, s in billed_rows if ms is not None]
        advanced = sum(int(s.get("latency_advanced_ticks") or 0) for _, s in billed_rows)
        billed_s = sum(ms / 1000.0 for ms, _ in called)
        unlatencied_ticks = sum(
            int(s.get("latency_advanced_ticks") or 0) for ms, s in billed_rows if ms is None
        )
        calls = len(called)
        # When the clock advance of the last call ends the episode, the agent
        # logs no step row for that call; its advancement appears only on the
        # terminal_state control row, without a latency. Accept exactly that
        # one unlogged final call and report it.
        unlogged_final = 0
        last = steps[-1] if steps else None
        if (
            last is not None and last.get("action_name") == "terminal_state"
            and not _row_is_billed_call(last) and "clock_billed" not in last
        ):
            unlogged_final = int(last.get("latency_advanced_ticks") or 0)
        expected_ticks = billed_s * float(rate) + unlatencied_ticks
        total = row.get("latency_replay_total_ticks")
        evaluated += 1
        total_int = int(total) if isinstance(total, (int, float)) else None
        ok_sum = total_int is not None and total_int in (advanced, advanced + unlogged_final)
        tolerance = tol_base + tol_per_call * calls
        ok_billed = abs(expected_ticks - advanced) <= tolerance
        per[f"{cond}/s{row.get('seed')}"] = {
            "latency_replay_total_ticks": total, "sum_latency_advanced_ticks": advanced,
            "unlogged_final_call_ticks": unlogged_final,
            "billed_seconds": round(billed_s, 3), "rate": rate,
            "billed_rows_without_latency_ticks": unlatencied_ticks,
            "expected_ticks": round(expected_ticks, 1), "calls": calls,
            "tolerance_ticks": round(tolerance, 3), "ok": bool(ok_sum and ok_billed),
        }
        if not ok_sum:
            failing.append(f"{cond} seed {row.get('seed')}: rows sum {advanced} (+{unlogged_final} unlogged final) != total {total}")
        if not ok_billed:
            failing.append(f"{cond} seed {row.get('seed')}: billed {expected_ticks:.0f} vs advanced {advanced} (tol {tolerance:.0f})")
    if evaluated == 0:
        return _predicate("replay_clock_reconciles", SKIP, "no replay or injected episodes with traces", per)
    status = FAIL if failing else PASS
    return _predicate("replay_clock_reconciles", status, "; ".join(failing) if failing else f"{evaluated} episodes reconcile", per, evaluated)


def check_deposits_match(rows: list[dict], run_dir: Path, **_) -> dict:
    per = {}
    failing = []
    evaluated = 0
    for row in _latest(rows):
        if row.get("infra_excluded"):
            continue
        cond = str(row.get("condition_id"))
        trace, metrics = _paths(run_dir, row)
        if not metrics.is_file() or metrics.stat().st_size == 0 or not trace.is_file():
            per[f"{cond}/s{row.get('seed')}"] = {"status": SKIP, "reason": "metrics or trace missing"}
            continue
        from_metrics = deposits_by_tick(metrics).get("final")
        from_trace = deposits_by_tick_from_trace(trace).get("final")
        if from_metrics is None or from_trace is None:
            per[f"{cond}/s{row.get('seed')}"] = {"status": SKIP, "reason": "undecodable"}
            continue
        evaluated += 1
        ok = int(from_metrics) == int(from_trace)
        per[f"{cond}/s{row.get('seed')}"] = {"metrics": from_metrics, "trace": from_trace, "ok": ok}
        if not ok:
            failing.append(f"{cond} seed {row.get('seed')}: metrics {from_metrics} != trace {from_trace}")
    if evaluated == 0:
        return _predicate("deposits_match", SKIP, "no episodes with both a metrics file and a trace", per)
    status = FAIL if failing else PASS
    return _predicate("deposits_match", status, "; ".join(failing) if failing else f"{evaluated} episodes match", per, evaluated)


def _manifest_provider(run_dir: Path) -> str | None:
    manifest = run_dir / "manifest.json"
    if not manifest.is_file():
        return None
    try:
        data = json.loads(manifest.read_text())
    except (OSError, ValueError):
        return None
    instrument = data.get("llm_instrument") or {}
    return instrument.get("provider")


def check_stateless_cache_band(rows: list[dict], run_dir: Path, prereg: Prereg, **_) -> dict:
    frac_band = tuple(prereg.analysis.cached_fraction_band)
    wpc_band = tuple(prereg.analysis.cache_writes_per_call_band)
    if _manifest_provider(run_dir) == "fake":
        return _predicate(
            "stateless_cache_band", SKIP,
            "fake provider: simulated token counts are not calibrated to the band",
        )
    if _manifest_provider(run_dir) == "local" or _local_pricing(rows):
        return _predicate(
            "stateless_cache_band", SKIP,
            "local provider: the band was measured on Bedrock; a local server reports its own cache fields or none",
        )
    if _uncalibrated(rows, prereg):
        return _predicate(
            "stateless_cache_band", SKIP,
            _uncalibrated_reason(rows, prereg),
        )
    per = {}
    failing = []
    evaluated = 0
    for row in _latest(rows):
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        cond = str(row.get("condition_id"))
        key = f"{cond}/s{row.get('seed')}"
        if row.get("conversation_mode") != "stateless":
            per[key] = {"status": SKIP, "reason": f"conversation_mode {row.get('conversation_mode')!r}"}
            continue
        prompt = row.get("tokens_prompt") or 0
        cached = row.get("tokens_cached") or 0
        writes = row.get("tokens_cache_write") or 0
        if not prompt:
            per[key] = {"status": SKIP, "reason": "no prompt tokens"}
            continue
        trace, _metrics = _paths(run_dir, row)
        calls = None
        if trace.is_file():
            calls = episode_behavior(trace).get("calls")
        if not calls:
            calls = row.get("steps")
        if not calls:
            per[key] = {"status": SKIP, "reason": "call count unavailable"}
            continue
        evaluated += 1
        frac = cached / prompt
        wpc = writes / calls
        ok_frac = frac_band[0] <= frac <= frac_band[1]
        ok_wpc = wpc_band[0] <= wpc <= wpc_band[1]
        per[key] = {"cached_fraction": round(frac, 4), "cache_writes_per_call": round(wpc, 1), "calls": calls, "ok": ok_frac and ok_wpc}
        if not ok_frac:
            failing.append(f"{key}: cached fraction {frac:.3f} outside {frac_band}")
        if not ok_wpc:
            failing.append(f"{key}: cache writes per call {wpc:.0f} outside {wpc_band}")
    if evaluated == 0:
        return _predicate("stateless_cache_band", SKIP, "no stateless LLM episodes", per)
    status = FAIL if failing else PASS
    return _predicate("stateless_cache_band", status, "; ".join(failing) if failing else f"{evaluated} episodes inside the band", per, evaluated)


def check_injected_tool_surface(rows: list[dict], **_) -> dict:
    injected = [r for r in _latest(rows) if r.get("cadence_arm") == "injected" and not r.get("infra_excluded")]
    if not injected:
        return _predicate("injected_tool_surface", SKIP, "no injected arm")
    replay_hashes: dict[tuple, set] = defaultdict(set)
    for r in rows:
        arm = str(r.get("cadence_arm") or "")
        if arm.startswith("replay_") and r.get("tool_schema_sha256"):
            replay_hashes[(r.get("controller"), r.get("level"))].add(r["tool_schema_sha256"])
    per = {}
    failing = []
    for r in injected:
        key = (r.get("controller"), r.get("level"))
        cond = str(r.get("condition_id"))
        expected = replay_hashes.get(key, set())
        actual = r.get("tool_schema_sha256")
        ok = bool(expected) and actual in expected
        per[f"{cond}/s{r.get('seed')}"] = {"injected": actual, "replay": sorted(expected), "ok": ok}
        if not ok:
            failing.append(f"{cond} seed {r.get('seed')}: tool schema {actual} not among replay {sorted(expected)}")
    status = FAIL if failing else PASS
    return _predicate("injected_tool_surface", status, "; ".join(failing) if failing else "injected arm matches the replay tool schema", per)


def _read_json(path: Path):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def check_plan_complete(rows: list[dict], run_dir: Path, **_) -> dict:
    """Every planned (condition, seed) has a summary row and the runner did
    not stop on the spend cap. The plan comes from manifest.json (conditions
    and seed_sets); the stop state from run_status.json, written by the runner
    at the end of the run. A preflight verdict is only meaningful on a
    complete run."""
    manifest = _read_json(Path(run_dir) / "manifest.json")
    if not manifest:
        return _predicate("plan_complete", SKIP, "no manifest.json")
    conditions = [str(c) for c in manifest.get("conditions") or []]
    seed_sets = manifest.get("seed_sets") or {}
    controllers = manifest.get("controllers") or {}
    llm_controllers = set(controllers.get("llm") or ())
    scripted_controllers = set(controllers.get("scripted") or ())
    have = {(str(r.get("condition_id")), int(r.get("seed"))) for r in rows if r.get("seed") is not None}
    missing = []
    planned = 0
    for cond in conditions:
        controller = cond.split("_", 1)[0]
        if controller in llm_controllers:
            seeds = seed_sets.get("llm") or []
        elif controller in scripted_controllers:
            seeds = seed_sets.get("scripted") or []
        else:
            seeds = seed_sets.get("llm") or []
        for seed in seeds:
            planned += 1
            if (cond, int(seed)) not in have:
                missing.append(f"{cond}/s{seed}")
    status_doc = _read_json(Path(run_dir) / "run_status.json") or {}
    cap_hit = bool(status_doc.get("cap_hit"))
    per = {
        "planned_pairs": planned,
        "missing": missing,
        "cap_hit": cap_hit,
        "run_status_present": bool(status_doc),
    }
    problems = []
    if missing:
        problems.append(f"{len(missing)} planned pair(s) without a row: " + ", ".join(missing[:12]))
    if cap_hit:
        problems.append("runner stopped on the spend cap")
    if planned == 0:
        return _predicate("plan_complete", SKIP, "manifest lists no planned episodes", per)
    status = FAIL if problems else PASS
    detail = "; ".join(problems) if problems else f"{planned} planned pairs present, cap not hit"
    return _predicate("plan_complete", status, detail, per)


def check_context_budget_respected(rows: list[dict], run_dir: Path, **_) -> dict:
    """Every billed request stays within the compaction budget plus one turn
    of growth and under the 272K token pricing tier."""
    per = {}
    failing = []
    evaluated = 0
    for row in _latest(rows):
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        budget = row.get("context_budget_tokens")
        if row.get("compaction_mode") != "tokens" or not isinstance(budget, int):
            continue
        key = f"{row.get('condition_id')}/s{row.get('seed')}"
        trace, _metrics = _paths(run_dir, row)
        if not trace.is_file():
            per[key] = {"status": SKIP, "reason": "trace missing"}
            continue
        prompts = []
        zero_rows = 0
        for s in _trace_rows(trace):
            if not (_is_step(s) and s.get("model_response") and isinstance(s.get("tokens_prompt"), int)):
                continue
            prompts.append(int(s["tokens_prompt"]))
            # A turn billed at zero prompt tokens means the server reported
            # no input usage, which is the compaction trigger: the budget
            # was never enforced. Compaction rows whose summary call failed
            # legitimately carry zero and are counted elsewhere.
            if int(s["tokens_prompt"]) <= 0 and s.get("action_name") != "compaction":
                zero_rows += 1
        if not prompts:
            per[key] = {"status": SKIP, "reason": "no billed rows"}
            continue
        evaluated += 1
        limit = min(budget + CONTEXT_BUDGET_SLACK_TOKENS, PRICING_TIER_TOKENS)
        peak = max(prompts)
        ok = peak <= limit and zero_rows == 0
        per[key] = {"budget": budget, "limit": limit, "peak_prompt_tokens": peak, "billed_rows": len(prompts),
                    "zero_prompt_rows": zero_rows, "ok": ok}
        if peak > limit:
            failing.append(f"{key}: peak prompt {peak} > limit {limit}")
        if zero_rows:
            failing.append(f"{key}: {zero_rows} billed turn rows report zero prompt tokens (budget unenforced)")
    if evaluated == 0:
        return _predicate("context_budget_respected", SKIP, "no tokens-mode episodes with a budget", per)
    status = FAIL if failing else PASS
    return _predicate("context_budget_respected", status,
                      "; ".join(failing) if failing else f"{evaluated} episodes within budget and under the 272K tier",
                      per, evaluated)


def check_compaction_summaries_ok(rows: list[dict], run_dir: Path, **_) -> dict:
    """Every compaction summary call completed with real text: no request
    error, no output-cap cutoff, no fallback placeholder in the context."""
    per = {}
    failing = []
    evaluated = 0
    for row in _latest(rows):
        if not _is_llm(row) or row.get("infra_excluded"):
            continue
        if row.get("compaction_mode") != "tokens":
            continue
        key = f"{row.get('condition_id')}/s{row.get('seed')}"
        trace, _metrics = _paths(run_dir, row)
        if not trace.is_file():
            per[key] = {"status": SKIP, "reason": "trace missing"}
            continue
        comps = [s for s in _trace_rows(trace) if _is_step(s) and s.get("action_name") == "compaction"]
        if not comps:
            per[key] = {"status": SKIP, "reason": "no compaction rows"}
            continue
        evaluated += 1
        bad = []
        for s in comps:
            reasons = []
            if s.get("summary_error"):
                reasons.append(f"error: {str(s['summary_error'])[:80]}")
            if s.get("summary_status") == "incomplete":
                reasons.append("incomplete")
            if (s.get("summary_text") or "") == SUMMARY_FALLBACK or not s.get("summary_text"):
                reasons.append("fallback text")
            if reasons:
                bad.append(f"compaction {s.get('compaction_index')}: " + ", ".join(reasons))
        per[key] = {"compactions": len(comps), "failed": len(bad), "ok": not bad}
        if bad:
            failing.append(f"{key}: " + "; ".join(bad))
    if evaluated == 0:
        return _predicate("compaction_summaries_ok", SKIP, "no compaction rows in any tokens-mode episode", per)
    status = FAIL if failing else PASS
    return _predicate("compaction_summaries_ok", status,
                      "; ".join(failing) if failing else f"{evaluated} episodes, every summary call completed",
                      per, evaluated)


PREDICATES = (
    check_plan_complete,
    check_terminal_or_disclosed_cap,
    check_infra_fraction,
    check_cost_within_projection,
    check_hash_freeze,
    check_replay_clock,
    check_deposits_match,
    check_stateless_cache_band,
    check_context_budget_respected,
    check_compaction_summaries_ok,
    check_injected_tool_surface,
)


def run_preflight(run_dir: Path, prereg: Prereg) -> dict:
    run_dir = Path(run_dir)
    rows = _load_rows(run_dir)
    results = [fn(rows=rows, run_dir=run_dir, prereg=prereg) for fn in PREDICATES]
    evidence = sum(r.get("evaluated", 0) for r in results if r["name"] in EVIDENCE_PREDICATES)
    if any(r["status"] == FAIL for r in results):
        overall = FAIL
    elif evidence == 0:
        # Nothing measured: an empty or all-SKIP run is not a passing preflight.
        overall = INCONCLUSIVE
    else:
        overall = PASS
    return {
        "run_dir": str(run_dir),
        "prereg": prereg.name,
        "attempts": len(rows),
        "episodes": len(_latest(rows)),
        "overall": overall,
        "evidence_episodes": evidence,
        "predicates": results,
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# Preflight report",
        "",
        f"Run: {report['run_dir']}",
        f"Preregistration: {report['prereg']}",
        f"Attempts: {report['attempts']}; episodes (latest attempt): {report['episodes']}",
        f"Overall: {report['overall']}",
        "",
        "| predicate | status | detail |",
        "|---|---|---|",
    ]
    for p in report["predicates"]:
        lines.append(f"| {p['name']} | {p['status']} | {p['detail']} |")
    lines.append("")
    return "\n".join(lines)


def write_report(report: dict, out_json: Path | None, out_md: Path | None) -> None:
    if out_json:
        Path(out_json).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if out_md:
        Path(out_md).write_text(render_markdown(report))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--prereg", choices=sorted(PREREGS), default="amendment1")
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args(argv)
    report = run_preflight(args.run_dir, PREREGS[args.prereg])
    write_report(report, args.out_json, args.out_md)
    print(render_markdown(report))
    return 0 if report["overall"] == PASS else 1


if __name__ == "__main__":
    sys.exit(main())
