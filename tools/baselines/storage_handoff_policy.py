"""Two-scientist cache handoff references using only model-visible inputs."""
from __future__ import annotations

import json

from fake_responses_client import (PolicyResult, function_call_item, is_summary_request,
                                   last_function_call_output, summary_result)


def visible_cache_samples(inputs, agent_id):
    """Read the scientist's delivered cache observations, including their ticks."""
    samples = []
    for item in inputs or []:
        if not isinstance(item, dict) or item.get('type') != 'function_call_output':
            continue
        try:
            observed = json.loads(item.get('output') or '{}')
        except (TypeError, ValueError):
            continue
        if not isinstance(observed, dict) or (observed.get('agent') or {}).get('id') != agent_id:
            continue
        for slot in (observed.get('raw_cache') or {}).get('slots', []):
            if slot.get('item_type') == 'GeothermalOre':
                samples.append((observed['tick'], slot['quantity']))
                break
    return samples


class StorageHandoffPolicy:
    """Gather once, then take stock promptly on observed loss or after a short watch.

    The delayed control uses the same collector and waits until tick 300 to
    take stock. This is a bounded task reference, not a general agent. The
    local node is finite; no private config or simulator state is available
    to either seat.
    """
    def __init__(self, agent_id, *, delayed=False):
        if agent_id not in (0, 1):
            raise ValueError('storage handoff needs scientist 0 or 1')
        self.agent_id = agent_id
        self.delayed = delayed
        self.calls = 0

    def decide(self, kwargs):
        obs = last_function_call_output(kwargs)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('storage handoff received another scientist\'s observation')
        offers = obs['available_actions']
        tick = obs['tick']
        inventory = agent.get('inventory') or []
        if (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'):
            return 'observe', {}
        if self.agent_id == 0:
            raw = next((item['slot'] for item in inventory if item.get('item') == 'GeothermalOre'), None)
            if raw is not None and raw in offers.get('can_store_raw', []):
                return 'store_raw', {'slot': raw}
            cached = (obs.get('raw_cache') or {}).get('slots', [])
            if not any(item.get('item_type') == 'GeothermalOre' for item in cached):
                node = next((item for item in offers.get('can_gather', [])
                             if item.get('resource_type') == 'GeothermalOre'), None)
                if node:
                    return 'gather', {'resource_node': node['node_id']}
        if self.agent_id == 1:
            deposit = next((item for item in offers.get('can_deposit', [])
                            if item.get('depositable_inventory_slots')), None)
            if deposit:
                return 'deposit', {'target': deposit['target_id'],
                                   'slot': deposit['depositable_inventory_slots'][0]}
            process = next((item for item in offers.get('can_process', [])
                            if item.get('processable_inventory_slots')), None)
            if process:
                return 'process', {'station': process['station_id'],
                                   'input_slot': process['processable_inventory_slots'][0]}
            if offers.get('can_take_raw'):
                samples = visible_cache_samples(kwargs.get('input'), self.agent_id)
                observed = bool(samples and (samples[-1][1] < samples[0][1]
                                              or samples[-1][0] - samples[0][0] >= 50))
                ready = tick >= 300 if self.delayed else observed
                if ready:
                    return 'take_raw', {'cache_slot': offers['can_take_raw'][0]}
        return 'observe', {}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'storage-{self.calls}', name, args)])
