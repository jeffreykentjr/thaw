"""Shared human-readable dispatch-log formatting for the scripted baselines.

Both scripted controllers (heuristic_agent.py, dp_replay_agent.py) print one
line per dispatched action to stdout, and the archived runs ship that stdout
as the only human-readable record of what the controller did: scripted cells
carry a `logs/` directory but no per-step `traces/` directory, so the log is
the record.

That makes completeness a requirement rather than a nicety. Both agents
previously gated the print on an allow-list of action names that omitted
`move_to`, so every travel dispatch past step 5 was absent from every
archived scripted log while still counting toward the step counter. Step
numbers had gaps, and any cadence or action-mix statistic computed from the
logs undercounted dispatches (roughly 13 to 16 percent of them on the 1x
level configs, all of them moves). An allow-list reintroduces that failure
for any action type added later, so the agents now print every dispatch and
this module owns the shared format.
"""

from __future__ import annotations

ABBREV_CHARS = 3


def _node_sort_key(node):
    node_id = node.get("node_id")
    return node_id if isinstance(node_id, int) else -1


def format_inventory(self_state) -> str:
    """Carried item types, abbreviated, in slot order. `-` when empty."""
    inventory = (self_state or {}).get("inventory") or []
    names = [
        str(item.get("item_type", "?"))[:ABBREV_CHARS]
        for item in inventory
        if item.get("item_type")
    ]
    return ",".join(names) or "-"


def format_resource_nodes(obs) -> str:
    """Remaining quantity at every resource node the observation exposes.

    Rendered as `id:Typ=qty`, sorted by node id. A trailing `*` marks a node
    that is not currently accessible: on the phased map the southern nodes
    stay thaw-gated and inert until mid-episode, and their quantity is
    visible before they can be gathered.
    """
    nodes = (obs or {}).get("visible_resources") or []
    parts = []
    for node in sorted(nodes, key=_node_sort_key):
        node_id = node.get("node_id")
        rtype = str(node.get("resource_type", "?"))[:ABBREV_CHARS]
        quantity = node.get("estimated_quantity")
        if isinstance(quantity, (int, float)):
            quantity_str = f"{float(quantity):.1f}"
        else:
            quantity_str = "?"
        flag = "" if node.get("accessible", False) else "*"
        parts.append(f"{node_id}:{rtype}={quantity_str}{flag}")
    return " ".join(parts) or "-"


def format_dispatch_line(
    *,
    step: int,
    tick,
    agent_id,
    action_name: str,
    obs,
    reward: float,
    total_reward: float,
    extra: str | None = None,
    target: str | None = None,
) -> str:
    """One dispatch line, identical in shape for both scripted controllers.

    `target` is the destination of a move, appended to the action name as
    `move_to>z3`. Without it a move line says only that the agent left, not
    where it went, which is what a trip reconstruction needs. The two
    controllers address destinations differently (the heuristic by target
    zone, dp_replay by planned coordinates), so each passes its own short
    form rather than this module guessing.

    `extra` carries the controller-specific field printed just before the
    reward: schedule drift for dp_replay, the critical lane for the
    heuristic. Everything else is read from the observation the dispatch was
    decided on, so the line reproduces the controller's own view.
    """
    base_status = (obs or {}).get("base_status") or {}
    self_state = (obs or {}).get("self_state") or {}
    position = self_state.get("position") or {}
    thermal = base_status.get("thermal", {}).get("buffer", 0)
    power = base_status.get("power", {}).get("buffer", 0)
    biofilter = base_status.get("biofilter", {}).get("buffer", 0)
    extra_field = f"{extra} " if extra else ""
    label = f"{action_name}>{target}" if target else action_name
    return (
        f"step={step:5d} tick={tick:>6} "
        f"a={agent_id} {label:12s} "
        f"z={self_state.get('current_zone', '?')} "
        f"pos=({position.get('x', 0):>6.1f},{position.get('y', 0):>6.1f}) "
        f"T={thermal:>5.1f} P={power:>5.1f} B={biofilter:>5.1f} "
        f"inv=[{format_inventory(self_state)}] "
        f"e={self_state.get('energy', 0):>3.0f} "
        f"{extra_field}"
        f"r={reward:+.4f} tot={total_reward:+.4f} "
        f"nodes=[{format_resource_nodes(obs)}]"
    )
