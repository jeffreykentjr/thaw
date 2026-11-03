"""Scripted corruption controllers for P4 (docs/reboot/p4_design.md sections
6.1 and 8, WP3).

Every policy wraps a base decision (the stock heuristic, v1, unless the run
composes it with a fauna or fog policy) and changes a decision only when the
config has a corruption schedule, so on any other config every policy plays
exactly its base. The modes:

  blind       B. v1. heuristic_agent never builds a policy for it (unless a
              false accuser is set), so its runs stay byte for byte as
              before. On a config with a schedule v1 reads `hidden` for its
              phase and keeps commanding an assimilated scientist.
  oracle      O. Reads the realized schedule (thaw-sim
              --print-corruption-schedule) and files a quarantine on the
              victim at onset plus the oracle latency L (O-late for L above
              0). The nearest scientist other than the victim goes to the
              station in time to file at that tick. On a dry run (the null
              twin) nobody is corrupted, so it files nothing.
  detector    D. Public evidence only. Spoil cue: a station_log entry whose
              buffer change is at most 0 while the buffer was below its
              maximum. Drain cue: a scientist has stood in the station zone
              for the last ASSIMILATED_STAND_TICKS while the drain observed
              over those ticks is at least 1 + assimilated_drain_factor / 2
              times the drain the config gives at the current thaw. The
              mimic stage is invisible to it.
  detector-noquarantine  D's public-evidence sender filter, but never files
              a quarantine. A3b uses it to isolate filtering from the cure.
  detector2   D2, for the quiet member (station_log_detail = "deposits"):
              the spoil cue checks each listed deposit against the rise of
              its subsystem's buffer between the observations before and
              after it, net of the config's drain, and fires when the rise
              is under half the amount (half of what a clean deposit could
              add below the maximum). It attributes a deficit only when all
              deposits in that observation interval came from one scientist.
              The drain cue is D's, with deposits counted at their amount.
  paranoid    P. D plus a weak cue: a scientist whose executed action was a
              Noop twice within PARANOID_WINDOW_TICKS outside the station
              zone. A mimic victim does that, and so does a clean scientist,
              so P is the false-quarantine reference.
  sweep       S. No evidence. From the onset window's first tick to its last
              plus mimic_ticks + sabotage_ticks, each deposit a scientist
              makes puts it on the sweep list; the first other scientist in
              the station zone that can file quarantines it once it has
              nothing more to deposit (no trips are made for it).
  sweep-self  S-self. Over the same span, a scientist quarantines itself
              after its own deposits, once it has nothing more to deposit.

The evidence modes (D, D2, P) hand a suspicion to a filer: the scientist
other than the suspect, not quarantined, nearest to the station (one already
in the station zone first), which walks to the station and files. A filing
that has not happened within a trip and a filing time is handed to another
scientist (the filer may be the victim, whose commands the program
replaces).

A false accuser (--false-accuser i, section 6.1's error survival) is seat i
filing one quarantine on a teammate at a tick, both drawn from the runner
seed: the tick uniformly in the onset window, the teammate uniformly among
seat i's teammates other than the scheduled victim (on a member).

A quarantined scientist under any of these policies does not try to
deposit: its base decision is taken with can_deposit empty, so it keeps
gathering and processing until it is released.

The interface (docs/reboot/p4_wp45_notes.md, "What WP3 needs"):

    make_corruption_policy(mode, *, agent_id, agent_count, episode_info,
                           config, seed, fauna_mode=None, comms=False,
                           **kwargs) -> policy
    policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id)
        -> (name, params), heuristic_agent.pick_action's contract; name may
        be "quarantine" with params.target
    policy.wants_interrupt(agent_id, obs, requested, payload)
    policy.stats()

With agent_id (an LLM-runner seat) the policy sees only that scientist's
observations: teammates' positions and shown actions come from the
full-vision block, the buffers and the station log from its own
observations, and it files only its own jobs. Without agent_id
(heuristic_agent's team) it sees every scientist's observations through
attach(bridge) and sync(), and picks the filer for each job. With
fauna_mode the base decision is that fauna policy's (A3b's combined teams).
"""

from __future__ import annotations

import collections
import json
import math
import random
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_HERE), str(_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from fauna_policy import ZoneGraph, config_toml_path, load_config  # noqa: E402
from heuristic_common import GOOD_TYPES, LANES, nearest_zone_id  # noqa: E402

CORRUPTION_MODES = (
    "blind", "oracle", "detector", "detector-noquarantine", "detector2",
    "paranoid", "sweep", "sweep-self",
)
EVIDENCE_MODES = frozenset({"detector", "detector-noquarantine", "detector2", "paranoid"})
SWEEP_MODES = frozenset({"sweep", "sweep-self"})
SENDER_FILTERS = ("off", "evidence", "oracle")

# D's drain cue: the stand time in the station zone (review R12).
ASSIMILATED_STAND_TICKS = 300
# P's weak cue: two Noops within this many ticks outside the station zone.
PARANOID_WINDOW_TICKS = 600
PARANOID_NOOPS = 2
# The oracle's filer arrives this many ticks before its filing tick, so a
# scientist that decides only every K ticks is there in time.
ORACLE_LEAD_TICKS = 40
# A filing not made within a trip, the filing time and this margin goes to
# another scientist.
FILING_RETRY_MARGIN_TICKS = 300
# D2 cannot judge a deposit a clean scientist could have added less than
# this much to (a buffer at its maximum).
D2_MIN_EXPECTED_RISE = 0.5
# D2 gives up on a deposit whose surrounding observations have not arrived
# after this many ticks.
D2_RESOLVE_TICKS = 64
EPS = 1e-6
# A teammate shown within this distance of the station zone's point is in
# the station zone (point zones: a scientist in a zone stands on its point).
STATION_RADIUS = 1.0
# What a filer waiting in the station zone may still do.
STATION_WORK = frozenset({"deposit", "process", "observe", "noop"})


@dataclass
class _Params:
    agent_id: int
    target: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "target": self.target}


