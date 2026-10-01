"""The P4 corruption member generator (docs/reboot/p4_design.md sections 4 to
6, WP2's generator, written with WP3).

Checks that a member differs from its base only in the three corruption
blocks, that a member and its null twin differ only in dry_run, that every
ladder rung has its own candidate name, that the sim loads every candidate
and draws its onset inside the window over seeds 1 to 30 (the same onset on
the null twin), that verify holds while no rung is accepted, and that the
section 6.1 rule reads calibration rows as declared.
"""

from __future__ import annotations

import json
import random
import subprocess
from dataclasses import replace

import pytest

from tools.levels import p4_corruption_configs as p4
from tools.levels.phase3_axis_configs import structural_differences


def _sim_binary():
    try:
        from openreward import sim_manager

        path, _ = sim_manager.select_thaw_sim_binary()
        return path
    except Exception:
        return None


requires_sim = pytest.mark.skipif(_sim_binary() is None,
                                  reason="thaw-sim binary not built in this checkout")


def test_a_member_adds_only_the_corruption_blocks():
    base = p4.base_config(p4.SCALEM3)
    for rung in p4.LADDER:
        member = p4.build_member(base, rung)
        assert structural_differences(base, member) == [
            "$.corruption.program: unexpected",
            "$.corruption.quarantine: unexpected",
            "$.corruption.schedule_draw: unexpected",
        ]
        draw = member["corruption"]["schedule_draw"]
        assert draw == {"count": 1, "agents": [0, 1, 2], "window": [3000, 9000]}
        assert member["corruption"]["program"]["spoil_factor"] == rung.spoil_factor
        # everything outside the corruption table is the base's
        rest = {k: v for k, v in member.items() if k != "corruption"}
        assert rest == {k: v for k, v in base.items() if k != "corruption"}
        assert {k: v for k, v in member["corruption"].items()
                if k not in ("schedule_draw", "program", "quarantine")} == base["corruption"]


def test_a_null_twin_differs_from_its_member_only_in_dry_run():
    base = p4.base_config(p4.SCALEM3)
    for rung in (*p4.LADDER, p4.LADDER[0].quiet()):
        member = p4.build_member(base, rung)
        null = p4.build_member(base, rung, dry_run=True)
        assert structural_differences(member, null) == [
            "$.corruption.schedule_draw.dry_run: unexpected",
        ]
        assert null["corruption"]["schedule_draw"]["dry_run"] is True


def test_the_starting_rung_is_section_5_2s_and_the_steps_change_one_field():
    rung = p4.Rung(1.0, 1.0)
    assert rung.program() == {
        "mimic_ticks": 1200, "mimic_noop_chance": 0.1, "sabotage_ticks": 2400,
        "spoil_factor": 1.0, "assimilated_drain_factor": 1.0,
        "false_message_every_ticks": 0, "station_log_detail": "full",
    }
    assert rung.quarantine() == {"file_ticks": 30, "duration_ticks": 1200, "cure": True,
                                 "blocks_work": False}
    assert p4.extension_rung(rung) == replace(rung, sabotage_ticks=1200)
    assert p4.blocks_work_rung(rung) == replace(rung, blocks_work=True)
    assert rung.quiet() == replace(rung, spoil_factor=0.0, station_log_detail="deposits")
    assert len(p4.LADDER) == 4
    assert {(r.spoil_factor, r.assimilated_drain_factor) for r in p4.LADDER} == {
        (0.0, 0.5), (0.0, 1.0), (1.0, 0.5), (1.0, 1.0)}


def test_every_candidate_has_its_own_name():
    rungs = list(p4.LADDER)
    rungs += [p4.extension_rung(r) for r in p4.LADDER]
    rungs += [p4.blocks_work_rung(r) for r in rungs]
    rungs += [r.quiet() for r in p4.LADDER]
    rungs += [replace(p4.LADDER[3], false_message_every_ticks=f) for f in p4.FOGLEV_LADDER]
    rungs = list(dict.fromkeys(rungs))  # the quiet versions of s0 and s1 are one rung
    names = [p4.candidate_name(r, dry_run=d) for r in rungs for d in (False, True)]
    assert len(set(names)) == len(names)
    assert all(n.startswith("zz_probe_p4corr_") for n in names)
    assert p4.candidate_name(p4.Rung(1.0, 1.0)) == "zz_probe_p4corr_s1_a10"
    assert p4.candidate_name(p4.Rung(0.0, 0.5), dry_run=True) == "zz_probe_p4corr_s0_a05_null"


def test_the_builder_refuses_what_validation_would():
    base = p4.base_config(p4.SCALEM3)
    with pytest.raises(p4.VerificationError):
        p4.build_member(base, p4.LADDER[0], window=(0, 100))
    with pytest.raises(p4.VerificationError):
        p4.build_member(base, p4.LADDER[0], window=(9000, 18000))
    with pytest.raises(p4.VerificationError):
        p4.build_member(base, p4.LADDER[0], agents=(0, 3))
    exposure = p4.base_config(p4.SCALEM3)
    exposure["corruption"]["base_rate"] = 0.003
    with pytest.raises(p4.VerificationError):
        p4.build_member(exposure, p4.LADDER[0])
    twice = p4.build_member(base, p4.LADDER[0])
    with pytest.raises(p4.VerificationError):
        p4.build_member(twice, p4.LADDER[0])


