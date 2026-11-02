"""Public smoke fixtures of the deeper research profile complete in the real sim."""

from __future__ import annotations

from pathlib import Path
import sys

import pytest
import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402
from tools import evaluate_generated_research as evaluation  # noqa: E402
from tools import generated_research_policy as policy  # noqa: E402


@pytest.mark.local_validation
def test_public_smoke_graphs_have_live_goal_and_passive_separation():
    try:
        binary = Path(_find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    seeds = (0, 1, 7, 42, 2**63 - 1)
    report = evaluation.evaluate(seeds, binary, profile="public-heldout-dev")
    assert report["status"] == "passed", report["failures"]
    assert report["summary"]["unique_graphs"] == len(seeds)
    assert report["summary"]["reference_goal_observed"] == len(seeds)
    assert report["summary"]["passive_goal_observed"] == 0
    assert set(report["summary"]["deposit_plan_lengths"]) == {4, 5, 6}
    for row in report["rows"]:
        reference, passive = row["reference"], row["passive"]
        # The survey node is unlocked at scenario start and is not a mission
        # goal. The held-out profile generates three levels with three nodes
        # each, so every generated research node is required here.
        assert reference["goal_node_count"] == 9
        assert "survey" not in reference["goal_nodes"]
        assert reference["goal_tick_window"][1] <= evaluation.HORIZON_TICK
        assert reference["research"]["met"] is True
        assert passive["research"]["met"] is False
        assert passive["unlocked"] == ["survey"]
    changed = dict(report["rows"][0]["passive"], episode_sha256="wrong")
    assert "different generated episodes" in " ".join(evaluation.validate_pair(
        report["rows"][0]["reference"], changed, evaluation.HORIZON_TICK))


def test_public_smoke_profile_refuses_unreleased_seed():
    with pytest.raises(evaluation.EvaluationError, match="public smoke seeds"):
        evaluation.evaluate((2,), Path("/bin/true"), profile="public-heldout-dev")
    with pytest.raises(evaluation.EvaluationError, match="seeds must be distinct"):
        evaluation.evaluate((), Path("/bin/true"), profile="public-heldout-dev")


@pytest.mark.local_validation
def test_policy_uses_acting_seat_capacity_override(monkeypatch):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    generate = policy.generate

    def limited_seat(config, seed, out_dir):
        report = generate(config, seed, out_dir)
        episode = toml.load(report["episode"])
        assert episode["agents"]["inventory_slots"] == 4
        episode["agents"]["inventory_slots_by_agent"] = [2, 4]
        Path(report["episode"]).write_text(toml.dumps(episode))
        return report

    monkeypatch.setattr(policy, "generate", limited_seat)
    result = policy.play(0, config=policy.PUBLIC_HELDOUT_DEV)
    assert result["outcome"] == "win"
    assert result["research"]["met"] is True
    assert result["batches"][0]["count"] == 2
    assert all(batch["count"] <= 2 for batch in result["batches"])
