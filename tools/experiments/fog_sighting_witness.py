"""Extract the public sighting-to-work chain from a fogged team trace."""
from __future__ import annotations

import json


def sighting_witness(records):
    """Require an earlier view, a matching delivery receipt, then uptake and work."""
    seen = {}
    delivered = {}
    received = {}
    sends = 0
    uptake = []
    for row in records[1:]:
        aid = row.get('agent_id')
        before, after = row.get('tick_before'), row.get('tick_after')
        valid_ticks = type(before) is int and type(after) is int and 0 <= before <= after
        if row.get('dispatched'):
            try:
                args = json.loads(row.get('tool_args_json') or '{}')
            except (TypeError, ValueError):
                args = {}
            action = row.get('action_name')
            if action == 'send_message':
                sends += 1
                zone = args.get('zone')
                receipts = (row.get('tool_metadata') or {}).get('message_receipts') or []
                for receipt in receipts:
                    tick = receipt.get('tick')
                    if (valid_ticks and row.get('action_valid') is True and aid == 0
                            and row.get('action_result') == 'delivered'
                            and args.get('kind') == 'sighting' and args.get('resource_type') == 'GeothermalOre'
                            and args.get('to') == '1' and zone in seen and seen[zone] <= before
                            and receipt.get('status') == 'delivered' and receipt.get('kind') == 'ResourceSighting'
                            and receipt.get('target') == {'Agent': 1} and 1 in receipt.get('delivered_to', [])
                            and type(tick) is int and before <= tick <= after):
                        delivered.setdefault(zone, set()).add(tick)
            if (valid_ticks and row.get('action_valid') is True and action == 'move_to' and aid == 1
                    and args.get('target_zone') in received
                    and received[args['target_zone']] <= before):
                uptake.append(args['target_zone'])
        # A tool's response is delivered after the decision that invoked it.
        content = row.get('tool_result_content')
        if not content or aid not in (0, 1) or not valid_ticks:
            continue
        try:
            view = json.loads(content)
        except (TypeError, ValueError):
            continue
        tick = view.get('tick') if isinstance(view, dict) else None
        if (type(tick) is not int or not before <= tick <= after
                or (view.get('agent') or {}).get('id') != aid):
            continue
        for node in view.get('known_nodes') or []:
            if node.get('type') != 'GeothermalOre' or node.get('zone') not in (1, 2):
                continue
            zone = node['zone']
            if aid == 0 and node.get('source') == 'seen':
                seen[zone] = min(seen.get(zone, tick), tick)
            known_tick = node.get('known_at_tick')
            if (aid == 1 and type(known_tick) is int and known_tick <= tick
                    and known_tick in delivered.get(zone, set())
                    and node.get('source') == f'told by 0 at tick {known_tick}'):
                received[zone] = min(received.get(zone, tick), tick)
    return dict(sends=sends, seen_and_reported=sorted(delivered), received_and_used=uptake)
