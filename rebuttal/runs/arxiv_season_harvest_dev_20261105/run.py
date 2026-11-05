from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import json
import os
import subprocess
import sys
import toml

from tools.experiments import run_observed_latency_reference as reference

root = Path.cwd()
out = root / 'target/season-harvest-cost-dev-20261105'
out.mkdir(exist_ok=False)
binary = root / 'target/recovery-pilot-release/release/thaw-sim'
pools = {'luna6m': root / 'rebuttal/runs/arxiv_clock_source_context_v3/revalidation/luna6m_E133B50_replay_f1_peragentnocond.pool.json', 'solm': root / 'rebuttal/runs/arxiv_clock_source_sol_coverage_v1/solm_E133B50_replay_f1_peragentnocond/latency_pool.json'}
base = toml.load(root / 'episodes/cache_handoff_spoilage_off_dev.toml')
base['max_ticks'] = 300
base['params']['gather_duration'] = 35
node = base['resources'][0]
node.update(resource_type='xenoflora_sample', quantity_max=5., initial_quantity=2., quality=1., regen_rate=.04)
base['resources'] = [node]
base['scenario']['success_criteria'] = [{'type': 'deliver_item_quantity', 'item': 'FilterCompound', 'quantity': 4}]
cells = []
for world in ('season', 'flat'):
    config = toml.loads(toml.dumps(base))
    if world == 'season':
        config['resources'][0]['seasonal_regrowth'] = {'period_ticks': 80, 'multipliers': [0., 3.]}
    else:
        config['resources'][0]['regen_rate'] = .06
    path = out / f'{world}.toml'
    path.write_text(toml.dumps(config))
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        for policy in ('aware', 'naive'):
            for seed in (9012, 9013):
                cells.append(dict(**source, config=str(path), policy='surface-feedback', rate=8, seed=seed,
                                  sampler_seed=seed + 10000, max_steps=1000, world_details=True,
                                  scenario=True, name=f"{source['controller']}-{world}-{policy}-{seed}", awareness=policy))

def run(cell):
    directory = out / cell['name']
    directory.mkdir()
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'))
    cmd = reference.command(cell, directory, pools[cell['controller']])
    cmd = [sys.executable, str(root / 'target/season-supply-probe-agent.py'), cell['awareness'], *cmd[2:]]
    cmd += ['--economy-tools', '--task-brief', 'Gather xenoflora, store it in the shared cache, process it and deposit FilterCompound.']
    with (directory / 'runner.log').open('w') as log:
        subprocess.run(cmd, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
    row = dict(**cell, **reference.inspect_cell(directory, cell, pools[cell['controller']]))
    with (directory / 'replay.log').open('w') as log:
        subprocess.run(reference.replay_command(directory, binary, directory / 'replay.json'),
                       cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
    reference.validate_replay(reference.read(directory / 'replay.json'), row)
    return row

with ThreadPoolExecutor(max_workers=8) as executor, (out / 'rows.jsonl').open('w') as stream:
    for future in as_completed([executor.submit(run, cell) for cell in cells]):
        row = future.result()
        stream.write(json.dumps(row, sort_keys=True) + '\n')
        stream.flush()
        print(row['name'], row['outcome'], row['survival_ticks'], flush=True)
