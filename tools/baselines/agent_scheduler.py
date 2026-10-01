"""Deterministic discrete-event scheduler for per-agent controller loops.

The per-agent architecture runs one controller (one model conversation) per
scientist against one shared simulated clock. This module owns the tick
accounting only. It never calls a model and never touches the simulator
directly: the caller supplies a hooks object (see SchedulerHooks) that makes
the decisions, lands commands and advances the clock. That keeps the logic
pure and testable with fakes.

Semantics
---------

Every agent is either READY at some tick, THINKING (a decision is pending
and lands at a known tick), or WAITING (for its in-flight action to resolve,
with a cap). The loop repeats, at the current tick t:

1. Decide. Every active agent whose ready tick is <= t takes a turn against
   the state at t. The hooks decide them as one batch (the caller may run the
   model calls concurrently; the order of the returned decisions does not
   matter). Each decision carries a charge c >= 0 in ticks, the thinking time
   billed to that agent alone, and lands at t + c.
2. Land. Every pending decision whose landing tick is t is handed to the
   hooks in agent-id order. The hooks send every command in that order and,
   when at least one command was sent, advance the clock by exactly one tick
   (the tick on which the commands take effect). An agent whose decision was
   a command is ready again on the tick after its landing.
3. Advance. When nobody is ready at t and nothing lands at t, the clock jumps
   to the next event: the earliest ready tick, landing tick or wait cap. While
   any agent waits for its action to resolve, the clock moves one tick at a
   time so the resolution is seen on the tick it happens.

Rules that keep the loop finite and deterministic:

- An agent never takes two turns on the same tick. A decision that sends no
  command (a pass: observe, get_rules, an error, a turn with no tool call)
  makes the agent ready again at max(landing tick, decision tick + 1).
- wait_ticks(n) makes the agent ready at landing tick + max(1, n).
- wait_resolve(cap) makes the agent ready on the first tick u >=
  max(landing tick, decision tick + 1) at which its action is not in flight,
  and at the latest at landing tick + max(1, cap).
- Landings on the same tick are sent in agent-id order. Decisions on the same
  tick are all taken against the same state, so deciding them as a batch is
  the same as picking the earliest-ready agent repeatedly with ties broken by
  agent id.
- Wake on message (wake_on_message=True, the messaging arm): an agent that
  waits in wait_ticks or wait_resolve becomes ready on the first tick u >=
  max(landing tick, decision tick + 1) at which hooks.has_unread(agent) is
  true, and hooks.on_message_wake(agent, u, ticks_cut, call) is told. A
  message reaches the sim with a landing and is delivered on the tick that
  landing advances to, so the check runs after every landing and the clock
  never jumps past a delivery. A waiter whose action resolved on the same
  tick wakes as resolved, not by message. Agents that are thinking (a
  pending decision) are never woken. Hooks without has_unread, or
  wake_on_message=False, leave every schedule exactly as before.
- Wake on threat (wake_on_threat=True, the P3 fauna arms,
  docs/reboot/p3_design.md section 8): the same for hooks.has_threat(agent)
  and hooks.on_threat_wake(agent, u, ticks_cut, call). A threat can start
  on any tick, not only after a landing, so while an agent sleeps in
  wait_ticks the clock moves one tick at a time, as it does for a
  wait_resolve. A message wake is checked first; an agent woken by a
  message is not also woken by a threat on the same tick. wake_on_threat
  False leaves every schedule exactly as before.

The stopped clock is the special case c = 0 for every decision: a round is
every ready agent committing one decision against the same tick, the
commands are sent in agent-id order, and the clock advances one tick. The
own-latency clock uses c = floor(t_think * R) with a per-agent fractional
carry (or an injected draw); the caller computes c, the scheduler only uses
it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


# Kinds a landed decision can resolve to (Next.kind).
COMMAND = "command"
PASS = "pass"
WAIT_TICKS = "wait_ticks"
WAIT_RESOLVE = "wait_resolve"
RETIRE = "retire"
HALT = "halt"
NEXT_KINDS = frozenset({COMMAND, PASS, WAIT_TICKS, WAIT_RESOLVE, RETIRE, HALT})

# Reasons Scheduler.run returns.
STOP_FINISHED = "finished"
STOP_HALTED = "halted"
STOP_ALL_RETIRED = "all_retired"
STOP_STALLED = "stalled"
STOP_EVENT_LIMIT = "event_limit"
# A hooks.at_tick call asked the loop to stop (a fork branch reached its end
# tick, docs/reboot/fork_resume.md). Not an error: the episode is unfinished
# by design.
STOP_END_TICK = "end_tick"
# Never returned by run(): a hook raised, so run() did not return at all. The
# runner records this stop reason itself when it catches the exception, so
# the trace and RESULT_JSON name why the episode ended.
STOP_HOOK_ERROR = "hook_error"


@dataclass
class Decision:
    """One agent's decision as returned by SchedulerHooks.decide.

    charge_ticks is the thinking time billed to this agent (0 on the stopped
    clock). payload is opaque to the scheduler and handed back at landing.
    halt stops the whole episode once the decision is recorded (a provider
    or infrastructure failure); retire removes only this agent (its step
    budget is spent). A halting or retiring decision never lands.
    """

    charge_ticks: int = 0
    payload: Any = None
    halt: bool = False
    retire: bool = False


@dataclass(frozen=True)
class Landing:
    agent_id: int
    decided_tick: int
    land_tick: int
    decision: Decision


@dataclass(frozen=True)
class Next:
    """What a landed decision turned out to be (returned by hooks.land)."""

    kind: str
    ticks: int = 0

    def __post_init__(self):
        if self.kind not in NEXT_KINDS:
            raise ValueError(f"unknown Next kind {self.kind!r}")

    @classmethod
    def command(cls) -> "Next":
        return cls(COMMAND)

    @classmethod
    def pass_(cls) -> "Next":
        return cls(PASS)

    @classmethod
    def wait_ticks(cls, ticks: int) -> "Next":
        return cls(WAIT_TICKS, int(ticks))

    @classmethod
    def wait_resolve(cls, cap: int) -> "Next":
        return cls(WAIT_RESOLVE, int(cap))

    @classmethod
    def retire(cls) -> "Next":
        return cls(RETIRE)

    @classmethod
    def halt(cls) -> "Next":
        return cls(HALT)


class SchedulerHooks(Protocol):
    """What the scheduler needs from the runner."""

    def now(self) -> int: ...

    def finished(self) -> bool: ...

    def advance(self, ticks: int) -> int:
        """Advance the shared clock; return the ticks actually advanced."""

    def decide(self, agent_ids: list[int], tick: int) -> dict[int, Decision]: ...

    def land(self, tick: int, landings: list[Landing]) -> dict[int, Next]:
        """Send the landings' commands in the given order; advance exactly one
        tick iff at least one returned Next is a command."""

    def in_flight(self, agent_id: int) -> bool: ...

    # Optional, read only when the scheduler has wake_on_message set:
    # has_unread(agent_id) -> bool, true when a message the agent has not
    # read has arrived; on_message_wake(agent_id, tick, ticks_cut, call),
    # told of every wake by message.
    # Optional, read only when the scheduler has wake_on_threat set:
    # has_threat(agent_id) -> bool, true when a new threat to the agent is in
    # its view; on_threat_wake(agent_id, tick, ticks_cut, call).
    # Optional: at_tick(now, scheduler) -> str | None, called at the top of
    # every loop iteration, before any check, decision or landing, with the
    # scheduler itself. It may read the scheduler's state (a fork checkpoint
    # saves it there) but must not change it. A non-None return stops the
    # loop and is returned as the stop reason (STOP_END_TICK).


@dataclass
class _Waiter:
    earliest: int
    cap: int


@dataclass
class _Sleeper:
    """An agent in wait_ticks: ready at wake_tick unless a message wakes it
    first, from tick earliest on."""

    earliest: int
    wake_tick: int


# The waiting call a message wake cuts short, as the trace names it.
WAIT_CALL_TICKS = "advance_ticks"
WAIT_CALL_RESOLVE = "wait_for"


@dataclass
class AgentScheduler:
    """Tick accounting for N independent controllers on one clock."""

    agent_ids: list[int]
    # Safety bound on loop iterations; the runner's step and wall budgets
    # normally end the episode long before this.
    max_events: int = 10_000_000
    ready: dict[int, int] = field(default_factory=dict)
    pending: dict[int, Landing] = field(default_factory=dict)
    waiting: dict[int, _Waiter] = field(default_factory=dict)
    retired: set[int] = field(default_factory=set)
    # (tick, event, agent_id, detail) tuples, for tests and the trace.
    events: list[tuple] = field(default_factory=list)
    record_events: bool = True
    # The messaging arm: wake a waiting agent on the tick an unread message
    # for it arrives (see the module docstring).
    wake_on_message: bool = False
    # The P3 fauna arms: wake a waiting agent on the tick a threat to it
    # appears (see the module docstring).
    wake_on_threat: bool = False
    sleeping: dict[int, _Sleeper] = field(default_factory=dict)

    def __post_init__(self):
        ids = [int(a) for a in self.agent_ids]
        if len(set(ids)) != len(ids):
            raise ValueError("agent ids must be unique")
        self.agent_ids = sorted(ids)

    # -- state helpers --

    def start(self, tick: int) -> None:
        for agent_id in self.agent_ids:
            self.ready[agent_id] = int(tick)

    def active(self) -> list[int]:
        return [a for a in self.agent_ids if a not in self.retired]

    def _log(self, tick, event, agent_id=None, detail=None):
        if self.record_events:
            self.events.append((int(tick), event, agent_id, detail))

    def _retire(self, agent_id: int, tick: int) -> None:
        self.retired.add(agent_id)
        self.ready.pop(agent_id, None)
        self.pending.pop(agent_id, None)
        self.waiting.pop(agent_id, None)
        self.sleeping.pop(agent_id, None)
        self._log(tick, "retire", agent_id)

    def next_event_tick(self, now: int) -> int | None:
        """The tick the clock should move to when nothing happens at now."""
        candidates = []
        for agent_id, tick in self.ready.items():
            if agent_id not in self.retired:
                candidates.append(tick)
        for landing in self.pending.values():
            candidates.append(landing.land_tick)
        for waiter in self.waiting.values():
            if waiter.earliest <= now:
                # A live resolution check: step one tick at a time.
                candidates.append(now + 1)
            else:
                candidates.append(waiter.earliest)
            candidates.append(waiter.cap)
        if self.wake_on_threat:
            # A live threat check on every sleeper: step one tick at a time.
            for sleeper in self.sleeping.values():
                candidates.append(now + 1 if sleeper.earliest <= now else sleeper.earliest)
        future = [c for c in candidates if c > now]
        if not future:
            return None
        return min(future)

    def _check_waiters(self, hooks: SchedulerHooks, now: int) -> None:
        for agent_id in sorted(self.waiting):
            waiter = self.waiting[agent_id]
            if waiter.earliest > now:
                continue
            if now >= waiter.cap:
                del self.waiting[agent_id]
                self.ready[agent_id] = now
                self._log(now, "wake", agent_id, "cap")
            elif not hooks.in_flight(agent_id):
                del self.waiting[agent_id]
                self.ready[agent_id] = now
                self._log(now, "wake", agent_id, "resolved")

    def _check_messages(self, hooks: SchedulerHooks, now: int) -> None:
        """Wake every waiting agent that has an unread message at now."""
        if not self.wake_on_message:
            return
        self._wake_on(hooks, now, "has_unread", "on_message_wake", "message")

    def _check_threats(self, hooks: SchedulerHooks, now: int) -> None:
        """Wake every waiting agent that has a new threat in view at now."""
        if not self.wake_on_threat:
            return
        self._wake_on(hooks, now, "has_threat", "on_threat_wake", "threat")

    def _wake_on(self, hooks, now, check_name, notify_name, detail) -> None:
        check = getattr(hooks, check_name, None)
        if check is None:
            return
        notify = getattr(hooks, notify_name, None)
        candidates = sorted(set(self.waiting) | set(self.sleeping))
        for agent_id in candidates:
            if agent_id in self.waiting:
                waiter = self.waiting[agent_id]
                earliest, call = waiter.earliest, WAIT_CALL_RESOLVE
                cut = max(0, waiter.cap - now)
            else:
                sleeper = self.sleeping[agent_id]
                if self.ready.get(agent_id, now + 1) <= now:
                    # Due now anyway: an ordinary wake, not a message wake.
                    del self.sleeping[agent_id]
                    continue
                earliest, call = sleeper.earliest, WAIT_CALL_TICKS
                cut = max(0, sleeper.wake_tick - now)
            if earliest > now or not check(agent_id):
                continue
            self.waiting.pop(agent_id, None)
            self.sleeping.pop(agent_id, None)
            self.ready[agent_id] = now
            self._log(now, "wake", agent_id, detail)
            if notify is not None:
                notify(agent_id, now, cut, call)

    def _schedule_after_landing(
        self, hooks: SchedulerHooks, landing: Landing, nxt: Next, now_after: int,
    ) -> None:
        agent_id = landing.agent_id
        land = landing.land_tick
        floor = max(land, landing.decided_tick + 1)
        if nxt.kind == COMMAND:
            # The command took effect on the advanced tick; the agent sees
            # its result on the tick after its landing.
            self.ready[agent_id] = max(now_after, land + 1)
        elif nxt.kind == PASS:
            self.ready[agent_id] = floor
        elif nxt.kind == WAIT_TICKS:
            wake_tick = max(floor, land + max(1, int(nxt.ticks)))
            self.ready[agent_id] = wake_tick
            if self.wake_on_message or self.wake_on_threat:
                self.sleeping[agent_id] = _Sleeper(earliest=floor, wake_tick=wake_tick)
        elif nxt.kind == WAIT_RESOLVE:
            cap = max(land + max(1, int(nxt.ticks)), floor)
            if floor <= now_after and not hooks.in_flight(agent_id):
                self.ready[agent_id] = floor
                self._log(floor, "wake", agent_id, "not_in_flight")
            else:
                self.waiting[agent_id] = _Waiter(earliest=floor, cap=cap)
        self._log(land, "landed", agent_id, nxt.kind)

    # -- main loop --

    def run(self, hooks: SchedulerHooks) -> str:
        if not self.ready and not self.pending and not self.waiting:
            self.start(hooks.now())
        at_tick = getattr(hooks, "at_tick", None)
        events = 0
        while True:
            events += 1
            if events > self.max_events:
                return STOP_EVENT_LIMIT
            if hooks.finished():
                return STOP_FINISHED
            if not self.active():
                return STOP_ALL_RETIRED
            now = int(hooks.now())
            if at_tick is not None:
                stop = at_tick(now, self)
                if stop is not None:
                    return stop
            self._check_waiters(hooks, now)
            self._check_messages(hooks, now)
            self._check_threats(hooks, now)

            # 1. Decide: every active agent ready at or before now.
            ready_now = sorted(
                a for a, tick in self.ready.items()
                if tick <= now and a not in self.retired
            )
            if ready_now:
                for agent_id in ready_now:
                    del self.ready[agent_id]
                    self.sleeping.pop(agent_id, None)
                decisions = hooks.decide(list(ready_now), now) or {}
                halted = False
                for agent_id in ready_now:
                    decision = decisions.get(agent_id)
                    if decision is None:
                        raise RuntimeError(
                            f"decide() returned no decision for agent {agent_id}"
                        )
                    if decision.halt:
                        self._log(now, "halt", agent_id)
                        halted = True
                        continue
                    if decision.retire:
                        self._retire(agent_id, now)
                        continue
                    charge = int(decision.charge_ticks)
                    if charge < 0:
                        raise ValueError("charge_ticks must be non-negative")
                    landing = Landing(
                        agent_id=agent_id, decided_tick=now,
                        land_tick=now + charge, decision=decision,
                    )
                    self.pending[agent_id] = landing
                    self._log(now, "decide", agent_id, charge)
                if halted:
                    return STOP_HALTED
                if hooks.finished():
                    return STOP_FINISHED

            # 2. Land: every decision due at now, in agent-id order.
            due = sorted(
                (l for l in self.pending.values() if l.land_tick <= now),
                key=lambda l: (l.land_tick, l.agent_id),
            )
            if due:
                for landing in due:
                    del self.pending[landing.agent_id]
                results = hooks.land(now, due) or {}
                now_after = int(hooks.now())
                commands = sum(
                    1 for l in due
                    if results.get(l.agent_id, Next.pass_()).kind == COMMAND
                )
                if commands and now_after <= now and not hooks.finished():
                    raise RuntimeError(
                        "land() sent commands without advancing the clock"
                    )
                if not commands and now_after != now:
                    raise RuntimeError(
                        "land() advanced the clock without sending a command"
                    )
                halted = False
                for landing in due:
                    nxt = results.get(landing.agent_id, Next.pass_())
                    if nxt.kind == HALT:
                        self._log(landing.land_tick, "halt", landing.agent_id)
                        halted = True
                        continue
                    if nxt.kind == RETIRE:
                        self._retire(landing.agent_id, landing.land_tick)
                        continue
                    self._schedule_after_landing(hooks, landing, nxt, now_after)
                if halted:
                    return STOP_HALTED
                continue

            if ready_now:
                # Decisions were taken but none lands on this tick.
                continue

            # 3. Advance to the next event.
            target = self.next_event_tick(now)
            if target is None:
                return STOP_STALLED
            advanced = int(hooks.advance(target - now))
            self._log(now, "advance", None, target - now)
            if advanced <= 0:
                if hooks.finished():
                    return STOP_FINISHED
                return STOP_STALLED
