"""Live fork and resume of a per-agent model team (experiment E1).

A source run (llm_agent.py --architecture per-agent) saves checkpoints at
chosen ticks: the sim's world snapshot together with the whole runner state,
which is every scientist's model context (the ContextManager messages and
rolling summary, the provider's stateless window, reasoning items,
compaction index and cache key, the pending tool outputs), the scheduler
(ready, thinking, waiting and sleeping scientists, the pending decisions with
their landing ticks), the FogTracker memory and inbox, the threat and
quarantine watches, the environment's command log and the bridge's
observation buffers. A branch run (--resume-checkpoint) starts a fresh sim
with the same config, seed and tick rate, restores both, checks the restored
world's canonical hash, and continues with the same controllers. A treated
branch first sends one typed message in a scientist's name, built by the same
planning code as the models' own send_message tool.

The runner state is pickled. Objects that belong to a process (the
environment, the bridge, the sim manager, the trace writer, the parsed
arguments, locks) are saved as named references and bound to the branch
process's own objects on load, so every other object in the graph is saved
whole and nothing is left behind by omission. An object the pickler cannot
save stops the checkpoint with the path to it. Checkpoint files are this
runner's own output: never load one from an untrusted source.

What is guaranteed, and what is not, is in docs/reboot/fork_resume.md.
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import io
import json
import os
import pickle
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CHECKPOINT_FORMAT = 1
TRIGGER_LEVIATHAN_SOLE_SIGHTING = "leviathan-sole-sighting"
TRIGGER_LEVIATHAN_PARTIAL_SIGHTING = "leviathan-partial-sighting"
FORK_TRIGGERS = (TRIGGER_LEVIATHAN_SOLE_SIGHTING, TRIGGER_LEVIATHAN_PARTIAL_SIGHTING)
RECEIPT_MODES = ("hidden", "shown")
INJECT_ALERT_SOURCES = ("trigger",)
MANIFEST_NAME = "manifest.json"
SIM_SNAPSHOT_NAME = "sim.snapshot"
RUNNER_STATE_NAME = "runner.pkl.gz"
BRIDGE_STATE_NAME = "bridge.pkl.gz"
# Exit code of a branch that refuses its injection before any model call
# (the sender cannot afford the message, or the message fails validation).
EXIT_INJECTION_REFUSED = 3

# The llm_agent options a branch may set differently from its source. Every
# other option is part of the instrument and must match, since the restored
# controllers read them at run time.
BRANCH_FREE_ARGS = frozenset({
    "step_log", "run_id", "wall_timeout", "max_steps",
    "seat_model_budget_usd", "seat_model_budget_pricing",
    "seat_model_budget_price_in_per_mtok", "seat_model_budget_price_out_per_mtok",
    "request_timeout", "request_retries", "aws_profile", "aws_region",
    "per_agent_serial", "final_snapshot", "fake_latency_ms",
    "mantle_reasoning_replay", "mantle_dump_input",
    "checkpoint_dir", "checkpoint_at_tick", "fork_trigger", "resume_checkpoint",
    "end_tick", "inject_message", "inject_alert", "inject_alert_to",
    "inject_alert_zone", "inject_receipt",
})
# Environment attributes that belong to the process, not the episode.
ENV_EXCLUDED = frozenset({"sim", "bridge", "task_spec", "secrets", "_restore"})


class CheckpointError(RuntimeError):
    """A checkpoint cannot be written, read or resumed as requested."""


class InjectionRefused(RuntimeError):
    """A branch's injected message fails validation before it is sent."""


# --------------------------------------------------------------------------- #
# Command-line options
# --------------------------------------------------------------------------- #
def add_fork_arguments(parser: argparse.ArgumentParser) -> None:
    group = parser.add_argument_group(
        "fork and resume (per-agent only; docs/reboot/fork_resume.md)")
    group.add_argument(
        "--checkpoint-dir", default=None,
        help="Write fork checkpoints here, one directory per fork point")
    group.add_argument(
        "--checkpoint-at-tick", type=int, action="append", default=None,
        metavar="T",
        help="Checkpoint at tick T (repeatable); the clock stops at T exactly")
    group.add_argument(
        "--fork-trigger", choices=FORK_TRIGGERS, default=None,
        help=("leviathan-sole-sighting: checkpoint on the first tick a "
              "leviathan is seen, when exactly one scientist sees it. Steps "
              "the clock one tick at a time, which leaves the episode "
              "unchanged. leviathan-partial-sighting: the same tick, when at "
              "least one teammate does not see it; those teammates are the "
              "alert's recipients"))
    group.add_argument(
        "--resume-checkpoint", default=None, metavar="DIR",
        help="Continue from a checkpoint directory in a fresh sim")
    group.add_argument(
        "--end-tick", type=int, default=None,
        help="Stop the episode at this tick (outcome end_tick_reached)")
    group.add_argument(
        "--inject-alert", choices=INJECT_ALERT_SOURCES, default=None,
        help=("trigger: at the fork tick, send a threat (FaunaAlert, "
              "fauna_type leviathan) from the sighting scientist of the "
              "checkpoint's trigger to each teammate, about the zone it saw "
              "the leviathan in"))
    group.add_argument(
        "--inject-alert-to", default=None, metavar="IDS",
        help="Recipients of --inject-alert: comma-separated ids or all "
             "(default: every teammate, one message each)")
    group.add_argument(
        "--inject-alert-zone", type=int, default=None, metavar="ZONE",
        help="Name this zone in --inject-alert instead of the leviathan's "
             "(the placebo arm)")
    group.add_argument(
        "--inject-message", action="append", default=None, metavar="JSON",
        help=('One message to send at the fork tick, as send_message arguments '
              'plus the sender: {"sender": 0, "to": 1, "kind": "threat", '
              '"zone": 0, "fauna_type": "leviathan"} (repeatable)'))
    group.add_argument(
        "--inject-receipt", choices=RECEIPT_MODES, default="hidden",
        help=("hidden (default): the sender's render omits the receipts of "
              "injected messages, so its model does not read that it sent "
              "them; its bandwidth still shows the charge"))


