"""Public train research graphs have a reusable physical deposit policy."""

from __future__ import annotations

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402
from tools import generate_tech_graph as graph  # noqa: E402
from tools import evaluate_generated_research as evaluation  # noqa: E402
from tools.generated_research_policy import BRANCHES, TRAIN, deposit_plan, play  # noqa: E402


def test_plan_uses_pre_deposit_prerequisites_for_unseen_train_seeds():
    config = graph.load_config(TRAIN)
    for seed in (1, 2, 3, 5, 9, 99, 2026):
        tree = graph.generate_tree(config, seed)
        unlocked = {"survey"}
        goal_nodes = [node["id"] for node in tree["nodes"][1:]]
        choices = {}
        for item in deposit_plan(tree, goal_nodes, "all"):
            assert graph._deposit(tree, unlocked, item, choices)
        assert unlocked == {node["id"] for node in tree["nodes"]}


@pytest.mark.parametrize("seed", (1, 2, 3))
@pytest.mark.local_validation
def test_filtered_seat_policy_wins_full_episode_against_passive_team(seed):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    played = play(seed)
    passive = play(seed, passive=True)
    assert played["tick"] == passive["tick"] == 3000
    assert played["outcome"] == "win"
    assert played["research"]["met"] is True
    assert len(played["unlocked"]) == 5
    assert sum(action["action"] == "Deposit" for action in played["actions"]) == len(
        played["deposit_plan"])
    assert passive["outcome"] == "partial"
    assert passive["research"]["met"] is False
    assert passive["unlocked"] == ["survey"]
    assert evaluation.validate_pair(played, passive, evaluation.GOAL_BUDGET_TICK) == []
    assert played["goal_tick_window"][1] <= evaluation.GOAL_BUDGET_TICK
    assert played["steps"] > passive["steps"]
    assert played["total_energy_spent"] >= 0
    assert passive["actions"] == []
    broken = dict(played, outcome="partial")
    assert any("did not win" in failure for failure in
               evaluation.validate_pair(broken, passive,
                                        evaluation.GOAL_BUDGET_TICK))


@pytest.mark.local_validation
def test_filtered_seat_policy_can_choose_and_finish_a_generated_branch():
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    played = play(7, config=BRANCHES)
    passive = play(7, passive=True, config=BRANCHES)
    assert played["outcome"] == "win"
    assert played["goal_mode"] == "any"
    assert set(played["goal_nodes"]) & set(played["unlocked"])
    assert sum(action["action"] == "Deposit" for action in played["actions"]) == 2
    assert passive["outcome"] == "partial"
    assert passive["unlocked"] == ["survey"]
    assert evaluation.validate_pair(played, passive,
                                   evaluation.GOAL_BUDGET_TICK) == []


@pytest.mark.parametrize("value", ("", "1,1", "-1", str(2**63), "1,x"))
def test_evaluation_rejects_invalid_seed_lists(value):
    with pytest.raises(evaluation.EvaluationError):
        evaluation.parse_seeds(value)
