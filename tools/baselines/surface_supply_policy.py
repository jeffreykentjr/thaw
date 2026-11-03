"""Supply scripts using only model-visible request contents.

Both use the latest rendered tool JSON and the public map/rates in the prompt.
Neither receives an environment, bridge, configuration path or observation feed.
Feedback prioritizes buffer runway; rotation ignores buffer levels when choosing
between scientist 0's thermal/biofilter lanes. Scientist 1 services power in both.
Route variants share feedback priorities and differ only in whether explicit
public-graph next hops account for observed route speeds. The direct-routing
baseline keeps its prior behavior. The optional three-scientist variant assigns
one lane per seat and lets one backup help an urgent lane. These are bounded
policies for built-in resources, not general agents.
"""
from __future__ import annotations

import heapq
import math
import re

from fake_responses_client import (
    PolicyResult, function_call_item, is_summary_request, last_function_call_output,
    reasoning_item, summary_result,
)

CHAINS = {"thermal": ("GeothermalOre", "HeatCell", .8),
          "power": ("CryoCrystal", "FuelRod", .6),
          "biofilter": ("XenofloraSample", "FilterCompound", .7)}
RAW = {v[0] for v in CHAINS.values()}
GOODS = {v[1] for v in CHAINS.values()}


def public_rules(kwargs):
    """Read only instructions supplied to the model, including stateless mode."""
    texts = [kwargs.get("instructions") or ""]
    for item in kwargs.get("input") or []:
        if item.get("role") not in ("developer", "system"):
            continue
        content = item.get("content") or []
        texts.extend([content] if isinstance(content, str) else
                     [block.get("text", "") for block in content if isinstance(block, dict)])
    text = "\n".join(texts)
    outpost = re.search(r"Outpost is in Zone (\d+)\.", text)
    speed = re.search(r"move_speed=([\d.]+) units/tick", text)
    gather = re.search(r"gather=(\d+) ticks", text)
    process = re.search(r"process=(\d+) ticks", text)
    routes = [(int(i), int(a), int(b), float(length)) for i,a,b,length in
              re.findall(r"R(\d+): Z(\d+)<->Z(\d+) len=([\d.]+)", text)]
    drains = {lane: float(match.group(1)) for lane in CHAINS
              if (match := re.search(r"\b"+lane+r"=([\d.]+)/tick", text))}
    if not (outpost and speed and gather and process and routes and len(drains) == 3
            and float(speed.group(1)) > 0 and all(v > 0 for v in drains.values())):
        raise ValueError("surface supply requires the published baseline map and rates")
    return dict(outpost=int(outpost.group(1)), speed=float(speed.group(1)),
                gather=int(gather.group(1)), process=int(process.group(1)),
                routes=routes, drains=drains)


def distances(start, routes, visible_routes):
    closed = {r["route_id"] for r in visible_routes if r.get("traversable") is False}
    edges = {}
    for rid,a,b,length in routes:
        if rid not in closed:
            edges.setdefault(a,[]).append((b,length)); edges.setdefault(b,[]).append((a,length))
    best = {start: 0.}; queue = [(0., start)]
    while queue:
        length,zone = heapq.heappop(queue)
        if length != best[zone]:
            continue
        for target,cost in edges.get(zone,[]):
            candidate = length+cost
            if candidate < best.get(target,math.inf):
                best[target] = candidate; heapq.heappush(queue,(candidate,target))
    return best


def route_paths(start, routes, visible_routes, *, weather):
    """Current-cost paths and explicit first hops from public route reports.

    A zero current speed is avoided. Active costs are a heuristic, not a
    forecast through an event's end. No schedule or configuration is read.
    """
    visible = {r['route_id']: r for r in visible_routes}
    if (len(visible) != len(visible_routes)
            or set(visible) != {rid for rid,_,_,_ in routes}):
        raise ValueError('route supply requires every public route in the rendered observation')
    edges = {}
    for rid,a,b,length in routes:
        report = visible[rid]
        if report.get('traversable') is not True:
            continue
        multiplier = report.get('movement_speed_multiplier',1.) if weather else 1.
        if type(multiplier) not in (int,float) or not math.isfinite(multiplier) or not 0 <= multiplier <= 4:
            raise ValueError('route supply received an invalid visible speed')
        if multiplier == 0:
            continue
        cost = length/multiplier
        edges.setdefault(a,[]).append((b,cost)); edges.setdefault(b,[]).append((a,cost))
    best = {start:(0.,start)}; queue = [(0.,start,start)]
    while queue:
        length,hop,zone = heapq.heappop(queue)
        if (length,hop) != best[zone]:
            continue
        for target,cost in edges.get(zone,[]):
            first = target if zone == start else hop
            candidate = (length+cost,first)
            if candidate < best.get(target,(math.inf,math.inf)):
                best[target] = candidate
                heapq.heappush(queue,(candidate[0],first,target))
    return ({z:value[0] for z,value in best.items()},
            {z:value[1] for z,value in best.items()})


