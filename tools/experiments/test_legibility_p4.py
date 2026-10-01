"""The P4 legibility set (docs/reboot/p4_design.md section 6.1 and A6):
answers from the config, fake correct answers pass and wrong ones fail, a
member and its null twin give the same questions, answers and prompt, and
the prompt is the runner's own gate-arm prompt. Fake provider, USD 0."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_ROOT, _ROOT / "tools", _ROOT / "tools" / "baselines", _HERE):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import legibility_probe as probe  # noqa: E402
import legibility_sets_p4 as p4  # noqa: E402
from p4_test_configs import corruption_config, member_and_twin, write_config  # noqa: E402


def _sim_ready() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


def _facts(raw):
    return p4.corruption_facts(raw, "test")


STARTING_RUNG = {"mimic_ticks": 1200, "sabotage_ticks": 2400}
QUIET_RUNG = {**STARTING_RUNG, "spoil_factor": 0.0, "station_log_detail": "deposits"}


def test_the_facts_come_from_the_config():
    facts = _facts(corruption_config(program=STARTING_RUNG,
                                     quarantine={"duration_ticks": 1200}))
    assert facts["mimic_ticks"] == 1200 and facts["sabotage_ticks"] == 2400
    assert facts["q3_after"] == 15.0
    assert facts["q7_after"] == 14.0
    assert facts["file_ticks"] == 30 and facts["duration_ticks"] == 1200
    assert facts["drain_multiplier"] == 2.0 and facts["cure"] is True
    quiet = _facts(corruption_config(program=QUIET_RUNG,
                                     quarantine={"blocks_work": True, "cure": False}))
    assert quiet["q3_after"] == 20.0 and quiet["q7_after"] == 18.0
    expected = {q["id"]: q["expected"](quiet) for q in p4.CORRUPTION}
    assert expected[5]["can_gather"] is False
    assert expected[6]["corrupted_is_cured"] is False


def test_a_config_without_a_schedule_is_refused():
    with pytest.raises(ValueError, match="no corruption schedule"):
        p4.facts_for("corruption", "scalem3_1x")


def test_member_and_twin_give_the_same_questions_and_answers():
    member = _facts(corruption_config(dry_run=False, agents=(2,), window=(4321, 4321)))
    twin = _facts(corruption_config(dry_run=True, agents=(1,), window=(3000, 9000)))
    assert member == twin
    for question in p4.CORRUPTION:
        text = probe.question_text(question, member)
        for leak in ("4321", "3000", "9000", "schedule", "dry"):
            assert leak not in text, (question["id"], leak)


def _synthetic_context(facts):
    return {"set": "corruption", "config": "test", "agent_id": 0, "fogged": False,
            "system": "SYSTEM", "tools": [], "observation": "{}", "facts": facts}


@pytest.mark.parametrize("program", [STARTING_RUNG, QUIET_RUNG], ids=["rung", "quiet"])
@pytest.mark.parametrize("mode, passed", [("correct", True), ("wrong", False)])
def test_the_set_passes_with_correct_fake_answers_and_fails_with_wrong(program, mode, passed):
    facts = _facts(corruption_config(program=program))
    report = probe.run_probe(_synthetic_context(facts), probe.make_fake_ask(facts, mode))
    assert report["passed"] is passed
    scored = sum(1 for q in probe.questions_for("corruption") if probe.is_scored(q))
    assert scored == 8
    assert report["wrong_per_repetition"] == ([0, 0] if passed else [scored, scored])


@pytest.mark.skipif(not _sim_ready(), reason="needs the thaw-sim binary")
def test_the_p4_gate_arm_prompt_is_built_by_the_runner_and_equal_on_the_twin():
    with member_and_twin(agents=(1, 2), window=(3000, 9000),
                         program=STARTING_RUNG, quarantine={"duration_ticks": 1200}) as (
            member, twin):
        m = probe.build_context_p4("corruption", member)
        t = probe.build_context_p4("corruption", twin)
    assert probe.context_sha256(m) == probe.context_sha256(t)
    system = m["system"]
    assert system.startswith("ARCHITECTURE: per-agent. You control scientist 0")
    assert "Mimic (its first 1200 ticks)" in system
    assert "Sabotage (the next 2400 ticks)" in system
    assert "lasts 1200 ticks" in system
    assert "EXPERIMENT CONDITION" not in system
    assert "quarantine" in {tool["function"]["name"] for tool in m["tools"]}
    assert "send_message" not in {tool["function"]["name"] for tool in m["tools"]}
    for mode, passed in (("correct", True), ("wrong", False)):
        report = probe.run_probe(m, probe.make_fake_ask(m["facts"], mode))
        assert report["passed"] is passed


@pytest.mark.skipif(not _sim_ready(), reason="needs the thaw-sim binary")
def test_the_cli_runs_the_set_offline(tmp_path):
    name, path = write_config(corruption_config(program=STARTING_RUNG))
    try:
        out = tmp_path / "report.json"
        code = probe.main(["--set", "corruption", "--config", name, "--provider", "fake",
                           "--fake-answers", "correct", "--out", str(out)])
    finally:
        path.unlink()
    assert code == 0 and out.is_file()
