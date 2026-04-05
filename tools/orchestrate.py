#!/usr/bin/env python3
"""Resumable experiment orchestrator. Reads campaign manifests, tracks runs in SQLite,
executes agent scripts as subprocesses, and preserves per-run artifacts."""

import argparse
import csv
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import toml
except ImportError:
    sys.exit("toml package required: pip install toml")

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from experiment_paths import DEFAULT_DB_PATH

DB_PATH = str(DEFAULT_DB_PATH)

SCHEMA = """
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    priority INTEGER DEFAULT 10,
    git_commit TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    status TEXT DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
    agent TEXT NOT NULL,
    config TEXT NOT NULL,
    seed INTEGER NOT NULL,
    extra_args TEXT DEFAULT '[]',
    model TEXT,
    tick_rate INTEGER DEFAULT 60,
    status TEXT DEFAULT 'pending',
    attempt INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 3,
    worker_id TEXT,
    timeout INTEGER DEFAULT 720,
    started_at TEXT,
    finished_at TEXT,
    wall_seconds REAL,
    git_commit TEXT,
    result_json TEXT,
    outcome TEXT,
    error_message TEXT,
    metrics_path TEXT,
    stdout_path TEXT,
    stderr_path TEXT,
    UNIQUE(campaign_id, agent, config, seed, extra_args, model)
);

CREATE INDEX IF NOT EXISTS idx_runs_status ON runs(status);
CREATE INDEX IF NOT EXISTS idx_runs_campaign ON runs(campaign_id, status);

CREATE TABLE IF NOT EXISTS run_metrics (
    run_id INTEGER PRIMARY KEY REFERENCES runs(run_id),
    survival_ticks INTEGER,
    mean_throughput REAL,
    peak_throughput REAL,
    throughput_stability REAL,
    total_reward REAL,
    total_energy_spent REAL,
    total_messages_sent INTEGER,
    energy_efficiency REAL,
    communication_efficiency REAL,
    action_staleness_mean REAL,
    decision_latency_p50 REAL,
    decision_latency_p95 REAL,
    adaptation_events TEXT,
    corruption_events TEXT
);
"""


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def init_db(db_path=DB_PATH):
    """Create database and tables if they don't exist."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def get_connection(db_path=DB_PATH):
    """Return a new connection suitable for use in a single thread."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.row_factory = sqlite3.Row
    return conn


def reset_stale_running(conn, max_age_hours=6):
    """Reset rows that have been stuck in 'running' state for a long time."""
    cur = conn.execute(
        "UPDATE runs SET status = 'pending', worker_id = NULL "
        "WHERE status = 'running' AND (started_at IS NULL OR started_at < datetime('now', ?))",
        (f"-{max_age_hours} hours",),
    )
    if cur.rowcount > 0:
        print(f"Reset {cur.rowcount} stale running rows to pending")
    conn.commit()


# ---------------------------------------------------------------------------
# Campaign parsing
# ---------------------------------------------------------------------------

def parse_campaign(path):
    """Parse a campaign TOML manifest. Returns (campaign_dict, list_of_run_dicts)."""
    with open(path, "r") as f:
        data = toml.load(f)

    campaign = data.get("campaign", {})
    if "id" not in campaign:
        raise ValueError(f"Campaign manifest missing [campaign].id: {path}")
    if "name" not in campaign:
        campaign["name"] = campaign["id"]

    defaults = data.get("defaults", {})
    default_agent = defaults.get("agent", "heuristic")
    default_config = defaults.get("config", "or_standard")
    default_tick_rate = defaults.get("tick_rate", 60)
    default_seeds = defaults.get("seeds", [42])
    default_timeout = defaults.get("timeout", 720)
    default_model = defaults.get("model")
    default_extra_args = defaults.get("extra_args", [])
    default_max_attempts = defaults.get("max_attempts", 3)

    run_templates = data.get("runs", [])
    if not run_templates:
        # Single run from defaults
        run_templates = [{}]

    expanded = []
    for tmpl in run_templates:
        agent = tmpl.get("agent", default_agent)
        config = tmpl.get("config", default_config)
        tick_rate = tmpl.get("tick_rate", default_tick_rate)
        seeds = tmpl.get("seeds", default_seeds)
        timeout = tmpl.get("timeout", default_timeout)
        model = tmpl.get("model", default_model)
        extra_args = tmpl.get("extra_args", default_extra_args)
        max_attempts = tmpl.get("max_attempts", default_max_attempts)

        for seed in seeds:
            expanded.append({
                "campaign_id": campaign["id"],
                "agent": agent,
                "config": config,
                "seed": seed,
                "tick_rate": tick_rate,
                "timeout": timeout,
                "model": model,
                "extra_args": extra_args,
                "max_attempts": max_attempts,
            })

    return campaign, expanded


