"""Pure tests for the per-agent discrete-event scheduler (no sim, no model)."""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import agent_scheduler as sched  # noqa: E402
from agent_scheduler import AgentScheduler, Decision, Next  # noqa: E402


class FakeHooks:
    """A shared clock plus scripted decisions.

    scripts[agent_id] is a list of (charge, kind, ticks) entries consumed one
    per turn; kind is a Next kind. When a script runs out the agent retires.
    busy_until[agent_id] is the tick at which that agent's in-flight action
    resolves (for wait_resolve).
    """

    def __init__(self, scripts, *, horizon=10_000, busy_until=None):
        self.tick = 0
        self.scripts = {a: list(s) for a, s in scripts.items()}
        self.horizon = horizon
        self.busy_until = dict(busy_until or {})
        self.decide_calls = []  # (tick, [agent ids])
        self.land_calls = []    # (tick, [(agent_id, kind)])
        self.sent = []          # (tick, agent_id) for every command sent
        self.advances = []      # (from_tick, ticks)

    def now(self):
        return self.tick

    def finished(self):
        return self.tick >= self.horizon

    def advance(self, ticks):
        assert ticks >= 1
        self.advances.append((self.tick, ticks))
        self.tick += ticks
        return ticks

    def decide(self, agent_ids, tick):
        assert tick == self.tick
        self.decide_calls.append((tick, list(agent_ids)))
        out = {}
        for agent_id in agent_ids:
            script = self.scripts[agent_id]
            if not script:
                out[agent_id] = Decision(retire=True)
                continue
            charge, kind, ticks = script.pop(0)
            if kind == sched.HALT:
                out[agent_id] = Decision(halt=True)
            else:
                out[agent_id] = Decision(charge_ticks=charge, payload=(kind, ticks))
        return out

    def land(self, tick, landings):
        assert tick == self.tick
        results = {}
        record = []
        for landing in landings:
            kind, ticks = landing.decision.payload
            record.append((landing.agent_id, kind))
            if kind == sched.COMMAND:
                self.sent.append((tick, landing.agent_id))
                results[landing.agent_id] = Next.command()
            elif kind == sched.WAIT_TICKS:
                results[landing.agent_id] = Next.wait_ticks(ticks)
            elif kind == sched.WAIT_RESOLVE:
                results[landing.agent_id] = Next.wait_resolve(ticks)
            else:
                results[landing.agent_id] = Next(kind, ticks)
        self.land_calls.append((tick, record))
        if any(r.kind == sched.COMMAND for r in results.values()):
            self.tick += 1
        return results

    def in_flight(self, agent_id):
        return self.tick < self.busy_until.get(agent_id, -1)


def _run(scripts, **kwargs):
    hooks = FakeHooks(scripts, **kwargs)
    scheduler = AgentScheduler(sorted(scripts))
    reason = scheduler.run(hooks)
    return hooks, scheduler, reason


C = sched.COMMAND
P = sched.PASS


def test_stopped_clock_rounds_commit_every_agent_against_one_tick():
    # Three agents, two command rounds each, zero charge: a round per tick.
    scripts = {a: [(0, C, 0), (0, C, 0)] for a in (2, 0, 1)}
    hooks, scheduler, reason = _run(scripts)
    assert reason == sched.STOP_ALL_RETIRED
    assert hooks.decide_calls[:2] == [(0, [0, 1, 2]), (1, [0, 1, 2])]
    # Commands of one round are sent in agent-id order on the same tick and
    # the clock advances exactly one tick per round.
    assert hooks.sent == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
    assert hooks.land_calls[0] == (0, [(0, C), (1, C), (2, C)])
    assert hooks.tick == 2
    assert hooks.advances == []


def test_pass_never_takes_two_turns_on_the_same_tick():
    # Agent 0 passes with zero charge; it must not be asked again at tick 0.
    scripts = {0: [(0, P, 0), (0, P, 0), (0, C, 0)]}
    hooks, _, _ = _run(scripts)
    ticks = [t for t, _ in hooks.decide_calls]
    assert ticks[:3] == [0, 1, 2]
    assert hooks.sent == [(2, 0)]


