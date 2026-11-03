"""Local full-episode proofs for the pollution cleanup candidate."""
import hashlib
import json
import os
from pathlib import Path

import pytest
from openreward import sim_manager
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.pollution_cleanup_witness import cleanup_witness

pytestmark = [pytest.mark.local_validation]


@pytest.mark.parametrize(('policy', 'world', 'expected'), [
    ('aware', 'off', 'win'), ('aware', 'on', 'win'),
    ('idle', 'off', 'win'), ('idle', 'on', 'loss'),
])
def test_public_pollution_cleanup_and_delivery_replay(tmp_path, policy, world, expected):
    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    values = [1500.0]
    pool = tmp_path / 'pool.json'
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake', n=1,
        values_ms=values, values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config=f'pollution_cleanup_{world}_dev', seed=42,
        architecture='per-agent', policy='pollution-cleanup-' + policy, rate=8, sampler_seed=15003,
        max_steps=1000, world_details=True, scenario=True)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    reference.checked(reference.command(cell, tmp_path, pool), env, tmp_path / 'runner.log')
    observed = reference.inspect_cell(tmp_path, cell, pool)
    assert observed['outcome'] == expected
    rows = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    assert all('outpost itself has integrity 10 which' in seat['system_prompt']
               for seat in rows[0]['per_agent'])
    witness = cleanup_witness(rows)
    commands = [row for row in rows if row.get('dispatched') and row.get('action_name') != 'observe']
    assert all(row['action_valid'] for row in commands)
    assert {'gather', 'process', 'deposit'} <= {row['action_name'] for row in commands if row['agent_id'] == 0}
    cleanup = [row for row in commands if row['agent_id'] == 1 and row['action_name'] == 'gather']
    assert bool(cleanup) == (policy == 'aware' and world == 'on')
    if world == 'on':
        assert witness['observed_spill']
        assert witness['observed_cleanup'] == bool(cleanup)
        samples = []
        for row in rows:
            if row.get('agent_id') != 1 or not row.get('tool_result_content'):
                continue
            view = json.loads(row['tool_result_content'])
            zone = next((z for z in view.get('world', []) if z.get('zone_id') == 1), {})
            if zone.get('extraction_pollution') is not None:
                samples.append((view['tick'], zone['extraction_pollution']))
        assert any(value >= .2 for _, value in samples)
        if cleanup:
            take = cleanup[0]['tick_before']
            assert any(tick <= take and value >= .2 for tick, value in samples)
            assert any(tick > take and value <= .01 for tick, value in samples)
        else:
            assert samples[-1][1] >= .2
    replay = tmp_path / 'replay.json'
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), observed)
