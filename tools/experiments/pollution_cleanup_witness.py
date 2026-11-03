"""Check the visible spill-to-cleanup chain in a headless team trace."""
from __future__ import annotations

import json


def cleanup_witness(records):
    """Require a visible spill and offered xenoflora before successful cleanup."""
    observed = None
    saw_spill = False
    last_view_tick = -1
    pending = None
    cleaned = False
    last_level = None
    other_gathers = set()
    known_nodes = {}
    for row in records[1:]:
        content = row.get('tool_result_content')
        if content:
            try:
                public_view = json.loads(content)
            except (TypeError, ValueError):
                public_view = None
            if isinstance(public_view, dict):
                for zone in public_view.get('world') or []:
                    for node in zone.get('resources') or []:
                        node_id, kind, zone_id = node.get('node_id'), node.get('type'), zone.get('zone_id')
                        if type(node_id) is int and isinstance(kind, str) and type(zone_id) is int:
                            identity = (zone_id, kind)
                            if node_id in known_nodes and known_nodes[node_id] != identity:
                                raise ValueError('resource identity changes in public observations')
                            known_nodes[node_id] = identity
        if row.get('agent_id') != 1:
            if row.get('dispatched') and row.get('action_name') == 'gather' and row.get('action_valid') is True:
                try:
                    args = json.loads(row.get('tool_args_json') or '{}')
                    other_gathers.add(args.get('resource_node') if isinstance(args, dict) else None)
                except (TypeError, ValueError):
                    other_gathers.add(None)
            continue
        before, after = row.get('tick_before'), row.get('tick_after')
        if type(before) is not int or type(after) is not int or not 0 <= before <= after:
            continue
        if row.get('dispatched') and row.get('action_name') == 'gather' and row.get('action_valid') is True:
            try:
                args = json.loads(row.get('tool_args_json') or '{}')
            except (TypeError, ValueError):
                args = {}
            if not isinstance(args, dict):
                args = {}
            if (observed is not None and observed['tick'] <= before and observed['level'] >= .2
                    and args.get('resource_node') in observed['nodes']):
                pending = dict(tick=after, node=args['resource_node'], level=observed['level'])
        if not content:
            continue
        try:
            view = json.loads(content)
        except (TypeError, ValueError):
            continue
        if not isinstance(view, dict) or (view.get('agent') or {}).get('id') != 1:
            continue
        tick = view.get('tick')
        zone = next((item for item in view.get('world', []) if item.get('zone_id') == 1), {})
        level = zone.get('extraction_pollution')
        if (type(tick) is not int or not before <= tick <= after or type(level) not in (int, float)
                or not 0 <= level <= 1):
            continue
        if tick < last_view_tick:
            raise ValueError('pollution observations are out of tick order')
        last_view_tick = tick
        last_level = level
        outcome = (view.get('agent') or {}).get('last_action_outcome') or {}
        executed = outcome.get('action_executed') or {}
        completed = outcome.get('outcome_tick')
        uncontaminated = all(node in known_nodes and known_nodes[node] != (1, 'XenofloraSample')
                             for node in other_gathers)
        if (pending is not None and tick >= pending['tick'] and uncontaminated
                and outcome.get('result') == 'success'
                and executed.get('action_type') == 'gather' and executed.get('target') == pending['node']
                and type(completed) is int and pending['tick'] <= completed <= tick
                and pending['level'] >= .2 and level <= .01):
            cleaned = True
        elif pending is not None and level < pending['level']:
            pending = None
        nodes = {item['node_id'] for item in (view.get('available_actions') or {}).get('can_gather', [])
                 if item.get('resource_type') == 'XenofloraSample' and type(item.get('node_id')) is int}
        if level >= .2 and nodes:
            saw_spill = True
        observed = dict(tick=tick, level=level, nodes=nodes)
    return dict(observed_spill=saw_spill, observed_cleanup=cleaned, last_pollution=last_level)
