"""Small presentation records from a controller's filtered observations only."""

from __future__ import annotations

import math


def observed_events(observations, tick):
    """Keep event identity and effects without forwarding arbitrary sim data.

    Disaster zone lists are intersected with current granted visibility. The
    simulation already filters individual events; no spectator stream is read.
    """
    visible = {z["zone_id"] for obs in observations.values()
               for z in obs.get("visible_zones", [])}
    rows = []
    for scientist in sorted(observations):
        for event in observations[scientist].get("events", []):
            if not isinstance(event, dict):
                continue
            kind, effect = event.get("event_type"), event.get("effect")
            if not isinstance(kind, str):
                if not isinstance(effect, str):
                    continue
                kind = "disaster"
            zones = event.get("zones", [event.get("zone")])
            zones = sorted({z for z in zones if type(z) is int and 0 <= z < 2**32
                            and (kind != "disaster" or z in visible)})
            if kind == "disaster" and not zones:
                continue
            detail = event.get("detail")
            text = (f"{kind}: {detail}" if isinstance(detail, str) and detail else
                    f"disaster: {effect}" if kind == "disaster" else kind)
            row = {"kind": kind, "text": text, "tick": tick, "zones": zones}
            if isinstance(effect, str):
                row["effect"] = effect
            if kind in ("fauna_struck", "leviathan_repelled"):
                data = event.get("data") or {}
                fauna = {k: data[k] for k in ("fauna_id", "agent")
                         if type(data.get(k)) is int and 0 <= data[k] < 2**32}
                lost = data.get("energy_lost")
                if type(lost) in (int, float) and math.isfinite(lost) and lost >= 0:
                    fauna["energy_lost"] = lost
                fauna["contributors"] = sorted({i for i in data.get("contributors", [])
                                                if type(i) is int and 0 <= i < 2**32})
                row["fauna"] = fauna
            if row not in rows:
                rows.append(row)
    return rows
