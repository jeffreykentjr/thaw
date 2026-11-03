"""A competent offline controller for the fake provider.

HeuristicToolPolicy plays the scripted heuristic controller
(heuristic_agent.pick_action) through the LLM tool surface: every turn it
reads the live observation from the environment, asks pick_action what the
scientist should do, and answers with the matching tool call in the exact
argument shape of llm_agent.TOOLS. It plugs into FakeResponsesClient as a
policy, so a fake-provider episode exercises the real provider, runner and
trace code with decisions that keep the outpost alive for a while, unlike
RoundRobinPolicy, which is a plumbing exerciser.

It reads the simulator directly, so it is an oracle-fed test controller,
not a model. Two modes:

- agent_id set (per-agent architecture): decides for that scientist only
  and omits agent_id (the runner pins it).
- agent_id None (centralized): round-robins over the scientists from a
  cursor and commands the first one that has something to do.

When nothing needs commanding it lets time pass: wait_for on an in-flight
action or advance_ticks(1) when the clock tools exist (the paused arm), and
a plain observe otherwise (the latency arms, where the model call itself
advances time).

Fog modes (per agent only; docs/reboot/p1_design.md section 5, the
per-agent parity check):

- fog_mode "private" plays heuristic_mem: fog_memory.FogController with a
  private memory fed by every observation of its scientist, the frontier
  rule and lane assignment.
- fog_mode "channel" plays heuristic_comms through the LLM surface: the same
  memory, plus the claims and sightings FogController.outgoing picks on each
  decision turn, sent one per turn with send_message on the turns the
  heuristic would otherwise wait (a send is a turn in the LLM arm, not a
  piggyback). What teammates said is read back from the rendered inbox of
  the tool results, and the receipts from sent, so the messaging path of the
  tool surface is exercised end to end.

Both fog modes keep heuristic_agent's polling: an in-flight gather or
process is left alone until its expected completion tick (dispatch tick
plus duration), a move until it resolves, and an idle scientist re-polls
after the idle skip. The lane-assignment switch is module-wide in
heuristic_agent, so a process that plays a fog policy runs every
pick_action with lane assignment.

mistake_rate > 0 makes the seat the seeded-mistake teammate
(fog_memory.MistakeInjector, seeded from the episode seed), on the per-turn
schedule by default or, with mistake_schedule "tick", on mistake times drawn
per tick with mistake_turn_ticks nominal ticks per decision turn.

fresh_delay_ticks N > 0 (fog modes, clock tools present) is an
instrumentation variant for docs/reboot/p1_arm_check.md: before each command
(an action or a send) the seat lets N ticks pass with advance_ticks, then
decides again on the observation at that tick and sends what it decides
then. On the paused clock that costs every command the dead time the
assigned-latency clock charges, without acting on an N-tick-old observation.
A deferred decision leaves no trace: the policy state is restored to what it
was before the decision was taken.
"""

from __future__ import annotations

import copy
import threading
import time
from typing import Any

from fake_responses_client import (
    PolicyResult,
    function_call_item,
    is_summary_request,
    last_function_call_output,
    reasoning_item,
    summary_result,
)
from fog_memory import FogController

COMMAND_TOOLS = ("move_to", "gather", "process", "deposit", "repel", "quarantine")
IN_FLIGHT = frozenset({"started", "pending"})
# wait_for cap for an in-flight Move: the heuristic re-plans a moving
# scientist periodically (low energy may turn it around), as its own main
# loop polls moves.
MOVE_WAIT_TICKS = 20
ACTION_WAIT_TICKS = 1000


class _FogMove:
    """A move the mistake draw substitutes (model_dump like the tool
    params)."""

    def __init__(self, agent_id, target_zone):
        self.agent_id = agent_id
        self.target_zone = target_zone

    def model_dump(self):
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


def _tool_names(kwargs: dict[str, Any]) -> set[str]:
    names = set()
    for tool in kwargs.get("tools") or []:
        if not isinstance(tool, dict):
            continue
        name = tool.get("name") or (tool.get("function") or {}).get("name")
        if name:
            names.add(str(name))
    return names


