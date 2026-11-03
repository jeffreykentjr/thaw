"""A commander reference that acts only on its recorded public tool inputs."""
from __future__ import annotations

import json

from fake_responses_client import (PolicyResult, function_call_item, is_summary_request,
                                   summary_result)
from surface_supply_policy import SurfaceSupplyPolicy


class SurfaceCommanderPolicy:
    """Alternate attention between scientists using the oldest visible view.

    A missing view is acquired with Observe. No environment object or hidden
    state is available. Compaction can remove old tool results, in which case
    the commander must observe again.
    """
    def __init__(self, *, feedback=True, route_mode='direct', prefer_ready=False):
        self.feedback = feedback
        if route_mode not in ('direct', 'static', 'weather'):
            raise ValueError('unknown commander route mode')
        self.route_mode = route_mode
        self.prefer_ready = prefer_ready
        self.turn = 0

    def decide(self, kwargs):
        latest = {}
        for order, item in enumerate(kwargs.get('input') or []):
            if not isinstance(item, dict) or item.get('type') != 'function_call_output':
                continue
            try:
                raw = item.get('output')
                value = json.loads(raw) if isinstance(raw, str) else raw
            except (TypeError, ValueError):
                continue
            if not isinstance(value, dict) or not isinstance(value.get('agent'), dict):
                continue
            aid = value['agent'].get('id')
            if type(aid) is int and aid in (0, 1) and type(value.get('tick')) is int:
                latest[aid] = (value, order)
        missing = next((aid for aid in (0, 1) if aid not in latest), None)
        if missing is not None:
            return 'observe', {'agent_id': missing}
        oldest = min((0, 1), key=lambda seat: (latest[seat][0]['tick'], latest[seat][1], seat))
        current_tick = max(latest[seat][0]['tick'] for seat in (0, 1))
        if self.prefer_ready and current_tick - latest[oldest][0]['tick'] > 128:
            return 'observe', {'agent_id': oldest}
        choices = {}
        for aid in (0, 1) if self.prefer_ready else (oldest,):
            request = {'instructions': kwargs.get('instructions') or '',
                       'input': [item for item in kwargs.get('input') or []
                                 if isinstance(item, dict) and item.get('role') in ('system', 'developer')]
                                + [{'type': 'function_call_output', 'output': json.dumps(latest[aid][0])}]}
            choices[aid] = SurfaceSupplyPolicy(
                aid, feedback=self.feedback, route_mode=self.route_mode).decide(request)
        ready = [aid for aid, (name, _) in choices.items() if name != 'observe']
        aid = min(ready, key=lambda seat: (latest[seat][0]['tick'], latest[seat][1], seat)) if ready else oldest
        name, args = choices[aid]
        return name, {'agent_id': aid, **args}

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        name, args = self.decide(kwargs)
        self.turn += 1
        return PolicyResult(output=[function_call_item(f'commander-{self.turn}', name, args)])
