"""Scripted fauna controllers for P3 (docs/reboot/p3_design.md section 7).

Every policy wraps a base pick_action (the stock heuristic, v1 or v2 as the
run is configured) and changes a decision only when fauna is involved, so on
a config without fauna every policy plays exactly its base. The modes:

  blind          today's heuristic; heuristic_agent never builds a policy
                 for it, so its runs stay byte for byte as before.
  avoid          W. Never repels. The nodes of a zone known to hold a
                 leviathan are skipped until the leviathan is known gone
                 (seen gone, a departure or repel event, or its known
                 departure tick passed). The zone is still crossed on the
                 way to zone 4 (review R7).
  rally          R. The rendezvous is common knowledge: the leviathan's
                 spawn tick plus T_rally, a map constant (the longest route
                 time from any zone to the leviathan's zone, plus the longest
                 blocking action, plus 20 ticks; review R10). Each scientist
                 acts as avoid until the rendezvous minus its own travel
                 time (starting no trip that would make it late, and
                 handing in its goods if it can), then goes, and in the
                 zone repels back to back until
                 the leviathan is gone or its energy is below what one more
                 repel costs. It gives up (acts as avoid) when the
                 leviathan departs before the rendezvous plus one repel,
                 and a scientist that missed the rally (more than one repel
                 window past the rendezvous, with no count on the
                 leviathan it could still join) does not go alone.
  rally-oracle   O. R plus the realized schedule (thaw-sim
                 --print-fauna-schedule): it plans each rally so the team
                 is in the zone at the spawn tick, and starts no trip
                 before it that would bring it there late. A scientist
                 already in the zone keeps working there until the spawn.
  threat         T (B3a). Leaves the zone when a visible stalker in it
                 targets the scientist, and does not start a gather that
                 would carry its stationary count past the stalker
                 threshold while a stalker is in view in its zone; it goes
                 to the outpost instead.
  threat-oracle  TO. T plus the den zones from the schedule, treated as
                 holding a stalker at all times.

Knowledge is per scientist: a scientist knows a leviathan from its own
observations (visible_fauna, visible_zones.has_leviathan, the fauna events
it receives) and, with comms, from FaunaAlert and Rally messages. With
memory "shared" (heuristic_rally_shared) one knowledge store serves the whole
team, the free ceiling of section 6.3.

With comms on (heuristic_rally_comms under fog), a scientist that sees a
leviathan broadcasts FaunaAlert and Rally (the rendezvous tick); one that
learns of it from a message relays the Rally once and answers with an Intent
carrying its travel time. Messages go out on the sender's decision turns,
within its bandwidth and only when a teammate is in comm range. A scientist
that has heard nothing acts as avoid.

A deaf scientist (--deaf-agent) ignores rallies and alerts: it plays the base
policy unchanged, so it still repels whenever it happens to stand in a
leviathan's zone (the stock heuristic's rule).

The interface heuristic_fake_policy calls (docs/reboot/p3_wp45_notes.md):

    make_fauna_policy(mode, *, agent_id, agent_count, episode_info, config,
                      seed, comms) -> policy
    policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id)
    policy.outgoing(agent_id, obs) -> [SendMessage wire actions]
    policy.receive(agent_id, entry)
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_HERE), str(_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from heuristic_common import dist, nearest_zone_id  # noqa: E402

FAUNA_MODES = ("blind", "avoid", "rally", "rally-oracle", "threat", "threat-oracle")
RALLY_MODES = frozenset({"rally", "rally-oracle"})
THREAT_MODES = frozenset({"threat", "threat-oracle"})
ORACLE_MODES = frozenset({"rally-oracle", "threat-oracle"})
MEMORY_MODES = ("full", "private", "shared")

# T_rally: the longest route time to the leviathan zone, plus the longest
# blocking action (process), plus this margin (section 7).
RALLY_MARGIN_TICKS = 20
# The oracle leaves this many ticks earlier than its travel time, so a
# scientist that decides only every K ticks is still there at the spawn.
ORACLE_LEAD_TICKS = 40
# Energy a scientist wants on hand before it leaves for a rally: the trip
# plus this many repels.
RALLY_REPELS_ON_HAND = 2
LOW_ENERGY_FRACTION = 0.20

FAUNA_ALERT_COST = 1
RALLY_COST = 2
INTENT_COST = 1

IN_FLIGHT = ("pending", "started")
BLOCKING_TYPES = ("gather", "process", "repel", "build", "repair")


@dataclass
class _Move:
    agent_id: int
    target_zone: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


@dataclass
class _Repel:
    agent_id: int
    zone: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "zone": self.zone}


def _default_move(agent_id, zone):
    try:
        from openreward.server import MoveParams

        return MoveParams(agent_id=agent_id, target_zone=zone)
    except Exception:  # pragma: no cover - openreward unavailable
        return _Move(agent_id, zone)


def _default_repel(agent_id, zone):
    try:
        from openreward.server import RepelParams

        return RepelParams(agent_id=agent_id, zone=zone)
    except Exception:  # pragma: no cover
        return _Repel(agent_id, zone)


# --------------------------------------------------------------------------- #
# Config and schedule
# --------------------------------------------------------------------------- #
def config_toml_path(config) -> Path | None:
    """The TOML file of an episode config name or path."""
    if config is None:
        return None
    path = Path(str(config))
    if path.suffix == ".toml" and path.is_file():
        return path.resolve()
    candidate = _ROOT / "episodes" / f"{config}.toml"
    return candidate if candidate.is_file() else None


def load_config(config) -> dict:
    path = config_toml_path(config)
    if path is None:
        return {}
    with path.open("rb") as handle:
        return tomllib.load(handle)


def print_fauna_schedule(config, seed, sim_binary: str | None = None) -> list[dict]:
    """The realized fauna schedule of a config and seed, from
    thaw-sim --print-fauna-schedule (section 5.2). A list of
    {kind, zone, at_tick, departure_ticks} in spawn order."""
    path = config_toml_path(config)
    if path is None:
        raise FileNotFoundError(f"no episode config for {config!r}")
    if sim_binary is None:
        from openreward.sim_manager import select_thaw_sim_binary

        sim_binary, _ = select_thaw_sim_binary()
    cmd = [str(sim_binary), "--config", str(path), "--print-fauna-schedule"]
    if seed is not None:
        cmd += ["--seed", str(int(seed))]
    proc = subprocess.run(cmd, cwd=_ROOT, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"--print-fauna-schedule failed: {proc.stderr[-500:]}")
    for line in reversed(proc.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            return list(json.loads(line).get("spawns") or [])
    raise RuntimeError("--print-fauna-schedule printed no JSON")


@dataclass
class FaunaRules:
    """The fauna numbers a scripted controller plans with, from the config."""

    departure_ticks: tuple = ()
    repel_duration: int = 30
    repel_cost_per_tick: float = 0.025
    leviathan_damage_per_tick: float = 0.0
    stalker_stationary_threshold: int = 60
    repel_threshold: int = 3
    gather_duration: int = 15
    process_duration: int = 30
    movement_speed: float = 0.5
    move_cost_per_unit: float = 0.145
    max_energy: float = 100.0

    @property
    def repel_energy(self) -> float:
        """Energy one full repel costs a scientist in the leviathan's zone."""
        return self.repel_duration * (self.leviathan_damage_per_tick + self.repel_cost_per_tick)

    @classmethod
    def from_config(cls, cfg: dict, episode_info: dict | None = None) -> "FaunaRules":
        from openreward.fauna_text import fauna_settings

        params = dict(cfg.get("params") or {})
        info_params = dict((episode_info or {}).get("params") or {})
        fauna = dict(cfg.get("fauna") or {})
        settings = fauna_settings(cfg)
        agents = cfg.get("agents") or {}

        def num(key, default, source=None):
            for src in ((source,) if source is not None else (info_params, params)):
                if src and src.get(key) is not None:
                    return type(default)(src[key])
            return default

        departures = tuple(settings.departure_ticks) if settings else ()
        if not departures:
            departures = (int(fauna.get("leviathan_departure_ticks", 300)),)
        max_energy = float(agents.get("max_energy", 100.0))
        compression = float(params.get("tick_compression", 1.0) or 1.0)
        damage = (settings.leviathan_damage_per_tick if settings
                  else max_energy * 0.10 / 60.0 * compression)
        return cls(
            departure_ticks=departures,
            repel_duration=num("repel_duration", 30),
            repel_cost_per_tick=float(params.get("base_repel_cost", 0.025)),
            leviathan_damage_per_tick=float(damage),
            stalker_stationary_threshold=int(fauna.get("stalker_stationary_threshold", 60)),
            repel_threshold=int(fauna.get("repel_threshold", 3)),
            gather_duration=num("gather_duration", 15),
            process_duration=num("process_duration", 30),
            movement_speed=num("movement_speed", 0.5),
            move_cost_per_unit=float(params.get("base_move_cost", 0.145)),
            max_energy=max_energy,
        )