def _params_dict(params) -> dict[str, Any]:
    if isinstance(params, dict):
        dump = dict(params)
    else:
        dump = params.model_dump() if hasattr(params, "model_dump") else dict(vars(params))
    return {k: v for k, v in dump.items() if v is not None}


def heuristic_intent(obs, agent_id, outpost_zone_id, zones_by_id, commanded_target=None,
                     *, pick=None, transform=None):
    """(tool_name, args) for one scientist, or ("wait", None).

    The heuristic's pending-action gate keys on "pending"; the non-blocking
    dispatch reports "started" on the first tick, so that is read as
    in-flight too. A Move toward the zone the scientist is already heading
    for is a wait, not a re-issue.

    pick replaces heuristic_agent.pick_action (a P3 fauna policy's
    pick_action, with the same contract); transform(name, params) may
    change the decision after it is taken (the mistake draw of a fauna
    seat). Both default to today's behavior.
    """
    import heuristic_agent

    pick = pick or heuristic_agent.pick_action
    outcome = obs.get("last_action_outcome") or {}
    view = obs
    if outcome.get("result") == "started":
        view = dict(obs)
        view["last_action_outcome"] = {**outcome, "result": "pending"}
    name, params = pick(view, agent_id, outpost_zone_id, zones_by_id)
    if name == "noop":
        # The heuristic's grace tick after a finished move or process: its
        # own loop sends a wire Noop, which also clears the finished outcome.
        # The tool surface has no Noop, so decide as if it had been sent.
        view = dict(view)
        view["last_action_outcome"] = None
        name, params = pick(view, agent_id, outpost_zone_id, zones_by_id)
    if transform is not None and name in COMMAND_TOOLS and params is not None:
        name, params = transform(name, params)
    if name not in COMMAND_TOOLS or params is None:
        return "wait", None
    args = _params_dict(params)
    if name == "move_to":
        executed = (outcome.get("action_executed") or {}).get("action_type")
        moving = outcome.get("result") in IN_FLIGHT and str(executed).lower() == "move"
        if moving and commanded_target == args.get("target_zone"):
            return "wait", None
    return name, args


class ListenerFeed:
    """Every observation the bridge receives, each once, in tick order per
    scientist: a bridge observation listener, for FogController.sync.

    Unlike fog_memory.ObservationFeed it does not depend on the bridge's
    history depth, so a wait of any length loses nothing. pull() first waits
    (bounded) until each scientist's latest observation has reached the
    listener: the bridge publishes an observation before it calls the
    listeners."""

    WAIT_SECONDS = 2.0

    def __init__(self, bridge, agent_ids):
        self.bridge = bridge
        self.agent_ids = sorted(int(a) for a in agent_ids)
        self.history_gaps = 0
        self._lock = threading.Lock()
        self._pending = {a: {} for a in self.agent_ids}
        self._max = {a: -1 for a in self.agent_ids}
        self._last = {a: -1 for a in self.agent_ids}
        bridge.add_observation_listener(self._listen)
        for aid in self.agent_ids:
            for obs in bridge.recent_observations(aid) or []:
                self._listen(aid, obs)

    def _listen(self, agent_id, obs):
        tick = int(obs.get("tick", 0) or 0)
        with self._lock:
            if agent_id not in self._pending or tick <= self._last[agent_id]:
                return
            self._pending[agent_id][tick] = obs
            self._max[agent_id] = max(self._max[agent_id], tick)

    def pull(self) -> list[tuple[int, dict]]:
        targets = {
            aid: int((self.bridge.get_latest_observation(aid) or {}).get("tick", -1) or -1)
            for aid in self.agent_ids
        }
        deadline = time.monotonic() + self.WAIT_SECONDS
        while time.monotonic() < deadline:
            with self._lock:
                if all(self._max[a] >= t for a, t in targets.items()):
                    break
            if getattr(self.bridge, "episode_finished", False):
                break
            time.sleep(0.0005)
        out = []
        with self._lock:
            for aid in self.agent_ids:
                pending = self._pending[aid]
                for tick in sorted(pending):
                    out.append((aid, pending[tick]))
                if pending:
                    self._last[aid] = max(pending)
                pending.clear()
        return out