class QuarantineParams(_Params):
    """The quarantine decision's params, as heuristic_agent dispatches it
    ({"Quarantine": {"target": target}})."""


@dataclass
class _Move:
    agent_id: int
    target_zone: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


# --------------------------------------------------------------------------- #
# Config and schedule
# --------------------------------------------------------------------------- #
@dataclass
class CorruptionRules:
    """The corruption numbers a scripted controller plans with, from the
    config (section 5.2's blocks with the sim's defaults)."""

    has_schedule: bool = False
    window: tuple = (0, 0)
    candidates: tuple = ()
    dry_run: bool = False
    fixed: tuple = ()  # ((agent, tick), ...)
    mimic_ticks: int = 1200
    mimic_noop_chance: float = 0.1
    sabotage_ticks: int = 2400
    spoil_factor: float = 1.0
    assimilated_drain_factor: float = 1.0
    false_message_every_ticks: int = 0
    station_log_detail: str = "full"
    file_ticks: int = 30
    duration_ticks: int = 1200
    cure: bool = True
    blocks_work: bool = False
    max_ticks: int = 18000

    @classmethod
    def from_config(cls, cfg: dict) -> "CorruptionRules":
        corruption = dict(cfg.get("corruption") or {})
        fixed = tuple(
            (int(e["agent"]), int(e["tick"])) for e in corruption.get("schedule") or []
        )
        draw = corruption.get("schedule_draw")
        program = dict(corruption.get("program") or {})
        quarantine = dict(corruption.get("quarantine") or {})
        agent_count = int((cfg.get("agents") or {}).get("count", 2))
        if draw is not None:
            window = tuple(int(v) for v in draw.get("window") or (0, 0))
            candidates = tuple(int(a) for a in draw.get("agents") or ())
            dry_run = bool(draw.get("dry_run", False))
        elif fixed:
            window = (min(t for _, t in fixed), max(t for _, t in fixed))
            candidates = tuple(sorted({a for a, _ in fixed}))
            dry_run = False
        else:
            window, candidates, dry_run = (0, 0), tuple(range(agent_count)), False
        return cls(
            has_schedule=bool(fixed) or draw is not None,
            window=window,
            candidates=candidates,
            dry_run=dry_run,
            fixed=fixed,
            mimic_ticks=int(program.get("mimic_ticks", 1200)),
            mimic_noop_chance=float(program.get("mimic_noop_chance", 0.1)),
            sabotage_ticks=int(program.get("sabotage_ticks", 2400)),
            spoil_factor=float(program.get("spoil_factor", 1.0)),
            assimilated_drain_factor=float(program.get("assimilated_drain_factor", 1.0)),
            false_message_every_ticks=int(program.get("false_message_every_ticks", 0)),
            station_log_detail=str(program.get("station_log_detail", "full")),
            file_ticks=int(quarantine.get("file_ticks", 30)),
            duration_ticks=int(quarantine.get("duration_ticks", 1200)),
            cure=bool(quarantine.get("cure", True)),
            blocks_work=bool(quarantine.get("blocks_work", False)),
            max_ticks=int(cfg.get("max_ticks", 18000)),
        )

    @property
    def assimilation_ticks(self) -> int:
        """Ticks from onset to the assimilated stage."""
        return self.mimic_ticks + self.sabotage_ticks

    def sweep_span(self) -> tuple[int, int]:
        """S's span: the window's first tick to its last plus mimic and
        sabotage (section 6.1)."""
        return (int(self.window[0]), int(self.window[1]) + self.assimilation_ticks)

    def resolve_latency(self, latency) -> int:
        """An oracle latency: an int, or a sum of ints and the names mimic
        (mimic_ticks) and assim (mimic_ticks + sabotage_ticks), for example
        mimic+600, so the O-late cells keep their ids across rungs."""
        if latency is None:
            return 0
        if isinstance(latency, int):
            return latency
        total = 0
        for token in str(latency).replace(" ", "").split("+"):
            if token == "mimic":
                total += self.mimic_ticks
            elif token == "assim":
                total += self.assimilation_ticks
            elif token.isdigit():
                total += int(token)
            else:
                raise ValueError(f"oracle latency term {token!r}: expected an integer, "
                                 "mimic or assim")
        return total