def fork_options_error(args) -> str | None:
    """Why the fork options are invalid, or None."""
    checkpointing = bool(getattr(args, "checkpoint_at_tick", None)
                         or getattr(args, "fork_trigger", None))
    resuming = getattr(args, "resume_checkpoint", None) is not None
    injecting = bool(getattr(args, "inject_alert", None)
                     or getattr(args, "inject_message", None))
    any_fork = checkpointing or resuming or injecting or (
        getattr(args, "end_tick", None) is not None)
    if not any_fork:
        return None
    if getattr(args, "architecture", None) != "per-agent":
        return "fork and resume options require --architecture per-agent"
    if checkpointing and not getattr(args, "checkpoint_dir", None):
        return "--checkpoint-at-tick and --fork-trigger need --checkpoint-dir"
    if resuming and checkpointing:
        return "a resumed branch does not take checkpoints of its own"
    if injecting and not resuming:
        return "--inject-alert and --inject-message need --resume-checkpoint"
    if (getattr(args, "inject_alert_to", None) is not None
            or getattr(args, "inject_alert_zone", None) is not None) and not getattr(
                args, "inject_alert", None):
        return "--inject-alert-to and --inject-alert-zone need --inject-alert"
    if injecting and str(getattr(args, "messaging", "off")) != "on":
        return "an injected message needs --messaging on (it is rendered in the inbox)"
    if getattr(args, "human_seat", None) is not None:
        return "fork and resume do not support a human seat"
    if getattr(args, "injected_latency_file", None) and resuming:
        # Supported: the per-seat samplers are saved. Kept explicit here so a
        # reader of the refusals sees that the injected clock was considered.
        pass
    provider = getattr(args, "provider", None)
    if provider not in ("mantle", "fake"):
        return ("fork and resume support the Responses providers (mantle, its "
                f"openai-compatible endpoint, and fake), not {provider!r}")
    for tick in getattr(args, "checkpoint_at_tick", None) or []:
        if tick < 1:
            return "--checkpoint-at-tick must be at least 1"
    end = getattr(args, "end_tick", None)
    if end is not None and end < 1:
        return "--end-tick must be at least 1"
    for raw in getattr(args, "inject_message", None) or []:
        try:
            parse_message_spec(raw)
        except ValueError as exc:
            return f"--inject-message: {exc}"
    return None


def parse_message_spec(raw) -> dict:
    """An --inject-message value: send_message arguments plus the sender."""
    spec = json.loads(raw) if isinstance(raw, str) else dict(raw)
    if not isinstance(spec, dict):
        raise ValueError("expected a JSON object")
    if type(spec.get("sender")) is not int or spec["sender"] < 0:
        raise ValueError("sender must be a nonnegative scientist id")
    if not isinstance(spec.get("kind"), str):
        raise ValueError("kind is required (threat, sighting, claim, rally or note)")
    spec.setdefault("to", "all")
    return spec


# --------------------------------------------------------------------------- #
# Pickling the runner state
# --------------------------------------------------------------------------- #
_LOCK_TYPES = (type(threading.Lock()), type(threading.RLock()))
# Modules whose objects never belong in a checkpoint except as a named
# reference: a live client or socket found anywhere else is an error.
_FOREIGN_MODULES = frozenset({"openai", "httpx", "botocore", "boto3", "requests",
                              "urllib3", "zmq", "concurrent", "socket", "subprocess"})


class _StatePickler(pickle.Pickler):
    def __init__(self, file, runtime: dict[int, str], dropped: set[int]):
        super().__init__(file, protocol=pickle.HIGHEST_PROTOCOL)
        self._runtime = runtime
        self._dropped = dropped

    def persistent_id(self, obj):
        name = self._runtime.get(id(obj))
        if name is not None:
            return ("runtime", name)
        if id(obj) in self._dropped:
            return ("dropped", type(obj).__name__)
        if isinstance(obj, _LOCK_TYPES):
            return ("lock", "rlock" if "RLock" in type(obj).__name__ else "lock")
        if isinstance(obj, threading.Condition):
            return ("condition", None)
        if isinstance(obj, threading.Event):
            return ("event", obj.is_set())
        if isinstance(obj, threading.Thread):
            raise CheckpointError(f"a thread is in the runner state: {obj!r}")
        module = type(obj).__module__.split(".")[0]
        if module in _FOREIGN_MODULES:
            raise CheckpointError(
                f"a {type(obj).__module__}.{type(obj).__name__} is in the runner "
                "state outside the named references")
        return None


class _StateUnpickler(pickle.Unpickler):
    def __init__(self, file, runtime: dict[str, Any]):
        super().__init__(file)
        self._runtime = runtime

    def persistent_load(self, pid):
        kind, value = pid
        if kind == "runtime":
            if value not in self._runtime:
                raise CheckpointError(f"the branch has no {value!r} to bind")
            return self._runtime[value]
        if kind == "dropped":
            return None
        if kind == "lock":
            return threading.RLock() if value == "rlock" else threading.Lock()
        if kind == "condition":
            return threading.Condition()
        if kind == "event":
            event = threading.Event()
            if value:
                event.set()
            return event
        raise CheckpointError(f"unknown reference {pid!r} in the runner state")


