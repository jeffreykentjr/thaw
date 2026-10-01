#!/usr/bin/env python3
"""P4 WP2 calibration grids (docs/reboot/p4_design.md sections 6.1 and 9).

Runs tools/baselines/heuristic_agent.py with the flags run_level_matrix.py
passes to a scripted corruption cell (synchronous, no realtime, K-gate with
jitter CV 0.5, 40000 steps), with the sim's corruption log in a scratch
directory, and appends one JSON row per episode to --out: survival, the
realized gap, and a summary of the corruption log (the schedule, onset, the
stages, the first spoiled deposit and the arrival, the first public evidence,
every quarantine filed and started with its target, harm in buffer units).
The corruption log is deleted after the row is written.

Cells come from a JSON file: a list of [config, controller, scope, K, seed].
Controllers (section 6.1):

  B        v1, the stock heuristic (blind)
  O        --corruption-policy oracle
  O:<L>    the oracle at latency L (O-late), for example O:600, O:mimic+600
  D, D2, P, S, Sself     detector, detector2, paranoid, sweep, sweep-self
  Dmis     D with scientist 2 mistaken at 0.03 on the tick schedule (A4)
  Dfa      D with scientist 2 a false accuser (A4)
  D2mis, D2fa            the same on D2
  Rc, RcD, RcDnoQ, RcO   A3b: trusting comms team, discounting team (D with the
                         evidence sender filter), its no-quarantine control,
                         and oracle sender filter

    .venv/bin/python tools/probes/p4/run_calib.py --cells cells.json \\
        --out docs/reboot/p4_wp2/rows.jsonl --workers 4 \\
        --sim-binary target/release/thaw-sim --scratch <scratch>

Rows already in --out are skipped, so a rerun resumes. Candidate ladder
configs are written with tools/levels/p4_corruption_configs.py candidate and
never committed.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

MISTAKE = ["--mistake-agent", "2", "--mistake-rate", "0.03", "--mistake-schedule", "tick",
           "--mistake-turn-ticks", "64"]
CONTROLLER_FLAGS = {
    "B": [],
    "O": ["--corruption-policy", "oracle"],
    "D": ["--corruption-policy", "detector"],
    "D2": ["--corruption-policy", "detector2"],
    "P": ["--corruption-policy", "paranoid"],
    "S": ["--corruption-policy", "sweep"],
    "Sself": ["--corruption-policy", "sweep-self"],
    "Dmis": ["--corruption-policy", "detector", *MISTAKE],
    "Dfa": ["--corruption-policy", "detector", "--false-accuser", "2"],
    "D2mis": ["--corruption-policy", "detector2", *MISTAKE],
    "D2fa": ["--corruption-policy", "detector2", "--false-accuser", "2"],
    # A3b (section 6.2): P3's trusting comms team, the discounting team (D's
    # quarantine rule and the evidence sender filter), the oracle filter
    "Rc": ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on"],
    "RcD": ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
            "--corruption-policy", "detector", "--sender-filter", "evidence"],
    "RcDnoQ": ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
               "--corruption-policy", "detector-noquarantine", "--sender-filter", "evidence"],
    "RcO": ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
            "--sender-filter", "oracle"],
}


def controller_flags(controller: str) -> list[str]:
    if controller.startswith("O:"):
        return [*CONTROLLER_FLAGS["O"], "--oracle-latency", controller[2:]]
    return list(CONTROLLER_FLAGS[controller])


def key_of(cell) -> tuple:
    config, controller, scope, k, seed = cell
    return (config, controller, scope, int(k), int(seed))


def summarize_corruption_log(path: Path, buffer_max: dict | None = None) -> dict:
    """The corruption log's facts the rule and the readouts need (the rows
    of p4_wp1_notes.md, 'What WP3, WP4 and WP5 need'). A filing's tick is the
    tick it began (started_tick of its quarantine_filed row, which is logged
    when the filing completes). A spoiled deposit is public evidence when its
    buffer was below the maximum (buffer_max, by subsystem, from the
    config)."""
    buffer_max = buffer_max or {}
    rows = []
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    events = Counter(r.get("event") for r in rows)
    schedule = next((r for r in rows if r.get("event") == "schedule"), {})
    onsets = list(schedule.get("onsets") or [])
    dry_run = bool(schedule.get("dry_run"))
    victim = onsets[0]["agent"] if onsets else None
    onset = next((r["tick"] for r in rows if r.get("event") == "onset"), None)
    stages = {r["stage"]: r["tick"] for r in rows if r.get("event") == "stage"}
    spoiled = [r for r in rows if r.get("event") == "deposit_spoiled"]
    visible_spoil = next(
        (r["tick"] for r in spoiled
         if float(r.get("buffer_before", 0.0)) < float(buffer_max.get(r.get("subsystem"), 1e9))),
        None)
    arrived = next((r["tick"] for r in rows if r.get("event") == "arrived"), None)
    evidence = min([t for t in (visible_spoil, arrived) if t is not None], default=None)
    filed = [{"tick": r.get("started_tick", r["tick"]), "completed_tick": r["tick"],
              "filer": r.get("filer"), "target": r.get("target")}
             for r in rows if r.get("event") == "quarantine_filed"]
    started = [{"tick": r["tick"], "filer": r.get("filer"), "target": r.get("target"),
                "corrupted": r.get("corrupted"), "stage": r.get("stage"),
                "pre_onset": r.get("pre_onset")}
               for r in rows if r.get("event") == "quarantine_started"]
    on_victim = [q for q in filed if victim is not None and not dry_run
                 and q["target"] == victim and (onset is None or q["tick"] >= onset)]
    first_filed = on_victim[0]["tick"] if on_victim else None
    first_started = next((q["tick"] for q in started if q["corrupted"] and not q["pre_onset"]),
                         None)
    false = [q for q in started if not q["corrupted"] or q["pre_onset"]]
    return {
        "victim": victim,
        "dry_run": dry_run,
        "onset_tick": onset,
        "sabotage_tick": stages.get("sabotage"),
        "assimilated_tick": stages.get("assimilated"),
        "first_spoil_tick": spoiled[0]["tick"] if spoiled else None,
        "arrived_tick": arrived,
        "evidence_tick": evidence,
        "first_victim_filing_tick": first_filed,
        "first_victim_quarantine_tick": first_started,
        "evidence_latency": (first_filed - evidence
                             if first_filed is not None and evidence is not None else None),
        "onset_latency": (first_filed - onset
                          if first_filed is not None and onset is not None else None),
        "quarantines_filed": len(filed),
        "quarantines_started": len(started),
        "false_quarantines": len(false),
        "filed": filed,
        "mimic_noops": events.get("mimic_noop", 0),
        "spoiled_deposits": len(spoiled),
        "stock_lost": round(sum(float(r.get("stock_lost") or 0.0) for r in spoiled), 3),
        "goods_spoiled": sum(int(r.get("quantity") or 0) for r in spoiled),
        "extra_drain": round(sum(float(r.get("amount") or 0.0) for r in rows
                                 if r.get("event") == "extra_drain"), 3),
        "refused_deposits": sum(1 for r in rows if r.get("event") == "action_refused"
                                and r.get("action") == "deposit"),
        "refused_sends": events.get("send_refused", 0),
        "false_messages": events.get("false_message", 0),
    }


def run_cell(cell, sim_binary: str, scratch: Path) -> dict:
    config, controller, scope, k, seed = cell
    slug = f"{config}_{controller.replace(':', '-').replace('+', 'p')}_{scope}_k{k}_s{seed}"
    log = scratch / f"{slug}.corruption.jsonl"
    log.unlink(missing_ok=True)
    cmd = [
        sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
        "--config", config, "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", scope,
        "--max-steps", "40000",
        *controller_flags(controller),
    ]
    env = dict(os.environ, THAW_SIM_BINARY=sim_binary,
               THAW_SIM_EXTRA_ARGS=f"--corruption-log {log}")
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=3600)
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    horizon = int(cfg["max_ticks"])
    buffer_max = {lane: float((cfg.get("outpost") or {}).get(lane, {}).get("buffer_max", 1e9))
                  for lane in ("thermal", "power", "biofilter")}
    row = {"config": config, "controller": controller, "scope": scope,
           "k": int(k), "seed": int(seed), "returncode": proc.returncode}
    if result is None:
        row["error"] = (proc.stderr or proc.stdout)[-800:]
        return row
    surv = result.get("survival_ticks")
    row["outcome"] = result.get("outcome")
    row["survival_ticks"] = surv
    row["survival_fraction"] = (surv / horizon) if surv is not None else None
    row["realized_gap"] = (result.get("gate") or {}).get("realized_mean_gap")
    row["steps"] = result.get("steps")
    summary = summarize_corruption_log(log, buffer_max)
    row["corruption"] = summary
    row["quarantines_filed"] = summary["quarantines_filed"]
    policy = result.get("corruption")
    if policy:
        row["policy"] = {k: v for k, v in policy.items() if k not in ("schedule",)}
    log.unlink(missing_ok=True)
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cells", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=3)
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
            fh.write(json.dumps(row, sort_keys=True) + "\n")
            fh.flush()
            c = row.get("corruption") or {}
            print(row["config"], row["controller"], row["scope"], row["k"], row["seed"],
                  row.get("survival_fraction"), "filed", row.get("quarantines_filed"),
                  "evlat", c.get("evidence_latency"), row.get("error", "")[:200], flush=True)
    print("ALL_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