def test_own_latency_charges_only_the_thinking_agent():
    # Agent 0 thinks 5 ticks, agent 1 thinks 2 ticks, both from tick 0.
    scripts = {0: [(5, C, 0)], 1: [(2, C, 0), (2, C, 0)]}
    hooks, scheduler, _ = _run(scripts)
    # Agent 1 lands at 2, is ready at 3, thinks 2 more, lands at 5 together
    # with agent 0; agent-id order on the shared landing tick.
    assert hooks.sent == [(2, 1), (5, 0), (5, 1)]
    assert hooks.decide_calls[:2] == [(0, [0, 1]), (3, [1])]
    decides = [(t, a, d) for (t, e, a, d) in scheduler.events if e == "decide"]
    assert decides[:3] == [(0, 0, 5), (0, 1, 2), (3, 1, 2)]
    # The clock jumped straight between events.
    assert hooks.advances == [(0, 2), (3, 2)]


def test_earliest_ready_first_with_ties_broken_by_agent_id():
    scripts = {3: [(1, C, 0)], 1: [(1, C, 0)], 2: [(0, C, 0)]}
    hooks, _, _ = _run(scripts)
    assert hooks.decide_calls[0] == (0, [1, 2, 3])
    # Agent 2 lands at 0; agents 1 and 3 land together at 1 in id order.
    assert hooks.sent == [(0, 2), (1, 1), (1, 3)]


def test_zero_charge_decision_lands_with_older_landings_in_id_order():
    # Agent 1 decided at 0 with charge 3 (lands at 3). Agent 0 commands at 0,
    # 1, 2 and then decides at 3 with charge 0: both land at 3, agent 0 first.
    scripts = {0: [(0, C, 0), (0, C, 0), (0, C, 0), (0, C, 0)], 1: [(3, C, 0)]}
    hooks, _, _ = _run(scripts)
    assert hooks.land_calls[3] == (3, [(0, C), (1, C)])


def test_wait_ticks_sleeps_from_the_landing_tick():
    scripts = {0: [(0, sched.WAIT_TICKS, 7), (0, C, 0)], 1: [(0, C, 0)]}
    hooks, scheduler, _ = _run(scripts)
    assert (7, 0) in hooks.sent
    assert [t for t, ids in hooks.decide_calls if 0 in ids][:2] == [0, 7]


def test_wait_resolve_wakes_on_the_resolution_tick_or_the_cap():
    # Agent 0's action resolves at tick 12; it waits with a cap of 50.
    # Agent 1 waits on an action that never resolves (cap 5).
    scripts = {0: [(0, sched.WAIT_RESOLVE, 50), (0, C, 0)],
               1: [(0, sched.WAIT_RESOLVE, 5), (0, C, 0)]}
    hooks, scheduler, _ = _run(scripts, busy_until={0: 12, 1: 10_000})
    wakes = [(t, a, d) for (t, e, a, d) in scheduler.events if e == "wake"]
    assert (5, 1, "cap") in wakes
    assert (12, 0, "resolved") in wakes
    assert (5, 1) in hooks.sent and (12, 0) in hooks.sent


def test_wait_resolve_on_an_idle_agent_costs_one_tick():
    scripts = {0: [(0, sched.WAIT_RESOLVE, 50), (0, C, 0)]}
    hooks, scheduler, _ = _run(scripts, busy_until={})
    assert [t for t, _ in hooks.decide_calls][:2] == [0, 1]


def test_wait_resolve_after_a_long_think_can_wake_on_the_landing_tick():
    # Charge 4 on an action that resolved at tick 2: the agent is ready on
    # its landing tick (4 >= decision tick + 1), not a tick later.
    scripts = {0: [(4, sched.WAIT_RESOLVE, 50), (0, C, 0)]}
    hooks, _, _ = _run(scripts, busy_until={0: 2})
    assert [t for t, _ in hooks.decide_calls][:2] == [0, 4]


