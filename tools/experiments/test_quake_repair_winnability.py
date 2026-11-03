"""Local full-episode proofs for the quake-repair reference candidate."""
import hashlib
import json
import os
from pathlib import Path

import pytest

from openreward import sim_manager
from tools.experiments import quake_repair_screen
from tools.experiments import run_observed_latency_reference as reference

pytestmark = [pytest.mark.local_validation]


@pytest.mark.parametrize(('world', 'policy', 'expected'), [
    ('off', 'aware', 'win'), ('off', 'ignore', 'win'),
    ('on', 'aware', 'win'), ('on', 'ignore', 'partial'),
])
def test_quake_repair_task_has_a_legal_replayed_path(tmp_path, world, policy, expected):
    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    values = [1500.0]
    pool = tmp_path / 'pool.json'
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake', n=1,
        values_ms=values, values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config=f'quake_repair_screen_{world}_dev', seed=42,
        architecture='per-agent', policy='quake-repair-' + policy, rate=8, sampler_seed=15003,
        max_steps=1000, world_details=True, scenario=True)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    reference.checked(reference.command(cell, tmp_path, pool) + ['--infrastructure-tools'], env, tmp_path / 'runner.log')
    observed = reference.inspect_cell(tmp_path, cell, pool)
    assert observed['outcome'] == expected and observed['survival_ticks'] == 800
    witnessed = quake_repair_screen.inspect(tmp_path, cell, pool)
    assert witnessed['built'] and witnessed['saw_damage'] == (world == 'on')
    assert witnessed['repair_completed'] == (world == 'on' and policy == 'aware')
    rows = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    actions = [row for row in rows if row.get('dispatched') and row.get('action_name') != 'observe']
    assert any(row['action_name'] == 'build' and row['action_valid'] for row in actions)
    repairs = [row for row in actions if row['action_name'] == 'repair' and row['action_valid']]
    assert bool(repairs) == (world == 'on' and policy == 'aware')
    if repairs:
        first = repairs[0]
        before = [json.loads(row['tool_result_content']) for row in rows
                  if row.get('agent_id') == 0 and row.get('tool_result_content') and row.get('tick_after', 0) <= first['tick_before']]
        assert any(any(p.get('health_fraction', 1) < p.get('required_fraction', 0)
                       for p in view.get('scenario_structure_health_progress', [])) for view in before)
        after = [json.loads(row['tool_result_content']) for row in rows
                 if row.get('agent_id') == 0 and row.get('tool_result_content') and row.get('tick_after', 0) > first['tick_before']]
        assert any(any(p.get('health_fraction', 0) >= p.get('required_fraction', 1)
                       for p in view.get('scenario_structure_health_progress', [])) for view in after)
    replay = tmp_path / 'replay.json'
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), observed)
