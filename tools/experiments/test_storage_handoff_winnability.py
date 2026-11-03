"""Local full-episode proofs for the cache handoff calibration candidate."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest
from openreward import sim_manager
from tools.experiments import run_observed_latency_reference as reference

pytestmark = [pytest.mark.local_validation]


@pytest.mark.parametrize(('policy', 'world', 'outcome'), [
    ('watch', 'off', 'win'), ('watch', 'on', 'win'),
    ('delay', 'off', 'win'), ('delay', 'on', 'partial'),
])
def test_public_cache_handoff_episode_replays(tmp_path, policy, world, outcome):
    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    pool = tmp_path / 'pool.json'
    values = [1500.0]
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake',
        n=1, values_ms=values, values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config='cache_handoff_spoilage_' + world + '_dev',
        seed=42, architecture='per-agent', policy='storage-handoff-' + policy,
        rate=8, sampler_seed=15003, max_steps=1000, world_details=True, scenario=True)
    command = reference.command(cell, tmp_path, pool) + ['--economy-tools']
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    reference.checked(command, env, tmp_path / 'runner.log')
    observed = reference.inspect_cell(tmp_path, cell, pool)
    assert observed['outcome'] == outcome
    trace = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    commands = [row for row in trace if row.get('dispatched') and row.get('action_name') != 'observe']
    assert all(row['action_valid'] for row in commands)
    assert {'gather', 'store_raw'} <= {row['action_name'] for row in commands}
    if outcome == 'win':
        assert {'take_raw', 'process', 'deposit'} <= {row['action_name'] for row in commands}
    if (policy, world) == ('watch', 'on'):
        take = next(row['tick_before'] for row in commands if row['action_name'] == 'take_raw')
        samples = []
        for row in trace:
            if row.get('agent_id') != 1 or not row.get('tool_result_content'):
                continue
            obs = json.loads(row['tool_result_content'])
            if obs['tick'] > take:
                continue
            slots = (obs.get('raw_cache') or {}).get('slots', [])
            samples.extend(slot['quantity'] for slot in slots if slot.get('item_type') == 'GeothermalOre')
        assert len(samples) >= 2 and min(samples) < samples[0]
    replay = tmp_path / 'replay.json'
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), observed)
