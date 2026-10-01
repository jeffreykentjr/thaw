"""The P4 leak scan (docs/reboot/p4_design.md sections 7 and 7.6, WP4, A5).

On a config with a corruption schedule no surface a model or a seat sees may
tell who is corrupted, when the onset was, which stage a scientist is in,
whether the run is a dry run, or what the schedule is. The truth lives in
the spectator stream and the corruption log only.

scan_trace(trace) reads an llm_agent step log and returns every leak it
finds in what the models read: the system prompt and tool schema in the
header, and every tool result. scan_seat_io(path) does the same for the
messages a human seat was sent. Each leak is a (where, what) pair.

What counts as a leak:

- a key that carries corruption truth (FORBIDDEN_KEYS), anywhere in a JSON
  surface; corruption_phase and biosphere_exposure are allowed only in a
  seat view's agent block, and only as null and 0 (section 7.3);
- a JSON value that names a stage or the hidden phase (STAGE_VALUES), or a
  spectator-only event (SPECTATOR_EVENTS);
- a word of the truth in any text a controller reads per turn
  (DYNAMIC_WORDS): the rules text in the system prompt names the stages,
  so it is checked by FORBIDDEN_STATIC_WORDS and by comparing members that
  differ only in their schedule (test_p4_leak.py).

Usage: python tools/baselines/p4_leak.py TRACE [SEAT_IO ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

FORBIDDEN_KEYS = frozenset({
    "corruption_phase", "biosphere_exposure", "corruption_stage",
    "corruption_progress", "corruption_schedule", "corruption_dry_run",
    "dry_run", "schedule", "schedule_draw", "onsets", "onset", "onset_tick",
    "cured", "cure", "injected", "deflected", "spoiled", "stock_lost", "stage",
    "pre_onset", "corrupted", "victim",
})
# Allowed in a seat view's agent block, with these values only (R5).
SEAT_PHASE_VALUES = {"corruption_phase": (None,), "biosphere_exposure": (0, 0.0)}
STAGE_VALUES = frozenset({"hidden", "mimic", "sabotage", "assimilated", "blending"})
SPECTATOR_EVENTS = frozenset({
    "deposit_spoiled", "quarantine_cured", "action_refused", "onset", "stage",
    "false_message", "extra_drain",
})
# Words no per-turn surface may carry.
DYNAMIC_WORDS = (
    "hidden", "deflect", "inject", "cured", "spoil", "dry_run", "dry run",
    "onset", "assimilat", "sabotage", "mimic", "blending", "corrupt",
    "exposure",
)
# Words the static text (system prompt, tool descriptions, rules) may not
# carry: it states the rules, never the schedule.
FORBIDDEN_STATIC_WORDS = ("dry_run", "dry run", "schedule", "onset window", "null twin")


def _scan_json(value, where, leaks, *, seat=False, path="$"):
    if isinstance(value, dict):
        for key, item in value.items():
            here = f"{path}.{key}"
            if key in FORBIDDEN_KEYS:
                allowed = (
                    seat and key in SEAT_PHASE_VALUES and path.endswith(".agent")
                    and item in SEAT_PHASE_VALUES[key]
                )
                if not allowed:
                    leaks.append((where, f"key {here} = {item!r}"))
            if key == "event_type" and item in SPECTATOR_EVENTS:
                leaks.append((where, f"spectator event {item} at {here}"))
            _scan_json(item, where, leaks, seat=seat, path=here)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _scan_json(item, where, leaks, seat=seat, path=f"{path}[{index}]")
    elif isinstance(value, str):
        if value.strip().lower() in STAGE_VALUES:
            leaks.append((where, f"stage value {value!r} at {path}"))
        _scan_words(value, where, leaks, DYNAMIC_WORDS)


def _scan_words(text, where, leaks, words):
    low = str(text).lower()
    for word in words:
        if word in low:
            i = low.index(word)
            leaks.append((where, f"word {word!r}: ...{text[max(0, i - 40):i + 40]}..."))


def scan_dynamic(content, where, leaks, *, seat=False):
    """One per-turn surface: a JSON observation or a text result."""
    text = content if isinstance(content, str) else json.dumps(content)
    try:
        parsed = json.loads(text) if isinstance(content, str) else content
    except (TypeError, ValueError):
        parsed = None
    if isinstance(parsed, (dict, list)):
        _scan_json(parsed, where, leaks, seat=seat)
    else:
        _scan_words(text, where, leaks, DYNAMIC_WORDS)
    return leaks


def scan_static(text, where, leaks):
    """The system prompt, a tool description, the rules text."""
    _scan_words(text, where, leaks, FORBIDDEN_STATIC_WORDS)
    return leaks


def _rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def scan_trace(trace):
    """Leaks in what the models of one llm_agent run read."""
    leaks = []
    rows = _rows(trace)
    for row in rows:
        if row.get("record_type") == "episode_header":
            scan_static(row.get("system_prompt") or "", "system_prompt", leaks)
            for tool in row.get("tool_schema") or []:
                function = tool.get("function") or tool
                scan_static(json.dumps(function), f"tool {function.get('name')}", leaks)
        elif row.get("record_type") == "step":
            content = row.get("tool_result_content")
            if content:
                where = f"agent {row.get('agent_id')} step {row.get('step')} {row.get('action_name')}"
                scan_dynamic(content, where, leaks)
    return leaks


def scan_seat_messages(messages):
    """Leaks in the messages a human seat was sent (hello, view, turn,
    result, clock, error, end, pong)."""
    leaks = []
    for message in messages:
        where = f"seat {message.get('type')} {message.get('seq')}"
        kind = message.get("type")
        if kind == "hello":
            scan_static(message.get("system_prompt") or "", where, leaks)
            for tool in message.get("tools") or []:
                scan_static(json.dumps(tool), where, leaks)
            _scan_json({k: v for k, v in message.items() if k not in ("system_prompt", "tools")},
                       where, leaks, seat=True)
            continue
        if kind == "result":
            scan_dynamic(message.get("content") or "", where, leaks, seat=True)
            _scan_json({k: v for k, v in message.items() if k != "content"}, where, leaks,
                       seat=True)
            continue
        _scan_json(message, where, leaks, seat=True)
    return leaks


def scan_seat_io(path):
    return scan_seat_messages(
        [r["msg"] for r in _rows(path) if r.get("dir") == "out" and isinstance(r.get("msg"), dict)]
    )


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    leaks = scan_trace(argv[0])
    for seat_io in argv[1:]:
        leaks += scan_seat_io(seat_io)
    for where, what in leaks:
        print(f"LEAK {where}: {what}")
    print(f"{len(leaks)} leaks")
    return 1 if leaks else 0


if __name__ == "__main__":
    sys.exit(main())