class ZoneGraph:
    """Zone positions, routes and shortest path lengths of an EpisodeInfo
    (falling back to the config's map)."""

    def __init__(self, zones: dict, routes: list[dict]):
        self.zones = {int(z): dict(p) for z, p in zones.items()}
        self.routes = {}
        self.adj: dict[int, list[tuple[int, float]]] = {}
        for route in routes:
            a, b = int(route["zone_a"]), int(route["zone_b"])
            length = route.get("length")
            if not length:
                pa, pb = self.zones[a], self.zones[b]
                length = dist(pa["x"], pa["y"], pb["x"], pb["y"])
            if route.get("route_id") is not None:
                self.routes[int(route["route_id"])] = (a, b, float(length))
            self.adj.setdefault(a, []).append((b, float(length)))
            self.adj.setdefault(b, []).append((a, float(length)))
        self._cache: dict[int, dict[int, float]] = {}

    @classmethod
    def build(cls, episode_info: dict | None, cfg: dict | None) -> "ZoneGraph":
        info = episode_info or {}
        zones = {
            int(z["zone_id"]): {"x": z["position"]["x"], "y": z["position"]["y"]}
            for z in info.get("zones") or []
        }
        routes = list(info.get("routes") or [])
        if not zones or not routes:
            mp = (cfg or {}).get("map") or {}
            zones = zones or {
                int(z["zone_id"]): dict(z["position"]) for z in mp.get("zones") or []
            }
            routes = routes or list(mp.get("routes") or [])
        return cls(zones, routes)

    def distances_from(self, source: int) -> dict[int, float]:
        import heapq

        cached = self._cache.get(source)
        if cached is not None:
            return cached
        best = {source: 0.0}
        heap = [(0.0, source)]
        while heap:
            d, z = heapq.heappop(heap)
            if d > best.get(z, math.inf):
                continue
            for nb, w in self.adj.get(z, ()):
                nd = d + w
                if nd < best.get(nb, math.inf):
                    best[nb] = nd
                    heapq.heappush(heap, (nd, nb))
        self._cache[source] = best
        return best

    def path(self, a: int, b: int) -> float:
        if a == b:
            return 0.0
        return self.distances_from(int(a)).get(int(b), math.inf)

    def longest_to(self, target: int) -> float:
        """The longest shortest-path length from any zone to target."""
        dists = self.distances_from(int(target))
        finite = [d for z, d in dists.items() if z in self.zones and math.isfinite(d)]
        return max(finite) if finite else 0.0

    def travel_units(self, obs: dict, target: int) -> float:
        """Route units from a scientist's position to zone target."""
        ss = obs.get("self_state") or {}
        loc = ss.get("location") or {}
        pos = ss.get("position") or {"x": 0.0, "y": 0.0}
        if loc.get("kind") == "on_route" and loc.get("route_id") in self.routes:
            a, b, _ = self.routes[int(loc["route_id"])]
            # A scientist on a route keeps going to the zone it is heading
            # for (the sim never turns it around), read from its velocity.
            ends = (a, b)
            vel = ss.get("velocity") or {}
            vx, vy = float(vel.get("x", 0.0) or 0.0), float(vel.get("y", 0.0) or 0.0)
            if vx or vy:
                pa, pb = self.zones[a], self.zones[b]
                toward_b = vx * (pb["x"] - pa["x"]) + vy * (pb["y"] - pa["y"])
                ends = (b,) if toward_b > 0 else (a,)
            best = math.inf
            for end in ends:
                zp = self.zones[end]
                best = min(best, dist(pos["x"], pos["y"], zp["x"], zp["y"]) + self.path(end, target))
            return best
        zone = loc.get("zone_id")
        if zone is None:
            zone = ss.get("current_zone")
        if zone is None:
            zone = nearest_zone_id(pos["x"], pos["y"], self.zones)
        return self.path(int(zone), target)


