"""Two-scientist cache handoff references using only model-visible inputs."""
from __future__ import annotations

import json
import re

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


def public_spoilage_period(text):
    """Read the two candidate rules from instructions supplied to the model."""
    if not isinstance(text, str) or 'never decreases on its own' not in text:
        raise ValueError('storage inference needs the stated no-spoilage hypothesis')
    matches = {int(value) for value in re.findall(r'global tick divisible\s+by\s+(\d+)', text)}
    if len(matches) != 1 or min(matches) < 1:
        raise ValueError('storage inference needs one stated positive spoilage period')
    return next(iter(matches))


def public_instruction_text(kwargs):
    parts = [kwargs.get('instructions') or '']
    for item in kwargs.get('input') or []:
        if not isinstance(item, dict) or item.get('role') not in ('developer', 'system'):
            continue
        content = item.get('content') or []
        parts.extend([content] if isinstance(content, str) else
                     [block.get('text', '') for block in content if isinstance(block, dict)])
    return '\n'.join(parts)


def consistent_cache_rules(samples, period):
    """Return rules consistent with visible tick/quantity pairs of one untouched stack."""
    if type(period) is not int or period < 1:
        raise ValueError('spoilage period must be positive')
    remaining = {'stable', 'periodic'}
    previous = None
    for sample in samples:
        if (not isinstance(sample, (list, tuple)) or len(sample) != 2
                or type(sample[0]) is not int or type(sample[1]) is not int
                or sample[0] < 0 or sample[1] < 0):
            raise ValueError('cache samples need nonnegative integer ticks and quantities')
        tick, quantity = sample
        if previous is not None:
            before_tick, before_quantity = previous
            if tick < before_tick or (tick == before_tick and quantity != before_quantity):
                raise ValueError('cache samples are not in consistent tick order')
            if tick == before_tick:
                continue
            if quantity != before_quantity:
                remaining.discard('stable')
            predicted = max(0, before_quantity - (tick // period - before_tick // period))
            if quantity != predicted:
                remaining.discard('periodic')
        previous = tick, quantity
    return remaining


class StorageHandoffPolicy:
    """Gather once, then take stock promptly on observed loss or after a short watch.

    The delayed control uses the same collector and waits until tick 300 to
    take stock. This is a bounded task reference, not a general agent. The
    local node is finite; no private config or simulator state is available
    to either seat.
    """
    def __init__(self, agent_id, *, delayed=False, infer=False):
        if agent_id not in (0, 1):
            raise ValueError('storage handoff needs scientist 0 or 1')
        self.agent_id = agent_id
        self.delayed = delayed
        self.infer = infer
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
                if self.infer:
                    period = public_spoilage_period(public_instruction_text(kwargs))
                    candidates = consistent_cache_rules(samples, period)
                    if not candidates:
                        raise ValueError('no stated cache rule explains the delivered observations')
                    ready = len(candidates) == 1
                else:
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
