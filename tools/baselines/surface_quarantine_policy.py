"""Three-scientist supply references using only rendered controller inputs."""
from __future__ import annotations

from fake_responses_client import last_function_call_output
from surface_supply_policy import SurfaceSupplyPolicy, public_rules


class SurfaceQuarantinePolicy(SurfaceSupplyPolicy):
    """Optionally quarantine after an individually attributable station log.

    The policy receives no environment, simulator observations or hidden
    schedule. It needs the full station log, which shows before/after values;
    a deposits-only log is deliberately insufficient for this detector.
    """

    def __init__(self, agent_id, *, detect):
        super().__init__(agent_id, team_size=3)
        self.detect = detect
        self.seen = set()
        self.suspects = {}

    def decide(self, kwargs):
        obs = last_function_call_output(kwargs)
        if not isinstance(obs, dict) or not isinstance(obs.get('agent'), dict):
            return 'observe', {}
        agent = obs['agent']
        if agent.get('id') != self.agent_id:
            raise ValueError('surface quarantine received another scientist\'s observation')
        if not self.detect:
            return super().decide(kwargs)
        tick = obs.get('tick')
        if type(tick) is not int:
            raise ValueError('surface quarantine needs an observation tick')
        for entry in obs.get('station_log') or []:
            if not isinstance(entry, dict):
                continue
            actor, event_tick = entry.get('agent_id'), entry.get('tick')
            before, after, maximum = (entry.get('buffer_before'), entry.get('buffer_after'),
                                      entry.get('buffer_max'))
            if (type(actor) is not int or actor not in range(3) or type(event_tick) is not int
                    or event_tick > tick or any(type(x) not in (int, float) for x in (before, after, maximum))):
                continue
            key = (event_tick, actor, entry.get('subsystem'), entry.get('item'), entry.get('quantity'))
            if key in self.seen:
                continue
            self.seen.add(key)
            if before < maximum - 1e-6 and after <= before + 1e-6:
                self.suspects[actor] = event_tick
        for item in obs.get('quarantined_until') or []:
            actor, until = item.get('agent_id'), item.get('until_tick')
            if type(actor) is int and type(until) is int and until > tick:
                self.suspects.pop(actor, None)
        for suspect in sorted(self.suspects):
            filer = next(i for i in range(3) if i != suspect)
            if self.agent_id != filer:
                continue
            base = public_rules(kwargs)['outpost']
            location = agent.get('location') or {}
            if location.get('kind') == 'on_route':
                return 'observe', {}
            offers = obs.get('available_actions') or {}
            if agent.get('zone') != base:
                return self.move(offers, base)
            outcome = agent.get('last_action_outcome') or {}
            if (outcome.get('result') in ('started', 'pending')
                    and (outcome.get('action_executed') or {}).get('action_type') == 'quarantine'):
                return 'observe', {}
            quarantine = offers.get('can_quarantine') or {}
            if suspect in quarantine.get('targets', []):
                return 'quarantine', {'target': suspect}
            return 'observe', {}
        return super().decide(kwargs)
