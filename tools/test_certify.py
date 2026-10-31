"""The first machine-readable mechanic card keeps the P2 result honest."""

from copy import deepcopy
import gzip
import json
from pathlib import Path
import pytest

from tools.certify import (
    CertificationError, ROOT, certify, certify_cards, load_card, main,
    require_benchmark_admission, verify_artifacts, verify_scale,
)


CARD = ROOT / "docs/reboot/certification/p2_b1a.json"
SCALE_CARD = ROOT / "docs/reboot/certification/p2_b2b_n3_dev.json"
SCALE_FOUR_CARD = ROOT / "docs/reboot/certification/p2_b2b_n4_dev.json"


def test_p2_b1a_card_recomputes_its_archived_gates():
    report = certify(load_card(CARD))
    assert report["gates"]["eligible_ticks"] == [9000, 12000]
    assert report["gates"]["picked_tick"] == 12000
    assert report["gates"]["paired_seeds"] == 30
    assert report["gates"]["cost_interval_95"][0] > 0
    assert report["gates"]["twin_median"] >= 0.9
    assert report["witness"]["status"] == "not_run"
    assert not report["mechanic_certified"]
    assert not report["benchmark_admitted"]


def test_card_refuses_changed_evidence_hash():
    card = deepcopy(load_card(CARD))
    path = "docs/reboot/p2_wp1/plague_rows.jsonl"
    card["artifacts"][path] = "0" * 64
    with pytest.raises(CertificationError, match="evidence hash differs"):
        verify_artifacts(card, ROOT)


def test_failed_model_gate_blocks_benchmark_admission():
    report = certify(load_card(CARD))
    with pytest.raises(CertificationError, match="not benchmark admitted"):
        require_benchmark_admission(report)
    require_benchmark_admission(report, override=True)


