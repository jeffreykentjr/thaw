#!/usr/bin/env python3
"""Record one level-matrix cell with its spectator stream and build its sidecar.

run_level_matrix.py does not record spectator streams. This script runs one
cell and seed exactly as the runner would (it calls the runner's own
execute_attempt, so the command line, environment and output files are the
runner's), with the sim publishing its spectator stream to a recorder, and
then builds the viewer's sidecar from the attempt's action log or trace and
metrics log (tools/viewer/build_sidecar.py).

Usage:
    python tools/viewer/record_cell.py --cell heuristic_mem_FOGR60_k16 --seed 1 \\
        --out-dir runs/rec --plan-only
    python tools/viewer/record_cell.py --cell heuristic_comms_FOGR60_k16 --seed 1 \\
        --out-dir runs/rec --family fog --scripted-k-grid 16
    python tools/viewer/record_cell.py --cell luna_FOGR60_paused_peragentmsg --seed 1 \\
        --out-dir runs/rec --family fog --llm-provider fake \\
        --llm-fake-policy heuristic-comms --architecture per-agent --messaging on \\
        --llm-wall-cap-seconds 7200

Options this script does not know are passed to run_level_matrix.py's own
argument parser, so a cell is named and configured the way the runner names
it. Without --family the families are searched in the runner's order for the
cell id. Only the fake and local LLM providers run here: a paid cell goes
through run_level_matrix.py with its spend cap and ledger.

Outputs, under <out-dir>/<cell>/ with the runner's slug <cell>_s<seed>_a1:
logs/, traces/ or actions/, metrics/ (the runner's files),
recordings/<slug>.thawrec and recordings/<slug>.sidecar.jsonl; the summary
row is appended to <out-dir>/summary.jsonl. A controller that writes neither
a trace nor an action log (the scripted cells outside the fog family) gets
its recording and no sidecar, with the reason on stderr and in the report.

The sim binds the spectator stream on a loopback port picked here (the
recorder must connect before the sim starts, so the port cannot be one the
sim chooses) and publishes a frame every --spectate-every ticks (default 1:
exact first-seen ticks, about 60 MB for an 18000-tick episode).
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import socket
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "tools" / "experiments"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import record_spectator  # noqa: E402

FREE_LLM_PROVIDERS = ("fake", "local")
ATTEMPT = 1


class _Captured(Exception):
    """Raised by the stand-in run_controller of a plan: carries the command."""

    def __init__(self, cmd):
        super().__init__("captured")
        self.cmd = cmd


def _rlm():
    import run_level_matrix

    return run_level_matrix


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog="Other options go to run_level_matrix.py's parser.",
    )
    parser.add_argument("--cell", required=True, help="condition id, e.g. heuristic_mem_FOGR60_k16")
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--spectate-every", type=int, default=1,
                        help="publish a spectator frame every N ticks (default 1)")
    parser.add_argument("--plan-only", action="store_true",
                        help="print the command and environment and exit")
    parser.add_argument("--no-sidecar", action="store_true",
                        help="record only; build the sidecar later with build_sidecar.py")
    parser.add_argument("--idle-timeout", type=float, default=600.0,
                        help="recorder: stop after this many seconds without a message")
    own, rest = parser.parse_known_args(argv)
    if own.spectate_every < 1:
        parser.error("--spectate-every must be at least 1")
    return own, rest


def runner_args(rest, out_dir: Path, family: str | None):
    rlm = _rlm()
    argv = list(rest) + ["--out-dir", str(out_dir)]
    if family is not None:
        argv += ["--family", family]
    return rlm.build_arg_parser().parse_args(argv)


def _cells(args):
    """The runner's cells for these arguments, as run() builds them."""
    rlm = _rlm()
    cells = rlm.enumerate_cells(
        batch_id=args.batch_id, family=args.family,
        k_grid=args.scripted_k_grid, rt_rates=args.llm_rt_rates,
        dp_k_grid=args.dp_k_grid, gate_scope=args.scripted_gate_scope,
        injected_latency_file=getattr(args, "llm_injected_latency_file", None),
        architectures=rlm.llm_architectures_of(args),
        assigned_ticks=rlm.llm_assigned_ticks_of(args),
        messaging=rlm.llm_messaging_of(args),
        scripted_seats=rlm.llm_scripted_seats_of(args),
        scripted_seat_mistake=rlm.llm_scripted_seat_mistake_of(args),
    )
    rlm.apply_local_labels(cells, args)
    return cells


