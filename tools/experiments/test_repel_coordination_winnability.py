"""Local full-episode proofs for the three-scientist repel candidate."""
import hashlib
import copy
import json
import os
from pathlib import Path

import pytest

from openreward import sim_manager
from tools.experiments import run_observed_latency_reference as reference

pytestmark = [pytest.mark.local_validation]


@pytest.mark.parametrize(('threshold', 'policy', 'expected'), [
    (1, 'coordinated', 'win'), (1, 'solo', 'win'),
    (3, 'coordinated', 'win'), (3, 'solo', 'partial'),
])
def test_observed_repel_requires_distinct_scientists(tmp_path, threshold, policy, expected):
    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    values = [1500.0]
    pool = tmp_path / 'pool.json'
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake', n=1,
        values_ms=values, values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config=f'repel_coordination_{threshold}_dev', seed=42,
        architecture='per-agent', policy='repel-' + policy, rate=8, sampler_seed=15003,
        max_steps=1000, scenario=True, agent_count=3)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'),
               THAW_SIM_EXTRA_ARGS=f'--fauna-log {tmp_path / "fauna.jsonl"}')
    reference.checked(reference.command(cell, tmp_path, pool), env, tmp_path / 'runner.log')
    results = [json.loads(line.removeprefix('RESULT_JSON: ')) for line in (tmp_path / 'runner.log').read_text().splitlines()
               if line.startswith('RESULT_JSON: ')]
    assert len(results) == 1 and results[0]['outcome'] == expected
    assert results[0]['agent_count'] == 3 and results[0]['survival_ticks'] == 1000
    observed = reference.inspect_cell(tmp_path, cell, pool)
    assert set(observed['cadence']['scientists']) == {'0', '1', '2'}
    trace = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    altered = copy.deepcopy(trace)
    third = next(row for row in altered if row.get('agent_id') == 2 and row.get('clock_billed') is True)
    third['clock_input']['applied_ms'] += 1
    with pytest.raises(ValueError):
        reference.validate_draws(altered, cell, reference.read(pool))
    events = [json.loads(line) for line in (tmp_path / 'fauna.jsonl').read_text().splitlines()]
    repelled = [row for row in events if row['event'] == 'leviathan_repelled']
    if expected == 'win':
        assert len(repelled) == 1 and len(set(repelled[0]['contributors'])) == threshold
        completed = [row for row in events if row['event'] == 'repel_complete' and row['counted']
                     and row['tick'] <= repelled[0]['tick']]
        relevant = [row for row in completed if row['agent'] in repelled[0]['contributors']]
        assert set(row['agent'] for row in relevant) == set(repelled[0]['contributors'])
        assert max(row['tick'] for row in relevant) - min(row['tick'] for row in relevant) < 240
    else:
        assert not repelled
        assert {row['agent'] for row in events if row['event'] == 'repel_complete' and row['counted']} == {0}
    replay = tmp_path / 'replay.json'
    env.pop('THAW_SIM_EXTRA_ARGS')
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), observed)
