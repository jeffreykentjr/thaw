"""The P4 LLM surface without a sim (docs/reboot/p4_design.md sections 7
and 11, WP4): the corruption text, the renders of WP1's member fixture, the
quarantine tool, the suspect kind, the wake on quarantine, the victim seat
and the options a corruption config refuses.

The byte identity of every P1 to P3 prompt is
test_prompt_identity_p3.py's; the sim-backed checks are in
test_llm_corruption_sim.py and the leak test in test_p4_leak.py.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import tomllib

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402
from openreward import corruption_text  # noqa: E402
from openreward.observation import (  # noqa: E402
    format_initial_prompt,
    format_observation,
    render_observation_json,
)
from openreward.server import SendMessageParams, plan_message, quarantine_step_metadata  # noqa: E402

P4_FIXTURES = _ROOT / "thaw-sim" / "tests" / "fixtures" / "p4"
EPISODES = _ROOT / "episodes"
INFO = {"params": {"tick_compression": 1.0}, "agent_count": 3, "zones": [
    {"zone_id": z, "position": {"x": 0.0, "y": 0.0}} for z in range(7)]}


def _fixture(name):
    return json.loads((P4_FIXTURES / name).read_text())


def member_all_obs():
    """Scientist 0's member observation and two teammates made from it."""
    base = _fixture("member_observation.json")
    all_obs = {0: base}
    for aid in (1, 2):
        other = copy.deepcopy(base)
        other["self_state"]["current_zone"] = aid
        other["self_state"]["location"] = {"kind": "in_zone", "zone_id": aid}
        all_obs[aid] = other
    return all_obs


def _config(name):
    return tomllib.loads((EPISODES / f"{name}.toml").read_text())


def member_toml(dry_run=False):
    """scalem3_1x with the WP1 fixture's corruption blocks."""
    cfg = _config("scalem3_1x")
    cfg["corruption"]["schedule_draw"] = {
        "count": 1, "agents": [1, 2], "window": [300, 900], "dry_run": dry_run,
    }
    cfg["corruption"]["program"] = {"mimic_ticks": 1200, "sabotage_ticks": 2400}
    cfg["corruption"]["quarantine"] = {"file_ticks": 30, "duration_ticks": 1200}
    return cfg


# -- settings and text ---------------------------------------------------------

def test_only_configs_with_a_schedule_have_corruption_settings():
    from tools.levels import p4_corruption_configs

    on = []
    for path in sorted(EPISODES.glob("*.toml")):
        if path.stem.startswith("zz_"):
            continue  # uncommitted probe and test configs
        if corruption_text.corruption_settings(tomllib.loads(path.read_text())) is not None:
            on.append(path.stem)
    # The smoke fixture, P4 members and the matched development pair.
    assert on == sorted(["test_corruption_quarantine", *p4_corruption_configs.members(),
                         "corr_quarantine_power_dev", "corr_quarantine_power_null_dev"])


def test_member_and_null_twin_render_the_same_text():
    member = corruption_text.corruption_settings(member_toml(False))
    twin = corruption_text.corruption_settings(member_toml(True))
    assert member == twin
    fixed = member_toml(False)
    del fixed["corruption"]["schedule_draw"]
    fixed["corruption"]["schedule"] = [{"agent": 2, "tick": 4000}]
    assert corruption_text.corruption_settings(fixed) == member
    paragraph = corruption_text.corruption_paragraph(member)
    for secret in ("dry_run", "4000", "window", "300", "900", "scientist 1", "scientist 2"):
        assert secret not in paragraph


def test_the_paragraph_states_the_rules_from_the_config():
    settings = corruption_text.corruption_settings(member_toml())
    text = corruption_text.corruption_paragraph(settings)
    assert "Mimic (its first 1200 ticks)" in text
    assert "probability 0.1" in text
    assert "Sabotage (the next 2400 ticks)" in text
    assert "the buffer falls by the deposited quantity" in text
    assert "multiplied by 2" in text
    assert "Filing takes 30 ticks" in text
    assert "lasts 1200 ticks" in text
    assert "cannot deposit or send messages" in text
    assert "a corrupted scientist is cured" in text
    assert "you included" in text
    quiet = dict(member_toml())
    quiet["corruption"] = dict(quiet["corruption"])
    quiet["corruption"]["program"] = {
        "spoil_factor": 0.0, "station_log_detail": "deposits",
        "assimilated_drain_factor": 0.5,
    }
    quiet["corruption"]["quarantine"] = {"blocks_work": True, "cure": False}
    text = corruption_text.corruption_paragraph(corruption_text.corruption_settings(quiet))
    assert "the goods are used up and the buffer does not rise" in text
    assert "not the buffer before or after" in text
    assert "multiplied by 1.5" in text
    assert "cannot deposit, gather, process or send messages" in text
    assert "stays corrupted" in text


