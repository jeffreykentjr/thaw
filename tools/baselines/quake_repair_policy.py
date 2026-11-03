"""Public-observation references for construction and quake repair."""
from fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result


class QuakeRepairPolicy:
    def __init__(self, agent_id, *, repair):
        self.agent_id = agent_id
        self.repair = repair
        self.calls = 0

    def decide(self, request):
        obs = last_function_call_output(request)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('another scientist\'s observation')
        if self.agent_id != 0:
            return 'observe', {}
        offers = obs['available_actions']
        outcome = agent.get('last_action_outcome') or {}
        if ((agent.get('location') or {}).get('kind') == 'on_route'
                or (outcome.get('result') in ('started', 'pending')
                    and (outcome.get('action_executed') or {}).get('action_type')
                    in ('gather', 'process', 'build', 'repair'))):
            return 'observe', {}
        material = next((slot for slot in agent.get('inventory', []) if slot.get('item') == 'BuildingMaterial'), None)
        goals = obs.get('scenario_structure_progress') or []
        goal = goals[0] if goals else None
        if goal and goal['built']:
            health = obs.get('scenario_structure_health_progress') or []
            if health and health[0].get('health_fraction', 0) >= health[0].get('required_fraction', 1):
                return 'observe', {}
            repairs = offers.get('can_repair') or []
            if self.repair and repairs:
                return 'repair', {'target': repairs[0]['structure_id']}
            return 'observe', {}
        if material:
            if goal is None:
                return 'observe', {}
            if agent.get('zone') != goal['zone_id']:
                return 'move_to', {'target_zone': goal['zone_id']}
            build = offers.get('can_build') or {}
            choice = next((row for row in build.get('buildable') or []
                           if row['structure_type'] == goal['structure'] and row['can_afford']), None)
            if choice and build.get('position'):
                return 'build', {'structure_type': goal['structure'], **build['position']}
            return 'observe', {}
        processors = offers.get('can_process') or []
        if processors and processors[0].get('processable_inventory_slots'):
            return 'process', {'input_slot': processors[0]['processable_inventory_slots'][0],
                               'station': processors[0]['station_id'], 'building_material': True}
        gather = offers.get('can_gather') or []
        return ('gather', {'resource_node': gather[0]['node_id']}) if gather else ('observe', {})

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'quake-repair-{self.calls}', name, args)])