def find_cell(cell_id: str, rest, out_dir: Path, batch_id: str):
    """(runner args, cell) for a condition id: in the family given in rest,
    else the first family of the runner that has it."""
    rlm = _rlm()
    given = "--family" in rest or any(a.startswith("--family=") for a in rest)
    families = [None] if given else list(rlm.ALL_FAMILIES)
    for family in families:
        args = runner_args(rest, out_dir, family)
        args.batch_id = batch_id
        for cell in _cells(args):
            if cell["condition_id"] == cell_id:
                for note in rlm.apply_local_provider_defaults(args):
                    print(note, file=sys.stderr)
                rlm.apply_local_models([cell], args)
                return args, cell
    where = "the given family" if given else "any family"
    raise SystemExit(f"record_cell: no cell {cell_id!r} in {where} with these options")


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def spectate_args(port: int, every: int, name: str) -> str:
    """THAW_SIM_EXTRA_ARGS for the recorded sim: any the caller set, then
    the spectator stream on the given port, named after the cell's config
    (the runners hand the sim a generated episode.toml, whose stem would
    otherwise be the header's config_name)."""
    extra = os.environ.get("THAW_SIM_EXTRA_ARGS", "").strip()
    ours = shlex.join([
        "--zmq-spectate", f"tcp://127.0.0.1:{port}",
        "--spectate-every", str(int(every)),
        "--spectate-name", str(name),
    ])
    return f"{extra} {ours}".strip()


def capture_command(args, cell, seed: int, condition_dir: Path, simulator=None):
    """The command execute_attempt would run for this cell and seed."""
    rlm = _rlm()
    original = rlm.run_controller

    def capture(cmd, *_a, **_k):
        raise _Captured(cmd)

    rlm.run_controller = capture
    try:
        rlm.execute_attempt(
            condition_dir=condition_dir, cell=cell, seed=seed, attempt=ATTEMPT,
            simulator=Path(simulator or "thaw-sim"), args=args,
        )
    except _Captured as captured:
        return captured.cmd
    finally:
        rlm.run_controller = original
    raise RuntimeError("execute_attempt did not reach run_controller")


def slug_of(cell, seed: int) -> str:
    return f"{cell['condition_id']}_s{seed}_a{ATTEMPT}"


def plan(own, args, cell) -> str:
    """The command and environment, with the paths it would write."""
    condition_dir = own.out_dir.resolve() / cell["condition_id"]
    with tempfile.TemporaryDirectory() as tmp:
        cmd = capture_command(args, cell, own.seed, Path(tmp) / cell["condition_id"])
        text = shlex.join(cmd).replace(str(Path(tmp).resolve() / cell["condition_id"]),
                                       str(condition_dir))
        text = text.replace(str(Path(tmp) / cell["condition_id"]), str(condition_dir))
    recording = condition_dir / "recordings" / f"{slug_of(cell, own.seed)}.thawrec"
    env = spectate_args("{port}", own.spectate_every, cell["config"])  # type: ignore[arg-type]
    return "\n".join([
        f"cell: {cell['condition_id']} seed {own.seed} config {cell['config']} "
        f"stratum {cell['stratum']} controller {cell['controller']} "
        f"arm {cell['cadence_arm']}",
        f"THAW_SIM_EXTRA_ARGS={shlex.quote(env)}",
        text,
        f"recording: {recording}",
        f"sidecar: {recording.with_name(recording.stem + '.sidecar.jsonl')}",
    ])