def _find_unpicklable(root, runtime_ids, limit=4000):
    """Best-effort path to the first object the pickler refuses, for the
    error message only."""
    seen = set()
    stack = [(root, "state")]
    while stack and len(seen) < limit:
        obj, path = stack.pop()
        if id(obj) in seen or id(obj) in runtime_ids:
            continue
        seen.add(id(obj))
        try:
            buf = io.BytesIO()
            _StatePickler(buf, {i: "x" for i in runtime_ids}, set()).dump(obj)
            continue
        except Exception:
            pass
        children = []
        if isinstance(obj, dict):
            children = [(v, f"{path}[{k!r}]") for k, v in obj.items()]
        elif isinstance(obj, (list, tuple, set, frozenset)):
            children = [(v, f"{path}[{i}]") for i, v in enumerate(obj)]
        elif hasattr(obj, "__dict__"):
            children = [(v, f"{path}.{k}") for k, v in vars(obj).items()]
        if not children:
            return f"{path} ({type(obj).__module__}.{type(obj).__qualname__})"
        stack.extend(children)
    return None


def dump_state(graph, runtime: dict[str, Any], dropped=()) -> bytes:
    """Pickle graph with the named runtime objects saved as references."""
    runtime_ids = {id(obj): name for name, obj in runtime.items() if obj is not None}
    buf = io.BytesIO()
    try:
        _StatePickler(buf, runtime_ids, {id(o) for o in dropped}).dump(graph)
    except CheckpointError:
        raise
    except Exception as exc:
        where = _find_unpicklable(graph, set(runtime_ids))
        raise CheckpointError(
            f"the runner state cannot be saved: {type(exc).__name__}: {exc}"
            + (f" (at {where})" if where else "")) from exc
    return gzip.compress(buf.getvalue(), compresslevel=6, mtime=0)


def load_state(data: bytes, runtime: dict[str, Any]):
    return _StateUnpickler(io.BytesIO(gzip.decompress(data)), runtime).load()


# --------------------------------------------------------------------------- #
# Capture and apply
# --------------------------------------------------------------------------- #
def _providers(loops):
    return [getattr(loop, "provider", None) for loop in loops]


def _is_fake_client(client) -> bool:
    try:
        from fake_responses_client import FakeResponsesClient
    except ImportError:  # pragma: no cover - ships with the runner
        return False
    return isinstance(client, FakeResponsesClient)


def runtime_objects(env, args, step_logger) -> dict[str, Any]:
    return {"env": env, "bridge": getattr(env, "bridge", None),
            "sim": getattr(env, "sim", None), "args": args,
            "step_logger": step_logger}


def capture_runner_state(*, env, args, step_logger, episode, loops, runner,
                         scheduler, fog_tracker) -> tuple[bytes, bytes]:
    """(runner state, bridge state), each a gzipped pickle."""
    if getattr(runner, "seat_pacer", None) is not None:
        raise CheckpointError("a human seat's run cannot be checkpointed")
    for loop in loops:
        provider = loop.provider
        if type(provider).__name__ != "MantleProvider":
            raise CheckpointError(
                f"scientist {loop.agent_id}'s provider {type(provider).__name__} "
                "cannot be checkpointed")
    bridge = env.bridge
    with bridge._unread_lock:
        listeners = list(bridge._observation_listeners)
    graph = {
        "format": CHECKPOINT_FORMAT,
        "episode": episode,
        "loops": list(loops),
        "scheduler": scheduler,
        "runner": {
            "threat_watch": runner.threat_watch,
            "quarantine_watch": runner.quarantine_watch,
            "_threat_reason": runner._threat_reason,
        },
        "fog_tracker": fog_tracker,
        "env_state": {k: v for k, v in vars(env).items() if k not in ENV_EXCLUDED},
        "bridge_listeners": listeners,
    }
    # A live model client is rebuilt by the branch (a cold client and a new
    # bearer, the same as a first call); the fake client is state and kept.
    dropped = [p._client_obj for p in _providers(loops)
               if p is not None and p._client_obj is not None
               and not _is_fake_client(p._client_obj)]
    runner_bytes = dump_state(graph, runtime_objects(env, args, step_logger), dropped)
    bridge_bytes = gzip.compress(pickle.dumps(bridge_export(bridge),
                                              protocol=pickle.HIGHEST_PROTOCOL),
                                 compresslevel=6, mtime=0)
    return runner_bytes, bridge_bytes


def bridge_export(bridge) -> dict:
    """The observation side of a ZmqBridge as plain data: the latest
    observation and the history per scientist, the unread queues, the latest
    global state and the rules text."""
    with bridge._obs_cond:
        buffers = copy.deepcopy(bridge._obs_buffers)
        history = {a: list(h) for a, h in bridge._obs_history.items()}
        maxlen = {a: h.maxlen for a, h in bridge._obs_history.items()}
        global_state = copy.deepcopy(bridge._global_state)
    with bridge._unread_lock:
        unread = {a: list(q) for a, q in bridge._unread.items()}
        overflow = dict(bridge._unread_overflow)
        since = dict(bridge._unread_overflow_since_drain)
    return {"obs_buffers": buffers, "obs_history": history,
            "obs_history_maxlen": maxlen, "unread": unread,
            "unread_overflow": overflow, "unread_overflow_since_drain": since,
            "global_state": global_state, "rules_cache": bridge._rules_cache}


