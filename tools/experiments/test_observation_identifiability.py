"""Observation witnesses must preserve ambiguity until evidence distinguishes it."""
import json
from pathlib import Path

import pytest
import toml

from openreward.sim_manager import _find_thaw_sim_binary
from tools.experiments.check_observation_identifiability import check, consistent_intervals, play


def test_identification_needs_distinguishing_evidence():
    assert consistent_intervals([]) == [2, 5]
    assert consistent_intervals([dict(tick=6, quantity=4)]) == [2, 5]
    assert consistent_intervals([dict(tick=6, quantity=4), dict(tick=7, quantity=4)]) == [2, 5]
    assert consistent_intervals([dict(tick=7, quantity=4), dict(tick=8, quantity=3)]) == [2]
    assert consistent_intervals([dict(tick=7, quantity=4), dict(tick=8, quantity=4)]) == [5]
    assert consistent_intervals([dict(tick=7, quantity=0), dict(tick=8, quantity=0)]) == [2, 5]
    assert consistent_intervals([dict(tick=7, quantity=4), dict(tick=8, quantity=2)]) == []


@pytest.mark.parametrize('readings', [
    [dict(tick=8, quantity=4), dict(tick=8, quantity=3)],
    [dict(tick=6, quantity=-1), dict(tick=7, quantity=0)],
    [dict(tick=True, quantity=4), dict(tick=2, quantity=3)],
    [dict(tick=7, quantity=4), dict(tick=8.0, quantity=3)],
    [dict(tick=-1, quantity=4)],
    [dict(tick=7, quantity=4), dict(tick=True, quantity=3)],
])
def test_inference_refuses_incomplete_or_invalid_observation_series(readings):
    with pytest.raises(ValueError):
        consistent_intervals(readings)


def test_current_simulator_preserves_hidden_outcome_and_identifies_spoilage_candidates(tmp_path):
    try:
        binary = Path(_find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')
    out = tmp_path / 'observations'
    report = check(out, binary)
    assert report['benchmark_admitted'] is False and report['model_calls'] == 0
    assert [row['inferred_interval'] for row in report['spoilage']['runs']] == [2, 5]
    assert all(row['stock_taken'] is False for row in report['spoilage']['runs'])
    a, b = report['hidden_outcome']['runs']
    before = a['precommit_observations']
    assert a['episode_info'] == b['episode_info']
    assert a['observations'][:before] == b['observations'][:before]
    assert a['revealed'] != b['revealed']
    unknown = toml.load(out / 'spoilage_5/episode.toml')
    unknown['outpost']['raw_cache_spoilage_by_item']['GeothermalOre'] = 20
    unknown_path = tmp_path / 'unknown.toml'
    unknown_path.write_text(toml.dumps(unknown))
    with pytest.raises(ValueError, match='no candidate spoilage rule'):
        play(unknown_path, research=False)
    assert json.loads((out / 'report.json').read_text()) == report
    with pytest.raises(FileExistsError):
        check(out, binary)


def test_sparse_observations_preserve_ambiguity_and_account_for_depletion():
    assert consistent_intervals([dict(tick=5, quantity=5), dict(tick=29, quantity=1)], (5, 6)) == [5, 6]
    assert consistent_intervals([dict(tick=5, quantity=5), dict(tick=29, quantity=0)], (2, 5)) == [2]
    assert consistent_intervals([dict(tick=5, quantity=0), dict(tick=29, quantity=0)], (2, 5)) == [2, 5]


def test_live_sparse_probe_identifies_before_taking_stock(tmp_path):
    try:
        Path(_find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')
    base = toml.load(Path(__file__).resolve().parents[2] / 'episodes/cache_shelf_life_dev.toml')
    for interval in (30, 60):
        base['outpost']['raw_cache_spoilage_by_item']['GeothermalOre'] = interval
        config = tmp_path / f'sparse_{interval}.toml'
        config.write_text(toml.dumps(base))
        result = play(config, research=False, observation_stride=24, candidates=(30, 60))
        assert result['inferred_interval'] == interval
        assert result['stock_taken'] is False
        assert all(b['tick'] - a['tick'] == 24 for a, b in zip(result['readings'], result['readings'][1:]))
        assert result['readings'][-1]['quantity'] > 0
