#!/usr/bin/env python3
"""P2 design probe: scripted heuristic grids on the P2 axis configs.

Throwaway design probe for docs/reboot/p2_design.md. It runs
tools/baselines/heuristic_agent.py with the same flags run_level_matrix.py
passes to a scripted cell (synchronous, no realtime, K-gate with jitter CV
0.5, 40000 steps), writes the action log to a scratch directory, and appends
one JSON row per episode to --out with survival, the realized gap, and the
per-node and per-agent gather counts the P2 readouts need.

Cells come from a JSON file: a list of [config, controller, scope, K, seed]
where controller is "v1" (stock heuristic) or "v2" (--lane-assignment).

    .venv/bin/python tools/probes/p2/run_grid.py --cells cells.json \
        --out docs/reboot/p2_probes/grid.jsonl --workers 6 \
        --sim-binary target/release/thaw-sim --scratch /tmp/p2_actions

Rows already in --out (same config, controller, scope, K, seed) are skipped,
so a rerun resumes.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW_TYPES = ("geothermal_ore", "cryo_crystal", "xenoflora_sample")
RAW_TO_LANE = {
    "geothermal_ore": "thermal",
    "cryo_crystal": "power",
    "xenoflora_sample": "biofilter",
}
PRODUCTIVE = {"move_to", "gather", "process", "deposit", "repel"}


def load_config(name: str) -> dict:
    with (ROOT / "episodes" / f"{name}.toml").open("rb") as handle:
        return tomllib.load(handle)


def node_table(cfg: dict) -> dict[int, dict]:
    """sim node id -> {index, zone, type}, by spawn_world's id allocation
    (the same rule as dp_replay_agent.config_node_id_map)."""
    zones = cfg["map"]["zones"]
    routes = cfg["map"]["routes"]
    next_id = max(
        max(int(z["zone_id"]) for z in zones),
        max(int(r["route_id"]) for r in routes),
        int(cfg["agents"]["count"]),
    ) + 1
    table = {}
    for index, res in enumerate(cfg.get("resources", [])):
        if res["resource_type"] not in RAW_TYPES:
            continue
        table[next_id] = {
            "index": index,
            "zone": int(res["zone_id"]),
            "type": res["resource_type"],
        }
        next_id += 1
    return table


def key_of(cell) -> tuple:
    config, controller, scope, k, seed = cell
    return (config, controller, scope, int(k), int(seed))


def run_cell(cell, sim_binary: str, scratch: Path) -> dict:
    config, controller, scope, k, seed = cell
    slug = f"{config}_{controller}_{scope}_k{k}_s{seed}"
    action_log = scratch / f"{slug}.jsonl"
    cmd = [
        sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
        "--config", config, "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", scope,
        "--max-steps", "40000",
        "--action-log", str(action_log),
    ]
    if controller == "v2":
        cmd.append("--lane-assignment")
    env = dict(os.environ, THAW_SIM_BINARY=sim_binary)
    proc = subprocess.run(
        cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=3600,
    )
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    cfg = load_config(config)
    horizon = int(cfg["max_ticks"])
    row = {
        "config": config, "controller": controller, "scope": scope,
        "k": int(k), "seed": int(seed), "returncode": proc.returncode,
    }
    if result is None:
        row["error"] = (proc.stderr or proc.stdout)[-800:]
        return row
    surv = result.get("survival_ticks")
    row["outcome"] = result.get("outcome")
    row["survival_ticks"] = surv
    row["survival_fraction"] = (surv / horizon) if surv is not None else None
    row["realized_gap"] = (result.get("gate") or {}).get("realized_mean_gap")
    row["steps"] = result.get("steps")
    nodes = node_table(cfg)
    gathers_by_node: Counter = Counter()
    gather_ticks_by_node: dict[int, list[int]] = defaultdict(list)
    lanes_by_agent: dict[int, Counter] = defaultdict(Counter)
    dispatch_by_agent: Counter = Counter()
    if action_log.exists():
        with action_log.open() as handle:
            for raw in handle:
                rec = json.loads(raw)
                name = rec.get("action") or rec.get("action_name")
                aid = rec.get("agent_id")
                if name in PRODUCTIVE and isinstance(aid, int):
                    dispatch_by_agent[aid] += 1
                if name != "gather":
                    continue
                params = rec.get("params") or {}
                nid = params.get("resource_node")
                if not isinstance(nid, int):
                    continue
                gathers_by_node[nid] += 1
                gather_ticks_by_node[nid].append(rec.get("tick"))
                info = nodes.get(nid)
                if info and isinstance(aid, int):
                    lanes_by_agent[aid][RAW_TO_LANE[info["type"]]] += 1
        action_log.unlink()
    row["gathers_by_node"] = {
        f"z{nodes[n]['zone']}:{nodes[n]['type']}": c
        for n, c in sorted(gathers_by_node.items()) if n in nodes
    }
    row["gather_ticks_by_node"] = {
        f"z{nodes[n]['zone']}:{nodes[n]['type']}": ticks
        for n, ticks in sorted(gather_ticks_by_node.items()) if n in nodes
    }
    row["lanes_by_agent"] = {
        str(a): dict(c) for a, c in sorted(lanes_by_agent.items())
    }
    row["dispatch_by_agent"] = {
        str(a): c for a, c in sorted(dispatch_by_agent.items())
    }
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cells", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sim-binary", default=str(ROOT / "target/release/thaw-sim"))
    parser.add_argument("--scratch", required=True)
    args = parser.parse_args()
    cells = json.loads(Path(args.cells).read_text())
    out = Path(args.out)
    scratch = Path(args.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add((r["config"], r["controller"], r["scope"], r["k"], r["seed"]))
    todo = [c for c in cells if key_of(c) not in done]
    print(f"{len(cells)} cells, {len(todo)} to run", flush=True)
    sim_binary = str(Path(args.sim_binary).resolve())
    with ThreadPoolExecutor(max_workers=args.workers) as pool, out.open("a") as fh:
        futures = {pool.submit(run_cell, c, sim_binary, scratch): c for c in todo}
        for fut in as_completed(futures):
            row = fut.result()
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(
                row["config"], row["controller"], row["scope"], row["k"],
                row["seed"], row.get("survival_fraction"), row.get("error", "")[:200],
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