def bridge_import(bridge, state: dict) -> None:
    """Replace a bridge's observation side with bridge_export's data. Its sim
    has just restored the matching world and publishes nothing until the
    next tick runs, so these stay the latest observations until then."""
    from collections import deque

    with bridge._obs_cond:
        bridge._obs_buffers.clear()
        bridge._obs_history.clear()
        for aid, obs in state["obs_buffers"].items():
            bridge._obs_buffers[int(aid)] = obs
        for aid, rows in state["obs_history"].items():
            maxlen = state["obs_history_maxlen"].get(aid) or 512
            bridge._obs_history[int(aid)] = deque(rows, maxlen=maxlen)
        bridge._global_state = state["global_state"]
        if state.get("rules_cache") is not None:
            bridge._rules_cache = state["rules_cache"]
        bridge._obs_cond.notify_all()
    with bridge._unread_lock:
        bridge._unread = {int(a): deque(q) for a, q in state["unread"].items()}
        bridge._unread_overflow = dict(state["unread_overflow"])
        bridge._unread_overflow_since_drain = dict(state["unread_overflow_since_drain"])


def restore_into(env, checkpoint: "Checkpoint") -> None:
    """Replace the world of a freshly set-up environment (its sim has run
    only the first tick) with the checkpoint's, and its bridge's observation
    side with the checkpoint's. The sim refuses a snapshot it cannot restore
    exactly; verify_restored_world then checks the canonical hash."""
    deadline = time.monotonic() + 10.0
    while True:
        reply = env.bridge.request_restore(checkpoint.sim_snapshot)
        error = str(reply.get("error", ""))
        if reply.get("status") == "ok" or time.monotonic() >= deadline or (
                "before the episode starts" not in error
                and "have not run yet" not in error):
            break
        time.sleep(0.01)
    if reply.get("status") != "ok":
        raise CheckpointError(f"restore refused: {reply.get('error', reply)}")
    bridge_import(env.bridge, checkpoint.bridge_state)


@dataclass
class RestoredRunner:
    episode: Any
    loops: list
    scheduler: Any
    runner_fields: dict
    fog_tracker: Any
    baseline: dict = field(default_factory=dict)
    reasoning_replay_change: dict | None = None


ACCOUNTING_FIELDS = ("token_totals", "model_cost_usd", "compaction_totals",
                     "output_cap_retries_total")


def apply_runner_state(data: bytes, *, env, args, step_logger) -> RestoredRunner:
    """Load a runner state into the branch process: bind the named
    references to its own objects, put the environment state and the bridge
    listeners back, and reset what is per process (wall clocks, the live
    client) and per branch (spend accounting)."""
    graph = load_state(data, runtime_objects(env, args, step_logger))
    if graph.get("format") != CHECKPOINT_FORMAT:
        raise CheckpointError(f"runner state format {graph.get('format')!r} is not "
                              f"{CHECKPOINT_FORMAT}")
    env.__dict__.update(graph["env_state"])
    bridge = env.bridge
    with bridge._unread_lock:
        bridge._observation_listeners[:] = list(graph["bridge_listeners"])
    now = time.monotonic()
    episode = graph["episode"]
    episode.wall_start = now
    # The branch's own budgets (BRANCH_FREE_ARGS), not the source's.
    episode.wall_budget = args.wall_timeout
    episode.seat_model_budget_usd = getattr(args, "seat_model_budget_usd", None)
    episode.seat_model_budget_basis = getattr(args, "seat_model_budget_pricing", None)
    loops = graph["loops"]
    baseline = {}
    for loop in loops:
        # Accounting restarts per branch; the clock state (latency carry,
        # charged ticks, dispatch ticks) and the step count continue.
        baseline[str(loop.agent_id)] = {
            "steps": loop.step,
            "token_totals": dict(loop.token_totals),
            "model_cost_usd": loop.model_cost_usd,
            "compaction_totals": dict(loop.compaction_totals),
            "output_cap_retries_total": loop.output_cap_retries_total,
        }
        loop.token_totals = {k: 0 for k in loop.token_totals}
        loop.model_cost_usd = 0.0
        loop.model_budget_exhausted = False
        loop.compaction_totals = {k: 0 for k in loop.compaction_totals}
        loop.output_cap_retries_total = 0
        for turn in _pending_turns(loop):
            turn.step_wall_start = now
        provider = loop.provider
        if provider is not None and provider._client_obj is None:
            provider._token_minted_at = None
    for landing in graph["scheduler"].pending.values():
        payload = getattr(landing.decision, "payload", None)
        if payload is not None and hasattr(payload, "step_wall_start"):
            payload.step_wall_start = now
    episode.seat_model_budget_exhausted = set()
    change = _apply_reasoning_replay(loops, args)
    return RestoredRunner(
        episode=episode, loops=loops, scheduler=graph["scheduler"],
        runner_fields=graph["runner"], fog_tracker=graph["fog_tracker"],
        baseline=baseline, reasoning_replay_change=change)


def _pending_turns(loop):
    turns = []
    undelivered = getattr(loop, "_undelivered", None)
    if undelivered:
        turns.append(undelivered["turn"])
    deferred = getattr(loop, "_deferred", None)
    if deferred:
        turns.append(deferred[1])
    return [t for t in turns if t is not None and hasattr(t, "step_wall_start")]


