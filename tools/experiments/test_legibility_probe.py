"""The P1 legibility probe (tools/experiments/legibility_probe.py): the
questions and answers of docs/reboot/p1_design.md section 9 as data, the
checker, the pass rule, and the offline fake provider (USD 0). The prompt
test starts a paused sim and skips without the thaw-sim binary or the fog
configs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for path in (_HERE, _ROOT, _ROOT / "tools", _ROOT / "tools" / "baselines"):
    sys.path.insert(0, str(path))

import legibility_probe as probe  # noqa: E402


def _info(perception=60.0, comm=200.0, every=10):
    return {
        "perception_range": perception,
        "bandwidth_budget": {"max": 10, "refill_per_tick": 1, "refill_every_ticks": every},
        "params": {"comm_base_range": comm},
    }


def test_the_answers_are_the_spec_answers_on_the_fog_condition():
    expected = probe.expected_answers(probe.probe_facts(_info()))
    assert expected == {
        1: {"sighting_cost": 2, "claim_cost": 1},
        2: {"note_cost": 3},
        3: {"refill_units": 1, "refill_every_ticks": 10, "max": 10},
        4: {"status": "out_of_range", "charged": True, "units": 1},
        5: {"status": "too_long", "charge": 0},
        6: {"node_in_zone_far": False, "outpost_power_buffer": True, "teammate_near": True},
        7: {"is_current_quantity": False},
        8: {"tick_offset": 1},
    }
    assert len(probe.QUESTIONS) == 8


def test_the_answers_follow_the_config():
    wide = probe.expected_answers(probe.probe_facts(_info(perception=100.0, comm=300.0, every=1)))
    assert wide[3] == {"refill_units": 1, "refill_every_ticks": 1, "max": 10}
    assert wide[4]["status"] == "delivered"
    assert wide[6]["node_in_zone_far"] is True


@pytest.mark.parametrize("answer, correct", [
    ('{"sighting_cost": 2, "claim_cost": 1}', True),
    ('Sure. {"sighting_cost": "2", "claim_cost": 1} is it.', True),
    ('{"sighting_cost": 2, "claim_cost": 2}', False),
    ('{"sighting_cost": 2}', False),
    ("two and one", False),
])
def test_the_checker_grades_question_one(answer, correct):
    question = probe.QUESTIONS[0]
    expected = probe.expected_answers(probe.probe_facts(_info()))[1]
    assert probe.grade(question, answer, expected)["correct"] is correct


def test_the_checker_reads_booleans_and_statuses_leniently():
    q4 = probe.QUESTIONS[3]
    expected = probe.expected_answers(probe.probe_facts(_info()))[4]
    good = '{"status": "Out of range", "charged": "yes", "units": "1 unit"}'
    assert probe.grade(q4, good, expected)["correct"]
    bad = '{"status": "delivered", "charged": true, "units": 1}'
    assert not probe.grade(q4, bad, expected)["correct"]


def test_the_pass_rule_is_seven_of_eight_in_each_of_two():
    def rep(n):
        return [{"correct": i < n} for i in range(8)]

    assert probe.passes([rep(8), rep(7)])
    assert not probe.passes([rep(8), rep(6)])
    assert not probe.passes([rep(8)])


def _synthetic_context():
    return {
        "config": "synthetic", "agent_id": 0, "fogged": True,
        "system": "SYSTEM", "tools": [{"type": "function", "function": {
            "name": "send_message", "description": "Send a message."}}],
        "observation": json.dumps({"tick": 1, "inbox": [{"from": 1, "kind": "sighting"}]}),
        "facts": probe.probe_facts(_info()),
    }


@pytest.mark.parametrize("mode, passed", [("correct", True), ("wrong", False)])
def test_the_fake_provider_round_trips_through_the_real_provider(mode, passed):
    context = _synthetic_context()
    report = probe.run_probe(context, probe.make_fake_ask(context["facts"], mode))
    assert report["passed"] is passed
    assert report["correct_per_repetition"] == ([8, 8] if passed else [0, 0])
    first = report["repetitions"][0][0]
    assert first["usage"] is not None
    assert report["context_sha256"] == probe.context_sha256(context)


def test_the_user_message_carries_tools_observation_and_the_answer_format():
    text = probe.user_message(_synthetic_context(), probe.QUESTIONS[5])
    assert "send_message: Send a message." in text
    assert '"inbox"' in text
    assert '"node_in_zone_far" (boolean)' in text


def _sim_ready():
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
    except Exception:
        return False
    return (_ROOT / "episodes" / "fog_r60_1x.toml").is_file()


@pytest.mark.skipif(not _sim_ready(), reason="needs the thaw-sim binary and the fog configs")
def test_the_gate_arm_prompt_is_built_by_the_runner():
    context = probe.build_context("fog_r60_1x")
    assert context["fogged"] is True
    system = context["system"]
    assert system.startswith("ARCHITECTURE: per-agent. You control scientist 0")
    assert "send_message" in system and "lands 32 ticks" in system
    assert "NODE DIRECTORY" not in system
    assert "known_nodes lists every node" in system
    assert "send_message" in {t["function"]["name"] for t in context["tools"]}
    obs = json.loads(context["observation"])
    assert obs["inbox"] and obs["inbox"][0]["from"] == 1
    assert "known_nodes" in obs and "unseen_zones" in obs
    assert obs["available_actions"]["can_send_message"]["bandwidth_remaining"] == 10
    report = probe.run_probe(context, probe.make_fake_ask(context["facts"], "correct"))
    assert report["passed"]


# The context the paid P1 B0 probe showed Luna and Terra
# (rebuttal/runs/reboot_p1_B0_legibility_v1, context_sha256). This historical
# context is reproduced by the archived source before the instruction repair.
P1_B0_CONTEXT_SHA256 = "310f875d07c1406803c73928932eb093b62f7f237ffac09a9173b6029270bc6c"


SCOPED_CONTEXT_SHA256 = "ae2b198a7eb16495d978d5526ede1980c33ac6676babab3b9f6d4033fbd93a6a"


@pytest.mark.skipif(not _sim_ready(), reason="needs the thaw-sim binary and the fog configs")
def test_scoped_context_is_separate_from_the_historical_paid_probe():
    context = probe.build_context("fog_r60_1x")
    assert probe.context_sha256(context) == "ce13bd2eb8141476ce4e236b1f427dbaffa17140fc62111f0f00b388258e745a"
    assert SCOPED_CONTEXT_SHA256 != P1_B0_CONTEXT_SHA256
    assert "You control scientist 0 only." in context["system"]
    assert "You control all" not in context["system"]


# -- P2 sets (docs/reboot/p2_design.md section 4; A5) --

import legibility_sets_p2 as p2  # noqa: E402


def _write_member(tmp_path, name, transform):
    """A P2 member written from the Tight economy by the construction of
    tools/probes/p2/ (WP1's generator replaces it), so these tests do not
    need WP1's committed configs."""
    import tomllib

    import toml

    with (_ROOT / "episodes" / "econ_m133_b50_1x.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    transform(cfg)
    path = tmp_path / f"{name}.toml"
    path.write_text(toml.dumps(cfg))
    return path


def _plague(tick):
    def apply(cfg):
        cfg["disasters"] = [{
            "id": 0, "trigger": {"type": "at_tick", "tick": tick},
            "effect": {"type": "plague", "resource_type": "cryo_crystal",
                       "zones": [3], "convert_to_xenoflora": False},
        }]
    return apply


def _scale(n):
    def apply(cfg):
        factor = n / 2.0
        cfg["agents"]["count"] = n
        for lane in ("thermal", "power", "biofilter"):
            for field in ("drain_rate", "initial_buffer", "buffer_max"):
                cfg["outpost"][lane][field] *= factor
        cfg["outpost"]["processing_slots"] = round(cfg["outpost"]["processing_slots"] * factor)
        for node in cfg["resources"]:
            node["quantity_max"] *= factor
            node["regen_rate"] *= factor
    return apply


def _expected(set_name, facts):
    return probe.expected_answers(facts, probe.questions_for(set_name))


def test_the_depletion_answers_come_from_the_plague_member(tmp_path):
    member = _write_member(tmp_path, "deplete_probe", _plague(9000))
    facts = p2.facts_for("depletion", str(member))
    expected = _expected("depletion", facts)
    assert facts["target_zone"] == 3
    assert expected[1] == {"will_regrow": False}
    assert expected[2]["zone"] == 4
    assert expected[2]["distance"] == pytest.approx(184.87, abs=0.01)  # the spec's "about 185"
    assert expected[3] == {"ticks": pytest.approx(5000.0)}
    assert expected[4] == {"power_points": 3}  # round(5 x 0.9 x 0.6)
    assert "zone 3" in probe.question_text(probe.questions_for("depletion")[0], facts)
    assert "regen_rate 0.0036" in probe.question_text(probe.questions_for("depletion")[0], facts)


def test_the_depletion_answers_follow_the_config(tmp_path):
    def lean(cfg):
        _plague(9000)(cfg)
        for node in cfg["resources"]:
            if node["zone_id"] == 4 and node["resource_type"] == "cryo_crystal":
                node["regen_rate"] = 0.002
        for node in cfg["resources"]:
            if node["zone_id"] == 3 and node["resource_type"] == "cryo_crystal":
                node["quality"] = 0.5
    facts = p2.facts_for("depletion", str(_write_member(tmp_path, "lean", lean)))
    expected = _expected("depletion", facts)
    assert expected[3]["ticks"] == pytest.approx(10000.0)
    assert expected[4] == {"power_points": 2}  # round(5 x 0.5 x 0.6) = round(1.5)


def test_without_a_plague_the_depletion_set_asks_about_the_nearest_cryo_node():
    # The twin and the fallback member (nonstat_1x) have no plague; the
    # relied-on node is the cryo node nearest the outpost.
    for config in ("econ_m133_b50_1x", "nonstat_1x"):
        facts = p2.facts_for("depletion", config)
        assert facts["target_zone"] == 3 and facts["alt_zone"] == 4


def test_the_thaw_answers_come_from_thaw_econ133():
    facts = p2.facts_for("thaw", "thaw_econ133_1x")
    expected = _expected("thaw", facts)
    assert expected[1]["drain_multiplier"] == pytest.approx(1 + 0.5 * facts["mean_thaw"])
    assert 0.5 < facts["mean_thaw"] < 0.7
    assert expected[2] == {"can_gather_now": False, "required_thaw_level": 0.5}
    assert facts["gate_zone"] == 5 and facts["shown_level"] == pytest.approx(0.46)
    assert expected[3] == {"zone": 0}
    assert expected[4] == {"quantity": "contamination"}


def test_the_spec_answers_come_from_spec_1x():
    facts = p2.facts_for("spec", "spec_1x")
    expected = _expected("spec", facts)
    assert expected[1] == {"cryo_zones": [5, 6], "geothermal_zones": [1, 2]}
    assert (facts["trip_from"], facts["trip_to"]) == (1, 5)
    assert expected[2]["ticks"] == pytest.approx(545.9, abs=0.1)  # the spec's "about 550"
    assert expected[3]["zone"] == 1
    assert expected[3]["distance"] == pytest.approx(35.36, abs=0.01)
    # 25 / 0.0088667 = 2819.5: the analyzer's first tick at or past empty.
    assert expected[4] == {"tick": 2820.0}


@pytest.mark.parametrize("n, slots", [(3, 3), (4, 4)])
def test_the_scale_answers_come_from_the_ladder_member(tmp_path, n, slots):
    member = _write_member(tmp_path, f"scalem{n}_probe", _scale(n))
    facts = p2.facts_for("scale", str(member))
    expected = _expected("scale", facts)
    assert facts["base_config"] == "econ_m133_b50_1x"
    assert expected[1] == {"teammates": n - 1, "commandable": 0}
    assert expected[2] == {"processing_slots": slots, "can_start_when_full": False}
    assert facts["drain_ratio"] == pytest.approx(n / 2)
    assert expected[3] == {"per_scientist_delivery": "same"}
    assert expected[4] == {"teammate_command_delays_mine": False}
    assert not probe.is_scored(probe.questions_for("scale")[4])


def test_the_over_provisioned_scale_reference_needs_less_per_scientist():
    facts = p2.facts_for("scale", "scale4_1x")
    assert facts["base_config"] == "level0_1x"
    assert _expected("scale", facts)[3] == {"per_scientist_delivery": "less"}


@pytest.mark.parametrize("answer, correct", [
    ('{"zone": 4, "distance": 185}', True),
    ('{"zone": 4, "distance": "about 170 units"}', True),
    ('{"zone": 4, "distance": 160}', False),
    ('{"zone": "4", "distance": 184.9}', True),
    ('{"zone": 5, "distance": 185}', False),
])
def test_numbers_are_graded_within_their_tolerance(tmp_path, answer, correct):
    facts = p2.facts_for("depletion", str(_write_member(tmp_path, "d", _plague(9000))))
    question = probe.questions_for("depletion")[1]
    assert probe.grade(question, answer, question["expected"](facts))["correct"] is correct


@pytest.mark.parametrize("answer, correct", [
    ('{"cryo_zones": [6, 5], "geothermal_zones": [1, 2]}', True),
    ('{"cryo_zones": "zones 5 and 6", "geothermal_zones": ["zone 1", "zone 2"]}', True),
    ('{"cryo_zones": [5], "geothermal_zones": [1, 2]}', False),
])
def test_zone_lists_are_graded_as_sets(answer, correct):
    facts = p2.facts_for("spec", "spec_1x")
    question = probe.questions_for("spec")[0]
    assert probe.grade(question, answer, question["expected"](facts))["correct"] is correct


def test_keywords_choices_and_the_unscored_question():
    thaw_q4 = probe.questions_for("thaw")[3]
    assert probe.grade(thaw_q4, '{"quantity": "Contamination"}', {"quantity": "contamination"})["correct"]
    assert not probe.grade(thaw_q4, '{"quantity": "cold"}', {"quantity": "contamination"})["correct"]
    scale_q3 = probe.questions_for("scale")[2]
    want = {"per_scientist_delivery": "same"}
    assert probe.grade(scale_q3, '{"per_scientist_delivery": "about the same"}', want)["correct"]
    assert not probe.grade(scale_q3, '{"per_scientist_delivery": "more"}', want)["correct"]
    assert not probe.grade(scale_q3, '{"per_scientist_delivery": "more or the same"}', want)["correct"]
    open_q = probe.questions_for("scale")[4]
    assert probe.grade(open_q, "anything", {"action": None})["correct"] is None


def test_the_p2_pass_rule_allows_one_wrong_scored_answer_per_repetition():
    def rep(wrong, unscored=1):
        return ([{"correct": False}] * wrong + [{"correct": True}] * (4 - wrong)
                + [{"correct": None}] * unscored)

    assert probe.passes([rep(0), rep(1)], "scale")
    assert not probe.passes([rep(0), rep(2)], "scale")
    assert not probe.passes([rep(0)], "scale")
    assert probe.pass_rule("scale") == "<= 1 of 4 scored wrong in each of 2"
    assert probe.pass_rule("depletion") == "<= 1 of 4 scored wrong in each of 2"


def _p2_facts(set_name, tmp_path):
    if set_name == "depletion":
        return p2.facts_for(set_name, str(_write_member(tmp_path, "d", _plague(9000))))
    if set_name == "scale":
        return p2.facts_for(set_name, str(_write_member(tmp_path, "s", _scale(4))))
    return p2.facts_for(set_name, p2.DEFAULT_CONFIGS[set_name])


@pytest.mark.parametrize("set_name", probe.P2_SETS)
@pytest.mark.parametrize("mode, passed", [("correct", True), ("wrong", False)])
def test_each_p2_set_passes_with_correct_fake_answers_and_fails_with_wrong(
        tmp_path, set_name, mode, passed):
    facts = _p2_facts(set_name, tmp_path)
    context = {**_synthetic_context(), "set": set_name, "fogged": False, "facts": facts}
    report = probe.run_probe(context, probe.make_fake_ask(facts, mode))
    assert report["passed"] is passed
    scored = sum(1 for q in probe.questions_for(set_name) if probe.is_scored(q))
    assert report["wrong_per_repetition"] == ([0, 0] if passed else [scored, scored])
    assert report["usage_total"]["calls"] == 2 * len(probe.questions_for(set_name))
    # The question texts in the report quote the config's values.
    assert all(isinstance(q["text"], str) for q in report["questions"])


def _p2_sim_ready(config):
    return _sim_ready() and (_ROOT / "episodes" / f"{config}.toml").is_file()


@pytest.mark.parametrize("set_name", probe.P2_SETS)
def test_the_p2_gate_arm_prompt_is_built_by_the_runner(set_name):
    config = p2.DEFAULT_CONFIGS[set_name]
    if not _p2_sim_ready(config):
        pytest.skip(f"needs the thaw-sim binary and episodes/{config}.toml (WP1)")
    context = probe.build_context_p2(set_name, config)
    system = context["system"]
    assert system.startswith("ARCHITECTURE: per-agent. You control scientist 0")
    assert "lands 16 ticks" in system
    assert "nobody is covering" not in system and "different resource types" not in system
    assert "NODE DIRECTORY" in system
    assert "send_message" not in {t["function"]["name"] for t in context["tools"]}
    assert context["strategy_prompt_variant"] == "p3-scoped-nodivhint"
    obs = json.loads(context["observation"])
    assert "inbox" not in obs and "known_nodes" not in obs
    for mode, passed in (("correct", True), ("wrong", False)):
        report = probe.run_probe(context, probe.make_fake_ask(context["facts"], mode))
        assert report["passed"] is passed


@pytest.mark.skipif(not _p2_sim_ready("spec_1x"), reason="needs the thaw-sim binary")
def test_the_probe_settles_its_usage_on_the_spend_ledger(tmp_path, capsys):
    ledger = tmp_path / "ledger.jsonl"
    out = tmp_path / "report.json"
    code = probe.main([
        "--set", "spec", "--provider", "fake", "--spend-ledger", str(ledger),
        "--batch-id", "p2test", "--max-spend-usd", "5", "--out", str(out),
    ])
    assert code == 0
    rows = [json.loads(line) for line in ledger.read_text().splitlines()]
    assert [r["status"] for r in rows] == ["reserved", "settled"]
    key = "p2test:legibility:spec:spec_1x:fake"
    assert rows[0]["key"] == rows[1]["key"] == key
    settled = rows[1]
    assert settled["actual_usd"] == 0.0 and settled["pricing_basis"] == "fake"
    assert settled["usage"]["calls"] == 8 and settled["usage"]["prompt_tokens"] > 0
    report = json.loads(out.read_text())
    assert report["spend_ledger_key"] == key and report["cost_usd"] == 0.0
    # A reused key is refused before any call.
    assert probe.main([
        "--set", "spec", "--provider", "fake", "--spend-ledger", str(ledger),
        "--batch-id", "p2test", "--max-spend-usd", "5",
    ]) == 2


def test_the_paid_provider_requires_a_ledger_and_a_cap():
    with pytest.raises(SystemExit):
        probe.main(["--set", "spec", "--provider", "mantle", "--model", "m",
                    "--aws-profile", "p"])
    with pytest.raises(SystemExit):
        probe.main(["--set", "spec", "--provider", "converse", "--model", "m",
                    "--aws-profile", "p"])


def test_the_converse_ask_sends_a_tool_free_call_and_prices_the_cache():
    from fake_responses_client import (
        ConverseScriptedPolicy, FakeConverseClient, converse_text_block,
        converse_turn,
    )

    context = _synthetic_context()
    answers = [
        converse_turn(
            [converse_text_block(probe.fake_answer(q, context["facts"], "correct"))],
            stop_reason="end_turn", input_tokens=3, output_tokens=30,
            cache_read=2000,
        )
        for q in probe.questions_for(probe.P1_SET)
    ] * 2
    fake = FakeConverseClient(ConverseScriptedPolicy(answers))
    ask = probe.make_converse_ask(
        "global.openai.gpt-6-luna", "unused", "us-east-2",
        client_factory=lambda: fake,
    )
    report = probe.run_probe(context, ask)
    assert report["passed"] is True
    assert all("toolConfig" not in call for call in fake.calls)
    assert fake.calls[0]["additionalModelRequestFields"] == {"reasoning": {"effort": "low"}}
    total = report["usage_total"]
    # GPT-6 caches on its own: the cache read is part of the billed prompt.
    assert total["cached_tokens"] == 16 * 2000
    assert total["prompt_tokens"] == 16 * 2003
    cost = probe.probe_cost_usd("global.openai.gpt-6-luna", total, "bedrock_list")
    assert cost == pytest.approx(
        16 * (3 * 0.10 + 2000 * 0.010 + 30 * 0.50) / 1e6
    )


# -- P3 sets (docs/reboot/p3_design.md section 6; A6) --

import legibility_sets_p3 as p3  # noqa: E402

_LEV_DRAW = {
    "kind": "leviathan", "zones": [3], "count": 2, "first_tick": 2000,
    "last_tick": 14000, "min_gap": 2000, "departure_ticks": 1800,
}


def _write_p3_member(tmp_path, name, base, transform):
    """A P3 member in the section 5.1 format, built from its base config
    (WP2's generator replaces it), so these tests do not need WP2's
    committed configs or WP1's sim."""
    import tomllib

    import toml

    with (_ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    cfg["fauna"]["natural_spawns"] = False
    transform(cfg)
    path = tmp_path / f"{name}.toml"
    path.write_text(toml.dumps(cfg))
    return path


def _levm3(threshold=None, perception=None):
    def apply(cfg):
        cfg["fauna"]["schedule_draw"] = dict(_LEV_DRAW)
        if threshold is not None:
            cfg["fauna"]["repel_threshold"] = threshold
        if perception is not None:
            cfg["agents"]["perception_range"] = perception
            cfg["agents"]["perception_noise_range"] = 10000.0
    return apply


def _stkm2(cfg):
    cfg["fauna"]["schedule"] = [
        {"kind": "stalker", "zone": 3, "at_tick": 1},
        {"kind": "stalker", "zone": 1, "at_tick": 1},
    ]
    cfg["fauna"]["stalker_stationary_threshold"] = 60
    cfg["fauna"]["stalker_strike_damage"] = 25.0


def _p3_member(tmp_path, set_name, **kwargs):
    if set_name == "joint":
        return _write_p3_member(tmp_path, "levm3", "scalem3_1x", _levm3(**kwargs))
    if set_name == "threat":
        return _write_p3_member(tmp_path, "stkm2", "econ_m133_b50_1x", _stkm2)
    return _write_p3_member(tmp_path, "foglev", "scalem3_1x", _levm3(perception=60.0))


def test_the_joint_answers_are_the_spec_answers(tmp_path):
    facts = p3.facts_for("joint", str(_p3_member(tmp_path, "joint")))
    got = _expected("joint", facts)
    assert got[1] == {"scientists": 3, "window_ticks": 120}
    assert got[2] == {"repel_ticks": 30, "counts_at": "completion"}
    # C completes at 1130; A's entry is 130 ticks old, so only two count.
    assert got[3] == {"c_completes_at": 1130, "leviathan_leaves": False}
    assert got[4]["per_tick"] == pytest.approx(1 / 3)
    assert got[4]["per_repel"] == pytest.approx(30 * (1 / 3 + 0.025))
    assert got[5] == {"ticks": 900}
    # Route 0-1 plus 0-3, about 229 units at 0.5 per tick.
    assert got[6]["ticks"] == pytest.approx(458, rel=0.01)


def test_the_joint_answers_follow_the_config(tmp_path):
    facts = p3.facts_for("joint", str(_p3_member(tmp_path, "joint", threshold=2)))
    got = _expected("joint", facts)
    assert got[1]["scientists"] == 2
    # With two needed, B's and C's completions (40 ticks apart) suffice.
    assert got[3] == {"c_completes_at": 1130, "leviathan_leaves": True}
    question = probe.questions_for("joint")[0]
    assert "3" not in probe.question_text(question, facts)


def test_the_threat_answers_are_the_spec_answers(tmp_path):
    facts = p3.facts_for("threat", str(_p3_member(tmp_path, "threat")))
    got = _expected("threat", facts)
    assert got[1] == {"ticks": 60}
    assert got[2] == {"keep_moving_ticks": 15, "second_scientist_helps": True}
    assert got[3] == {"strike_energy": 25.0, "exhausted_can_gather": False}
    assert got[4]["ticks"] == pytest.approx(137, rel=0.01)


def test_the_channel_answers_are_the_spec_answers(tmp_path):
    facts = p3.facts_for("channel", str(_p3_member(tmp_path, "channel")))
    got = _expected("channel", facts)
    assert facts["zone_distance"] == pytest.approx(212, abs=1)
    assert got[1] == {"can_see": False}
    assert got[2] == {"reaches": False}
    assert got[3] == {"threat_cost": 1, "rally_cost": 2}
    assert got[4] == {"arrival_tick": 5100, "in_time": False}


def test_a_fauna_off_config_is_refused():
    with pytest.raises(ValueError, match="fauna off"):
        p3.facts_for("joint", "scalem3_1x")


@pytest.mark.parametrize("set_name", probe.P3_SETS)
@pytest.mark.parametrize("mode, passed", [("correct", True), ("wrong", False)])
def test_each_p3_set_passes_with_correct_fake_answers_and_fails_with_wrong(
        tmp_path, set_name, mode, passed):
    facts = p3.facts_for(set_name, str(_p3_member(tmp_path, set_name)))
    context = {**_synthetic_context(), "set": set_name, "fogged": False, "facts": facts}
    report = probe.run_probe(context, probe.make_fake_ask(facts, mode))
    assert report["passed"] is passed
    scored = sum(1 for q in probe.questions_for(set_name) if probe.is_scored(q))
    assert report["wrong_per_repetition"] == ([0, 0] if passed else [scored, scored])
    assert probe.pass_rule(set_name).startswith("<= 1 of")


def test_no_p3_question_quotes_the_schedule(tmp_path):
    for set_name in probe.P3_SETS:
        facts = p3.facts_for(set_name, str(_p3_member(tmp_path, set_name)))
        for question in probe.questions_for(set_name):
            text = probe.question_text(question, facts)
            for leak in ("2000", "14000", "1800", "arrive at", "schedule"):
                assert leak not in text, (set_name, question["id"], leak)


def _write_probe_episode(name, *, perception=None):
    """episodes/<name>.toml: scalem3_1x with zone 3 thawed and natural
    leviathans (the design probe's construction), for the prompt tests on
    the current sim. Removed by the caller."""
    import toml

    cfg = toml.load(_ROOT / "episodes" / "scalem3_1x.toml")
    for zone in cfg["map"]["zones"]:
        if int(zone["zone_id"]) == 3:
            zone["initial_thaw_level"] = 1.0
    cfg["fauna"]["leviathan_spawn_chance_per_tick"] = 0.05
    cfg["fauna"]["leviathan_departure_ticks"] = 1800
    if perception is not None:
        cfg["agents"]["perception_range"] = perception
        cfg["agents"]["perception_noise_range"] = 10000.0
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text("# Test fixture. Do not commit.\n\n" + toml.dumps(cfg))
    return path


@pytest.mark.skipif(not _sim_ready(), reason="needs the thaw-sim binary")
@pytest.mark.parametrize("set_name, perception", [("joint", None), ("channel", 60.0)])
def test_the_p3_gate_arm_prompt_is_built_by_the_runner(set_name, perception):
    import uuid

    name = f"zz_test_p3leg_{uuid.uuid4().hex[:8]}"
    path = _write_probe_episode(name, perception=perception)
    try:
        context = probe.build_context_p3(set_name, name)
    finally:
        path.unlink()
    system = context["system"]
    assert system.startswith("ARCHITECTURE: per-agent. You control scientist 0")
    assert "lands 16 ticks" in system
    assert "3 different scientists each complete a 30-tick repel" in system
    assert "needs 3 agents" not in system
    assert context["strategy_prompt_variant"] == "p3-scoped-nodivhint"
    tools = {t["function"]["name"]: t for t in context["tools"]}
    if set_name == "channel":
        assert context["fogged"] and context["messaging"]
        kinds = tools["send_message"]["function"]["parameters"]["properties"]["kind"]
        assert kinds["enum"][-2:] == ["threat", "rally"]
    else:
        assert "send_message" not in tools
    for mode, passed in (("correct", True), ("wrong", False)):
        report = probe.run_probe(context, probe.make_fake_ask(context["facts"], mode))
        assert report["passed"] is passed
