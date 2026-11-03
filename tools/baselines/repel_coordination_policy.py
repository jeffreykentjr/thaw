"""Observation-based references for a three-scientist repel task."""
from fake_responses_client import PolicyResult, function_call_item, is_summary_request, last_function_call_output, summary_result


class RepelCoordinationPolicy:
    def __init__(self, agent_id, *, coordinated):
        self.agent_id = agent_id
        self.coordinated = coordinated
        self.calls = 0

    def decide(self, request):
        obs = last_function_call_output(request)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('another scientist\'s observation')
        if (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'):
            return 'observe', {}
        offer = obs.get('available_actions', {}).get('can_repel') or {}
        if (self.coordinated or self.agent_id == 0) and offer.get('in_leviathan_zone'):
            return 'repel', {'zone': offer['leviathan_zone']}
        return 'observe', {}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'repel-coordination-{self.calls}', name, args)])
