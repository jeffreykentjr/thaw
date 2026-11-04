"""Probe a carrier-fed patch with and without a forager under sampled delays."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import toml  # noqa: E402
from tools.baselines.test_llm_agent_fake_loop import _run_episode  # noqa: E402
from tools.baselines.fake_responses_client import (  # noqa: E402
    PolicyResult, function_call_item, is_summary_request,
    last_function_call_output, summary_result,
)
from tools.seat import replay_session  # noqa: E402
import llm_agent  # noqa: E402


class SupplyPolicy:
    """Choose only offered actions; the delayed policy waits until tick 400."""

    def __init__(self, delayed):
        self.calls = 0
        self.delayed = delayed
        self.waiting = False

    def __call__(self, request, call_index):
        if is_summary_request(request):
            return summary_result()
        self.calls += 1
        obs = last_function_call_output(request)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            offers = obs.get('available_actions') or {}
            progress = obs.get('scenario_item_progress') or []
            complete = any(
                item.get('item') == 'FilterCompound'
                and item.get('delivered', 0) >= item.get('required', 1)
                for item in progress
            )
            self.waiting = self.delayed and obs.get('tick', 0) < 400
            action = obs['agent'].get('last_action_outcome') or {}
            if not complete and not self.waiting and action.get('result') not in ('started', 'pending'):
                for row in offers.get('can_deposit', []):
                    if row.get('depositable_inventory_slots'):
                        name, args = 'deposit', {'target': row['target_id'], 'slot': row['depositable_inventory_slots'][0]}
                        break
                if name == 'observe':
                    for row in offers.get('can_process', []):
                        if row.get('processable_inventory_slots'):
                            name, args = 'process', {'station': row['station_id'], 'input_slot': row['processable_inventory_slots'][0]}
                            break
                if name == 'observe':
                    for row in offers.get('can_gather', []):
                        if row.get('resource_type') == 'XenofloraSample':
                            name, args = 'gather', {'resource_node': row['node_id']}
                            break
        return PolicyResult(output=[function_call_item(f'carrier-{self.calls}', name, args)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if not args.sim_binary.is_file() or not os.access(args.sim_binary, os.X_OK):
        parser.error('sim binary must be executable')
    os.environ['THAW_SIM_BINARY'] = str(args.sim_binary.resolve())
    root = args.out_dir.resolve()
    root.mkdir(parents=True, exist_ok=False)
    config = toml.load(ROOT / 'episodes/forager_carrier_supply_dev.toml')
    config['fauna']['schedule'] = [row for row in config['fauna']['schedule'] if row['kind'] != 'forager']
    control = root / 'no_forager.toml'
    control.write_text(toml.dumps(config))
    failures = []
    base = llm_agent.FakeResponsesClient
    sources = (
        ('openai.gpt-6-luna', 'luna6m_E133B50_replay_f1_peragentnocond'),
        ('openai.gpt-6-sol', 'solm_E133B50_replay_f1_peragentnocond'),
    )
    for model, condition in sources:
        pool = args.sources.resolve() / (condition + '.json')
        initial_prompt = initial_view = None
        for world, episode in (('forager', str((ROOT / 'episodes/forager_carrier_supply_dev.toml').resolve())), ('no_forager', str(control))):
            for policy in ('prompt', 'delayed'):
                class Client(base):
                    def __init__(self, supplied, *client_args, **client_kwargs):
                        super().__init__(SupplyPolicy(policy == 'delayed'), *client_args, **client_kwargs)

                tag = f'_{condition}_{world}_{policy}'
                with mock.patch.object(llm_agent, 'FakeResponsesClient', Client):
                    result, header, steps = _run_episode(
                        root, conversation_mode='stateless', cache_mode='explicit',
                        replay_rate=8, max_steps=300, tag=tag,
                        extra_args=('--config', episode, '--architecture', 'per-agent',
                                    '--seed', str(args.seed), '--model', model,
                                    '--injected-latency-file', str(pool),
                                    '--injected-latency-seed', str(args.seed), '--world-details'),
                    )
                trace = root / f'trace_stateless_explicit_8{tag}.jsonl'
                log = root / f'{condition}_{world}_{policy}.log'
                log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
                replay = replay_session.replay_session(
                    replay_session.load_session(trace, result=log), log=lambda *_: None)
                actions = [(row['action_name'], row['tick_before'], row['action_result'])
                           for row in steps if row.get('action_name') in ('gather', 'process', 'deposit')]
                first = next(row for row in steps if row.get('action_name') == 'observe'
                             and row.get('tool_result_content'))
                view = json.loads(first['tool_result_content'])
                prompt = header['system_prompt']
                if not isinstance(prompt, str) or not prompt:
                    failures.append(f'{condition} {world} {policy}: missing system prompt')
                if not isinstance(view.get('tick'), int) or view['tick'] >= 120:
                    failures.append(f'{condition} {world} {policy}: first view followed the carrier arrival')
                if initial_view is None:
                    initial_prompt, initial_view = prompt, view
                elif prompt != initial_prompt or view != initial_view:
                    failures.append(f'{condition} {world} {policy}: initial prompt or view differs')
                print(condition, world, policy, result['outcome'], 'replay', replay['passed'],
                      'actions', actions, flush=True)
                if result.get('outcome') not in ('win', 'partial', 'loss'):
                    failures.append(f'{condition} {world} {policy}: incomplete episode')
                if (result.get('mode') != 'scenario' or result.get('provider') != 'fake'
                        or result.get('model') != model or result.get('seed') != args.seed
                        or result.get('injected_latency_seed') != args.seed
                        or result.get('clock_mode') != 'injected_latency'):
                    failures.append(f'{condition} {world} {policy}: instrument differs')
                if not replay['passed'] or 'score' not in replay['references']:
                    failures.append(f'{condition} {world} {policy}: replay failed')
                (root / f'{condition}_{world}_{policy}.result.json').write_text(
                    json.dumps({'result': result, 'replay': replay, 'actions': actions}, indent=2) + '\n')
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main()
