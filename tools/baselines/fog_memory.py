"""Memory, exploration and messaging for the scripted controllers under fog.

Spec: docs/reboot/p1_design.md, section 5. Used by heuristic_agent.py through
--fog-memory {off,private,channel,shared}:

  private  heuristic_mem: each scientist remembers only what it saw itself.
           Run on a full-vision config it is the oracle.
  channel  heuristic_comms: heuristic_mem plus the real message channel.
           Sightings and claims go out on the scientist's decision turns,
           alongside its action, within the bandwidth budget.
  shared   heuristic_shared: one team memory fed by every scientist's
           observations every tick, with a free claim table. A diagnostic
           ceiling on what a channel could carry, never a witness.

The memory is fed from every observation the bridge receives (through its
observation listener), every tick, not only on decision ticks. A remembered node's quantity at tick t is predicted as
min(quantity_max, quantity + regen_rate * (t - t_seen)).

The exploration rule wraps the stock pick_action, so with full vision (every
zone seen from tick 0, every node visible) it changes nothing. It is a port of
the P1 probe (tools/probes/p1/fog_probe.py, removed after this reproduced its
results seed for seed; see fab111e4 for the original).

The seeded-mistake teammate (MistakeInjector) is here too: with probability
`rate` per decision turn the named scientist replaces its action by a move to
a uniformly chosen zone other than its current zone and its intended target.
Draws come from random.Random(f"mistake:{seed}") and touch no sim stream.
With the tick schedule the mistake times are drawn per tick from
random.Random(f"mistake-tick:{seed}") instead, so trajectories that diverge
face the same mistake times.
"""

from __future__ import annotations

import collections
import heapq
import math
import random
from dataclasses import dataclass, field

from heuristic_common import (
    GOOD_TYPES,
    LANES,
    RAW_TYPES,
    SUBSYSTEM_TO_RAW,
    dist,
    has_empty_slot,
    inv_items,
    lanes_for_agent,
    nearest_zone_id,
)

FOG_MODES = ("off", "private", "channel", "shared")

# heuristic_comms rules (section 5).
SIGHTING_REPORT_DELTA = 5.0
CLAIM_EXPIRY_SLACK_TICKS = 120
CLAIM_ALTERNATIVE_MIN_QTY = 5.0
SIGHTING_COST = 2
CLAIM_COST = 1

# The pick_action thresholds the exploration trigger mirrors (heuristic_agent
# FULL_ENERGY_FRACTION and the 15-unit outpost radius of its regen step).
FULL_ENERGY_FRACTION = 0.90
OUTPOST_RADIUS = 15.0


# --------------------------------------------------------------------------- #
# Memory
# --------------------------------------------------------------------------- #
@dataclass
class NodeRecord:
    """What one memory knows about one resource node."""

    zone: int
    resource_type: str
    quantity: float
    quantity_max: float
    regen_rate: float
    accessible: bool
    tick: int
    position: dict
    node_id: int | None = None
    # "seen", or ("told", sender, message tick).
    source: object = "seen"

    def predicted(self, now: int) -> float:
        """Last known quantity plus regrowth since, capped at quantity_max.

        A node known only from a message has no published rate or cap, so
        its prediction is the reported quantity."""
        grown = self.quantity + self.regen_rate * max(0, now - self.tick)
        if self.quantity_max > 0:
            return min(self.quantity_max, grown)
        return grown


def node_key(zone, resource_type):
    return (int(zone), str(resource_type))