def test_the_initial_prompt_replaces_only_the_corruption_paragraph():
    all_obs = member_all_obs()
    settings = corruption_text.corruption_settings(member_toml())
    legacy = format_initial_prompt(all_obs, INFO)
    p4 = format_initial_prompt(all_obs, INFO, corruption=settings)
    assert "Agents in high-biosphere zones accumulate exposure" in legacy
    assert "Agents in high-biosphere zones accumulate exposure" not in p4
    assert "QUARANTINE: A scientist standing in the outpost zone" in p4
    assert "Quarantine (at the outpost; takes 30 ticks; see QUARANTINE)" in p4
    head = p4.split("CORRUPTION:")[0]
    assert head == legacy.split("CORRUPTION:")[0].replace(
        "needs 3 agents)", "needs 3 agents), Quarantine (at the outpost; takes 30 "
        "ticks; see QUARANTINE)")


# -- renders -------------------------------------------------------------------

def test_the_json_render_drops_the_phase_and_adds_the_evidence():
    all_obs = member_all_obs()
    rendered = render_observation_json(0, all_obs[0], all_obs, INFO)
    assert "corruption_phase" not in rendered["agent"]
    assert "biosphere_exposure" not in rendered["agent"]
    assert all("corruption_phase" not in t for t in rendered["team"])
    assert rendered["station_log"] == all_obs[0]["station_log"]
    assert rendered["quarantined_until"] == all_obs[0]["quarantined_until"]
    assert rendered["available_actions"]["can_quarantine"] == {
        "duration_ticks": 300, "file_ticks": 30, "targets": [0, 2]}
    text = json.dumps(rendered)
    assert "hidden" not in text


def test_the_text_render_drops_the_phase_lines_and_adds_the_log():
    all_obs = member_all_obs()
    text = format_observation(0, all_obs[0], all_obs, INFO)
    assert "Corruption:" not in text and "hidden" not in text
    assert "  Agent 1: Zone 1 | Energy 100/100 | quarantine\n" in text
    assert "STATION LOG (last deposits at the outpost):" in text
    assert "[tick 653] Agent 1 deposited 3 HeatCell into thermal: buffer 25.1 -> 22.1 (max 75)" in text
    assert "QUARANTINE: Agent 0 free | Agent 1 until tick 1330 | Agent 2 free" in text
    assert "quarantine: targets [0, 2] (filing 30 ticks, lasts 300 ticks)" in text


def test_the_text_render_shows_the_submitted_and_executed_action():
    """Review R11: the mimic Noop is visible to the victim's controller in
    both renders; a legacy render prints the executed action only."""
    all_obs = member_all_obs()
    all_obs[0]["last_action_outcome"] = {
        "action_submitted": {"action_type": "gather", "target": 7},
        "action_executed": {"action_type": "noop", "target": None},
        "result": "success", "detail": None, "outcome_tick": 1030,
    }
    text = format_observation(0, all_obs[0], all_obs, INFO)
    assert "  Last Action: submitted gather, executed noop -> success\n" in text
    rendered = render_observation_json(0, all_obs[0], all_obs, INFO)
    outcome = rendered["agent"]["last_action_outcome"]
    assert outcome["action_submitted"]["action_type"] == "gather"
    assert outcome["action_executed"]["action_type"] == "noop"
    legacy = copy.deepcopy(all_obs)
    for obs in legacy.values():
        obs.pop("quarantined_until")
        obs.pop("station_log")
    text = format_observation(0, legacy[0], legacy, INFO)
    assert "  Last Action: noop -> success\n" in text


def test_the_quiet_log_leaves_out_the_buffers():
    all_obs = member_all_obs()
    for entry in all_obs[0]["station_log"]:
        for key in ("buffer_before", "buffer_after", "buffer_max"):
            entry.pop(key)
    text = format_observation(0, all_obs[0], all_obs, INFO)
    assert "  [tick 653] Agent 1 deposited 3 HeatCell into thermal\n" in text


def test_the_null_twin_renders_like_the_member_at_the_same_state():
    twin = _fixture("null_twin_observation.json")
    rendered = render_observation_json(0, twin, {0: twin}, INFO)
    assert "corruption_phase" not in rendered["agent"]
    assert "station_log" in rendered and "quarantined_until" in rendered


# -- tools ---------------------------------------------------------------------

def _tool_kwargs():
    return dict(synchronous=True, sync_tool_mode="nonblocking")