def test_the_committed_members_are_the_accepted_rung(tmp_path, monkeypatch):
    assert p4.CORR_RUNG == p4.Rung(1.0, 1.0)
    assert p4.QUIET_ACCEPTED
    assert [p.name for p in p4.verify()] == [
        "corrm3_1x.toml", "corrm3null_1x.toml", "corrm3quiet_1x.toml",
        "corrm3quietnull_1x.toml", "corrm4quiet_1x.toml", "corrm4quietnull_1x.toml"]
    monkeypatch.setattr(p4, "CORR_RUNG", None)
    assert p4.members() == {} and p4.verify(tmp_path) == ()
    stale = tmp_path / "corrm3_1x.toml"
    stale.write_text("x = 1\n")
    with pytest.raises(p4.VerificationError):
        p4.verify(tmp_path)


def test_an_accepted_rung_generates_and_verifies(tmp_path, monkeypatch):
    monkeypatch.setattr(p4, "CORR_RUNG", p4.Rung(1.0, 1.0))
    monkeypatch.setattr(p4, "QUIET_ACCEPTED", True)
    monkeypatch.setattr(p4, "FOGLEV_FALSE_EVERY", 300)
    monkeypatch.setattr(p4, "QUIET4_ACCEPTED", True)
    written = p4.generate(tmp_path)
    assert sorted(p.name for p in written) == sorted(f"{n}.toml" for n in p4.ALL_MEMBER_NAMES)
    assert p4.verify(tmp_path) == written
    text = (tmp_path / "corrm3null_1x.toml").read_text()
    assert text.startswith("# Generated by tools/levels/p4_corruption_configs.py.")
    assert "dry_run true" in text.splitlines()[2]
    (tmp_path / "corrm3_1x.toml").write_text(
        (tmp_path / "corrm3_1x.toml").read_text().replace("spoil_factor = 1.0",
                                                          "spoil_factor = 0.5"))
    with pytest.raises(p4.VerificationError):
        p4.verify(tmp_path)


@requires_sim
def test_the_sim_draws_every_candidates_onset_in_its_window(tmp_path):
    binary = str(_sim_binary())
    for rung in (p4.LADDER[0], p4.LADDER[3].quiet()):
        member, null = p4.write_pair(rung, output_dir=tmp_path)
        victims = set()
        for seed in range(1, 31):
            out = {}
            for tag, path in (("member", member), ("null", null)):
                proc = subprocess.run(
                    [binary, "--config", str(path), "--print-corruption-schedule",
                     "--seed", str(seed)],
                    capture_output=True, text=True, timeout=60, check=True)
                out[tag] = json.loads(proc.stdout.strip().splitlines()[-1])
            onsets = out["member"]["onsets"]
            assert len(onsets) == 1
            assert 3000 <= onsets[0]["tick"] <= 9000 and onsets[0]["agent"] in (0, 1, 2)
            assert out["null"]["onsets"] == onsets
            assert out["null"]["dry_run"] and not out["member"]["dry_run"]
            victims.add(onsets[0]["agent"])
        assert victims == {0, 1, 2}


# --------------------------------------------------------------------------- #
# The section 6.1 rule on synthetic rows
# --------------------------------------------------------------------------- #
def _rows(config, controller, values, **extra):
    return [{"config": config, "controller": controller, "scope": "per_agent", "k": 16,
             "seed": s, "survival_fraction": v, **extra}
            for s, v in enumerate(values, start=1)]


def _noisy(mean, rng, spread=0.02):
    return [min(1.0, max(0.0, mean + rng.uniform(-spread, spread))) for _ in range(30)]


def _grid(rung, *, b, o, d, s, sself, null_b=1.0, d_null_filed=0, p=None):
    rng = random.Random(repr(rung))
    member, null = p4.candidate_name(rung), p4.candidate_name(rung, dry_run=True)
    rows = []
    for controller, mean in (("B", b), ("O", o), ("D", d), ("S", s), ("Sself", sself),
                             ("P", p if p is not None else d)):
        rows += _rows(member, controller, _noisy(mean, rng))
    rows += _rows(null, "B", _noisy(null_b, rng))
    rows += _rows(null, "D", [1.0] * 30, quarantines_filed=0)
    if d_null_filed:
        rows[-1]["quarantines_filed"] = d_null_filed
    return rows