class SightingMemory:
    """Nodes and zones one memory has seen or been told about.

    Keyed by (zone, resource type): a sighting message carries a position and
    a type but no node id, and no zone holds two nodes of one type."""

    def __init__(self, zones_by_id: dict | None = None):
        self.zones_by_id = dict(zones_by_id or {})
        self.nodes: dict[tuple, NodeRecord] = {}
        self.zones_seen: set[int] = set()
        self.first_seen: dict[tuple, int] = {}

    def _zone_of(self, resource) -> int | None:
        zone = resource.get("zone_id")
        if zone is not None:
            return int(zone)
        pos = resource.get("position") or {}
        if not self.zones_by_id or "x" not in pos:
            return None
        return nearest_zone_id(pos["x"], pos["y"], self.zones_by_id)

    def observe(self, obs: dict) -> None:
        """Fold one observation of this memory's scientist(s) into it."""
        tick = int(obs.get("tick", 0) or 0)
        for zone in obs.get("visible_zones") or []:
            self.zones_seen.add(int(zone["zone_id"]))
        for res in obs.get("visible_resources") or []:
            zone = self._zone_of(res)
            if zone is None:
                continue
            key = node_key(zone, res["resource_type"])
            old = self.nodes.get(key)
            if old is not None and old.tick > tick:
                continue
            self.first_seen.setdefault(key, tick)
            self.nodes[key] = NodeRecord(
                zone=zone,
                resource_type=res["resource_type"],
                quantity=float(res.get("estimated_quantity", 0.0) or 0.0),
                quantity_max=float(res.get("quantity_max") or 0.0),
                regen_rate=float(res.get("regen_rate") or 0.0),
                accessible=bool(res.get("accessible", False)),
                tick=tick,
                position=dict(res["position"]),
                node_id=res.get("node_id"),
                source="seen",
            )

    def tell(self, *, zone: int, resource_type: str, quantity: float,
             tick: int, sender: int, position: dict | None = None) -> bool:
        """Apply a sighting from a teammate. It overwrites the entry only if
        its tick is newer. The published cap and rate, the node id and the
        accessibility of a node this memory has seen are kept. Returns True
        when the memory changed."""
        key = node_key(zone, resource_type)
        old = self.nodes.get(key)
        if old is not None and old.tick >= tick:
            return False
        if position is None:
            zp = self.zones_by_id.get(int(zone), {"x": 0.0, "y": 0.0})
            position = {"x": zp["x"], "y": zp["y"]}
        self.first_seen.setdefault(key, tick)
        self.nodes[key] = NodeRecord(
            zone=int(zone),
            resource_type=resource_type,
            quantity=float(quantity),
            quantity_max=old.quantity_max if old else 0.0,
            regen_rate=old.regen_rate if old else 0.0,
            # FogController.outgoing reports only accessible nodes.
            accessible=old.accessible if old else True,
            tick=int(tick),
            position=old.position if old else dict(position),
            node_id=old.node_id if old else None,
            source=("told", int(sender), int(tick)),
        )
        return True

    def known_resources(self, now: int, exclude_node_ids=()) -> list[dict]:
        """Remembered nodes in the visible_resources shape, with predicted
        quantities, leaving out nodes whose id is in exclude_node_ids."""
        excluded = set(exclude_node_ids)
        out = []
        for key in sorted(self.nodes):
            rec = self.nodes[key]
            if rec.node_id is not None and rec.node_id in excluded:
                continue
            out.append({
                "node_id": rec.node_id if rec.node_id is not None else f"z{rec.zone}:{rec.resource_type}",
                "position": dict(rec.position),
                "resource_type": rec.resource_type,
                "estimated_quantity": rec.predicted(now),
                "accessible": rec.accessible,
                "zone_id": rec.zone,
            })
        return out


# --------------------------------------------------------------------------- #
# Route graph and frontier
# --------------------------------------------------------------------------- #
class RouteGraph:
    """Shortest path distances on the zone graph of an EpisodeInfo."""

    def __init__(self, zones: dict, routes: list[dict]):
        self.adj: dict[int, list[tuple[int, float]]] = {}
        for route in routes:
            a, b = int(route["zone_a"]), int(route["zone_b"])
            length = route.get("length")
            if not length:
                pa, pb = zones[a], zones[b]
                length = dist(pa["x"], pa["y"], pb["x"], pb["y"])
            self.adj.setdefault(a, []).append((b, float(length)))
            self.adj.setdefault(b, []).append((a, float(length)))
        self._cache: dict[int, dict[int, float]] = {}

    @classmethod
    def from_episode_info(cls, info: dict) -> "RouteGraph":
        zones = {
            int(z["zone_id"]): {"x": z["position"]["x"], "y": z["position"]["y"]}
            for z in info.get("zones", [])
        }
        return cls(zones, info.get("routes", []))

    def distances_from(self, source: int) -> dict[int, float]:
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

    def path_dist(self, a: int, b: int) -> float:
        if a == b:
            return 0.0
        return self.distances_from(a).get(b, 1e18)


def frontier_zones(zones_by_id, zones_seen, outpost_zone_id) -> list[int]:
    """Zones never in view, the outpost excluded."""
    return [z for z in zones_by_id if z not in zones_seen and z != outpost_zone_id]


def choose_frontier(frontier, current_zone, agent_id, graph: RouteGraph):
    """The frontier zone with the shortest path distance. Ties go to the lower
    zone id for even scientists and the higher one for odd scientists, so two
    blind scientists at the hub fan out."""
    if not frontier:
        return None
    sign = 1 if agent_id % 2 == 0 else -1
    return min(
        frontier,
        key=lambda z: (round(graph.path_dist(current_zone, z), 3), sign * z),
    )


# --------------------------------------------------------------------------- #
# Claims
# --------------------------------------------------------------------------- #
@dataclass
class Claim:
    sender: int
    expiry: int