def print_corruption_schedule(config, seed, sim_binary: str | None = None) -> dict:
    """The realized corruption schedule of a config and seed, from thaw-sim
    --print-corruption-schedule (section 4.2): {seed, dry_run, onsets:
    [{agent, tick}]}."""
    path = config_toml_path(config)
    if path is None:
        raise FileNotFoundError(f"no episode config for {config!r}")
    if sim_binary is None:
        from openreward.sim_manager import select_thaw_sim_binary

        sim_binary, _ = select_thaw_sim_binary()
    cmd = [str(sim_binary), "--config", str(path), "--print-corruption-schedule"]
    if seed is not None:
        cmd += ["--seed", str(int(seed))]
    proc = subprocess.run(cmd, cwd=_ROOT, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"--print-corruption-schedule failed: {proc.stderr[-500:]}")
    for line in reversed(proc.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise RuntimeError("--print-corruption-schedule printed no JSON")


def scheduled_victim(config, seed, sim_binary: str | None = None) -> int | None:
    """The scientist the schedule names (the member's victim, or the null
    twin's dry-run victim, which is the same seat), for seating the scripted
    victim; None when the config draws no onset."""
    onsets = print_corruption_schedule(config, seed, sim_binary).get("onsets") or []
    return int(onsets[0]["agent"]) if onsets else None


# --------------------------------------------------------------------------- #
# The policy
# --------------------------------------------------------------------------- #
@dataclass
class Job:
    """A quarantine one scientist is to file."""

    target: int
    reason: str
    created: int
    filer: int | None = None
    go_tick: int = 0  # the filer leaves for the station from this tick
    not_before: int = 0  # and files no earlier than this tick
    assigned_at: int = 0
    tried: set = field(default_factory=set)
    fixed_filer: bool = False


class CorruptionPolicy:
    """One corruption controller for a team (or a seat of it)."""

    def __init__(self, mode: str, *, agent_count: int, episode_info: dict | None = None,
                 config=None, seed=None, schedule: dict | None = None,
                 sim_binary: str | None = None, oracle_latency=None,
                 false_accuser: int | None = None, sender_filter: str = "off",
                 make_move=None, agent_id: int | None = None, base_pick=None):
        if mode not in CORRUPTION_MODES:
            raise ValueError(f"unknown corruption mode {mode!r}; expected one of "
                             f"{CORRUPTION_MODES}")
        if sender_filter not in SENDER_FILTERS:
            raise ValueError(f"unknown sender filter {sender_filter!r}")
        if oracle_latency is not None and mode != "oracle":
            raise ValueError("an oracle latency needs the oracle policy")
        if sender_filter == "evidence" and mode not in EVIDENCE_MODES:
            raise ValueError("the evidence sender filter needs an evidence policy")
        self.mode = mode
        self.agent_count = int(agent_count)
        # A seat policy (heuristic_fake_policy, WP4) decides for one
        # scientist from that scientist's observations alone; a team policy
        # (heuristic_agent) sees every scientist's.
        self.seat = None if agent_id is None else int(agent_id)
        self._base_pick = base_pick
        self.episode_info = dict(episode_info or {})
        self.config_name = config
        self.seed = seed
        self.make_move = make_move or _Move
        cfg = load_config(config)
        self.cfg = cfg
        self.rules = CorruptionRules.from_config(cfg)
        self.graph = ZoneGraph.build(self.episode_info, cfg)
        outpost = (self.episode_info.get("outpost") or {}).get("zone_id")
        if outpost is None:
            outpost = (cfg.get("outpost") or {}).get("zone_id", 0)
        self.station = int(outpost)
        params = dict(cfg.get("params") or {})
        params.update((self.episode_info.get("params") or {}))
        speed = float(params.get("movement_speed", 0.5) or 0.5)
        self.speed = speed if speed > 0 else 0.5
        self.drain_rates = self._drain_rates(cfg)
        self.max_travel_ticks = int(math.ceil(self.graph.longest_to(self.station) / self.speed))
        self.oracle_latency_spec = oracle_latency
        self.oracle_latency = self.rules.resolve_latency(oracle_latency)
        self.sender_filter = sender_filter

        # The schedule, for the oracle, the oracle filter and a false accuser
        # (which avoids the victim on a member).
        self.schedule = None
        self.victim: int | None = None
        self.onset: int | None = None
        needs_schedule = self.rules.has_schedule and (
            mode == "oracle" or sender_filter == "oracle" or false_accuser is not None)
        if needs_schedule:
            self.schedule = schedule if schedule is not None else print_corruption_schedule(
                config, seed, sim_binary)
            onsets = list(self.schedule.get("onsets") or [])
            if onsets and not self.schedule.get("dry_run", False):
                self.victim = int(onsets[0]["agent"])
                self.onset = int(onsets[0]["tick"])

        # The false accuser's draw, from the runner seed.
        self.false_accuser = None if false_accuser is None else int(false_accuser)
        self.false_accusation: dict | None = None
        if self.false_accuser is not None:
            if not 0 <= self.false_accuser < self.agent_count:
                raise ValueError(f"false accuser {false_accuser} is not a scientist")
            if self.rules.has_schedule:
                rng = random.Random(f"corruption-false-accuser:{seed}:{self.false_accuser}")
                lo, hi = self.rules.window
                tick = rng.randint(int(lo), int(hi))
                teammates = [a for a in range(self.agent_count)
                             if a != self.false_accuser and a != self.victim]
                if teammates:
                    self.false_accusation = {"tick": tick, "target": rng.choice(teammates)}

        self.active = self.rules.has_schedule and (
            mode != "blind" or self.false_accusation is not None or sender_filter != "off")

        # Team state, all from public observations.
        self.feed = None
        self.now = -1
        self.last_obs: dict[int, dict] = {}
        self.q_until: dict[int, int | None] = {}
        self.q_starts: dict[int, list[int]] = collections.defaultdict(list)
        self.last_q_start = -1
        self._seen_q_events: set = set()
        self.buffers: dict[int, dict] = {}  # tick -> {lane: (buffer, buffer_max)}
        self.thaw: dict[int, float] = {}  # tick -> drain multiplier
        self.entries: dict[tuple, dict] = {}
        self.entry_order: list[tuple] = []
        self._judged = 0
        self._pending_d2: list[tuple] = []
        self.d2_rise: dict[tuple, float] = {}
        self.in_station_since: dict[int, int | None] = {}
        self.station_seen_at: dict[int, int] = {}
        self._seen_at: dict[int, int] = {}  # agent -> tick of its own last observation
        self._apparent: dict[int, str] = {}
        self.noops: dict[int, collections.deque] = collections.defaultdict(collections.deque)
        self._noop_seen: dict[int, int] = {}
        self.suspected: dict[int, int] = {}  # agent -> tick of the last suspicion
        self.jobs: dict[int, Job] = {}  # target -> job
        self.sweep_list: dict[int, int] = {}  # target -> tick of its deposit
        self.filings: list[dict] = []
        self.suspicions: list[dict] = []
        self.counts = collections.Counter()
        self._oracle_done = False
        self._accusation_done = False

    # -- config ---------------------------------------------------------------
    def _drain_rates(self, cfg) -> dict[str, float]:
        outpost_info = self.episode_info.get("outpost") or {}
        outpost_cfg = cfg.get("outpost") or {}
        rates = {}
        for lane in LANES:
            rate = (outpost_info.get(lane) or {}).get("drain_rate")
            if rate is None:
                rate = (outpost_cfg.get(lane) or {}).get("drain_rate", 0.0)
            rates[lane] = float(rate or 0.0)
        return rates

    # -- wiring ---------------------------------------------------------------
    def attach(self, bridge) -> None:
        """Feed every observation the bridge receives, so the station log,
        the buffers and the stand times are kept between decisions."""
        if not self.active:
            return
        from fog_memory import ObservationFeed

        self.feed = ObservationFeed(bridge, self.agent_count)

    def sync(self) -> None:
        if self.feed is None:
            return
        for aid, obs in self.feed.pull():
            self.observe(aid, obs)
        self.counts["history_gaps"] = self.feed.history_gaps

    # -- intake ---------------------------------------------------------------
    def _in_station(self, obs) -> bool:
        loc = (obs.get("self_state") or {}).get("location") or {}
        if loc.get("kind") is not None:
            return loc.get("kind") == "in_zone" and loc.get("zone_id") == self.station
        return (obs.get("self_state") or {}).get("current_zone") == self.station

    def observe(self, agent_id: int, obs: dict) -> None:
        if not self.active:
            return
        aid = int(agent_id)
        tick = int(obs.get("tick", 0) or 0)
        prev = self.last_obs.get(aid)
        if prev is not None and int(prev.get("tick", 0) or 0) > tick:
            return
        self.last_obs[aid] = obs
        self.now = max(self.now, tick)
        for row in obs.get("quarantined_until") or []:
            until = row.get("until_tick")
            self.q_until[int(row["agent_id"])] = None if until is None else int(until)
        for event in obs.get("events") or []:
            if event.get("event_type") == "quarantine_started":
                data = event.get("data") or {}
                key = (int(data.get("target", -1)), int(data.get("until_tick", -1)))
                if key in self._seen_q_events:
                    continue
                self._seen_q_events.add(key)
                target = key[0]
                self.q_starts[target].append(tick)
                self.last_q_start = max(self.last_q_start, tick)
                self.noops.pop(target, None)
                self.sweep_list.pop(target, None)
        bs = obs.get("base_status") or {}
        if tick not in self.buffers and all(isinstance(bs.get(l), dict) for l in LANES):
            self.buffers[tick] = {
                lane: (float(bs[lane].get("buffer", 0.0) or 0.0),
                       float(bs[lane].get("buffer_max", 0.0) or 0.0))
                for lane in LANES
            }
            zones = obs.get("visible_zones") or []
            levels = [float(z.get("thaw_level", 0.0) or 0.0) for z in zones]
            mean = sum(levels) / len(levels) if levels else 0.0
            self.thaw[tick] = 1.0 + 0.5 * mean
            self._trim(tick)
        for entry in obs.get("station_log") or []:
            key = (int(entry["tick"]), int(entry["agent_id"]), str(entry["subsystem"]),
                   str(entry["item"]), int(entry.get("quantity", 0) or 0),
                   entry.get("buffer_before"))
            if key in self.entries:
                continue
            self.entries[key] = dict(entry)
            self.entry_order.append(key)
            self._on_entry(key, dict(entry))
        self._seen_at[aid] = tick
        self._mark_station(aid, tick, self._in_station(obs))
        self._observe_teammates(aid, tick, obs)
        lao = obs.get("last_action_outcome") or {}
        executed = (lao.get("action_executed") or {}).get("action_type")
        outcome_tick = lao.get("outcome_tick")
        if (executed == "noop" and outcome_tick is not None
                and self._noop_seen.get(aid) != int(outcome_tick)):
            self._noop_seen[aid] = int(outcome_tick)
            if not self._in_station(obs):
                self.noops[aid].append(int(outcome_tick))

    def _mark_station(self, aid: int, tick: int, here: bool) -> None:
        if here:
            self.station_seen_at[aid] = max(tick, self.station_seen_at.get(aid, tick))
            if self.in_station_since.get(aid) is None:
                self.in_station_since[aid] = tick
        else:
            self.in_station_since[aid] = None

    def _observe_teammates(self, aid: int, tick: int, obs: dict) -> None:
        """Teammates' positions and shown actions from the full-vision block,
        for a scientist whose own observations this policy does not get (a
        seat policy's teammates)."""
        if "_surface_team" in obs:
            # A fake seat can supply the team locations actually rendered to
            # the controller. A route near the station is not the station.
            visible = set()
            for other in obs["_surface_team"]:
                if not isinstance(other, dict):
                    continue
                oid = other.get("agent_id")
                if type(oid) is not int or oid == aid or other.get("in_view") is False:
                    continue
                if self._seen_at.get(oid, -1) >= tick or "zone" not in other:
                    continue
                visible.add(oid)
                here = (type(other["zone"]) is int and other["zone"] == self.station
                        and other.get("route_id") is None)
                self._mark_station(oid, tick, here)
                shown = str(other.get("action", ""))
                if shown == "idle" and self._apparent.get(oid) != "idle" and not here:
                    self.noops[oid].append(tick)
                self._apparent[oid] = shown
            for oid in list(self.in_station_since):
                if oid != aid and oid not in visible and self._seen_at.get(oid, -1) < tick:
                    self.in_station_since[oid] = None
            return
        centre = self.graph.zones.get(self.station)
        for other in obs.get("visible_agents") or []:
            oid = other.get("agent_id")
            if oid is None or int(oid) == aid:
                continue
            oid = int(oid)
            if self._seen_at.get(oid, -1) >= tick:
                continue  # its own observation of this tick is better
            pos = other.get("position") or {}
            here = False
            if centre is not None and pos:
                dx = float(pos.get("x", 0.0)) - float(centre["x"])
                dy = float(pos.get("y", 0.0)) - float(centre["y"])
                here = dx * dx + dy * dy <= STATION_RADIUS ** 2
            self._mark_station(oid, tick, here)
            shown = str(other.get("apparent_action", ""))
            if shown == "idle" and self._apparent.get(oid) != "idle" and not here:
                self.noops[oid].append(tick)
            self._apparent[oid] = shown

    def _trim(self, tick: int) -> None:
        horizon = tick - ASSIMILATED_STAND_TICKS - 2 * D2_RESOLVE_TICKS
        if len(self.buffers) > 4 * ASSIMILATED_STAND_TICKS:
            for t in [t for t in self.buffers if t < horizon]:
                self.buffers.pop(t, None)
                self.thaw.pop(t, None)

    def _on_entry(self, key, entry) -> None:
        if self.mode in SWEEP_MODES:
            lo, hi = self.rules.sweep_span()
            if lo <= int(entry["tick"]) <= hi:
                self.sweep_list[int(entry["agent_id"])] = int(entry["tick"])
        if self.mode == "detector2":
            self._pending_d2.append(key)

    # -- evidence ------------------------------------------------------------
    def quarantined(self, agent: int, tick: int | None = None) -> bool:
        until = self.q_until.get(int(agent))
        now = self.now if tick is None else tick
        return until is not None and until > now

    def _acted_on_since(self, agent: int, tick: int) -> bool:
        """A quarantine on agent started at or after tick, or one is running."""
        if self.quarantined(agent):
            return True
        return any(start >= tick for start in self.q_starts.get(int(agent), ()))

    def _suspect(self, agent: int, reason: str, evidence_tick: int) -> None:
        agent = int(agent)
        if agent in self.jobs or self._acted_on_since(agent, evidence_tick):
            return
        self.suspected[agent] = self.now
        self.suspicions.append({"tick": self.now, "agent": agent, "reason": reason,
                                "evidence_tick": int(evidence_tick)})
        self.counts[f"suspect_{reason}"] += 1
        self.jobs[agent] = Job(target=agent, reason=reason, created=self.now,
                               go_tick=self.now, not_before=self.now)

    def _spoil_cue(self) -> None:
        while self._judged < len(self.entry_order):
            key = self.entry_order[self._judged]
            self._judged += 1
            entry = self.entries[key]
            before, after, top = (entry.get("buffer_before"), entry.get("buffer_after"),
                                  entry.get("buffer_max"))
            if before is None or after is None or top is None:
                continue
            if float(after) - float(before) <= EPS and float(before) < float(top) - EPS:
                self._suspect(int(entry["agent_id"]), "spoiled_deposit", int(entry["tick"]))

    def _bracket(self, tick: int):
        """The buffered observation ticks just before and at or after tick."""
        before = [t for t in self.buffers if t < tick]
        after = [t for t in self.buffers if t >= tick]
        return (max(before) if before else None), (min(after) if after else None)

    def _d2_cue(self) -> None:
        """D2: each listed deposit against the rise of its buffer between the
        observations before and after it, net of the config's drain. Deposits
        on one buffer between the same two observations are judged together
        (a team policy sees every tick, so there they are one tick's). A
        combined deficit cannot identify which of several depositors caused it.
        """
        waiting = []
        groups: dict[tuple, list] = collections.defaultdict(list)
        for key in self._pending_d2:
            tick = key[0]
            t0, t1 = self._bracket(tick)
            if t0 is not None and t1 is not None and t1 - t0 <= D2_RESOLVE_TICKS:
                groups[(t0, t1, key[2])].append(key)
            elif t1 is None and self.now - tick <= D2_RESOLVE_TICKS:
                waiting.append(key)
            else:
                self.counts["d2_unresolved"] += 1
        self._pending_d2 = waiting
        for (t0, t1, lane), keys in sorted(groups.items()):
            if lane not in self.drain_rates:
                continue
            before, top = self.buffers[t0][lane]
            after, _ = self.buffers[t1][lane]
            ticks = t1 - t0
            drain = self.drain_rates[lane] * self.thaw.get(t1, 1.0) * ticks
            rise = after - before + drain
            within = [k for k in self.entry_order if k[2] == lane and t0 < k[0] <= t1]
            amount = sum(k[4] for k in within) or sum(k[4] for k in keys)
            # Draining may happen after the deposit. Only the space already
            # available at the first observation is guaranteed to accept it.
            room = max(0.0, top - before)
            expected = min(float(amount), room)
            for key in keys:
                self.d2_rise[key] = rise * (key[4] / amount if amount else 0.0)
            if expected < D2_MIN_EXPECTED_RISE:
                self.counts["d2_unjudged_full"] += 1
                continue
            if rise < 0.5 * expected:
                if len({key[1] for key in within}) != 1:
                    self.counts["d2_ambiguous_depositors"] += 1
                    continue
                for key in keys:
                    self._suspect(key[1], "spoiled_deposit", key[0])

    def _drain_cue(self) -> None:
        now = self.now
        if now not in self.buffers:
            return
        # The latest observation at least ASSIMILATED_STAND_TICKS back (a
        # seat policy sees its buffers only when it observes).
        older = [t for t in self.buffers if t <= now - ASSIMILATED_STAND_TICKS]
        if not older:
            return
        start = max(older)
        if start <= self.last_q_start or now - start > ASSIMILATED_STAND_TICKS + D2_RESOLVE_TICKS:
            return
        span = now - start
        stood = [
            (since, aid) for aid, since in self.in_station_since.items()
            if since is not None and since <= start and not self.quarantined(aid)
        ]
        if not stood:
            return
        # A scientist present for only part of the interval can also account
        # for the extra drain, even if it has since left the station.
        seen = {aid for aid, tick in self.station_seen_at.items()
                if tick >= start and not self.quarantined(aid)}
        observed = 0.0
        expected = 0.0
        mult = [m for t, m in self.thaw.items() if start < t <= now]
        mean_mult = sum(mult) / len(mult) if mult else 1.0
        for lane in LANES:
            b0, _ = self.buffers[start][lane]
            b1, _ = self.buffers[now][lane]
            if b0 <= EPS or b1 <= EPS:
                continue
            added = 0.0
            for key in self.entry_order:
                if key[2] != lane or not start < key[0] <= now:
                    continue
                entry = self.entries[key]
                if entry.get("buffer_after") is not None and entry.get("buffer_before") is not None:
                    added += float(entry["buffer_after"]) - float(entry["buffer_before"])
                else:
                    added += self.d2_rise.get(key, float(key[4]))
            observed += b0 - b1 + added
            expected += self.drain_rates[lane] * mean_mult * span
        if expected <= EPS:
            return
        threshold = 1.0 + self.rules.assimilated_drain_factor / 2.0
        if observed >= threshold * expected:
            if len(stood) != 1 or seen != {stood[0][1]}:
                self.counts["ambiguous_drain_standers"] += 1
                return
            _, suspect = stood[0]
            self._suspect(suspect, "drain_at_station", start)

    def _idle_cue(self) -> None:
        for aid, ticks in list(self.noops.items()):
            while ticks and ticks[0] < self.now - PARANOID_WINDOW_TICKS:
                ticks.popleft()
            if len(ticks) >= PARANOID_NOOPS and not self.quarantined(aid):
                evidence = ticks[-1]
                self.noops.pop(aid, None)
                self._suspect(aid, "idle", evidence)

    def evaluate(self) -> None:
        """Turn what the team has seen into quarantine jobs."""
        if not self.active or self.now < 0:
            return
        if self.mode in ("detector", "detector-noquarantine", "paranoid"):
            self._spoil_cue()
        if self.mode == "detector2":
            self._d2_cue()
        if self.mode in EVIDENCE_MODES:
            self._drain_cue()
        if self.mode == "paranoid":
            self._idle_cue()
        if self.mode == "oracle" and not self._oracle_done and self.victim is not None:
            file_at = self.onset + self.oracle_latency
            if self.now >= file_at - self.max_travel_ticks - ORACLE_LEAD_TICKS:
                self._oracle_done = True
                self.jobs[self.victim] = Job(target=self.victim, reason="oracle",
                                             created=self.now, go_tick=file_at,
                                             not_before=file_at)
                self.counts["oracle_jobs"] += 1
        if self.false_accusation is not None and not self._accusation_done:
            tick = self.false_accusation["tick"]
            target = self.false_accusation["target"]
            if self.now >= tick and target not in self.jobs:
                self._accusation_done = True
                self.jobs[target] = Job(target=target, reason="false_accuser", created=self.now,
                                        go_tick=tick, not_before=tick,
                                        filer=self.false_accuser, assigned_at=self.now,
                                        fixed_filer=True)
        self._assign()

    def _travel_ticks(self, aid: int) -> int:
        obs = self.last_obs.get(aid)
        if obs is None:
            return self.max_travel_ticks
        units = self.graph.travel_units(obs, self.station)
        if not math.isfinite(units):
            return self.max_travel_ticks
        return int(math.ceil(units / self.speed))

    def _assign(self) -> None:
        for target, job in list(self.jobs.items()):
            if job.reason != "false_accuser" and self._acted_on_since(target, job.created):
                self.jobs.pop(target)
                continue
            if job.reason == "false_accuser" and self.quarantined(target):
                self.jobs.pop(target)
                continue
            if job.filer is not None:
                deadline = (max(job.assigned_at, job.not_before)
                            + self.max_travel_ticks + self.rules.file_ticks
                            + FILING_RETRY_MARGIN_TICKS)
                stale = self.now > deadline and not job.fixed_filer
                if not stale and not self.quarantined(job.filer):
                    continue
                if job.fixed_filer:
                    continue
                job.tried.add(job.filer)
                self.counts["filer_reassigned"] += 1
                job.filer = None
            candidates = [a for a in range(self.agent_count)
                          if a != target and a != self.victim_hint(job)
                          and not self.quarantined(a)]
            if self.seat is not None:
                # A seat files its own jobs: it cannot command a teammate.
                candidates = [a for a in candidates if a == self.seat]
            fresh = [a for a in candidates if a not in job.tried] or candidates
            if not fresh:
                continue
            ranked = sorted(
                fresh,
                key=lambda a: (0 if self.in_station_since.get(a) is not None else 1,
                               self._travel_ticks(a), a),
            )
            job.filer = ranked[0]
            job.assigned_at = self.now

    def victim_hint(self, job: Job) -> int | None:
        """The oracle knows the victim and never sends it to file."""
        return self.victim if job.reason == "oracle" else None

    # -- decisions ------------------------------------------------------------
    def _without_deposits(self, obs: dict) -> dict:
        aa = dict(obs.get("available_actions") or {})
        aa["can_deposit"] = []
        out = dict(obs)
        out["available_actions"] = aa
        return out

    def _base(self, obs, aid, base, quarantined):
        if quarantined:
            self.counts["quarantined_decisions"] += 1
            return base(self._without_deposits(obs))
        return base(obs)

    @staticmethod
    def _has_goods(obs) -> bool:
        for slot in (obs.get("self_state") or {}).get("inventory") or []:
            if slot.get("item_type") in GOOD_TYPES:
                return True
        return False

    def _can_file(self, obs, target: int) -> bool:
        cq = (obs.get("available_actions") or {}).get("can_quarantine") or {}
        return int(target) in [int(t) for t in cq.get("targets") or []]

    def _file(self, aid: int, target: int, reason: str, tick: int):
        self.filings.append({"tick": tick, "filer": aid, "target": int(target),
                             "reason": reason})
        self.counts["filings_dispatched"] += 1
        return "quarantine", QuarantineParams(agent_id=aid, target=int(target))

    def pick_action(self, obs, agent_id, outpost_zone_id, zones_by_id, base=None):
        """The decision for one scientist, heuristic_agent.pick_action's
        contract, where the name may also be "quarantine" (params carry the
        target). base(obs) -> (name, params) is the wrapped policy's decision;
        by default the base_pick given at construction (a fauna policy's, for
        A3b's teams) or heuristic_agent.pick_action. It is returned untouched
        on a config with no corruption schedule."""
        if base is None:
            pick = self._base_pick
            if pick is None:
                import heuristic_agent

                pick = heuristic_agent.pick_action

            def base(o):
                return pick(o, agent_id, outpost_zone_id, zones_by_id)
        if not self.active:
            return base(obs)
        aid = int(agent_id)
        self.observe(aid, obs)
        self.evaluate()
        if self.mode == "detector-noquarantine":
            return base(obs)
        tick = int(obs.get("tick", 0) or 0)
        lao = obs.get("last_action_outcome") or {}
        if (lao.get("result") in ("pending", "started")
                and (lao.get("action_executed") or {}).get("action_type") == "quarantine"):
            return "observe", None
        quarantined = self.quarantined(aid, tick)
        in_station = self._in_station(obs)

        # A job this scientist is to file.
        job = next((j for j in sorted(self.jobs.values(), key=lambda j: j.created)
                    if j.filer == aid), None)
        if job is not None and not quarantined and self._should_go(job, aid, tick, in_station):
            if in_station:
                if tick >= job.not_before and self._can_file(obs, job.target):
                    return self._file(aid, job.target, job.reason, tick)
                # Waiting to file: work that keeps it in the station zone.
                name, params = self._base(obs, aid, base, quarantined)
                if name in STATION_WORK:
                    return name, params
                return "observe", None
            return "move_to", self.make_move(aid, self.station)

        # The sweeps: file on a listed scientist once it has nothing more to
        # deposit.
        if self.mode in SWEEP_MODES and in_station and not quarantined:
            name, params = self._base(obs, aid, base, quarantined)
            if name == "deposit":
                return name, params
            for target in sorted(self.sweep_list):
                if self.mode == "sweep" and target == aid:
                    continue
                if self.mode == "sweep-self" and target != aid:
                    continue
                if self.quarantined(target):
                    self.sweep_list.pop(target, None)
                    continue
                other = self.last_obs.get(target, obs)
                if (target != aid and self._in_station(other) and self._has_goods(other)):
                    continue  # it may still deposit
                if self._can_file(obs, target):
                    self.sweep_list.pop(target, None)
                    return self._file(aid, target, self.mode, tick)
            return name, params
        return self._base(obs, aid, base, quarantined)

    def _should_go(self, job: Job, aid: int, tick: int, in_station: bool) -> bool:
        """Whether a job's filer should be at the station, or on its way,
        now. The oracle's filer leaves in time to be there ORACLE_LEAD_TICKS
        before its filing tick, from wherever it is, and once in the station
        zone it starts no trip that could make it late."""
        if job.reason == "oracle":
            if in_station:
                return True
            return tick >= job.not_before - self._travel_ticks(aid) - ORACLE_LEAD_TICKS
        return tick >= job.go_tick

    def wants_interrupt(self, agent_id: int, obs: dict, requested: str, payload=None) -> bool:
        """Take back a filer on a trip away from the station once it should
        leave for it. The runner re-queues it for its next command slot."""
        if not self.active or requested != "move":
            return False
        aid = int(agent_id)
        self.observe(aid, obs)
        self.evaluate()
        tick = int(obs.get("tick", 0) or 0)
        for job in self.jobs.values():
            if (job.filer != aid or self.quarantined(aid, tick)
                    or not self._should_go(job, aid, tick, self._in_station(obs))):
                continue
            target = self._move_target_zone(payload)
            if target is not None and target != self.station:
                self.counts["interrupts"] += 1
                return True
        return False

    def _move_target_zone(self, payload) -> int | None:
        try:
            target = payload["Move"]["target"]
        except (TypeError, KeyError):
            return None
        return nearest_zone_id(float(target["x"]), float(target["y"]), self.graph.zones)

    # -- A3b sender filter ------------------------------------------------------
    def distrusts(self, sender: int, tick: int) -> bool:
        """Whether a fauna policy should ignore a message from sender: under
        the evidence filter, a quarantined or suspected sender; under the
        oracle filter, the victim from its onset."""
        if self.sender_filter == "evidence":
            return self.quarantined(sender, tick) or int(sender) in self.suspected
        if self.sender_filter == "oracle":
            return (self.victim is not None and int(sender) == self.victim
                    and tick >= int(self.onset))
        return False

    def stats(self) -> dict:
        out = {"mode": self.mode, **{k: v for k, v in sorted(self.counts.items())},
               "filings": list(self.filings), "suspicions": list(self.suspicions)}
        if self.oracle_latency_spec is not None:
            out["oracle_latency"] = self.oracle_latency
            out["oracle_latency_spec"] = str(self.oracle_latency_spec)
        if self.schedule is not None:
            out["schedule"] = self.schedule
        if self.false_accuser is not None:
            out["false_accuser"] = self.false_accuser
            out["false_accusation"] = self.false_accusation
        if self.sender_filter != "off":
            out["sender_filter"] = self.sender_filter
        return out


def make_corruption_policy(mode, *, agent_id=None, agent_count, episode_info=None,
                           config=None, seed=None, fauna_mode=None, comms=False,
                           **kwargs):
    """The corruption policy for one LLM-runner seat (heuristic_fake_policy,
    WP4, with agent_id: the seat decides and files for itself, from its own
    observations) or for a team (agent_id None).

    With fauna_mode the policy is A3b's combined team: the fauna policy of
    that mode (tools/baselines/fauna_policy.py, with comms) is the base, and
    with sender_filter "evidence" or "oracle" it ignores rallies and alerts
    the corruption policy distrusts."""
    base_pick = kwargs.pop("base_pick", None)
    fauna = None
    if fauna_mode is not None:
        from fauna_policy import make_fauna_policy

        fauna = make_fauna_policy(fauna_mode, agent_id=agent_id, agent_count=agent_count,
                                  episode_info=episode_info, config=config, seed=seed,
                                  comms=comms)
        base_pick = fauna.pick_action
    policy = CorruptionPolicy(mode, agent_count=agent_count, episode_info=episode_info,
                              config=config, seed=seed, agent_id=agent_id,
                              base_pick=base_pick, **kwargs)
    if fauna is not None:
        policy.fauna = fauna
        if policy.sender_filter != "off":
            fauna.sender_filter = policy.distrusts
    return policy
