#!/usr/bin/env python3
"""Build an injected-latency draw pool from a replay arm's traces.

Amendment 1 item B5 doses an injected-latency arm with the campaign replay
arm's own measured per-call latencies. This tool harvests those latencies
from the replay arm's traces (latest attempt per seed) and writes the pool
as one JSON file that tools/baselines/llm_agent.py --injected-latency-file
consumes and validates.

Rows that count: record_type == "step" (a missing record_type counts as a
step, matching episode_metrics), agent_id >= 0 (control events are
excluded), and a numeric inference_wall_ms. This is the same definition
episode_metrics.episode_behavior uses for its latency percentiles, and the
per-seed p50/p95 printed at the end are cross-checked against it.

By design the pool is "the treatment as billed": the latest attempt per seed
is used even when it was infra-excluded, and request-timeout or retry
windows stay in the pool, because the replay arm billed those windows to
the sim clock too. The pool builder does not check that the source
condition is a replay arm; pass the replay condition id.

Usage:
    build_injected_latency.py <run_dir> --condition terra_L1_replay_f1 \
        --seeds 1-8 --out rebuttal/data/injected_latency_terra_L1_2hz.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import statistics
import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from episode_metrics import _nearest_rank, _trace_rows, episode_behavior  # noqa: E402

KIND = "injected_latency_draws"
SCHEMA_VERSION = 1
ROW_FILTER = (
    "record_type==step and agent_id>=0 and inference_wall_ms is numeric; "
    "latest attempt per seed"
)


def values_sha256(values_ms) -> str:
    text = json.dumps(list(values_ms), separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_seeds(spec: str) -> list[int]:
    seeds: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return sorted(set(seeds))


def latencies_from_rows(rows) -> list[float]:
    """Per-call measured latencies that count toward the draw pool."""
    out: list[float] = []
    for row in rows:
        if row.get("record_type", "step") != "step":
            continue
        agent_id = row.get("agent_id")
        if not isinstance(agent_id, int) or isinstance(agent_id, bool) or agent_id < 0:
            continue
        wall = row.get("inference_wall_ms")
        if isinstance(wall, bool) or not isinstance(wall, (int, float)):
            continue
        out.append(float(wall))
    return out


def latest_attempt_traces(condition_dir: Path) -> dict[int, Path]:
    """seed -> highest-attempt trace (.jsonl or .jsonl.gz) under a condition
    dir. Both suffixes are stripped before the slug is parsed, so gzipped
    committed traces resolve the same as raw ones."""
    traces_dir = condition_dir / "traces"
    best: dict[int, tuple[int, Path]] = {}
    if not traces_dir.is_dir():
        return {}
    for path in list(traces_dir.glob("*.jsonl")) + list(traces_dir.glob("*.jsonl.gz")):
        name = path.name
        for suffix in (".jsonl.gz", ".jsonl"):
            if name.endswith(suffix):
                name = name[: -len(suffix)]
                break
        try:
            seed = int(name.rsplit("_s", 1)[1].split("_a")[0])
            attempt = int(name.rsplit("_a", 1)[1])
        except (IndexError, ValueError):
            continue
        if seed not in best or attempt > best[seed][0]:
            best[seed] = (attempt, path)
    return {seed: pair[1] for seed, pair in best.items()}


def git_head(run_dir: Path):
    try:
        text = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(run_dir), check=True,
            capture_output=True, text=True,
        ).stdout.strip()
        return text or None
    except Exception:
        return None


def build_pool(run_dir: Path, condition: str, seeds: list[int], model=None) -> dict:
    condition_dir = run_dir / condition
    if not condition_dir.is_dir():
        raise SystemExit(f"no condition directory {condition_dir}")
    traces = latest_attempt_traces(condition_dir)
    values: list[float] = []
    source_traces = []
    header_model = None
    per_seed = []
    for seed in seeds:
        path = traces.get(seed)
        if path is None:
            raise SystemExit(f"{condition}: no trace for seed {seed}")
        rows = _trace_rows(path)
        if rows and rows[0].get("record_type") == "episode_header":
            header_model = header_model or rows[0].get("api_model") or rows[0].get("model")
        seed_values = latencies_from_rows(rows)
        if not seed_values:
            raise SystemExit(f"{path}: no latency rows")
        attempt = int(path.name.split("_a", 1)[1].split(".")[0])
        source_traces.append({
            "seed": seed,
            "attempt": attempt,
            "path": str(path.relative_to(run_dir)),
            "sha256": file_sha256(path),
            "n": len(seed_values),
        })
        behavior = episode_behavior(rows)
        per_seed.append((
            seed, len(seed_values),
            _nearest_rank(sorted(seed_values), 0.5), _nearest_rank(sorted(seed_values), 0.95),
            behavior.get("latency_p50_ms"), behavior.get("latency_p95_ms"),
        ))
        values.extend(seed_values)
    values.sort()
    model = model or header_model
    if not model:
        raise SystemExit("could not determine the model; pass --model")
    controller, level = condition.split("_", 2)[:2]
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": KIND,
        "model": model,
        "controller": controller,
        "level": level,
        "source_run": str(run_dir),
        "source_condition_id": condition,
        "source_run_git_sha": git_head(run_dir),
        "source_traces": source_traces,
        "seeds": seeds,
        "row_filter": ROW_FILTER,
        "n": len(values),
        "stats": {
            "p50_ms": _nearest_rank(values, 0.5),
            "p95_ms": _nearest_rank(values, 0.95),
            "mean_ms": statistics.fmean(values),
            "min_ms": values[0],
            "max_ms": values[-1],
        },
        "values_ms": values,
        "values_sha256": values_sha256(values),
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "_per_seed": per_seed,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--condition", required=True)
    parser.add_argument("--seeds", required=True, help="e.g. 1-8 or 1,2,5")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default=None,
                        help="override the model recorded in the trace header")
    args = parser.parse_args(argv)
    pool = build_pool(args.run_dir, args.condition, parse_seeds(args.seeds), args.model)
    per_seed = pool.pop("_per_seed")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(pool, indent=1) + "\n")
    print(f"wrote {args.out}: n={pool['n']} model={pool['model']} "
          f"p50={pool['stats']['p50_ms']:.1f} p95={pool['stats']['p95_ms']:.1f} ms")
    print("seed  n     p50_ms   p95_ms   behavior_p50  behavior_p95")
    for seed, n, p50, p95, b50, b95 in per_seed:
        print(f"{seed:4d} {n:5d} {p50:9.1f} {p95:9.1f} {b50!s:>12} {b95!s:>12}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