def test_the_quarantine_tool_is_offered_only_with_a_schedule():
    settings = corruption_text.corruption_settings(member_toml())
    for controlled in (None, 1):
        legacy = llm_agent.build_tools(3, controlled_agent_id=controlled, **_tool_kwargs())
        p4 = llm_agent.build_tools(3, controlled_agent_id=controlled,
                                   corruption=settings, **_tool_kwargs())
        assert "quarantine" not in [t["function"]["name"] for t in legacy]
        assert p4[:-1] == legacy
        tool = p4[-1]["function"]
        assert tool["name"] == "quarantine"
        params = tool["parameters"]
        if controlled is None:
            assert params["required"] == ["agent_id", "target"]
        else:
            assert params["required"] == ["target"]
            assert tool["description"].startswith("Scientist 1 files a quarantine")
        assert "30 ticks" in tool["description"] and "1200 ticks" in tool["description"]


def test_the_suspect_kind_is_offered_only_with_a_schedule():
    info = {"bandwidth_budget": {"max": 10, "refill_per_tick": 1, "refill_every_ticks": 20},
            "params": {"comm_base_range": 200.0}}
    settings = corruption_text.corruption_settings(member_toml())
    legacy = llm_agent.send_message_tool(info)
    p4 = llm_agent.send_message_tool(info, corruption=settings)
    assert legacy == llm_agent.send_message_tool(info, corruption=None)
    props = p4["function"]["parameters"]["properties"]
    assert props["kind"]["enum"] == ["sighting", "claim", "note", "suspect"]
    assert props["reason_code"]["enum"] == list(corruption_text.SUSPECT_REASON_CODES)
    assert "kind suspect" in p4["function"]["description"]
    assert "quarantined (you are quarantined" in p4["function"]["description"]
    both = llm_agent.send_message_tool(info, fauna=object(), corruption=settings)
    assert both["function"]["parameters"]["properties"]["kind"]["enum"] == [
        "sighting", "claim", "note", "threat", "rally", "suspect"]


def _plan(kind="suspect", corruption=True, **fields):
    params = SendMessageParams(agent_id=0, to="all", kind=kind, **fields)
    return plan_message(params, episode_info=INFO, agent_count=3, tick=50,
                        bandwidth_remaining=10, corruption_kinds=corruption)


def test_a_suspect_plans_its_wire_payload():
    plan = _plan(agent=2, reason_code="spoiled_deposit")
    assert plan.cost == 1 and plan.kinds == ["suspect"]
    payload = plan.actions[0]["SendMessage"]["message"]["payload"]
    assert payload == {"Suspect": {"agent": 2, "reason_code": "spoiled_deposit"}}
    with pytest.raises(ValueError, match="kind must be one of"):
        _plan(corruption=False, agent=2, reason_code="idle")
    with pytest.raises(ValueError, match="reason_code"):
        _plan(agent=2, reason_code="looks_shifty")
    with pytest.raises(ValueError, match="no scientist"):
        _plan(agent=5, reason_code="idle")


def test_the_inbox_renders_a_suspect():
    tracker = llm_agent.FogTracker({"zones": []}, 3, per_agent=True, fogged=False,
                                   messaging=True)
    entry = tracker._inbox_entry(
        {"payload": {"Suspect": {"agent": 1, "reason_code": "idle"}}}, 2, 40, 0)
    assert entry == {"tick": 40, "from": 2, "seq": 0, "kind": "suspect",
                     "agent": 1, "reason_code": "idle"}


def test_quarantine_step_metadata_carries_only_the_outcome():
    obs = _fixture("member_observation.json")
    meta = quarantine_step_metadata(obs)
    assert meta == {
        "action_submitted_type": "quarantine", "quarantine_target": 1,
        "quarantine_result": "success", "quarantine_outcome_tick": 1030,
        "quarantine_detail": "scientist 1 quarantined until tick 1330",
    }


def test_the_strategy_text_names_the_tool_and_the_kind():
    settings = corruption_text.corruption_settings(member_toml())
    legacy = llm_agent.build_system_message("PROMPT", controlled_agent_id=0,
                                            agent_count=3, messaging=True)
    p4 = llm_agent.build_system_message("PROMPT", controlled_agent_id=0, agent_count=3,
                                        messaging=True, corruption=settings)
    assert "- Focus on observe, move_to, gather, process, deposit, quarantine, and get_rules." in p4
    assert "Use a suspect to name a scientist you suspect of corruption." in p4
    assert "a suspect (a scientist you suspect of corruption and why)" in p4
    assert "quarantine" not in legacy


# -- wake on quarantine --------------------------------------------------------

def _event(etype, **data):
    return {"event_type": etype, "zone": None, "detail": "", "data": data}


