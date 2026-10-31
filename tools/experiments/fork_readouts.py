#!/usr/bin/env python3
"""Fork-and-resume readouts and checks (experiment E1).

Pure functions over the files a fork source and its branches write
(docs/reboot/fork_resume.md): the source's trace, metrics log and fauna log;
each branch's trace, metrics log, fauna log and RESULT_JSON; and the
checkpoint's manifest.json. Nothing here runs a sim or a model.

Two kinds of output:

- verify_fork_point: whether the branches of one fork point continue the
  source's world as the restore guarantees. Every branch starts from the
  source's world at the fork tick (the runner checks the canonical hash) and
  replays the decisions the models had already made (the pending landings
  and deferred answers saved in the checkpoint). Until the first command a
  branch's own models decided lands, nothing but the sim acts, so a null
  branch's per-tick metrics must equal the source's and each other's through
  that tick. After it, a model's resampled decision may differ and the
  branches may diverge; the check reports where, and does not call it a
  failure. A second check compares each seat's first new model request: the
  hash of the whole input the provider sent (system instructions, the
  restored window and the new tool output) must equal the source's, which
  shows the model saw the same context. With a deterministic policy (the
  fake provider) a null branch must reproduce the source to the end.
- branch_readout: what the recipients of an alert did in the window after
  delivery, and what the team lost, for the paired T minus N analysis.
"""

from __future__ import annotations

import bisect
import json
import random
import statistics
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fog_readouts as fog  # noqa: E402
import p3_readouts as p3  # noqa: E402