def test_halt_stops_the_episode_and_retire_removes_one_agent():
    hooks, scheduler, reason = _run({0: [(0, C, 0), (0, sched.HALT, 0)], 1: [(0, C, 0)] * 10})
    assert reason == sched.STOP_HALTED
    hooks, scheduler, reason = _run({0: [(0, C, 0)], 1: [(0, C, 0)] * 3})
    assert reason == sched.STOP_ALL_RETIRED
    assert 0 in scheduler.retired
    assert [a for (_, a) in hooks.sent].count(1) == 3


def test_finished_clock_ends_the_run():
    hooks, _, reason = _run({0: [(3, C, 0)] * 100}, horizon=20)
    assert reason == sched.STOP_FINISHED
    assert hooks.tick >= 20


def test_carry_through_latency_replay_ticks_is_per_agent_and_deterministic():
    # The runner converts measured latency with a per-agent fractional carry;
    # the same latency values give the same schedule.
    import llm_agent

    def charges(values, rate):
        carry = 0.0
        out = []
        for value in values:
            ticks, carry = llm_agent.latency_replay_ticks(value, rate, carry)
            out.append(ticks)
        return out

    # 0.3 s at 2 Hz is 0.6 ticks: the carry makes it 0,1,0,1,1 instead of 0s.
    assert charges([0.3] * 5, 2.0) == [0, 1, 0, 1, 1]
    assert sum(charges([0.3] * 10, 2.0)) == 6
    scripts_a = {a: [(c, C, 0) for c in charges([0.3 + 0.1 * a] * 6, 2.0)] for a in range(3)}
    scripts_b = {a: [(c, C, 0) for c in charges([0.3 + 0.1 * a] * 6, 2.0)] for a in range(3)}
    hooks_a, sched_a, _ = _run(scripts_a)
    hooks_b, sched_b, _ = _run(scripts_b)
    assert hooks_a.sent == hooks_b.sent
    assert sched_a.events == sched_b.events


def test_injected_draws_drive_the_charge():
    import llm_agent

    pool = [600.0, 1200.0, 2400.0]
    sampler = llm_agent.make_injected_sampler(pool, 11, stream=0)
    same = llm_agent.make_injected_sampler(pool, 11, stream=0)
    other = llm_agent.make_injected_sampler(pool, 11, stream=1)
    draws = [sampler() for _ in range(20)]
    assert draws == [same() for _ in range(20)]
    assert draws != [other() for _ in range(20)]
    # The default stream is the historical single-sampler sequence.
    legacy = llm_agent.make_injected_sampler(pool, 11)
    reference = random.Random(11)
    assert [legacy() for _ in range(10)] == [reference.choice(pool) for _ in range(10)]
    carry = 0.0
    charges = []
    for value in draws[:6]:
        ticks, carry = llm_agent.latency_replay_ticks(value / 1000.0, 2.0, carry)
        charges.append(ticks)
    hooks, _, _ = _run({0: [(c, C, 0) for c in charges]})
    landing_ticks = [t for t, _ in hooks.sent]
    expected = []
    t = 0
    for c in charges:
        expected.append(t + c)
        t = t + c + 1
    assert landing_ticks == expected


def test_decide_must_answer_for_every_ready_agent():
    class Bad(FakeHooks):
        def decide(self, agent_ids, tick):
            return {}

    with pytest.raises(RuntimeError):
        AgentScheduler([0]).run(Bad({0: [(0, C, 0)]}))


def test_land_must_advance_exactly_when_a_command_was_sent():
    class NoAdvance(FakeHooks):
        def land(self, tick, landings):
            return {l.agent_id: Next.command() for l in landings}

    with pytest.raises(RuntimeError):
        AgentScheduler([0]).run(NoAdvance({0: [(0, C, 0)]}))