def test_cli_emits_json_and_refuses_benchmark_admission(capsys):
    args = ["--card", str(CARD)]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["witness"]["status"] == "not_run"
    assert main(args + ["--require-benchmark-admission"]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "failed"


def test_scale_development_card_rechecks_archived_hold_and_open_model_gate():
    report = certify(load_card(SCALE_CARD))
    assert report["gates"] == {
        "construction": "pass", "scripted_hold": "pass", "paired_seeds": 30,
        "member_median": 1.0, "twin_median": 1.0,
        "oracle_schedule": "pass", "oracle_verified_min": 24.64,
    }
    assert report["witness"]["status"] == "not_run"
    assert report["legibility"]["status"] == "archived_luna_fail"
    assert report["model_discrimination"]["status"] == "not_run"
    assert not report["benchmark_admitted"]
    assert "mechanic_certified" not in report


def test_four_scientist_scale_rechecks_oracle_and_archived_hold():
    report = certify(load_card(SCALE_FOUR_CARD))
    assert report["gates"] == {
        "construction": "pass", "scripted_hold": "pass", "paired_seeds": 30,
        "member_median": 1.0, "twin_median": 1.0,
        "oracle_schedule": "pass", "oracle_verified_min": 32.85,
    }
    assert report["witness"]["status"] == "not_run"
    assert report["legibility"]["status"] == "archived_luna_fail"
    assert report["model_discrimination"]["status"] == "not_run"
    assert not report["benchmark_admitted"]


def test_four_scientist_port_rechecks_scale_without_inheriting_failed_legibility():
    card = load_card(ROOT / "docs/reboot/certification/e5_sm4_dev.json")
    report = certify(card)
    assert report["gates"]["oracle_schedule"] == "pass"
    assert report["gates"]["oracle_verified_min"] == 32.85
    assert report["legibility"]["status"] == "prepared_not_run"
    assert not report["benchmark_admitted"]


def test_four_scientist_scale_rejects_bad_schedule_and_changed_threshold(monkeypatch, tmp_path):
    card = load_card(SCALE_FOUR_CARD)
    changed = deepcopy(card)
    changed["gates"]["member_median_min"] = 0.8
    changed_path = tmp_path / "changed.json"
    changed_path.write_text(json.dumps(changed))
    with pytest.raises(CertificationError, match="identity or controls changed"):
        load_card(changed_path)

    class Infeasible:
        returncode = 2
        stdout = "INFEASIBLE verified_min=0.00"
        stderr = "optimizer rejected schedule"

    monkeypatch.setattr("tools.certify.subprocess.run", lambda *a, **k: Infeasible())
    with pytest.raises(CertificationError, match="optimizer rejected schedule"):
        verify_scale(card, ROOT)

    class Misleading:
        returncode = 0
        stdout = "This text says FEASIBLE verified_min=32.85 but is not the result line"
        stderr = ""

    monkeypatch.setattr("tools.certify.subprocess.run", lambda *a, **k: Misleading())
    with pytest.raises(CertificationError, match="does not verify feasible"):
        verify_scale(card, ROOT)


def test_scale_development_refuses_changed_cell_results(tmp_path):
    card = load_card(SCALE_CARD)
    for condition in ("member", "twin"):
        original = ROOT / card["sources"][f"{condition}_rows"]
        with gzip.open(original, "rt") as handle:
            rows = [json.loads(line) for line in handle]
        selected = "heuristic_SM3_per_agent_k16" if condition == "member" else \
            "heuristic_E133B50_per_agent_k16"
        rows = [row for row in rows if row["condition_id"] == selected]
        if condition == "member":
            for row in rows[:16]:
                row["survival_fraction"] = 0.0
        target = tmp_path / f"{condition}.jsonl.gz"
        with gzip.open(target, "wt") as handle:
            for row in rows:
                handle.write(json.dumps(row) + "\n")
        card["sources"][f"{condition}_rows"] = target.name
        card["artifacts"][target.name] = "fixture-only"
    (tmp_path / "episodes").mkdir()
    for name in ("scalem3_1x", "econ_m133_b50_1x"):
        (tmp_path / "episodes" / f"{name}.toml").write_bytes(
            (ROOT / "episodes" / f"{name}.toml").read_bytes())
    with pytest.raises(CertificationError, match="does not hold"):
        verify_scale(card, tmp_path)
    member_path = tmp_path / "member.jsonl.gz"
    with gzip.open(member_path, "rt") as handle:
        member_rows = [json.loads(line) for line in handle]
    for row in member_rows:
        row["survival_fraction"] = 1.0
    member_rows[0]["config"] = "other_condition"
    with gzip.open(member_path, "wt") as handle:
        for row in member_rows:
            handle.write(json.dumps(row) + "\n")
    with pytest.raises(CertificationError, match="invalid archived scale cell"):
        verify_scale(card, tmp_path)


def test_two_card_command_keeps_failed_and_unrun_gates(capsys):
    args = ["--card", str(CARD), "--card", str(SCALE_CARD)]
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "checked"
    assert [card["card_id"] for card in report["cards"]] == [
        "P2 B1a", "P2 B2b N3 development"]
    assert [card["model_discrimination"]["status"] for card in report["cards"]] == [
        "failed_at_gate_arm", "not_run"]
    assert not report["benchmark_admitted"]
    assert main(args + ["--require-benchmark-admission"]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "failed"


def test_two_cards_share_one_witness_recheck(monkeypatch):
    called = []

    def witness(reference, conditions, root, sim_binary):
        called.append((reference, conditions))
        return {"status": "pass", "binary_sha256": "a" * 64,
                "reference": reference, "conditions": conditions}

    monkeypatch.setattr("tools.certify.run_witness_conditions", witness)
    report = certify_cards([load_card(CARD), load_card(SCALE_CARD)],
                           sim_binary=Path("unused-by-fixture"))
    assert called == [("docs/reboot/witness/p2_axes.json", ["deplete_1x", "scalem3_1x"])]
    assert all(card["witness"]["status"] == "pass" for card in report["cards"])
    assert report["cards"][0]["mechanic_certified"] is True
    assert report["cards"][1]["benchmark_admitted"] is False
    with pytest.raises(CertificationError, match="needs a card"):
        certify_cards([])


def test_scale_ladder_cards_share_one_witness_recheck(monkeypatch):
    called = []

    def witness(reference, conditions, root, sim_binary):
        called.append((reference, conditions))
        return {"status": "pass", "binary_sha256": "a" * 64,
                "reference": reference, "conditions": conditions}

    monkeypatch.setattr("tools.certify.run_witness_conditions", witness)
    report = certify_cards([load_card(SCALE_CARD), load_card(SCALE_FOUR_CARD)],
                           sim_binary=Path("unused-by-fixture"))
    assert called == [("docs/reboot/witness/p2_axes.json",
                       ["scalem3_1x", "scalem4_1x"])]
    assert [card["gates"]["member_median"] for card in report["cards"]] == [1.0, 1.0]
    assert all(card["witness"]["status"] == "pass" for card in report["cards"])
    assert not report["benchmark_admitted"]


def test_scale_ladder_cli_reports_open_gates(capsys):
    args = ["--card", str(SCALE_CARD), "--card", str(SCALE_FOUR_CARD)]
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert [card["member"] for card in report["cards"]] == [
        "scalem3_1x", "scalem4_1x"]
    assert all(card["gates"]["oracle_schedule"] == "pass" for card in report["cards"])
    assert all(card["witness"]["status"] == "not_run" for card in report["cards"])
    assert not report["benchmark_admitted"]


E5_CARDS = {
    "e5_lev4": ("matched_control", "completing_trace", "references", "minimum_effect"),
    "e5_foglev4": ("matched_control", "completing_trace", "references", "minimum_effect"),
    "e5_corrq4": ("matched_control", "completing_trace", "references", "minimum_effect"),
}


@pytest.mark.parametrize("name", sorted(E5_CARDS))
def test_e5_cards_recheck_their_scripted_admission_without_admitting(name):
    report = certify(load_card(ROOT / f"docs/reboot/certification/{name}.json"))
    for part in E5_CARDS[name]:
        assert report["gates"][part] == "pass", part
    assert report["model_discrimination"]["status"] == "not_run"
    assert not report["benchmark_admitted"]


def test_e5_leviathan_card_reports_the_preset_minimum():
    report = certify(load_card(ROOT / "docs/reboot/certification/e5_lev4.json"))
    value = report["gates"]["joint_action_value"]
    assert value["lo"] > 0 and value["mean"] >= 0.03
    assert report["gates"]["O_choosing"]["at_horizon"] == 30


def test_e5_card_refuses_a_changed_threshold():
    card = deepcopy(load_card(ROOT / "docs/reboot/certification/e5_corrq4.json"))
    card["gates"]["min_corruption_cost"] = 0.05
    with pytest.raises(CertificationError, match="preset thresholds"):
        certify(card)


def test_e5_card_refuses_another_member(tmp_path):
    card = deepcopy(load_card(ROOT / "docs/reboot/certification/e5_lev4.json"))
    card["member"] = "levm3_1x"
    path = tmp_path / "card.json"
    path.write_text(json.dumps(card))
    with pytest.raises(CertificationError, match="identity"):
        load_card(path)