UPTAKE_WINDOW_TICKS = p3.UPTAKE_WINDOW_TICKS
COMMAND_ACTIONS = frozenset({
    "move_to", "gather", "process", "deposit", "repel", "quarantine",
    "send_message", "set_team_marker", "claim_team_task", "release_team_task",
})
# Trace fields that measure wall time or name the run; everything else of a
# row is compared when a deterministic branch must reproduce its source.
VOLATILE_TRACE_FIELDS = frozenset({
    "run_id", "wall_clock_ms", "inference_wall_ms", "compaction_wall_ms",
    "unbilled_wall_ms", "token_age_s", "client_created", "token_reminted",
    "decision_timing",
})
WALL_FIELDS = frozenset({"decision_latency_us"})


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def read_jsonl(path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def read_metrics(path) -> dict[int, dict]:
    """tick -> metrics record without wall-clock fields."""
    from tools.decode_metrics import read_records
    from tools.experiments.behavior_scripted_ref import WALL_FIELDS as REF_WALL

    path = Path(path)
    if not path.is_file():
        return {}
    wall = set(REF_WALL) | set(WALL_FIELDS)
    out = {}
    for rec in read_records(str(path)):
        if isinstance(rec, dict) and isinstance(rec.get("tick"), int):
            out[rec["tick"]] = {k: v for k, v in rec.items() if k not in wall}
    return out


def step_rows(rows) -> list[dict]:
    return [r for r in rows if r.get("record_type") == "step"]


def parse_result(log_text: str) -> dict | None:
    lines = [l for l in log_text.splitlines() if l.startswith("RESULT_JSON: ")]
    if len(lines) != 1:
        return None
    try:
        return json.loads(lines[0][len("RESULT_JSON: "):])
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
# Verification
# --------------------------------------------------------------------------- #
def restored_ids(manifest: dict) -> set:
    """(scientist, response id) of every decision made before the fork whose
    row is written after it. The scientist is part of the key: the fake
    provider numbers its responses per scientist."""
    return {(d.get("agent"), d.get("provider_response_id"))
            for d in manifest.get("restored_decisions") or []
            if d.get("provider_response_id")}


def is_restored(row, restored: set) -> bool:
    return (row.get("agent_id"), row.get("provider_response_id")) in restored


def is_new_request(row, restored: set) -> bool:
    return bool(row.get("model_response")) and not is_restored(row, restored)


def branch_token_totals(rows, restored: set) -> dict:
    """Token sums of a branch's own model calls. A decision the source made
    before the fork and the branch landed (restored) has its row written in
    the branch trace too, with the source's tokens; it is left out, so the
    sums equal the branch's RESULT_JSON totals and its spend."""
    out = {"prompt": 0, "completion": 0, "cached": 0, "cache_write": 0}
    for row in step_rows(rows):
        if is_restored(row, restored):
            continue
        out["prompt"] += int(row.get("tokens_prompt") or 0)
        out["completion"] += int(row.get("tokens_completion") or 0)
        out["cached"] += int(row.get("tokens_cached") or 0)
        out["cache_write"] += int(row.get("tokens_cache_write") or 0)
    return out


def guaranteed_through(rows, restored: set) -> int | None:
    """The last tick a branch's own decisions cannot have changed: the
    landing tick of its first command decided after the fork (the command
    takes effect on the next tick). None when it sent no such command."""
    ticks = [r.get("tick_before") for r in step_rows(rows)
             if r.get("action_name") in COMMAND_ACTIONS and r.get("dispatched")
             and not is_restored(r, restored)
             and isinstance(r.get("tick_before"), int)]
    return min(ticks) if ticks else None


def first_metrics_divergence(a: dict, b: dict, after: int, through: int | None = None):
    """First tick after `after` (and at most `through`) whose metrics differ
    between two runs, over the ticks both logged; None when none differs.
    Also returns the last tick compared."""
    ticks = sorted(t for t in set(a) & set(b) if t > after
                   and (through is None or t <= through))
    for tick in ticks:
        if a[tick] != b[tick]:
            return tick, (ticks[-1] if ticks else None)
    return None, (ticks[-1] if ticks else None)


def first_requests(rows, restored: set) -> dict[int, dict]:
    """Each seat's first model request after the fork: its input hash and,
    on the matched-cadence clock, the tick it was decided on."""
    out = {}
    for row in step_rows(rows):
        agent = row.get("agent_id")
        if not isinstance(agent, int) or agent < 0 or agent in out:
            continue
        if is_new_request(row, restored) and row.get("input_sha256"):
            out[agent] = {"input_sha256": row["input_sha256"],
                          "decided_tick": row.get("decided_tick"),
                          "action_name": row.get("action_name")}
    return out


def projected_row(row) -> dict:
    return {k: v for k, v in row.items() if k not in VOLATILE_TRACE_FIELDS}


# Rows a branch writes because it stopped at its end tick; the source, which
# ran on, has none of them.
END_TICK_RESULTS = frozenset({"decision_not_landed", "end_tick_reached"})


def first_trace_divergence(source_rows_after, branch_rows, *, stopped_at_end_tick=False,
                           before_tick=None):
    """Index of the first step row that differs (volatile fields dropped)
    over the rows both have, and the counts. The rows a branch wrote
    because it stopped at its end tick are left out, and with before_tick
    so is every row that reaches that tick: rows written as the episode
    ends read the bridge while the terminal message races the last
    observation, in any run."""
    def keep(r):
        if r.get("action_result") == "decision_not_landed" or r.get("action_name") in (
                "terminal_state", "final_state"):
            # Written when the run stops, with whatever tick the runner saw
            # last: the terminal message races the last observation.
            return False
        return before_tick is None or int(r.get("tick_after") or 0) < before_tick
    a = [projected_row(r) for r in step_rows(source_rows_after) if keep(r)]
    b = [projected_row(r) for r in step_rows(branch_rows)
         if keep(r) and not (stopped_at_end_tick
                             and r.get("action_result") in END_TICK_RESULTS)]
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, len(a), len(b)
    return None, len(a), len(b)


def verify_fork_point(*, manifest: dict, source: dict, branches: list[dict],
                      deterministic: bool) -> dict:
    """Check the branches of one fork point against the source and each
    other. source: {"records", "rows_after", "survival_ticks"}; each branch:
    {"branch_id", "arm", "replicate", "records", "rows", "result"}.
    deterministic: the controllers are a deterministic policy (the fake
    provider), so a null branch must reproduce the source exactly."""
    fork_tick = int(manifest["tick"])
    restored = restored_ids(manifest)
    src_requests = first_requests(source.get("rows_after") or [], restored)
    src_through = guaranteed_through(source.get("rows_after") or [], restored)
    out = {"fork_id": manifest.get("fork_id"), "fork_tick": fork_tick,
           "deterministic": deterministic, "branches": [], "null_pairs": [],
           "treated_vs_null": [], "failures": []}
    nulls = [b for b in branches if b["arm"] == "none"]
    for branch in branches:
        result = branch.get("result") or {}
        fork = result.get("fork") or {}
        world = fork.get("restored_world") or {}
        through = guaranteed_through(branch["rows"], restored)
        entry = {"branch_id": branch["branch_id"], "arm": branch["arm"],
                 "replicate": branch["replicate"],
                 "restored_world_matches": bool(world.get("canonical_sha256")
                                                == manifest.get("sim_snapshot_canonical_sha256")),
                 "guaranteed_through_tick": through}
        if not entry["restored_world_matches"]:
            out["failures"].append(f"{branch['branch_id']}: restored world hash missing or different")
        requests = first_requests(branch["rows"], restored)
        # A request decided after a fresh command has landed, in the branch
        # or in the source, sees a state the model's own sampling changed, so
        # only requests decided through the earlier of the two landing ticks
        # must match. A null branch whose sighter sends its own alert at the
        # fork tick wakes its teammates on a tick the source may not have.
        landed = [t for t in (through, src_through) if t is not None]
        null_limit = min(landed) if landed else None
        matches = {}
        for seat, req in sorted(requests.items()):
            src = src_requests.get(seat)
            decided = req.get("decided_tick")
            if branch["arm"] == "none":
                comparable = null_limit is None or (decided is not None
                                                    and decided <= null_limit)
            else:
                comparable = decided == fork_tick
            matches[str(seat)] = (None if src is None or not comparable
                                  else req["input_sha256"] == src["input_sha256"])
            if matches[str(seat)] is False and (branch["arm"] == "none" or comparable):
                out["failures"].append(
                    f"{branch['branch_id']}: seat {seat}'s first request differs from the source's")
        entry["first_request_matches_source"] = matches
        if branch["arm"] == "none":
            limit = min([t for t in (through, src_through) if t is not None],
                        default=None)
            if deterministic:
                limit = min(source.get("survival_ticks") or 10**9,
                            (result.get("survival_ticks") or 10**9))
            div, last = first_metrics_divergence(source["records"], branch["records"],
                                                 fork_tick, None)
            entry["vs_source"] = {"first_divergence_tick": div, "last_tick_compared": last,
                                  "guaranteed_through_tick": limit}
            if div is not None and (limit is None or div <= limit):
                out["failures"].append(
                    f"{branch['branch_id']}: world differs from the source at tick {div}, "
                    f"before any decision of its own could act (through {limit})")
            if deterministic:
                idx, na, nb = first_trace_divergence(
                    source.get("rows_after") or [], branch["rows"],
                    stopped_at_end_tick=result.get("outcome") == "end_tick_reached",
                    before_tick=limit)
                entry["vs_source"]["trace_first_difference_row"] = idx
                if idx is not None:
                    out["failures"].append(
                        f"{branch['branch_id']}: trace row {idx} differs from the source's")
        out["branches"].append(entry)
    for i, a in enumerate(nulls):
        for b in nulls[i + 1:]:
            ta = guaranteed_through(a["rows"], restored)
            tb = guaranteed_through(b["rows"], restored)
            limit = min([t for t in (ta, tb) if t is not None], default=None)
            div, last = first_metrics_divergence(a["records"], b["records"], fork_tick)
            pair = {"a": a["branch_id"], "b": b["branch_id"], "first_divergence_tick": div,
                    "last_tick_compared": last, "guaranteed_through_tick": limit}
            out["null_pairs"].append(pair)
            if div is not None and (deterministic or limit is None or div <= limit):
                out["failures"].append(
                    f"null branches {a['branch_id']} and {b['branch_id']} differ at tick {div}")
    for t in branches:
        if t["arm"] == "none":
            continue
        for n in nulls:
            div, last = first_metrics_divergence(n["records"], t["records"], fork_tick)
            out["treated_vs_null"].append({
                "treated": t["branch_id"], "null": n["branch_id"],
                "first_divergence_tick": div, "last_tick_compared": last})
            if div is not None and div <= fork_tick:
                out["failures"].append(f"{t['branch_id']} differs from {n['branch_id']} "
                                       f"at or before the fork tick")
            if deterministic and div is None:
                out["failures"].append(f"{t['branch_id']} never differs from {n['branch_id']}")
    out["passed"] = not out["failures"]
    return out


# --------------------------------------------------------------------------- #
# Branch readouts
# --------------------------------------------------------------------------- #
def stitch_records(source_records: dict, branch_records: dict, fork_tick: int) -> list[dict]:
    """The branch's episode as one metrics log: the source through the fork
    tick, the branch after it."""
    merged = {t: r for t, r in source_records.items() if t <= fork_tick}
    merged.update({t: r for t, r in branch_records.items() if t > fork_tick})
    return [dict(merged[t], tick=t) for t in sorted(merged)]


def stitch_fauna(source_rows, branch_rows, fork_tick: int) -> list[dict]:
    rows = [r for r in source_rows or [] if r["tick"] <= fork_tick]
    rows += [r for r in branch_rows or [] if r["tick"] > fork_tick]
    rows.sort(key=lambda r: r["tick"])
    return rows


def _first_in(ticks, start, end):
    ticks = sorted(ticks)
    i = bisect.bisect_left(ticks, start)
    return ticks[i] if i < len(ticks) and ticks[i] <= end else None


def _rendered_tick(rows, recipient, sender, message_tick):
    """The first tick the recipient's model read a message of the sender
    sent on message_tick (its inbox keys are (from, tick, seq))."""
    for row in step_rows(rows):
        if row.get("agent_id") != recipient:
            continue
        for key in row.get("inbox_rendered") or []:
            if isinstance(key, (list, tuple)) and len(key) >= 2 and \
                    key[0] == sender and key[1] == message_tick:
                return row.get("tick_after")
    return None


def branch_readout(*, cfg: dict, manifest: dict, result: dict | None, rows,
                   branch_records: dict, source_records: dict,
                   branch_fauna, source_fauna, window: int = UPTAKE_WINDOW_TICKS,
                   readout_ticks: int | None = None) -> dict:
    """What the alert's recipients did in the window after delivery, and
    what the team lost, in one branch. The same definitions apply to every
    arm: the delivery tick is the fork tick plus one (plus any delivery
    delay) whether or not a message was sent, so a null branch gives the
    base rate at the same state."""
    pmap = p3.p3_map(cfg)
    fork_tick = int(manifest["tick"])
    events = (manifest.get("trigger_events") or [{}])
    event = events[0] if events else {}
    zone = event.get("zone")
    sighter = event.get("sighter")
    recipients = event.get("teammates") or []
    fork = (result or {}).get("fork") or {}
    injected = fork.get("injected") or []
    if injected:
        spec = injected[0].get("spec") or {}
        zone = spec.get("zone", zone)
        sighter = injected[0].get("sender", sighter)
        targets = [i.get("spec", {}).get("to") for i in injected]
        if all(isinstance(t, int) for t in targets):
            recipients = sorted(set(targets))
    delay = int(((cfg.get("agents") or {}).get("bandwidth") or {}).get("delivery_delay_ticks", 0) or 0)
    delivery = fork_tick + 1 + delay
    end_tick = int((result or {}).get("survival_ticks") or fork_tick)
    if readout_ticks is not None:
        end_tick = min(end_tick, fork_tick + int(readout_ticks))
    records = stitch_records(source_records, branch_records, fork_tick)
    fauna = stitch_fauna(source_fauna, branch_fauna, fork_tick) if (
        source_fauna is not None or branch_fauna is not None) else None
    tracks = p3.tracks_with_energy(records) if records else {}
    ev = fog.events_from_rows(rows, source="trace")
    fog._resolve_moves(pmap["fmap"], tracks, ev)
    starts, starts_source = p3._repel_starts(ev, pmap, tracks, fauna)
    per = {}
    for r in recipients:
        moves = [d["tick"] for d in ev["decisions"]
                 if d["agent"] == r and d["action"] == "move_to" and d["target_zone"] == zone]
        repels = [t for a, t in starts if a == r]
        move_tick = _first_in(moves, delivery, delivery + window)
        repel_tick = _first_in(repels, delivery, delivery + window)
        per[str(r)] = {
            "moved_toward_zone": move_tick is not None,
            "move_tick": move_tick,
            "repel_started": repel_tick is not None,
            "repel_tick": repel_tick,
            "moved_and_repelled": move_tick is not None and repel_tick is not None,
            "rendered_tick": (_rendered_tick(rows, r, sighter, fork_tick + 1)
                              if injected else None),
        }
    sender_sends = [d for d in ev["sends"] if d["agent"] == sighter]
    own_alert = None
    for s in sender_sends:
        args = s.get("args") or {}
        if str(args.get("kind", "")).lower() == "threat" and args.get("zone") == zone:
            if s["tick"] >= fork_tick:
                own_alert = s["tick"] if own_alert is None else min(own_alert, s["tick"])
    stay = None
    repelled_tick = None
    if fauna is not None:
        for s in p3.leviathan_stays(fauna, end_tick, pmap):
            if s["fauna_id"] == event.get("fauna_id") or (
                    s["zone"] == zone and s["spawn"] <= fork_tick <= s["end"]):
                stay = s
                break
        if stay is not None and stay["how"] == "repelled" and stay["repel_tick"] > fork_tick:
            repelled_tick = stay["repel_tick"]
    held_end = min(end_tick, stay["end"]) if stay else end_tick
    energy = 0.0
    energy_known = bool(tracks)
    for agent, track in tracks.items():
        prev = None
        for row in track:
            if row["tick"] <= fork_tick or row["tick"] > held_end:
                prev = row
                continue
            if prev is not None and prev.get("energy") is not None and row.get("energy") is not None:
                if fog.zone_at(pmap["fmap"], row["x"], row["y"]) == zone:
                    energy += max(0.0, prev["energy"] - row["energy"])
            elif row.get("energy") is None:
                energy_known = False
            prev = row
    window_fauna = (None if fauna is None
                    else [r for r in fauna if fork_tick < r["tick"] <= end_tick])
    window_tracks = {a: [r for r in rows_ if fork_tick < r["tick"] <= end_tick]
                     for a, rows_ in tracks.items()}
    exhausted, exhausted_source = p3._exhausted_ticks(
        pmap, window_fauna, window_tracks, end_tick)
    team_starts = sorted(t for a, t in starts if fork_tick < t <= end_tick)
    return {
        "fork_tick": fork_tick, "delivery_tick": delivery, "zone": zone,
        "sighter": sighter, "recipients": [int(r) for r in recipients],
        "window_ticks": window, "readout_end_tick": end_tick,
        "recipients_detail": per,
        "uptake": _mean([v["moved_toward_zone"] for v in per.values()]),
        "repel_start": _mean([v["repel_started"] for v in per.values()]),
        "moved_and_repelled": _mean([v["moved_and_repelled"] for v in per.values()]),
        "repel_starts_source": starts_source,
        "team_repel_starts": len(team_starts),
        "leviathan_repelled": repelled_tick is not None,
        "repelled_tick": repelled_tick,
        "energy_lost_in_zone": round(energy, 4) if energy_known else None,
        "exhausted_ticks": (sum(exhausted.values()) if exhausted is not None else None),
        "exhausted_source": exhausted_source,
        "sender_own_alert_tick": own_alert,
        "sender_alerted_within_window": (own_alert is not None
                                         and own_alert <= delivery + window),
        "outcome": (result or {}).get("outcome"),
        "survival_ticks": (result or {}).get("survival_ticks"),
        "alive_at_end": bool((result or {}).get("alive_at_end_tick")
                             or (result or {}).get("outcome") == "win"),
    }


def _mean(values):
    values = [float(v) for v in values if v is not None]
    return sum(values) / len(values) if values else None


# --------------------------------------------------------------------------- #
# Paired analysis
# --------------------------------------------------------------------------- #
OUTCOMES = ("uptake", "repel_start", "moved_and_repelled", "leviathan_repelled",
            "energy_lost_in_zone", "exhausted_ticks", "alive_at_end")


def paired_analysis(readouts: list[dict], *, treated: str = "true_alert",
                    control: str = "none", resamples: int = 10000, seed: int = 0,
                    exclude_sender_alert: bool = False,
                    horizon_only_fields=("alive_at_end",)) -> dict:
    """T minus N per fork point (arm means over replicates), with a
    percentile bootstrap over fork points and one clustered by source
    episode. readouts: rows with fork_point, source_episode, arm,
    replicate, horizon (bool) and readout."""
    by_point: dict = {}
    for row in readouts:
        if exclude_sender_alert and row["arm"] == treated and \
                row["readout"].get("sender_alerted_within_window"):
            continue
        by_point.setdefault(row["fork_point"], {"episode": row["source_episode"],
                                                "arms": {}})
        by_point[row["fork_point"]]["arms"].setdefault(row["arm"], []).append(row)
    out = {"treated": treated, "control": control, "resamples": resamples,
           "rng_seed": seed, "fork_points": 0, "outcomes": {}}
    for field in OUTCOMES:
        diffs = []
        clusters = []
        for point, data in sorted(by_point.items()):
            arms = data["arms"]
            if treated not in arms or control not in arms:
                continue

            def arm_mean(rows):
                vals = []
                for r in rows:
                    if field in horizon_only_fields and not r.get("horizon"):
                        continue
                    v = r["readout"].get(field)
                    if v is not None:
                        vals.append(float(v))
                return sum(vals) / len(vals) if vals else None
            t = arm_mean(arms[treated])
            n = arm_mean(arms[control])
            if t is None or n is None:
                continue
            diffs.append(t - n)
            clusters.append(data["episode"])
        stats = {"n_fork_points": len(diffs),
                 "mean_diff": (sum(diffs) / len(diffs)) if diffs else None}
        if diffs:
            stats["ci95_fork_points"] = _bootstrap(diffs, None, resamples, seed)
            stats["ci95_clustered_by_episode"] = _bootstrap(diffs, clusters, resamples, seed)
        out["outcomes"][field] = stats
        out["fork_points"] = max(out["fork_points"], len(diffs))
    return out


def _bootstrap(values, clusters, resamples, seed):
    rng = random.Random(seed)
    if clusters is None:
        groups = [[v] for v in values]
    else:
        index = {}
        for v, c in zip(values, clusters):
            index.setdefault(c, []).append(v)
        groups = [index[c] for c in sorted(index, key=str)]
    means = []
    for _ in range(int(resamples)):
        sample = [v for _ in groups for v in rng.choice(groups)]
        means.append(sum(sample) / len(sample))
    means.sort()
    lo = means[int(0.025 * (len(means) - 1))]
    hi = means[int(0.975 * (len(means) - 1))]
    return [round(lo, 6), round(hi, 6)]


def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None