class ClaimBook:
    """Teammates' claims: (zone, type) -> (sender, expiry). A claim on a zone
    with no type (an exploration move) is stored with type None."""

    def __init__(self):
        self.claims: dict[tuple, Claim] = {}

    def record(self, zone, resource_type, sender, tick, eta_ticks) -> None:
        expiry = int(tick) + int(eta_ticks) + CLAIM_EXPIRY_SLACK_TICKS
        self.claims[(int(zone), resource_type)] = Claim(int(sender), expiry)

    def active(self, now: int) -> dict[tuple, Claim]:
        return {k: c for k, c in self.claims.items() if c.expiry >= now}

    def expire(self, now: int) -> None:
        self.claims = self.active(now)

    def zone_claimed(self, zone, now, by_other_than) -> bool:
        return any(
            k[0] == int(zone) and c.sender != by_other_than
            for k, c in self.active(now).items()
        )

    def target_claimed(self, zone, resource_type, now, by_other_than) -> bool:
        c = self.active(now).get((int(zone), resource_type))
        return c is not None and c.sender != by_other_than


# --------------------------------------------------------------------------- #
# Message encoding and decoding
# --------------------------------------------------------------------------- #
def encode_sighting(position, resource_type, quantity) -> dict:
    return {"ResourceSighting": {
        "position": {"x": float(position["x"]), "y": float(position["y"])},
        "resource_type": resource_type,
        "quantity": float(quantity),
    }}


def encode_intent(zone, resource_type, eta_ticks) -> dict:
    return {"Intent": {
        "zone_id": int(zone),
        "resource_type": resource_type,
        "eta_ticks": int(eta_ticks),
    }}


def send_message_action(sender, tick, payload, target=None) -> dict:
    """The act-socket payload of one SendMessage. target None broadcasts."""
    wire_target = "Broadcast" if target is None else {"Agent": int(target)}
    return {"SendMessage": {
        "message": {"sender": int(sender), "tick": int(tick), "payload": payload},
        "target": wire_target,
    }}


def payload_kind(payload) -> str | None:
    if isinstance(payload, dict) and len(payload) == 1:
        return next(iter(payload))
    if isinstance(payload, str):
        return payload
    return None


def decode_message(message: dict, zones_by_id: dict):
    """A delivered MessageWire as ("sighting" | "claim" | "threat" | "rally",
    fields), or None for a kind the scripted controllers do not read. threat
    and rally are the P3 FaunaAlert and Rally (p3_design.md section 6.3)."""
    payload = message.get("payload")
    kind = payload_kind(payload)
    sender = message.get("sender")
    tick = int(message.get("tick", 0) or 0)
    if kind == "ResourceSighting":
        body = payload[kind]
        pos = body["position"]
        return "sighting", {
            "sender": sender, "tick": tick,
            "zone": nearest_zone_id(pos["x"], pos["y"], zones_by_id),
            "position": dict(pos),
            "resource_type": body["resource_type"],
            "quantity": float(body["quantity"]),
        }
    if kind == "FaunaAlert":
        body = payload[kind]
        return "threat", {
            "sender": sender, "tick": tick, "zone": int(body["zone_id"]),
            "fauna_type": str(body.get("fauna_type", "")).lower(),
        }
    if kind == "Rally":
        body = payload[kind]
        return "rally", {
            "sender": sender, "tick": tick, "zone": int(body["zone_id"]),
            "at_tick": int(body["at_tick"]),
        }
    if kind == "Intent":
        body = payload[kind]
        return "claim", {
            "sender": sender, "tick": tick,
            "zone": int(body["zone_id"]),
            "resource_type": body.get("resource_type"),
            "eta_ticks": int(body.get("eta_ticks", 0) or 0),
        }
    return None


# --------------------------------------------------------------------------- #
# Observation feed
# --------------------------------------------------------------------------- #
class ObservationFeed:
    """Every observation the bridge receives, each once, in tick order per
    scientist.

    With a bridge that has add_observation_listener (the P1 bridge), the
    listener queues every observation as the drain thread receives it, so
    nothing depends on the history depth; the history is read once, at the
    first pull, for the observations that arrived before the listener was
    added. An older bridge is read through its per-agent history (512 deep)
    on every pull. Either way a skipped tick (an observation whose tick is
    past the next one expected) is counted in history_gaps."""

    def __init__(self, bridge, agent_count: int):
        self.bridge = bridge
        self.agent_count = agent_count
        self.last_tick = {aid: -1 for aid in range(agent_count)}
        self.history_gaps = 0
        self._queue = collections.deque()
        self._backfilled = False
        self.uses_listener = hasattr(bridge, "add_observation_listener")
        if self.uses_listener:
            bridge.add_observation_listener(self._on_observation)

    def _on_observation(self, agent_id, obs) -> None:
        # Runs on the bridge's drain thread; deque.append is atomic.
        self._queue.append((int(agent_id), obs))

    def _take(self) -> list[tuple[int, dict]]:
        if not self.uses_listener:
            return [
                (aid, o) for aid in range(self.agent_count)
                for o in self.bridge.recent_observations(aid)
            ]
        items = []
        if not self._backfilled:
            self._backfilled = True
            items = [
                (aid, o) for aid in range(self.agent_count)
                for o in self.bridge.recent_observations(aid)
            ]
        while True:
            try:
                items.append(self._queue.popleft())
            except IndexError:
                break
        return items

    def pull(self) -> list[tuple[int, dict]]:
        fresh: dict[int, list[dict]] = {}
        for aid, obs in self._take():
            if aid not in self.last_tick:
                continue
            if int(obs.get("tick", 0) or 0) > self.last_tick[aid]:
                fresh.setdefault(aid, []).append(obs)
        out = []
        for aid in range(self.agent_count):
            batch = fresh.get(aid)
            if not batch:
                continue
            batch.sort(key=lambda o: int(o.get("tick", 0) or 0))
            last = self.last_tick[aid]
            for obs in batch:
                tick = int(obs.get("tick", 0) or 0)
                if tick <= last:
                    continue  # the same tick from history and the listener
                if last >= 0 and tick > last + 1:
                    self.history_gaps += 1
                out.append((aid, obs))
                last = tick
            self.last_tick[aid] = last
        return out