def restored_decisions(loops) -> list[dict]:
    """The model decisions made before the checkpoint whose trace rows are
    written after it (a decision still thinking, or a landed observe or
    clock call answered at the next wake). A branch lands them unchanged, so
    the readouts tell them from the branch's own decisions by response id."""
    out = []
    for loop in loops:
        undelivered = getattr(loop, "_undelivered", None)
        deferred = getattr(loop, "_deferred", None)
        for kind, turn, extra in (
            ("thinking", undelivered["turn"] if undelivered else None,
             {"decided_tick": undelivered.get("decided_tick"),
              "land_tick": undelivered.get("land_tick")} if undelivered else {}),
            ("deferred", deferred[1] if deferred else None,
             {"call": deferred[0]} if deferred else {}),
        ):
            message = getattr(turn, "assistant_msg", None)
            if message is None:
                continue
            out.append({"agent": loop.agent_id, "kind": kind,
                        "provider_response_id": message.provider_response_id,
                        **extra})
    return out


def _apply_reasoning_replay(loops, args):
    """The plan's fallback when a replayed reasoning item is refused: a
    branch may run with --mantle-reasoning-replay none on a by_id source.
    The saved windows then drop their reasoning items. Any other change is
    refused."""
    wanted = getattr(args, "mantle_reasoning_replay", None)
    change = None
    for loop in loops:
        provider = loop.provider
        current = getattr(provider, "reasoning_replay", None)
        if wanted is None or wanted == current or getattr(provider, "usage_free", False):
            continue
        if wanted != "none":
            raise CheckpointError(
                f"the source replays reasoning {current!r}; a branch may only "
                "switch to none")
        provider.reasoning_replay = "none"
        provider._history = [item for item in provider._history
                             if not (isinstance(item, dict)
                                     and item.get("type") == "reasoning")]
        change = {"from": current, "to": "none"}
    return change


def restored_tools_mismatch(fresh_loops, restored_loops) -> list[str]:
    """Scientists whose freshly built tool schema differs from the source's:
    a branch on a changed runner would continue with another instrument."""
    out = []
    fresh = {loop.agent_id: loop.tools for loop in fresh_loops}
    for loop in restored_loops:
        a = json.dumps(fresh.get(loop.agent_id), sort_keys=True)
        b = json.dumps(loop.tools, sort_keys=True)
        if a != b:
            out.append(str(loop.agent_id))
    return out


# --------------------------------------------------------------------------- #
# Checkpoint files
# --------------------------------------------------------------------------- #
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(snapshot: bytes) -> str:
    from tools.engine.witness import canonical_snapshot

    return sha256_bytes(canonical_snapshot(snapshot))


def sim_binary_identity() -> dict:
    """The sim binary this process starts (the SimManager's own lookup)."""
    from openreward import sim_manager

    try:
        path, source = sim_manager.select_thaw_sim_binary()
    except Exception as exc:  # the run itself would fail first
        return {"path": None, "sha256": None, "error": str(exc)}
    return {"path": str(path), "sha256": sha256_file(path), "source": source}


def json_args(args) -> dict:
    """The parsed options as JSON values (the manifest's instrument record)."""
    out = {}
    for key, value in sorted(vars(args).items()):
        try:
            json.dumps(value)
            out[key] = value
        except (TypeError, ValueError):
            out[key] = repr(value)
    return out


def args_mismatch(saved: dict, args) -> dict:
    """Instrument options that differ between the source and this branch."""
    current = json_args(args)
    out = {}
    for key in sorted(set(saved) | set(current)):
        if key in BRANCH_FREE_ARGS:
            continue
        if saved.get(key) != current.get(key):
            out[key] = {"source": saved.get(key), "branch": current.get(key)}
    return out


