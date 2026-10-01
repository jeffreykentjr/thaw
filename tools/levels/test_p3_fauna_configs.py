"""The P3 fauna members (docs/reboot/p3_design.md sections 6 and 11, WP2).

Checks that the committed members match their construction, that each
differs from its base only in the fields its card declares, that every
ladder rung can be drawn and the sim draws it as declared over seeds 1 to 30,
and that the member set follows the rungs the calibration rules accepted.
"""

from __future__ import annotations

import json
import subprocess

import pytest

from tools.engine import witness
from tools.levels import p3_fauna_configs as p3
from tools.levels.phase3_axis_configs import structural_differences

MEMBER_NAMES = tuple(p3.members())


def _sim_binary():
    try:
        from openreward import sim_manager

        path, _ = sim_manager.select_thaw_sim_binary()
        return path
    except Exception:
        return None


requires_sim = pytest.mark.skipif(_sim_binary() is None,
                                  reason="thaw-sim binary not built in this checkout")


def _paths(base: dict, member: dict) -> list[str]:
    return sorted(d.split(":", 1)[0] for d in structural_differences(base, member))


def test_committed_members_match_the_construction():
    names = {path.name for path in p3.verify()}
    assert names == {f"{n}.toml" for n in MEMBER_NAMES}


def test_generated_equals_committed(tmp_path):
    for path in p3.generate(tmp_path):
        assert path.read_bytes() == (p3.EPISODES / path.name).read_bytes(), path.name


def test_member_set_follows_the_accepted_rungs():
    expected = {"fogm3_1x"}
    if p3.LEV_RUNG is not None:
        expected |= {"levm3_1x", "foglev_1x"}
    else:
        assert not p3.config_path("levm3_1x").exists()
        assert not p3.config_path("foglev_1x").exists()
    if p3.STK_RUNG is not None:
        expected.add("stkm2_1x")
    else:
        assert not p3.config_path("stkm2_1x").exists()
    if p3.LEV4_RUNG is not None:
        expected |= {"levm4_1x", "foglev4_1x", "fogm4_1x"}
    assert set(MEMBER_NAMES) == expected


def test_the_ladders_are_the_declared_ones():
    assert p3.LEV_LADDER == (
        (900, 2, 2000, 14000, 2000),
        (1800, 2, 2000, 14000, 2000),
        (3600, 2, 2000, 14000, 2000),
    )
    assert p3.LEV_K16_RUNG == (3600, 3, 1000, 16000, 2000)
    assert p3.LEV_EXTENSION_RUNG == (7200, 2, 2000, 14000, 2000)
    assert p3.STK_THRESHOLDS == (45, 60) and p3.STK_DAMAGES == (25, 40)
    assert p3.STK_ZONES == (3, 1)
    if p3.LEV_RUNG is not None:
        assert p3.LEV_RUNG in (*p3.LEV_LADDER, p3.LEV_K16_RUNG, p3.LEV_EXTENSION_RUNG)
    if p3.STK_RUNG is not None:
        assert p3.STK_RUNG[0] in p3.STK_THRESHOLDS and p3.STK_RUNG[1] in p3.STK_DAMAGES


def test_every_rung_can_be_drawn_and_the_old_extension_could_not():
    for rung in (*p3.LEV_LADDER, p3.LEV_K16_RUNG, p3.LEV_EXTENSION_RUNG):
        assert p3.slack(rung) >= 0, rung
    assert p3.slack(p3.LEV_K16_RUNG) == 3800
    assert p3.slack(p3.LEV_EXTENSION_RUNG) == 2800
    # review R1: count 3 at departure 7200 needs 18400 ticks in a 12000 span
    assert p3.slack((7200, 3, 2000, 14000, 2000)) < 0
    with pytest.raises(p3.VerificationError):
        p3.build_leviathan_member(p3.base_config(p3.SCALEM3), (7200, 3, 2000, 14000, 2000))


