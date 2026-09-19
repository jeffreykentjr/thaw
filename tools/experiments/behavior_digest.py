#!/usr/bin/env python3
"""Episode DIGEST generator for the behavior analysis of Thaw benchmark logs.

A digest is a deterministic, faithful, compact rendering of ONE episode that
a reader (human or LLM) can attend to in full, produced from the LLM trace
(trace.jsonl) or, for scripted controllers, from the step log plus the
binary metrics log, together with the batch summary row and the episode
config TOML.

Fidelity beats brevity. Some things are never dropped: every compaction
summary (verbatim), every failed or invalid action, every subsystem offline
interval, every integrity drop, and the terminal segment. Every content line
starts with a tick or a tick range so a claim can be cited and a validator
can check the citation as a substring of the digest.

Sections (in order):
    H header, M buffer milestones, T trip/cycle table, E event log,
    C controller turn use, S compaction summaries, R model reasoning
    (Nemotron only), X step list (json sidecar always; markdown only when
    the whole digest stays within the token budget).

Usage:
    behavior_digest.py build --corpus DIR --out DIR [--include-glob PAT]
        [--jobs N] [--scripted] [--force]
    behavior_digest.py one --trace X [--bin Y] [--log Z] --config C --out D
    behavior_digest.py check --out DIR
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import re
import statistics
import subprocess
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from decode_metrics import read_records  # noqa: E402
from episode_metrics import open_text, resolve_trace  # noqa: E402
from behavioral_readouts import (  # noqa: E402
    CONTROL_ACTION_NAMES,
    RAW_TO_LANE,
    _gather_lane,
    _observation_json,
    load_trace,
    node_resource_map,
)

DIGEST_VERSION = "1.1"
LANES = ("thermal", "power", "biofilter")
LANE_ABBR = {"thermal": "T", "power": "P", "biofilter": "B"}
GOOD_TO_LANE = {"HeatCell": "thermal", "FuelRod": "power", "FilterCompound": "biofilter"}
CONFIG_RESOURCE_TO_LANE = {
    "geothermal_ore": "thermal",
    "cryo_crystal": "power",
    "xenoflora_sample": "biofilter",
}
RAW_SHORT = {"GeothermalOre": "ore", "CryoCrystal": "cryo", "XenofloraSample": "xeno",
             "HeatCell": "heat", "FuelRod": "fuel", "FilterCompound": "filt"}
DISPATCH_ACTIONS = frozenset({"move_to", "gather", "process", "deposit", "repel"})
# Runner control rows: the shared set plus the provider_response rows that the
# Converse/Mantle instruments write for truncated-output retries.
CONTROL_ROWS = frozenset(CONTROL_ACTION_NAMES) | {"provider_response", "compaction"}
# A model response that named no tool (Converse instruments log it as a
# "thinking" row with result no_tool_call). It is a model turn but not a
# decision about any agent; consecutive runs are coalesced in the event log.
NO_TOOL_ROWS = frozenset({"thinking"})
CLOCK_ACTIONS = frozenset({"wait_for", "advance_ticks"})
ACCEPTED_RESULTS = frozenset({"ok", "success", "started", "pending", "finished"})
REASONING_FLAG_RE = re.compile(r"mistake|wrong|should have|instead|actually|oops|forgot|stuck", re.I)
TERMINAL_LOSS_TURNS = 15
TERMINAL_WIN_TURNS = 10
TERMINAL_DISPATCH_TURNS = 10
MD_STEP_LIST_TOKEN_CAP = 14000
REASONING_TOKEN_CAP = 6000
TOKEN_TARGETS = {"latstress": (3000, 6000), "nemotron": (8000, 12000), "default": (6000, 9000)}


# ---------------------------------------------------------------------------
# small utilities
# ---------------------------------------------------------------------------

def est_tokens(text: str) -> int:
    return (len(text) + 3) // 4


def sha256_file(path) -> str | None:
    path = Path(path)
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _f(v, digits=1):
    if v is None:
        return "?"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return str(v)
    try:
        return f"{float(v):.{digits}f}"
    except (TypeError, ValueError):
        return str(v)


def _pct(values, frac):
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    idx = min(len(vals) - 1, max(0, int(math.ceil(frac * len(vals))) - 1))
    return vals[idx]


def _json_args(step) -> dict:
    raw = step.get("tool_args_json")
    if not isinstance(raw, str):
        return {}
    try:
        val = json.loads(raw)
    except (ValueError, TypeError):
        return {}
    return val if isinstance(val, dict) else {}


def _args_str(args: dict) -> str:
    parts = [f"{k}={v}" for k, v in args.items() if k != "agent_id"]
    return ",".join(parts).replace("\n", "\\n").replace("\r", "")


def _git_commit(repo_root: Path) -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_root),
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None


def _first_sentence(text: str, limit=120) -> str:
    text = " ".join(text.split())
    m = re.search(r"[.!?](\s|$)", text)
    sent = text[: m.end()].strip() if m else text
    if len(sent) > limit:
        sent = sent[: limit - 3].rstrip() + "..."
    return sent


def _tick_prefix(a, b=None) -> str:
    if b is None or b == a:
        return f"t={int(a)}"
    return f"t={int(a)}-{int(b)}"


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------

def find_config_path(config_name, repo_root: Path | None = None) -> Path | None:
    if config_name is None:
        return None
    p = Path(config_name)
    if p.is_file():
        return p
    repo_root = repo_root or _HERE.parent.parent
    cand = repo_root / "episodes" / f"{config_name}.toml"
    if cand.is_file():
        return cand
    cand = repo_root / "episodes" / config_name
    if cand.is_file():
        return cand
    return None


def load_config(path) -> dict:
    """Resolved geometry and rates from an episode TOML."""
    path = Path(path)
    with path.open("rb") as fh:
        raw = tomllib.load(fh)
    zones = {}
    for z in raw.get("map", {}).get("zones", []):
        pos = z.get("position", {})
        zones[int(z["zone_id"])] = (float(pos.get("x", 0.0)), float(pos.get("y", 0.0)))
    routes = []
    for r in raw.get("map", {}).get("routes", []):
        routes.append({"route_id": int(r["route_id"]), "zone_a": int(r["zone_a"]),
                       "zone_b": int(r["zone_b"]),
                       "traversable": bool(r.get("initial_traversable", True))})
    params = raw.get("params", {})
    outpost = raw.get("outpost", {})
    lanes = {}
    for lane in LANES:
        sec = outpost.get(lane, {})
        lanes[lane] = {"initial": float(sec.get("initial_buffer", 0.0)),
                       "max": float(sec.get("buffer_max", 0.0) or 0.0),
                       "drain": float(sec.get("drain_rate", 0.0))}
    zone_resources = defaultdict(list)
    for res in raw.get("resources", []):
        zone_resources[int(res["zone_id"])].append({
            "type": res.get("resource_type"),
            "lane": CONFIG_RESOURCE_TO_LANE.get(res.get("resource_type")),
            "requires_thaw": float(res.get("requires_thaw_level", 0.0) or 0.0)})
    disasters = []
    for d in raw.get("disasters", []) or []:
        trig = d.get("trigger", {})
        eff = d.get("effect", {})
        disasters.append({"id": d.get("id"), "tick": trig.get("tick"),
                          "type": eff.get("type"), "routes": eff.get("routes", []),
                          "zones": eff.get("zones", []),
                          "duration": eff.get("duration_ticks")})
    thaw = raw.get("thaw", {})
    return {
        "path": str(path),
        "name": path.stem,
        "max_ticks": int(raw.get("max_ticks", 0)),
        "zones": zones,
        "routes": routes,
        "params": params,
        "lanes": lanes,
        "agent_count": int(raw.get("agents", {}).get("count", 0)),
        "inventory_slots": int(raw.get("agents", {}).get("inventory_slots", 4)),
        "processing_slots": int(outpost.get("processing_slots", 0)),
        "zone_resources": dict(zone_resources),
        "disasters": disasters,
        "thaw_rate": float(thaw.get("thaw_rate", 0.0) or 0.0),
        "tick_compression": float(params.get("tick_compression", 1.0) or 1.0),
    }


def _empty_config(max_ticks=0) -> dict:
    return {"path": None, "name": None, "max_ticks": max_ticks, "zones": {0: (0.0, 0.0)},
            "routes": [], "params": {}, "lanes": {lane: {"initial": 0.0, "max": 0.0, "drain": 0.0}
                                                   for lane in LANES},
            "agent_count": 0, "inventory_slots": 4, "processing_slots": 0,
            "zone_resources": {}, "disasters": [], "thaw_rate": 0.0, "tick_compression": 1.0}


def _dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def route_lengths(cfg) -> dict:
    out = {}
    for r in cfg["routes"]:
        za, zb = cfg["zones"].get(r["zone_a"]), cfg["zones"].get(r["zone_b"])
        if za is None or zb is None:
            continue
        out[r["route_id"]] = _dist(za, zb)
    return out


def graph_distance(cfg, src_zone, dst_zone) -> float | None:
    """Shortest path length over the route graph (Dijkstra over few nodes)."""
    if src_zone == dst_zone:
        return 0.0
    adj = defaultdict(list)
    lengths = route_lengths(cfg)
    for r in cfg["routes"]:
        ln = lengths.get(r["route_id"])
        if ln is None:
            continue
        adj[r["zone_a"]].append((r["zone_b"], ln))
        adj[r["zone_b"]].append((r["zone_a"], ln))
    best = {src_zone: 0.0}
    frontier = [src_zone]
    while frontier:
        cur = min(frontier, key=lambda z: best[z])
        frontier.remove(cur)
        for nxt, ln in adj[cur]:
            nd = best[cur] + ln
            if nd < best.get(nxt, float("inf")):
                best[nxt] = nd
                if nxt not in frontier:
                    frontier.append(nxt)
    return best.get(dst_zone)


def travel_ticks(cfg, dist) -> int | None:
    speed = float(cfg["params"].get("movement_speed", 0.0) or 0.0)
    if dist is None or speed <= 0:
        return None
    return int(math.ceil(dist / speed))


def service_loop_ticks(cfg) -> int:
    """Nominal single-agent service loop: round trip to the nearest resource
    zone plus a full inventory of gathers and processes."""
    p = cfg["params"]
    trips = []
    for zone in cfg["zone_resources"]:
        if zone == 0:
            continue
        d = graph_distance(cfg, 0, zone)
        if d is not None:
            trips.append(d)
    rt = travel_ticks(cfg, min(trips)) if trips else 0
    slots = cfg["inventory_slots"]
    return int(2 * (rt or 0) + slots * (int(p.get("gather_duration", 0)) + int(p.get("process_duration", 0))))


def zone_lane_label(cfg, zone) -> str:
    lanes = sorted({r["lane"] for r in cfg["zone_resources"].get(zone, []) if r["lane"]})
    return "/".join(LANE_ABBR.get(l, l) for l in lanes) if lanes else "-"


# ---------------------------------------------------------------------------
# summary row / manifest helpers
# ---------------------------------------------------------------------------

def arm_label(row: dict, header: dict | None, manifest: dict | None) -> str:
    arm = (row or {}).get("cadence_arm") or (header or {}).get("clock_mode") or "?"
    rate = (row or {}).get("latency_replay_rate") or (header or {}).get("latency_replay_rate")
    if arm == "paused" or (header or {}).get("clock_mode") == "paused" and arm in ("?", "paused"):
        return "paused"
    if str(arm).startswith("replay"):
        m = re.search(r"f(\d+)", str(arm))
        if rate is None and m and manifest:
            rates = ((manifest.get("cadence_grid") or {}).get("llm_replay_rates") or [])
            idx = int(m.group(1)) - 1
            if 0 <= idx < len(rates):
                rate = rates[idx]
        return f"replay {_f(rate, 1)}Hz" if rate is not None else "replay"
    if str(arm).startswith("injected") or (header or {}).get("clock_mode") == "injected_latency":
        return f"injected {_f(rate, 1)}Hz" if rate is not None else "injected"
    if str(arm).startswith("k") and arm[1:].isdigit():
        return f"k{arm[1:]}"
    return str(arm)


def model_label(row: dict, header: dict | None, manifest: dict | None) -> str:
    ctrl = (row or {}).get("controller")
    if manifest and ctrl:
        llm = (manifest.get("controllers") or {}).get("llm") or {}
        if ctrl in llm:
            return str(llm[ctrl])
    return str((row or {}).get("served_model") or (header or {}).get("api_model")
               or (header or {}).get("model") or ctrl or "?")


def unit_id_for(row: dict, batch_fallback=None) -> str:
    batch = row.get("batch_id") or batch_fallback or "batch"
    return f"{batch}/{row.get('condition_id')}/s{row.get('seed')}_a{row.get('attempt', 1)}"


def slug_for(row: dict) -> str:
    return f"{row.get('condition_id')}_s{row.get('seed')}_a{row.get('attempt', 1)}"


# ---------------------------------------------------------------------------
# LLM trace analysis
# ---------------------------------------------------------------------------

def _is_step_row(r) -> bool:
    return isinstance(r, dict) and r.get("record_type", "step") == "step" and "step" in r


def is_model_turn(step) -> bool:
    name = step.get("action_name")
    if name in CONTROL_ROWS:
        return False
    return step.get("model_response", True) is not False


def is_decision_turn(step) -> bool:
    aid = step.get("agent_id")
    return is_model_turn(step) and isinstance(aid, int) and aid >= 0


def is_inert_gather(step) -> bool:
    """A gather row the sim accepted syntactically but never started: result
    "ok" with no elapsed ticks and a returned observation whose
    last_action_outcome does not show a gather in progress (typically
    can_gather is empty because the node is depleted or the agent is not in
    the zone). Nemotron LATSTRESS runs carry hundreds of these. They are
    rejected dispatches, not gathers."""
    if step.get("action_name") != "gather" or step.get("action_result") != "ok":
        return False
    if step.get("action_elapsed_ticks") not in (None, 0):
        return False
    obs = _observation_json(step)
    if not obs:
        return True
    lao = (obs.get("agent") or {}).get("last_action_outcome") or {}
    executed = (lao.get("action_executed") or lao.get("action_submitted") or {}).get("action_type")
    if executed == "gather" and lao.get("result") in ("started", "success", "pending"):
        return False
    return True


def is_failure(step) -> bool:
    if not is_model_turn(step) or step.get("action_name") in NO_TOOL_ROWS:
        return False
    if step.get("action_valid") is False:
        return True
    if is_inert_gather(step):
        return True
    res = step.get("action_result")
    return res not in ACCEPTED_RESULTS


def _inv_str(inv) -> str:
    if not inv:
        return "[]"
    cells = []
    for slot in inv:
        item = slot.get("item")
        if item is None:
            cells.append("-")
        else:
            cells.append(f"{RAW_SHORT.get(item, item)}{_f(slot.get('quantity'), 0)}")
    return "[" + ",".join(cells) + "]"


def _loc_str(agent_obs) -> str:
    loc = (agent_obs or {}).get("location") or {}
    kind = loc.get("kind")
    if kind == "in_zone":
        return f"Z{loc.get('zone_id')}"
    if kind == "on_route":
        return (f"R{loc.get('route_id')}>Z{loc.get('heading_to_zone')}"
                f"@{_f(loc.get('progress'), 2)}")
    zone = (agent_obs or {}).get("zone")
    return f"Z{zone}" if zone is not None else "?"


def _ticks_remaining(detail) -> int | None:
    if not isinstance(detail, str):
        return None
    m = re.search(r"ticks_remaining=(\d+)", detail)
    return int(m.group(1)) if m else None


def _snapshot_lane(snap, lane) -> dict:
    val = (snap or {}).get(lane)
    return val if isinstance(val, dict) else {}


def _buf_line(snap) -> str:
    parts = []
    for lane in LANES:
        ls = _snapshot_lane(snap, lane)
        if not ls:
            continue
        tag = LANE_ABBR[lane]
        s = f"{tag}={_f(ls.get('buffer'), 1)}/{_f(ls.get('buffer_max'), 0)}"
        if ls.get("operational") is False:
            s += "(OFF)"
        parts.append(s)
    integ = (snap or {}).get("integrity")
    parts.append(f"I={_f(integ, 1)}")
    return " ".join(parts)


def _compaction_summary(step) -> tuple[str, bool]:
    """(summary_text, failed). Falls back to parsing checkpoint_input."""
    text = step.get("summary_text")
    failed = bool(step.get("summary_failed"))
    if isinstance(text, str) and text.strip():
        return text, failed or text.strip() == "Summary unavailable."
    return "", failed


def compaction_state(step, text) -> str:
    """ok: the summary call completed. capped: text exists but the call was
    cut off (summary_status incomplete) or flagged failed. unavailable: the
    literal "Summary unavailable.", empty text, or summary_status error."""
    stripped = (text or "").strip()
    status = step.get("summary_status")
    if not stripped or stripped == "Summary unavailable." or status == "error":
        return "unavailable"
    if status == "incomplete" or step.get("summary_failed"):
        return "capped"
    return "ok"


def extract_checkpoint_summaries(steps) -> dict:
    """compaction_index -> (tick, summary) parsed from checkpoint_input items,
    used as cross-check and fallback for the compaction rows."""
    out = {}
    pat = re.compile(r"Context compaction number (\d+) at tick (\d+).*?Your own summary of play so far:\n(.*?)\n\nCurrent state snapshot:", re.S)
    for s in steps:
        ci = s.get("checkpoint_input")
        if not ci:
            continue
        texts = []
        _collect_strings(ci if not isinstance(ci, str) else _maybe_json(ci), texts)
        for t in texts:
            for m in pat.finditer(t):
                out.setdefault(int(m.group(1)), (int(m.group(2)), m.group(3)))
    return out


def _maybe_json(text):
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return text


def _collect_strings(obj, acc):
    if isinstance(obj, str):
        acc.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            _collect_strings(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            _collect_strings(v, acc)


def reasoning_text(step) -> str:
    for key in ("reasoning_summary", "assistant_text", "llm_reasoning"):
        val = step.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


class AgentTracker:
    """Latest known state per agent, from own observations and team entries."""

    def __init__(self):
        self.own = {}     # aid -> dict(tick, obs_agent, step)
        self.team = {}    # aid -> dict(tick, zone, route_id, action, energy)

    def update(self, step, obs):
        if not obs:
            return
        tick = obs.get("tick", step.get("tick_after"))
        ag = obs.get("agent") or {}
        aid = ag.get("id")
        if isinstance(aid, int):
            self.own[aid] = {"tick": tick, "agent": ag, "step": step.get("step")}
        for t in obs.get("team") or []:
            tid = t.get("agent_id")
            if isinstance(tid, int):
                self.team[tid] = {"tick": tick, "zone": t.get("zone"), "route_id": t.get("route_id"),
                                  "action": t.get("action"), "energy": t.get("energy")}

    def where(self, aid) -> str:
        own = self.own.get(aid)
        team = self.team.get(aid)
        best = None
        if own:
            best = (own["tick"], _loc_str(own["agent"]), "own")
        if team and (best is None or team["tick"] > best[0]):
            z = team.get("zone")
            loc = f"Z{z}" if z is not None else f"R{team.get('route_id')}"
            best = (team["tick"], loc, "team")
        return best[1] if best else "?"

    def doing(self, aid) -> str:
        own = self.own.get(aid)
        team = self.team.get(aid)
        best = None
        if own:
            lao = own["agent"].get("last_action_outcome") or {}
            ex = (lao.get("action_executed") or lao.get("action_submitted") or {}).get("action_type")
            best = (own["tick"], f"{ex or 'noop'}:{lao.get('result')}")
        if team and (best is None or team["tick"] > best[0]):
            best = (team["tick"], str(team.get("action")))
        return best[1] if best else "?"

    def inventory(self, aid):
        own = self.own.get(aid)
        return (own["agent"].get("inventory") or []) if own else []


def analyze_llm_trace(rows, cfg, row=None, manifest=None) -> dict:
    """Everything the renderer needs, as plain data."""
    header = rows[0] if rows and rows[0].get("record_type") == "episode_header" else {}
    steps = [r for r in rows if _is_step_row(r)]
    steps.sort(key=lambda s: (s.get("step", 0)))
    row = row or {}
    max_ticks = cfg["max_ticks"] or row.get("max_ticks") or 0
    node_map = node_resource_map(steps)
    node_zone = {}
    for s in steps:
        obs = _observation_json(s)
        if not obs:
            continue
        for z in obs.get("world") or []:
            for res in z.get("resources") or []:
                if isinstance(res.get("node_id"), int):
                    node_zone.setdefault(res["node_id"], z.get("zone_id"))
    terminal = next((s for s in steps if s.get("action_name") == "terminal_state"), None)
    last_tick = max((s.get("tick_after") or 0) for s in steps) if steps else 0
    outcome = row.get("outcome")
    if outcome is None and terminal:
        outcome = "win" if "win" in str(terminal.get("action_result")) else "loss"
    survival = row.get("survival_ticks") or last_tick
    clock_mode = header.get("clock_mode") or row.get("clock_mode")
    latency_arm = clock_mode in ("latency_replay", "injected_latency")

    p = cfg["params"]
    gather_d = int(p.get("gather_duration", 0) or 0)
    process_d = int(p.get("process_duration", 0) or 0)

    tracker = AgentTracker()
    events = []
    buffer_timeline = []   # (tick, snapshot, step)
    prev_snap = None
    prev_obs_state = {"n_offline": None, "nodes_zero": set(), "thaw_half": set(), "routes": {}}
    offline_intervals = {lane: [] for lane in LANES}
    open_offline = {}
    integ_run = None
    inflight = {}          # aid -> dict(kind, start, est_end, basis_tick, args)
    cycles = {}            # aid -> list of cycle dicts
    cur = {}               # aid -> current cycle dict
    idle_spans = defaultdict(list)
    per_agent_turns = defaultdict(Counter)
    stale_flags = {}       # step -> reason
    interrupts = {}        # step -> description
    fail_runs = []
    cur_fail = None
    inert_runs = {}
    pending_onsets = []
    no_tool_run = None
    compaction_steps = [s.get("step") or 0 for s in steps if s.get("action_name") == "compaction"]
    decision_steps = []
    world_events = []
    zone_of_agent_cmd = {}

    loop_len = service_loop_ticks(cfg) or 0
    idle_thresh = max(3, int(round(0.05 * loop_len))) if loop_len else 3

    def add_event(tick, kind, text, step=None, tick_end=None, agent=None):
        events.append({"tick": tick, "tick_end": tick_end, "kind": kind, "text": text,
                       "step": step, "agent": agent})

    def close_cycle(aid, end_tick):
        c = cur.pop(aid, None)
        if c is None:
            return
        c["end"] = end_tick
        cycles.setdefault(aid, []).append(c)

    def new_cycle(aid, step, target):
        idx = len(cycles.get(aid, [])) + (1 if aid in cur else 0) + 1
        c = {"id": f"A{aid}.C{idx}", "agent": aid, "start": step.get("tick_after"),
             "depart_step": step.get("step"), "hops": [(step.get("tick_after"), target)],
             "arrivals": [], "gathers": [], "return_tick": None, "arrive_home": None,
             "process": 0, "process_stalls": 0, "deposits": [], "turns": Counter(),
             "retargets": [], "carry_units": None, "end": None, "idle": []}
        cur[aid] = c
        return c

    def est_move_end(aid, start_tick, target):
        own = tracker.own.get(aid)
        src = None
        remaining = 0.0
        if own:
            loc = own["agent"].get("location") or {}
            if loc.get("kind") == "in_zone":
                src = loc.get("zone_id")
            elif loc.get("kind") == "on_route":
                rl = route_lengths(cfg).get(loc.get("route_id"))
                if rl is not None:
                    remaining = (1.0 - float(loc.get("progress") or 0.0)) * rl
                src = loc.get("heading_to_zone")
        if src is None:
            src = 0
        d = graph_distance(cfg, src, target)
        if d is None:
            return None
        tt = travel_ticks(cfg, d + remaining)
        return None if tt is None else start_tick + tt

    for s in steps:
        name = s.get("action_name")
        aid = s.get("agent_id")
        tb, ta = s.get("tick_before"), s.get("tick_after")
        obs = _observation_json(s)
        args = _json_args(s)
        snap = s.get("buffer_snapshot")
        res = s.get("action_result")
        model_turn = is_model_turn(s)
        decision = is_decision_turn(s)

        # -- basis staleness check before we fold in the new observation.
        # The basis is the last observation of this agent the model saw; the
        # dispatch is STALE when the action that basis showed in flight had
        # already ended by the time the dispatch landed (the model acted on a
        # state that no longer held). An "arrival bet" is the special case
        # where the basis showed the agent en route and the model dispatched
        # a zone action anyway.
        if decision and name in DISPATCH_ACTIONS:
            fl = inflight.get(aid)
            own = tracker.own.get(aid)
            basis_tick = own["tick"] if own else None
            if fl and fl.get("est_end") is not None and tb is not None:
                if fl["est_end"] <= tb and (basis_tick is None or basis_tick < fl["est_end"]):
                    kind = "arrival_bet" if (fl["kind"] == "move" and name != "move_to") else "ended"
                    stale_flags[s.get("step")] = {"kind": kind, "basis_tick": basis_tick, "inflight": fl["kind"],
                                                  "est_end": fl["est_end"], "age": (tb - basis_tick) if basis_tick is not None else None}
                elif fl["est_end"] > tb and fl["kind"] != "move" and name != "move_to":
                    interrupts[s.get("step")] = f"{name} dispatched while {fl['kind']} in flight (est end t={fl['est_end']})"
                elif fl["est_end"] > tb and fl["kind"] == "move" and name == "move_to":
                    interrupts[s.get("step")] = f"move_to retargeted while moving (est arrival t={fl['est_end']})"

        # -- idle detection: gap between est end of last in-flight action and this dispatch
        if decision and name in DISPATCH_ACTIONS:
            fl = inflight.get(aid)
            if fl and fl.get("est_end") is not None and tb is not None:
                gap = tb - fl["est_end"]
                if gap >= idle_thresh:
                    span = (fl["est_end"], tb)
                    idle_spans[aid].append(span)
                    if aid in cur:
                        cur[aid]["idle"].append(span)

        # -- no-tool-call turns (coalesced runs)
        if name in NO_TOOL_ROWS:
            if no_tool_run and no_tool_run["end_step"] == (s.get("step") or 0) - 1:
                no_tool_run["n"] += 1
                no_tool_run["end"] = tb
                no_tool_run["end_step"] = s.get("step") or 0
            else:
                if no_tool_run:
                    add_event(no_tool_run["start"], "no_tool", f"no_tool_call x{no_tool_run['n']} (model replied without a tool call; first step {no_tool_run['step']})", step=no_tool_run["step"], tick_end=no_tool_run["end"] if no_tool_run["end"] != no_tool_run["start"] else None)
                no_tool_run = {"start": tb, "end": tb, "n": 1, "step": s.get("step"), "end_step": s.get("step") or 0}
        elif no_tool_run and model_turn:
            add_event(no_tool_run["start"], "no_tool", f"no_tool_call x{no_tool_run['n']} (model replied without a tool call; first step {no_tool_run['step']})", step=no_tool_run["step"], tick_end=no_tool_run["end"] if no_tool_run["end"] != no_tool_run["start"] else None)
            no_tool_run = None

        # -- inert gathers: coalesced per agent, flushed by that agent's next real turn
        if model_turn and isinstance(aid, int) and aid >= 0:
            run_ = inert_runs.get(aid)
            if is_inert_gather(s):
                if run_ is None:
                    inert_runs[aid] = {"start": tb, "end": tb, "n": 1, "step": s.get("step"), "args": _args_str(args),
                                       "where": tracker.where(aid)}
                else:
                    run_["n"] += 1
                    run_["end"] = tb
            elif run_ is not None:
                _flush_inert_run(aid, run_, add_event)
                inert_runs.pop(aid, None)

        # -- failures
        if model_turn and is_failure(s) and not is_inert_gather(s):
            ctx = []
            if isinstance(aid, int) and aid >= 0:
                own = tracker.own.get(aid)
                ctx.append(f"at {tracker.where(aid)}")
                ctx.append(f"inv {_inv_str(tracker.inventory(aid))}")
                if own:
                    aa = (own["agent"] and _observation_json(steps[0])) and None
                station = (snap or {}).get("processing_station") or {}
                if station:
                    ctx.append(f"station {station.get('occupied_slots')}/{station.get('total_slots')}")
                last_obs = None
                for prev in reversed(steps[: steps.index(s)]):
                    o = _observation_json(prev)
                    if o and (o.get("agent") or {}).get("id") == aid:
                        last_obs = o
                        break
                if last_obs:
                    aa = last_obs.get("available_actions") or {}
                    cg = [e.get("node_id") for e in aa.get("can_gather") or [] if isinstance(e, dict)]
                    ctx.append(f"can_gather={cg} can_process={len(aa.get('can_process') or [])} "
                               f"can_deposit={len(aa.get('can_deposit') or [])} (basis t={last_obs.get('tick')})")
            detail = None
            if obs:
                detail = ((obs.get("agent") or {}).get("last_action_outcome") or {}).get("detail")
            sf = stale_flags.get(s.get("step"))
            if sf:
                ctx.append(f"STALE basis t={sf['basis_tick']} showed {sf['inflight']} in flight, ended ~t={sf['est_end']}")
            text = (f"A{aid} {name}({_args_str(args)}) -> {res}"
                    + (f" [{detail}]" if detail else "")
                    + (" valid=false" if s.get("action_valid") is False else "")
                    + (" | " + "; ".join(ctx) if ctx else ""))
            add_event(tb, "fail", text, step=s.get("step"), agent=aid)
        if model_turn and is_failure(s):
            key = (aid, name, s.get("tool_args_json"))
            if cur_fail and cur_fail["key"] == key:
                cur_fail["n"] += 1
                cur_fail["end"] = tb
            else:
                if cur_fail:
                    fail_runs.append(cur_fail)
                cur_fail = {"key": key, "n": 1, "start": tb, "end": tb}
        elif model_turn and cur_fail is not None:
            fail_runs.append(cur_fail)
            cur_fail = None

        # -- control rows
        if name == "compaction":
            text, failed = _compaction_summary(s)
            state = compaction_state(s, text)
            label = {"ok": "ok", "capped": f"CAPPED ({len(text)} chars kept)", "unavailable": "UNAVAILABLE"}[state]
            add_event(tb, "compaction",
                      f"compaction #{s.get('compaction_index')} tokens_before={s.get('compaction_tokens_before')} "
                      f"summary={label}", step=s.get("step"))
        elif name in CONTROL_ROWS and name not in ("terminal_state", "final_state"):
            add_event(tb, "control", f"{name} -> {res}"
                      + (f" status={s.get('output_status')}/{s.get('incomplete_reason')}"
                         if s.get("output_status") not in (None, "completed") else ""),
                      step=s.get("step"))
        elif name in ("terminal_state", "final_state"):
            add_event(tb if tb is not None else ta, "terminal", f"{name} -> {res}", step=s.get("step"))
        if model_turn and (s.get("request_retries") or 0) > 0:
            add_event(tb, "control", f"request_retries={s.get('request_retries')} on {name}", step=s.get("step"))
        if model_turn and s.get("output_status") not in (None, "completed"):
            add_event(tb, "control", f"output_status={s.get('output_status')} reason={s.get('incomplete_reason')} on {name}",
                      step=s.get("step"))
        if s.get("context_overflow_recovered"):
            add_event(tb, "control", "context_overflow_recovered", step=s.get("step"))
        if s.get("conversation_reset") and not any(abs((s.get("step") or 0) - c) <= 2 for c in compaction_steps):
            add_event(tb, "control", "conversation_reset (not tied to a compaction row)", step=s.get("step"))

        # -- buffers / offline / integrity
        if isinstance(snap, dict) and ta is not None:
            buffer_timeline.append((ta, snap, s.get("step")))
            for lane in LANES:
                ls = _snapshot_lane(snap, lane)
                if not ls:
                    continue
                op = ls.get("operational")
                was = _snapshot_lane(prev_snap, lane).get("operational") if prev_snap else None
                if op is False and was is not False:
                    # descriptor rendered after this row's own observation is folded in (below)
                    pending_onsets.append((lane, ta, s.get("step"), ls.get("buffer")))
                elif op is True and was is False:
                    o = open_offline.pop(lane, None)
                    start = o["start"] if o else None
                    offline_intervals[lane].append({"start": start, "end": ta, "doing": o["doing"] if o else ""})
                    add_event(ta, "online", f"{lane} back ONLINE (offline since t={start})", step=s.get("step"))
            integ = snap.get("integrity")
            pinteg = prev_snap.get("integrity") if prev_snap else None
            if integ is not None and pinteg is not None and integ < pinteg - 1e-9:
                if integ_run is None:
                    integ_run = {"start": ta, "from": pinteg, "to": integ, "end": ta, "n": 1}
                else:
                    integ_run["to"] = integ
                    integ_run["end"] = ta
                    integ_run["n"] += 1
            elif integ_run is not None:
                events.append({"tick": integ_run["start"], "tick_end": integ_run["end"], "kind": "integrity",
                               "text": f"integrity {_f(integ_run['from'], 1)}->{_f(integ_run['to'], 1)} "
                                       f"over {integ_run['n']} steps (declining)", "step": None, "agent": None})
                integ_run = None
            prev_snap = snap

        # -- world changes from the observation
        if obs:
            base = obs.get("base") or {}
            n_off = base.get("n_offline")
            if n_off is not None and prev_obs_state["n_offline"] is not None and n_off != prev_obs_state["n_offline"]:
                world_events.append((obs.get("tick"), f"n_offline {prev_obs_state['n_offline']}->{n_off}", s.get("step")))
            if n_off is not None:
                prev_obs_state["n_offline"] = n_off
            for z in obs.get("world") or []:
                zid = z.get("zone_id")
                th = z.get("thaw_level")
                if isinstance(th, (int, float)) and th >= 0.5 and zid not in prev_obs_state["thaw_half"]:
                    prev_obs_state["thaw_half"].add(zid)
                    world_events.append((obs.get("tick"), f"zone Z{zid} thaw_level crossed 0.5 ({_f(th, 2)})", s.get("step")))
                for r in z.get("resources") or []:
                    nid = r.get("node_id")
                    q = r.get("quantity")
                    if isinstance(q, (int, float)):
                        if q < 0.5 and nid not in prev_obs_state["nodes_zero"]:
                            prev_obs_state["nodes_zero"].add(nid)
                            world_events.append((obs.get("tick"), f"node {nid} ({RAW_SHORT.get(r.get('type'), r.get('type'))}, Z{zid}) depleted to {_f(q, 1)}", s.get("step")))
                        elif q >= 5.0 and nid in prev_obs_state["nodes_zero"]:
                            prev_obs_state["nodes_zero"].discard(nid)
                            world_events.append((obs.get("tick"), f"node {nid} regenerated to {_f(q, 1)}", s.get("step")))
            for r in obs.get("visible_routes") or []:
                rid = r.get("route_id")
                tr = r.get("traversable")
                was = prev_obs_state["routes"].get(rid)
                if was is not None and tr != was:
                    world_events.append((obs.get("tick"), f"route R{rid} traversable {was}->{tr}", s.get("step")))
                if rid is not None:
                    prev_obs_state["routes"][rid] = tr

        # -- cycle segmentation on dispatch rows
        if decision and isinstance(aid, int) and name in DISPATCH_ACTIONS and not is_failure(s):
            if name == "move_to":
                target = args.get("target_zone")
                if target is not None:
                    target = int(target)
                if target == 0:
                    if aid in cur:
                        c = cur[aid]
                        if c["return_tick"] is None:
                            c["return_tick"] = ta
                            c["carry_units"] = sum(float(sl.get("quantity") or 0) for sl in tracker.inventory(aid)
                                                   if sl.get("item") in RAW_TO_LANE)
                            c["carry_slots"] = sum(1 for sl in tracker.inventory(aid) if sl.get("item") in RAW_TO_LANE)
                    inflight[aid] = {"kind": "move", "start": ta, "est_end": est_move_end(aid, ta, 0), "target": 0}
                elif target is not None:
                    c = cur.get(aid)
                    if c is None or c["return_tick"] is not None or c["deposits"] or c["process"]:
                        close_cycle(aid, tb)
                        c = new_cycle(aid, s, target)
                    elif not c["gathers"]:
                        c["retargets"].append((ta, target))
                        c["hops"].append((ta, target))
                    else:
                        c["hops"].append((ta, target))
                    inflight[aid] = {"kind": "move", "start": ta, "est_end": est_move_end(aid, ta, target), "target": target}
                    zone_of_agent_cmd[aid] = target
            elif name == "gather":
                lane = _gather_lane(s, node_map)
                nid = args.get("resource_node")
                c = cur.get(aid)
                if c is None:
                    c = new_cycle(aid, s, None)
                    c["hops"] = []
                c["gathers"].append({"tick": ta, "node": nid, "lane": lane,
                                     "resource": args.get("resource_type") or node_map.get(nid) if isinstance(nid, int) else args.get("resource_type")})
                rem = _ticks_remaining(((obs or {}).get("agent") or {}).get("last_action_outcome", {}).get("detail")) if obs else None
                end = ta + (rem if rem is not None else gather_d)
                if res in ("success",):
                    end = ta
                inflight[aid] = {"kind": "gather", "start": ta, "est_end": end}
            elif name == "process":
                c = cur.get(aid)
                if c is None:
                    c = new_cycle(aid, s, None)
                    c["hops"] = []
                c["process"] += 1
                rem = _ticks_remaining(((obs or {}).get("agent") or {}).get("last_action_outcome", {}).get("detail")) if obs else None
                power_off = _snapshot_lane(snap, "power").get("operational") is False
                dur = rem if rem is not None else (process_d * 2 if power_off else process_d)
                end = ta if res == "success" else ta + dur
                inflight[aid] = {"kind": "process", "start": ta, "est_end": end}
            elif name == "deposit":
                c = cur.get(aid)
                if c is None:
                    c = new_cycle(aid, s, None)
                    c["hops"] = []
                slot = args.get("slot")
                item = None
                for sl in tracker.inventory(aid):
                    if sl.get("slot") == slot:
                        item = sl.get("item")
                lane = GOOD_TO_LANE.get(item)
                before = after = None
                if lane is None and prev_snap is not None and snap:
                    # lane whose buffer rose between the previous snapshot and this one
                    best = None
                    for ln in LANES:
                        d = (_snapshot_lane(snap, ln).get("buffer") or 0) - (_snapshot_lane(buffer_timeline[-2][1], ln).get("buffer") or 0) if len(buffer_timeline) >= 2 else 0
                        if best is None or d > best[0]:
                            best = (d, ln)
                    if best and best[0] > 0:
                        lane = best[1]
                if lane and len(buffer_timeline) >= 2:
                    before = _snapshot_lane(buffer_timeline[-2][1], lane).get("buffer")
                    after = _snapshot_lane(snap, lane).get("buffer")
                c["deposits"].append({"tick": ta, "lane": lane, "before": before, "after": after, "slot": slot})
                inflight[aid] = {"kind": "deposit", "start": ta, "est_end": ta}
        elif decision and isinstance(aid, int) and name in DISPATCH_ACTIONS:
            # failed dispatch: the agent's clock restarts here for idle purposes
            if name == "process" and res in ("exhausted", "failed_precondition"):
                c = cur.get(aid)
                if c is not None:
                    c["process_stalls"] += 1
            inflight[aid] = {"kind": f"{name}_failed", "start": ta, "est_end": ta}

        # -- turn accounting
        if model_turn:
            decision_steps.append(s)
            if decision:
                per_agent_turns[aid][name] += 1
                if aid in cur:
                    c = cur[aid]
                    if name in DISPATCH_ACTIONS and not is_failure(s):
                        c["turns"]["dispatch"] += 1
                    elif name == "observe":
                        c["turns"]["observe"] += 1
                    elif name in CLOCK_ACTIONS:
                        c["turns"]["clock"] += 1
                    if is_failure(s):
                        c["turns"]["fail"] += 1

        # -- fold in the observation (after the dispatch logic used the prior basis)
        if obs:
            tracker.update(s, obs)
            ag = obs.get("agent") or {}
            oid = ag.get("id")
            loc = ag.get("location") or {}
            if isinstance(oid, int) and oid in cur:
                c = cur[oid]
                if loc.get("kind") == "in_zone":
                    z = loc.get("zone_id")
                    if z == 0 and c["return_tick"] is not None and c["arrive_home"] is None:
                        c["arrive_home"] = obs.get("tick")
                    elif z not in (None, 0) and c["hops"] and not any(a[1] == z for a in c["arrivals"]):
                        c["arrivals"].append((obs.get("tick"), z))
                    fl = inflight.get(oid)
                    if fl and fl["kind"] == "move" and fl.get("target") == z:
                        fl["est_end"] = min(fl["est_end"], obs.get("tick")) if fl.get("est_end") is not None else obs.get("tick")
            # arrivals seen through team entries
            for t in obs.get("team") or []:
                tid = t.get("agent_id")
                if isinstance(tid, int) and tid in cur and t.get("zone") is not None:
                    c = cur[tid]
                    z = t.get("zone")
                    if z == 0 and c["return_tick"] is not None and c["arrive_home"] is None:
                        c["arrive_home"] = obs.get("tick")
                    elif z not in (None, 0) and c["hops"] and not any(a[1] == z for a in c["arrivals"]):
                        c["arrivals"].append((obs.get("tick"), z))

        for lane_, ta_, st_, buf_ in pending_onsets:
            doing = ", ".join(f"A{a} {tracker.where(a)} {tracker.doing(a)}"
                              for a in sorted(set(list(tracker.own) + list(tracker.team))))
            open_offline[lane_] = {"start": ta_, "step": st_, "doing": doing}
            add_event(ta_, "offline", f"{lane_} OFFLINE (buffer {_f(buf_, 2)}) | agents: {doing}", step=st_)
        pending_onsets = []

    if cur_fail:
        fail_runs.append(cur_fail)
    for aid_, run_ in sorted(inert_runs.items()):
        _flush_inert_run(aid_, run_, add_event)
    if no_tool_run:
        add_event(no_tool_run["start"], "no_tool", f"no_tool_call x{no_tool_run['n']} (model replied without a tool call; first step {no_tool_run['step']})", step=no_tool_run["step"], tick_end=no_tool_run["end"] if no_tool_run["end"] != no_tool_run["start"] else None)
    if integ_run is not None:
        events.append({"tick": integ_run["start"], "tick_end": integ_run["end"], "kind": "integrity",
                       "text": f"integrity {_f(integ_run['from'], 1)}->{_f(integ_run['to'], 1)} over {integ_run['n']} steps (declining)",
                       "step": None, "agent": None})
    for lane, o in open_offline.items():
        offline_intervals[lane].append({"start": o["start"], "end": None, "doing": o["doing"]})
    for aid in list(cur):
        close_cycle(aid, last_tick)
    for tick, text, st in world_events:
        add_event(tick, "world", text, step=st)

    # stale / interrupt / latency events
    if latency_arm:
        adv = [s.get("latency_advanced_ticks") for s in steps if is_model_turn(s) and s.get("latency_advanced_ticks") is not None]
        if adv:
            add_event(0, "latency", f"latency_advanced_ticks p50={_pct(adv, 0.5)} p90={_pct(adv, 0.9)} max={max(adv)} over {len(adv)} turns")
    n_dispatch_turns = sum(1 for s in steps if is_decision_turn(s) and s.get("action_name") in DISPATCH_ACTIONS)
    if stale_flags:
        kinds = Counter(v["kind"] for v in stale_flags.values())
        failed = sum(1 for st in stale_flags if any(x.get("step") == st and is_failure(x) for x in steps))
        ages = [v["age"] for v in stale_flags.values() if v["age"] is not None]
        add_event(0, "stale", f"STALE-basis dispatches: {len(stale_flags)}/{n_dispatch_turns} dispatch turns "
                              f"(basis action already ended: {kinds.get('ended', 0)}; arrival bets while basis showed en route: {kinds.get('arrival_bet', 0)}; "
                              f"failed among stale: {failed}; basis age p50={_pct(ages, 0.5)} max={max(ages) if ages else None} ticks). "
                              f"Per-dispatch flags are in the step list.")
    step_by_id = {x.get("step"): x for x in steps}
    run = None
    for st, why in sorted(interrupts.items()):
        s = step_by_id[st]
        key = (s.get("agent_id"), why.split(" (")[0])
        if run and run["key"] == key:
            run["n"] += 1
            run["end"] = s.get("tick_before")
            continue
        if run:
            _flush_interrupt_run(run, add_event)
        run = {"key": key, "n": 1, "start": s.get("tick_before"), "end": s.get("tick_before"), "step": st, "why": why}
    if run:
        _flush_interrupt_run(run, add_event)
    if latency_arm:
        spikes = [s for s in steps if (s.get("latency_advanced_ticks") or 0) >= max(50, 0.1 * (max_ticks or 1))]
        for s in spikes:
            add_event(s.get("tick_before"), "latency", f"LATENCY SPIKE: one call advanced {s.get('latency_advanced_ticks')} ticks "
                      f"(inference_wall_ms={s.get('inference_wall_ms')}) before {s.get('action_name')} -> {s.get('action_result')}", step=s.get("step"))

    events.sort(key=lambda e: ((e["tick"] if e["tick"] is not None else -1), (e["step"] if e["step"] is not None else -1)))
    for i, e in enumerate(events, 1):
        e["id"] = f"E.{i}"

    # terminal segment
    dec_only = [s for s in decision_steps if is_decision_turn(s)]
    n_term = TERMINAL_LOSS_TURNS if outcome == "loss" else TERMINAL_WIN_TURNS
    terminal_segment = dec_only[-n_term:]
    terminal_dispatches = [s for s in dec_only if s.get("action_name") in DISPATCH_ACTIONS][-TERMINAL_DISPATCH_TURNS:]

    # compaction summaries
    ckpt = extract_checkpoint_summaries(steps)
    summaries = []
    warnings = []
    for s in steps:
        if s.get("action_name") != "compaction":
            continue
        text, failed = _compaction_summary(s)
        idx = s.get("compaction_index")
        alt = ckpt.get(idx)
        if not text and alt:
            text = alt[1]
            failed = text.strip() == "Summary unavailable."
        elif alt and text and alt[1].strip() != text.strip():
            warnings.append(f"compaction #{idx}: summary_text differs from checkpoint_input text")
        state = compaction_state(s, text)
        summaries.append({"tick": s.get("tick_before"), "index": idx, "failed": failed, "state": state,
                          "checkpoint_tick": alt[0] if alt else None,
                          "tokens_before": s.get("compaction_tokens_before"), "text": text or "Summary unavailable."})

    # reasoning
    reasoning = [(s, reasoning_text(s)) for s in decision_steps if reasoning_text(s)]

    # per-agent summaries
    agent_summary = {}
    for aid in sorted(set(list(cycles) + list(per_agent_turns))):
        cs = cycles.get(aid, [])
        lens = [c["end"] - c["start"] for c in cs if c["end"] is not None and c["start"] is not None]
        slots = Counter(len(c["gathers"]) for c in cs)
        lane_mix = Counter(g["lane"] or "?" for c in cs for g in c["gathers"])
        idle_total = sum(b - a for a, b in idle_spans.get(aid, []))
        agent_summary[aid] = {"cycles": len(cs), "slots_dist": dict(sorted(slots.items())),
                              "lane_mix": dict(lane_mix), "mean_cycle": (statistics.mean(lens) if lens else None),
                              "idle_ticks": idle_total, "idle_fraction": (idle_total / survival if survival else None),
                              "turns": dict(per_agent_turns[aid])}

    return {
        "header": header, "steps": steps, "decision_steps": decision_steps, "max_ticks": max_ticks,
        "survival": survival, "outcome": outcome, "last_tick": last_tick, "clock_mode": clock_mode,
        "latency_arm": latency_arm, "buffer_timeline": buffer_timeline, "offline_intervals": offline_intervals,
        "events": events, "cycles": cycles, "idle_spans": dict(idle_spans), "agent_summary": agent_summary,
        "terminal_segment": terminal_segment, "terminal_dispatches": terminal_dispatches,
        "summaries": summaries, "reasoning": reasoning,
        "fail_runs": fail_runs, "node_map": node_map, "node_zone": node_zone, "warnings": warnings,
        "loop_len": loop_len, "idle_thresh": idle_thresh, "stale_flags": stale_flags,
        "interrupts": interrupts,
    }


# ---------------------------------------------------------------------------
# rendering (LLM)
# ---------------------------------------------------------------------------

def _flush_inert_run(aid, run, add_event):
    add_event(run["start"], "inert_gather",
              f"inert gather (rejected) x{run['n']} A{aid} gather({run['args']}) -> ok with 0 ticks elapsed and no gather started "
              f"(can_gather empty / node unavailable); first step {run['step']}; at {run['where']}",
              step=run["step"], agent=aid, tick_end=run["end"] if run["end"] != run["start"] else None)


def _flush_interrupt_run(run, add_event):
    aid, kind = run["key"]
    if run["n"] == 1:
        add_event(run["start"], "interrupt", f"INTERRUPT A{aid} {run['why']}", step=run["step"], agent=aid)
    else:
        add_event(run["start"], "interrupt", f"INTERRUPT A{aid} {kind} x{run['n']} (consecutive; first step {run['step']})",
                  step=run["step"], agent=aid, tick_end=run["end"])


def _milestone_ticks(max_ticks, survival):
    ticks = [int(round(max_ticks * k / 10)) for k in range(0, 11)] if max_ticks else []
    return [t for t in ticks if t <= max(survival, 0)]


def render_milestones_llm(an, cfg):
    lines = []
    tl = an["buffer_timeline"]
    survival = an["survival"]
    for t in _milestone_ticks(an["max_ticks"], survival):
        cand = [x for x in tl if x[0] <= t]
        if not cand:
            cand = tl[:1]
        if not cand:
            continue
        tick, snap, _ = cand[-1]
        lines.append(f"{_tick_prefix(tick)} {int(round(100 * t / an['max_ticks']))}% {_buf_line(snap)}")
    # thresholds
    for lane in LANES:
        mx = cfg["lanes"][lane]["max"] or next((_snapshot_lane(s, lane).get("buffer_max") for _, s, _ in tl if _snapshot_lane(s, lane)), None) or 0
        for frac in (0.25, 0.10):
            hit = next(((t, s) for t, s, _ in tl if _snapshot_lane(s, lane).get("buffer") is not None
                        and _snapshot_lane(s, lane)["buffer"] < frac * mx), None)
            if hit:
                lines.append(f"{_tick_prefix(hit[0])} {lane} first < {int(frac * 100)}% of max ({_f(_snapshot_lane(hit[1], lane)['buffer'], 2)}/{_f(mx, 0)})")
    for lane in LANES:
        for iv in an["offline_intervals"][lane]:
            end = iv["end"]
            if end is None:
                lines.append(f"{_tick_prefix(iv['start'], survival)} {lane} OFFLINE until death/horizon | at onset: {iv['doing']}")
            else:
                lines.append(f"{_tick_prefix(iv['start'], end)} {lane} OFFLINE {end - iv['start']}t | at onset: {iv['doing']}")
    first_drop = next(((t, s) for t, s, _ in tl if s.get("integrity") is not None and s["integrity"] < 100), None)
    floor = min(((s.get("integrity"), t) for t, s, _ in tl if s.get("integrity") is not None), default=(None, None))
    if first_drop:
        lines.append(f"{_tick_prefix(first_drop[0])} integrity first < 100 ({_f(first_drop[1]['integrity'], 2)})")
    if floor[0] is not None:
        lines.append(f"{_tick_prefix(floor[1])} integrity floor {_f(floor[0], 2)}")
    if an["outcome"] == "loss":
        killing = [lane for lane in LANES if an["offline_intervals"][lane] and an["offline_intervals"][lane][-1]["end"] is None]
        lines.append(f"{_tick_prefix(survival)} DEATH killing lane(s): {', '.join(killing) if killing else 'unknown'}")
    else:
        lines.append(f"{_tick_prefix(survival)} horizon reached ({an['outcome']})")
    return lines


def render_cycle_line(c, an, cfg):
    hops = c["hops"]
    dest = ">".join(f"Z{t}" for _, t in hops) if hops else "(no departure)"
    seg = f"Z0>{dest}" if hops else "at Z0"
    parts = []
    if hops:
        arr = c["arrivals"][0][0] if c["arrivals"] else None
        seg += f" {arr - c['start']}t" if arr is not None else " ?t"
    parts.append(seg)
    if c["retargets"]:
        parts.append("RETARGET " + ",".join(f"t={t}>Z{z}" for t, z in c["retargets"]))
    if c["gathers"]:
        nodes = Counter(f"node{g['node']}" if g["node"] is not None else str(g.get("resource")) for g in c["gathers"])
        lanes = Counter(RAW_SHORT.get(g["resource"], g["lane"] or "?") for g in c["gathers"])
        units = f" {_f(c.get('carry_units'), 0)}u" if c.get("carry_units") else ""
        parts.append(f"gather x{len(c['gathers'])} " + " ".join(f"{k}x{v}" if v > 1 else k for k, v in nodes.items())
                     + " " + "/".join(lanes) + units)
    elif hops:
        parts.append("ABORTED no gather")
    if c["return_tick"] is not None:
        home = c["arrive_home"]
        parts.append(f">Z0 {home - c['return_tick']}t" if home is not None else ">Z0 ?t")
    if c["process"] or c["process_stalls"]:
        parts.append(f"process x{c['process']}" + (f" ({c['process_stalls']} stalls)" if c["process_stalls"] else ""))
    if c["deposits"]:
        by_lane = defaultdict(list)
        for d in c["deposits"]:
            by_lane[d["lane"] or "?"].append(d)
        dep = []
        for lane, ds in by_lane.items():
            b, a = ds[0]["before"], ds[-1]["after"]
            rng = f" [{LANE_ABBR.get(lane, '?')} {_f(b, 1)}->{_f(a, 1)}]" if b is not None and a is not None else ""
            dep.append(f"deposit x{len(ds)} {lane}{rng}")
        parts.append(" ".join(dep))
    if c["idle"]:
        total = sum(b - a for a, b in c["idle"])
        long_thr = max(an["idle_thresh"], 20, int(round(0.5 * (an["loop_len"] or 0))))
        longs = [(a, b) for a, b in c["idle"] if b - a >= long_thr]
        parts.append(f"idle {total}t in {len(c['idle'])} spans"
                     + (" (long: " + ",".join(f"t={a}-{b}" for a, b in longs) + ")" if longs else ""))
    t = c["turns"]
    parts.append(f"turns: {t.get('dispatch', 0)} dispatch, {t.get('observe', 0)} observe, {t.get('clock', 0)} clock, {t.get('fail', 0)} fail")
    return f"{_tick_prefix(c['start'], c['end'])} {c['id']} " + " | ".join(parts)


def render_cycles_llm(an, cfg):
    lines = []
    for aid in sorted(an["agent_summary"]):
        for c in an["cycles"].get(aid, []):
            lines.append(render_cycle_line(c, an, cfg))
        sm = an["agent_summary"][aid]
        mean_c = _f(sm["mean_cycle"], 0) if sm["mean_cycle"] is not None else "?"
        lines.append(f"{_tick_prefix(0, an['survival'])} A{aid} SUMMARY cycles={sm['cycles']} slots/trip={sm['slots_dist']} "
                     f"lane_mix={sm['lane_mix']} mean_cycle={mean_c}t idle={sm['idle_ticks']}t "
                     f"({_f(100 * (sm['idle_fraction'] or 0), 1)}% of survival; threshold {an['idle_thresh']}t of loop {an['loop_len']}t) "
                     f"turns={sm['turns']}")
    if not lines:
        lines.append(f"{_tick_prefix(0)} no dispatches recorded")
    return lines


def render_step_line(s, stale=None):
    args = _json_args(s)
    snap = s.get("buffer_snapshot") or {}
    lane_bits = " ".join(f"{LANE_ABBR[l]} {_f(_snapshot_lane(snap, l).get('buffer'), 2)}" for l in LANES if _snapshot_lane(snap, l))
    aid = s.get("agent_id")
    who = f"A{aid}" if isinstance(aid, int) and aid >= 0 else "CTRL"
    adv = s.get("latency_advanced_ticks")
    advs = f" +{adv}t" if adv else ""
    sf = (stale or {}).get(s.get("step"))
    stale_tag = f" STALE({sf['kind']},age={sf['age']})" if sf else ""
    if is_inert_gather(s):
        stale_tag += " INERT"
    return (f"{_tick_prefix(s.get('tick_before'))} {who} {s.get('action_name')}({_args_str(args)}) -> {s.get('action_result')}"
            f"{' valid=false' if s.get('action_valid') is False else ''}{advs}{stale_tag} [{lane_bits}]")


def render_events_llm(an):
    lines = []
    for e in an["events"]:
        tick = e["tick"] if e["tick"] is not None else 0
        lines.append(f"{_tick_prefix(tick, e['tick_end'])} {e['id']} {e['text']}")
    lines.append(f"{_tick_prefix(an['terminal_segment'][0].get('tick_before') if an['terminal_segment'] else an['survival'], an['survival'])} TERMINAL SEGMENT (last {len(an['terminal_segment'])} decision turns):")
    for s in an["terminal_segment"]:
        lines.append(render_step_line(s, an["stale_flags"]))
    td = an["terminal_dispatches"]
    if td:
        lines.append(f"{_tick_prefix(td[0].get('tick_before'), an['survival'])} LAST DISPATCHES (last {len(td)} dispatch turns incl. failed, may overlap the segment above):")
        for s in td:
            lines.append(render_step_line(s, an["stale_flags"]))
    return lines


def render_turn_use_llm(an, bins=10):
    lines = []
    max_ticks = an["max_ticks"] or an["last_tick"] or 1
    steps = an["decision_steps"]
    width = max_ticks / bins
    for b in range(bins):
        lo, hi = int(round(b * width)), int(round((b + 1) * width))
        if lo > an["survival"]:
            break
        sel = [s for s in steps if (s.get("tick_before") or 0) >= lo and (s.get("tick_before") or 0) < hi]
        c = Counter()
        per_agent = Counter()
        for s in sel:
            name = s.get("action_name")
            if name in DISPATCH_ACTIONS:
                c["dispatch"] += 1
                if not is_failure(s):
                    per_agent[s.get("agent_id")] += 1
            elif name == "observe":
                c["observe"] += 1
            elif name in CLOCK_ACTIONS:
                c[name] += 1
            elif name == "get_rules":
                c["get_rules"] += 1
            elif name in NO_TOOL_ROWS:
                c["no_tool"] += 1
            if is_failure(s):
                c["fail"] += 1
        bal = " ".join(f"A{a}:{n}" for a, n in sorted(per_agent.items()))
        lines.append(f"{_tick_prefix(lo, hi)} dispatch={c['dispatch']} observe={c['observe']} wait_for={c['wait_for']} "
                     f"advance_ticks={c['advance_ticks']} get_rules={c['get_rules']} no_tool={c['no_tool']} fail={c['fail']} | dispatch balance {bal or '-'}")
    # longest consecutive observe run
    best = None
    run = []
    for s in steps:
        if s.get("action_name") == "observe":
            run.append(s)
        else:
            if run and (best is None or len(run) > len(best)):
                best = run
            run = []
    if run and (best is None or len(run) > len(best)):
        best = run
    if best:
        lines.append(f"{_tick_prefix(best[0].get('tick_before'), best[-1].get('tick_after'))} longest consecutive observe run: {len(best)} turns, "
                     f"{(best[-1].get('tick_after') or 0) - (best[0].get('tick_before') or 0)} ticks")
    fr = max(an["fail_runs"], key=lambda r: r["n"], default=None)
    if fr and fr["n"] > 1:
        aid, name, args = fr["key"]
        lines.append(f"{_tick_prefix(fr['start'], fr['end'])} longest same-args repeated-failure run: A{aid} {name}({_args_str(_maybe_json(args) if isinstance(_maybe_json(args), dict) else {})}) x{fr['n']}")
    else:
        lines.append(f"{_tick_prefix(0)} no repeated same-args failure run")
    return lines


def render_summaries(an):
    lines = []
    for sm in an["summaries"]:
        tag = {"ok": "ok", "capped": "capped", "unavailable": "unavailable"}[sm.get("state", "ok")]
        ck = f" checkpoint_tick={sm['checkpoint_tick']}" if sm.get("checkpoint_tick") is not None else ""
        lines.append(f"{_tick_prefix(sm['tick'])} S.{sm['index']} compaction #{sm['index']} tokens_before={sm['tokens_before']}{ck} summary={tag} ({len(sm['text'])} chars verbatim below)")
        for ln in sm["text"].splitlines() or [""]:
            lines.append(f"{_tick_prefix(sm['tick'])} S.{sm['index']} | {ln}")
    if not lines:
        lines.append(f"{_tick_prefix(0)} no compactions")
    return lines


REASONING_MODES = ("pinned", "flag", "class", "first")


def select_reasoning(an):
    """Rows: (step, text, mode). Modes, from most to least protected:
    pinned (first 3 steps, E-linked, terminal segment), flag (self-correction
    vocabulary), class (commanded action class changed for that agent),
    first (everything else: first sentence only)."""
    if not an["reasoning"]:
        return []
    event_steps = {e["step"] for e in an["events"] if e["step"] is not None}
    term_steps = {s.get("step") for s in an["terminal_segment"]}
    prev_cmd = {}
    out = []
    for i, (s, text) in enumerate(an["reasoning"]):
        aid = s.get("agent_id")
        name = s.get("action_name")
        mode = "first"
        if isinstance(aid, int) and aid >= 0 and name in DISPATCH_ACTIONS:
            if prev_cmd.get(aid) is not None and prev_cmd[aid] != name:
                mode = "class"
            prev_cmd[aid] = name
        if REASONING_FLAG_RE.search(text):
            mode = "flag"
        if i < 3 or s.get("step") in event_steps or s.get("step") in term_steps:
            mode = "pinned"
        out.append((s, text, mode))
    return out


REASONING_ELIDE_HEAD = 1200
REASONING_ELIDE_TAIL = 400


def render_reasoning(rows, level=0):
    """level 0: everything per mode; 1: drop first-sentence lines; 2: also
    abridge class-change steps to one sentence; 3: also abridge flagged
    steps; 4: pinned texts longer than head+tail are elided in the middle
    (the sidecar always carries the full text). Pinned steps are otherwise
    verbatim."""
    lines = []
    n_verbatim = sum(1 for _, _, m in rows if m == "pinned" or (m == "flag" and level < 3) or (m == "class" and level < 2))
    # adaptive elision budget: the whole R section should land near the cap
    budget = max(400, int(4 * REASONING_TOKEN_CAP / max(1, n_verbatim)))
    e_head = min(REASONING_ELIDE_HEAD, max(300, int(budget * 0.75)))
    e_tail = min(REASONING_ELIDE_TAIL, max(100, int(budget * 0.25)))
    for s, text, mode in rows:
        aid = s.get("agent_id")
        who = f"A{aid}" if isinstance(aid, int) and aid >= 0 else "CTRL"
        head = f"{_tick_prefix(s.get('tick_before'))} R.{s.get('step')} {who} {s.get('action_name')} "
        verbatim = mode == "pinned" or (mode == "flag" and level < 3) or (mode == "class" and level < 2)
        if verbatim:
            shown = text
            tag = f"({mode}, verbatim)"
            if level >= 4 and len(text) > e_head + e_tail + 200:
                cut = len(text) - e_head - e_tail
                shown = (text[:e_head] + f"\n[... {cut} chars elided; full text in sidecar reasoning step {s.get('step')} ...]\n"
                         + text[-e_tail:])
                tag = f"({mode}, {len(text)} chars, middle elided)"
            body = shown.splitlines() or [""]
            lines.append(head + tag)
            for ln in body:
                lines.append(f"{_tick_prefix(s.get('tick_before'))} R.{s.get('step')} | {ln}")
        elif mode != "first" or level < 1:
            lines.append(head + f"({mode}) | " + _first_sentence(text))
    return lines


def steps_json(an):
    out = []
    for s in an["decision_steps"]:
        snap = s.get("buffer_snapshot") or {}
        out.append({"step": s.get("step"), "tick": s.get("tick_before"), "tick_after": s.get("tick_after"),
                    "agent": s.get("agent_id"), "control": not is_decision_turn(s),
                    "action": s.get("action_name"), "args": _json_args(s),
                    "result": s.get("action_result"), "valid": s.get("action_valid"),
                    "advanced_ticks": s.get("latency_advanced_ticks"),
                    "stale": an["stale_flags"].get(s.get("step")),
                    "inert_gather": is_inert_gather(s),
                    "interrupt": an["interrupts"].get(s.get("step")),
                    "buffers": {l: _snapshot_lane(snap, l).get("buffer") for l in LANES},
                    "integrity": snap.get("integrity")})
    return out


def header_lines_llm(an, cfg, row, manifest, unit_id, extra):
    h = an["header"]
    row = row or {}
    survival = an["survival"]
    prefix = _tick_prefix(0, survival)
    model = model_label(row, h, manifest)
    arm = arm_label(row, h, manifest)
    effort = row.get("reasoning_effort") or h.get("reasoning_effort") or "?"
    dec = [s for s in an["decision_steps"] if is_decision_turn(s)]
    n_dispatch = sum(1 for s in dec if s.get("action_name") in DISPATCH_ACTIONS and not is_failure(s))
    n_dispatch_all = sum(1 for s in dec if s.get("action_name") in DISPATCH_ACTIONS and s.get("action_valid") is not False)
    n_fail = sum(1 for s in dec if is_failure(s))
    n_obs = sum(1 for s in dec if s.get("action_name") == "observe")
    n_clock = sum(1 for s in dec if s.get("action_name") in CLOCK_ACTIONS)
    n_rules = sum(1 for s in an["decision_steps"] if s.get("action_name") == "get_rules")
    n_no_tool = sum(1 for s in an["decision_steps"] if s.get("action_name") in NO_TOOL_ROWS)
    n_comp = len(an["summaries"])
    n_capped = sum(1 for sm in an["summaries"] if sm.get("state") == "capped")
    n_unavail = sum(1 for sm in an["summaries"] if sm.get("state") == "unavailable")
    gap = row.get("realized_mean_gap")
    cv = row.get("realized_cv")
    deposits = "/".join(str(row.get(k, "?")) for k in ("deposits_by_2000", "deposits_by_4000", "deposits_by_8000", "deposits_total"))
    lines = [
        f"{prefix} unit_id={unit_id} model={model} condition={row.get('condition_id') or h.get('condition_id')} config={cfg['name'] or h.get('config')} arm={arm} effort={effort} seed={row.get('seed', h.get('seed'))}",
        f"{prefix} outcome={an['outcome']} survival={survival}/{an['max_ticks']} realized_gap={_f(gap, 2)} cv={_f(cv, 2)} "
        f"turns: decision={len(dec)} dispatch={n_dispatch} dispatch_all={n_dispatch_all} observe={n_obs} clock={n_clock} get_rules={n_rules} no_tool={n_no_tool} fail={n_fail}",
        f"{prefix} compactions={n_comp} (summary capped {n_capped}, unavailable {n_unavail}) deposits by 2000/4000/8000/final={deposits} cost_usd={_f(row.get('cost_usd'), 3)} "
        f"censored={row.get('censored')} infra_excluded={row.get('infra_excluded')}",
        f"{prefix} tick_compression={cfg['tick_compression']} gather={cfg['params'].get('gather_duration')} process={cfg['params'].get('process_duration')} speed={cfg['params'].get('movement_speed')} "
        f"slots={cfg['inventory_slots']} loop~{an['loop_len']}t lanes=" + " ".join(f"{LANE_ABBR[l]}:{_f(cfg['lanes'][l]['initial'], 0)}/{_f(cfg['lanes'][l]['max'], 0)}@{cfg['lanes'][l]['drain']}" for l in LANES),
    ]
    if cfg["disasters"]:
        lines.append(f"{prefix} disasters=" + "; ".join(f"{d['type']} routes={d['routes']} at t={d['tick']} for {d['duration']}t" for d in cfg["disasters"]))
    if cfg["thaw_rate"]:
        lines.append(f"{prefix} thaw_rate={cfg['thaw_rate']:.3g} (zones requiring thaw>=0.5: " + ",".join(f"Z{z}" for z, rs in sorted(cfg["zone_resources"].items()) if any(r["requires_thaw"] > 0 for r in rs)) + ")")
    lines.append(f"{prefix} digest_version={DIGEST_VERSION} est_tokens={extra.get('est_tokens', '?')} compressed={extra.get('compressed') or 'none'} warnings={len(an['warnings']) + len(extra.get('warnings', []))}")
    for w in an["warnings"] + extra.get("warnings", []):
        lines.append(f"{prefix} WARNING {w}")
    return lines


def assemble_llm_digest(an, cfg, row, manifest, unit_id, provenance) -> tuple[str, dict]:
    row = row or {}
    family = "nemotron" if "nemotron" in model_label(row, an["header"], manifest).lower() else (
        "latstress" if str(row.get("level") or cfg["name"] or "").lower().startswith("lat") else "default")
    lo, hi = TOKEN_TARGETS[family]
    reasoning_rows = select_reasoning(an)
    compressed = []

    r_level_notes = {1: "R first-sentence lines dropped", 2: "R class-change steps abridged to one sentence",
                     3: "R flagged steps abridged to one sentence",
                     4: "R long pinned texts middle-elided (full text in sidecar)"}

    def build(r_level, include_steps, bins):
        sections = []
        sections.append(("M", "BUFFER MILESTONES", render_milestones_llm(an, cfg)))
        sections.append(("T", "TRIP/CYCLE TABLE", render_cycles_llm(an, cfg)))
        sections.append(("E", "EVENT LOG", render_events_llm(an)))
        sections.append(("C", "CONTROLLER TURN USE", render_turn_use_llm(an, bins)))
        sections.append(("S", "COMPACTION SUMMARIES", render_summaries(an)))
        if reasoning_rows:
            sections.append(("R", "MODEL REASONING", render_reasoning(reasoning_rows, r_level)))
        if include_steps:
            sections.append(("X", "STEP LIST", [render_step_line(s, an["stale_flags"]) for s in an["decision_steps"]]))
        return sections

    def body_tokens(sections, letters=None):
        return est_tokens("\n".join("\n".join(ls) for k, _, ls in sections if letters is None or k in letters))

    r_level = 0
    while reasoning_rows and r_level < 4 and est_tokens("\n".join(render_reasoning(reasoning_rows, r_level))) > REASONING_TOKEN_CAP:
        r_level += 1
        compressed.append(r_level_notes[r_level])
    if reasoning_rows and est_tokens("\n".join(render_reasoning(reasoning_rows, r_level))) > REASONING_TOKEN_CAP:
        compressed.append("R still over cap: pinned (first 3, E-linked, terminal) steps kept by rule")
    include_steps = True
    bins = 10
    sections = build(r_level, include_steps, bins)
    if body_tokens(sections) > MD_STEP_LIST_TOKEN_CAP:
        include_steps = False
        compressed.append("X step list moved to sidecar")
        sections = build(r_level, include_steps, bins)
    # S and R are never the reason to shrink the analytic sections; judge the
    # core (M, T, E, C) against the family target when deciding on bin width.
    if body_tokens(sections, "MTEC") > hi:
        bins = 5
        compressed.append("C bins 10% -> 20%")
        sections = build(r_level, include_steps, bins)

    extra = {"compressed": "; ".join(compressed), "warnings": [], "est_tokens": 0}
    # the header quotes the digest's own token estimate; iterate to a fixed point
    for _ in range(4):
        hdr = header_lines_llm(an, cfg, row, manifest, unit_id, extra)
        md = render_markdown([("H", "HEADER", hdr)] + sections)
        if est_tokens(md) == extra["est_tokens"]:
            break
        extra["est_tokens"] = est_tokens(md)

    segment_ids = [c["id"] for aid in sorted(an["cycles"]) for c in an["cycles"][aid]] + [e["id"] for e in an["events"]]
    sidecar = {
        "digest_version": DIGEST_VERSION,
        "unit_id": unit_id,
        "kind": "llm",
        "family": family,
        "token_target": [lo, hi],
        "est_tokens": extra["est_tokens"],
        "compressed": compressed,
        "header": {"lines": hdr, "model": model_label(row, an["header"], manifest), "arm": arm_label(row, an["header"], manifest),
                   "outcome": an["outcome"], "survival_ticks": an["survival"], "max_ticks": an["max_ticks"],
                   "decision_turns": sum(1 for s in an["decision_steps"] if is_decision_turn(s)),
                   "model_turns": len(an["decision_steps"]),
                   "config": cfg["name"], "row": {k: row.get(k) for k in (
                       "batch_id", "condition_id", "controller", "level", "config", "cadence_arm", "seed", "attempt",
                       "outcome", "survival_ticks", "realized_mean_gap", "realized_cv", "decision_turns", "dispatch_turns",
                       "compaction_count", "compaction_summary_failures", "deposits_total", "cost_usd", "censored", "infra_excluded")}},
        "milestones": {"lines": [l for _, _, ls in sections if _ == "M" for l in ls],
                       "offline_intervals": an["offline_intervals"]},
        "cycles": {str(aid): [{k: v for k, v in c.items() if k != "turns"} | {"turns": dict(c["turns"])} for c in cs]
                   for aid, cs in an["cycles"].items()},
        "agent_summary": {str(k): v for k, v in an["agent_summary"].items()},
        "events": an["events"],
        "terminal_segment": [render_step_line(s, an["stale_flags"]) for s in an["terminal_segment"]],
        "terminal_dispatches": [render_step_line(s, an["stale_flags"]) for s in an["terminal_dispatches"]],
        "turn_use": {"lines": [l for k, _, ls in sections if k == "C" for l in ls], "bins": bins},
        "summaries": an["summaries"],
        "reasoning": [{"step": s.get("step"), "tick": s.get("tick_before"), "agent": s.get("agent_id"),
                       "action": s.get("action_name"), "mode": mode, "text": text} for s, text, mode in reasoning_rows],
        "steps": steps_json(an),
        "segment_ids": segment_ids,
        "warnings": an["warnings"],
        "provenance": provenance,
    }
    return md, sidecar


def render_markdown(sections) -> str:
    out = []
    for letter, name, lines in sections:
        out.append(f"## {letter}. {name}")
        out.extend(lines if lines else [f"{_tick_prefix(0)} (empty)"])
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


# ---------------------------------------------------------------------------
# scripted (log + bin)
# ---------------------------------------------------------------------------

STEP_RE = re.compile(r"^step=\s*(\d+)\s+tick=\s*(\d+)\s+agent=(\d+)\s+(\S+)\s+critical=(\w+)\((\d+)%\)\s+energy=(\d+)")
OBS_RE = re.compile(r"^OBS\s+tick=\s*(\d+)\s+agent=(\d+)\s+zone=(\d+)\s+pos=\(([-\d.]+),([-\d.]+)\)\s+energy=(\d+).*?T=(\d+)\s+P=(\d+)\s+B=(\d+)")


def parse_scripted_log(path) -> dict:
    steps, obs, meta = [], [], {}
    if path is None or not Path(path).is_file():
        return {"steps": steps, "obs": obs, "meta": meta, "found": False}
    with open_text(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            m = STEP_RE.match(line)
            if m:
                steps.append({"step": int(m.group(1)), "tick": int(m.group(2)), "agent": int(m.group(3)),
                              "action": m.group(4), "critical": m.group(5), "pct": int(m.group(6)),
                              "energy": int(m.group(7))})
                continue
            m = OBS_RE.match(line)
            if m:
                obs.append({"tick": int(m.group(1)), "agent": int(m.group(2)), "zone": int(m.group(3)),
                            "x": float(m.group(4)), "y": float(m.group(5)), "energy": int(m.group(6)),
                            "T": int(m.group(7)), "P": int(m.group(8)), "B": int(m.group(9))})
                continue
            if line.startswith("RESULT_JSON:"):
                try:
                    meta["result"] = json.loads(line[len("RESULT_JSON:"):].strip())
                except ValueError:
                    pass
            elif line.startswith("Realized gap mean/cv:"):
                meta["realized_gap_line"] = line
            elif line.startswith("Outcome:"):
                meta["outcome"] = line.split(":", 1)[1].strip()
            elif line.startswith("Survival ticks:"):
                meta["survival_ticks"] = int(line.split(":", 1)[1].strip())
            elif line.startswith("warn:"):
                meta.setdefault("warns", []).append(line)
    return {"steps": steps, "obs": obs, "meta": meta, "found": True}


def infer_zone(cfg, x, y, next_pos=None):
    """(zone_id or None, heading zone or None)."""
    rng = float(cfg["params"].get("interact_range", 10.0) or 10.0)
    best = None
    for zid, pos in cfg["zones"].items():
        d = _dist((x, y), pos)
        if best is None or d < best[0]:
            best = (d, zid)
    if best and best[0] <= rng:
        return best[1], None
    heading = None
    if next_pos is not None and (next_pos[0] != x or next_pos[1] != y):
        hb = None
        for zid, pos in cfg["zones"].items():
            d_now = _dist((x, y), pos)
            d_next = _dist(next_pos, pos)
            if d_next < d_now and (hb is None or d_next < hb[0]):
                hb = (d_next, zid)
        heading = hb[1] if hb else None
    return None, heading


def analyze_scripted(records, log, cfg, row=None) -> dict:
    row = row or {}
    recs = records
    max_ticks = cfg["max_ticks"] or row.get("max_ticks") or 0
    last_tick = recs[-1]["tick"] if recs else 0
    survival = row.get("survival_ticks") or log["meta"].get("survival_ticks") or last_tick
    outcome = row.get("outcome") or log["meta"].get("outcome") or ("win" if max_ticks and last_tick >= max_ticks else "loss")
    agents = sorted({a["agent_id"] for r in recs[:1] for a in r.get("per_agent", [])})
    # per-agent per-tick zone / action
    per_agent = {aid: [] for aid in agents}
    for i, r in enumerate(recs):
        nxt = recs[i + 1] if i + 1 < len(recs) else None
        for a in r.get("per_agent", []):
            aid = a["agent_id"]
            np_ = None
            if nxt:
                na = next((b for b in nxt.get("per_agent", []) if b["agent_id"] == aid), None)
                if na:
                    np_ = (na["position_x"], na["position_y"])
            zone, heading = infer_zone(cfg, a["position_x"], a["position_y"], np_)
            per_agent[aid].append({"tick": r["tick"], "zone": zone, "heading": heading,
                                   "action": a.get("action_type"), "energy": a.get("energy")})
    log_steps = log["steps"]
    deposits_by_agent = defaultdict(list)
    for st in log_steps:
        if st["action"] == "deposit":
            deposits_by_agent[st["agent"]].append(st["tick"])
    goods = [(r["tick"], r.get("goods_delivered_this_tick") or 0) for r in recs if r.get("goods_delivered_this_tick")]

    # cycles from zone transitions
    cycles = {}
    idle_spans = defaultdict(list)
    loop_len = service_loop_ticks(cfg) or 0
    idle_thresh = max(3, int(round(0.05 * loop_len))) if loop_len else 3
    for aid in agents:
        tl = per_agent[aid]
        cs = []
        c = None
        prev_zone = tl[0]["zone"] if tl else None
        prev_action = None
        gather_runs = 0
        process_runs = 0
        for i, e in enumerate(tl):
            z = e["zone"]
            act = e["action"]
            if act == "gather" and prev_action != "gather":
                if c is not None:
                    c["gathers"].append({"tick": e["tick"], "zone": z})
            if act == "process" and prev_action != "process" and c is not None:
                c["process"] += 1
            if prev_zone == 0 and z != 0 and c is None or (prev_zone == 0 and z != 0 and c is not None and c["return_tick"] is not None):
                if c is not None:
                    c["end"] = e["tick"]
                    cs.append(c)
                c = {"id": f"A{aid}.C{len(cs) + 1}", "agent": aid, "start": e["tick"], "hops": [], "arrivals": [],
                     "gathers": [], "return_tick": None, "arrive_home": None, "process": 0, "process_stalls": 0,
                     "deposits": [], "turns": Counter(), "retargets": [], "carry_units": None, "end": None, "idle": []}
            if c is not None:
                if z is not None and z != 0 and prev_zone != z:
                    c["arrivals"].append((e["tick"], z))
                    if not c["hops"] or c["hops"][-1][1] != z:
                        c["hops"].append((c["start"] if not c["hops"] else e["tick"], z))
                if z is None and e["heading"] == 0 and c["return_tick"] is None and (c["arrivals"]):
                    c["return_tick"] = e["tick"]
                if z == 0 and prev_zone != 0 and c["return_tick"] is not None and c["arrive_home"] is None:
                    c["arrive_home"] = e["tick"]
                if z == 0 and prev_zone != 0 and c["return_tick"] is None and c["arrivals"]:
                    c["return_tick"] = e["tick"]
                    c["arrive_home"] = e["tick"]
            # idle: noop in zone 0 for a long run
            prev_zone = z if z is not None else prev_zone
            prev_action = act
        if c is not None:
            c["end"] = last_tick
            cs.append(c)
        # deposits from the log, attributed by tick window
        for cyc in cs:
            for t in deposits_by_agent.get(aid, []):
                if cyc["start"] <= t <= (cyc["end"] or last_tick) and (cyc["arrive_home"] is None or t >= cyc["arrive_home"]):
                    cyc["deposits"].append({"tick": t, "lane": None, "before": None, "after": None, "slot": None})
        # idle spans: runs of noop in zone 0
        run_start = None
        for e in tl:
            if e["action"] == "noop" and e["zone"] == 0:
                if run_start is None:
                    run_start = e["tick"]
            else:
                if run_start is not None and e["tick"] - run_start >= idle_thresh:
                    idle_spans[aid].append((run_start, e["tick"]))
                    for cyc in cs:
                        if cyc["start"] <= run_start <= (cyc["end"] or last_tick):
                            cyc["idle"].append((run_start, e["tick"]))
                run_start = None
        cycles[aid] = cs

    # critical lane sequence from the log
    crit = [(st["tick"], st["critical"], st["pct"]) for st in log_steps]
    first_pct = {}
    for tick, lane, pct in crit:
        for thr in (25, 10, 0):
            if pct <= thr and (lane, thr) not in first_pct:
                first_pct[(lane, thr)] = tick
    health = [(r["tick"], r.get("base_health")) for r in recs]
    events = []
    # integrity decline runs
    run = None
    prev_h = None
    for tick, h in health:
        if h is None:
            continue
        if prev_h is not None and h < prev_h - 1e-9:
            if run is None:
                run = {"start": tick, "from": prev_h, "to": h, "end": tick}
            else:
                run["to"] = h
                run["end"] = tick
        elif run is not None:
            events.append({"tick": run["start"], "tick_end": run["end"], "kind": "integrity",
                           "text": f"integrity {_f(run['from'], 1)}->{_f(run['to'], 1)} (declining)", "step": None, "agent": None})
            run = None
        prev_h = h
    if run is not None:
        events.append({"tick": run["start"], "tick_end": run["end"], "kind": "integrity",
                       "text": f"integrity {_f(run['from'], 1)}->{_f(run['to'], 1)} (declining, until end)", "step": None, "agent": None})
    # lane at 0 percent (offline) from the log critical field
    off_lane_first = {}
    for tick, lane, pct in crit:
        if pct == 0 and lane not in off_lane_first:
            off_lane_first[lane] = tick
            doing = ", ".join(f"A{a} " + _scripted_where(per_agent[a], tick) for a in agents)
            events.append({"tick": tick, "tick_end": None, "kind": "offline",
                           "text": f"{lane} at 0% (offline) per controller critical= readout | agents: {doing}", "step": None, "agent": None})
    for d in cfg["disasters"]:
        if d["tick"] is not None and d["tick"] <= last_tick:
            events.append({"tick": d["tick"], "tick_end": (d["tick"] + (d["duration"] or 0)) if d["duration"] else None, "kind": "world",
                           "text": f"config disaster {d['type']} routes={d['routes']}", "step": None, "agent": None})
    dis_prev = set()
    for r in recs:
        cur_d = set(r.get("active_disasters") or [])
        for d in sorted(cur_d - dis_prev):
            events.append({"tick": r["tick"], "tick_end": None, "kind": "world", "text": f"active disaster {d}", "step": None, "agent": None})
        for d in sorted(dis_prev - cur_d):
            events.append({"tick": r["tick"], "tick_end": None, "kind": "world", "text": f"disaster ended {d}", "step": None, "agent": None})
        dis_prev = cur_d
    prev_routes = None
    prev_nodes = None
    for r in recs:
        tr = r.get("traversable_routes")
        if prev_routes is not None and tr != prev_routes:
            events.append({"tick": r["tick"], "tick_end": None, "kind": "world", "text": f"traversable_routes {prev_routes}->{tr}", "step": None, "agent": None})
        prev_routes = tr
        an_ = r.get("accessible_resource_nodes")
        if prev_nodes is not None and an_ != prev_nodes:
            events.append({"tick": r["tick"], "tick_end": None, "kind": "world", "text": f"accessible_resource_nodes {prev_nodes}->{an_}", "step": None, "agent": None})
        prev_nodes = an_
    for w in log["meta"].get("warns", []):
        events.append({"tick": 0, "tick_end": None, "kind": "control", "text": w, "step": None, "agent": None})
    events.append({"tick": last_tick, "tick_end": None, "kind": "terminal", "text": f"end of metrics log outcome={outcome}", "step": None, "agent": None})
    events.sort(key=lambda e: (e["tick"], e["kind"]))
    for i, e in enumerate(events, 1):
        e["id"] = f"E.{i}"

    # terminal segment: last log steps
    n_term = TERMINAL_LOSS_TURNS if outcome == "loss" else TERMINAL_WIN_TURNS
    terminal_segment = log_steps[-n_term:]

    agent_summary = {}
    for aid in agents:
        cs = cycles[aid]
        lens = [c["end"] - c["start"] for c in cs if c["end"] is not None]
        slots = Counter(len(c["gathers"]) for c in cs)
        lane_mix = Counter(zone_lane_label(cfg, g["zone"]) for c in cs for g in c["gathers"])
        idle_total = sum(b - a for a, b in idle_spans.get(aid, []))
        agent_summary[aid] = {"cycles": len(cs), "slots_dist": dict(sorted(slots.items())), "lane_mix": dict(lane_mix),
                              "mean_cycle": statistics.mean(lens) if lens else None, "idle_ticks": idle_total,
                              "idle_fraction": idle_total / survival if survival else None,
                              "turns": dict(Counter(st["action"] for st in log_steps if st["agent"] == aid))}
    return {"records": recs, "log": log, "max_ticks": max_ticks, "survival": survival, "outcome": outcome,
            "last_tick": last_tick, "agents": agents, "per_agent": per_agent, "cycles": cycles,
            "idle_spans": dict(idle_spans), "events": events, "crit": crit, "first_pct": first_pct,
            "health": health, "goods": goods, "terminal_segment": terminal_segment, "agent_summary": agent_summary,
            "loop_len": loop_len, "idle_thresh": idle_thresh, "off_lane_first": off_lane_first, "warnings": []}


def _scripted_where(tl, tick):
    e = None
    for x in tl:
        if x["tick"] <= tick:
            e = x
        else:
            break
    if e is None:
        return "?"
    loc = f"Z{e['zone']}" if e["zone"] is not None else f"route>Z{e['heading']}"
    return f"{loc} {e['action']}"


def render_milestones_scripted(an, cfg):
    lines = []
    obs = an["log"]["obs"]
    health = an["health"]
    for t in _milestone_ticks(an["max_ticks"], an["survival"]):
        h = next((hh for tt, hh in reversed(health) if tt <= t), health[0][1] if health else None)
        o = min(obs, key=lambda x: abs(x["tick"] - t), default=None) if obs else None
        buf = f"T={o['T']} P={o['P']} B={o['B']} (OBS t={o['tick']})" if o and abs(o["tick"] - t) <= 300 else "buffers n/a"
        lines.append(f"{_tick_prefix(t)} {int(round(100 * t / an['max_ticks']))}% {buf} I={_f(h, 1)}")
    for (lane, thr), tick in sorted(an["first_pct"].items(), key=lambda kv: kv[1]):
        lines.append(f"{_tick_prefix(tick)} {lane} first <= {thr}% (controller critical= readout)")
    first_drop = next(((t, h) for t, h in health if h is not None and h < 100), None)
    floor = min(((h, t) for t, h in health if h is not None), default=(None, None))
    if first_drop:
        lines.append(f"{_tick_prefix(first_drop[0])} integrity first < 100 ({_f(first_drop[1], 2)})")
    if floor[0] is not None:
        lines.append(f"{_tick_prefix(floor[1])} integrity floor {_f(floor[0], 2)}")
    if an["outcome"] == "loss":
        last_crit = an["crit"][-1] if an["crit"] else None
        kl = f"{last_crit[1]} ({last_crit[2]}% at t={last_crit[0]})" if last_crit else "unknown"
        lines.append(f"{_tick_prefix(an['survival'])} DEATH killing lane (last critical readout): {kl}")
    else:
        lines.append(f"{_tick_prefix(an['survival'])} horizon reached ({an['outcome']})")
    return lines


def render_cycles_scripted(an, cfg):
    lines = []
    for aid in an["agents"]:
        for c in an["cycles"][aid]:
            hops = ">".join(f"Z{z}" for _, z in c["hops"])
            seg = f"Z0>{hops}" if hops else "Z0>?"
            arr = c["arrivals"][0][0] if c["arrivals"] else None
            seg += f" {arr - c['start']}t" if arr is not None else " ?t"
            parts = [seg]
            if c["gathers"]:
                zl = Counter(f"Z{g['zone']}({zone_lane_label(cfg, g['zone'])})" for g in c["gathers"])
                parts.append(f"gather x{len(c['gathers'])} " + " ".join(f"{k}x{v}" if v > 1 else k for k, v in zl.items()))
            else:
                parts.append("ABORTED no gather")
            if c["return_tick"] is not None:
                parts.append(f">Z0 {c['arrive_home'] - c['return_tick']}t" if c["arrive_home"] is not None else ">Z0 ?t")
            if c["process"]:
                parts.append(f"process x{c['process']}")
            if c["deposits"]:
                parts.append(f"deposit x{len(c['deposits'])}")
            if c["idle"]:
                total = sum(b - a for a, b in c["idle"])
                long_thr = max(an["idle_thresh"], 20, int(round(0.5 * (an["loop_len"] or 0))))
                longs = [(a, b) for a, b in c["idle"] if b - a >= long_thr]
                parts.append(f"idle {total}t in {len(c['idle'])} spans"
                             + (" (long: " + ",".join(f"t={a}-{b}" for a, b in longs) + ")" if longs else ""))
            lines.append(f"{_tick_prefix(c['start'], c['end'])} {c['id']} " + " | ".join(parts))
        sm = an["agent_summary"][aid]
        lines.append(f"{_tick_prefix(0, an['survival'])} A{aid} SUMMARY cycles={sm['cycles']} gathers/trip={sm['slots_dist']} zone_lanes={sm['lane_mix']} "
                     f"mean_cycle={_f(sm['mean_cycle'], 0)}t idle={sm['idle_ticks']}t ({_f(100 * (sm['idle_fraction'] or 0), 1)}%; noop-at-Z0 runs >= {an['idle_thresh']}t of loop {an['loop_len']}t) log_steps={sm['turns']}")
    return lines


def render_events_scripted(an):
    lines = [f"{_tick_prefix(e['tick'], e['tick_end'])} {e['id']} {e['text']}" for e in an["events"]]
    ts = an["terminal_segment"]
    lines.append(f"{_tick_prefix(ts[0]['tick'] if ts else an['survival'], an['survival'])} TERMINAL SEGMENT (last {len(ts)} logged steps):")
    for st in ts:
        lines.append(f"{_tick_prefix(st['tick'])} A{st['agent']} {st['action']} critical={st['critical']}({st['pct']}%) energy={st['energy']}")
    return lines


def render_turn_use_scripted(an, bins=10):
    lines = []
    max_ticks = an["max_ticks"] or an["last_tick"] or 1
    width = max_ticks / bins
    steps = an["log"]["steps"]
    for b in range(bins):
        lo, hi = int(round(b * width)), int(round((b + 1) * width))
        if lo > an["survival"]:
            break
        sel = [s for s in steps if lo <= s["tick"] < hi]
        per_agent = Counter(s["agent"] for s in sel)
        acts = Counter(s["action"] for s in sel)
        # dispatches from the bin: action transitions
        trans = 0
        for aid in an["agents"]:
            prev = None
            for e in an["per_agent"][aid]:
                if lo <= e["tick"] < hi:
                    if prev is not None and e["action"] != prev and e["action"] != "noop":
                        trans += 1
                    prev = e["action"]
        lines.append(f"{_tick_prefix(lo, hi)} log_steps={len(sel)} {dict(acts)} bin_action_starts={trans} | per-agent " + " ".join(f"A{a}:{n}" for a, n in sorted(per_agent.items())))
    # critical lane sequence flips per 1000 ticks
    flips = Counter()
    prev = None
    for tick, lane, pct in an["crit"]:
        if prev is not None and lane != prev:
            flips[tick // 1000] += 1
        prev = lane
    lines.append(f"{_tick_prefix(0, an['survival'])} critical-lane priority flips per 1000 ticks: " + " ".join(f"{k * 1000}:{v}" for k, v in sorted(flips.items())) if flips else f"{_tick_prefix(0, an['survival'])} no critical-lane priority flips")
    # gathers whose zone lane did not match the critical lane at dispatch time
    mism = 0
    tot = 0
    for st in an["log"]["steps"]:
        if st["action"] != "gather":
            continue
        where = _scripted_where(an["per_agent"].get(st["agent"], []), st["tick"])
        m = re.match(r"Z(\d+)", where)
        if not m:
            continue
        zone = int(m.group(1))
        tot += 1
        lanes = {r["lane"] for r in an["cycles"] and [] or []}
        cfg_lanes = an.get("zone_lanes", {}).get(zone)
        if cfg_lanes is not None and st["critical"] not in cfg_lanes:
            mism += 1
    lines.append(f"{_tick_prefix(0, an['survival'])} gathers in a zone not serving the critical lane at dispatch: {mism}/{tot}")
    return lines


def assemble_scripted_digest(an, cfg, row, unit_id, provenance) -> tuple[str, dict]:
    row = row or {}
    an["zone_lanes"] = {z: {r["lane"] for r in rs if r["lane"]} for z, rs in cfg["zone_resources"].items()}
    prefix = _tick_prefix(0, an["survival"])
    res = an["log"]["meta"].get("result") or {}
    gate = res.get("gate") or {}
    k = row.get("cadence_arm") or (f"k{res.get('action_interval_ticks')}" if res.get("action_interval_ticks") is not None else "?")
    hdr = [
        f"{prefix} unit_id={unit_id} controller={row.get('controller') or res.get('agent')} condition={row.get('condition_id')} config={cfg['name']} arm={k} K={res.get('action_interval_ticks', '?')} jitter_cv={res.get('action_interval_jitter_cv', '?')} seed={row.get('seed', res.get('seed'))}",
        f"{prefix} outcome={an['outcome']} survival={an['survival']}/{an['max_ticks']} realized_gap={_f(row.get('realized_mean_gap', gate.get('realized_mean_gap')), 2)} cv={_f(row.get('realized_cv', gate.get('realized_cv')), 2)} dispatches={row.get('realized_dispatch_count', gate.get('realized_dispatch_count'))} log_steps={len(an['log']['steps'])} deposits(bin)={sum(n for _, n in an['goods'])}",
        f"{prefix} tick_compression={cfg['tick_compression']} gather={cfg['params'].get('gather_duration')} process={cfg['params'].get('process_duration')} speed={cfg['params'].get('movement_speed')} slots={cfg['inventory_slots']} loop~{an['loop_len']}t lanes=" + " ".join(f"{LANE_ABBR[l]}:{_f(cfg['lanes'][l]['initial'], 0)}/{_f(cfg['lanes'][l]['max'], 0)}@{cfg['lanes'][l]['drain']}" for l in LANES),
        f"{prefix} zone inference: within interact_range {cfg['params'].get('interact_range', 10)} of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout",
    ]
    sections = [
        ("M", "BUFFER MILESTONES", render_milestones_scripted(an, cfg)),
        ("T", "TRIP/CYCLE TABLE", render_cycles_scripted(an, cfg)),
        ("E", "EVENT LOG", render_events_scripted(an)),
        ("C", "CONTROLLER TURN USE", render_turn_use_scripted(an)),
        ("S", "COMPACTION SUMMARIES", [f"{_tick_prefix(0)} n/a (scripted controller)"]),
    ]
    steps_lines = [f"{_tick_prefix(st['tick'])} A{st['agent']} {st['action']} critical={st['critical']}({st['pct']}%) energy={st['energy']}" for st in an["log"]["steps"]]
    body = "\n".join("\n".join(ls) for _, _, ls in sections)
    compressed = []
    if est_tokens(body + "\n".join(steps_lines)) <= MD_STEP_LIST_TOKEN_CAP:
        sections.append(("X", "STEP LIST", steps_lines))
    else:
        compressed.append("X step list moved to sidecar")
    tokens = 0
    for _ in range(4):
        md = render_markdown([("H", "HEADER", hdr + [f"{prefix} digest_version={DIGEST_VERSION} est_tokens={tokens} compressed={'; '.join(compressed) or 'none'}"])] + sections)
        if est_tokens(md) == tokens:
            break
        tokens = est_tokens(md)
    hdr.append(f"{prefix} digest_version={DIGEST_VERSION} est_tokens={tokens} compressed={'; '.join(compressed) or 'none'}")
    segment_ids = [c["id"] for aid in an["agents"] for c in an["cycles"][aid]] + [e["id"] for e in an["events"]]
    sidecar = {
        "digest_version": DIGEST_VERSION, "unit_id": unit_id, "kind": "scripted", "est_tokens": est_tokens(md),
        "compressed": compressed,
        "header": {"lines": hdr, "outcome": an["outcome"], "survival_ticks": an["survival"], "max_ticks": an["max_ticks"],
                   "config": cfg["name"], "row": {k: row.get(k) for k in ("batch_id", "condition_id", "controller", "level", "config", "cadence_arm", "seed", "attempt", "outcome", "survival_ticks", "realized_mean_gap", "realized_cv", "realized_dispatch_count")}},
        "milestones": {"lines": sections[0][2], "first_pct": {f"{l}:{t}": tick for (l, t), tick in an["first_pct"].items()}, "first_offline_lane": _first_offline_lane(an)},
        "cycles": {str(aid): [{k: v for k, v in c.items() if k != "turns"} for c in cs] for aid, cs in an["cycles"].items()},
        "agent_summary": {str(k): v for k, v in an["agent_summary"].items()},
        "events": an["events"],
        "terminal_segment": [ln for ln in sections[2][2] if "TERMINAL" not in ln][-len(an["terminal_segment"]):],
        "turn_use": {"lines": sections[3][2]},
        "summaries": [],
        "reasoning": [],
        "steps": an["log"]["steps"],
        "deposits_by_tick": {str(t): sum(n for tt, n in an["goods"] if tt <= t) for t in (2000, 4000, 8000, an["max_ticks"] or an["last_tick"])},
        "segment_ids": segment_ids,
        "warnings": an["warnings"],
        "provenance": provenance,
    }
    return md, sidecar


def _first_offline_lane(an):
    if not an["off_lane_first"]:
        return None
    return min(an["off_lane_first"].items(), key=lambda kv: kv[1])[0]


# ---------------------------------------------------------------------------
# episode entry points
# ---------------------------------------------------------------------------

def provenance_for(inputs: dict, repo_root: Path) -> dict:
    shas = {k: sha256_file(v) if v else None for k, v in inputs.items()}
    combined = hashlib.sha256()
    for k in sorted(shas):
        combined.update(f"{k}={shas[k]}\n".encode())
    combined.update(f"digest_version={DIGEST_VERSION}\n".encode())
    return {"inputs": {k: (str(v) if v else None) for k, v in inputs.items()}, "sha256": shas,
            "input_sha": combined.hexdigest(), "digest_version": DIGEST_VERSION,
            "generator_commit": _git_commit(repo_root)}


def digest_llm_episode(trace_path, config_path, row=None, manifest=None, bin_path=None, log_path=None,
                       unit_id=None, repo_root=None) -> tuple[str, dict]:
    repo_root = repo_root or _HERE.parent.parent
    rows = load_trace(Path(trace_path))
    header = rows[0] if rows and rows[0].get("record_type") == "episode_header" else {}
    cfg = load_config(config_path) if config_path else _empty_config((row or {}).get("max_ticks") or 0)
    if not cfg["max_ticks"]:
        cfg["max_ticks"] = (row or {}).get("max_ticks") or 0
    an = analyze_llm_trace(rows, cfg, row=row, manifest=manifest)
    if header.get("config_sha256") and (row or {}).get("config_sha256") and header["config_sha256"] != row["config_sha256"]:
        an["warnings"].append("config_sha256 differs between trace header and summary row")
    if row and row.get("survival_ticks") is not None and an["last_tick"] and abs(int(row["survival_ticks"]) - int(an["last_tick"])) > 2:
        an["warnings"].append(f"summary survival_ticks={row['survival_ticks']} vs trace last tick={an['last_tick']}")
    if row and row.get("compaction_count") is not None and int(row["compaction_count"]) != len(an["summaries"]):
        an["warnings"].append(f"summary compaction_count={row['compaction_count']} vs trace compactions={len(an['summaries'])}")
    unit_id = unit_id or (unit_id_for(row) if row else Path(trace_path).stem)
    prov = provenance_for({"trace": trace_path, "bin": bin_path, "log": log_path, "config": config_path}, repo_root)
    return assemble_llm_digest(an, cfg, row, manifest, unit_id, prov)


def digest_scripted_episode(log_path, bin_path, config_path, row=None, unit_id=None, repo_root=None,
                            records=None) -> tuple[str, dict, dict]:
    repo_root = repo_root or _HERE.parent.parent
    cfg = load_config(config_path) if config_path else _empty_config((row or {}).get("max_ticks") or 0)
    log = parse_scripted_log(log_path)
    recs = records if records is not None else (list(read_records(bin_path)) if bin_path and Path(bin_path).is_file() else [])
    an = analyze_scripted(recs, log, cfg, row=row)
    if not log["found"]:
        an["warnings"].append("log missing: cycles lack deposit attribution and critical= readouts")
    if not recs:
        an["warnings"].append("metrics bin missing or empty")
    unit_id = unit_id or (unit_id_for(row) if row else Path(bin_path or log_path).stem)
    prov = provenance_for({"trace": None, "bin": bin_path, "log": log_path, "config": config_path}, repo_root)
    md, side = assemble_scripted_digest(an, cfg, row, unit_id, prov)
    return md, side, an


# ---------------------------------------------------------------------------
# corpus walking
# ---------------------------------------------------------------------------

def iter_summary_files(corpus: Path):
    return sorted(p for p in corpus.rglob("summary.jsonl"))


def read_jsonl(path):
    out = []
    with open_text(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def resolve_inputs(base: Path, row: dict) -> dict:
    cond = str(row.get("condition_id"))
    slug = slug_for(row)
    trace = base / cond / "traces" / f"{slug}.jsonl"
    trace = resolve_trace(trace)
    return {
        "trace": trace if trace.is_file() else None,
        "log": (base / cond / "logs" / f"{slug}.log") if (base / cond / "logs" / f"{slug}.log").is_file() else None,
        "bin": (base / cond / "metrics" / f"{slug}.bin") if (base / cond / "metrics" / f"{slug}.bin").is_file() else None,
    }


def is_scripted_row(row: dict, manifest: dict | None) -> bool:
    if row.get("stratum"):
        return row["stratum"] == "scripted"
    ctrl = row.get("controller")
    if manifest:
        if ctrl in ((manifest.get("controllers") or {}).get("scripted") or []):
            return True
        if ctrl in ((manifest.get("controllers") or {}).get("llm") or {}):
            return False
    return row.get("served_model") is None and ctrl in ("heuristic", "dp_replay", "specialization")


def batch_name(summary_path: Path, corpus: Path) -> str:
    rel = summary_path.parent.relative_to(corpus)
    parts = rel.parts
    return parts[1] if len(parts) >= 2 else (parts[0] if parts else "batch")


def _load_manifest(base: Path):
    p = base / "manifest.json"
    if p.is_file():
        try:
            return json.loads(p.read_text())
        except ValueError:
            return None
    return None


def _write_digest(out_dir: Path, batch: str, row: dict, md: str, side: dict):
    d = out_dir / batch / str(row.get("condition_id"))
    d.mkdir(parents=True, exist_ok=True)
    slug = slug_for(row)
    md_path = d / f"{slug}.digest.md"
    js_path = d / f"{slug}.digest.json"
    md_path.write_text(md, encoding="utf-8")
    js_path.write_text(json.dumps(side, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return md_path, js_path


def _existing_sha(js_path: Path):
    if not js_path.is_file():
        return None
    try:
        return json.loads(js_path.read_text()).get("provenance", {}).get("input_sha")
    except ValueError:
        return None


def process_unit(task: dict) -> dict:
    """Build one digest; returns a manifest line. Module-level for multiprocessing."""
    row = task["row"]
    out_dir = Path(task["out"])
    batch = task["batch"]
    repo_root = Path(task["repo_root"])
    unit_id = unit_id_for(row, batch)
    inputs = {k: (Path(v) if v else None) for k, v in task["inputs"].items()}
    config_path = find_config_path(row.get("config"), repo_root)
    warnings = []
    entry = {"unit_id": unit_id, "batch": batch, "condition_id": row.get("condition_id"), "kind": task["kind"],
             "inputs_found": {k: str(v) for k, v in inputs.items() if v}, "inputs_missing": [k for k, v in inputs.items() if not v],
             "config": str(config_path) if config_path else None}
    if config_path is None:
        warnings.append(f"config not found: {row.get('config')}")
    slug = slug_for(row)
    js_path = out_dir / batch / str(row.get("condition_id")) / f"{slug}.digest.json"
    prov = provenance_for({"trace": inputs.get("trace"), "bin": inputs.get("bin"), "log": inputs.get("log"), "config": config_path}, repo_root)
    if not task.get("force") and _existing_sha(js_path) == prov["input_sha"]:
        entry.update({"status": "skipped", "md": str(js_path.with_suffix("").with_suffix(".md")), "json": str(js_path)})
        return entry
    try:
        if task["kind"] == "llm":
            if inputs.get("trace") is None:
                entry.update({"status": "missing_trace", "warnings": warnings + ["trace missing"]})
                return entry
            md, side = digest_llm_episode(inputs["trace"], config_path, row=row, manifest=task.get("manifest"),
                                          bin_path=inputs.get("bin"), log_path=inputs.get("log"), unit_id=unit_id, repo_root=repo_root)
        else:
            if inputs.get("bin") is None and inputs.get("log") is None:
                entry.update({"status": "missing_inputs", "warnings": warnings + ["bin and log missing"]})
                return entry
            md, side, _ = digest_scripted_episode(inputs.get("log"), inputs.get("bin"), config_path, row=row, unit_id=unit_id, repo_root=repo_root)
    except Exception as exc:  # noqa: BLE001 - report and continue the batch
        entry.update({"status": "error", "error": f"{type(exc).__name__}: {exc}", "warnings": warnings})
        return entry
    side["warnings"] = list(side.get("warnings", [])) + warnings
    md_path, js_path = _write_digest(out_dir, batch, row, md, side)
    entry.update({"status": "built", "md": str(md_path), "json": str(js_path), "md_bytes": len(md.encode()),
                  "censored": row.get("censored"), "infra_excluded": row.get("infra_excluded"),
                  "est_tokens": side["est_tokens"], "sections": re.findall(r"^## ([A-Z])\.", md, re.M),
                  "compressed": side.get("compressed"), "warnings": warnings + list(side.get("warnings", [])),
                  "outcome": side["header"].get("outcome"), "survival_ticks": side["header"].get("survival_ticks"),
                  "input_sha": side["provenance"]["input_sha"]})
    return entry


def _median(vals):
    vals = [v for v in vals if v is not None]
    return statistics.median(vals) if vals else None


def scripted_cell_selection(rows):
    """min / median / max survival rows of a condition cell."""
    rows = sorted(rows, key=lambda r: (r.get("survival_ticks") or 0, r.get("seed") or 0))
    if not rows:
        return []
    picks = {id(rows[0]), id(rows[len(rows) // 2]), id(rows[-1])}
    return [r for r in rows if id(r) in picks]


def build_cell_aggregate(base: Path, batch: str, cond: str, rows: list, out_dir: Path, repo_root: Path) -> dict:
    config_path = find_config_path(rows[0].get("config"), repo_root)
    per_seed = []
    for row in sorted(rows, key=lambda r: (r.get("seed") or 0, r.get("attempt") or 0)):
        inputs = resolve_inputs(base, row)
        if inputs["bin"] is None and inputs["log"] is None:
            continue
        try:
            _, side, an = digest_scripted_episode(inputs["log"], inputs["bin"], config_path, row=row, unit_id=unit_id_for(row, batch), repo_root=repo_root)
        except Exception as exc:  # noqa: BLE001
            per_seed.append({"seed": row.get("seed"), "error": f"{type(exc).__name__}: {exc}"})
            continue
        lens = [c["end"] - c["start"] for cs in an["cycles"].values() for c in cs if c["end"] is not None]
        idle = sum(v["idle_ticks"] for v in an["agent_summary"].values())
        per_seed.append({"seed": row.get("seed"), "survival": an["survival"], "outcome": an["outcome"],
                         "first_offline_lane": _first_offline_lane(an), "deposits_by_tick": side["deposits_by_tick"],
                         "cycle_len_median": _median(lens), "idle_fraction": (idle / an["survival"]) if an["survival"] else None})
    ok = [p for p in per_seed if "error" not in p]
    surv = sorted(p["survival"] for p in ok)
    lane_hist = Counter(p["first_offline_lane"] or "none" for p in ok)
    dep_keys = sorted({k for p in ok for k in p["deposits_by_tick"]}, key=int)
    dep_med = {k: _median([p["deposits_by_tick"].get(k) for p in ok]) for k in dep_keys}
    horizon = max((p.get("survival") or 0) for p in ok) if ok else 0
    prefix = _tick_prefix(0, horizon)
    lines = [
        f"{prefix} cell={batch}/{cond} seeds={len(ok)} errors={len(per_seed) - len(ok)} config={rows[0].get('config')}",
        f"{prefix} survival min/p25/median/p75/max=" + "/".join(str(_pct(surv, f)) for f in (0.0, 0.25, 0.5, 0.75, 1.0)) if surv else f"{prefix} no seeds",
        f"{prefix} wins={sum(1 for p in ok if p['outcome'] == 'win')} losses={sum(1 for p in ok if p['outcome'] != 'win')}",
        f"{prefix} first-offline-lane histogram: " + " ".join(f"{k}:{v}" for k, v in sorted(lane_hist.items())),
        f"{prefix} deposits-by-tick median: " + " ".join(f"{k}:{_f(v, 1)}" for k, v in dep_med.items()),
        f"{prefix} cycle-length median (median of per-seed medians): {_f(_median([p['cycle_len_median'] for p in ok]), 0)}t",
        f"{prefix} idle fraction median: {_f(_median([p['idle_fraction'] for p in ok]), 3)}",
    ]
    for p in sorted(ok, key=lambda p: (p["survival"], p["seed"])):
        lines.append(f"{_tick_prefix(0, p['survival'])} seed={p['seed']} outcome={p['outcome']} first_offline={p['first_offline_lane']} "
                     f"deposits={p['deposits_by_tick']} cycle_med={_f(p['cycle_len_median'], 0)} idle={_f(p['idle_fraction'], 3)}")
    for p in per_seed:
        if "error" in p:
            lines.append(f"{prefix} seed={p['seed']} ERROR {p['error']}")
    md = render_markdown([("A", "CELL AGGREGATE", lines)])
    d = out_dir / batch / cond
    d.mkdir(parents=True, exist_ok=True)
    (d / "_cell.digest.md").write_text(md, encoding="utf-8")
    side = {"digest_version": DIGEST_VERSION, "cell": f"{batch}/{cond}", "per_seed": per_seed, "survival": surv,
            "first_offline_lane_hist": dict(lane_hist), "deposits_by_tick_median": dep_med}
    (d / "_cell.digest.json").write_text(json.dumps(side, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return {"unit_id": f"{batch}/{cond}/_cell", "kind": "scripted_cell", "status": "built", "md": str(d / "_cell.digest.md"),
            "json": str(d / "_cell.digest.json"), "seeds": len(ok), "est_tokens": est_tokens(md)}


def cmd_build(args) -> int:
    corpus = Path(args.corpus).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    repo_root = Path(args.repo_root).resolve() if args.repo_root else _HERE.parent.parent
    tasks = []
    cell_tasks = []
    for sp in iter_summary_files(corpus):
        base = sp.parent
        rows = read_jsonl(sp)
        manifest = _load_manifest(base)
        batch = (rows[0].get("batch_id") if rows and rows[0].get("batch_id") else batch_name(sp, corpus))
        by_cell = defaultdict(list)
        for row in rows:
            scripted = is_scripted_row(row, manifest)
            if scripted != bool(args.scripted):
                continue
            unit_id = unit_id_for(row, batch)
            if args.include_glob and not any(fnmatch.fnmatch(unit_id, g) for g in args.include_glob):
                continue
            by_cell[str(row.get("condition_id"))].append(row)
        for cond, crows in sorted(by_cell.items()):
            selected = scripted_cell_selection(crows) if args.scripted else crows
            if args.scripted:
                cell_tasks.append((base, batch, cond, crows))
            for row in selected:
                tasks.append({"row": row, "out": str(out_dir), "batch": batch, "repo_root": str(repo_root),
                              "inputs": {k: (str(v) if v else None) for k, v in resolve_inputs(base, row).items()},
                              "kind": "scripted" if args.scripted else "llm", "manifest": manifest, "force": args.force})
    tasks.sort(key=lambda t: unit_id_for(t["row"], t["batch"]))
    if args.limit:
        tasks = tasks[: args.limit]
    results = []
    if args.jobs and args.jobs > 1 and len(tasks) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(args.jobs) as pool:
            for entry in pool.imap(process_unit, tasks):
                results.append(entry)
                _progress(entry)
    else:
        for t in tasks:
            entry = process_unit(t)
            results.append(entry)
            _progress(entry)
    for base, batch, cond, crows in cell_tasks:
        entry = build_cell_aggregate(base, batch, cond, crows, out_dir, repo_root)
        results.append(entry)
        _progress(entry)
    with (out_dir / "digest_manifest.jsonl").open("a", encoding="utf-8") as fh:
        for entry in results:
            fh.write(json.dumps(entry, sort_keys=True, default=str) + "\n")
    counts = Counter(e["status"] for e in results)
    print(f"digests: {dict(counts)} -> {out_dir}")
    return 0


def _progress(entry):
    status = entry.get("status")
    extra = entry.get("error") or (f"{entry.get('est_tokens')} tok" if entry.get("est_tokens") else "")
    print(f"[{status}] {entry.get('unit_id')} {extra}", file=sys.stderr)


def cmd_one(args) -> int:
    repo_root = Path(args.repo_root).resolve() if args.repo_root else _HERE.parent.parent
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    row = None
    manifest = None
    if args.summary:
        for r in read_jsonl(args.summary):
            if args.trace and slug_for(r) in Path(args.trace).name:
                row = r
                break
            if not args.trace and (args.bin or args.log) and slug_for(r) in Path(args.bin or args.log).name:
                row = r
                break
    if args.manifest and Path(args.manifest).is_file():
        manifest = json.loads(Path(args.manifest).read_text())
    config_path = find_config_path(args.config, repo_root) if args.config else (find_config_path(row.get("config"), repo_root) if row else None)
    if args.trace:
        md, side = digest_llm_episode(args.trace, config_path, row=row, manifest=manifest, bin_path=args.bin, log_path=args.log, repo_root=repo_root)
        stem = Path(args.trace).name.replace(".jsonl.gz", "").replace(".jsonl", "")
    else:
        md, side, _ = digest_scripted_episode(args.log, args.bin, config_path, row=row, repo_root=repo_root)
        stem = Path(args.bin or args.log).stem
    (out_dir / f"{stem}.digest.md").write_text(md, encoding="utf-8")
    (out_dir / f"{stem}.digest.json").write_text(json.dumps(side, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(f"wrote {out_dir / (stem + '.digest.md')} ({side['est_tokens']} tokens est.)")
    return 0


def cmd_check(args) -> int:
    out_dir = Path(args.out).resolve()
    drift = 0
    total = 0
    for js in sorted(out_dir.rglob("*.digest.json")):
        if js.name.startswith("_cell"):
            continue
        total += 1
        try:
            side = json.loads(js.read_text())
        except ValueError:
            print(f"UNREADABLE {js}")
            drift += 1
            continue
        prov = side.get("provenance") or {}
        inputs = {k: (Path(v) if v else None) for k, v in (prov.get("inputs") or {}).items()}
        now = provenance_for(inputs, _HERE.parent.parent)
        if now["input_sha"] != prov.get("input_sha"):
            drift += 1
            changed = [k for k in now["sha256"] if now["sha256"][k] != (prov.get("sha256") or {}).get(k)]
            print(f"DRIFT {side.get('unit_id')} changed={changed}")
    print(f"checked {total} digests, {drift} drifted")
    return 1 if drift else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="digest every episode under a corpus mirror")
    b.add_argument("--corpus", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--include-glob", action="append", default=[], help="unit_id glob (repeatable)")
    b.add_argument("--jobs", type=int, default=1)
    b.add_argument("--scripted", action="store_true", help="scripted rows (log+bin); 3 seeds per cell + cell aggregate")
    b.add_argument("--force", action="store_true")
    b.add_argument("--limit", type=int, default=0)
    b.add_argument("--repo-root", default=None)
    b.set_defaults(func=cmd_build)
    o = sub.add_parser("one", help="digest a single episode")
    o.add_argument("--trace")
    o.add_argument("--bin")
    o.add_argument("--log")
    o.add_argument("--config")
    o.add_argument("--summary", help="summary.jsonl to pull the matching row from")
    o.add_argument("--manifest")
    o.add_argument("--out", required=True)
    o.add_argument("--repo-root", default=None)
    o.set_defaults(func=cmd_one)
    c = sub.add_parser("check", help="recompute input shas and report drift")
    c.add_argument("--out", required=True)
    c.set_defaults(func=cmd_check)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