def write_checkpoint(root, *, tick, reasons, sim_snapshot: bytes,
                     runner_bytes: bytes, bridge_bytes: bytes,
                     manifest_extra: dict) -> Path:
    """Write one fork point atomically: DIR/fork_tNNNNNN/ with the sim
    snapshot, the runner and bridge states and manifest.json (written last,
    so a directory with a manifest is complete)."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    final = root / f"fork_t{int(tick):06d}"
    if final.exists():
        raise CheckpointError(f"{final} exists")
    tmp = root / f".{final.name}.tmp{os.getpid()}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    (tmp / SIM_SNAPSHOT_NAME).write_bytes(sim_snapshot)
    (tmp / RUNNER_STATE_NAME).write_bytes(runner_bytes)
    (tmp / BRIDGE_STATE_NAME).write_bytes(bridge_bytes)
    manifest = {
        "checkpoint_format": CHECKPOINT_FORMAT,
        "fork_id": final.name,
        "tick": int(tick),
        "reasons": list(reasons),
        "files": {
            SIM_SNAPSHOT_NAME: sha256_bytes(sim_snapshot),
            RUNNER_STATE_NAME: sha256_bytes(runner_bytes),
            BRIDGE_STATE_NAME: sha256_bytes(bridge_bytes),
        },
        "sim_snapshot_canonical_sha256": canonical_sha256(sim_snapshot),
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        **manifest_extra,
    }
    (tmp / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, final)
    return final


@dataclass
class Checkpoint:
    path: Path
    manifest: dict
    sim_snapshot: bytes
    runner_bytes: bytes
    bridge_state: dict


def read_checkpoint(path) -> Checkpoint:
    path = Path(path)
    manifest_path = path / MANIFEST_NAME
    if not manifest_path.is_file():
        raise CheckpointError(f"{path} has no {MANIFEST_NAME}: not a complete checkpoint")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("checkpoint_format") != CHECKPOINT_FORMAT:
        raise CheckpointError(
            f"checkpoint format {manifest.get('checkpoint_format')!r} is not "
            f"{CHECKPOINT_FORMAT}")
    blobs = {}
    for name, digest in manifest["files"].items():
        data = (path / name).read_bytes()
        if sha256_bytes(data) != digest:
            raise CheckpointError(f"{path / name} does not match its manifest hash")
        blobs[name] = data
    bridge_state = pickle.loads(gzip.decompress(blobs[BRIDGE_STATE_NAME]))
    return Checkpoint(path=path, manifest=manifest,
                      sim_snapshot=blobs[SIM_SNAPSHOT_NAME],
                      runner_bytes=blobs[RUNNER_STATE_NAME],
                      bridge_state=bridge_state)


def list_checkpoints(root) -> list[Path]:
    root = Path(root)
    if not root.is_dir():
        return []
    return sorted(p for p in root.iterdir()
                  if p.is_dir() and p.name.startswith("fork_t")
                  and (p / MANIFEST_NAME).is_file())


def check_resume_compatible(checkpoint: Checkpoint, args) -> None:
    """Refuse a branch whose options or sim binary differ from its source."""
    manifest = checkpoint.manifest
    diff = args_mismatch(manifest.get("args") or {}, args)
    if diff:
        raise CheckpointError(
            "the branch's instrument options differ from the source's: "
            + json.dumps(diff, sort_keys=True))
    saved_binary = (manifest.get("sim_binary") or {}).get("sha256")
    current = sim_binary_identity().get("sha256")
    if saved_binary and current and saved_binary != current:
        raise CheckpointError(
            f"the sim binary differs from the source's ({current[:12]} != "
            f"{saved_binary[:12]}); a snapshot is only valid for its own binary")


def verify_restored_world(env, checkpoint: Checkpoint) -> dict:
    """Snapshot the branch's sim right after the restore and compare it with
    the checkpoint: the same tick and the same canonical world hash, or the
    branch stops before any model call."""
    reply = env.bridge.request_snapshot()
    if reply.get("status") != "ok":
        raise CheckpointError(f"restored sim refused a snapshot: {reply.get('error')}")
    tick = int(reply["tick"])
    expected_tick = int(checkpoint.manifest["tick"])
    canonical = canonical_sha256(reply["snapshot"])
    expected = checkpoint.manifest["sim_snapshot_canonical_sha256"]
    if tick != expected_tick or canonical != expected:
        raise CheckpointError(
            f"the restored world (tick {tick}, {canonical[:12]}) is not the "
            f"checkpoint's (tick {expected_tick}, {expected[:12]})")
    return {
        "tick": tick,
        "canonical_sha256": canonical,
        "raw_bytes_equal": (sha256_bytes(reply["snapshot"])
                            == checkpoint.manifest["files"][SIM_SNAPSHOT_NAME]),
    }


def git_commit() -> str | None:
    root = Path(__file__).resolve().parents[2]
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                             capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None if out.returncode == 0 else None


# --------------------------------------------------------------------------- #
# The leviathan sole-sighting trigger
# --------------------------------------------------------------------------- #
def _is_leviathan_alert(message) -> int | None:
    """The zone a delivered FaunaAlert about a leviathan names, else None."""
    payload = (message or {}).get("payload")
    if not isinstance(payload, dict) or "FaunaAlert" not in payload:
        return None
    body = payload["FaunaAlert"] or {}
    if str(body.get("fauna_type") or "").lower() != "leviathan":
        return None
    zone = body.get("zone_id")
    return int(zone) if zone is not None else None


class SoleSightingTrigger:
    """The leviathan-sole-sighting fork trigger.

    It fires for a leviathan (one fauna_id, one stay) on the first tick at
    which any scientist's own observation shows it, when exactly one does.
    A leviathan first seen by two or more scientists at once never fires.
    As a guard, it also does not fire when a threat about a leviathan in
    that zone was delivered to anyone at or after the leviathan was first
    seen; on the first sighting tick no one could have reported it, so the
    guard only matters if the rule is ever relaxed. Each leviathan fires at
    most once. update() must see every tick's observations, in order."""

    def __init__(self, agent_count: int, *, partial: bool = False):
        # partial: fire when at least one scientist does not see the
        # leviathan on its first sighting tick, not only when exactly one
        # does. The lowest-numbered seer is the sender and the scientists who
        # do not see it are the recipients.
        self.agent_count = int(agent_count)
        self.partial = bool(partial)
        self.name = (TRIGGER_LEVIATHAN_PARTIAL_SIGHTING if self.partial
                     else TRIGGER_LEVIATHAN_SOLE_SIGHTING)
        self.first_seen: dict[int, int] = {}
        self.fired: set = set()
        self.alert_ticks: dict[int, list[int]] = {}
        self.last_tick = -1

    def update(self, tick: int, observations: dict) -> list[dict]:
        tick = int(tick)
        if tick <= self.last_tick:
            return []
        self.last_tick = tick
        for aid in range(self.agent_count):
            for message in (observations.get(aid) or {}).get("messages") or []:
                zone = _is_leviathan_alert(message)
                if zone is not None:
                    self.alert_ticks.setdefault(zone, []).append(tick)
        seers: dict[int, dict] = {}
        for aid in range(self.agent_count):
            obs = observations.get(aid) or {}
            for fauna in obs.get("visible_fauna") or []:
                if str(fauna.get("fauna_type") or "").lower() != "leviathan":
                    continue
                seers.setdefault(int(fauna.get("fauna_id")), {})[aid] = fauna
        events = []
        for fid in sorted(seers):
            now_seeing = seers[fid]
            first = fid not in self.first_seen
            if first:
                self.first_seen[fid] = tick
                print(f"  fork trigger: leviathan {fid} first seen at tick {tick} "
                      f"by scientists {sorted(now_seeing)}", flush=True)
            fires = (len(now_seeing) < self.agent_count if self.partial
                     else len(now_seeing) == 1)
            if not first or fid in self.fired or not fires:
                continue
            sighter = min(now_seeing)
            fauna = now_seeing[sighter]
            zone = fauna.get("current_zone")
            zone = int(zone) if zone is not None else None
            if any(t >= self.first_seen[fid] for t in self.alert_ticks.get(zone, ())):
                continue
            self.fired.add(fid)
            sender_obs = observations.get(sighter) or {}
            bandwidth = ((sender_obs.get("available_actions") or {})
                         .get("can_send_message") or {}).get("bandwidth_remaining")
            events.append({
                "trigger": self.name,
                "tick": tick, "fauna_id": fid, "zone": zone,
                "position": fauna.get("position"),
                "departs_in_ticks": fauna.get("departs_in_ticks"),
                "sighter": int(sighter),
                "seers": sorted(now_seeing),
                "teammates": [a for a in range(self.agent_count) if a not in now_seeing],
                "sighter_bandwidth_remaining": bandwidth,
            })
        return events