@pytest.mark.parametrize("rung", p3.LEV_LADDER)
def test_a_leviathan_member_adds_the_draw_and_nothing_else(rung):
    base = p3.base_config(p3.SCALEM3)
    member = p3.build_leviathan_member(base, rung)
    assert _paths(base, member) == ["$.fauna.natural_spawns", "$.fauna.schedule_draw"]
    departure, count, first, last, gap = rung
    assert member["fauna"]["natural_spawns"] is False
    assert member["fauna"]["schedule_draw"] == {
        "kind": "leviathan", "zones": [3], "count": count, "first_tick": first,
        "last_tick": last, "min_gap": gap, "departure_ticks": departure,
    }
    # three scientists, and a repel needs all of them
    assert member["agents"]["count"] == member["fauna"]["repel_threshold"] == 3


def test_the_leviathan_base_cannot_be_a_two_scientist_team():
    with pytest.raises(p3.VerificationError):
        p3.build_leviathan_member(p3.base_config(p3.TIGHT), p3.LEV_LADDER[0])


@pytest.mark.parametrize("threshold", p3.STK_THRESHOLDS)
@pytest.mark.parametrize("damage", p3.STK_DAMAGES)
def test_a_stalker_member_adds_two_dens_and_its_rung(threshold, damage):
    base = p3.base_config(p3.TIGHT)
    member = p3.build_stalker_member(base, threshold, damage)
    assert _paths(base, member) == [
        "$.fauna.natural_spawns", "$.fauna.schedule",
        "$.fauna.stalker_stationary_threshold", "$.fauna.stalker_strike_damage",
    ]
    assert member["fauna"]["schedule"] == [
        {"kind": "stalker", "zone": 3, "at_tick": 1},
        {"kind": "stalker", "zone": 1, "at_tick": 1},
    ]
    assert member["fauna"]["stalker_stationary_threshold"] == threshold
    assert member["fauna"]["stalker_strike_damage"] == float(damage)


def test_the_fog_members_change_only_perception():
    scalem3 = p3.base_config(p3.SCALEM3)
    fogm3 = p3.expected_config("fogm3_1x")
    assert _paths(scalem3, fogm3) == ["$.agents.perception_noise_range",
                                      "$.agents.perception_range"]
    assert fogm3["agents"]["perception_range"] == 60.0
    assert fogm3["agents"]["perception_noise_range"] == 10000.0
    # the messaging budget stays the map's: 10 units, 1 per tick
    assert fogm3["agents"]["bandwidth"] == scalem3["agents"]["bandwidth"] == {
        "max": 10, "refill_per_tick": 1}
    rung = p3.LEV_RUNG or p3.LEV_LADDER[1]
    lev = p3.build_leviathan_member(scalem3, rung)
    foglev = p3.build_fogged(lev)
    assert _paths(lev, foglev) == ["$.agents.perception_noise_range",
                                   "$.agents.perception_range"]
    # fogm3_1x is foglev_1x without the leviathans
    assert _paths(fogm3, foglev) == ["$.fauna.natural_spawns", "$.fauna.schedule_draw"]


def test_every_member_may_replay_its_twins_schedule():
    for name in MEMBER_NAMES:
        assert witness.replay_twin_differences(name, p3.twin_of(name)) == [], name


def test_candidate_names_are_uncommitted_probe_names():
    assert p3.lev_candidate_name((1800, 2, 2000, 14000, 2000)) == "zz_probe_p3lev_d1800_c2"
    assert (p3.lev_candidate_name(p3.LEV_K16_RUNG)
            == "zz_probe_p3lev_d3600_c3_w1000_16000_g2000")
    assert p3.stk_candidate_name(45, 25) == "zz_probe_p3stk_t45_s25"
    # the redesign round's candidates: another base, another zone
    assert (p3.lev_candidate_name((3600, 2, 2000, 14000, 2000), "scalem4_1x")
            == "zz_probe_p3lev_d3600_c2_m4")
    assert (p3.lev_candidate_name((1800, 2, 2000, 14000, 2000), zone=1)
            == "zz_probe_p3lev_d1800_c2_z1")