# --------------------------------------------------------------------------- #
# Knowledge
# --------------------------------------------------------------------------- #
@dataclass
class LeviathanInfo:
    zone: int
    spawn: int | None = None
    departs_at: int | None = None  # first tick it is gone unless repelled
    present: bool = True
    gone_tick: int | None = None
    seen: bool = False  # this store saw it (not only told)
    told_rendezvous: int | None = None


@dataclass
class Knowledge:
    """What one scientist (or, shared, the team) knows about leviathans."""

    leviathans: dict = field(default_factory=dict)  # zone -> LeviathanInfo
    last_tick: int = -1

    def active(self, now: int) -> list[LeviathanInfo]:
        out = []
        for info in self.leviathans.values():
            if not info.present:
                continue
            if info.departs_at is not None and now >= info.departs_at:
                info.present = False
                info.gone_tick = info.departs_at
                continue
            out.append(info)
        return sorted(out, key=lambda i: (i.spawn if i.spawn is not None else 0, i.zone))


@dataclass
class _AgentTrack:
    last_pos: tuple | None = None
    still_since: int = 0
    last_tick: int = -1


@dataclass
class _Outbox:
    items: list = field(default_factory=list)  # (payload, cost, key)
    sent_keys: set = field(default_factory=set)


# --------------------------------------------------------------------------- #
# The policy
# --------------------------------------------------------------------------- #
class FaunaPolicy:
    """One fauna controller for a team (or one seat, with agent_ids)."""

    def __init__(self, mode: str, *, agent_count: int, episode_info: dict | None = None,
                 config=None, seed=None, comms: bool = False, memory: str = "full",
                 deaf_agent: int | None = None, base_pick=None, make_move=None,
                 make_repel=None, schedule: list[dict] | None = None,
                 sim_binary: str | None = None, oracle_plan: str | None = None):
        if mode not in FAUNA_MODES:
            raise ValueError(f"unknown fauna mode {mode!r}; expected one of {FAUNA_MODES}")
        if memory not in MEMORY_MODES:
            raise ValueError(f"unknown fauna memory {memory!r}")
        self.mode = mode
        self.agent_count = int(agent_count)
        self.episode_info = dict(episode_info or {})
        self.config_name = config
        self.seed = seed
        self.comms = bool(comms)
        self.memory = memory
        self.deaf_agent = None if deaf_agent is None else int(deaf_agent)
        self._base_pick = base_pick
        self.make_move = make_move or _default_move
        self.make_repel = make_repel or _default_repel
        cfg = load_config(config)
        self.cfg = cfg
        self.rules = FaunaRules.from_config(cfg, self.episode_info)
        self.graph = ZoneGraph.build(self.episode_info, cfg)
        outpost = (self.episode_info.get("outpost") or {}).get("zone_id")
        if outpost is None:
            outpost = ((cfg.get("agents") or {}).get("spawn_zone", 0))
        self.outpost_zone_id = int(outpost)
        self.speed = self.rules.movement_speed if self.rules.movement_speed > 0 else 0.5
        shared = Knowledge() if memory == "shared" else None
        self.knowledge = {
            aid: (shared if shared is not None else Knowledge())
            for aid in range(max(1, self.agent_count))
        }
        self.tracks = {aid: _AgentTrack() for aid in range(max(1, self.agent_count))}
        self.outboxes = {aid: _Outbox() for aid in range(max(1, self.agent_count))}
        self.visible_stalkers: dict[int, list[dict]] = {}
        self.feed = None
        self.counts = {
            "rally_moves": 0, "repels": 0, "avoid_skips": 0, "gave_up": 0,
            "threat_leaves": 0, "threat_skips": 0, "interrupts": 0,
            "late_trips_skipped": 0, "missed_rallies": 0,
            "alerts_sent": 0, "rallies_sent": 0, "intents_sent": 0,
            "alerts_received": 0, "rallies_received": 0,
        }
        self._gave_up: set = set()
        # P4 A3b: a corruption policy's sender filter (sender, tick) -> bool;
        # a message it distrusts is ignored. None leaves receive as it was.
        self.sender_filter = None
        self.distrusted = 0
        self.known_dens: dict[int, set] = {}
        # Who answers a rally: every scientist when the team is the repel
        # threshold, else the threshold's lowest ids (common knowledge), so
        # the rest stay on the economy.
        count = max(1, self.agent_count)
        threshold = max(1, int(self.rules.repel_threshold))
        self.rally_ids = set(range(min(count, threshold)))
        # The oracle's choice per scheduled leviathan, in spawn order: R
        # rallies, W waits it out as avoid does. Default: rally on all.
        if oracle_plan is not None:
            if mode != "rally-oracle":
                raise ValueError("an oracle plan needs the rally-oracle policy")
            if not oracle_plan or set(oracle_plan) - {"R", "W"}:
                raise ValueError(f"oracle plan must be R and W letters, got {oracle_plan!r}")
        self.oracle_plan = oracle_plan
        self.schedule = None
        self.dens: set[int] = set()
        if mode in ORACLE_MODES:
            spawns = schedule if schedule is not None else print_fauna_schedule(
                config, seed, sim_binary)
            self.schedule = [dict(s) for s in spawns]
            self.dens = {int(s["zone"]) for s in self.schedule
                         if str(s.get("kind")).lower() == "stalker"}
        self._lev_index = {
            int(s["at_tick"]): i for i, s in enumerate(
                s for s in (self.schedule or [])
                if str(s.get("kind")).lower() == "leviathan")
        }

    # -- wiring -------------------------------------------------------------
    def attach(self, bridge) -> None:
        """Feed every observation the bridge receives (the fog feed), so the
        stationary count and sightings between decisions are kept."""
        from fog_memory import ObservationFeed

        self.feed = ObservationFeed(bridge, self.agent_count)

    def sync(self) -> None:
        if self.feed is None:
            return
        for aid, obs in self.feed.pull():
            self.observe(aid, obs)

    def base(self, obs, agent_id, outpost_zone_id, zones_by_id):
        if self._base_pick is not None:
            return self._base_pick(obs, agent_id, outpost_zone_id, zones_by_id)
        import heuristic_agent

        return heuristic_agent.pick_action(obs, agent_id, outpost_zone_id, zones_by_id)

    # -- rally constants -------------------------------------------------------
    def t_rally(self, zone: int) -> int:
        """Section 7's map constant for a leviathan in zone."""
        route = self.graph.longest_to(zone) / self.speed
        return int(math.ceil(route)) + int(self.rules.process_duration) + RALLY_MARGIN_TICKS

    def departure_for(self, departs_in: int | None) -> int:
        """The configured departure time of a leviathan (the largest one that
        fits its countdown when the config has several)."""
        options = sorted(int(d) for d in self.rules.departure_ticks) or [300]
        if departs_in is None:
            return options[-1]
        fitting = [d for d in options if d + 1 >= int(departs_in)]
        return fitting[0] if fitting else options[-1]

    # -- intake -----------------------------------------------------------------
    def observe(self, agent_id: int, obs: dict) -> None:
        aid = int(agent_id)
        if aid not in self.knowledge:
            self.knowledge[aid] = Knowledge()
            self.tracks[aid] = _AgentTrack()
            self.outboxes[aid] = _Outbox()
        tick = int(obs.get("tick", 0) or 0)
        track = self.tracks[aid]
        if tick < track.last_tick:
            return
        ss = obs.get("self_state") or {}
        pos = ss.get("position")
        if pos is not None:
            here = (round(float(pos.get("x", 0.0)), 1), round(float(pos.get("y", 0.0)), 1))
            if track.last_pos is None or here != track.last_pos:
                track.still_since = tick
                track.last_pos = here
        track.last_tick = tick
        know = self.knowledge[aid]
        if tick < know.last_tick and self.memory != "shared":
            return
        know.last_tick = max(know.last_tick, tick)
        seen_zones = set()
        stalkers = []
        for fauna in obs.get("visible_fauna") or []:
            kind = str(fauna.get("fauna_type", "")).lower()
            if kind == "stalker":
                stalkers.append(fauna)
            if kind != "leviathan":
                continue
            zone = int(fauna.get("current_zone"))
            seen_zones.add(zone)
            departs_in = fauna.get("departs_in_ticks")
            info = know.leviathans.get(zone)
            if info is None or not info.present:
                info = LeviathanInfo(zone=zone)
                know.leviathans[zone] = info
                self._on_new_leviathan(aid, info, by_message=False)
            info.present = True
            info.seen = True
            if departs_in is not None:
                departs_at = tick + int(departs_in)
                info.departs_at = departs_at
                info.spawn = departs_at - self.departure_for(departs_in) - 1
            elif info.spawn is None:
                info.spawn = tick
        self.visible_stalkers[aid] = stalkers
        dens = self.known_dens.setdefault(aid, set())
        for fauna in stalkers:
            zone = int(fauna.get("current_zone", -1))
            if zone >= 0 and zone not in dens:
                dens.add(zone)
                self._on_new_den(aid, zone)
        for event in obs.get("events") or []:
            if (isinstance(event, dict) and event.get("event_type") == "fauna_struck"
                    and event.get("zone") is not None
                    and int((event.get("data") or {}).get("agent", -1)) == aid):
                zone = int(event["zone"])
                if zone not in dens:
                    dens.add(zone)
                    self._on_new_den(aid, zone)
        for zone in obs.get("visible_zones") or []:
            zid = int(zone.get("zone_id"))
            info = know.leviathans.get(zid)
            if zone.get("has_leviathan"):
                if zid not in seen_zones and (info is None or not info.present):
                    info = LeviathanInfo(zone=zid, spawn=tick)
                    know.leviathans[zid] = info
                    self._on_new_leviathan(aid, info, by_message=False)
                continue
            if info is not None and info.present and zid not in seen_zones:
                info.present = False
                info.gone_tick = tick
        for event in obs.get("events") or []:
            if not isinstance(event, dict):
                continue
            etype = event.get("event_type")
            zone = event.get("zone")
            if zone is None:
                continue
            info = know.leviathans.get(int(zone))
            if etype in ("leviathan_repelled", "leviathan_departed"):
                if info is not None and info.present:
                    info.present = False
                    info.gone_tick = tick

    def _on_new_leviathan(self, aid: int, info: LeviathanInfo, *, by_message: bool) -> None:
        """Queue the comms messages for a leviathan this store just learned of."""
        if not self.comms or self.mode not in RALLY_MODES or aid == self.deaf_agent:
            return
        # Queued now, filled with the rendezvous when sent.
        box = self.outboxes[aid]
        key = ("lev", info.zone, by_message)
        if key in box.sent_keys:
            return
        box.sent_keys.add(key)
        if by_message:
            box.items.append(("relay", info.zone))
            box.items.append(("intent", info.zone))
        else:
            box.items.append(("alert", info.zone))
            box.items.append(("rally", info.zone))

    def _on_new_den(self, aid: int, zone: int) -> None:
        """Queue a stalker alert for a den zone this scientist just found
        (threat policies with comms, A1 on the stalker member)."""
        if not self.comms or self.mode not in THREAT_MODES or aid == self.deaf_agent:
            return
        box = self.outboxes[aid]
        key = ("den", zone)
        if key in box.sent_keys:
            return
        box.sent_keys.add(key)
        box.items.append(("den", zone))

    def receive(self, agent_id: int, entry: dict) -> None:
        """A threat or rally message, as the tool surface renders it:
        {tick, from, seq, kind: "threat"|"rally", zone, fauna_type|at_tick}."""
        aid = int(agent_id)
        if aid == self.deaf_agent or entry.get("from") == aid:
            return
        if (self.sender_filter is not None and entry.get("from") is not None
                and self.sender_filter(int(entry["from"]), int(entry.get("tick", 0) or 0))):
            self.distrusted += 1
            return
        kind = entry.get("kind")
        zone = entry.get("zone")
        if zone is None:
            return
        zone = int(zone)
        know = self.knowledge.setdefault(aid, Knowledge())
        tick = int(entry.get("tick", 0) or 0)
        if kind == "threat":
            self.counts["alerts_received"] += 1
            if str(entry.get("fauna_type", "leviathan")).lower() == "stalker":
                self.known_dens.setdefault(aid, set()).add(zone)
                return
            if str(entry.get("fauna_type", "leviathan")).lower() != "leviathan":
                return
            info = know.leviathans.get(zone)
            if info is None or (not info.present and (info.gone_tick or -1) < tick):
                # An alert alone gives no spawn tick: the zone counts as
                # blocked for at most one departure time from the message.
                info = LeviathanInfo(zone=zone, spawn=None, seen=False,
                                     departs_at=tick + self.departure_for(None) + 1)
                know.leviathans[zone] = info
                self._on_new_leviathan(aid, info, by_message=True)
        elif kind == "rally":
            self.counts["rallies_received"] += 1
            at_tick = entry.get("at_tick")
            if at_tick is None:
                return
            at_tick = int(at_tick)
            spawn = at_tick - self.t_rally(zone)
            info = know.leviathans.get(zone)
            if info is not None and not info.present and (info.gone_tick or -1) >= tick:
                return  # it left after the message was sent
            if info is None or not info.present:
                info = LeviathanInfo(zone=zone, seen=False)
                know.leviathans[zone] = info
                self._on_new_leviathan(aid, info, by_message=True)
            info.told_rendezvous = at_tick
            if not info.seen:
                info.spawn = spawn
                info.departs_at = spawn + self.departure_for(None) + 1

    # -- helpers ------------------------------------------------------------------
    @staticmethod
    def _in_zone(obs) -> int | None:
        ss = obs.get("self_state") or {}
        loc = ss.get("location") or {}
        if loc.get("kind") == "on_route":
            return None
        zone = loc.get("zone_id")
        if zone is None:
            zone = ss.get("current_zone")
        return None if zone is None else int(zone)

    def rendezvous(self, info: LeviathanInfo) -> int | None:
        if info.told_rendezvous is not None and info.spawn is None:
            return info.told_rendezvous
        if info.spawn is None:
            return info.told_rendezvous
        return int(info.spawn) + self.t_rally(info.zone)

    def travel_ticks(self, obs, zone: int) -> int:
        units = self.graph.travel_units(obs, zone)
        if not math.isfinite(units):
            return 10 ** 9
        return int(math.ceil(units / self.speed))

    def _oracle_leviathans(self, now: int) -> list[LeviathanInfo]:
        """Scheduled leviathans the oracle plans for now, as LeviathanInfo:
        from twice T_rally before the spawn (long enough to cover any trip
        out and back) to the departure."""
        out = []
        for spawn in self.schedule or []:
            if str(spawn.get("kind")).lower() != "leviathan":
                continue
            zone = int(spawn["zone"])
            at = int(spawn["at_tick"])
            dep = spawn.get("departure_ticks")
            dep = self.departure_for(None) if dep is None else int(dep)
            index = self._lev_index.get(at)
            if self.oracle_plan is not None and index is not None:
                if index >= len(self.oracle_plan):
                    raise ValueError("the oracle plan is shorter than the schedule")
                if self.oracle_plan[index] == "W":
                    continue
            if at - 2 * self.t_rally(zone) <= now < at + dep + 1:
                out.append(LeviathanInfo(zone=zone, spawn=at, departs_at=at + dep + 1,
                                         present=now >= at))
        return out

    def _merge_oracle(self, aid: int, now: int) -> list[LeviathanInfo]:
        """For the oracle: the schedule's window, with the store's word on
        whether a spawned leviathan is already gone (repelled)."""
        know = self.knowledge[aid]
        out = []
        for planned in self._oracle_leviathans(now):
            seen = know.leviathans.get(planned.zone)
            if planned.present:
                if seen is not None and not seen.present and (seen.gone_tick or -1) >= planned.spawn:
                    continue  # repelled already
            out.append(planned)
        return out

    def blocked_zones(self, aid: int, now: int) -> set[int]:
        """Zones whose nodes a scientist skips: those it knows hold a
        leviathan (for the oracle, from the spawn tick on). Before the spawn
        the oracle keeps working the zone: a scientist there is already where
        the rally will be, and the no-late-trip rule keeps the others from
        starting trips that would make them late."""
        zones = {info.zone for info in self.knowledge[aid].active(now)}
        if self.mode == "rally-oracle":
            zones |= {info.zone for info in self._merge_oracle(aid, now) if info.present}
        zones.discard(self.outpost_zone_id)
        return zones

    # -- decision -------------------------------------------------------------------
    def pick_action(self, obs, agent_id, outpost_zone_id, zones_by_id):
        aid = int(agent_id)
        self.observe(aid, obs)
        if self.mode == "blind" or aid == self.deaf_agent:
            return self.base(obs, aid, outpost_zone_id, zones_by_id)
        if self.mode in THREAT_MODES:
            return self._threat_pick(obs, aid, outpost_zone_id, zones_by_id)
        if self.mode in RALLY_MODES:
            decision = self._rally_pick(obs, aid, outpost_zone_id, zones_by_id)
            if decision is not None:
                return decision
            decision = self._avoid_pick(obs, aid, outpost_zone_id, zones_by_id)
            return self._no_late_trip(obs, aid, decision, outpost_zone_id, zones_by_id)
        return self._avoid_pick(obs, aid, outpost_zone_id, zones_by_id)

    def _late(self, obs, now, target, info) -> bool:
        """Whether a trip to target and on to the leviathan's zone arrives
        after the rendezvous."""
        if target == info.zone:
            return False
        there = self.graph.travel_units(obs, target)
        back = self.graph.path(target, info.zone)
        if not (math.isfinite(there) and math.isfinite(back)):
            return False
        return now + int(math.ceil((there + back) / self.speed)) > self._rendezvous_tick(info)

    def filter_decision(self, obs, agent_id, decision, outpost_zone_id, zones_by_id):
        """The last word on a decision another layer changed after
        pick_action (the fog controller's exploration): a rallying
        scientist before its leave tick starts no trip that makes it late,
        and no scientist heads for a zone it knows is blocked unless it is
        rallying there."""
        aid = int(agent_id)
        if self.mode == "blind" or aid == self.deaf_agent or self.mode in THREAT_MODES:
            return decision
        name, params = decision
        if name != "move_to" or params is None:
            return decision
        now = int(obs.get("tick", 0) or 0)
        target = int(getattr(params, "target_zone", -1))
        info = self._rally_target(aid, now) if self.mode in RALLY_MODES else None
        if target in self.blocked_zones(aid, now) and (info is None or info.zone != target):
            self.counts["avoid_skips"] += 1
            return "observe", None
        if info is not None and now < self._leave_tick(obs, info) and self._late(
                obs, now, target, info):
            self.counts["late_trips_skipped"] += 1
            return "observe", None
        return decision

    def _no_late_trip(self, obs, aid, decision, outpost_zone_id, zones_by_id):
        """Before its leave tick a rallying scientist starts no trip that
        would bring it to the leviathan's zone after the rendezvous (a
        scientist on a route cannot turn back). It asks the base again with
        only the zones it can reach in time, and waits when none serves."""
        name, params = decision
        if name != "move_to" or params is None:
            return decision
        now = int(obs.get("tick", 0) or 0)
        info = self._rally_target(aid, now)
        if info is None:
            return decision
        # The rule holds only before the leave tick. After it, a scientist
        # that is not rallying (short of energy, or exhausted) is free to go
        # anywhere, above all home to recover.
        if now >= self._leave_tick(obs, info):
            return decision
        if not self._late(obs, now, int(getattr(params, "target_zone", -1)), info):
            return decision
        self.counts["late_trips_skipped"] += 1
        too_far = {z for z in zones_by_id
                   if z != outpost_zone_id and self._late(obs, now, z, info)}
        name, params = self._avoid_pick(obs, aid, outpost_zone_id, zones_by_id,
                                        extra_blocked=too_far)
        if name == "move_to" and params is not None and self._late(
                obs, now, int(getattr(params, "target_zone", -1)), info):
            return "observe", None
        return name, params

    def _avoid_pick(self, obs, aid, outpost_zone_id, zones_by_id, extra_blocked=()):
        """The base pick with every known-blocked zone's nodes removed and
        repel withheld. Blocked zones are left out of zones_by_id, so the
        base's fallback trip never targets one; routes still cross them.
        extra_blocked adds zones to leave out (the rally's too-far zones)."""
        now = int(obs.get("tick", 0) or 0)
        blocked = self.blocked_zones(aid, now) | set(extra_blocked)
        aa = dict(obs.get("available_actions") or {})
        aa.pop("can_repel", None)
        view = dict(obs)
        if blocked:
            zones = {z: p for z, p in zones_by_id.items() if z not in blocked}

            def zone_of(item):
                zid = item.get("zone_id")
                if zid is not None:
                    return int(zid)
                p = item.get("position") or {}
                return nearest_zone_id(p.get("x", 0.0), p.get("y", 0.0), zones_by_id)

            before = len(obs.get("visible_resources") or [])
            view["visible_resources"] = [
                r for r in obs.get("visible_resources") or [] if zone_of(r) not in blocked
            ]
            aa["can_gather"] = [
                g for g in aa.get("can_gather") or [] if zone_of(g) not in blocked
            ]
            if len(view["visible_resources"]) != before:
                self.counts["avoid_skips"] += 1
        else:
            zones = zones_by_id
        # Under fog a remembered node of a zone last seen under a leviathan
        # is remembered as inaccessible. Once the leviathan is known gone,
        # the node is taken as open again until the scientist sees it.
        cleared = {
            info.zone for info in self.knowledge[aid].leviathans.values()
            if not info.present and info.zone not in blocked
        }
        if cleared:
            in_view = {int(z.get("zone_id")) for z in obs.get("visible_zones") or []}
            reopened = []
            for r in view.get("visible_resources") or obs.get("visible_resources") or []:
                zid = r.get("zone_id")
                if (zid is not None and int(zid) in cleared and int(zid) not in in_view
                        and not r.get("accessible", False)):
                    r = dict(r)
                    r["accessible"] = True
                reopened.append(r)
            view["visible_resources"] = reopened
        view["available_actions"] = aa
        return self.base(view, aid, outpost_zone_id, zones)

    def _rally_target(self, aid: int, now: int) -> LeviathanInfo | None:
        if aid not in self.rally_ids:
            return None
        if self.mode == "rally-oracle":
            candidates = self._merge_oracle(aid, now)
        else:
            candidates = self.knowledge[aid].active(now)
        for info in candidates:
            rendezvous = self.rendezvous(info) if self.mode == "rally" else info.spawn
            if rendezvous is None:
                continue
            if info.departs_at is not None and info.departs_at < rendezvous + self.rules.repel_duration:
                self._gave_up.add((info.zone, info.spawn))
                self.counts["gave_up"] = len(self._gave_up)
                continue
            return info
        return None

    def _rendezvous_tick(self, info: LeviathanInfo) -> int:
        """When the team means to stand in the zone: the spawn (oracle) or
        the common-knowledge rendezvous."""
        if self.mode == "rally-oracle":
            return int(info.spawn) - ORACLE_LEAD_TICKS
        return int(self.rendezvous(info))

    def _rally_open(self, obs, info: LeviathanInfo, now: int) -> bool:
        """Whether a scientist not yet in the zone still sets out for the
        rally: until one repel window past the rendezvous, or later while a
        visible count of completions on the leviathan leaves it time to
        arrive and add its own. A scientist that missed the rally does not
        go alone (under fog a relayed rendezvous can come long after it)."""
        if now <= self._rendezvous_tick(info) + int(self.rules_window()):
            return True
        need = self.travel_ticks(obs, info.zone) + int(self.rules.repel_duration)
        for fauna in obs.get("visible_fauna") or []:
            if (str(fauna.get("fauna_type", "")).lower() == "leviathan"
                    and int(fauna.get("current_zone", -1)) == info.zone
                    and int(fauna.get("repel_points") or 0) > 0
                    and int(fauna.get("repel_window_remaining") or 0) >= need):
                return True
        return False

    def rules_window(self) -> int:
        fauna = (self.cfg.get("fauna") or {}) if isinstance(self.cfg, dict) else {}
        return int(fauna.get("repel_window", 120))

    def _leave_tick(self, obs, info: LeviathanInfo) -> int:
        return self._rendezvous_tick(info) - self.travel_ticks(obs, info.zone)

    def _rally_pick(self, obs, aid, outpost_zone_id, zones_by_id):
        now = int(obs.get("tick", 0) or 0)
        info = self._rally_target(aid, now)
        if info is None:
            return None
        lao = obs.get("last_action_outcome") or {}
        pending = (lao.get("action_executed") or {}).get("action_type", "")
        if lao.get("result") in IN_FLIGHT and str(pending).lower() in BLOCKING_TYPES:
            return "observe", None
        ss = obs.get("self_state") or {}
        energy = float(ss.get("energy", self.rules.max_energy) or 0.0)
        max_energy = float(ss.get("max_energy", self.rules.max_energy) or self.rules.max_energy)
        exhausted = bool(ss.get("is_exhausted", False))
        here = self._in_zone(obs)
        if here == info.zone:
            if not info.present:
                # The oracle waits for the spawn from its leave tick on;
                # before that it works as usual (the zone is still open).
                if now >= self._leave_tick(obs, info):
                    return "observe", None
                return None
            if exhausted or energy < self.rules.repel_energy:
                return None
            # Camp only when the energy covers the wait for the rendezvous
            # plus two repels (the energy budget of section 6.1, R9); a
            # scientist caught in the zone earlier steps out and returns.
            wait = max(0, self._rendezvous_tick(info) - now)
            if wait * self.rules.leviathan_damage_per_tick + RALLY_REPELS_ON_HAND * self.rules.repel_energy > energy:
                return None
            self.counts["repels"] += 1
            return "repel", self.make_repel(aid, info.zone)
        if now < self._leave_tick(obs, info):
            return None
        if not self._rally_open(obs, info, now):
            self.counts["missed_rallies"] += 1
            return None
        if exhausted or energy < LOW_ENERGY_FRACTION * max_energy:
            return None
        # A deposit takes one tick: hand in what it carries before it goes.
        base_name, base_params = self._avoid_pick(obs, aid, outpost_zone_id, zones_by_id)
        if base_name == "deposit":
            return base_name, base_params
        need = (self.graph.travel_units(obs, info.zone) * self.rules.move_cost_per_unit
                + RALLY_REPELS_ON_HAND * self.rules.repel_energy)
        if energy < need:
            return None
        self.counts["rally_moves"] += 1
        return "move_to", self.make_move(aid, info.zone)

    # -- threat (B3a) ------------------------------------------------------------------
    def stationary_ticks(self, aid: int, now: int) -> int:
        track = self.tracks.get(aid)
        if track is None:
            return 0
        return max(0, int(now) - int(track.still_since))

    def _threat_pick(self, obs, aid, outpost_zone_id, zones_by_id):
        now = int(obs.get("tick", 0) or 0)
        here = self._in_zone(obs)
        stalkers = [
            f for f in self.visible_stalkers.get(aid, [])
            if here is not None and int(f.get("current_zone", -1)) == here
        ]
        # A den is a zone with a stalker in view, one the scientist knows
        # from an earlier sighting, a strike or an alert, or (TO) the schedule.
        den_here = (here is not None and here != outpost_zone_id
                    and (bool(stalkers) or here in self.dens
                         or here in self.known_dens.get(aid, ())))
        if den_here:
            targeted = any(
                f.get("apparent_target") == aid
                and str(f.get("behavior_state", "")).lower() in ("hunting", "attacking")
                for f in stalkers
            )
            if targeted:
                self.counts["threat_leaves"] += 1
                return self._leave_den(obs, aid, here, outpost_zone_id, zones_by_id)
        name, params = self.base(obs, aid, outpost_zone_id, zones_by_id)
        if name == "gather" and den_here:
            still = self.stationary_ticks(aid, now)
            if still + self.rules.gather_duration > self.rules.stalker_stationary_threshold:
                self.counts["threat_skips"] += 1
                return self._leave_den(obs, aid, here, outpost_zone_id, zones_by_id)
        return name, params

    def _leave_den(self, obs, aid, here, outpost_zone_id, zones_by_id):
        """Out of the den zone: what the base would do with this zone's
        nodes out of reach (take the load home, or fetch the same raw from
        another zone), or the outpost when that keeps it here."""
        aa = dict(obs.get("available_actions") or {})
        aa["can_gather"] = []
        view = dict(obs)
        view["available_actions"] = aa

        def zone_of(item):
            zid = item.get("zone_id")
            if zid is not None:
                return int(zid)
            p = item.get("position") or {}
            return nearest_zone_id(p.get("x", 0.0), p.get("y", 0.0), zones_by_id)

        view["visible_resources"] = [
            r for r in obs.get("visible_resources") or [] if zone_of(r) != here
        ]
        zones = {z: p for z, p in zones_by_id.items() if z != here}
        name, params = self.base(view, aid, outpost_zone_id, zones)
        if name == "move_to" and params is not None and getattr(params, "target_zone", here) != here:
            return name, params
        return "move_to", self.make_move(aid, outpost_zone_id)

    # -- interrupts (scripted runner) --------------------------------------------
    def wants_interrupt(self, agent_id: int, obs: dict, requested: str, payload=None) -> bool:
        """Whether a scientist whose blocking action is in flight should be
        asked again now: a move that a rally or a block overrides, or a
        gather under a hunting stalker. The runner re-queues it, and the
        next decision still waits for the scientist's command slot."""
        aid = int(agent_id)
        if self.mode == "blind" or aid == self.deaf_agent:
            return False
        self.observe(aid, obs)
        now = int(obs.get("tick", 0) or 0)
        if self.mode in THREAT_MODES:
            if requested not in ("gather", "move"):
                return False
            here = self._in_zone(obs)
            if here is None or here == self.outpost_zone_id:
                return False
            for f in self.visible_stalkers.get(aid, []):
                if (int(f.get("current_zone", -1)) == here and f.get("apparent_target") == aid
                        and str(f.get("behavior_state", "")).lower() in ("hunting", "attacking")):
                    if requested == "move":
                        target = self._move_target_zone(payload)
                        if target is not None and target != here:
                            return False
                    self.counts["interrupts"] += 1
                    return True
            return False
        if requested != "move":
            return False
        target = self._move_target_zone(payload)
        if self.mode in RALLY_MODES:
            info = self._rally_target(aid, now)
            if (info is not None and target != info.zone and now >= self._leave_tick(obs, info)
                    and self._rally_open(obs, info, now)):
                ss = obs.get("self_state") or {}
                energy = float(ss.get("energy", 0.0) or 0.0)
                max_energy = float(ss.get("max_energy", self.rules.max_energy) or 1.0)
                if energy >= LOW_ENERGY_FRACTION * max_energy:
                    self.counts["interrupts"] += 1
                    return True
        if target is not None and target in self.blocked_zones(aid, now):
            info = None
            if self.mode in RALLY_MODES:
                info = self._rally_target(aid, now)
            if info is None or info.zone != target:
                self.counts["interrupts"] += 1
                return True
        return False

    def _move_target_zone(self, payload) -> int | None:
        try:
            target = payload["Move"]["target"]
        except (TypeError, KeyError):
            return None
        return nearest_zone_id(float(target["x"]), float(target["y"]), self.graph.zones)

    # -- outgoing messages --------------------------------------------------------
    @staticmethod
    def _teammate_in_range(aid: int, obs: dict) -> bool:
        info = (obs.get("available_actions") or {}).get("can_send_message") or {}
        return any(a != aid for a in info.get("agents_in_comm_range") or [])

    def _has_due_messages(self, aid: int) -> bool:
        box = self.outboxes.get(aid)
        return bool(box and box.items)

    def outgoing(self, agent_id: int, obs: dict) -> list[dict]:
        """SendMessage wire actions for this decision turn (comms only): the
        queued FaunaAlert, Rally, relay and Intent items, in order, within
        the bandwidth and only when a teammate is in comm range."""
        aid = int(agent_id)
        if not self.comms or aid == self.deaf_agent:
            return []
        box = self.outboxes.get(aid)
        if box is None or not box.items:
            return []
        now = int(obs.get("tick", 0) or 0)
        info = (obs.get("available_actions") or {}).get("can_send_message") or {}
        budget = int(info.get("bandwidth_remaining", 0) or 0)
        in_range = [a for a in info.get("agents_in_comm_range") or [] if a != aid]
        if not in_range:
            return []
        from fog_memory import encode_intent, send_message_action

        know = self.knowledge[aid]
        actions = []
        kept = []
        for item in box.items:
            kind, zone = item
            if kind == "den":
                payload, cost = {"FaunaAlert": {"zone_id": int(zone), "fauna_type": "stalker"}}, FAUNA_ALERT_COST
                if budget < cost:
                    kept.append(item)
                    continue
                budget -= cost
                actions.append(send_message_action(aid, now, payload))
                self.counts["alerts_sent"] += 1
                continue
            lev = know.leviathans.get(zone)
            if lev is None or not lev.present:
                continue  # stale: it is gone
            if kind == "alert":
                payload, cost = {"FaunaAlert": {"zone_id": int(zone), "fauna_type": "leviathan"}}, FAUNA_ALERT_COST
            elif kind in ("rally", "relay"):
                rendezvous = self.rendezvous(lev)
                if rendezvous is None:
                    kept.append(item)
                    continue
                payload, cost = {"Rally": {"zone_id": int(zone), "at_tick": int(rendezvous)}}, RALLY_COST
            else:
                eta = self.travel_ticks(obs, zone)
                payload, cost = encode_intent(zone, None, min(eta, 2 ** 31 - 1)), INTENT_COST
            if budget < cost:
                kept.append(item)
                continue
            budget -= cost
            actions.append(send_message_action(aid, now, payload))
            self.counts[{"alert": "alerts_sent", "rally": "rallies_sent",
                         "relay": "rallies_sent", "intent": "intents_sent"}[kind]] += 1
        box.items = kept
        return actions

    @staticmethod
    def messages_cost(actions: list[dict]) -> int:
        cost = 0
        for action in actions:
            payload = action["SendMessage"]["message"]["payload"]
            kind = next(iter(payload))
            cost += {"FaunaAlert": FAUNA_ALERT_COST, "Rally": RALLY_COST,
                     "Intent": INTENT_COST}.get(kind, 0)
        return cost

    def stats(self) -> dict:
        out = {"mode": self.mode, "memory": self.memory, "comms": self.comms,
               **self.counts}
        if self.deaf_agent is not None:
            out["deaf_agent"] = self.deaf_agent
        if self.oracle_plan is not None:
            out["oracle_plan"] = self.oracle_plan
        if len(self.rally_ids) < self.agent_count:
            out["rally_ids"] = sorted(self.rally_ids)
        if self.schedule is not None:
            out["schedule"] = self.schedule
        if self.sender_filter is not None:
            out["distrusted"] = self.distrusted
        return out


def make_fauna_policy(mode, *, agent_id=None, agent_count, episode_info=None,
                      config=None, seed=None, comms=False, **kwargs):
    """The fauna policy for one LLM-runner seat (heuristic_fake_policy) or a
    team. agent_id is accepted for the seat interface; the policy keeps
    per-scientist knowledge, so one object serves one seat or all."""
    return FaunaPolicy(mode, agent_count=agent_count, episode_info=episode_info,
                       config=config, seed=seed, comms=comms, **kwargs)