def test_randomized_schedules_respect_the_invariants():
    rng = random.Random(7)
    for _ in range(50):
        n = rng.randint(1, 4)
        scripts = {}
        for a in range(n):
            entries = []
            for _ in range(rng.randint(1, 12)):
                kind = rng.choice([C, C, C, P, sched.WAIT_TICKS, sched.WAIT_RESOLVE])
                entries.append((rng.randint(0, 6), kind, rng.randint(1, 9)))
            scripts[a] = entries
        busy = {a: rng.randint(0, 40) for a in range(n)}
        hooks, scheduler, reason = _run(scripts, busy_until=busy)
        assert reason == sched.STOP_ALL_RETIRED
        # No agent decides twice on one tick; decisions only move forward.
        seen = {}
        for tick, ids in hooks.decide_calls:
            for a in ids:
                assert seen.get(a, -1) < tick
                seen[a] = tick
        # Landings on one tick are in agent-id order.
        for tick, record in hooks.land_calls:
            ids = [a for a, _ in record]
            assert ids == sorted(ids)
        # Every landing is at decision tick + charge.
        decides = {}
        for (t, e, a, d) in scheduler.events:
            if e == "decide":
                decides.setdefault(a, []).append(t + d)
            if e == "landed":
                assert decides[a].pop(0) == t


# -- wake on message (docs/reboot/p1_design.md section 4.5) --


class MessageHooks(FakeHooks):
    """FakeHooks plus a message channel: a command by a sender in `sends`
    delivers a message to each named recipient on the tick after its
    landing (the tick the landing advances to). An agent reads its unread
    messages when it decides."""

    def __init__(self, scripts, *, sends=None, **kwargs):
        super().__init__(scripts, **kwargs)
        self.sends = {a: list(r) for a, r in (sends or {}).items()}
        self.unread = {}
        self.wakes = []  # (agent, tick, ticks_cut, call)

    def decide(self, agent_ids, tick):
        for agent_id in agent_ids:
            self.unread.pop(agent_id, None)
        return super().decide(agent_ids, tick)

    def land(self, tick, landings):
        results = super().land(tick, landings)
        for landing in landings:
            if results[landing.agent_id].kind != C:
                continue
            for recipient in self.sends.get(landing.agent_id, []):
                self.unread[recipient] = self.unread.get(recipient, 0) + 1
        return results

    def has_unread(self, agent_id):
        return bool(self.unread.get(agent_id))

    def on_message_wake(self, agent_id, tick, ticks_cut, call):
        self.wakes.append((agent_id, tick, ticks_cut, call))


def _run_messages(scripts, *, wake=True, sends=None, **kwargs):
    hooks = MessageHooks(scripts, sends=sends, **kwargs)
    scheduler = AgentScheduler(sorted(scripts), wake_on_message=wake)
    reason = scheduler.run(hooks)
    return hooks, scheduler, reason


def _decide_ticks(hooks, agent_id):
    return [t for t, ids in hooks.decide_calls if agent_id in ids]


def test_a_message_wakes_a_sleeping_agent_on_the_delivery_tick():
    # Agent 1 sleeps 50 ticks from tick 0. Agent 0 commands (and sends to 1)
    # at tick 0 and at tick 1; the first message arrives at tick 1.
    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_TICKS, 50), (0, C, 0)]}
    hooks, scheduler, _ = _run_messages(scripts, sends={0: [1]})
    assert _decide_ticks(hooks, 1)[:2] == [0, 1]
    assert hooks.wakes == [(1, 1, 49, sched.WAIT_CALL_TICKS)]
    assert (1, "wake", 1, "message") in scheduler.events


def test_without_wake_on_message_the_sleeper_sleeps_through():
    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_TICKS, 50), (0, C, 0)]}
    hooks, scheduler, _ = _run_messages(scripts, wake=False, sends={0: [1]})
    assert _decide_ticks(hooks, 1)[:2] == [0, 50]
    assert hooks.wakes == []
    assert not [e for e in scheduler.events if e[1] == "wake" and e[3] == "message"]


