"""Run one seed of the flood-route candidate under sampled delays."""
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


class RoutePolicy:
    """Attempt a waypoint, then recover from a refused move when enabled."""

    def __init__(self, policy):
        self.calls = 0
        self.policy = policy
        self.stage = 'start'

    def __call__(self, request, call_index):
        if is_summary_request(request):
            return summary_result()
        self.calls += 1
        obs = last_function_call_output(request)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            own = obs['agent']
            offers = obs.get('available_actions') or {}
            outcome = own.get('last_action_outcome') or {}
            location = own.get('location') or {}
            if (outcome.get('result') not in ('started', 'pending')
                    and location.get('kind') == 'in_zone'):
                zone = own['zone']
                if self.policy == 'naive':
                    pass
                elif self.stage == 'start' and zone == 0:
                    name, args = 'move_to', {'target_zone': 4}
                    self.stage = 'junction'
                elif self.stage == 'junction' and zone == 4 and obs['tick'] >= 140:
                    name, args = 'move_to', {'target_zone': 1}
                    self.stage = 'waypoint'
                elif self.stage == 'waypoint' and zone == 4 and outcome.get('result') == 'failed_precondition':
                    if self.policy == 'aware':
                        name, args = 'move_to', {'target_zone': 3}
                        self.stage = 'source'
                elif self.stage == 'waypoint' and zone == 1:
                    name, args = 'move_to', {'target_zone': 3}
                    self.stage = 'source'
                elif self.stage == 'source' and zone == 3:
                    for item in offers.get('can_gather', []):
                        if item.get('resource_type') == 'GeothermalOre':
                            name, args = 'gather', {'resource_node': item['node_id']}
                            self.stage = 'gather'
                            break
                elif self.stage == 'gather' and zone == 3 and any(
                        item.get('item') == 'GeothermalOre' for item in own.get('inventory', [])):
                    name, args = 'move_to', {'target_zone': 0}
                    self.stage = 'return'
                elif self.stage == 'return' and zone == 0:
                    for item in offers.get('can_process', []):
                        if item.get('processable_inventory_slots'):
                            name, args = 'process', {'station': item['station_id'],
                                                     'input_slot': item['processable_inventory_slots'][0]}
                            self.stage = 'process'
                            break
                elif self.stage == 'process' and zone == 0:
                    for item in offers.get('can_deposit', []):
                        if item.get('depositable_inventory_slots'):
                            name, args = 'deposit', {'target': item['target_id'],
                                                     'slot': item['depositable_inventory_slots'][0]}
                            self.stage = 'done'
                            break
        return PolicyResult(output=[function_call_item(f'recovery-{self.calls}', name, args)])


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
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    episode = ROOT / 'episodes/flood_recovery_supply_dev.toml'
    config = toml.load(episode)
    config['disasters'] = []
    control = out / 'no_flood.toml'
    control.write_text(toml.dumps(config))
    sources = (
        ('openai.gpt-6-luna', 'luna6m_E133B50_replay_f1_peragentnocond'),
        ('openai.gpt-6-sol', 'solm_E133B50_replay_f1_peragentnocond'),
    )
    failures = []
    base = llm_agent.FakeResponsesClient
    for model, condition in sources:
        pool = args.sources.resolve() / (condition + '.json')
        initial_prompt = initial_view = None
        for world, path in (('flood', str(episode)), ('no_flood', str(control))):
            for policy in ('aware', 'fixed', 'naive'):
                class Client(base):
                    def __init__(self, supplied, *client_args, **client_kwargs):
                        super().__init__(RoutePolicy(policy), *client_args, **client_kwargs)

                tag = f'_{condition}_{world}_{policy}'
                with mock.patch.object(llm_agent, 'FakeResponsesClient', Client):
                    result, header, steps = _run_episode(
                        out, conversation_mode='stateless', cache_mode='explicit',
                        replay_rate=8, max_steps=300, tag=tag,
                        extra_args=('--config', path, '--architecture', 'per-agent',
                                    '--seed', str(args.seed), '--model', model,
                                    '--injected-latency-file', str(pool),
                                    '--injected-latency-seed', str(args.seed),
                                    '--world-details', '--world-geometry'),
                    )
                trace = out / f'trace_stateless_explicit_8{tag}.jsonl'
                log = out / f'{condition}_{world}_{policy}.log'
                log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
                replay = replay_session.replay_session(
                    replay_session.load_session(trace, result=log), log=lambda *_: None)
                actions = [(row['action_name'], row['tick_before'], row['action_result'])
                           for row in steps if row.get('action_name') in ('move_to', 'gather', 'process', 'deposit')]
                if policy == 'naive' and actions:
                    failures.append(f'{condition} {world} {policy}: passive policy acted')
                if policy != 'naive' and (not actions or actions[0][0] != 'move_to' or actions[0][1] >= 120):
                    failures.append(f'{condition} {world} {policy}: departure did not precede flood')
                first = next(row for row in steps if row.get('action_name') == 'observe'
                             and row.get('tool_result_content'))
                view, prompt = json.loads(first['tool_result_content']), header['system_prompt']
                if not isinstance(prompt, str) or not prompt or view.get('tick', 120) >= 120:
                    failures.append(f'{condition} {world} {policy}: invalid initial view')
                if initial_view is None:
                    initial_prompt, initial_view = prompt, view
                elif prompt != initial_prompt or view != initial_view:
                    failures.append(f'{condition} {world} {policy}: initial prompt or view differs')
                if (result.get('outcome') not in ('win', 'partial', 'loss')
                        or result.get('mode') != 'scenario' or result.get('provider') != 'fake'
                        or result.get('model') != model or result.get('seed') != args.seed
                        or result.get('injected_latency_seed') != args.seed
                        or result.get('clock_mode') != 'injected_latency'):
                    failures.append(f'{condition} {world} {policy}: incomplete episode or instrument differs')
                if not replay['passed'] or 'score' not in replay['references']:
                    failures.append(f'{condition} {world} {policy}: replay failed')
                print(condition, world, policy, result['outcome'], 'replay', replay['passed'],
                      'actions', actions, flush=True)
                (out / f'{condition}_{world}_{policy}.result.json').write_text(
                    json.dumps({'result': result, 'replay': replay, 'actions': actions}, indent=2) + '\n')
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main()
