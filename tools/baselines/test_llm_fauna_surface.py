"""The P3 LLM surface for fauna (docs/reboot/p3_design.md section 11, WP4).

Pure tests (no sim): the fauna text is rendered from the config when fauna
is on and is today's text byte for byte when it is off (D10, review R3). The
sim-backed tests of the same surface are in test_llm_fauna_sim.py.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402
from openreward import fauna_text  # noqa: E402
from openreward.observation import _build_game_summary  # noqa: E402

# Every P0 to P2 condition the runners use has fauna off.
FAUNA_OFF_CONFIGS = (
    "level0_1x", "level1_1x", "econ_m133_b50_1x", "econ_m133_1x", "latstress_1x",
    "latshort_1x", "fog_open_1x", "fog_r140_1x", "fog_r100_1x", "fog_r60_1x",
    "deplete_1x", "nonstat_1x", "thaw_econ133_1x", "frontfog_1x", "spec_1x",
    "scalem3_1x", "scalem4_1x", "scale4_1x", "flood_econ133_1x",
)


def _load(name):
    return toml.load(_ROOT / "episodes" / f"{name}.toml")


def _scheduled(base="scalem3_1x", *, threshold=None, draw=True, stalkers=False):
    """A fauna member in the section 5.1 format, built from a base config."""
    cfg = copy.deepcopy(_load(base))
    fauna = cfg["fauna"]
    fauna["natural_spawns"] = False
    if threshold is not None:
        fauna["repel_threshold"] = threshold
    if draw:
        fauna["schedule_draw"] = {
            "kind": "leviathan", "zones": [3], "count": 2, "first_tick": 2000,
            "last_tick": 14000, "min_gap": 2000, "departure_ticks": 1800,
        }
    if stalkers:
        fauna["schedule"] = [
            {"kind": "stalker", "zone": 3, "at_tick": 1},
            {"kind": "stalker", "zone": 1, "at_tick": 1},
        ]
        fauna["stalker_stationary_threshold"] = 45
        fauna["stalker_strike_damage"] = 40.0
    return cfg


@pytest.mark.parametrize("name", FAUNA_OFF_CONFIGS)
def test_fauna_is_off_on_every_p0_to_p2_config(name):
    if not (_ROOT / "episodes" / f"{name}.toml").is_file():
        pytest.skip(f"{name} absent")
    assert fauna_text.fauna_settings(_load(name)) is None


def test_fauna_off_text_is_todays_text():
    assert fauna_text.fauna_paragraph(None) == fauna_text.LEGACY_FAUNA_PARAGRAPH
    assert fauna_text.repel_action_text(None) == fauna_text.LEGACY_REPEL_ACTION
    summary = _build_game_summary(18000)
    assert fauna_text.LEGACY_FAUNA_PARAGRAPH in summary
    assert "Repel (cooperative leviathan defense, needs 3 agents)" in summary
    assert summary == _build_game_summary(18000, fauna=None)
    assert llm_agent.build_system_message("P") == llm_agent.build_system_message(
        "P", fauna=None)
    assert llm_agent.build_tools(2, synchronous=True) == llm_agent.build_tools(
        2, synchronous=True, fauna=None)


def test_a_schedule_or_a_natural_gate_switches_fauna_on():
    settings = fauna_text.fauna_settings(_scheduled())
    assert settings.kinds == ("leviathan",)
    assert settings.scheduled
    assert settings.departure_ticks == (1800,)
    natural = copy.deepcopy(_load("scalem3_1x"))
    natural["fauna"]["leviathan_spawn_chance_per_tick"] = 0.0005
    assert fauna_text.fauna_settings(natural).kinds == ("leviathan",)
    natural["fauna"]["natural_spawns"] = False
    assert fauna_text.fauna_settings(natural) is None
    stalkers = fauna_text.fauna_settings(_scheduled("econ_m133_b50_1x", draw=False,
                                                    stalkers=True))
    assert stalkers.kinds == ("stalker",)


def test_the_leviathan_numbers_come_from_the_config():
    settings = fauna_text.fauna_settings(_scheduled())
    # 100 * 0.10 / 60 * tick_compression 2: the B3b legibility answer.
    assert settings.leviathan_damage_per_tick == pytest.approx(1 / 3)
    paragraph = fauna_text.fauna_paragraph(settings)
    assert "loses 0.333 energy per tick" in paragraph
    assert "1800 ticks after it arrives" in paragraph
    assert "3 different scientists" in paragraph
    assert "30-tick repel" in paragraph
    assert "fewer than 120 ticks apart" in paragraph
    assert "0.025 energy per tick" in paragraph
    assert "No stalkers or grazers appear" in paragraph


def _all_surfaces(cfg):
    settings = fauna_text.fauna_settings(cfg)
    summary = _build_game_summary(18000, tick_compression=2.0, fauna=settings)
    central = llm_agent.build_tools(3, synchronous=True, sync_tool_mode="nonblocking",
                                    fauna=settings)
    mine = llm_agent.build_tools(3, synchronous=True, sync_tool_mode="nonblocking",
                                 controlled_agent_id=1, fauna=settings)
    system = llm_agent.build_system_message(
        summary, controlled_agent_id=1, agent_count=3, clock_mode="paused",
        fauna=settings,
    )
    repel = {
        "central": next(t for t in central if t["function"]["name"] == "repel"),
        "mine": next(t for t in mine if t["function"]["name"] == "repel"),
    }
    return settings, system, repel


def test_a_threshold_two_config_renders_two_everywhere():
    cfg = _scheduled(threshold=2)
    settings, system, repel = _all_surfaces(cfg)
    assert settings.repel_threshold == 2
    texts = [system, json.dumps(repel)]
    for text in texts:
        assert "3 agents" not in text
        assert "3 scientists" not in text
        assert "3 different" not in text
    assert "2 different scientists must each complete a repel" in system
    assert "2 different scientists each complete a 30-tick repel" in system
    assert "2 different agents" in repel["central"]["function"]["description"]
    assert "2 different scientists" in repel["mine"]["function"]["description"]
    assert "A repel order repeats while it can continue" in system
    for tool in (repel["central"], repel["mine"]):
        assert "order repeats after each completion" in tool["function"]["description"]
        assert "Observe and messages do not" in tool["function"]["description"]
    assert "repel, and get_rules" in system
    assert fauna_text.LEGACY_FAUNA_PARAGRAPH not in system


def test_the_stalker_member_states_its_threshold_and_damage():
    cfg = _scheduled("econ_m133_b50_1x", draw=False, stalkers=True)
    settings, system, _ = _all_surfaces(cfg)
    assert "stood still in its zone for 45 ticks" in system
    assert "strikes for 40 energy" in system
    assert "retreats for 120 ticks" in system
    assert "No leviathans or grazers appear" in system
    assert "stalker's zone invites a hunt" in system


def test_the_fauna_text_never_states_the_schedule():
    cfg = _scheduled()
    _, system, repel = _all_surfaces(cfg)
    text = system + json.dumps(repel)
    for leak in ("2000", "14000", "min_gap", "first_tick", "schedule", "zone 3",
                 "arrivals"):
        assert leak not in text, leak


# -- D11: the JSON observation keeps fauna id and zone, carries the 0.8.0
# fields, and never drops a leviathan or a fauna targeting the reader --

from openreward.observation import _format_fauna, render_observation_json  # noqa: E402

LEVIATHAN_080 = {
    "fauna_id": 41, "position": {"x": 60.0, "y": -80.0}, "current_zone": 3,
    "fauna_type": "leviathan", "behavior_state": "patrolling",
    "apparent_target": None, "departs_in_ticks": 900, "repel_points": 1,
    "repel_window_remaining": 80,
}
STALKER_070 = {
    "fauna_id": 7, "position": {"x": 1.0, "y": 2.0}, "current_zone": 1,
    "fauna_type": "stalker", "behavior_state": "hunting", "apparent_target": 0,
}


def _obs(fauna, **extra):
    return {
        "tick": 100,
        "self_state": {"current_zone": 0, "energy": 90.0, "inventory": []},
        "base_status": {},
        "available_actions": {},
        "visible_fauna": fauna,
        **extra,
    }


_INFO = {"params": {"repel_threshold": 3, "tick_compression": 2.0}}


def test_the_json_observation_keeps_fauna_id_zone_and_the_080_fields():
    out = render_observation_json(0, _obs([LEVIATHAN_080]), {}, _INFO)
    assert out["visible_fauna"] == [{
        "fauna_id": 41, "zone_id": 3, "fauna_type": "leviathan",
        "behavior_state": "patrolling", "apparent_target": None,
        "departs_in_ticks": 900, "repel_points": 1,
        "repel_window_remaining": 80, "repel_threshold": 3,
    }]


def test_a_070_wire_fauna_renders_without_the_new_fields():
    out = render_observation_json(0, _obs([STALKER_070]), {}, _INFO)
    assert out["visible_fauna"] == [{
        "fauna_id": 7, "zone_id": 1, "fauna_type": "stalker",
        "behavior_state": "hunting", "apparent_target": 0,
    }]
    ready = dict(STALKER_070, strike_ready=False)
    out = render_observation_json(0, _obs([ready]), {}, _INFO)
    assert out["visible_fauna"][0]["strike_ready"] is False


def test_no_fauna_means_no_fauna_key():
    assert "visible_fauna" not in render_observation_json(0, _obs([]), {}, _INFO)


def test_a_truncated_observation_still_carries_the_leviathan_and_the_hunter():
    grazers = [
        {"fauna_id": 100 + i, "current_zone": 2, "fauna_type": "grazer",
         "behavior_state": "patrolling", "apparent_target": 1}
        for i in range(30)
    ]
    obs = _obs([*grazers, LEVIATHAN_080, STALKER_070])
    rendered = render_observation_json(0, obs, {}, _INFO)
    rendered["world"] = [{"zone_id": z, "resources": ["x" * 40] * 5} for z in range(8)]
    rendered["events"] = ["e" * 50] * 5
    full = len(json.dumps(rendered, separators=(",", ":")))
    fitted = json.loads(llm_agent._fit_observation_json(rendered, full // 3))
    kept = fitted["visible_fauna"]
    assert {f["fauna_id"] for f in kept} == {41, 7}
    dropped = fitted["_truncated"]
    assert "world" in dropped
    assert dropped.index("world") < dropped.index(llm_agent.FAUNA_PARTIAL_DROP)
    assert "visible_fauna" not in dropped


def test_fauna_goes_after_world_in_the_truncation_order():
    order = llm_agent._JSON_TRUNCATION_ORDER
    assert order.index("visible_fauna") > order.index("world")
    assert order.index("visible_fauna") > order.index("team")


def test_the_text_form_shows_the_leviathan_countdown_and_progress():
    text = _format_fauna([LEVIATHAN_080, STALKER_070])
    assert text.startswith(
        "leviathan in zone 3 (departs in 900 ticks, repel points 1, "
        "80 ticks left in window)")
    assert "1 stalker (hunting agent_0)" in text
    # A 0.7.0 wire renders exactly as before.
    old = dict(LEVIATHAN_080)
    for key in ("departs_in_ticks", "repel_points", "repel_window_remaining"):
        old.pop(key)
    assert _format_fauna([old]) == "1 leviathan (patrolling)"
    assert _format_fauna([dict(STALKER_070, strike_ready=False)]) == (
        "1 stalker (hunting agent_0, not ready to strike)")


# -- The A1 arm's message kinds: threat (FaunaAlert) and rally (Rally) --

from openreward.server import SendMessageParams, plan_message  # noqa: E402

_ZONES_INFO = {"zones": [{"zone_id": z, "position": {"x": 10.0 * z, "y": 0.0}}
                         for z in range(7)]}


def _plan(fauna_kinds=True, **fields):
    params = SendMessageParams(agent_id=0, **fields)
    return plan_message(params, episode_info=_ZONES_INFO, agent_count=3, tick=500,
                        bandwidth_remaining=10, fauna_kinds=fauna_kinds)


def test_a_threat_and_a_rally_build_their_wire_payloads():
    threat = _plan(to="all", kind="threat", zone=3, fauna_type="Leviathan")
    assert threat.cost == 1
    assert threat.kinds == ["threat"]
    assert threat.actions[0]["SendMessage"]["message"]["payload"] == {
        "FaunaAlert": {"zone_id": 3, "fauna_type": "leviathan"}}
    assert threat.actions[0]["SendMessage"]["target"] == "Broadcast"
    rally = _plan(to=2, kind="rally", zone=3, at_tick=900)
    assert rally.cost == 2
    assert rally.actions[0]["SendMessage"]["message"]["payload"] == {
        "Rally": {"zone_id": 3, "at_tick": 900}}
    assert rally.summary == "send_message(rally Z3 at 900 -> 2)"
    both = _plan(to="all", kind="rally", zone=3, at_tick=900, note="come now")
    assert both.cost == 3 and both.kinds == ["rally", "note"]


@pytest.mark.parametrize("fields, reason", [
    ({"kind": "threat", "zone": 3}, "fauna_type"),
    ({"kind": "threat", "zone": 3, "fauna_type": "dragon"}, "fauna_type"),
    ({"kind": "rally", "zone": 3}, "at_tick"),
    ({"kind": "rally", "at_tick": 9}, "zone"),
    ({"kind": "threat", "zone": 99, "fauna_type": "stalker"}, "does not exist"),
])
def test_an_incomplete_threat_or_rally_is_refused(fields, reason):
    with pytest.raises(ValueError, match=reason):
        _plan(to="all", **fields)


def test_without_fauna_the_new_kinds_are_refused():
    with pytest.raises(ValueError, match="sighting, claim, note, got"):
        _plan(fauna_kinds=False, to="all", kind="rally", zone=3, at_tick=9)


def test_the_send_message_tool_offers_the_kinds_only_with_fauna():
    info = {"bandwidth_budget": {"max": 10, "refill_per_tick": 1},
            "params": {"comm_base_range": 200.0}}
    p1 = llm_agent.send_message_tool(info)
    assert p1 == llm_agent.send_message_tool(info, fauna=None)
    assert "threat" not in json.dumps(p1)
    settings = fauna_text.fauna_settings(_scheduled())
    a1 = llm_agent.send_message_tool(info, fauna=settings)
    props = a1["function"]["parameters"]["properties"]
    assert props["kind"]["enum"] == ["sighting", "claim", "note", "threat", "rally"]
    assert props["fauna_type"]["enum"] == ["leviathan", "stalker", "grazer"]
    assert "at_tick" in props
    text = a1["function"]["description"]
    assert "kind threat" in text and "costs 1 unit" in text
    assert "kind rally" in text and "costs 2 units" in text


def test_the_inbox_reads_a_threat_and_a_rally():
    tracker = llm_agent.FogTracker(_ZONES_INFO, 3, per_agent=True, fogged=True,
                                   messaging=True)
    threat = tracker._inbox_entry(
        {"payload": {"FaunaAlert": {"zone_id": 3, "fauna_type": "Leviathan"}}},
        1, 400, 0)
    assert threat == {"tick": 400, "from": 1, "seq": 0, "kind": "threat",
                      "zone": 3, "fauna_type": "leviathan"}
    rally = tracker._inbox_entry(
        {"payload": {"Rally": {"zone_id": 3, "at_tick": 900}}}, 2, 401, 0)
    assert rally == {"tick": 401, "from": 2, "seq": 0, "kind": "rally",
                     "zone": 3, "at_tick": 900}


def test_the_a1_preamble_and_strategy_name_the_new_kinds():
    settings = fauna_text.fauna_settings(_scheduled())
    plain = llm_agent.build_system_message(
        "P", controlled_agent_id=0, agent_count=3, clock_mode="paused",
        messaging=True)
    a1 = llm_agent.build_system_message(
        "P", controlled_agent_id=0, agent_count=3, clock_mode="paused",
        messaging=True, fauna=settings)
    assert "a rally (a zone and the tick to meet there)" in a1
    assert "a rally to name a zone and a tick to meet there" in a1
    assert "rally" not in plain


# -- Wake on threat: the edge detector --


def _seen(fauna, *, zone=3, events=()):
    return {"self_state": {"current_zone": zone,
                           "location": {"kind": "in_zone", "zone_id": zone}},
            "visible_fauna": fauna, "events": list(events)}


def test_a_new_leviathan_in_view_wakes_once():
    watch = llm_agent.ThreatWatch()
    watch.absorb(0, _seen([]))
    assert watch.check(0, _seen([LEVIATHAN_080])) == llm_agent.THREAT_LEVIATHAN_SEEN
    assert watch.check(0, _seen([LEVIATHAN_080])) is None


def test_a_leviathan_already_seen_when_the_scientist_decided_does_not_wake():
    watch = llm_agent.ThreatWatch()
    watch.absorb(0, _seen([LEVIATHAN_080]))
    assert watch.check(0, _seen([LEVIATHAN_080])) is None


def test_being_targeted_wakes_on_each_new_hunt():
    watch = llm_agent.ThreatWatch()
    watch.absorb(0, _seen([dict(STALKER_070, apparent_target=None)]))
    assert watch.check(0, _seen([STALKER_070])) == llm_agent.THREAT_TARGETED
    assert watch.check(0, _seen([STALKER_070])) is None
    assert watch.check(0, _seen([dict(STALKER_070, apparent_target=None)])) is None
    assert watch.check(0, _seen([STALKER_070])) == llm_agent.THREAT_TARGETED
    # A fauna targeting a teammate is not a threat to this scientist.
    assert watch.check(1, _seen([STALKER_070])) is None


def test_a_repel_completing_in_the_scientists_zone_wakes_it():
    watch = llm_agent.ThreatWatch()
    watch.absorb(0, _seen([LEVIATHAN_080], zone=3))
    more = dict(LEVIATHAN_080, repel_points=2)
    assert watch.check(0, _seen([more], zone=3)) == llm_agent.THREAT_REPEL_COMPLETED
    assert watch.check(0, _seen([more], zone=3)) is None
    # Progress in a zone the scientist is not standing in does not wake it.
    other = llm_agent.ThreatWatch()
    other.absorb(0, _seen([LEVIATHAN_080], zone=0))
    assert other.check(0, _seen([more], zone=0)) is None
    # Nor on a route; the repelled event names the zone it stands in.
    repelled = {"event_type": "leviathan_repelled", "zone": 3, "detail": ""}
    fresh = llm_agent.ThreatWatch()
    fresh.absorb(0, _seen([LEVIATHAN_080]))
    assert fresh.check(0, _seen([], events=[repelled])) == (
        llm_agent.THREAT_REPEL_COMPLETED)


def test_wake_on_threat_defaults_to_the_fauna_switch():
    import argparse

    settings = fauna_text.fauna_settings(_scheduled())
    assert llm_agent.wake_on_threat_enabled(argparse.Namespace(), settings)
    assert not llm_agent.wake_on_threat_enabled(argparse.Namespace(), None)
    off = argparse.Namespace(wake_on_threat="off")
    assert not llm_agent.wake_on_threat_enabled(off, settings)
    on = argparse.Namespace(wake_on_threat="on")
    assert llm_agent.wake_on_threat_enabled(on, None)


def test_repel_step_metadata_reads_the_outcome_and_the_080_accumulator():
    from openreward.server import repel_step_metadata

    obs = _seen([dict(LEVIATHAN_080, repel_points=2)])
    obs["last_action_outcome"] = {
        "action_submitted": {"action_type": "repel", "target": 3},
        "action_executed": {"action_type": "repel", "target": 3},
        "result": "success", "detail": "repel contribution added",
        "outcome_tick": 1130,
    }
    meta = repel_step_metadata(obs)
    assert meta == {
        "repel_zone": 3, "repel_result": "success", "repel_outcome_tick": 1130,
        "repel_detail": "repel contribution added",
        "leviathan": {"fauna_id": 41, "zone_id": 3, "repel_points": 2,
                      "repel_window_remaining": 80, "departs_in_ticks": 900},
    }
    obs["last_action_outcome"]["action_executed"]["action_type"] = "gather"
    obs["last_action_outcome"]["action_submitted"]["action_type"] = "gather"
    assert repel_step_metadata(obs) == {}


@pytest.mark.parametrize("spec, expected", [
    ("heuristic-rally", ("rally", "heuristic")),
    ("heuristic-rally-oracle", ("rally-oracle", "heuristic")),
    ("heuristic-avoid-mem", ("avoid", "heuristic-mem")),
    ("heuristic-rally-comms", ("rally", "heuristic-comms")),
    ("heuristic-rally-comms-mis", ("rally", "heuristic-comms-mis")),
    ("heuristic-threat-mis", ("threat", "heuristic-mis")),
    ("heuristic-threat-oracle", ("threat-oracle", "heuristic")),
    ("heuristic-comms", (None, "heuristic-comms")),
    ("heuristic", (None, "heuristic")),
])
def test_fauna_policy_specs_split_into_mode_and_base(spec, expected):
    assert llm_agent.split_fauna_policy(spec) == expected


def test_fauna_policies_are_valid_fake_policies_and_seats():
    for spec in llm_agent.fauna_policy_names():
        assert llm_agent.fake_policy_spec_valid(spec), spec
    seats = llm_agent.parse_scripted_seats(
        ["1:heuristic-rally", "2:heuristic-rally-comms-mis"], 3)
    assert seats == {1: "heuristic-rally", 2: "heuristic-rally-comms-mis"}
    with pytest.raises(ValueError):
        llm_agent.parse_scripted_seats(["1:heuristic-dance"], 3)
    assert not llm_agent.fake_policy_spec_valid("heuristic-dance")


def test_a_mistake_rate_applies_to_the_marked_rally_seat_alone():
    """P3 B3: two rally seats, seat 2 mistaken; a lone unmarked fauna seat
    still takes the rate, as before."""
    import argparse

    mistake = {"rate": 0.03, "schedule": "tick", "turn_ticks": 64.0}
    team = llm_agent.parse_scripted_seats(
        ["1:heuristic-rally", "2:heuristic-rally-mis"], 3)
    assert llm_agent.seat_mistake_for(team[1], team, mistake) is None
    assert llm_agent.seat_mistake_for(team[2], team, mistake) == mistake
    lone = {2: "heuristic-rally"}
    assert llm_agent.seat_mistake_for(lone[2], lone, mistake) == mistake
    assert llm_agent.seat_mistake_for(team[2], team, None) is None
    args = argparse.Namespace(
        scripted_seat=["1:heuristic-rally", "2:heuristic-rally-mis"],
        scripted_seat_mistake_rate=0.03, scripted_seat_mistake_schedule="tick",
        scripted_seat_mistake_turn_ticks=None,
    )
    assert llm_agent.check_scripted_seat_mistake(args) is None


def test_a_fauna_seat_without_wp3_says_what_it_needs(monkeypatch):
    import heuristic_fake_policy

    monkeypatch.setitem(sys.modules, "fauna_policy", None)
    with pytest.raises(RuntimeError, match="fauna_policy.py"):
        heuristic_fake_policy.make_fauna_policy(
            "rally", env=object(), agent_id=0, agent_count=3)


def test_the_fake_policy_turns_fauna_messages_into_tool_calls():
    import heuristic_fake_policy

    rally = {"SendMessage": {"target": {"Agent": 2}, "message": {
        "sender": 0, "tick": 5, "payload": {"Rally": {"zone_id": 3, "at_tick": 400}}}}}
    alert = {"SendMessage": {"target": "Broadcast", "message": {
        "sender": 0, "tick": 5,
        "payload": {"FaunaAlert": {"zone_id": 3, "fauna_type": "Leviathan"}}}}}
    assert heuristic_fake_policy._message_call(rally, {}) == {
        "to": 2, "kind": "rally", "zone": 3, "at_tick": 400}
    assert heuristic_fake_policy._message_call(alert, {}) == {
        "to": "all", "kind": "threat", "zone": 3, "fauna_type": "leviathan"}


def test_the_p3_arm_fields_never_carry_the_schedule():
    fields = llm_agent.p3_arm_fields(fauna_text.fauna_settings(_scheduled()), True)
    assert fields["wake_on_threat"] == "on"
    assert fields["fauna"]["repel_threshold"] == 3
    text = json.dumps(fields)
    for leak in ("first_tick", "last_tick", "min_gap", "zones", "at_tick"):
        assert leak not in text