def test_a_message_wakes_a_wait_resolve_waiter_and_reports_the_cap_cut():
    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_RESOLVE, 40), (0, C, 0)]}
    hooks, _, _ = _run_messages(scripts, sends={0: [1]}, busy_until={1: 10_000})
    assert _decide_ticks(hooks, 1)[:2] == [0, 1]
    assert hooks.wakes == [(1, 1, 39, sched.WAIT_CALL_RESOLVE)]


def test_a_resolution_on_the_delivery_tick_wins_over_the_message():
    # Agent 0 sends at tick 4 (delivered at 5); agent 1's action resolves
    # at tick 5 as well.
    scripts = {0: [(0, sched.WAIT_TICKS, 4), (0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_RESOLVE, 40), (0, C, 0)]}
    hooks, scheduler, _ = _run_messages(scripts, sends={0: [1]}, busy_until={1: 5})
    assert _decide_ticks(hooks, 1)[:2] == [0, 5]
    assert hooks.wakes == []
    assert (5, "wake", 1, "resolved") in scheduler.events


def test_a_thinking_agent_is_not_woken():
    # Agent 1 thinks 30 ticks (a pending decision); a message arriving at
    # tick 1 does not move its landing.
    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(30, C, 0), (0, C, 0)]}
    hooks, _, _ = _run_messages(scripts, sends={0: [1]})
    assert (30, 1) in hooks.sent
    assert hooks.wakes == []


def test_hooks_without_has_unread_leave_the_schedule_unchanged():
    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_TICKS, 50), (0, C, 0)]}
    plain = FakeHooks(scripts)
    AgentScheduler([0, 1], wake_on_message=True).run(plain)
    reference = FakeHooks(scripts)
    AgentScheduler([0, 1]).run(reference)
    assert plain.decide_calls == reference.decide_calls
    assert plain.sent == reference.sent


def test_message_wakes_are_deterministic_and_keep_the_invariants():
    rng = random.Random(11)
    for _ in range(40):
        n = rng.randint(2, 4)
        scripts = {}
        for a in range(n):
            entries = []
            for _ in range(rng.randint(2, 10)):
                kind = rng.choice([C, C, P, sched.WAIT_TICKS, sched.WAIT_RESOLVE])
                entries.append((rng.randint(0, 5), kind, rng.randint(1, 30)))
            scripts[a] = entries
        sends = {a: [b for b in range(n) if b != a and rng.random() < 0.5] for a in range(n)}
        busy = {a: rng.randint(0, 40) for a in range(n)}
        first = _run_messages(scripts, sends=sends, busy_until=busy)
        second = _run_messages(scripts, sends=sends, busy_until=busy)
        assert first[0].decide_calls == second[0].decide_calls
        assert first[0].wakes == second[0].wakes
        hooks, scheduler, reason = first
        assert reason == sched.STOP_ALL_RETIRED
        seen = {}
        for tick, ids in hooks.decide_calls:
            for a in ids:
                assert seen.get(a, -1) < tick
                seen[a] = tick
        for agent_id, tick, cut, call in hooks.wakes:
            assert cut >= 0 and call in (sched.WAIT_CALL_TICKS, sched.WAIT_CALL_RESOLVE)


# -- wake on threat (docs/reboot/p3_design.md section 8) --


class ThreatHooks(FakeHooks):
    """FakeHooks plus threats: threats[agent_id] is a list of ticks on which
    a new threat to that agent appears (any tick, not only after a
    landing). has_threat is true on the first check at or after such a tick
    and consumes it, as an edge detector does."""

    def __init__(self, scripts, *, threats=None, **kwargs):
        super().__init__(scripts, **kwargs)
        self.threats = {a: sorted(t) for a, t in (threats or {}).items()}
        self.wakes = []
        self.checks = []

    def has_threat(self, agent_id):
        self.checks.append((self.tick, agent_id))
        pending = self.threats.get(agent_id) or []
        if pending and pending[0] <= self.tick:
            pending.pop(0)
            return True
        return False

    def on_threat_wake(self, agent_id, tick, ticks_cut, call):
        self.wakes.append((agent_id, tick, ticks_cut, call))