def test_a_leviathan_candidate_on_another_base_or_zone_changes_only_the_draw():
    base = p3.base_config("scalem4_1x")
    member = p3.build_leviathan_member(base, (3600, 2, 2000, 14000, 2000), zone=1)
    assert _paths(base, member) == ["$.fauna.natural_spawns", "$.fauna.schedule_draw"]
    assert member["fauna"]["schedule_draw"]["zones"] == [1]
    assert member["agents"]["count"] == 4 and member["fauna"]["repel_threshold"] == 3


@requires_sim
@pytest.mark.parametrize("rung", (*p3.LEV_LADDER, p3.LEV_K16_RUNG, p3.LEV_EXTENSION_RUNG))
def test_the_sim_draws_each_rung_as_declared_on_seeds_1_to_30(tmp_path, rung):
    path = p3.write_lev_candidate(rung, output_dir=tmp_path)
    departure, count, first, last, gap = rung
    draws = set()
    for seed in range(1, 31):
        out = subprocess.run(
            [_sim_binary(), "--config", str(path), "--seed", str(seed),
             "--print-fauna-schedule"],
            capture_output=True, text=True, check=True, timeout=60,
        ).stdout
        spawns = json.loads(out.strip().splitlines()[-1])["spawns"]
        assert len(spawns) == count
        ticks = [s["at_tick"] for s in spawns]
        assert ticks == sorted(ticks)
        assert first <= ticks[0] and ticks[-1] <= last
        for a, b in zip(ticks, ticks[1:]):
            assert b - (a + departure) >= gap
        assert all(s["zone"] == 3 and s["kind"] == "leviathan"
                   and s["departure_ticks"] == departure for s in spawns)
        draws.add(tuple(ticks))
    # the schedule is drawn per seed, not fixed
    assert len(draws) > 20


def test_the_four_scientist_port_changes_only_the_declared_fields(tmp_path):
    """E5: the leviathan member on scalem4_1x differs from its base only in
    the fauna schedule fields, and the quorum option changes only
    fauna.repel_threshold on top."""
    base = p3.base_config(p3.SCALEM4)
    rung = (1800, 2, 2000, 14000, 2000)
    member = p3.build_leviathan_member(base, rung, 0)
    assert _paths(base, member) == ["$.fauna.natural_spawns", "$.fauna.schedule_draw"]
    assert member["fauna"]["repel_threshold"] == base["fauna"]["repel_threshold"] == 3
    quorum = p3.build_leviathan_member(base, rung, 0, quorum=4)
    assert _paths(member, quorum) == ["$.fauna.repel_threshold"]
    with pytest.raises(p3.VerificationError):
        p3.build_leviathan_member(base, rung, 0, quorum=5)
    assert p3.lev_candidate_name(rung, p3.SCALEM4, 0) == "zz_probe_p3lev_d1800_c2_m4_z0"
    assert (p3.lev_candidate_name(rung, p3.SCALEM4, 0, 4)
            == "zz_probe_p3lev_d1800_c2_m4_z0_q4")
    fog = p3.write_fog_candidate(p3.SCALEM4, tmp_path)
    assert fog.name == "zz_probe_p3fog_m4.toml"
    import tomllib
    assert _paths(base, tomllib.loads(fog.read_text())) == [
        "$.agents.perception_noise_range", "$.agents.perception_range"]


def test_the_four_scientist_members_follow_their_rung(tmp_path, monkeypatch):
    monkeypatch.setattr(p3, "LEV4_RUNG", (1800, 2, 2000, 14000, 2000))
    written = {path.name for path in p3.generate(tmp_path)}
    assert {"levm4_1x.toml", "foglev4_1x.toml", "fogm4_1x.toml"} <= written
    assert p3.twin_of("levm4_1x") == p3.twin_of("foglev4_1x") == p3.SCALEM4
    monkeypatch.setattr(p3, "LEV4_RUNG", None)
    assert not {"levm4_1x", "foglev4_1x", "fogm4_1x"} & set(p3.members())