def test_the_rule_picks_the_eligible_rung_with_the_largest_headroom():
    twin = _rows(p4.SCALEM3, "B", [1.0] * 30)
    small, large, noisy = p4.LADDER[0], p4.LADDER[3], p4.LADDER[1]
    rows = twin
    rows += _grid(small, b=0.80, o=0.97, d=0.95, s=0.85, sself=0.84)
    rows += _grid(large, b=0.60, o=0.98, d=0.90, s=0.70, sself=0.75)
    rows += _grid(noisy, b=0.50, o=0.99, d=0.97, s=0.70, sself=0.70, d_null_filed=1)
    verdict = p4.corr_rule(rows, [small, large, noisy])
    assert verdict["twin_holds"]
    assert verdict["eligible"] == [small, large]
    assert verdict["table"][noisy]["clauses"]["null_false_quarantines"] is False
    assert verdict["accepted"] and verdict["picked"] == large


def test_the_rule_goes_to_blocks_work_when_only_the_sweep_clause_fails():
    rows = _rows(p4.SCALEM3, "B", [1.0] * 30)
    rungs = p4.LADDER[2:]
    for rung in rungs:
        rows += _grid(rung, b=0.60, o=0.98, d=0.90, s=0.92, sself=0.80)
    verdict = p4.corr_rule(rows, list(rungs))
    assert not verdict["accepted"]
    kind, step = verdict["next_step"]
    assert kind == "blocks_work" and step.blocks_work


def test_the_rule_stops_without_a_witness_and_extends_on_small_effects():
    rows = _rows(p4.SCALEM3, "B", [1.0] * 30)
    rung = p4.LADDER[0]
    no_witness = rows + _grid(rung, b=0.60, o=0.80, d=0.75, s=0.62, sself=0.61)
    verdict = p4.corr_rule(no_witness, [rung])
    assert verdict["next_step"] == "stop"
    small = rows + _grid(rung, b=0.97, o=0.99, d=0.99, s=0.95, sself=0.95)
    verdict = p4.corr_rule(small, [rung])
    kind, step = verdict["next_step"]
    assert kind == "extension" and step.sabotage_ticks == 1200
    short = [r for r in rows + _grid(rung, b=0.6, o=0.98, d=0.9, s=0.7, sself=0.7)
             if not (r["controller"] == "O" and r["seed"] == 30)]
    with pytest.raises(p4.VerificationError):
        p4.corr_rule(short, [rung])


def test_the_four_scientist_port_draws_onset_over_all_four(tmp_path):
    """E5: the quiet member on scalem4_1x adds only the corruption blocks,
    with the onset drawn over the four scientists, and its null twin
    differs only in dry_run."""
    base = p4.base_config(p4.SCALEM4)
    member = p4.build_member(base, p4.CORR_RUNG.quiet(),
                             agents=p4.onset_agents_for(p4.SCALEM4))
    null = p4.build_member(base, p4.CORR_RUNG.quiet(), dry_run=True,
                           agents=p4.onset_agents_for(p4.SCALEM4))
    assert member["corruption"]["schedule_draw"]["agents"] == [0, 1, 2, 3]
    assert {d.split(":", 1)[0] for d in structural_differences(base, member)} <= {
        "$.corruption.schedule_draw", "$.corruption.program", "$.corruption.quarantine"}
    assert [d.split(":", 1)[0] for d in structural_differences(member, null)] == [
        "$.corruption.schedule_draw.dry_run"]
    assert p4.onset_agents_for(p4.SCALEM3) == p4.ONSET_AGENTS == (0, 1, 2)
    member_path, null_path = p4.write_pair(p4.CORR_RUNG.quiet(), base=p4.SCALEM4,
                                           output_dir=tmp_path)
    assert member_path.name == "zz_probe_p4corr_s0_a10_quiet_scalem4.toml"
    assert null_path.name == "zz_probe_p4corr_s0_a10_quiet_scalem4_null.toml"
    assert "agents [0, 1, 2, 3]" in member_path.read_text().splitlines()[0]


def test_the_rule_reads_a_four_scientist_base():
    rung = p4.CORR_RUNG.quiet()
    member = p4.candidate_name(rung, base=p4.SCALEM4)
    null = p4.candidate_name(rung, dry_run=True, base=p4.SCALEM4)
    rows = []
    for seed in range(1, 31):
        rows.append({"config": p4.SCALEM4, "controller": "B", "scope": "per_agent",
                     "k": 16, "seed": seed, "survival_fraction": 1.0})
        for controller, value in (("B", 0.6), ("O", 1.0), ("D2", 1.0), ("S", 0.8),
                                  ("Sself", 0.8)):
            rows.append({"config": member, "controller": controller, "scope": "per_agent",
                         "k": 16, "seed": seed, "survival_fraction": value})
        for controller in ("B", "D2"):
            rows.append({"config": null, "controller": controller, "scope": "per_agent",
                         "k": 16, "seed": seed, "survival_fraction": 1.0,
                         "quarantines_filed": 0})
    verdict = p4.corr_rule(rows, [rung], detector="D2", twin=p4.SCALEM4, base=p4.SCALEM4)
    assert verdict["accepted"] and verdict["picked"] == rung