def _run_threats(scripts, *, wake=True, threats=None, **kwargs):
    hooks = ThreatHooks(scripts, threats=threats, **kwargs)
    scheduler = AgentScheduler(sorted(scripts), wake_on_threat=wake)
    reason = scheduler.run(hooks)
    return hooks, scheduler, reason


def test_a_threat_wakes_a_sleeper_on_the_tick_it_appears():
    # Agent 0 sleeps 500 ticks from tick 0; a threat appears at tick 37,
    # between any two landings, and the clock steps to it.
    scripts = {0: [(0, sched.WAIT_TICKS, 500), (0, C, 0)]}
    hooks, scheduler, _ = _run_threats(scripts, threats={0: [37]})
    assert _decide_ticks(hooks, 0)[:2] == [0, 37]
    assert hooks.wakes == [(0, 37, 463, sched.WAIT_CALL_TICKS)]
    assert (37, "wake", 0, "threat") in scheduler.events


def test_a_threat_wakes_a_wait_resolve_waiter():
    scripts = {0: [(0, sched.WAIT_RESOLVE, 400), (0, C, 0)]}
    hooks, _, _ = _run_threats(scripts, threats={0: [20]}, busy_until={0: 10_000})
    assert _decide_ticks(hooks, 0)[:2] == [0, 20]
    assert hooks.wakes == [(0, 20, 380, sched.WAIT_CALL_RESOLVE)]


def test_without_wake_on_threat_the_schedule_is_unchanged():
    scripts = {0: [(0, sched.WAIT_TICKS, 500), (0, C, 0)],
               1: [(0, C, 0), (0, sched.WAIT_TICKS, 90), (0, C, 0)]}
    off, _, _ = _run_threats(scripts, wake=False, threats={0: [37]})
    reference = FakeHooks(scripts)
    AgentScheduler([0, 1]).run(reference)
    assert off.decide_calls == reference.decide_calls
    assert off.advances == reference.advances
    assert off.wakes == [] and off.checks == []


def test_a_thinking_agent_is_not_woken_by_a_threat():
    scripts = {0: [(30, C, 0), (0, C, 0)]}
    hooks, _, _ = _run_threats(scripts, threats={0: [5]})
    assert (30, 0) in hooks.sent
    assert hooks.wakes == []


def test_a_message_wake_comes_before_a_threat_wake():
    class Both(ThreatHooks, MessageHooks):
        pass

    scripts = {0: [(0, C, 0), (0, sched.WAIT_TICKS, 500)],
               1: [(0, sched.WAIT_TICKS, 50), (0, C, 0)]}
    hooks = Both(scripts, threats={1: [1]}, sends={0: [1]})
    scheduler = AgentScheduler([0, 1], wake_on_message=True, wake_on_threat=True)
    scheduler.run(hooks)
    assert (1, "wake", 1, "message") in scheduler.events
    assert not [e for e in scheduler.events if e[3] == "threat"]


def test_threat_wakes_are_deterministic_and_keep_the_invariants():
    rng = random.Random(23)
    for _ in range(40):
        n = rng.randint(2, 4)
        scripts = {}
        for a in range(n):
            entries = []
            for _ in range(rng.randint(2, 10)):
                kind = rng.choice([C, C, P, sched.WAIT_TICKS, sched.WAIT_RESOLVE])
                entries.append((rng.randint(0, 5), kind, rng.randint(1, 60)))
            scripts[a] = entries
        threats = {a: sorted(rng.sample(range(1, 200), 3)) for a in range(n)}
        busy = {a: rng.randint(0, 40) for a in range(n)}
        first = _run_threats(scripts, threats=threats, busy_until=busy)
        second = _run_threats(scripts, threats=threats, busy_until=busy)
        assert first[0].decide_calls == second[0].decide_calls
        assert first[0].wakes == second[0].wakes
        hooks, _, reason = first
        assert reason == sched.STOP_ALL_RETIRED
        seen = {}
        for tick, ids in hooks.decide_calls:
            for a in ids:
                assert seen.get(a, -1) < tick
                seen[a] = tick
