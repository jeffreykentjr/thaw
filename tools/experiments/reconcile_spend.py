#!/usr/bin/env python3
"""Reconcile modeled LLM spend across traces, summary rows, and the ledger.

For one or more level-matrix run directories (or summary.jsonl files) this
tool recomputes every LLM episode's cost from its token counts under three
bases and checks that the three committed records agree:

  legacy_flat               the flat 2.50 / 10.00 USD per Mtok model every
                            pre-schema-5 ledger figure was built on
  bedrock_list_upper        per-model Bedrock list prices with no cache
                            information (cached = 0), an upper bound
  bedrock_list_cache_aware  per-model list prices using the cached-token
                            fields from the trace (or the schema-5 row)

Checks (each failure is reported and makes the exit code nonzero):

  row vs trace     the row's token counts equal the trace sums, and the
                   row's cost_usd equals the recomputation under the row's
                   own pricing basis (rows without a pricing_basis field,
                   i.e. every pre-schema-5 row, are legacy_flat)
  row vs ledger    the ledger's settled actual_usd for the attempt's key
                   equals the row's cost_usd
  recomputable     a row whose basis or model cannot be priced (unknown
                   pricing_basis, a model id missing from the price table)
                   is a mismatch, never silently accepted

The pricing model for a row is the cell's configured model: the controller
name canonicalized through llm_pricing (terra -> openai.gpt-5.6-terra), the
same resolution the runner uses. served_model is consulted only when the
controller is unknown, because a dated served-model snapshot id would
otherwise make every row unpriceable.

Runs whose traces are archived off-repo (the committed campaign and pilot
directories carry summary rows only) are reconciled from rows and ledger;
the trace column reads "absent" and the cache-aware basis equals the upper
bound for schema 4 rows.

Usage:
    python tools/experiments/reconcile_spend.py <run_dir>... [--out-json PATH]
        [--markdown] [--tolerance-usd 0.005]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

try:
    from tools.baselines.llm_pricing import (
        LEGACY_FLAT,
        PRICES,
        call_cost_usd,
        canonical_model_id,
    )
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "baselines"))
    from llm_pricing import (  # type: ignore
        LEGACY_FLAT,
        PRICES,
        call_cost_usd,
        canonical_model_id,
    )

try:
    from tools.experiments.episode_metrics import open_text, resolve_trace
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from episode_metrics import open_text, resolve_trace  # type: ignore

BASES = ("legacy_flat", "bedrock_list_upper", "bedrock_list_cache_aware")
DEFAULT_TOLERANCE_USD = 0.005
UNKNOWN_MODEL = "unknown"


def resolve_model(row: dict) -> str:
    """Pricing model for a summary row, resolved the way the runner prices
    the cell: controller name first, served_model only as a fallback."""
    for candidate in (row.get("controller"), row.get("served_model")):
        canonical = canonical_model_id(candidate)
        if canonical in PRICES:
            return canonical
    served = row.get("served_model")
    return str(served) if served else UNKNOWN_MODEL


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    if not path.is_file():
        return rows
    with open_text(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows


def _nonneg_int(value) -> int:
    return value if type(value) is int and value >= 0 else 0


@dataclass
class TokenCounts:
    prompt: int = 0
    completion: int = 0
    cached: int = 0
    cache_write: int = 0

    def has_cache_fields(self) -> bool:
        return self.cached > 0 or self.cache_write > 0


def trace_counts(rows: list[dict]) -> TokenCounts:
    counts = TokenCounts()
    for row in rows:
        counts.prompt += _nonneg_int(row.get("tokens_prompt"))
        counts.completion += _nonneg_int(row.get("tokens_completion"))
        counts.cached += _nonneg_int(row.get("tokens_cached"))
        counts.cache_write += _nonneg_int(row.get("tokens_cache_write"))
    return counts


def row_counts(row: dict) -> TokenCounts:
    return TokenCounts(
        prompt=_nonneg_int(row.get("tokens_prompt")),
        completion=_nonneg_int(row.get("tokens_completion")),
        cached=_nonneg_int(row.get("tokens_cached")),
        cache_write=_nonneg_int(row.get("tokens_cache_write")),
    )


def legacy_cost(counts: TokenCounts) -> float:
    return (
        counts.prompt / 1_000_000.0 * LEGACY_FLAT.input_per_mtok
        + counts.completion / 1_000_000.0 * LEGACY_FLAT.output_per_mtok
    )


def costs_for(model: str, counts: TokenCounts) -> dict[str, float]:
    """All three bases. Raises KeyError when the model has no list price."""
    legacy = legacy_cost(counts)
    upper = call_cost_usd(model, counts.prompt, counts.completion, basis="bedrock_list")
    aware = call_cost_usd(
        model, counts.prompt, counts.completion,
        cached_tokens=counts.cached, cache_write_tokens=counts.cache_write,
        basis="bedrock_list",
    )
    return {
        "legacy_flat": legacy,
        "bedrock_list_upper": upper,
        "bedrock_list_cache_aware": aware,
    }


def ledger_key(row: dict) -> str:
    return (
        f"{row.get('batch_id')}:{row.get('condition_id')}:"
        f"seed={row.get('seed')}:attempt={row.get('attempt')}"
    )


def ledger_settled(rows: list[dict]) -> dict[str, float]:
    """Last-write-wins settled actuals keyed by ledger key."""
    state: dict[str, dict] = {}
    for row in rows:
        key = row.get("key")
        if isinstance(key, str):
            state[key] = row
    return {
        key: float(row.get("actual_usd") or 0.0)
        for key, row in state.items()
        if row.get("status") == "settled"
    }


def resolve_summary(path: Path) -> tuple[Path, Path]:
    """(run_dir, summary_path) for a run dir or a summary.jsonl file. A run
    dir may hold summary.jsonl at its root or under llm/."""
    path = path.resolve()
    if path.is_file():
        return path.parent, path
    for candidate in (path / "summary.jsonl", path / "llm" / "summary.jsonl"):
        if candidate.is_file():
            return candidate.parent, candidate
    raise FileNotFoundError(f"no summary.jsonl under {path}")


def find_ledger(run_dir: Path) -> Path | None:
    direct = run_dir / "spend_ledger.jsonl"
    if direct.is_file():
        return direct
    for parent in (run_dir, run_dir.parent):
        manifest = parent / "manifest.json"
        if manifest.is_file():
            try:
                named = json.loads(manifest.read_text()).get("aggregate_spend_ledger")
            except (json.JSONDecodeError, AttributeError):
                named = None
            if isinstance(named, str) and Path(named).is_file():
                return Path(named)
            if (parent / "spend_ledger.jsonl").is_file():
                return parent / "spend_ledger.jsonl"
    return None


def _trace_matches(header: dict, row: dict) -> bool:
    if header.get("record_type") not in (None, "episode_header"):
        return False
    if header.get("condition_id") != row.get("condition_id"):
        return False
    if header.get("seed") != row.get("seed"):
        return False
    run_id = header.get("run_id")
    return run_id is None or run_id == row.get("run_id")


def find_trace(run_dir: Path, row: dict, index: dict[Path, dict] | None) -> Path | None:
    slug = f"{row.get('condition_id')}_s{row.get('seed')}_a{row.get('attempt')}.jsonl"
    direct = resolve_trace(run_dir / str(row.get("condition_id")) / "traces" / slug)
    if direct.is_file():
        return direct
    if index is None:
        return None
    for path, header in index.items():
        if _trace_matches(header, row) and (
            path.name.endswith(f"_a{row.get('attempt')}.jsonl")
            or path.name.endswith(f"_a{row.get('attempt')}.jsonl.gz")
        ):
            return path
    return None


def trace_index(run_dir: Path) -> dict[Path, dict]:
    """Episode header of every trace under the run dir, for the fallback match
    when the canonical path does not exist."""
    index: dict[Path, dict] = {}
    for path in sorted(
        list(run_dir.glob("*/traces/*.jsonl")) + list(run_dir.glob("*/traces/*.jsonl.gz"))
    ):
        with open_text(path) as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    header = json.loads(line)
                except json.JSONDecodeError:
                    break
                if isinstance(header, dict):
                    index[path] = header
                break
    return index


@dataclass
class EpisodeRecord:
    run: str
    condition_id: str
    seed: int
    attempt: int
    model: str
    schema_version: int
    row_pricing_basis: str
    row_cost_usd: float
    row_tokens: dict
    trace_path: str | None
    trace_tokens: dict | None
    costs_from_row: dict
    costs_from_trace: dict | None
    ledger_actual_usd: float | None
    mismatches: list[str] = field(default_factory=list)


def reconcile_run(path: Path, tolerance: float = DEFAULT_TOLERANCE_USD) -> dict:
    run_dir, summary_path = resolve_summary(path)
    rows = [r for r in load_jsonl(summary_path) if r.get("stratum") == "llm"]
    ledger_path = find_ledger(run_dir)
    settled = ledger_settled(load_jsonl(ledger_path)) if ledger_path else {}
    index = trace_index(run_dir) if any(run_dir.glob("*/traces")) else None
    episodes: list[EpisodeRecord] = []
    for row in rows:
        model = resolve_model(row)
        schema = int(row.get("schema_version") or 0)
        basis = row.get("pricing_basis") or "legacy_flat"
        rc = row_counts(row)
        costs_row = _costs_or_none(model, rc)
        trace_path = find_trace(run_dir, row, index)
        tc = trace_counts(load_jsonl(trace_path)) if trace_path else None
        costs_trace = _costs_or_none(model, tc) if tc else None
        record = EpisodeRecord(
            run=str(run_dir), condition_id=str(row.get("condition_id")),
            seed=int(row.get("seed")), attempt=int(row.get("attempt") or 1),
            model=model, schema_version=schema, row_pricing_basis=basis,
            row_cost_usd=float(row.get("cost_usd") or 0.0),
            row_tokens=asdict(rc), trace_path=str(trace_path) if trace_path else None,
            trace_tokens=asdict(tc) if tc else None,
            costs_from_row=costs_row, costs_from_trace=costs_trace,
            ledger_actual_usd=settled.get(ledger_key(row)),
        )
        expected, reason = _basis_cost(costs_row, basis)
        if expected is None:
            record.mismatches.append(f"cannot recompute: {reason}")
        elif abs(expected - record.row_cost_usd) > tolerance:
            record.mismatches.append(
                f"row cost_usd {record.row_cost_usd:.4f} != recomputed "
                f"{expected:.4f} under {basis}"
            )
        if tc is not None and asdict(tc) != asdict(rc):
            record.mismatches.append(
                f"row tokens {asdict(rc)} != trace tokens {asdict(tc)}"
            )
        if record.ledger_actual_usd is not None and abs(
            record.ledger_actual_usd - record.row_cost_usd
        ) > tolerance:
            record.mismatches.append(
                f"ledger actual {record.ledger_actual_usd:.4f} != row cost "
                f"{record.row_cost_usd:.4f}"
            )
        episodes.append(record)
    return {
        "run_dir": str(run_dir),
        "summary_path": str(summary_path),
        "ledger_path": str(ledger_path) if ledger_path else None,
        "episodes": [asdict(e) for e in episodes],
        "by_condition": summarize(episodes),
        "totals": totals(episodes),
        "mismatch_count": sum(1 for e in episodes if e.mismatches),
    }


def _costs_or_none(model: str, counts: TokenCounts | None) -> dict:
    """Costs under every basis that can be computed. legacy_flat is always
    present; the bedrock_list bases are absent (and "unpriceable" names the
    model) when the model has no list price."""
    if counts is None:
        return {}
    try:
        return costs_for(model, counts)
    except KeyError:
        return {"legacy_flat": legacy_cost(counts), "unpriceable": model}


def _basis_cost(costs: dict, basis: str) -> tuple[float | None, str | None]:
    """(expected cost, None) or (None, reason) when it cannot be recomputed."""
    if basis == "legacy_flat":
        return costs.get("legacy_flat"), None
    if basis == "bedrock_list":
        value = costs.get("bedrock_list_cache_aware")
        if value is None:
            model = costs.get("unpriceable", UNKNOWN_MODEL)
            return None, f"no bedrock_list price for model {model!r}"
        return value, None
    return None, f"unknown pricing_basis {basis!r}"


def _accumulate(target: dict, episode: EpisodeRecord) -> None:
    target["episodes"] += 1
    target["row_cost_usd"] += episode.row_cost_usd
    if episode.ledger_actual_usd is not None:
        target["ledger_usd"] += episode.ledger_actual_usd
        target["ledger_episodes"] += 1
    if episode.trace_path:
        target["traces"] += 1
    for name in ("prompt", "completion", "cached", "cache_write"):
        target["tokens"][name] += episode.row_tokens[name]
    source = episode.costs_from_trace or episode.costs_from_row
    for basis in BASES:
        if basis in source:
            target["cost"][basis] += source[basis]
    if episode.mismatches:
        target["mismatches"] += 1


def _blank() -> dict:
    return {
        "episodes": 0, "traces": 0, "row_cost_usd": 0.0, "ledger_usd": 0.0,
        "ledger_episodes": 0, "mismatches": 0,
        "tokens": {"prompt": 0, "completion": 0, "cached": 0, "cache_write": 0},
        "cost": {basis: 0.0 for basis in BASES},
    }


def summarize(episodes: list[EpisodeRecord]) -> dict:
    by_condition: dict[str, dict] = defaultdict(_blank)
    for episode in episodes:
        _accumulate(by_condition[episode.condition_id], episode)
    return dict(sorted(by_condition.items()))


def totals(episodes: list[EpisodeRecord]) -> dict:
    total = _blank()
    for episode in episodes:
        _accumulate(total, episode)
    return total


def render(report: dict, markdown: bool) -> str:
    lines = []
    sep = " | " if markdown else "  "
    header = [
        "condition", "n", "traces", "prompt_tok", "cached_tok", "row_usd",
        "ledger_usd", "legacy_flat", "list_upper", "list_cache_aware", "mismatch",
    ]
    lines.append(f"run: {report['run_dir']}")
    lines.append(f"summary: {report['summary_path']}")
    lines.append(f"ledger: {report['ledger_path'] or 'none'}")
    if markdown:
        lines.append("")
        lines.append("| " + " | ".join(header) + " |")
        lines.append("|" + "|".join("---" for _ in header) + "|")
    else:
        lines.append(sep.join(header))
    rows = list(report["by_condition"].items()) + [("TOTAL", report["totals"])]
    for name, agg in rows:
        cells = [
            name, str(agg["episodes"]), str(agg["traces"]),
            str(agg["tokens"]["prompt"]), str(agg["tokens"]["cached"]),
            f"{agg['row_cost_usd']:.2f}",
            f"{agg['ledger_usd']:.2f}" if agg["ledger_episodes"] else "-",
            f"{agg['cost']['legacy_flat']:.2f}",
            f"{agg['cost']['bedrock_list_upper']:.2f}",
            f"{agg['cost']['bedrock_list_cache_aware']:.2f}",
            str(agg["mismatches"]),
        ]
        lines.append(("| " + " | ".join(cells) + " |") if markdown else sep.join(cells))
    for episode in report["episodes"]:
        for mismatch in episode["mismatches"]:
            lines.append(
                f"MISMATCH {episode['condition_id']} seed={episode['seed']} "
                f"attempt={episode['attempt']}: {mismatch}"
            )
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--markdown", action="store_true")
    parser.add_argument(
        "--tolerance-usd", type=float, default=DEFAULT_TOLERANCE_USD,
    )
    args = parser.parse_args(argv)
    reports = [reconcile_run(path, args.tolerance_usd) for path in args.runs]
    for report in reports:
        print(render(report, args.markdown))
        print()
    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(reports, indent=2, sort_keys=True) + "\n")
    return 1 if any(r["mismatch_count"] for r in reports) else 0


if __name__ == "__main__":
    raise SystemExit(main())
