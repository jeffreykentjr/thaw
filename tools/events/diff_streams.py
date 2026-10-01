#!/usr/bin/env python3
"""Report ordered changes between two R1 typed event streams.

Usage: python -m tools.events.diff_streams LEFT.events.jsonl RIGHT.events.jsonl
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import json
from pathlib import Path

from tools.events import SCHEMA_VERSION
from tools.events.event_log import episode_identity_issue, read_events

DIFF_SCHEMA_VERSION = 1


def _shape(event):
    return (event["tick"], event["seat"], event["source"],
            event["kind"], event["type"])


def _exact(event):
    return (_shape(event), json.dumps(event["payload"], sort_keys=True,
                                       separators=(",", ":")))


def _align(left, right):
    """Anchor exact events first, then pair same-shape payload changes."""
    records = []
    outer = SequenceMatcher(None, [_exact(event) for event in left],
                            [_exact(event) for event in right], autojunk=False)
    for tag, left_start, left_end, right_start, right_end in outer.get_opcodes():
        if tag == "equal":
            records.extend(("pair", i, j) for i, j in zip(
                range(left_start, left_end), range(right_start, right_end)))
            continue
        inner = SequenceMatcher(
            None, [_shape(event) for event in left[left_start:left_end]],
            [_shape(event) for event in right[right_start:right_end]],
            autojunk=False)
        for subtag, a, b, c, d in inner.get_opcodes():
            a += left_start
            b += left_start
            c += right_start
            d += right_start
            if subtag == "equal":
                records.extend(("pair", i, j) for i, j in zip(range(a, b), range(c, d)))
            else:
                records.extend(("delete", i, None) for i in range(a, b))
                records.extend(("insert", None, j) for j in range(c, d))
    return records


def _same_cause(left_event, right_event, left_ids, right_ids, paired):
    old = left_event["caused_by"]
    new = right_event["caused_by"]
    if old is None or new is None:
        return old is None and new is None
    old_index = left_ids.get(old)
    new_index = right_ids.get(new)
    return old_index is not None and new_index is not None \
        and paired.get(old_index) == new_index


def compare_all(left: list[dict], right: list[dict]) -> dict:
    """Compare ordered events, preserving raw IDs while aligning shifted IDs.

    `read_events` validates JSONL inputs for the CLI. Programmatic callers
    should pass schema-1 envelopes from `normalize` or `read_events`.
    """
    report = {
        "diff_schema_version": DIFF_SCHEMA_VERSION,
        "event_schema_version": SCHEMA_VERSION,
        "replay_aligned": False,
        "left_count": len(left),
        "right_count": len(right),
        "first_divergent_tick": None,
        "changes": [],
    }
    if not left or not right:
        return {**report, "reason": "empty_event_log"}
    left_identity, right_identity = left[0]["episode"], right[0]["episode"]
    issue = episode_identity_issue(left_identity, right_identity)
    if issue:
        return {**report, "reason": issue,
                "left_episode": left_identity, "right_episode": right_identity}

    records = _align(left, right)
    paired = {i: j for op, i, j in records if op == "pair"}
    left_ids = {event["event_id"]: i for i, event in enumerate(left)}
    right_ids = {event["event_id"]: j for j, event in enumerate(right)}
    changes = []
    for op, i, j in records:
        old = left[i] if i is not None else None
        new = right[j] if j is not None else None
        fields = []
        if op == "pair":
            if old["payload"] != new["payload"]:
                fields.append("payload")
            if not _same_cause(old, new, left_ids, right_ids, paired):
                fields.append("caused_by")
            if not fields:
                continue
            op = "cause_change" if fields == ["caused_by"] else "update"
        changes.append({
            "op": op,
            "left_index": i,
            "right_index": j,
            "fields": fields,
            "left": old,
            "right": new,
        })
    if changes:
        report["first_divergent_tick"] = min(
            event["tick"] for change in changes
            for event in (change["left"], change["right"])
            if event is not None)
    return {**report, "replay_aligned": not changes,
            "reason": "event_changes" if changes else "aligned",
            "changes": changes}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    args = parser.parse_args(argv)
    try:
        report = compare_all(read_events(args.left), read_events(args.right))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    return 0 if report["replay_aligned"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