# --------------------------------------------------------------------------- #
# Injection
# --------------------------------------------------------------------------- #
def injection_specs(args, manifest: dict) -> list[dict]:
    """The messages a branch sends at its fork tick, as message specs."""
    specs = [parse_message_spec(raw) for raw in getattr(args, "inject_message", None) or []]
    if getattr(args, "inject_alert", None) == "trigger":
        events = [e for e in manifest.get("trigger_events") or []
                  if e.get("trigger") in FORK_TRIGGERS]
        if not events:
            raise InjectionRefused(
                "--inject-alert trigger needs a checkpoint written by the "
                "leviathan-sole-sighting trigger")
        event = events[0]
        zone = getattr(args, "inject_alert_zone", None)
        if zone is None:
            zone = event["zone"]
        to_spec = getattr(args, "inject_alert_to", None)
        if to_spec is None:
            targets = list(event["teammates"])
        elif str(to_spec).strip().lower() == "all":
            targets = ["all"]
        else:
            targets = [int(t) for t in str(to_spec).split(",") if t.strip()]
        for target in targets:
            specs.append({"sender": int(event["sighter"]), "to": target,
                          "kind": "threat", "zone": int(zone),
                          "fauna_type": "leviathan"})
    return specs


def plan_injection(specs, *, env, tick: int) -> list[dict]:
    """Validate the specs with the send_message tool's own planner, against
    each sender's observation at the fork tick, and return the wire actions
    in send order. Raises InjectionRefused on a failed check."""
    from openreward.server import SendMessageParams, plan_message

    remaining: dict[int, int] = {}
    planned = []
    for spec in specs:
        sender = int(spec["sender"])
        obs = env.bridge.get_latest_observation(sender) or {}
        if sender not in remaining:
            info = (obs.get("available_actions") or {}).get("can_send_message") or {}
            remaining[sender] = int(info.get("bandwidth_remaining", 0) or 0)
        fields = {k: v for k, v in spec.items() if k != "sender"}
        try:
            params = SendMessageParams(agent_id=sender, **fields)
            plan = plan_message(
                params, episode_info=env.episode_info or {},
                agent_count=env._agent_count, tick=int(tick),
                bandwidth_remaining=remaining[sender],
                fauna_kinds=getattr(env, "fauna", None) is not None,
                corruption_kinds=getattr(env, "corruption", None) is not None,
            )
        except (ValueError, TypeError) as exc:
            raise InjectionRefused(f"message {spec}: {exc}") from exc
        remaining[sender] -= plan.cost
        planned.append({"spec": spec, "sender": sender, "actions": plan.actions,
                        "kinds": plan.kinds, "cost": plan.cost,
                        "summary": plan.summary})
    return planned


def _wire_kind(action) -> str:
    payload = action["SendMessage"]["message"]["payload"]
    return next(iter(payload))


