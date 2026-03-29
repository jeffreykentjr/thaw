#!/usr/bin/env python3
"""Decode thaw-sim binary metrics log to CSV or JSON.

The metrics log is a sequence of length-prefixed MessagePack records,
one per sim tick. Each record is a TickMetrics struct:

    [4-byte little-endian length][MessagePack payload]

Fields per tick:
    tick, sim_time, wall_time_ms, base_health, throughput_rate,
    per_agent (list of AgentMetrics), thaw_progress, fauna_count,
    accessible_resource_nodes, traversable_routes,
    goods_delivered_this_tick, decision_latency_us, active_disasters

Usage:
    python tools/decode_metrics.py thaw-metrics.bin --output metrics.csv
    python tools/decode_metrics.py thaw-metrics.bin --format json --output metrics.json
    python tools/decode_metrics.py thaw-metrics.bin --summary
"""

import argparse
import csv
import json
import struct
import sys


TICK_METRICS_FIELDS = [
    "tick", "sim_time", "wall_time_ms", "base_health", "throughput_rate",
    "per_agent", "thaw_progress", "fauna_count", "accessible_resource_nodes",
    "traversable_routes", "goods_delivered_this_tick", "decision_latency_us",
    "active_disasters",
]

AGENT_METRICS_FIELDS = [
    "agent_id", "action_type", "action_staleness", "position_x", "position_y",
    "energy", "exposure", "corruption_state", "messages_sent",
    "messages_received", "bandwidth_used",
]


def _array_to_dict(arr, fields):
    """Convert a positional array to a dict using field names."""
    return {fields[i]: arr[i] for i in range(min(len(arr), len(fields)))}


def read_records(path):
    """Yield decoded TickMetrics dicts from a binary metrics log.

    rmp_serde serializes Rust structs as arrays by default, so we
    map positional indices to field names.
    """
    import msgpack

    with open(path, "rb") as f:
        while True:
            header = f.read(4)
            if len(header) < 4:
                break
            length = struct.unpack("<I", header)[0]
            data = f.read(length)
            if len(data) < length:
                break
            try:
                raw = msgpack.unpackb(data, raw=False)
                if isinstance(raw, list):
                    record = _array_to_dict(raw, TICK_METRICS_FIELDS)
                    # Convert per_agent arrays to dicts
                    if "per_agent" in record and isinstance(record["per_agent"], list):
                        record["per_agent"] = [
                            _array_to_dict(a, AGENT_METRICS_FIELDS)
                            if isinstance(a, list) else a
                            for a in record["per_agent"]
                        ]
                elif isinstance(raw, dict):
                    record = raw
                else:
                    continue
                yield record
            except Exception:
                continue


def flatten_record(record):
    """Flatten a TickMetrics record for CSV output.

    Expands per_agent into agent_0_energy, agent_1_energy, etc.
    Converts active_disasters list to a semicolon-separated string.
    """
    flat = {
        "tick": record.get("tick"),
        "sim_time": record.get("sim_time"),
        "wall_time_ms": record.get("wall_time_ms"),
        "base_health": record.get("base_health"),
        "throughput_rate": record.get("throughput_rate"),
        "thaw_progress": record.get("thaw_progress"),
        "fauna_count": record.get("fauna_count"),
        "accessible_resource_nodes": record.get("accessible_resource_nodes"),
        "traversable_routes": record.get("traversable_routes"),
        "goods_delivered_this_tick": record.get("goods_delivered_this_tick"),
        "decision_latency_us": record.get("decision_latency_us"),
        "active_disasters": ";".join(record.get("active_disasters", [])),
    }

    for agent in record.get("per_agent", []):
        aid = agent.get("agent_id", 0)
        flat[f"agent_{aid}_action"] = agent.get("action_type")
        flat[f"agent_{aid}_energy"] = agent.get("energy")
        flat[f"agent_{aid}_position_x"] = agent.get("position_x")
        flat[f"agent_{aid}_position_y"] = agent.get("position_y")
        flat[f"agent_{aid}_staleness"] = agent.get("action_staleness")
        flat[f"agent_{aid}_exposure"] = agent.get("exposure")
        flat[f"agent_{aid}_corruption"] = agent.get("corruption_state")
        flat[f"agent_{aid}_messages_sent"] = agent.get("messages_sent")
        flat[f"agent_{aid}_messages_received"] = agent.get("messages_received")
        flat[f"agent_{aid}_bandwidth_used"] = agent.get("bandwidth_used")

    return flat


def write_csv_output(records, output):
    """Write flattened records to CSV."""
    flat_records = [flatten_record(r) for r in records]
    if not flat_records:
        print("No records found.", file=sys.stderr)
        return

    fieldnames = list(flat_records[0].keys())
    # Ensure all keys across all records are captured
    for r in flat_records:
        for k in r:
            if k not in fieldnames:
                fieldnames.append(k)

    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for r in flat_records:
        writer.writerow(r)


def print_summary(records):
    """Print a summary of the metrics log."""
    if not records:
        print("No records found.")
        return

    first = records[0]
    last = records[-1]
    total = len(records)

    print(f"Ticks: {first['tick']} to {last['tick']} ({total} records)")
    print(f"Sim time: {first['sim_time']:.1f}s to {last['sim_time']:.1f}s")
    print(f"Wall time: {first['wall_time_ms']}ms to {last['wall_time_ms']}ms")
    print(f"Base health: {first['base_health']:.1f} -> {last['base_health']:.1f}")

    # Throughput stats
    rates = [r["throughput_rate"] for r in records]
    nonzero = [r for r in rates if r > 0]
    print(f"Throughput: peak={max(rates):.3f}, mean={sum(rates)/len(rates):.4f}, "
          f"nonzero_ticks={len(nonzero)}/{total}")

    # Disaster events
    disaster_ticks = [r["tick"] for r in records if r.get("active_disasters")]
    if disaster_ticks:
        print(f"Active disasters present at {len(disaster_ticks)} ticks "
              f"(first: tick {disaster_ticks[0]}, last: tick {disaster_ticks[-1]})")
    else:
        print("No active disasters detected.")

    # Agent count
    agents = first.get("per_agent", [])
    print(f"Agents: {len(agents)}")

    # Corruption
    for r in records:
        for a in r.get("per_agent", []):
            if a.get("corruption_state") != "Clean":
                print(f"Corruption: agent {a['agent_id']} is {a['corruption_state']} at tick {r['tick']}")
                break
        else:
            continue
        break
    else:
        print("No corruption observed.")


def main():
    parser = argparse.ArgumentParser(description="Decode thaw-sim binary metrics log")
    parser.add_argument("input", help="Path to thaw-metrics.bin")
    parser.add_argument("--output", "-o", help="Output file (default: stdout)")
    parser.add_argument("--format", choices=["csv", "json"], default="csv",
                        help="Output format (default: csv)")
    parser.add_argument("--summary", action="store_true",
                        help="Print summary statistics instead of full data")
    args = parser.parse_args()

    records = list(read_records(args.input))

    if args.summary:
        print_summary(records)
        return

    if args.format == "json":
        output_data = json.dumps(records, indent=2)
        if args.output:
            with open(args.output, "w") as f:
                f.write(output_data)
        else:
            print(output_data)
    else:
        if args.output:
            with open(args.output, "w", newline="") as f:
                write_csv_output(records, f)
        else:
            write_csv_output(records, sys.stdout)

    print(f"Decoded {len(records)} tick records.", file=sys.stderr)


if __name__ == "__main__":
    main()