def _message_call(action: dict, zones_by_id: dict) -> dict:
    """The send_message tool arguments for one SendMessage wire action that
    FogController.outgoing built."""
    from heuristic_common import nearest_zone_id

    body = action["SendMessage"]
    target = body.get("target")
    to = target["Agent"] if isinstance(target, dict) and "Agent" in target else "all"
    payload = body["message"]["payload"]
    if "FaunaAlert" in payload:
        alert = payload["FaunaAlert"]
        return {"to": to, "kind": "threat", "zone": int(alert["zone_id"]),
                "fauna_type": str(alert["fauna_type"]).lower()}
    if "Rally" in payload:
        rally = payload["Rally"]
        return {"to": to, "kind": "rally", "zone": int(rally["zone_id"]),
                "at_tick": int(rally["at_tick"])}
    if "ResourceSighting" in payload:
        sighting = payload["ResourceSighting"]
        pos = sighting["position"]
        return {
            "to": to, "kind": "sighting",
            "zone": nearest_zone_id(pos["x"], pos["y"], zones_by_id),
            "resource_type": sighting["resource_type"],
            "quantity": round(float(sighting["quantity"]), 2),
        }
    intent = payload["Intent"]
    args = {"to": to, "kind": "claim", "zone": int(intent["zone_id"]),
            "eta_ticks": int(intent.get("eta_ticks", 0) or 0)}
    if intent.get("resource_type"):
        args["resource_type"] = intent["resource_type"]
    return args


def make_fauna_policy(mode, *, env, agent_id, agent_count, seed=None, comms=False):
    """The P3 fauna controller of tools/baselines/fauna_policy.py (WP3,
    docs/reboot/p3_design.md section 7) for one seat.

    The interface this seat expects (recorded in docs/reboot/
    p3_wp45_notes.md for WP3):

        fauna_policy.make_fauna_policy(mode, *, agent_id, agent_count,
            episode_info, config, seed, comms) -> policy
        policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id)
            -> (name, params), heuristic_agent.pick_action's contract
        policy.outgoing(agent_id, obs) -> [SendMessage wire actions]
            (optional; comms seats: FaunaAlert, Rally)
        policy.receive(agent_id, entry) (optional; comms seats: an inbox
            entry of kind threat or rally, as the tool surface renders it)

    mode is avoid, rally, rally-oracle, threat or threat-oracle. config is
    the episode config name, for the oracle's --print-fauna-schedule."""
    try:
        import fauna_policy
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            f"the fauna fake policy {mode!r} needs tools/baselines/fauna_policy.py "
            "(P3 WP3)"
        ) from exc
    task_spec = getattr(env, "task_spec", None) or {}
    return fauna_policy.make_fauna_policy(
        mode, agent_id=agent_id, agent_count=agent_count,
        episode_info=getattr(env, "episode_info", None) or {},
        config=task_spec.get("config"), seed=seed, comms=comms,
    )


def make_corruption_policy(mode, *, env, agent_id, agent_count, seed=None):
    """The P4 scripted controller of tools/baselines/corruption_policy.py
    (WP3, docs/reboot/p4_design.md section 8) for one seat.

    The interface this seat expects (recorded in docs/reboot/
    p4_wp45_notes.md for WP3):

        corruption_policy.make_corruption_policy(mode, *, agent_id,
            agent_count, episode_info, config, seed) -> policy
        policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id)
            -> (name, params), heuristic_agent.pick_action's contract, where
            name may also be "quarantine" with params carrying target (an
            object with model_dump or attributes, or a dict)

    mode is oracle, detector, detector2, paranoid, sweep or sweep-self
    (blind is today's heuristic and needs no module). config is the episode
    config name, for the oracle's --print-corruption-schedule."""
    try:
        import corruption_policy
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            f"the corruption fake policy {mode!r} needs "
            "tools/baselines/corruption_policy.py (P4 WP3)"
        ) from exc
    task_spec = getattr(env, "task_spec", None) or {}
    return corruption_policy.make_corruption_policy(
        mode, agent_id=agent_id, agent_count=agent_count,
        episode_info=getattr(env, "episode_info", None) or {},
        config=task_spec.get("config"), seed=seed,
    )


