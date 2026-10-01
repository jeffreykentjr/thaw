"""The P2 axis members (docs/reboot/p2_design.md section 8, WP1).

Checks that the committed members match their construction, that each differs
from its base only in the fields its card declares, that the scale ladder
keeps the load and the runway per scientist, that frontfog_1x's schedule is a
byte copy of thaw_econ133_1x's, and that the deplete member exists exactly
when the section 4.1 rule accepted a tick.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from tools.levels import p2_axis_configs as p2
from tools.levels.phase3_axis_configs import structural_differences

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import config_feasibility as cf  # noqa: E402

MEMBER_NAMES = tuple(p2.members())


def _differences(base_name: str, name: str) -> list[str]:
    base = p2.load_config(p2.EPISODES / f"{base_name}.toml")
    member = p2.load_config(p2.config_path(name))
    return [d.split(":", 1)[0] for d in structural_differences(base, member)]


def test_committed_members_match_the_construction():
    names = {path.name for path in p2.verify()}
    assert names == {f"{n}.toml" for n in MEMBER_NAMES} | {
        f"schedule_{n}_exhaustive.json" for n in MEMBER_NAMES
    }


def test_generated_equals_committed(tmp_path):
    written = p2.generate(tmp_path, tmp_path)
    for path in written:
        committed = (
            p2.SCHEDULES if path.name.startswith("schedule_") else p2.EPISODES
        ) / path.name
        assert path.read_bytes() == committed.read_bytes(), path.name


def test_member_set_follows_the_plague_rule():
    expected = {"scalem3_1x", "scalem4_1x", "frontfog_1x"}
    if p2.DEPLETE_TICK is not None:
        assert p2.DEPLETE_TICK in p2.PLAGUE_LADDER
        expected.add("deplete_1x")
    else:
        assert not p2.config_path("deplete_1x").exists()
        assert not p2.schedule_path("deplete_1x").exists()
    assert set(MEMBER_NAMES) == expected


def test_plague_ladder_is_the_declared_one():
    assert p2.PLAGUE_LADDER == (3000, 4500, 6000, 7500, 9000, 12000, 15000)


@pytest.mark.parametrize("tick", (3000, 9000))
def test_plague_member_adds_one_at_tick_plague_and_nothing_else(tick):
    base = p2.base_config(p2.TIGHT)
    member = p2.build_plague_member(base, tick)
    assert structural_differences(base, member) == ["$.disasters: unexpected"]
    assert member["disasters"] == [{
        "id": 0,
        "trigger": {"type": "at_tick", "tick": tick},
        "effect": {
            "type": "plague",
            "resource_type": "cryo_crystal",
            "zones": [3],
            "convert_to_xenoflora": False,
        },
    }]


def test_deplete_member_differs_only_by_the_plague():
    if p2.DEPLETE_TICK is None:
        pytest.skip("fallback (b): deplete_1x is not built")
    assert _differences(p2.TIGHT, "deplete_1x") == ["$.disasters"]
    member = p2.load_config(p2.config_path("deplete_1x"))
    assert member["disasters"] == [p2.plague_entry(p2.DEPLETE_TICK)]


SCALE_ALLOWED = {
    "$.agents.count",
    "$.outpost.processing_slots",
} | {
    f"$.outpost.{lane}.{key}"
    for lane in p2.LANES
    for key in ("drain_rate", "initial_buffer", "buffer_max")
}


@pytest.mark.parametrize("name,n", sorted(p2.SCALE_MEMBERS.items()))
def test_scale_member_differs_only_in_declared_fields(name, n):
    base = p2.base_config(p2.TIGHT)
    member = p2.load_config(p2.config_path(name))
    for path in _differences(p2.TIGHT, name):
        if path.startswith("$.resources["):
            assert path.rsplit(".", 1)[1] in ("quantity_max", "regen_rate"), path
        else:
            assert path in SCALE_ALLOWED, path
    factor = n / 2
    assert member["agents"]["count"] == n
    assert member["outpost"]["processing_slots"] == round(2 * factor) == n
    for lane in p2.LANES:
        for key in ("drain_rate", "initial_buffer", "buffer_max"):
            assert member["outpost"][lane][key] == pytest.approx(
                base["outpost"][lane][key] * factor)
    for b, m in zip(base["resources"], member["resources"]):
        assert m["quantity_max"] == pytest.approx(b["quantity_max"] * factor)
        assert m["regen_rate"] == pytest.approx(b["regen_rate"] * factor)


@pytest.mark.parametrize("name", sorted(p2.SCALE_MEMBERS))
def test_scale_member_keeps_load_and_runway_per_scientist(name):
    # Section 4.4: static load per scientist and the do-nothing loss tick are
    # the base's at every N (base: 1.07 for two scientists, loss at 4011).
    base = cf.analyze_episode(cf.load_episode(p2.EPISODES / f"{p2.TIGHT}.toml"))
    member = cf.analyze_episode(cf.load_episode(p2.config_path(name)))
    n = p2.SCALE_MEMBERS[name]
    assert member.verdict == base.verdict == "feasible"
    assert member.max_total_steady_state_agents_required / n == pytest.approx(
        base.max_total_steady_state_agents_required / 2, abs=0.005)
    assert member.do_nothing_report.time_to_loss_tick == 4011
    assert (member.do_nothing_report.time_to_loss_tick
            == base.do_nothing_report.time_to_loss_tick)


def test_frontfog_differs_from_fog_r60_only_in_thaw():
    paths = _differences(p2.FOG_R60, "frontfog_1x")
    assert paths and all(p.startswith("$.thaw.") for p in paths), paths
    member = p2.load_config(p2.config_path("frontfog_1x"))
    thaw = p2.base_config(p2.THAW)
    assert member["thaw"] == thaw["thaw"]
    # Everything else that separates the thaw condition from the fog member
    # is perception and the messaging budget.
    rest = [p for p in _differences(p2.THAW, "frontfog_1x")]
    assert all(p.startswith("$.agents.") for p in rest), rest


def test_frontfog_schedule_is_a_byte_copy_of_the_thaw_schedule():
    source = p2.schedule_path(p2.THAW).read_bytes()
    copied = p2.schedule_path("frontfog_1x").read_bytes()
    assert copied == source.replace(
        b'"config": "episodes/thaw_econ133_1x.toml"',
        b'"config": "episodes/frontfog_1x.toml"',
    )


@pytest.mark.parametrize(
    "name", [n for n in MEMBER_NAMES if n != "frontfog_1x"])
def test_search_schedule_header_records_how_it_stopped(name):
    payload = json.loads(p2.schedule_path(name).read_text())
    assert payload["config"] == f"episodes/{name}.toml"
    assert payload["solver_mode"] == "exhaustive_max_min"
    assert payload["optimality_status"] in {
        "search_complete", "ceiling_reached", "budget_exhausted"}
    if payload["optimality_status"] == "budget_exhausted":
        assert payload["stop_reason"] == "wall_clock_budget"
        assert payload["states_visited"] > 0
        assert payload["search_budget_seconds"] > 0
    assert payload["verified_min"] > 0


def test_verifier_rejects_recipe_drift(tmp_path):
    p2.generate(tmp_path, tmp_path)
    for name in MEMBER_NAMES:
        if name != "frontfog_1x":
            (tmp_path / f"schedule_{name}_exhaustive.json").write_bytes(
                p2.schedule_path(name).read_bytes())
    p2.verify(tmp_path, tmp_path)
    path = tmp_path / "scalem4_1x.toml"
    path.write_text(path.read_text().replace(
        "processing_slots = 4", "processing_slots = 3"))
    with pytest.raises(p2.VerificationError, match="differs from its recipe"):
        p2.verify(tmp_path, tmp_path)


def test_verifier_rejects_a_frontfog_schedule_that_is_not_a_byte_copy(tmp_path):
    p2.generate(tmp_path, tmp_path)
    for name in MEMBER_NAMES:
        if name != "frontfog_1x":
            (tmp_path / f"schedule_{name}_exhaustive.json").write_bytes(
                p2.schedule_path(name).read_bytes())
    path = tmp_path / "schedule_frontfog_1x_exhaustive.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(p2.VerificationError, match="byte copy"):
        p2.verify(tmp_path, tmp_path)


def test_compare_witness_flags_an_economy_difference():
    reference = {"conditions": {p2.THAW: {f: 1 for f in p2.ECONOMY_FIELDS}}}
    same = {"conditions": {"frontfog_1x": {f: 1 for f in p2.ECONOMY_FIELDS}}}
    assert p2.compare_witness(same, reference) == []
    other = {"conditions": {"frontfog_1x": dict(
        same["conditions"]["frontfog_1x"], survival_ticks=2)}}
    assert len(p2.compare_witness(other, reference)) == 1


def _rule_rows(costs: dict[int, float], twin: float = 0.95) -> list[dict]:
    rows = []
    for seed in range(1, 31):
        wobble = 0.01 * (seed % 3)
        for scope, k in (p2.RULE_CADENCE, p2.TIE_CADENCE):
            rows.append({"config": p2.TIGHT, "controller": "v1", "scope": scope,
                         "k": k, "seed": seed, "survival_fraction": twin})
            for tick, cost in costs.items():
                rows.append({"config": p2.candidate_name(tick), "controller": "v1",
                             "scope": scope, "k": k, "seed": seed,
                             "survival_fraction": twin - cost - wobble})
    return rows


def _dp(ticks, vmin=6.0, win=True):
    return {str(t): {"verified_min": vmin, "replay_win": win} for t in ticks}


def test_plague_rule_picks_the_largest_eligible_cost():
    rows = _rule_rows({3000: 0.20, 9000: 0.05, 12000: 0.08})
    verdict = p2.apply_plague_rule(rows, _dp([9000, 12000]))
    assert verdict["eligible"] == [9000, 12000]
    assert verdict["picked"] == 12000 and verdict["accepted"]


def test_plague_rule_needs_a_winning_replay_and_a_margin():
    rows = _rule_rows({9000: 0.05, 12000: 0.08})
    dp = _dp([9000]) | {"12000": {"verified_min": 9.0, "replay_win": False}}
    assert p2.apply_plague_rule(rows, dp)["picked"] == 9000
    dp = _dp([9000], vmin=4.99)
    verdict = p2.apply_plague_rule(rows, dp)
    assert verdict["picked"] is None and not verdict["accepted"]


def test_plague_rule_falls_back_when_the_interval_touches_zero_or_twin_fails():
    rows = _rule_rows({12000: -0.01})
    verdict = p2.apply_plague_rule(rows, _dp([12000]))
    assert verdict["picked"] == 12000 and not verdict["accepted"]
    rows = _rule_rows({12000: 0.08}, twin=0.85)
    verdict = p2.apply_plague_rule(rows, _dp([12000]))
    assert not verdict["accepted"] and "twin" in verdict["reason"]


def test_plague_rule_refuses_fewer_than_30_seeds():
    rows = [r for r in _rule_rows({12000: 0.08}) if r["seed"] != 30]
    with pytest.raises(p2.VerificationError, match="30"):
        p2.apply_plague_rule(rows, _dp([12000]))


def test_last_states_logged_reads_the_progress_lines():
    text = ("    states: 100000, tick=1/18000 (0%), best=none\n"
            "    states: 2300000, tick=5/18000 (0%), best=3.4\n")
    assert p2.last_states_logged(text) == 2300000
    assert p2.last_states_logged("no progress") is None