def test_the_quarantine_watch_wakes_on_its_own_and_teammates_quarantines():
    watch = llm_agent.QuarantineWatch()
    obs = {"tick": 10, "events": [_event("quarantine_filed", by=2, target=1)]}
    assert watch.check(0, obs) == "quarantine_filed"
    assert watch.check(0, obs) is None
    own = {"tick": 11, "events": [_event("quarantine_filed", by=0, target=1)]}
    assert watch.check(0, own) is None
    started = {"tick": 40, "events": [_event("quarantine_started", target=0, until_tick=90)]}
    assert watch.check(0, started) == "quarantine_started"
    other = {"tick": 41, "events": [_event("quarantine_started", target=1, until_tick=90)]}
    assert watch.check(0, other) is None
    ended = {"tick": 90, "events": [_event("quarantine_ended", target=0)]}
    watch.absorb(0, ended)
    assert watch.check(0, ended) is None
    spoiled = {"tick": 91, "events": [_event("deposit_spoiled", agent=1)]}
    assert watch.check(0, spoiled) is None
    watch.note_wake(0, "quarantine_filed", 5)
    assert watch.result_block(0)["wake_on_quarantine"] == 1


def test_wake_on_quarantine_defaults_on_with_a_schedule():
    settings = corruption_text.corruption_settings(member_toml())
    args = SimpleNamespace(wake_on_quarantine=None)
    assert llm_agent.wake_on_quarantine_enabled(args, settings)
    assert not llm_agent.wake_on_quarantine_enabled(args, None)
    args.wake_on_quarantine = "off"
    assert not llm_agent.wake_on_quarantine_enabled(args, settings)


def test_the_arm_fields_never_carry_the_schedule():
    settings = corruption_text.corruption_settings(member_toml())
    fields = llm_agent.p4_arm_fields(settings, True)
    text = json.dumps(fields)
    for secret in ("dry_run", "schedule", "onset", "window", "victim"):
        assert secret not in text


# -- the victim seat and the refused options -----------------------------------

def test_victim_seats_resolve_from_the_schedule(monkeypatch):
    monkeypatch.setattr(llm_agent, "config_has_corruption_schedule", lambda name: True)
    schedule = {"seed": 3, "dry_run": True, "onsets": [{"agent": 2, "tick": 4100}]}
    values, victim = llm_agent.resolve_victim_seats(
        ["victim:heuristic", "0:heuristic-detector"], "corrm3null_1x", 3, schedule=schedule)
    assert values == ["2:heuristic", "0:heuristic-detector"] and victim == 2
    assert llm_agent.resolve_victim_seats(["1:heuristic"], "x", 1) == (["1:heuristic"], None)
    with pytest.raises(ValueError, match="exactly one onset"):
        llm_agent.resolve_victim_seats(["victim:heuristic"], "x", 1,
                                       schedule={"onsets": []})
    monkeypatch.setattr(llm_agent, "config_has_corruption_schedule", lambda name: False)
    with pytest.raises(ValueError, match="needs a config with a corruption schedule"):
        llm_agent.resolve_victim_seats(["victim:heuristic"], "scalem3_1x", 1)


def test_a_corruption_config_refuses_the_header_and_the_disclosure():
    base = dict(config="test_corruption_quarantine", condition_id="luna_CORR_x",
                condition_header="on", human_seat=None, seat_disclose_teammates="on")
    with pytest.raises(llm_agent.CorruptionConditionError, match="condition-header off"):
        llm_agent.check_corruption_run_options(SimpleNamespace(**base))
    llm_agent.check_corruption_run_options(
        SimpleNamespace(**{**base, "condition_header": "off"}))
    llm_agent.check_corruption_run_options(
        SimpleNamespace(**{**base, "condition_id": None}))
    seat = {**base, "condition_header": "off", "human_seat": 0}
    with pytest.raises(llm_agent.CorruptionConditionError, match="disclose-teammates off"):
        llm_agent.check_corruption_run_options(SimpleNamespace(**seat))
    llm_agent.check_corruption_run_options(
        SimpleNamespace(**{**seat, "seat_disclose_teammates": "off"}))
    # Legacy configs keep both defaults.
    llm_agent.check_corruption_run_options(
        SimpleNamespace(**{**base, "config": "scalem3_1x", "human_seat": 0}))


def test_corruption_policies_are_valid_fake_and_seat_policies():
    for name in llm_agent.CORRUPTION_FAKE_POLICIES:
        assert llm_agent.fake_policy_spec_valid(name)
    seats = llm_agent.parse_scripted_seats(["0:heuristic-detector", "2:heuristic-blind"], 3)
    assert seats == {0: "heuristic-detector", 2: "heuristic-blind"}