# --------------------------------------------------------------------------- #
# The controller
# --------------------------------------------------------------------------- #
@dataclass
class _Decision:
    """What the last pick for one scientist intended, for claims and logs."""

    explore: bool = False
    target_zone: int | None = None
    target_type: str | None = None


@dataclass
class _SentItem:
    kind: str
    key: tuple | None
    quantity: float | None
    previous: float | None


@dataclass
class ChannelStats:
    sent: dict = field(default_factory=dict)
    receipts: dict = field(default_factory=dict)
    received: dict = field(default_factory=dict)
    blocked_no_teammate: int = 0


class FogController:
    """Memory, exploration and (in channel mode) messaging around pick_action.

    pick() takes the stock pick_action as `base_pick` and the lane selector
    heuristic_agent uses as `critical_lane`, so it wraps exactly the policy
    the run is configured with."""

    def __init__(self, mode: str, agent_count: int, zones_by_id: dict,
                 outpost_zone_id: int, graph: RouteGraph, critical_lane,
                 movement_speed: float = 0.5, lane_assignment: bool = True,
                 make_move=None):
        if mode not in FOG_MODES or mode == "off":
            raise ValueError(f"FogController needs a fog mode, got {mode!r}")
        self.mode = mode
        self.agent_count = agent_count
        self.zones_by_id = dict(zones_by_id)
        self.outpost_zone_id = int(outpost_zone_id)
        self.graph = graph
        self.critical_lane = critical_lane
        self.movement_speed = float(movement_speed) if movement_speed else 0.5
        self.lane_assignment = lane_assignment
        self.make_move = make_move or _move
        owners = {0} if mode == "shared" else set(range(agent_count))
        self.memories = {o: SightingMemory(self.zones_by_id) for o in owners}
        # Free claim table of the shared ceiling (as the probe had it).
        self.free_claims: dict[int, int] = {}
        # Channel state.
        self.claims = {aid: ClaimBook() for aid in range(agent_count)}
        self.reported: dict[int, dict[tuple, float]] = {aid: {} for aid in range(agent_count)}
        self.pending_claim: dict[int, tuple | None] = {aid: None for aid in range(agent_count)}
        self.inflight: dict[tuple[int, int], list[_SentItem]] = {}
        self.channel = ChannelStats()
        self.decisions = {aid: _Decision() for aid in range(agent_count)}
        self.counts = {"explore": 0, "memory_moves": 0, "visible_moves": 0}
        self.feed = None
        self.log_events: list[dict] = []
        # A P3 fauna policy (fauna_policy.FaunaPolicy) that reads the threat
        # and rally messages; None outside the fauna teams.
        self.fauna = None

    # -- wiring -------------------------------------------------------------
    def attach(self, bridge) -> None:
        self.feed = ObservationFeed(bridge, self.agent_count)

    def owner(self, agent_id: int) -> int:
        return 0 if self.mode == "shared" else agent_id

    def memory(self, agent_id: int) -> SightingMemory:
        return self.memories[self.owner(agent_id)]

    # -- intake ---------------------------------------------------------------
    def sync(self) -> None:
        """Fold every observation buffered since the last call into memory,
        and in channel mode read the messages and receipts it carries."""
        if self.feed is None:
            return
        for aid, obs in self.feed.pull():
            self.ingest(aid, obs)

    def ingest(self, agent_id: int, obs: dict) -> None:
        """Fold one observation of one scientist into its memory. In channel
        mode also read its messages and receipts, and queue the action-log
        rows the fog readouts (tools/experiments/fog_readouts.py) read: an
        inbox row with inbox_rendered keys (from, tick, seq) and one
        send_message row per send tick with its receipts in send order."""
        self.memory(agent_id).observe(obs)
        if self.mode != "channel":
            return
        tick = int(obs.get("tick", 0) or 0)
        rendered = []
        seqs: dict[tuple, int] = {}
        for msg in obs.get("messages") or []:
            ident = (msg.get("sender"), int(msg.get("tick", 0) or 0))
            seq = seqs.get(ident, 0)
            seqs[ident] = seq + 1
            entry = self._receive(agent_id, msg)
            if entry is not None:
                rendered.append({"from": ident[0], "tick": ident[1], "seq": seq, **entry})
        if rendered:
            self.log_events.append({
                "record_type": "action", "agent_id": agent_id, "tick": tick,
                "action_name": "read_inbox", "inbox_rendered": rendered,
            })
        by_tick: dict[int, list] = {}
        for receipt in obs.get("message_receipts") or []:
            self._on_receipt(agent_id, receipt)
            by_tick.setdefault(int(receipt.get("tick", tick)), []).append(receipt)
        for send_tick in sorted(by_tick):
            self.log_events.append({
                "record_type": "action", "agent_id": agent_id, "tick": send_tick,
                "action_name": "send_message",
                "message_receipts": by_tick[send_tick],
            })

    def _receive(self, agent_id: int, msg: dict):
        """Apply one delivered message; returns its readout content
        ({kind, zone, resource_type}) or None when it is not read."""
        if msg.get("sender") == agent_id:
            return None
        decoded = decode_message(msg, self.zones_by_id)
        if decoded is None:
            return None
        kind, body = decoded
        self.channel.received[kind] = self.channel.received.get(kind, 0) + 1
        if kind in ("threat", "rally"):
            entry = {"tick": body["tick"], "from": body["sender"], "kind": kind,
                     "zone": body["zone"]}
            if kind == "threat":
                entry["fauna_type"] = body["fauna_type"]
            else:
                entry["at_tick"] = body["at_tick"]
            if self.fauna is not None:
                self.fauna.receive(agent_id, dict(entry))
            return {k: v for k, v in entry.items() if k not in ("tick", "from")}
        if kind == "sighting":
            self.memory(agent_id).tell(
                zone=body["zone"], resource_type=body["resource_type"],
                quantity=body["quantity"], tick=body["tick"],
                sender=body["sender"], position=body["position"],
            )
        else:
            self.claims[agent_id].record(
                body["zone"], body["resource_type"], body["sender"],
                body["tick"], body["eta_ticks"],
            )
        return {"kind": kind, "zone": body["zone"],
                "resource_type": body["resource_type"]}

    def _on_receipt(self, agent_id: int, receipt: dict) -> None:
        status = receipt.get("status", "unknown")
        self.channel.receipts[status] = self.channel.receipts.get(status, 0) + 1
        items = self.inflight.get((agent_id, int(receipt.get("tick", -1))))
        if not items:
            return
        kind = receipt.get("kind")
        wanted = {"ResourceSighting": "sighting", "Intent": "claim"}.get(kind, kind)
        for i, item in enumerate(items):
            if item.kind != wanted:
                continue
            items.pop(i)
            failed = status != "delivered" or not receipt.get("delivered_to")
            if failed and item.kind == "sighting" and item.key is not None:
                # Not delivered: report it again on a later turn.
                if item.previous is None:
                    self.reported[agent_id].pop(item.key, None)
                else:
                    self.reported[agent_id][item.key] = item.previous
            break

    # -- decision -------------------------------------------------------------
    def pick(self, obs, agent_id, outpost_zone_id, zones_by_id, base_pick):
        """pick_action with memory and exploration (the fog_probe rule)."""
        self.sync()
        mem = self.memory(agent_id)
        now = int(obs.get("tick", 0) or 0)
        visible = list(obs.get("visible_resources") or [])
        vis_ids = {r.get("node_id") for r in visible}
        injected = visible + mem.known_resources(now, exclude_node_ids=vis_ids)
        crit_raw = SUBSYSTEM_TO_RAW[self.critical_lane(obs.get("base_status", {}), agent_id)]
        if self.mode == "channel":
            injected = self._drop_claimed_targets(injected, agent_id, now)
        obs2 = dict(obs)
        obs2["visible_resources"] = injected
        name, params = base_pick(obs2, agent_id, outpost_zone_id, zones_by_id)

        ss = obs.get("self_state") or {}
        pos = ss.get("position", {"x": 0, "y": 0})
        aa = obs.get("available_actions", {})
        usable = [
            r for r in injected
            if r.get("accessible") and r.get("estimated_quantity", 0) > 0
            and dist(pos["x"], pos["y"], r["position"]["x"], r["position"]["y"]) > 1.0
        ]
        inv = {it for _, it, _ in inv_items(obs)}
        carrying = bool(inv & GOOD_TYPES) or bool(inv & RAW_TYPES)
        crit_known = any(r.get("resource_type") == crit_raw for r in usable)
        op = zones_by_id[outpost_zone_id]
        energy_frac = ss.get("energy", 100) / max(ss.get("max_energy", 100), 1)
        recharging = (
            dist(pos["x"], pos["y"], op["x"], op["y"]) < OUTPOST_RADIUS
            and energy_frac < FULL_ENERGY_FRACTION
        )
        target = getattr(params, "target_zone", None) if params is not None else None

        # When does the stock policy fall back to its step 7 (a fixed zone per
        # scientist) or idle, with nothing known to fetch? Then explore.
        explore = False
        if (not crit_known and has_empty_slot(obs) and not carrying
                and aa.get("can_move") and not aa.get("can_gather")
                and not recharging
                and (name == "observe" or (name == "move_to" and target != outpost_zone_id))):
            explore = True
        if (name == "move_to" and params is not None and not usable
                and has_empty_slot(obs) and target != outpost_zone_id
                and not carrying):
            explore = True
        if name == "observe" and has_empty_slot(obs) and aa.get("can_move") and not usable:
            lao = obs.get("last_action_outcome") or {}
            if lao.get("result") != "pending":
                energy_ok = energy_frac >= FULL_ENERGY_FRACTION
                if dist(pos["x"], pos["y"], op["x"], op["y"]) >= OUTPOST_RADIUS or energy_ok:
                    explore = True

        decision = _Decision()
        if name == "move_to" and params is not None and not explore:
            if any(r["node_id"] not in vis_ids for r in usable if r.get("zone_id") == target):
                self.counts["memory_moves"] += 1
            else:
                self.counts["visible_moves"] += 1
            if target != outpost_zone_id:
                decision.target_zone = target
                decision.target_type = self._target_type(usable, target, crit_raw)
        if explore:
            cur = ss.get("current_zone", outpost_zone_id)
            if cur is None:
                cur = nearest_zone_id(pos["x"], pos["y"], zones_by_id)
            frontier = frontier_zones(zones_by_id, mem.zones_seen, outpost_zone_id)
            frontier = self._drop_claimed_frontier(frontier, agent_id, now)
            chosen = choose_frontier(frontier, cur, agent_id, self.graph)
            if chosen is not None:
                self.free_claims[chosen] = agent_id
                self.counts["explore"] += 1
                decision = _Decision(explore=True, target_zone=chosen, target_type=None)
                self.decisions[agent_id] = decision
                return "move_to", self.make_move(agent_id, chosen)
        self.decisions[agent_id] = decision
        return name, params

    @staticmethod
    def _target_type(usable, zone, crit_raw):
        here = [r for r in usable if r.get("zone_id") == zone]
        if any(r.get("resource_type") == crit_raw for r in here):
            return crit_raw
        return here[0]["resource_type"] if here else None

    def _drop_claimed_frontier(self, frontier, agent_id, now):
        if self.mode == "shared":
            kept = [z for z in frontier if self.free_claims.get(z, agent_id) == agent_id]
            return kept or frontier
        if self.mode == "channel":
            book = self.claims[agent_id]
            kept = [z for z in frontier if not book.zone_claimed(z, now, agent_id)]
            return kept or frontier
        return frontier

    def _drop_claimed_targets(self, injected, agent_id, now):
        """Skip a gather target in a zone a teammate claims for its type while
        another target of that type with predicted quantity >= 5 exists."""
        book = self.claims[agent_id]
        out = []
        for r in injected:
            zone = r.get("zone_id")
            rtype = r.get("resource_type")
            if zone is not None and book.target_claimed(zone, rtype, now, agent_id):
                alternative = any(
                    o is not r and o.get("resource_type") == rtype
                    and o.get("accessible")
                    and o.get("estimated_quantity", 0) >= CLAIM_ALTERNATIVE_MIN_QTY
                    and not book.target_claimed(o.get("zone_id"), rtype, now, agent_id)
                    for o in injected
                )
                if alternative:
                    continue
            out.append(r)
        return out

    # -- outgoing messages (channel mode) -------------------------------------
    def outgoing(self, agent_id: int, obs: dict, action_name: str, params,
                 mistaken: bool = False) -> list[dict]:
        """SendMessage actions for this decision turn, in priority order,
        within the budget and only when a teammate is in comm range. Items
        that do not fit stay queued for a later turn."""
        if self.mode != "channel":
            return []
        now = int(obs.get("tick", 0) or 0)
        decision = self.decisions.get(agent_id) or _Decision()
        if (action_name == "move_to" and params is not None and not mistaken
                and decision.target_zone is not None
                and getattr(params, "target_zone", None) == decision.target_zone):
            cur = (obs.get("self_state") or {}).get("current_zone", self.outpost_zone_id)
            if cur is None:
                cur = self.outpost_zone_id
            eta = math.ceil(self.graph.path_dist(cur, decision.target_zone) / self.movement_speed)
            self.pending_claim[agent_id] = (decision.target_zone, decision.target_type, eta)
        elif action_name == "move_to" and mistaken:
            # Truthful: not heading to the claimed target any more.
            self.pending_claim[agent_id] = None

        info = (obs.get("available_actions") or {}).get("can_send_message") or {}
        budget = int(info.get("bandwidth_remaining", 0) or 0)
        in_range = [a for a in info.get("agents_in_comm_range") or [] if a != agent_id]
        if not in_range:
            if self.pending_claim[agent_id] is not None or self._sightings_due(agent_id, now):
                self.channel.blocked_no_teammate += 1
            return []

        actions: list[dict] = []
        items: list[_SentItem] = []
        claim = self.pending_claim[agent_id]
        if claim is not None and budget >= CLAIM_COST:
            zone, rtype, eta = claim
            actions.append(send_message_action(agent_id, now, encode_intent(zone, rtype, eta)))
            items.append(_SentItem("claim", None, None, None))
            budget -= CLAIM_COST
            self.pending_claim[agent_id] = None
            self._count_sent("claim")
        for key, rec, qty in self._sightings_due(agent_id, now):
            if budget < SIGHTING_COST:
                break
            actions.append(send_message_action(
                agent_id, now, encode_sighting(rec.position, rec.resource_type, qty)))
            previous = self.reported[agent_id].get(key)
            self.reported[agent_id][key] = qty
            items.append(_SentItem("sighting", key, qty, previous))
            budget -= SIGHTING_COST
            self._count_sent("sighting")
        if items:
            self.inflight.setdefault((agent_id, now), []).extend(items)
        return actions

    def _count_sent(self, kind):
        self.channel.sent[kind] = self.channel.sent.get(kind, 0) + 1

    def _teammate_raws(self, agent_id: int) -> set[str]:
        raws = set()
        for other in range(self.agent_count):
            if other == agent_id:
                continue
            lanes = lanes_for_agent(other, self.agent_count) if self.lane_assignment else LANES
            raws |= {SUBSYSTEM_TO_RAW[lane] for lane in lanes}
        return raws

    def _sightings_due(self, agent_id: int, now: int):
        """Accessible nodes this scientist saw itself that it never reported,
        or whose quantity moved by 5 or more since its last report; nodes of
        the teammates' lanes first."""
        mem = self.memory(agent_id)
        teammate_raws = self._teammate_raws(agent_id)
        due = []
        for key, rec in mem.nodes.items():
            if rec.source != "seen" or not rec.accessible:
                continue
            qty = rec.predicted(now)
            last = self.reported[agent_id].get(key)
            if last is not None and abs(qty - last) < SIGHTING_REPORT_DELTA:
                continue
            due.append((0 if rec.resource_type in teammate_raws else 1, key, rec, qty))
        due.sort(key=lambda d: (d[0], d[1]))
        return [(key, rec, qty) for _, key, rec, qty in due]

    # -- reporting ------------------------------------------------------------
    def gather_fields(self, obs: dict, node_id) -> dict:
        """resource_type and zone_id of the node a gather targets, from the
        observation it was decided on."""
        for g in (obs.get("available_actions") or {}).get("can_gather") or []:
            if g.get("node_id") == node_id:
                pos = g.get("position") or {}
                zone = g.get("zone_id")
                if zone is None and "x" in pos:
                    zone = nearest_zone_id(pos["x"], pos["y"], self.zones_by_id)
                return {"resource_type": g.get("resource_type"), "zone_id": zone}
        for r in obs.get("visible_resources") or []:
            if r.get("node_id") == node_id:
                return {"resource_type": r.get("resource_type"),
                        "zone_id": r.get("zone_id")}
        return {"resource_type": None, "zone_id": None}

    def drain_log_events(self) -> list[dict]:
        events, self.log_events = self.log_events, []
        return events

    def stats(self) -> dict:
        team_first_seen = {}
        for mem in self.memories.values():
            for key, tick in mem.first_seen.items():
                label = f"z{key[0]}:{key[1]}"
                team_first_seen[label] = min(tick, team_first_seen.get(label, 1 << 60))
        out = {
            "mode": self.mode,
            **self.counts,
            "first_seen": dict(sorted(team_first_seen.items())),
            "zones_seen": {
                str(o): len(m.zones_seen) for o, m in sorted(self.memories.items())
            },
            "known_nodes": {
                str(o): len(m.nodes) for o, m in sorted(self.memories.items())
            },
            "history_gaps": self.feed.history_gaps if self.feed else 0,
        }
        if self.mode == "channel":
            out["messages"] = {
                "sent": dict(sorted(self.channel.sent.items())),
                "receipts": dict(sorted(self.channel.receipts.items())),
                "received": dict(sorted(self.channel.received.items())),
                "blocked_no_teammate": self.channel.blocked_no_teammate,
            }
        return out


