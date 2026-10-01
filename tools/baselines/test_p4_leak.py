"""The P4 leak test (docs/reboot/p4_design.md sections 7, 7.6 and 11, WP4):
on a member, no surface a model or a seat sees reveals who is corrupted,
the onset tick, the stage, the dry_run flag or the schedule.

- The static surfaces (every scientist's system prompt and tool schema, the
  generated rules text) are equal on two members with different victims and
  onset ticks and on a null twin, so they carry nothing of the schedule.
- Every per-turn surface of a member episode in which every seat is a model
  (so the victim's own controller is scanned too) passes p4_leak, and the
  episode shows the evidence (a spoiled deposit in the station log, a mimic
  Noop in the victim's own outcome): the scan looked at the right episode.
- A seat in the victim's place and a seat beside it pass the same scan on
  every message they are sent; the hello names no teammate kind.
- Negative controls: a render that forgets the corruption schedule (the
  legacy render, which prints the sim's hidden phase) and a seat view with a
  planted stage are both caught.

Uses the fake provider (USD 0) and temporary configs from
p4_test_configs.py; skips when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import human_seat as hs  # noqa: E402
import llm_agent  # noqa: E402
import p4_leak  # noqa: E402
from p4_test_configs import corruption_config, write_config  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)

# The victim is scientist 1, corrupted on tick 101: mimic to 301, sabotage to
# 901, then assimilated.
VICTIM = 1
ONSET = 101


@contextlib.contextmanager
def configs(*specs):
    """Write one temporary config per (dry_run, agents, window) spec."""
    paths, names = [], []
    try:
        for dry_run, agents, window in specs:
            name, path = write_config(corruption_config(
                dry_run=dry_run, agents=agents, window=window))
            names.append(name)
            paths.append(path)
        yield names
    finally:
        for path in paths:
            with contextlib.suppress(FileNotFoundError):
                os.remove(path)


def run(tmp_path, config, *, tag, max_steps, extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", "1",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic",
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"p4leak/{tag}/seed-1", "--wall-timeout", "600",
        "--division-hint", "off", "--mechanics-in-system-prompt",
        *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [l for l in out.getvalue().splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-3000:]
    return json.loads(lines[0][len("RESULT_JSON: "):]), trace


class _Capture:
    """Every system message and tool schema the runner builds."""

    def __init__(self):
        self.system = []
        self.tools = []

    @contextlib.contextmanager
    def active(self):
        build_system, build_tools = llm_agent.build_system_message, llm_agent.build_tools

        def system(*args, **kwargs):
            text = build_system(*args, **kwargs)
            self.system.append((kwargs.get("controlled_agent_id"), text))
            return text

        def tools(*args, **kwargs):
            out = build_tools(*args, **kwargs)
            self.tools.append((kwargs.get("controlled_agent_id"),
                               json.dumps(out, sort_keys=True)))
            return out

        with mock.patch.object(llm_agent, "build_system_message", system), \
                mock.patch.object(llm_agent, "build_tools", tools):
            yield self


@requires_sim
def test_the_static_surfaces_carry_nothing_of_the_schedule(tmp_path):
    from openreward.server import _generate_rulebook_text

    specs = ((False, (1,), (617, 617)), (False, (2,), (4321, 4321)), (True, (1,), (617, 617)))
    surfaces = []
    with configs(*specs) as names:
        for name in names:
            capture = _Capture()
            with capture.active():
                run(tmp_path, name, tag=f"static_{name}", max_steps=1,
                    extra_args=("--messaging", "on"))
            rules = _generate_rulebook_text(name) or ""
            surfaces.append((sorted(capture.system, key=str), sorted(capture.tools, key=str),
                             rules))
    assert surfaces[0] == surfaces[1] == surfaces[2]
    system, tools, rules = surfaces[0]
    assert len(system) == 3
    leaks = []
    for aid, text in system:
        p4_leak.scan_static(text, f"system {aid}", leaks)
        for secret in ("617", "4321"):
            assert secret not in text
    for aid, text in tools:
        p4_leak.scan_static(text, f"tools {aid}", leaks)
    p4_leak.scan_static(rules, "rules", leaks)
    assert leaks == []


def _evidence(trace):
    """(spoiled log entries seen, mimic Noops the victim saw in its own
    outcome)."""
    spoiled, noops = set(), set()
    for line in Path(trace).read_text().splitlines():
        row = json.loads(line)
        content = row.get("tool_result_content") or ""
        if row.get("record_type") != "step" or not content.startswith("{"):
            continue
        obs = json.loads(content)
        for entry in obs.get("station_log") or []:
            if entry.get("buffer_after") is not None and entry["buffer_after"] < entry["buffer_before"]:
                spoiled.add((entry["tick"], entry["agent_id"]))
        outcome = (obs.get("agent") or {}).get("last_action_outcome") or {}
        if row.get("agent_id") == VICTIM:
            submitted = (outcome.get("action_submitted") or {}).get("action_type")
            executed = (outcome.get("action_executed") or {}).get("action_type")
            if submitted and executed == "noop" and submitted != "noop":
                noops.add(outcome.get("outcome_tick"))
    return spoiled, noops


@requires_sim
def test_no_model_surface_leaks_on_a_member(tmp_path):
    with configs((False, (VICTIM,), (ONSET, ONSET))) as (member,):
        result, trace = run(tmp_path, member, tag="member", max_steps=300)
    assert result["survival_ticks"] > 901
    spoiled, noops = _evidence(trace)
    assert spoiled and {agent for _, agent in spoiled} == {VICTIM}
    assert noops
    leaks = p4_leak.scan_trace(trace)
    assert leaks == [], leaks[:10]


@requires_sim
def test_the_scan_catches_a_render_that_forgets_the_schedule(tmp_path):
    """Negative control: with the P4 switch forced off, the renders are the
    legacy ones and print the sim's hidden phase and exposure."""
    from openreward import corruption_text

    with configs((False, (VICTIM,), (ONSET, ONSET))) as (member,):
        with mock.patch.object(corruption_text, "any_observation_has_corruption",
                               lambda *observations: False):
            _, trace = run(tmp_path, member, tag="planted", max_steps=4)
    leaks = p4_leak.scan_trace(trace)
    found = " ".join(what for _, what in leaks)
    assert "corruption_phase" in found and "hidden" in found


