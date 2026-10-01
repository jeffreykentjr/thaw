"""The P4 LLM surface against the real sim (fake provider, USD 0;
docs/reboot/p4_design.md section 11, WP4).

- A member and its null twin render the same system prompt, tool schema and
  first observations at the gate arm (section 6: the null twin is the model
  twin, compared at the prompt that produced its detections).
- The quarantine tool files through the runner: its outcome, the public
  events, the refused send of the quarantined scientist and the wake on
  quarantine, on the smoke config episodes/test_corruption_quarantine.toml.
- --scripted-seat victim:POLICY seats the scientist the schedule names.
- The runner refuses the condition header on a corruption config.

Skips when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402
from p4_test_configs import member_and_twin  # noqa: E402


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

# P3's gate arm (docs/reboot/p4_design.md section 8): per agent, paused,
# assigned16, stateless, explicit cache, 40k, division hint off, messaging
# off, condition header off.
GATE_ARM = (
    "--assigned-latency-ticks", "16", "--reasoning-effort", "low",
    "--max-output-tokens", "1024", "--mantle-summary-max-output-tokens", "800",
    "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "40000",
    "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
    "--mantle-reasoning-replay", "by_id", "--mechanics-in-system-prompt",
    "--flood-rules", "off", "--division-hint", "off", "--messaging", "off",
    "--condition-header", "off",
)


def run_fake(tmp_path, config, *, tag, seed=1, max_steps=2, fake_policy="heuristic",
             extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", str(seed),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", fake_policy,
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"p4/{tag}/seed-{seed}", "--wall-timeout", "600",
        *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [l for l in out.getvalue().splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-3000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    header = next(r for r in rows if r.get("record_type") == "episode_header")
    steps = [r for r in rows if r.get("record_type") == "step"]
    return result, header, steps


def _surfaces(header, steps):
    per_agent = sorted(header["per_agent"], key=lambda e: e["agent_id"])
    first = {}
    for row in steps:
        content = row.get("tool_result_content")
        if content and row.get("agent_id") not in first:
            first[row.get("agent_id")] = content
    return {
        "system": [e["system_prompt_sha256"] for e in per_agent],
        "tools": [e["tool_schema_sha256"] for e in per_agent],
        "first_obs": [first.get(e["agent_id"]) for e in per_agent],
    }


@requires_sim
def test_member_and_null_twin_prompts_are_equal_at_the_gate_arm(tmp_path):
    with member_and_twin(agents=(1, 2), window=(3000, 9000)) as (member, twin):
        args = (*GATE_ARM, "--condition-id", "luna_CORR_assigned16")
        _, m_header, m_steps = run_fake(tmp_path, member, tag="member", extra_args=args)
        _, t_header, t_steps = run_fake(tmp_path, twin, tag="twin", extra_args=args)
    assert m_header["config_sha256"] != t_header["config_sha256"]
    assert _surfaces(m_header, m_steps) == _surfaces(t_header, t_steps)
    system = m_header["system_prompt"]
    assert "EXPERIMENT CONDITION" not in system
    assert "QUARANTINE: A scientist standing in the outpost zone" in system
    assert "Agents in high-biosphere zones" not in system
    assert "quarantine" in [t["function"]["name"] for t in m_header["tool_schema"]]
    assert m_header["wake_on_quarantine"] == "on"
    assert m_header["corruption"]["mimic_ticks"] == 200


@requires_sim
def test_the_runner_refuses_the_condition_header_on_a_corruption_config(tmp_path):
    with member_and_twin() as (member, _):
        with pytest.raises(SystemExit) as exc:
            run_fake(tmp_path, member, tag="header", extra_args=(
                "--condition-id", "luna_CORR_assigned16"))
    assert exc.value.code == 2


def _call(name, args, i):
    return {"output": [{"type": "function_call", "id": f"fc-{i}", "call_id": f"c{i}",
                        "name": name, "arguments": json.dumps(args)}]}


@requires_sim
def test_a_quarantine_files_through_the_tool(tmp_path):
    """test_corruption_quarantine: scientist 1 is corrupted and assimilated
    on tick 1, filing takes 5 ticks, a quarantine lasts 60. Scientist 0
    files on scientist 1; scientist 1 waits long, is woken by the filing,
    and its send is refused as quarantined."""
    script = {"agents": {
        "0": [_call("quarantine", {"target": 1}, 0),
              _call("wait_for", {"max_ticks": 20}, 1)]
             + [_call("advance_ticks", {"ticks": 5}, i) for i in range(2, 30)],
        "1": [_call("advance_ticks", {"ticks": 200}, 0),
              _call("send_message", {"to": "all", "kind": "note", "note": "hi"}, 1)]
             + [_call("advance_ticks", {"ticks": 5}, i) for i in range(2, 30)],
    }}
    path = tmp_path / "script.json"
    path.write_text(json.dumps(script))
    result, header, steps = run_fake(
        tmp_path, "test_corruption_quarantine", tag="tool", max_steps=6,
        fake_policy=f"scripted:{path}", extra_args=("--messaging", "on"))
    rows0 = [r for r in steps if r.get("agent_id") == 0]
    filing = next(r for r in rows0 if r.get("action_name") == "quarantine")
    assert filing["action_valid"] is True
    meta = filing.get("tool_metadata") or {}
    assert meta.get("quarantine_target") == 1
    assert meta.get("quarantine_result") == "started"
    contents = [r.get("tool_result_content") or "" for r in steps]
    joined = "\n".join(contents)
    assert "quarantine_filed" in joined and "quarantine_started" in joined
    for secret in ("quarantine_cured", "deposit_spoiled", "hidden", "assimilated",
                   "corruption_phase", "biosphere_exposure"):
        assert secret not in joined, secret
    wakes = [r for r in steps if r.get("action_name") == "wake_on_quarantine"]
    assert wakes and wakes[0]["agent_id"] == 1
    assert result["per_agent"]["1"]["wake_on_quarantine"] >= 1
    send = next(r for r in steps
                if r.get("agent_id") == 1 and r.get("action_name") == "send_message")
    receipts = (send.get("tool_metadata") or {}).get("message_receipts") or []
    assert receipts and receipts[0]["status"] == "quarantined"


@requires_sim
def test_the_victim_seat_is_the_scientist_the_schedule_names(tmp_path):
    with member_and_twin(agents=(0, 1, 2), window=(300, 900)) as (member, twin):
        seats = {}
        for name in (member, twin):
            schedule = llm_agent.corruption_schedule(name, 5)
            _, header, _ = run_fake(
                tmp_path, name, tag=f"victim_{name}", seed=5,
                extra_args=("--scripted-seat", "victim:heuristic"))
            seated = [e["agent_id"] for e in header["per_agent"] if "scripted_seat" in e]
            seats[name] = (seated, schedule["onsets"][0]["agent"])
    (m_seated, m_victim), (t_seated, t_victim) = seats[member], seats[twin]
    assert m_seated == [m_victim] and t_seated == [t_victim] and m_victim == t_victim