def record_cell(own, args, cell) -> dict:
    rlm = _rlm()
    if cell["stratum"] == "llm" and args.llm_provider not in FREE_LLM_PROVIDERS:
        raise SystemExit(
            f"record_cell: provider {args.llm_provider!r} is paid; record_cell "
            f"runs only {', '.join(FREE_LLM_PROVIDERS)}. Paid cells go through "
            "run_level_matrix.py with --max-spend-usd and the spend ledger."
        )
    out_dir = own.out_dir.resolve()
    condition_dir = out_dir / cell["condition_id"]
    slug = slug_of(cell, own.seed)
    recording = condition_dir / "recordings" / f"{slug}.thawrec"
    sidecar = recording.with_name(recording.stem + ".sidecar.jsonl")
    rlm.apply_sim_binary_flag(args)
    simulator = rlm.resolve_simulator()
    port = free_port()
    endpoint = f"tcp://127.0.0.1:{port}"
    stop = threading.Event()
    result: dict = {}

    def run_recorder():
        result["recorder"] = record_spectator.record(
            endpoint, recording, idle_timeout=own.idle_timeout, max_seconds=None,
            stop=stop,
        )

    previous = os.environ.get("THAW_SIM_EXTRA_ARGS")
    os.environ["THAW_SIM_EXTRA_ARGS"] = spectate_args(port, own.spectate_every, cell["config"])
    thread = threading.Thread(target=run_recorder, daemon=True)
    thread.start()
    try:
        row = rlm.execute_attempt(
            condition_dir=condition_dir, cell=cell, seed=own.seed, attempt=ATTEMPT,
            simulator=simulator, args=args,
        )
    finally:
        stop.set()
        thread.join(timeout=own.idle_timeout + 5)
        if previous is None:
            os.environ.pop("THAW_SIM_EXTRA_ARGS", None)
        else:
            os.environ["THAW_SIM_EXTRA_ARGS"] = previous
    with (out_dir / "summary.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
    rec = result.get("recorder")
    paths = rlm.output_paths(condition_dir, cell, own.seed, ATTEMPT)
    report = {
        "cell": cell["condition_id"], "seed": own.seed,
        "termination_class": row.get("termination_class"),
        "survival_fraction": row.get("survival_fraction"),
        "recording": str(recording),
        "frames": rec.frames if rec else 0,
        "identity": rec.identity if rec else None,
        "trace": str(paths["trace"]) if paths["trace"].is_file() else None,
        "action_log": str(paths["actions"]) if paths["actions"].is_file() else None,
        "metrics": str(paths["metrics"]) if paths["metrics"].is_file() else None,
        "sidecar": None,
    }
    if not own.no_sidecar and rec is not None and rec.frames:
        report.update(build_cell_sidecar(recording, sidecar, paths, cell))
    return report


def build_cell_sidecar(recording: Path, sidecar: Path, paths: dict, cell: dict) -> dict:
    """Build the sidecar from the attempt's trace or action log.

    A controller that writes neither (a scripted cell outside the fog
    family, such as the plain heuristic) has no controller rows. The
    recording is kept and plays without a sidecar; this says so on stderr
    and in the report instead of failing after the episode is recorded.
    """
    trace = paths["trace"] if paths["trace"].is_file() else None
    action_log = paths["actions"] if paths["actions"].is_file() else None
    if trace is None and action_log is None:
        reason = (
            f"controller {cell['controller']} wrote neither a trace nor an action log "
            f"for {cell['condition_id']}, so there are no controller rows to build one from"
        )
        print(f"record_cell: no sidecar: {reason}; the recording is kept at {recording}",
              file=sys.stderr)
        return {"sidecar": None, "sidecar_skipped": reason}
    import build_sidecar

    rows = build_sidecar.build_from_files(
        recording=recording,
        trace=trace,
        action_log=action_log,
        metrics=paths["metrics"] if paths["metrics"].is_file() else None,
        episode_config=cell["config"],
        controller=cell["controller"],
        clock=cell["cadence_arm"],
        messaging=cell.get("messaging"),
    )
    build_sidecar.write_sidecar(rows, sidecar)
    return {"sidecar": str(sidecar), "sidecar_rows": len(rows)}


def main(argv=None) -> int:
    own, rest = parse_args(argv)
    batch_id = f"record-cell-{own.out_dir.resolve().name}"
    args, cell = find_cell(own.cell, rest, own.out_dir.resolve(), batch_id)
    if own.plan_only:
        print(plan(own, args, cell))
        return 0
    report = record_cell(own, args, cell)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["frames"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
