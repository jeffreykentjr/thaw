"""Development reference for communicating a site found under fog."""
from fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result


class FogSightingPolicy:
    def __init__(self, agent_id, *, communicate, explore=False):
        self.agent_id = agent_id
        self.communicate = communicate
        self.explore = explore
        self.visited_first = False
        self.sent = False
        self.delivered = False
        self.calls = 0

    def decide(self, request):
        obs = last_function_call_output(request)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('another scientist\'s observation')
        actions = obs['available_actions']
        outcome = agent.get('last_action_outcome') or {}
        if (outcome.get('result') == 'success'
                and (outcome.get('action_executed') or {}).get('action_type') == 'deposit'):
            self.delivered = True
        zone = agent.get('zone')
        location = agent.get('location') or {}
        if location.get('kind') != 'in_zone' or outcome.get('result') in ('started', 'pending'):
            return 'observe', {}
        if self.agent_id == 0:
            if zone == 1:
                self.visited_first = True
            seen = [node for node in obs.get('known_nodes', []) if node.get('type') == 'GeothermalOre'
                    and node.get('zone') in (1, 2) and node.get('source') == 'seen']
            if seen:
                if self.communicate and not self.sent and 1 in (actions.get('can_send_message') or {}).get('agents_in_comm_range', []):
                    self.sent = True
                    return 'send_message', {'to': '1', 'kind': 'sighting', 'zone': seen[0]['zone'],
                                            'resource_type': 'GeothermalOre', 'quantity': seen[0]['quantity']}
                return 'observe', {}
            target = 2 if self.visited_first else 1
            if zone == target:
                return 'observe', {}
            if actions.get('can_move'):
                return 'move_to', {'target_zone': target if zone == 0 else 0}
            return 'observe', {}
        if self.delivered:
            return 'observe', {}
        for item in actions.get('can_deposit', []):
            if item.get('depositable_inventory_slots'):
                return 'deposit', {'target': item['target_id'], 'slot': item['depositable_inventory_slots'][0]}
        for item in actions.get('can_process', []):
            if item.get('processable_inventory_slots'):
                return 'process', {'station': item['station_id'], 'input_slot': item['processable_inventory_slots'][0]}
        carried = any(item.get('item') == 'GeothermalOre' for item in agent.get('inventory', []))
        if carried and zone != 0 and actions.get('can_move'):
            return 'move_to', {'target_zone': 0}
        for node in actions.get('can_gather', []):
            if node.get('resource_type') == 'GeothermalOre':
                return 'gather', {'resource_node': node['node_id']}
        told = [node for node in obs.get('known_nodes', []) if node.get('type') == 'GeothermalOre'
                and str(node.get('source', '')).startswith('told by 0') and node.get('zone') in (1, 2)]
        if self.explore:
            if zone == 1:
                self.visited_first = True
            seen = [node for node in obs.get('known_nodes', []) if node.get('type') == 'GeothermalOre'
                    and node.get('zone') in (1, 2) and node.get('source') == 'seen']
            target = seen[0]['zone'] if seen else (2 if self.visited_first else 1)
        else:
            target = told[0]['zone'] if self.communicate and told else (1 if obs['tick'] >= 500 else None)
        if target is not None and target != zone and actions.get('can_move'):
            return 'move_to', {'target_zone': target if zone == 0 else 0}
        return 'observe', {}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'fog-sighting-{self.calls}', name, args)])