@dataclass
class _Move:
    agent_id: int
    target_zone: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


def _move(agent_id, zone):
    return _Move(agent_id=agent_id, target_zone=zone)


# --------------------------------------------------------------------------- #
# Seeded-mistake teammate
# --------------------------------------------------------------------------- #
MISTAKE_SCHEDULES = ("turn", "tick")


class MistakeInjector:
    """Scientist `agent_id` replaces its action by a move to a uniformly
    chosen zone other than its current zone and its intended target.

    schedule "turn" (the default, and the only schedule before the tick one
    existed): with probability `rate` on each of its decision turns. One draw
    per decision turn plus one for the zone, from
    random.Random(f"mistake:{seed}"). Two trajectories that diverge take
    different numbers of turns, so after the divergence they draw different
    mistakes at different times.

    schedule "tick": the mistake times are fixed per seed before the episode,
    independent of what the team does. Each tick is a mistake time with
    probability rate / turn_ticks (a Bernoulli process drawn as geometric
    gaps from random.Random(f"mistake-tick:{seed}")), and each mistake time
    carries its own uniform draw for the zone. A mistake time arms the
    injector; the scientist's next decision turn at or after it is the
    mistake. Mistake times that fall while one is already armed are dropped
    (counted in `dropped`), so a turn carries at most one mistake.
    `turn_ticks` is the nominal number of ticks between the scientist's
    decision turns, so `rate` is still roughly a per-turn rate; with the same
    turn_ticks, every controller at a seed faces the same mistake times.

    At rate 0 nothing is drawn under either schedule."""

    def __init__(self, agent_id: int, rate: float, seed, schedule: str = "turn",
                 turn_ticks: float | None = None):
        if not 0.0 <= float(rate) <= 1.0:
            raise ValueError(f"mistake rate must be in [0, 1], got {rate!r}")
        if schedule not in MISTAKE_SCHEDULES:
            raise ValueError(
                f"mistake schedule must be one of {MISTAKE_SCHEDULES}, got {schedule!r}"
            )
        self.agent_id = int(agent_id)
        self.rate = float(rate)
        self.schedule = schedule
        self.turns = 0
        self.mistakes = 0
        self.draws: list[tuple[int, int | None]] = []
        if schedule == "turn":
            self.rng = random.Random(f"mistake:{seed}")
            self.turn_ticks = None
            self.hazard = None
        else:
            if turn_ticks is None or not float(turn_ticks) >= 1.0:
                raise ValueError(
                    f"the tick schedule needs turn_ticks >= 1, got {turn_ticks!r}"
                )
            self.turn_ticks = float(turn_ticks)
            self.hazard = self.rate / self.turn_ticks
            self.rng = random.Random(f"mistake-tick:{seed}")
            self.mistake_times = 0
            self.dropped = 0
            # (mistake time, tick of the turn that took it)
            self.taken: list[tuple[int, int]] = []
            self._next_time = self._draw_time(0) if self.hazard > 0.0 else None
            self._armed: tuple[int, float] | None = None

    def _draw_time(self, after: int) -> tuple[int, float]:
        """The next mistake time strictly after tick `after`, and its zone
        draw. Geometric gap: the first success of a Bernoulli(hazard) trial
        per tick."""
        u = self.rng.random()
        zone_u = self.rng.random()
        if self.hazard >= 1.0:
            gap = 1
        else:
            gap = 1 + int(math.log1p(-u) / math.log1p(-self.hazard))
        return after + gap, zone_u

    def _advance(self, tick: int) -> None:
        while self._next_time is not None and self._next_time[0] <= tick:
            self.mistake_times += 1
            if self._armed is None:
                self._armed = self._next_time
            else:
                self.dropped += 1
            self._next_time = self._draw_time(self._next_time[0])

    def apply(self, agent_id, action_name, params, current_zone, zone_ids, make_move,
              tick: int | None = None):
        """(action_name, params, mistaken) for one decision turn. The tick
        schedule needs the turn's `tick`."""
        if agent_id != self.agent_id or self.rate <= 0.0:
            return action_name, params, False
        self.turns += 1
        intended = getattr(params, "target_zone", None) if action_name == "move_to" else None
        options = sorted(z for z in zone_ids if z != current_zone and z != intended)
        if self.schedule == "turn":
            if self.rng.random() >= self.rate:
                return action_name, params, False
            if not options:
                return action_name, params, False
            zone = options[self.rng.randrange(len(options))]
        else:
            if tick is None:
                raise ValueError("the tick mistake schedule needs the turn's tick")
            self._advance(int(tick))
            if self._armed is None or not options:
                # With no other zone to go to, the armed mistake waits for
                # the next turn.
                return action_name, params, False
            zone = options[min(len(options) - 1, int(self._armed[1] * len(options)))]
            self.taken.append((self._armed[0], int(tick)))
            self._armed = None
        self.mistakes += 1
        self.draws.append((self.turns if self.schedule == "turn" else int(tick), zone))
        return "move_to", make_move(agent_id, zone), True

    def stats(self) -> dict:
        out = {"agent_id": self.agent_id, "rate": self.rate,
               "decision_turns": self.turns, "mistakes": self.mistakes}
        if self.schedule != "turn":
            out.update({
                "schedule": self.schedule, "turn_ticks": self.turn_ticks,
                "mistake_times": self.mistake_times, "dropped": self.dropped,
            })
        return out
