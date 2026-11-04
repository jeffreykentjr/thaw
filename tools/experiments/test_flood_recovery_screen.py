"""The flood screen must distinguish an effect from missing evidence."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    'flood_recovery_screen', ROOT / 'rebuttal/runs/arxiv_flood_recovery_screen_20261104/run.py')
screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screen)


def rows(*, effect):
    return [
        {'condition': condition, 'world': world, 'policy': policy, 'seed': seed,
         'win': policy != 'naive' and not (effect and world == 'flood' and policy == 'fixed')}
        for condition in screen.CONDITIONS for world in screen.WORLDS
        for policy in screen.POLICIES for seed in screen.SEEDS
    ]


def test_complete_contrast_passes_but_zero_effect_gates_out():
    passed = screen.summarize(rows(effect=True), [])
    assert passed['status'] == 'passed'
    assert all(group['interval_95'] == [1, 1] for group in passed['groups'])
    assert screen.summarize(rows(effect=False), [])['status'] == 'gated_out'
    assert not passed['model_confirmation_admitted']


def test_missing_duplicate_or_failed_evidence_is_incomplete():
    valid = rows(effect=True)
    assert screen.summarize(valid[:-1], [])['status'] == 'incomplete'
    assert screen.summarize(valid[:-1] + [valid[0]], [])['status'] == 'incomplete'
    assert screen.summarize(valid, ['replay failed'])['status'] == 'incomplete'