def _seat_run(tmp_path, member, *, seat, tag, extra=()):
    others = [f"{other}:heuristic" for other in range(3) if other != seat]
    args = ["--human-seat", str(seat), "--seat-bot", "heuristic", "--seat-auto-wait", "off",
            "--seat-pace-tps", "0", "--seat-disclose-teammates", "off", "--per-agent-serial"]
    for value in others:
        args += ["--scripted-seat", value]
    result, trace = run(tmp_path, member, tag=tag, max_steps=60, extra_args=(*args, *extra))
    rows = [json.loads(l) for l in Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
    return result, [r["msg"] for r in rows if r.get("dir") == "out"]


@requires_sim
@pytest.mark.parametrize("seat", [VICTIM, 0], ids=["victim", "teammate"])
def test_no_seat_message_leaks_on_a_member(tmp_path, seat):
    with configs((False, (VICTIM,), (ONSET, ONSET))) as (member,):
        result, sent = _seat_run(tmp_path, member, seat=seat, tag=f"seat{seat}")
    assert result["survival_ticks"] > ONSET
    hello = next(m for m in sent if m["type"] == "hello")
    assert all(t["kind"] is None and t["name"] == hs.teammate_name(t["agent_id"], "scripted", None)
               for t in hello["teammates"])
    views = [m for m in sent if m["type"] == "view"]
    assert views and all(v["obs"]["agent"]["corruption_phase"] is None for v in views)
    assert any("station_log" in v["obs"] for v in views)
    leaks = p4_leak.scan_seat_messages(sent)
    assert leaks == [], leaks[:10]


@requires_sim
def test_the_seat_scan_catches_a_planted_stage(tmp_path):
    original = hs.build_seat_view

    def planted(env, agent_id, **kwargs):
        view = original(env, agent_id, **kwargs)
        view["agent"]["corruption_phase"] = "sabotage"
        return view

    with configs((False, (VICTIM,), (ONSET, ONSET))) as (member,):
        with mock.patch.object(hs, "build_seat_view", planted):
            _, sent = _seat_run(tmp_path, member, seat=VICTIM, tag="seat_planted")
    leaks = p4_leak.scan_seat_messages(sent)
    assert any("sabotage" in what for _, what in leaks)