# --------------------------------------------------------------------------- #
# The runner hook
# --------------------------------------------------------------------------- #
class ForkController:
    """PerAgentRunner's fork hook (at_tick and max_advance).

    Source side: takes a checkpoint at the first loop iteration of each
    requested tick and of each trigger event, and clamps the clock so it
    stops on those ticks (one tick at a time while a trigger is armed).
    Branch side: sends the injected messages at the first loop iteration,
    before any check or decision, and stops the loop at --end-tick."""

    def __init__(self, *, args, env, step_logger, runner, fog_tracker_getter,
                 checkpoint_dir=None, checkpoint_ticks=(), trigger=None,
                 end_tick=None, injection=None, receipt_mode="hidden",
                 manifest_extra=None):
        self.args = args
        self.env = env
        self.step_logger = step_logger
        self.runner = runner
        self.fog_tracker_getter = fog_tracker_getter
        self.checkpoint_dir = checkpoint_dir
        self.pending_ticks = sorted(set(int(t) for t in checkpoint_ticks or ()))
        self.trigger = trigger
        self.end_tick = end_tick
        self.injection = injection or []
        self.receipt_mode = receipt_mode
        self.manifest_extra = manifest_extra or {}
        self.checkpoints: list[dict] = []
        self.trigger_events: list[dict] = []
        self.injected: list[dict] = []
        self.injection_tick = None
        self.checkpoint_seconds = 0.0
        self.checkpoint_errors: list[dict] = []
        self._last_tick = None

    # -- clock --

    def max_advance(self, now: int) -> int | None:
        limits = []
        if self.trigger is not None:
            limits.append(1)
        for tick in self.pending_ticks:
            if tick > now:
                limits.append(tick - now)
                break
        if self.end_tick is not None and self.end_tick > now:
            limits.append(self.end_tick - now)
        return max(1, min(limits)) if limits else None

    # -- loop top --

    def at_tick(self, now: int, scheduler, *, episode, loops) -> str | None:
        first_visit = now != self._last_tick
        self._last_tick = now
        if first_visit and self.injection and self.injection_tick is None:
            self._inject(now)
        if self.end_tick is not None and now >= self.end_tick:
            return "end_tick"
        if not first_visit:
            return None
        reasons = []
        events = []
        if self.trigger is not None:
            bridge = self.env.bridge
            observations = {aid: bridge.get_observation_at_tick(aid, now)
                            or bridge.get_latest_observation(aid) or {}
                            for aid in range(self.env._agent_count)}
            events = self.trigger.update(now, observations)
            if events:
                reasons.append(self.trigger.name)
                self.trigger_events.extend(events)
        while self.pending_ticks and self.pending_ticks[0] <= now:
            self.pending_ticks.pop(0)
            reasons.append("tick")
        if reasons and self.checkpoint_dir:
            try:
                self._checkpoint(now, reasons, events, scheduler, episode, loops)
            except Exception as exc:  # noqa: BLE001 - the episode goes on
                # A failed checkpoint loses a fork point, not the source
                # episode, which stays an ordinary episode of its condition.
                message = f"{type(exc).__name__}: {exc}"
                self.checkpoint_errors.append({"tick": now, "reasons": reasons,
                                               "error": message})
                print(f"  WARNING: fork checkpoint at tick {now} failed: {message}",
                      flush=True)
        return None

    def _checkpoint(self, now, reasons, events, scheduler, episode, loops):
        started = time.monotonic()
        bridge = self.env.bridge
        reply = None
        deadline = time.monotonic() + 10.0
        while True:
            reply = bridge.request_snapshot()
            if reply.get("status") == "ok" or time.monotonic() >= deadline:
                break
            if "have not run yet" not in str(reply.get("error", "")):
                break
            time.sleep(0.01)
        if reply.get("status") != "ok":
            raise CheckpointError(f"sim snapshot refused: {reply.get('error', reply)}")
        if int(reply["tick"]) != int(now):
            raise CheckpointError(f"sim snapshot is at tick {reply['tick']}, not {now}")
        runner_bytes, bridge_bytes = capture_runner_state(
            env=self.env, args=self.args, step_logger=self.step_logger,
            episode=episode, loops=loops, runner=self.runner,
            scheduler=scheduler, fog_tracker=self.fog_tracker_getter())
        manifest = {
            **self.manifest_extra,
            "args": json_args(self.args),
            "sim_binary": sim_binary_identity(),
            "sim_snapshot_format_version": reply.get("format_version"),
            "trigger_events": events,
            "source_trace_lines": int(getattr(self.step_logger, "lines_written", 0)),
            "scheduler": {
                "ready": {str(k): v for k, v in scheduler.ready.items()},
                "pending": {str(k): {"decided_tick": l.decided_tick,
                                     "land_tick": l.land_tick}
                            for k, l in scheduler.pending.items()},
                "waiting": sorted(int(k) for k in scheduler.waiting),
                "sleeping": sorted(int(k) for k in scheduler.sleeping),
            },
            "steps": {str(loop.agent_id): loop.step for loop in loops},
            "restored_decisions": restored_decisions(loops),
            "git_commit": git_commit(),
        }
        path = write_checkpoint(
            self.checkpoint_dir, tick=now, reasons=reasons,
            sim_snapshot=reply["snapshot"], runner_bytes=runner_bytes,
            bridge_bytes=bridge_bytes, manifest_extra=manifest)
        elapsed = time.monotonic() - started
        self.checkpoint_seconds += elapsed
        self.checkpoints.append({"tick": now, "path": str(path), "reasons": reasons,
                                 "seconds": round(elapsed, 3)})
        print(f"  fork checkpoint at tick {now} ({', '.join(reasons)}): {path}",
              flush=True)

    def _inject(self, now):
        """Send every injected message in its sender's name. The sim takes
        them before the next tick runs, as it takes a landing's commands, so
        they are delivered on tick now + 1 (plus any delivery delay) and the
        scheduler's own timing is untouched."""
        bridge = self.env.bridge
        tracker = self.fog_tracker_getter()
        self.injection_tick = now
        for item in self.injection:
            for action in item["actions"]:
                bridge.send_action(int(item["sender"]), action)
                if self.receipt_mode == "hidden" and tracker is not None:
                    tracker.hide_receipts(
                        item["sender"], target=action["SendMessage"]["target"],
                        kind=_wire_kind(action), count=1, from_tick=now)
            self.injected.append({
                "tick": now, "sender": item["sender"], "spec": item["spec"],
                "kinds": item["kinds"], "cost": item["cost"],
                "summary": item["summary"], "actions": item["actions"],
            })

    def result_block(self) -> dict:
        tracker = self.fog_tracker_getter()
        return {
            "checkpoints": list(self.checkpoints),
            "checkpoint_errors": list(self.checkpoint_errors),
            "trigger_events": list(self.trigger_events),
            "checkpoint_seconds": round(self.checkpoint_seconds, 3),
            "injected": list(self.injected),
            "injection_tick": self.injection_tick,
            "receipt_mode": self.receipt_mode,
            "hidden_receipts": (list(tracker.hidden_receipt_log)
                                if tracker is not None else []),
            "end_tick": self.end_tick,
        }
