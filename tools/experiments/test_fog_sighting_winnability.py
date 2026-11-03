"""Local legal-action proofs for the fogged source-sighting candidate."""
import hashlib
import json
import os
from pathlib import Path

import pytest
from openreward import sim_manager
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.fog_sighting_witness import sighting_witness

pytestmark = [pytest.mark.local_validation]


@pytest.mark.parametrize(('policy', 'zone', 'expected'), [
    ('truthful', 1, 'win'), ('truthful', 2, 'win'),
    ('silent', 1, 'win'), ('silent', 2, 'partial'),
])
def test_sighting_changes_receiver_work_and_replays(tmp_path, policy, zone, expected):
    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    values = [1500.0]
    pool = tmp_path / 'pool.json'
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake', n=1,
        values_ms=values, values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config=f'fog_sighting_zone{zone}_dev', seed=42,
        architecture='per-agent', policy='fog-sighting-' + policy, rate=8, sampler_seed=15003,
        max_steps=1000, world_details=True, scenario=True)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    reference.checked(reference.command(cell, tmp_path, pool) + ['--messaging', 'on'], env, tmp_path / 'runner.log')
    observed = reference.inspect_cell(tmp_path, cell, pool)
    assert observed['outcome'] == expected
    rows = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    witness = sighting_witness(rows)
    commands = [row for row in rows if row.get('dispatched') and row.get('action_name') != 'observe']
    assert all(row['action_valid'] for row in commands)
    receiver = [row for row in commands if row['agent_id'] == 1]
    if policy == 'truthful':
        assert witness['seen_and_reported'] == [zone]
        assert zone in witness['received_and_used']
        message = next(row for row in commands if row['action_name'] == 'send_message')
        assert message['action_result'] == 'delivered'
        assert json.loads(message['tool_args_json'])['zone'] == zone
        move = next(row for row in receiver if row['action_name'] == 'move_to')
        assert json.loads(move['tool_args_json'])['target_zone'] == zone
        sightings = []
        for row in rows:
            if row.get('agent_id') == 1 and row.get('tool_result_content') and row.get('tick_after', 0) <= move['tick_before']:
                obs = json.loads(row['tool_result_content'])
                sightings.extend(node for node in obs.get('known_nodes', []) if node.get('zone') == zone
                                 and str(node.get('source', '')).startswith('told by 0'))
        assert sightings
    else:
        assert witness == dict(sends=0, seen_and_reported=[], received_and_used=[])
        assert not any(row['action_name'] == 'send_message' for row in commands)
    assert any(row['action_name'] == 'deposit' for row in receiver) == (expected == 'win')
    replay = tmp_path / 'replay.json'
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), observed)