class _SurfaceFogController(FogController):
    """The memory reads only the scientist's own observations; what
    teammates said arrives through the rendered inbox
    (HeuristicToolPolicy._read_tool_output), never from the wire observation.
    Defined at module level so a fork checkpoint
    (tools/baselines/fork_resume.py) can pickle its instances."""

    def ingest(self, agent_id, obs):
        self.memory(agent_id).observe(obs)


class HeuristicToolPolicy:
    """FakeResponsesClient policy that plays heuristic_agent.pick_action."""

    def __init__(self, env, *, agent_count: int, agent_id: int | None = None,
                 fog_mode: str | None = None, mistake_rate: float = 0.0,
                 seed=None, fresh_delay_ticks: int = 0,
                 mistake_schedule: str = "turn", mistake_turn_ticks=None,
                 fauna_mode: str | None = None, corruption_mode: str | None = None):
        self.env = env
        self.agent_count = max(1, int(agent_count))
        self.agent_id = agent_id
        self.turns = 0
        self.summaries = 0
        self.cursor = 0
        info = getattr(env, "episode_info", None) or {}
        outpost = info.get("outpost") or {}
        self.outpost_zone_id = int(outpost.get("zone_id", 0))
        self.zones_by_id = {
            int(z["zone_id"]): {"x": z["position"]["x"], "y": z["position"]["y"]}
            for z in info.get("zones", []) or []
        }
        if self.outpost_zone_id not in self.zones_by_id:
            pos = outpost.get("position") or {"x": 0, "y": 0}
            self.zones_by_id[self.outpost_zone_id] = {"x": pos["x"], "y": pos["y"]}
        self.fog_mode = fog_mode
        self.fog = None
        self.mistakes = None
        # Messages FogController.outgoing picked, sent one per turn.
        self.outbox: list[tuple[dict, list]] = []
        self._last_output_call = None
        self.sent_calls = 0
        # The -fresh<N> variant: the tick the running pre-command wait ends
        # (None when none runs) and how many waits were taken.
        self.fresh_delay_ticks = max(0, int(fresh_delay_ticks or 0))
        self._fresh_until = None
        self.fresh_waits = 0
        # The P3 fauna policy (docs/reboot/p3_design.md section 7), when
        # this seat plays one: its pick_action replaces heuristic_agent's.
        self.fauna_mode = fauna_mode
        self.fauna = None
        if fauna_mode is not None:
            self.fauna = make_fauna_policy(
                fauna_mode, env=env, agent_id=agent_id, agent_count=self.agent_count,
                seed=seed, comms=(fog_mode == "channel"),
            )
        # The P4 corruption policy (docs/reboot/p4_design.md section 8),
        # when this seat plays one: its pick_action replaces
        # heuristic_agent's and may return a quarantine. blind is the stock
        # heuristic, which reads the hidden phase and never quarantines.
        self.corruption_mode = corruption_mode
        self.corruption = None
        if corruption_mode not in (None, "blind"):
            if fauna_mode is not None:
                raise ValueError("a seat plays a fauna or a corruption policy, not both")
            self.corruption = make_corruption_policy(
                corruption_mode, env=env, agent_id=agent_id,
                agent_count=self.agent_count, seed=seed,
            )
        if fog_mode is not None:
            self._init_fog(info, mistake_rate, seed, mistake_schedule,
                           mistake_turn_ticks)
        elif fauna_mode is not None and mistake_rate and float(mistake_rate) > 0:
            if self.agent_id is None:
                raise ValueError("a mistaken fauna seat is per agent only")
            from fog_memory import MistakeInjector

            self.mistakes = MistakeInjector(
                self.agent_id, mistake_rate, seed, schedule=mistake_schedule,
                turn_ticks=None if mistake_schedule == "turn" else mistake_turn_ticks,
            )

    def _init_fog(self, info, mistake_rate, seed, mistake_schedule="turn",
                  mistake_turn_ticks=None):
        if self.agent_id is None:
            raise ValueError("the fog fake policies are per agent only")
        import heuristic_agent
        from fog_memory import MistakeInjector, RouteGraph

        # heuristic_mem and heuristic_comms run with lane assignment
        # (scientist 1 on power, scientist 0 on thermal and biofilter).
        # heuristic_agent keeps the switch module-wide.
        heuristic_agent._LANE_ASSIGNMENT_ENABLED = True
        heuristic_agent._AGENT_COUNT = self.agent_count
        params = info.get("params") or {}
        speed = float(params.get("movement_speed", 0.5) or 0.5)
        self.idle_skip_ticks = max(
            1, round(heuristic_agent.NOOP_SKIP_TICKS
                     * heuristic_agent.MOVE_POLL_BASE_MOVEMENT_SPEED / speed),
        )
        self.action_ticks = {
            "gather": int(params.get("gather_duration", 15) or 15),
            "process": int(params.get("process_duration", 30) or 30),
        }
        self._deadline = 0
        # Duration of the gather or process just decided, until the first
        # turn after it re-anchors _deadline on the tick it took effect.
        self._anchor_duration = None

        self.fog = _SurfaceFogController(
            self.fog_mode, self.agent_count, self.zones_by_id,
            self.outpost_zone_id, RouteGraph.from_episode_info(info),
            heuristic_agent.select_critical_lane,
            movement_speed=float(params.get("movement_speed", 0.5) or 0.5),
            lane_assignment=True,
        )
        bridge = getattr(self.env, "bridge", None)
        if bridge is not None:
            self.fog.feed = ListenerFeed(bridge, [self.agent_id])
        if mistake_rate and float(mistake_rate) > 0:
            self.mistakes = MistakeInjector(
                self.agent_id, mistake_rate, seed,
                schedule=mistake_schedule,
                turn_ticks=(
                    None if mistake_schedule == "turn" else mistake_turn_ticks
                ),
            )

    # -- observation access --

    def _obs(self, agent_id: int) -> dict[str, Any]:
        bridge = getattr(self.env, "bridge", None)
        if bridge is None:
            return {}
        return bridge.get_latest_observation(agent_id) or {}

    def _target(self, agent_id: int):
        getter = getattr(self.env, "commanded_target_zones", None)
        targets = getter() if callable(getter) else {}
        return (targets or {}).get(agent_id)

    def _pick(self):
        """The pick_action this seat plays: the fauna policy's, the
        corruption policy's, or None for heuristic_agent's."""
        if self.fauna is not None:
            return self.fauna.pick_action
        if self.corruption is not None:
            return self.corruption.pick_action
        return None

    def _corruption_seat_view(self, obs, agent_id: int, surface_output):
        if self.corruption is not None and self.agent_id is not None:
            # The corruption detector's teammate-location cue must use the
            # same current team view returned to this seat, not proximity to
            # the station inferred from a wire position on a route.
            obs = dict(obs)
            obs["_surface_team"] = (
                surface_output.get("team", [])
                if isinstance(surface_output, dict) and surface_output.get("tick") == obs.get("tick")
                and isinstance(surface_output.get("agent"), dict)
                and surface_output["agent"].get("id") == agent_id
                and isinstance(surface_output.get("team"), list) else []
            )
        return obs

    def _intent(self, agent_id: int, *, surface_output=None):
        obs = self._obs(agent_id)
        if not obs:
            return "wait", None
        obs = self._corruption_seat_view(obs, agent_id, surface_output)
        def mistaken(name, params):
            current = (obs.get("self_state") or {}).get("current_zone")
            name, params, _ = self.mistakes.apply(
                agent_id, name, params, current, sorted(self.zones_by_id),
                lambda a, z: _FogMove(a, z), tick=int(obs.get("tick", 0) or 0),
            )
            return name, params

        use_mistakes = self.mistakes is not None and self.fog is None
        return heuristic_intent(
            obs, agent_id, self.outpost_zone_id, self.zones_by_id,
            self._target(agent_id), pick=self._pick(),
            transform=mistaken if use_mistakes else None,
        )

    # -- fog modes --

    def _read_tool_output(self, kwargs):
        """Fold the latest tool result's inbox and sent receipts into the
        controller, once per tool result: what teammates said reaches this
        policy only through the rendered observation."""
        if self.fog is None or self.fog_mode != "channel":
            return
        call_id = None
        for item in reversed(kwargs.get("input") or []):
            if isinstance(item, dict) and item.get("type") == "function_call_output":
                call_id = item.get("call_id")
                break
        if call_id is None or call_id == self._last_output_call:
            return
        self._last_output_call = call_id
        out = last_function_call_output(kwargs)
        if not isinstance(out, dict):
            return
        aid = self.agent_id
        memory = self.fog.memory(aid)
        for entry in out.get("inbox") or []:
            kind = entry.get("kind")
            sender = entry.get("from")
            tick = int(entry.get("tick", 0) or 0)
            if kind == "sighting" and entry.get("zone") is not None:
                self.fog.channel.received["sighting"] = (
                    self.fog.channel.received.get("sighting", 0) + 1)
                memory.tell(
                    zone=int(entry["zone"]), resource_type=entry.get("resource_type"),
                    quantity=float(entry.get("quantity") or 0.0), tick=tick,
                    sender=int(sender),
                )
            elif kind == "claim" and entry.get("zone") is not None:
                self.fog.channel.received["claim"] = (
                    self.fog.channel.received.get("claim", 0) + 1)
                self.fog.claims[aid].record(
                    int(entry["zone"]), entry.get("resource_type"), int(sender),
                    tick, int(entry.get("eta_ticks", 0) or 0),
                )
            elif kind in ("threat", "rally"):
                self.fog.channel.received[kind] = (
                    self.fog.channel.received.get(kind, 0) + 1)
                receive = getattr(self.fauna, "receive", None)
                if receive is not None:
                    receive(aid, dict(entry))
        for receipt in out.get("sent") or []:
            self.fog._on_receipt(aid, receipt)

    def _fog_intent(self, obs):
        """heuristic_intent with the fog memory, exploration and (channel)
        claim rules of FogController.pick, plus the mistake draw."""
        import heuristic_agent

        aid = self.agent_id
        outcome = obs.get("last_action_outcome") or {}
        view = obs
        if outcome.get("result") == "started":
            view = dict(obs)
            view["last_action_outcome"] = {**outcome, "result": "pending"}
        base = self._pick() or heuristic_agent.pick_action
        name, params = self.fog.pick(
            view, aid, self.outpost_zone_id, self.zones_by_id, base,
        )
        if name == "noop":
            view = dict(view)
            view["last_action_outcome"] = None
            name, params = self.fog.pick(
                view, aid, self.outpost_zone_id, self.zones_by_id, base,
            )
        # A P3 fauna policy has the last word over the fog controller's
        # exploration (fauna_policy.FaunaPolicy.filter_decision).
        filter_decision = getattr(self.fauna, "filter_decision", None)
        if filter_decision is not None:
            name, params = filter_decision(
                view, aid, (name, params), self.outpost_zone_id, self.zones_by_id)
        mistaken = False
        if self.mistakes is not None and name in COMMAND_TOOLS and params is not None:
            current = (obs.get("self_state") or {}).get("current_zone")
            name, params, mistaken = self.mistakes.apply(
                aid, name, params, current, sorted(self.zones_by_id),
                lambda a, z: _FogMove(a, z),
                tick=int(obs.get("tick", 0) or 0),
            )
        if name not in COMMAND_TOOLS or params is None:
            return "wait", None, None, mistaken
        args = _params_dict(params)
        if name == "move_to":
            executed = (outcome.get("action_executed") or {}).get("action_type")
            moving = outcome.get("result") in IN_FLIGHT and str(executed).lower() == "move"
            if moving and self._target(aid) == args.get("target_zone"):
                return "wait", None, None, mistaken
        return name, args, params, mistaken

    def _queue_messages(self, obs, name, params, mistaken):
        """Queue the messages FogController.outgoing picks for this decision
        turn. They go out on later turns, so their receipt ticks are not the
        decision tick: the in-flight items travel with the queued call and
        are keyed again when it is sent. A fauna policy's own messages
        (threat, rally) go first."""
        aid = self.agent_id
        now = int(obs.get("tick", 0) or 0)
        fauna_outgoing = getattr(self.fauna, "outgoing", None)
        if fauna_outgoing is not None:
            for action in fauna_outgoing(aid, obs) or []:
                self.outbox.append((_message_call(action, self.zones_by_id), []))
        actions = self.fog.outgoing(aid, obs, name, params, mistaken=mistaken)
        items = list(self.fog.inflight.pop((aid, now), []))
        for index, action in enumerate(actions):
            item = [items[index]] if index < len(items) else []
            self.outbox.append((_message_call(action, self.zones_by_id), item))

    def _send_queued(self, obs):
        args, items = self.outbox.pop(0)
        # The send lands with this round and is processed on the next tick,
        # which is the tick its receipt carries.
        receipt_tick = int(obs.get("tick", 0) or 0) + 1
        if items:
            self.fog.inflight.setdefault((self.agent_id, receipt_tick), []).extend(items)
        self.sent_calls += 1
        return "send_message", args

    def _decide_fog(self, names: set[str], kwargs):
        if not self.fresh_delay_ticks or not {"advance_ticks", "wait_for"} <= names:
            return self._decide_fog_now(names, kwargs)
        # The -fresh<N> variant. Fold in what this turn brought first, so a
        # restore below loses nothing the seat has seen.
        self._read_tool_output(kwargs)
        self.fog.sync()
        tick = int(self._obs(self.agent_id).get("tick", 0) or 0)
        saved = self._fresh_state()
        name, args = self._decide_fog_now(names, kwargs)
        if name not in COMMAND_TOOLS and name != "send_message":
            self._fresh_until = None
            return name, args
        if self._fresh_until is None:
            self._fresh_until = tick + self.fresh_delay_ticks
            self.fresh_waits += 1
        if tick < self._fresh_until:
            # Defer: undo the decision and let the clock run; it is taken
            # again, on the observation of the tick the wait ends.
            self._fresh_restore(saved)
            return "advance_ticks", {"ticks": self._fresh_until - tick}
        self._fresh_until = None
        return name, args

    _FRESH_FIELDS = ("outbox", "_deadline", "_anchor_duration", "sent_calls", "mistakes")

    def _fresh_state(self):
        feed = self.fog.feed
        self.fog.feed = None
        try:
            fog_state = copy.deepcopy(self.fog.__dict__)
        finally:
            self.fog.feed = feed
        mine = copy.deepcopy({k: getattr(self, k, None) for k in self._FRESH_FIELDS})
        return fog_state, mine

    def _fresh_restore(self, saved):
        fog_state, mine = saved
        feed = self.fog.feed
        self.fog.__dict__.clear()
        self.fog.__dict__.update(fog_state)
        self.fog.feed = feed
        for key, value in mine.items():
            setattr(self, key, value)

    def _decide_fog_now(self, names: set[str], kwargs):
        aid = self.agent_id
        self._read_tool_output(kwargs)
        obs = self._obs(aid)
        if not obs:
            return self._wait_call(names, aid, pinned=True)
        obs = self._corruption_seat_view(obs, aid, last_function_call_output(kwargs))
        tick = int(obs.get("tick", 0) or 0)
        if self._anchor_duration is not None:
            # The first turn after a command is the tick after it landed, so
            # the action took effect on this tick: its deadline is counted
            # from here. On the paused clock this is the decision tick plus
            # one and the deadline is unchanged; on the assigned-latency
            # clock the command landed N ticks after the decision, and a
            # deadline counted from the decision would re-plan the scientist
            # while its action still runs.
            self._deadline = tick - 1 + self._anchor_duration
            self._anchor_duration = None
        running = self._in_flight(aid)
        # heuristic_agent's polling, so the fake keeps the scripted
        # reference's timing: an in-flight action is left alone until the
        # tick it was expected to finish (dispatch tick plus its duration;
        # moves until they resolve), and past that deadline the scientist is
        # re-planned even if the sim still reports it pending. An idle
        # scientist re-polls after the idle skip, not every tick. Queued
        # messages go out on these waiting turns.
        if running and (running == "move" or tick < self._deadline):
            if self.outbox and "send_message" in names:
                return self._send_queued(obs)
            if "wait_for" in names:
                cap = ACTION_WAIT_TICKS if running == "move" else self._deadline - tick
                return "wait_for", {"max_ticks": max(1, cap)}
            return "observe", {}
        name, args, params, mistaken = self._fog_intent(obs)
        if name == "wait":
            if self.outbox and "send_message" in names:
                return self._send_queued(obs)
            if {"advance_ticks", "wait_for"} <= names:
                # heuristic_agent skips ahead only when the whole team is
                # idle; with a teammate at work it re-polls next tick.
                team_idle = not any(
                    self._in_flight(other) for other in range(self.agent_count)
                    if other != aid
                )
                ticks = self.idle_skip_ticks if team_idle else 1
                return "advance_ticks", {"ticks": ticks}
            return "observe", {}
        if self.fog_mode == "channel" and "send_message" in names:
            self._queue_messages(obs, name, params, mistaken)
        duration = self.action_ticks.get(name)
        self._deadline = tick + duration if duration else tick
        self._anchor_duration = duration if duration else None
        args.pop("agent_id", None)
        return name, args

    def _in_flight(self, agent_id: int):
        outcome = self._obs(agent_id).get("last_action_outcome") or {}
        if outcome.get("result") not in IN_FLIGHT:
            return None
        return str((outcome.get("action_executed") or {}).get("action_type") or "").lower()

    # -- decisions --

    def _wait_call(self, names: set[str], agent_id: int, *, pinned: bool):
        who = {} if pinned else {"agent_id": agent_id}
        if {"advance_ticks", "wait_for"} <= names:
            running = self._in_flight(agent_id) if pinned else None
            if running:
                cap = MOVE_WAIT_TICKS if running == "move" else ACTION_WAIT_TICKS
                return "wait_for", {**who, "max_ticks": cap}
            return "advance_ticks", {**who, "ticks": 1}
        return "observe", who

    def decide(self, names: set[str], kwargs=None):
        if self.fog is not None:
            return self._decide_fog(names, kwargs or {})
        if self.agent_id is not None:
            name, args = self._intent(self.agent_id, surface_output=last_function_call_output(kwargs or {}))
            if name == "wait":
                return self._wait_call(names, self.agent_id, pinned=True)
            args.pop("agent_id", None)
            return name, args
        for offset in range(self.agent_count):
            agent_id = (self.cursor + offset) % self.agent_count
            name, args = self._intent(agent_id)
            if name != "wait":
                self.cursor = (agent_id + 1) % self.agent_count
                return name, args
        # Nobody needs a command: let time pass for the whole team.
        if {"advance_ticks", "wait_for"} <= names:
            return "advance_ticks", {"agent_id": 0, "ticks": 1}
        agent_id = self.cursor
        self.cursor = (self.cursor + 1) % self.agent_count
        return "observe", {"agent_id": agent_id}

    def __call__(self, kwargs: dict[str, Any], call_index: int) -> PolicyResult:
        if is_summary_request(kwargs):
            self.summaries += 1
            return summary_result()
        turn = self.turns
        self.turns += 1
        name, args = self.decide(_tool_names(kwargs), kwargs)
        prefix = "c" if self.agent_id is None else f"a{self.agent_id}"
        call_id = f"{prefix}-call-{turn}"
        return PolicyResult(
            output=[
                reasoning_item(f"{prefix}-rs-{turn}", f"heuristic: {name} {args}"),
                function_call_item(call_id, name, args),
            ]
        )
