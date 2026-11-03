"""Public-input references for assigning a two-scientist cache handoff."""
from __future__ import annotations

import json

from fake_responses_client import (PolicyResult, function_call_item, is_summary_request,
                                   last_function_call_output, summary_result)
from storage_handoff_policy import public_instruction_text

START_TICK = 100


def own_role(kwargs):
    """Choose the faster job from this seat's supplied mechanics block."""
    text = public_instruction_text(kwargs)
    marker = 'MECHANICS (constant for this episode, JSON):\n'
    if text.count(marker) != 1:
        raise ValueError('role handoff needs one own-seat mechanics block')
    try:
        mechanics, _ = json.JSONDecoder().raw_decode(text.split(marker, 1)[1])
        gather = mechanics['gather_duration_ticks']
        process = mechanics['process_duration_ticks']
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError('role handoff needs visible gather and process durations') from exc
    if type(gather) is not int or type(process) is not int or min(gather, process) < 1 or gather == process:
        raise ValueError('role handoff needs distinct positive job durations')
    return 'gather' if gather < process else 'process'


class RoleHandoffPolicy:
    """Assign complementary jobs by own skills or by a fixed seat convention."""

    def __init__(self, agent_id, *, aware):
        if agent_id not in (0, 1):
            raise ValueError('role handoff needs scientist 0 or 1')
        self.agent_id = agent_id
        self.aware = aware
        self.calls = 0

    def decide(self, kwargs):
        obs = last_function_call_output(kwargs)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('role handoff received another scientist\'s observation')
        if type(obs.get('tick')) is not int:
            raise ValueError('role handoff needs an observation tick')
        if obs['tick'] < START_TICK:
            return 'observe', {}
        role = own_role(kwargs) if self.aware else ('gather' if self.agent_id == 0 else 'process')
        offers = obs.get('available_actions') or {}
        if (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'):
            return 'observe', {}
        inventory = agent.get('inventory') or []
        if role == 'gather':
            raw = next((item['slot'] for item in inventory if item.get('item') == 'GeothermalOre'), None)
            if raw is not None and raw in offers.get('can_store_raw', []):
                return 'store_raw', {'slot': raw}
            cache = (obs.get('raw_cache') or {}).get('slots', [])
            if not any(item.get('item_type') == 'GeothermalOre' for item in cache):
                node = next((item for item in offers.get('can_gather', [])
                             if item.get('resource_type') == 'GeothermalOre'), None)
                if node:
                    return 'gather', {'resource_node': node['node_id']}
        else:
            good = next((item['slot'] for item in inventory if item.get('item') == 'HeatCell'), None)
            raw = next((item['slot'] for item in inventory if item.get('item') == 'GeothermalOre'), None)
            deposit = next((item for item in offers.get('can_deposit', [])
                            if good in item.get('depositable_inventory_slots', [])), None)
            if good is not None and deposit:
                return 'deposit', {'target': deposit['target_id'], 'slot': good}
            process = next((item for item in offers.get('can_process', [])
                            if raw in item.get('processable_inventory_slots', [])), None)
            if raw is not None and process:
                return 'process', {'station': process['station_id'], 'input_slot': raw}
            slots = (obs.get('raw_cache') or {}).get('slots', [])
            cache = next((item['slot_index'] for item in slots
                          if item.get('item_type') == 'GeothermalOre'
                          and item.get('slot_index') in offers.get('can_take_raw', [])), None)
            if cache is not None:
                return 'take_raw', {'cache_slot': cache}
        return 'observe', {}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'role-handoff-{self.calls}', name, args)])
