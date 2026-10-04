"""Local companions using individual grants, ordinary orders, and radio.

The host calls update once per observed tick. No episode resource placement,
spectator state, or other scientist's private observation enters a decision.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math

from openreward.macro_actions import LANE_RESOURCE

LANES = tuple(LANE_RESOURCE)


def assignments(count, player):
    if type(player) is not int or not 0 <= player < count:
        raise ValueError("scripted crew requires a valid --seat")
    if count < 3:
        raise ValueError("scripted supply crew needs at least three scientists")
    reserved = LANES[player % len(LANES)]
    jobs = iter(lane for lane in LANES if lane != reserved)
    return {scientist: next(jobs, "maintenance")
            for scientist in range(count) if scientist != player}


def controller(scientist):
    return f"companion-{scientist}"


@dataclass
class Companion:
    scientist: int
    job: str
    last_tick: int = -1
    serial: int = 0
    pending: str | None = None
    worked: bool = False
    finished: bool = False
    retry_at: int = 0
    visited: set = field(default_factory=set)
    reports: set = field(default_factory=set)


class ScriptedCrew:
    def __init__(self, game, player):
        self.game = game
        self.player = player
        self.jobs = assignments(game.episode_info["agent_count"], player)
        self.members = [Companion(s, job) for s, job in self.jobs.items()]

    @property
    def briefing(self):
        reserved = LANES[self.player % len(LANES)]
        return (f"You handle {reserved} supplies. Scripted companions handle the other "
                "two supply lanes and visible station maintenance. They report over "
                "ordinary radio; their private views are not shared with you.")

    def _submit(self, member, tool, args):
        member.serial += 1
        command_id = f"crew-{member.scientist}-{member.serial}"
        self.game.submit(controller(member.scientist), member.scientist, tool, args, command_id)
        return command_id

    def _report(self, member, obs, key, text):
        offer = obs.get("available_actions", {}).get("can_send_message") or {}
        if key in member.reports or self.player not in offer.get("agents_in_comm_range", []):
            return
        if offer.get("bandwidth_remaining", 0) < 1:
            return
        try:
            self._submit(member, "send_message", {"to": self.player, "kind": "note", "note": text})
        except ValueError:
            return
        member.reports.add(key)

    def update(self):
        if not self.game.started:
            return
        for member in self.members:
            frame = self.game.observe(controller(member.scientist))
            tick = frame["tick"]
            if frame["terminated"] or tick == member.last_tick:
                continue
            member.last_tick = tick
            obs = frame["observations"][member.scientist]
            own = obs["self_state"]
            member.visited.add(own["current_zone"])
            aa = obs.get("available_actions") or {}
            order = frame["orders"].get(member.scientist)
            phase = order.get("phase") if order else None
            if order:
                member.worked = True
                if phase == "returning":
                    self._report(member, obs, "returning", "Returning with samples." if member.scientist == 0
                                 else f"Returning with {member.job} samples.")
                if phase == "processing":
                    self._report(member, obs, "processing", f"Processing {member.job} supplies at Nansen.")
                continue
            if member.pending:
                receipt = next((r for r in frame["receipts"] if r["command_id"] == member.pending), None)
                if receipt and receipt["status"] == "queued":
                    continue
                member.pending = None
                # A failed order can land without becoming active.
                if receipt and receipt["status"] == "rejected":
                    member.retry_at = tick + 60
                elif receipt and receipt["status"] == "landed":
                    failed = next((e for e in reversed(frame["order_history"])
                                   if e["seat"] == member.scientist and e["tick"] >= receipt["land_tick"]
                                   and e["status"] == "failed"), None)
                    if failed:
                        member.retry_at = tick + 120
                        self._report(member, obs, f"blocked-{failed['reason']}", f"My {member.job} job is blocked: {failed['reason']}.")
            if member.worked:
                event = next((e for e in reversed(frame["order_history"])
                              if e["seat"] == member.scientist and e["status"] in ("completed", "failed")), None)
                if event:
                    member.worked = False
                    if event["status"] == "completed":
                        member.finished = member.job != "maintenance"
                        self._report(member, obs, "completed", "Check the station receipts." if member.scientist == 2
                                     else f"My {member.job} job is complete.")
                    else:
                        member.retry_at = tick + 120
                        self._report(member, obs, f"blocked-{event['reason']}", f"My {member.job} job is blocked: {event['reason']}.")
            # The station watcher speaks only about its own visible state.
            status = obs.get("base_status") or {}
            if member.scientist == 1 and (status.get("power") or {}).get("buffer", math.inf) < 20:
                self._report(member, obs, "power-low", "Power supply is running low.")
            if member.scientist == 2 and any(f.get("fauna_type", "").lower() == "leviathan"
                                            for f in obs.get("visible_fauna", [])):
                self._report(member, obs, "leviathan", "I see a leviathan.")
            if tick < member.retry_at or member.finished or own.get("location", {}).get("kind") == "on_route":
                continue
            if member.job == "maintenance":
                damaged = next((lane for lane in LANES
                                if isinstance(status.get(lane), dict) and status[lane].get("health", 100) < 90), None)
                if damaged and any(n.get("accessible") and n.get("estimated_quantity", 0) > 0
                                   and n.get("resource_type") in LANE_RESOURCE.values()
                                   for n in obs.get("visible_resources", [])):
                    member.pending = self._submit(member, "standing_order", {"kind": "maintain", "subsystem": damaged.capitalize()})
                continue
            nodes = [n for n in obs.get("visible_resources", [])
                     if n.get("resource_type") == LANE_RESOURCE[member.job]
                     and n.get("accessible") and n.get("estimated_quantity", 0) > 0]
            if nodes and not any(slot.get("item_type") for slot in own["inventory"]):
                member.pending = self._submit(member, "standing_order", {"kind": "supply_trip", "lane": member.job})
                self._report(member, obs, "outbound", f"I am collecting {member.job} supplies. You handle {LANES[self.player % 3]}.")
            elif aa.get("can_move"):
                # Public routes are candidates; current visible closures veto
                # them. Never use a remembered hidden resource as a target.
                blocked = {r["route_id"] for r in obs.get("visible_routes", []) if not r.get("traversable", True)}
                adjacent = sorted({r["zone_b"] if r["zone_a"] == own["current_zone"] else r["zone_a"]
                                   for r in self.game.episode_info["routes"]
                                   if own["current_zone"] in (r["zone_a"], r["zone_b"]) and r["route_id"] not in blocked})
                target = next((z for z in adjacent if z not in member.visited), None)
                if target is not None:
                    member.pending = self._submit(member, "move_to", {"target_zone": target})
                else:
                    member.retry_at = tick + 120
                    self._report(member, obs, "no-site", f"No accessible {member.job} site is visible from here.")
