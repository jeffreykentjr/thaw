import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
from fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result
import llm_agent


class Probe:
    def __init__(self, seat, aware):
        self.seat, self.aware, self.n = seat, aware, 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        obs = last_function_call_output(kwargs)
        action, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            agent, offers = obs['agent'], obs.get('available_actions') or {}
            if agent.get('id') != self.seat:
                raise ValueError('wrong visible seat')
            if (agent.get('last_action_outcome') or {}).get('result') not in ('started', 'pending'):
                inv = agent.get('inventory') or []
                if self.seat == 0:
                    raw = next((x['slot'] for x in inv if x.get('item') == 'XenofloraSample'), None)
                    if raw is not None and raw in offers.get('can_store_raw', []):
                        action, args = 'store_raw', {'slot': raw}
                    elif not any(s.get('item_type') == 'XenofloraSample' for s in (obs.get('raw_cache') or {}).get('slots', [])):
                        node = next((r for z in obs.get('world') or [] for r in z.get('resources') or []
                                     if r.get('type') == 'XenofloraSample'), None)
                        available = next((x for x in offers.get('can_gather') or []
                                          if x.get('resource_type') == 'XenofloraSample'), None)
                        if available and (not self.aware or node and node.get('quantity', 0) >= 4.5):
                            action, args = 'gather', {'resource_node': available['node_id']}
                else:
                    good = next((x['slot'] for x in inv if x.get('item') == 'FilterCompound'), None)
                    raw = next((x['slot'] for x in inv if x.get('item') == 'XenofloraSample'), None)
                    deposit = next((x for x in offers.get('can_deposit') or [] if good in x.get('depositable_inventory_slots', [])), None)
                    process = next((x for x in offers.get('can_process') or [] if raw in x.get('processable_inventory_slots', [])), None)
                    slots = (obs.get('raw_cache') or {}).get('slots', [])
                    cached = next((x['slot_index'] for x in slots if x.get('item_type') == 'XenofloraSample'
                                   and x.get('slot_index') in offers.get('can_take_raw', [])), None)
                    if good is not None and deposit:
                        action, args = 'deposit', {'target': deposit['target_id'], 'slot': good}
                    elif raw is not None and process:
                        action, args = 'process', {'station': process['station_id'], 'input_slot': raw}
                    elif cached is not None:
                        action, args = 'take_raw', {'cache_slot': cached}
        self.n += 1
        return PolicyResult(output=[function_call_item(f'season-probe-{self.n}', action, args)])


original = llm_agent.build_fake_policy
aware = sys.argv.pop(1) == 'aware'
def make(spec, agent_count, *, env=None, agent_id=None, seed=None, mistake=None):
    if spec == 'surface-feedback':
        return Probe(agent_id, aware)
    return original(spec, agent_count, env=env, agent_id=agent_id, seed=seed, mistake=mistake)
llm_agent.build_fake_policy = make
llm_agent.main()