def _get_git_commit():
    """Return short git commit hash or None."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, cwd=PROJECT_ROOT, timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


def ingest_campaign(conn, campaign, runs):
    """Insert campaign and runs into the database. Idempotent via INSERT OR IGNORE."""
    git_commit = _get_git_commit()

    conn.execute(
        "INSERT OR IGNORE INTO campaigns (campaign_id, name, description, priority, git_commit) "
        "VALUES (?, ?, ?, ?, ?)",
        (campaign["id"], campaign.get("name", ""), campaign.get("description"),
         campaign.get("priority", 10), git_commit),
    )

    for r in runs:
        extra_args_json = json.dumps(r["extra_args"])
        # Use empty string instead of NULL for model -- SQLite treats NULL != NULL
        # in UNIQUE constraints, so NULL model would bypass duplicate detection.
        model = r["model"] or ""
        conn.execute(
            "INSERT OR IGNORE INTO runs "
            "(campaign_id, agent, config, seed, extra_args, model, tick_rate, timeout, max_attempts, git_commit) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (r["campaign_id"], r["agent"], r["config"], r["seed"],
             extra_args_json, model, r["tick_rate"], r["timeout"],
             r["max_attempts"], git_commit),
        )

    conn.commit()


# ---------------------------------------------------------------------------
# Run directory naming
# ---------------------------------------------------------------------------

def _extra_args_suffix(extra_args):
    """Convert extra_args list into a compact directory suffix.
    --no-comms -> _nocomms
    --throttle-hz 2 -> _throttle2hz
    --context-limit 32768 -> _ctx32768
    """
    if not extra_args:
        return ""

    parts = []
    i = 0
    while i < len(extra_args):
        arg = extra_args[i]
        if arg.startswith("--"):
            name = arg[2:].replace("-", "")
            # Check if next arg is a value (not another flag)
            if i + 1 < len(extra_args) and not extra_args[i + 1].startswith("-"):
                val = extra_args[i + 1]
                # Shorten known patterns
                if "context" in name:
                    parts.append(f"ctx{val}")
                elif "throttle" in name:
                    parts.append(f"throttle{val}hz")
                else:
                    parts.append(f"{name}{val}")
                i += 2
                continue
            else:
                parts.append(name)
        i += 1

    if not parts:
        return ""
    return "_" + "_".join(parts)


def run_dir(campaign_id, agent, model, config, seed, extra_args):
    """Build the per-run results directory path."""
    name_parts = [agent]
    if model:
        # Sanitize model name for filesystem
        safe_model = re.sub(r"[^a-zA-Z0-9._-]", "_", model)
        name_parts.append(safe_model)
    name_parts.append(config)
    name_parts.append(f"seed{seed}")

    suffix = _extra_args_suffix(extra_args)
    dirname = "_".join(name_parts) + suffix

    return os.path.join(PROJECT_ROOT, "results", campaign_id, dirname)


# ---------------------------------------------------------------------------
# Run execution
# ---------------------------------------------------------------------------

def build_run_command(row, run_output_dir):
    """Build the subprocess command for a single run."""
    agent = row["agent"]
    config = row["config"]
    seed = row["seed"]
    tick_rate = row["tick_rate"]
    extra_args = json.loads(row["extra_args"])
    model = row["model"]

    script = os.path.join(PROJECT_ROOT, "tools", "baselines", f"{agent}_agent.py")
    cmd = [
        sys.executable, script,
        "--config", config,
        "--tick-rate", str(tick_rate),
        "--seed", str(seed),
    ]

    if agent == "llm":
        if model:
            cmd.extend(["--model", model])
        if "--step-log" not in extra_args:
            cmd.extend(["--step-log", os.path.join(run_output_dir, "trace.jsonl")])

    if extra_args:
        cmd.extend(extra_args)

    return script, cmd

def execute_run(row):
    """Execute a single run. Returns (run_id, result_dict, stdout, stderr, wall_seconds)."""
    run_id = row["run_id"]
    agent = row["agent"]
    config = row["config"]
    seed = row["seed"]
    tick_rate = row["tick_rate"]
    timeout = row["timeout"]
    extra_args = json.loads(row["extra_args"])
    model = row["model"]

    rdir_for_metrics = run_dir(
        row["campaign_id"], agent, model, config, seed, extra_args,
    )
    os.makedirs(rdir_for_metrics, exist_ok=True)

    script, cmd = build_run_command(row, rdir_for_metrics)
    if not os.path.isfile(script):
        return (run_id, None, "", f"Agent script not found: {script}", 0.0, "error")

    # Set THAW_METRICS_DIR so the sim writes metrics into the per-run
    # directory instead of the project root, avoiding races between
    # parallel workers.
    env = dict(os.environ, PYTHONUNBUFFERED="1", THAW_METRICS_DIR=rdir_for_metrics)

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
            cwd=PROJECT_ROOT,
        )
        wall = time.monotonic() - t0
        stdout = proc.stdout or ""
        stderr = proc.stderr or ""
    except subprocess.TimeoutExpired:
        wall = time.monotonic() - t0
        return (run_id, None, "", "Process timed out", wall, "timeout")

    # Parse RESULT_JSON from stdout
    result = None
    for line in stdout.splitlines():
        if line.startswith("RESULT_JSON:"):
            json_str = line[len("RESULT_JSON:"):].strip()
            try:
                result = json.loads(json_str)
            except json.JSONDecodeError:
                pass
            break

    if result is None:
        outcome = "error"
    else:
        outcome = result.get("outcome", "unknown")

    return (run_id, result, stdout, stderr, wall, outcome)


def save_run_artifacts(conn, run_id, row, result, stdout, stderr, wall, outcome):
    """Save logs, move metrics, update database."""
    campaign_id = row["campaign_id"]
    agent = row["agent"]
    config = row["config"]
    seed = row["seed"]
    model = row["model"]
    extra_args = json.loads(row["extra_args"])

    rdir = run_dir(campaign_id, agent, model, config, seed, extra_args)
    os.makedirs(rdir, exist_ok=True)

    # Write stdout/stderr logs
    stdout_path = os.path.join(rdir, "stdout.log")
    stderr_path = os.path.join(rdir, "stderr.log")
    with open(stdout_path, "w") as f:
        f.write(stdout)
    with open(stderr_path, "w") as f:
        f.write(stderr)
    if result is not None:
        result_path = os.path.join(rdir, "result.json")
        with open(result_path, "w") as f:
            json.dump(result, f, indent=2, sort_keys=True)
            f.write("\n")

    # Move thaw-metrics.bin if it exists in the run directory or project root.
    # Check the run-specific directory first (written by the sim when
    # THAW_METRICS_DIR is set), then fall back to the project root for
    # backwards compatibility. The project-root fallback is racy with
    # parallel workers, but the per-run path is safe.
    metrics_path = None
    metrics_candidates = [
        os.path.join(rdir, "thaw-metrics.bin"),
        os.path.join(PROJECT_ROOT, "thaw-metrics.bin"),
    ]
    for metrics_src in metrics_candidates:
        if os.path.isfile(metrics_src):
            metrics_dst = os.path.join(rdir, "thaw-metrics.bin")
            if metrics_src != metrics_dst:
                shutil.move(metrics_src, metrics_dst)
            metrics_path = os.path.relpath(metrics_dst, PROJECT_ROOT)
            break

    result_json = json.dumps(result) if result else None
    error_msg = None
    process_timed_out = result is None and outcome == "timeout"
    if outcome == "error":
        error_msg = (stderr or "")[-500:]
    elif process_timed_out:
        error_msg = "Process timed out"

    final_status = "failed" if outcome == "error" or process_timed_out else "completed"

    conn.execute(
        "UPDATE runs SET status = ?, outcome = ?, result_json = ?, "
        "wall_seconds = ?, finished_at = datetime('now'), "
        "metrics_path = ?, stdout_path = ?, stderr_path = ?, error_message = ? "
        "WHERE run_id = ?",
        (
            final_status, outcome, result_json, wall,
            metrics_path, os.path.relpath(stdout_path, PROJECT_ROOT),
            os.path.relpath(stderr_path, PROJECT_ROOT),
            error_msg, run_id,
        ),
    )

    # Insert run_metrics if we have a result
    if result:
        conn.execute(
            "INSERT OR REPLACE INTO run_metrics "
            "(run_id, survival_ticks, mean_throughput, peak_throughput, "
            "throughput_stability, total_reward, total_energy_spent, "
            "total_messages_sent, energy_efficiency, communication_efficiency, "
            "action_staleness_mean, decision_latency_p50, decision_latency_p95, "
            "adaptation_events, corruption_events) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                run_id,
                result.get("survival_ticks"),
                result.get("mean_throughput"),
                result.get("peak_throughput"),
                result.get("throughput_stability"),
                result.get("total_reward"),
                result.get("total_energy_spent"),
                result.get("total_messages_sent"),
                result.get("energy_efficiency"),
                result.get("communication_efficiency"),
                result.get("action_staleness_mean"),
                result.get("decision_latency_p50"),
                result.get("decision_latency_p95"),
                json.dumps(result.get("adaptation_events")) if result.get("adaptation_events") else None,
                json.dumps(result.get("corruption_events")) if result.get("corruption_events") else None,
            ),
        )

    conn.commit()


# ---------------------------------------------------------------------------
# Claim and run logic
# ---------------------------------------------------------------------------

def claim_next_run(conn, worker_id, campaign_filter=None):
    """Atomically claim the next pending run. Returns a Row or None.

    Uses BEGIN IMMEDIATE to take a write lock before reading, preventing
    two workers from claiming the same run (TOCTOU race).
    """
    where = "r.status = 'pending' AND r.attempt < r.max_attempts"
    params = []
    if campaign_filter:
        placeholders = ",".join("?" for _ in campaign_filter)
        where += f" AND r.campaign_id IN ({placeholders})"
        params.extend(campaign_filter)

    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute(
            f"SELECT r.*, c.priority FROM runs r "
            f"JOIN campaigns c ON r.campaign_id = c.campaign_id "
            f"WHERE {where} "
            f"ORDER BY c.priority ASC, r.model, r.run_id "
            f"LIMIT 1",
            params,
        ).fetchone()

        if row is None:
            conn.rollback()
            return None

        conn.execute(
            "UPDATE runs SET status = 'running', worker_id = ?, "
            "attempt = attempt + 1, started_at = datetime('now') "
            "WHERE run_id = ? AND status = 'pending'",
            (worker_id, row["run_id"]),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise

    # Re-fetch to get updated values
    return conn.execute(
        "SELECT * FROM runs WHERE run_id = ?", (row["run_id"],)
    ).fetchone()


# Lock for serial campaigns: keyed by campaign_id
_serial_locks = {}
_serial_locks_guard = threading.Lock()


def get_serial_lock(campaign_id):
    with _serial_locks_guard:
        if campaign_id not in _serial_locks:
            _serial_locks[campaign_id] = threading.Lock()
        return _serial_locks[campaign_id]


def run_worker(db_path, campaign_ids, worker_id, parallel_safe_cache):
    """Worker loop: claim and execute runs until none remain."""
    conn = get_connection(db_path)
    completed = 0

    while True:
        row = claim_next_run(conn, worker_id, campaign_ids)
        if row is None:
            break

        campaign_id = row["campaign_id"]
        agent = row["agent"]
        config = row["config"]
        seed = row["seed"]
        model = row["model"]
        run_id = row["run_id"]

        # Count total and completed for this campaign
        total = conn.execute(
            "SELECT COUNT(*) FROM runs WHERE campaign_id = ?", (campaign_id,)
        ).fetchone()[0]
        done = conn.execute(
            "SELECT COUNT(*) FROM runs WHERE campaign_id = ? AND status IN ('completed', 'failed')",
            (campaign_id,),
        ).fetchone()[0]

        model_label = f" model={model}" if model else ""
        print(
            f"[{campaign_id}] run {done + 1}/{total}: "
            f"{agent} {config} seed={seed}{model_label} ...",
            flush=True,
        )

        # Serialize if campaign is not parallel-safe
        is_safe = parallel_safe_cache.get(campaign_id, True)
        lock = get_serial_lock(campaign_id) if not is_safe else None

        if lock:
            lock.acquire()
        try:
            run_id, result, stdout, stderr, wall, outcome = execute_run(row)
            save_run_artifacts(conn, run_id, row, result, stdout, stderr, wall, outcome)
        finally:
            if lock:
                lock.release()

        print(
            f"[{campaign_id}] run {done + 1}/{total} completed: "
            f"{agent} {config} seed={seed} -> {outcome} ({wall:.0f}s)",
            flush=True,
        )
        completed += 1

    conn.close()
    return completed


# ---------------------------------------------------------------------------
# Status and reporting
# ---------------------------------------------------------------------------

def show_status(db_path):
    """Print a summary of all campaigns and run statuses."""
    conn = get_connection(db_path)

    campaigns = conn.execute(
        "SELECT c.campaign_id, c.name, c.priority, c.status, "
        "COUNT(r.run_id) AS total, "
        "SUM(CASE WHEN r.status = 'completed' THEN 1 ELSE 0 END) AS completed, "
        "SUM(CASE WHEN r.status = 'failed' THEN 1 ELSE 0 END) AS failed, "
        "SUM(CASE WHEN r.status = 'pending' THEN 1 ELSE 0 END) AS pending, "
        "SUM(CASE WHEN r.status = 'running' THEN 1 ELSE 0 END) AS running "
        "FROM campaigns c LEFT JOIN runs r ON c.campaign_id = r.campaign_id "
        "GROUP BY c.campaign_id ORDER BY c.priority"
    ).fetchall()

    if not campaigns:
        print("No campaigns found.")
        conn.close()
        return

    print(f"\n{'Campaign':<20} {'Name':<30} {'Pri':>3} {'Total':>5} {'Done':>5} {'Fail':>5} {'Pend':>5} {'Run':>4}")
    print("-" * 97)
    for c in campaigns:
        print(
            f"{c['campaign_id']:<20} {c['name']:<30} {c['priority']:>3} "
            f"{c['total']:>5} {c['completed']:>5} {c['failed']:>5} "
            f"{c['pending']:>5} {c['running']:>4}"
        )

    # Show recent failures
    failures = conn.execute(
        "SELECT run_id, campaign_id, agent, config, seed, model, error_message "
        "FROM runs WHERE status = 'failed' ORDER BY finished_at DESC LIMIT 5"
    ).fetchall()
    if failures:
        print("\nRecent failures:")
        for f in failures:
            model_label = f" model={f['model']}" if f["model"] else ""
            err = (f["error_message"] or "")[:80]
            print(f"  run {f['run_id']}: {f['agent']} {f['config']} seed={f['seed']}{model_label} -- {err}")

    conn.close()


def retry_failed(db_path):
    """Reset failed runs with remaining attempts back to pending."""
    conn = get_connection(db_path)
    cur = conn.execute(
        "UPDATE runs SET status = 'pending', worker_id = NULL, error_message = NULL "
        "WHERE status = 'failed' AND attempt < max_attempts"
    )
    print(f"Reset {cur.rowcount} failed runs to pending for retry")
    conn.commit()
    conn.close()


def export_csv(db_path, output_path):
    """Export all completed runs with metrics to CSV."""
    conn = get_connection(db_path)

    rows = conn.execute(
        "SELECT r.run_id, r.campaign_id, r.agent, r.config, r.seed, r.model, "
        "r.extra_args, r.status, r.outcome, r.wall_seconds, r.attempt, "
        "m.survival_ticks, m.mean_throughput, m.peak_throughput, "
        "m.throughput_stability, m.total_reward, m.total_energy_spent, "
        "m.total_messages_sent, m.energy_efficiency, m.communication_efficiency, "
        "m.action_staleness_mean, m.decision_latency_p50, m.decision_latency_p95 "
        "FROM runs r LEFT JOIN run_metrics m ON r.run_id = m.run_id "
        "ORDER BY r.campaign_id, r.agent, r.config, r.seed"
    ).fetchall()

    if not rows:
        print("No runs to export.")
        conn.close()
        return

    fieldnames = rows[0].keys()
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        for row in rows:
            writer.writerow(list(row))

    print(f"Exported {len(rows)} rows to {output_path}")
    conn.close()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Resumable experiment orchestrator for Thaw benchmarks",
    )
    parser.add_argument(
        "manifests", nargs="*",
        help="Campaign manifest TOML files to load and run",
    )
    parser.add_argument(
        "--parallel", type=int, default=1,
        help="Number of parallel workers (default: 1)",
    )
    parser.add_argument(
        "--status", action="store_true",
        help="Show progress summary and exit",
    )
    parser.add_argument(
        "--retry-failed", action="store_true",
        help="Reset failed runs for retry and exit",
    )
    parser.add_argument(
        "--export-csv",
        help="Export results to CSV and exit",
    )
    parser.add_argument(
        "--db", default=DB_PATH,
        help=f"SQLite database path (default: {os.path.relpath(DB_PATH, PROJECT_ROOT)})",
    )
    args = parser.parse_args()

    db_path = args.db

    # Ensure schema exists for all modes
    init_db(db_path).close()

    # Handle status/retry/export modes
    if args.status:
        show_status(db_path)
        return

    if args.retry_failed:
        retry_failed(db_path)
        return

    if args.export_csv:
        export_csv(db_path, args.export_csv)
        return

    # Normal run mode: require manifests
    if not args.manifests:
        parser.error("No campaign manifests provided. Use campaigns/*.toml or --status/--retry-failed/--export-csv.")

    conn = get_connection(db_path)

    # Parse and ingest campaigns
    campaign_ids = []
    parallel_safe_cache = {}
    for manifest_path in args.manifests:
        if not os.path.isfile(manifest_path):
            print(f"Warning: manifest not found, skipping: {manifest_path}")
            continue
        try:
            campaign, runs = parse_campaign(manifest_path)
            ingest_campaign(conn, campaign, runs)
            cid = campaign["id"]
            campaign_ids.append(cid)
            parallel_safe_cache[cid] = campaign.get("parallel_safe", True)
            print(f"Loaded campaign '{cid}': {len(runs)} runs")
        except Exception as e:
            print(f"Error loading {manifest_path}: {e}")
            continue

    if not campaign_ids:
        print("No valid campaigns loaded.")
        conn.close()
        return

    # Reset stale running rows
    reset_stale_running(conn)

    # Count pending runs
    placeholders = ",".join("?" for _ in campaign_ids)
    pending = conn.execute(
        f"SELECT COUNT(*) FROM runs WHERE campaign_id IN ({placeholders}) AND status = 'pending'",
        campaign_ids,
    ).fetchone()[0]

    if pending == 0:
        print("All runs already completed or failed. Use --retry-failed to retry failures.")
        conn.close()
        return

    print(f"\n{pending} pending runs across {len(campaign_ids)} campaigns")
    conn.close()

    # Execute runs
    n_workers = args.parallel
    if n_workers <= 1:
        # Single-threaded: simpler path
        worker_id = f"w-{uuid.uuid4().hex[:8]}"
        completed = run_worker(db_path, campaign_ids, worker_id, parallel_safe_cache)
        print(f"\nFinished: {completed} runs executed")
    else:
        print(f"Starting {n_workers} parallel workers\n")
        futures = []
        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            for i in range(n_workers):
                wid = f"w{i}-{uuid.uuid4().hex[:8]}"
                futures.append(pool.submit(
                    run_worker, db_path, campaign_ids, wid, parallel_safe_cache,
                ))
            total_completed = 0
            for fut in as_completed(futures):
                try:
                    total_completed += fut.result()
                except Exception as e:
                    print(f"Worker error: {e}")
        print(f"\nFinished: {total_completed} runs executed across {n_workers} workers")

    # Final status
    show_status(db_path)


if __name__ == "__main__":
    main()
