"""Public train research graphs have a reusable physical deposit policy."""

from __future__ import annotations

from pathlib import Path
import sys
import json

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


@pytest.mark.parametrize(('branching', 'choice'), [(2, 0), (2, 1), (3, 0), (3, 1), (3, 2)])
@pytest.mark.local_validation
def test_each_generated_choice_can_finish_in_the_simulator(tmp_path, branching, choice):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    config = json.loads(BRANCHES.read_text())
    config['branching'] = branching
    path = tmp_path / 'branches.json'
    path.write_text(json.dumps(config))
    goal = f'r2_{choice}'
    played = play(201, config=path, goal_node=goal)
    assert played['outcome'] == 'win' and played['research']['met'] is True
    assert goal in played['unlocked'] and played['goal_nodes'] == [goal]
    assert {n for n in played['unlocked'] if n.startswith('r1_')} == {f'r1_{choice}'}


@pytest.mark.parametrize('seed', (201, 202))
@pytest.mark.parametrize(('depth', 'choice_level'), ((3, 1), (3, 2), (5, 3)))
@pytest.mark.parametrize('choice', (0, 1, 2))
@pytest.mark.local_validation
def test_deeper_generated_choices_finish_in_the_simulator(tmp_path, seed, depth, choice_level, choice):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('no thaw-sim binary; run cargo build')
    config = json.loads(BRANCHES.read_text())
    config.update(depth=depth, branching=3, choice_level=choice_level)
    path = tmp_path / 'deeper-branches.json'
    path.write_text(json.dumps(config))
    goal = f'r{depth}_{choice}'
    played = play(seed, config=path, goal_node=goal)
    assert played['outcome'] == 'win' and played['research']['met'] is True
    assert played['goal_nodes'] == [goal] and goal in played['unlocked']
    assert played['goal_tick'] <= evaluation.GOAL_BUDGET_TICK
    assert {n for n in played['unlocked'] if n.startswith(f'r{choice_level}_')} == {
        f'r{choice_level}_{choice}'}


@pytest.mark.parametrize("value", ("", "1,1", "-1", str(2**63), "1,x"))
def test_evaluation_rejects_invalid_seed_lists(value):
    with pytest.raises(evaluation.EvaluationError):
        evaluation.parse_seeds(value)


@pytest.mark.parametrize(('profile', 'scope'), [
    ('train', 'public_train_development_only'),
    ('branches', 'public_branch_train_development_only'),
    ('public-heldout-dev', 'public_heldout_smoke_development_only'),
])
def test_evaluation_reports_the_selected_profile_scope(monkeypatch, profile, scope):
    monkeypatch.setenv('THAW_SIM_BINARY', '/bin/true')
    monkeypatch.setattr(evaluation, 'play', lambda seed, **kwargs: {'seed': seed})
    monkeypatch.setattr(evaluation, 'validate_pair', lambda *args: [])
    monkeypatch.setattr(evaluation, 'summarize', lambda rows: {})
    report = evaluation.evaluate((0,), Path('/bin/true'), profile=profile)
    assert report['scope'] == scope
    assert report['heldout_evaluation'] is False and report['benchmark_admitted'] is False


def test_branch_cli_defaults_to_public_training_seeds(tmp_path, monkeypatch):
    captured = {}

    def evaluate(seeds, binary, budget, profile):
        captured.update(seeds=seeds, profile=profile)
        return {'status': 'passed', 'summary': {}, 'failures': []}

    monkeypatch.setattr(evaluation, 'evaluate', evaluate)
    assert evaluation.main(['--sim-binary', '/bin/true', '--out', str(tmp_path / 'report.json'),
                            '--profile', 'branches']) == 0
    assert captured == {'seeds': evaluation.PUBLIC_TRAIN_SEEDS, 'profile': 'branches'}
