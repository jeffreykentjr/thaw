"""Measure fake-provider latency for matched recovery reference policies."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('recovery_probe', ROOT / 'rebuttal/runs/arxiv_flood_recovery_dev_20261104/probe.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
from tools.baselines.test_llm_agent_fake_loop import _run_episode  # noqa: E402
from tools.seat import replay_session  # noqa: E402
import llm_agent  # noqa: E402

MODELS = {'luna': 'openai.gpt-6-luna', 'sol': 'openai.gpt-6-sol'}
CONFIGS = {'flood': ROOT / 'episodes/flood_recovery_supply_dev.toml',
           'no_flood': ROOT / 'episodes/flood_recovery_supply_control_dev.toml'}


def worker(args):
    os.environ['THAW_SIM_BINARY'] = str(args.sim_binary.resolve())
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = llm_agent.FakeResponsesClient
    class Client(base):
        def __init__(self, supplied, *client_args, **client_kwargs):
            super().__init__(probe.RoutePolicy(args.policy), *client_args, **client_kwargs)
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client):
        result, header, steps = _run_episode(
            out, conversation_mode='stateless', cache_mode='explicit',
            replay_rate=8, latency_ms=250, max_steps=0,
            extra_args=('--config', str(CONFIGS[args.world]), '--architecture', 'per-agent',
                        '--seed', str(args.seed), '--model', MODELS[args.model],
                        '--world-details', '--world-geometry'))
    trace = out / 'trace_stateless_explicit_8.jsonl'
    log = out / 'result.log'
    log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
    replay = replay_session.replay_session(replay_session.load_session(trace, result=log),
                                           log=lambda *_: None)
    actions = [(step['action_name'], step['tick_before'], step['action_result']) for step in steps
               if step.get('action_name') in ('move_to', 'gather', 'process', 'deposit')]
    first = next(row for row in steps if row.get('action_name') == 'observe'
                 and row.get('tool_result_content'))
    view = json.loads(first['tool_result_content'])
    assert result.get('outcome') in ('win', 'partial', 'loss') and result.get('mode') == 'scenario'
    assert result.get('provider') == 'fake' and result.get('clock_mode') == 'latency_replay'
    assert result.get('model') == MODELS[args.model] and result.get('seed') == args.seed
    assert result.get('clock_diagnostics', {}).get('charges_match') is True
    assert result['scenario_results'][0]['met'] == (result['outcome'] == 'win')
    assert replay['passed'] and 'score' in replay['references'] and view['tick'] < 120
    if args.policy == 'naive':
        assert not actions
    else:
        assert actions and actions[0][0] == 'move_to' and actions[0][1] < 120
    record = {'seed': args.seed, 'model': args.model, 'world': args.world, 'policy': args.policy,
              'result': result, 'replay': replay, 'actions': actions,
              'first_view_tick': view['tick'], 'prompt_hash': header['system_prompt_sha256'],
              'tool_hash': header['tool_schema_sha256']}
    (out / 'case.json').write_text(json.dumps(record, indent=2) + '\n')
    print(args.seed, args.model, args.world, args.policy, result['outcome'], 'replay', replay['passed'], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--seed', type=int)
    parser.add_argument('--model', choices=MODELS)
    parser.add_argument('--world', choices=CONFIGS)
    parser.add_argument('--policy', choices=('aware', 'fixed', 'naive'))
    args = parser.parse_args()
    if args.worker:
        if args.seed is None or not all((args.model, args.world, args.policy)):
            parser.error('worker requires seed, model, world and policy')
        worker(args)
        return
    if args.workers < 1 or not args.sim_binary.is_file():
        parser.error('workers must be positive and the simulator must exist')
    digest = hashlib.sha256()
    with args.sim_binary.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    if digest.hexdigest() != 'ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec':
        parser.error('simulator differs from the calibrated build')
    args.out_dir.mkdir(parents=True, exist_ok=False)
    cells = [(seed, model, world, policy) for seed in range(7401, 7406)
             for model in MODELS for world in CONFIGS for policy in ('aware', 'fixed', 'naive')]
    def invoke(cell):
        seed, model, world, policy = cell
        name = f'{seed}_{model}_{world}_{policy}'
        command = [sys.executable, __file__, '--worker', '--out-dir', str(args.out_dir / name),
                   '--sim-binary', str(args.sim_binary.resolve()), '--seed', str(seed), '--model', model,
                   '--world', world, '--policy', policy]
        with (args.out_dir / f'{name}.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=240)
        return cell, result.returncode
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(invoke, cell): cell for cell in cells}
        for future in as_completed(futures):
            try:
                cell, code = future.result()
                print(cell, 'exit', code, flush=True)
                if code:
                    failures.append((cell, code))
            except Exception as exc:
                failures.append((futures[future], str(exc)))
    if failures:
        raise SystemExit(str(failures))


if __name__ == '__main__':
    main()
