"""Development-only source selection under changing visible resource growth."""
from pathlib import Path
import json
import sys
import toml
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools/baselines'))
from tools.baselines.test_llm_agent_fake_loop import _run_episode
from tools.baselines.fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result
from tools.seat import replay_session
import llm_agent

out = ROOT / 'target/season-source-mirrored-retry-dev-20261105'
out.mkdir(exist_ok=False)
config = toml.load(ROOT / 'episodes/flood_route_supply_dev.toml')
config['disasters'] = []
config['max_ticks'] = 400
config['map']['zones'][1]['position']['x'] = 70.0
config['map']['zones'][2]['position']['x'] = -70.0
config['params']['base_move_cost'] = 0.1
config['agents']['perception_range'] = 200.0
for resource in config['resources']:
    resource.update(quantity_max=5.0, initial_quantity=0.0, regen_rate=0.05,
                    seasonal_regrowth={'period_ticks': 120, 'multipliers': [0.0, 3.0]})
for world in ('unequal', 'unequal2', 'equal'):
    setting = toml.loads(toml.dumps(config))
    if world == 'unequal':
        setting['resources'][0]['seasonal_regrowth'] = {'period_ticks': 500, 'multipliers': [0.0, 3.0]}
    if world == 'unequal2':
        setting['resources'][1]['seasonal_regrowth'] = {'period_ticks': 500, 'multipliers': [0.0, 3.0]}
    (out / f'{world}.toml').write_text(toml.dumps(setting))

class Policy:
    def __init__(self, policy):
        self.aware = policy == 'aware'
        self.retry = policy in ('retry1', 'retry2')
        self.fixed_target = 2 if policy in ('fixed2', 'retry2') else 1
        self.switched = False
        self.target = None
        self.calls = 0
    def __call__(self, request, call_index):
        if is_summary_request(request):
            return summary_result()
        self.calls += 1
        obs = last_function_call_output(request)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            own = obs['agent']
            offers = obs.get('available_actions') or {}
            if ((own.get('last_action_outcome') or {}).get('result') not in ('started', 'pending')
                    and (own.get('location') or {}).get('kind') == 'in_zone'):
                zone = own['zone']
                inv = own.get('inventory') or []
                if zone == 0:
                    deposit = next((o for o in offers.get('can_deposit', []) if o.get('depositable_inventory_slots')), None)
                    process = next((o for o in offers.get('can_process', []) if o.get('processable_inventory_slots')), None)
                    if deposit:
                        name, args = 'deposit', {'target': deposit['target_id'], 'slot': deposit['depositable_inventory_slots'][0]}
                    elif process:
                        name, args = 'process', {'station': process['station_id'], 'input_slot': process['processable_inventory_slots'][0]}
                    elif self.target is None and obs['tick'] >= 140:
                        nodes = {z['zone_id']: next((r for r in z.get('resources', []) if r.get('type') == 'GeothermalOre'), None)
                                 for z in obs.get('world', []) if z.get('zone_id') in (1, 2)}
                        if len(nodes) != 2 or any(v is None for v in nodes.values()):
                            raise ValueError('both source observations required')
                        self.target = max((1,2), key=lambda z: (nodes[z]['quantity'], -z)) if self.aware else self.fixed_target
                        name, args = 'move_to', {'target_zone': self.target}
                elif any(x.get('item') == 'GeothermalOre' for x in inv):
                    name, args = 'move_to', {'target_zone': 0}
                elif zone == self.target:
                    offer = next((o for o in offers.get('can_gather', []) if o.get('resource_type') == 'GeothermalOre'), None)
                    if offer:
                        name, args = 'gather', {'resource_node': offer['node_id']}
                    elif self.retry and not self.switched:
                        self.switched = True
                        self.target = 2 if zone == 1 else 1
                        name, args = 'move_to', {'target_zone': self.target}
        return PolicyResult(output=[function_call_item(f'season-source-{self.calls}', name, args)])

sources = ROOT / 'target/fog-exploration-archive-restored/arxiv_fog_exploration_screen_20261104/data/sources'
base = llm_agent.FakeResponsesClient
summaries=[]
for seed in (50, 51):
    for model, poolname in (('openai.gpt-6-luna','luna6m_E133B50_replay_f1_peragentnocond'), ('openai.gpt-6-sol','solm_E133B50_replay_f1_peragentnocond')):
        initial = None
        for world in ('unequal', 'unequal2', 'equal'):
            for policy in ('aware', 'retry1', 'retry2'):
                class Client(base):
                    def __init__(self, supplied, *a, **kw):
                        super().__init__(Policy(policy), *a, **kw)
                tag=f'_{seed}_{poolname}_{world}_{policy}'
                with mock.patch.object(llm_agent, 'FakeResponsesClient', Client):
                    result, header, steps = _run_episode(out, conversation_mode='stateless', cache_mode='explicit', replay_rate=8,
                        max_steps=300, tag=tag, extra_args=('--config', str(out / f'{world}.toml'), '--architecture', 'per-agent',
                        '--seed', str(seed), '--model', model, '--injected-latency-file', str(sources / f'{poolname}.json'),
                        '--injected-latency-seed', str(seed), '--node-regrowth-rule', 'on'))
                trace=out / f'trace_stateless_explicit_8{tag}.jsonl'
                log=out / f'{tag}.log'
                log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
                replay=replay_session.replay_session(replay_session.load_session(trace, result=log),log=lambda *_:None)
                first=next(r for r in steps if r.get('action_name')=='observe' and r.get('tool_result_content'))
                view=json.loads(first['tool_result_content']); prompt=header['system_prompt']
                if view['tick']>=120: raise ValueError('first observation after divergence')
                if initial is None: initial=(prompt,view)
                elif initial!=(prompt,view): raise ValueError('initial prompt or view differs')
                if not replay['passed'] or 'score' not in replay['references']: raise ValueError('replay failed')
                actions=[(r['action_name'],r['tick_before'],r['action_result']) for r in steps if r.get('action_name') in ('move_to','gather','process','deposit')]
                row={'seed':seed,'model':model,'world':world,'policy':policy,'outcome':result['outcome'],'actions':actions,'replay':replay['passed']}
                summaries.append(row); print(row,flush=True)
(out/'rows.json').write_text(json.dumps(summaries,indent=2)+'\n')