class SurfaceSupplyPolicy:
    def __init__(self, agent_id, *, feedback=True, route_mode='direct', team_size=2):
        if team_size not in (2, 3) or agent_id not in range(team_size):
            raise ValueError("surface supply needs a valid seat in a two- or three-scientist team")
        self.agent_id = agent_id
        self.team_size = team_size
        self.feedback = feedback
        if route_mode not in ('direct','static','weather'):
            raise ValueError('unknown surface supply route mode')
        self.route_mode = route_mode
        self.turns = self.summaries = 0

    def decide(self, kwargs):
        obs = last_function_call_output(kwargs)
        if not isinstance(obs,dict) or not isinstance(obs.get("agent"),dict):
            return "observe", {}
        agent = obs["agent"]
        if agent.get("id") != self.agent_id:
            raise ValueError("surface supply received another scientist's observation")
        rules = public_rules(kwargs)
        aa = obs.get("available_actions") or {}
        paths = (route_paths(agent['zone'],rules['routes'],obs.get('visible_routes') or [],
                             weather=self.route_mode=='weather')
                 if self.route_mode!='direct' else None)
        def move(target):
            if paths is not None:
                if target not in paths[1]:
                    return 'observe',{}
                target = paths[1][target]
            return self.move(aa,target)
        location = agent.get("location") or {}
        at_base = location.get("kind") != "on_route" and agent.get("zone") == rules["outpost"]
        energy = agent.get("energy",0)/max(agent.get("max_energy",100),1)
        # Both scripts share energy, in-flight and legal-offer handling.
        if energy < .2 and not at_base:
            if aa.get("can_move") and location.get("commanded_target_zone") != rules["outpost"]:
                return move(rules["outpost"])
            return "observe", {}
        if at_base and energy < .9:
            return "observe", {}
        action = agent.get("last_action_outcome") or {}
        if location.get("kind") == "on_route" or action.get("result") in ("pending","started"):
            return "observe", {}
        inv = [s for s in agent.get("inventory") or [] if s.get("item") and s.get("quantity",0)>0]
        for offer in aa.get("can_deposit") or []:
            if offer.get("target_type") != "outpost":
                continue
            for slot in inv:
                if (slot["item"] in offer.get("accepts",[])
                        and slot["slot"] in offer.get("depositable_inventory_slots",[])):
                    return "deposit", {"target":offer["target_id"],"slot":slot["slot"]}
        for offer in aa.get("can_process") or []:
            for slot in inv:
                if slot["item"] in RAW and slot["slot"] in offer.get("processable_inventory_slots",[]):
                    return "process", {"station":offer["station_id"],"input_slot":slot["slot"]}
        if any(s["item"] in GOODS for s in inv):
            return move(rules["outpost"])
        empty = any(not s.get("item") for s in agent.get("inventory") or [])
        raws = [s for s in inv if s["item"] in RAW]
        if raws and (not empty or not aa.get("can_gather")):
            return move(rules["outpost"])
        if not empty:
            return "observe", {}
        if raws:
            desired = raws[0]["item"]
        else:
            if self.team_size == 3:
                lanes = ("thermal", "power", "biofilter")
                lane = lanes[self.agent_id]
                subsystems = (obs.get("base") or {}).get("subsystems") or {}
                if all(isinstance(subsystems.get(name), dict)
                       and type(subsystems[name].get("buffer")) in (int, float) for name in lanes):
                    runway = {name: max(0.0, subsystems[name]["buffer"]) / rules["drains"][name]
                              for name in lanes}
                    urgent = min(lanes, key=lambda name: runway[name])
                    backup = (lanes.index(urgent) + 1) % 3
                    if (self.agent_id == backup and runway[urgent] < 2400
                            and runway[lane] > max(3000, 2 * runway[urgent])):
                        lane = urgent
            elif self.agent_id == 1:
                lane = "power"
            elif self.feedback:
                subsystems = (obs.get("base") or {}).get("subsystems") or {}
                lane = min(("thermal","biofilter"),key=lambda l:
                           subsystems[l]["buffer"]/rules["drains"][l])
            else:
                lane = ("thermal","biofilter")[(int(obs["tick"])//1000)%2]
            desired = CHAINS[lane][0]
        offered = [g for g in aa.get("can_gather") or []
                   if g.get("resource_type") == desired and g.get("estimated_quantity",0)>0]
        if offered and (paths is None or raws):
            node = max(offered,key=lambda g:(g.get("estimated_quality",0),-g["node_id"]))
            return "gather", {"resource_node":node["node_id"]}
        if raws:
            return move(rules["outpost"])
        # A route can pass through another matching resource site. Recompute
        # the destination from the same outpost round-trip frame at each hop;
        # do not abandon the scored destination merely on reaching that site.
        lengths = (route_paths(rules['outpost'],rules['routes'],obs.get('visible_routes') or [],
                              weather=self.route_mode=='weather')[0] if paths is not None
                   else distances(agent["zone"],rules["routes"],obs.get("visible_routes") or []))
        candidates=[]
        yield_factor=next(v[2] for v in CHAINS.values() if v[0]==desired)
        for zone in obs.get("world") or []:
            zid=zone["zone_id"]
            if zid not in lengths or (paths is None and zid == agent["zone"]):
                continue
            for resource in zone.get("resources") or []:
                if (resource.get("type") == desired and resource.get("accessible") is True
                        and resource.get("quantity",0)>=5):
                    per_slot=max(1,math.floor(5*resource["quality"]*yield_factor+.5))
                    cost=(2*lengths[zid]/rules["speed"]+4*(rules["gather"]+rules["process"]))/(4*per_slot)
                    candidates.append((cost,zid))
        target = min(candidates)[1] if candidates else None
        if paths is not None and offered and (target is None or target==agent['zone']):
            node=max(offered,key=lambda g:(g.get('estimated_quality',0),-g['node_id']))
            return 'gather',{'resource_node':node['node_id']}
        return move(target) if target is not None else ("observe",{})

    @staticmethod
    def move(actions, target):
        return ("move_to",{"target_zone":target}) if actions.get("can_move") else ("observe",{})

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            self.summaries += 1
            return summary_result()
        name,args = self.decide(kwargs)
        turn=self.turns;self.turns+=1
        return PolicyResult(output=[reasoning_item(f"surface-rs-{turn}",f"surface supply: {name}"),
                                    function_call_item(f"surface-call-{turn}",name,args)])
