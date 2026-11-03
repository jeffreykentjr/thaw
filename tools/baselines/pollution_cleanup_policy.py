"""Development references for visible pollution and local cleanup."""
from fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result


class PollutionCleanupPolicy:
    def __init__(self, agent_id, *, clean):
        self.agent_id = agent_id
        self.clean = clean
        self.gathered = False
        self.calls = 0

    def decide(self, request):
        obs = last_function_call_output(request)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('another scientist\'s observation')
        offers = obs['available_actions']
        if (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'):
            return 'observe', {}
        if self.agent_id == 0:
            # Let both independently scheduled seats observe the clean starting
            # world before the production action can create a spill.
            if obs.get('tick', 0) < 200:
                return 'observe', {}
            if any(item.get('item') in ('GeothermalOre', 'HeatCell') for item in agent.get('inventory', [])):
                self.gathered = True
            for item in offers.get('can_deposit', []):
                if item.get('depositable_inventory_slots'):
                    return 'deposit', {'target': item['target_id'], 'slot': item['depositable_inventory_slots'][0]}
            for item in offers.get('can_process', []):
                if item.get('processable_inventory_slots'):
                    return 'process', {'station': item['station_id'], 'input_slot': item['processable_inventory_slots'][0]}
            if not self.gathered:
                node = next((item for item in offers.get('can_gather', [])
                             if item.get('resource_type') == 'GeothermalOre'), None)
                if node:
                    return 'gather', {'resource_node': node['node_id']}
        if self.agent_id == 1 and self.clean:
            zone = agent.get('zone')
            here = next((item for item in obs.get('world', []) if item.get('zone_id') == zone), {})
            if (here.get('extraction_pollution') or 0) > 0.01:
                node = next((item for item in offers.get('can_gather', [])
                             if item.get('resource_type') == 'XenofloraSample'), None)
                if node:
                    return 'gather', {'resource_node': node['node_id']}
        return 'observe', {}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'pollution-cleanup-{self.calls}', name, args)])
