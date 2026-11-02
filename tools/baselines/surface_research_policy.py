"""Public-input references for the two-branch research choice."""
from __future__ import annotations

import ast
import json

from fake_responses_client import (PolicyResult, function_call_item, is_summary_request,
                                   last_function_call_output, summary_result)
from surface_supply_policy import SurfaceSupplyPolicy, public_rules


def public_choice(kwargs, *, thermal_first):
    texts = [kwargs.get('instructions') or '']
    for item in kwargs.get('input') or []:
        if item.get('role') not in ('developer', 'system'):
            continue
        content = item.get('content') or []
        texts.extend([content] if isinstance(content, str) else
                     [part.get('text', '') for part in content if isinstance(part, dict)])
    lines = '\n'.join(texts).splitlines()
    graph_line = next((line for line in lines if line.startswith('PUBLIC RESEARCH GRAPH: ')), None)
    goal_line = next((line.strip() for line in lines if line.strip().startswith('Scenario criteria: ')), None)
    if not graph_line or not goal_line:
        raise ValueError('research choice needs its public graph and goal')
    graph = json.loads(graph_line.split(': ', 1)[1])
    goal = ast.literal_eval(goal_line.split(': ', 1)[1])
    if goal.get('type') != 'complete_research' or len(goal.get('node_ids') or []) != 1:
        raise ValueError('research choice needs one specified research node')
    target = next((node for node in graph['nodes'] if node['id'] == goal['node_ids'][0]), None)
    if not target or not target.get('choice_group'):
        raise ValueError('research goal is not a public exclusive choice')
    choices = [node for node in graph['nodes'] if node.get('choice_group') == target['choice_group']]
    starts = {node['id'] for node in graph['nodes'] if node.get('trigger', {}).get('type') == 'start'}
    if any(not set(node.get('prerequisites') or []).issubset(starts) for node in choices):
        raise ValueError('research choice requires immediately available branches')
    triggers = [node.get('trigger', {}).get('item') for node in choices]
    if (len(choices) != 2 or set(triggers) != {'heat_cell', 'fuel_rod'}
            or any(node.get('trigger', {}).get('type') != 'station_deposit' for node in choices)):
        raise ValueError('research choice needs distinct public deposit triggers')
    if thermal_first:
        target = next((node for node in choices if node.get('trigger', {}).get('item') == 'heat_cell'), None)
    if not target or target.get('trigger', {}).get('item') not in ('heat_cell', 'fuel_rod'):
        raise ValueError('research choice has no supported visible deposit trigger')
    return target, {node['id'] for node in choices}


class SurfaceResearchPolicy:
    """Select a branch from public instructions, then maintain the station."""
    def __init__(self, agent_id, *, thermal_first=False):
        if agent_id not in (0, 1):
            raise ValueError('research choice needs two separate scientists')
        self.agent_id = agent_id
        self.thermal_first = thermal_first
        self.supply = SurfaceSupplyPolicy(agent_id, feedback=True)
        self.turn = 0

    def decide(self, kwargs):
        obs = last_function_call_output(kwargs)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('research choice received another scientist view')
        target, choice_ids = public_choice(kwargs, thermal_first=self.thermal_first)
        unlocked = obs.get('research_unlocked')
        if not isinstance(unlocked, list):
            raise ValueError('research choice needs observed research progress')
        if choice_ids.intersection(unlocked):
            return self.supply.decide(kwargs)
        if self.agent_id != 0:
            return 'observe', {}
        action = agent.get('last_action_outcome') or {}
        if ((agent.get('location') or {}).get('kind') == 'on_route'
                or action.get('result') in ('started', 'pending')):
            return 'observe', {}
        raw, good = {'heat_cell': ('GeothermalOre', 'HeatCell'),
                     'fuel_rod': ('CryoCrystal', 'FuelRod')}[target['trigger']['item']]
        aa = obs['available_actions']
        inv = agent['inventory']
        product = next((s for s in inv if s['item'] == good and s['quantity'] > 0), None)
        raw_slot = next((s for s in inv if s['item'] == raw and s['quantity'] > 0), None)
        base = public_rules(kwargs)['outpost']
        if (product or raw_slot) and agent['zone'] != base:
            return self.supply.move(aa, base)
        if product:
            offer = next((o for o in aa['can_deposit'] if product['slot'] in o['depositable_inventory_slots']), None)
            return ('deposit', {'target': offer['target_id'], 'slot': product['slot']}) if offer else ('observe', {})
        if raw_slot:
            station = next((o for o in aa['can_process'] if raw_slot['slot'] in o['processable_inventory_slots']), None)
            return ('process', {'station': station['station_id'], 'input_slot': raw_slot['slot']}) if station else ('observe', {})
        offered = next((node for node in aa['can_gather'] if node['resource_type'] == raw), None)
        if offered:
            return 'gather', {'resource_node': offered['node_id']}
        zones = [zone['zone_id'] for zone in obs.get('world') or []
                 if any(resource['type'] == raw and resource['accessible']
                        for resource in zone.get('resources') or [])]
        target_zone = min(zones) if zones else None
        return self.supply.move(aa, target_zone) if target_zone is not None and target_zone != agent['zone'] else ('observe', {})

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.turn += 1
        return PolicyResult(output=[function_call_item(f'research-{self.agent_id}-{self.turn}', name, args)])
