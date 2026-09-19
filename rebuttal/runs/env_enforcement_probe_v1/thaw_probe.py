"""THAW enforcement probe.

Confirms that on the current binary the thaw ramp actually (a) scales the
outpost subsystem drain by the documented multiplier 1 + mean_thaw * 0.5, so a
late-episode buffer decreases faster per tick than an early one, and (b) flips
a zone-5 resource node (requires_thaw_level 0.5) from inaccessible to
accessible as the zone crosses the threshold.

Runs a single agent doing nothing (Noop) on /tmp/thaw_probe.toml, which is
level0 with a nonzero thaw_rate/acceleration and enlarged subsystem buffers so
the buffers stay positive (and f32-representable) at tick ~15000 for a clean
drain read. Enlarging the buffers changes only the starting reservoir; the
per-tick drain is drain_rate * multiplier and is independent of buffer size.

The sim runs in manual-step mode; every tick's observation is read (chunked,
exactly N frames per advance) so per-tick buffer decrements and the exact
unlock tick are recovered without sampling gaps.

Usage: THAW_SIM_BINARY=... python thaw_probe.py /tmp/thaw_probe.toml
"""

from __future__ import annotations

import json
import sys

from probe_harness import Sim

TARGET_TICK = 15200
CHUNK = 250


def main():
    cfg = sys.argv[1]
    sim = Sim(cfg, agent_count=1)
    r = {"probe": "thaw", "config": cfg}
    frames = []  # (tick, biofilter, thermal, power, mean_thaw, z5_accessible)
    try:
        sim.start()

        cur = 0
        while cur < TARGET_TICK:
            n = min(CHUNK, TARGET_TICK - cur)
            sim.advance(n)
            for _ in range(n):
                _a, t, o = sim._decode_obs(sim.obs.recv())
                bs = o["base_status"]
                bio = bs["biofilter"]["buffer"]
                the = bs["thermal"]["buffer"]
                pwr = bs["power"]["buffer"]
                vz = o.get("visible_zones", [])
                mean_thaw = (sum(z["thaw_level"] for z in vz) / len(vz)) if vz else 0.0
                # Zone-5 nodes require thaw 0.5; any accessible => unlocked.
                z5 = [res for res in o.get("visible_resources", [])
                      if res.get("zone_id") == 5]
                z5_acc = any(res.get("accessible") for res in z5) if z5 else None
                frames.append((t, bio, the, pwr, mean_thaw, z5_acc, len(vz), len(z5)))
            cur += n

        r["n_frames"] = len(frames)
        r["zones_seen"] = frames[0][6] if frames else 0
        r["zone5_nodes_seen"] = frames[0][7] if frames else 0

        def at(tick):
            # frames are dense from tick 1; index = tick-1
            i = tick - 1
            return frames[i]

        def per_tick_drain(field_idx, start_tick, window=20):
            a = at(start_tick)
            b = at(start_tick + window)
            return (a[field_idx] - b[field_idx]) / window

        # Drain windows: biofilter is the primary (smallest, most stable) read.
        early_t, late_t = 500, 15000
        r["mean_thaw_early"] = at(early_t)[4]
        r["mean_thaw_late"] = at(late_t)[4]
        r["mult_expected_early"] = 1.0 + at(early_t)[4] * 0.5
        r["mult_expected_late"] = 1.0 + at(late_t)[4] * 0.5

        for name, idx in (("biofilter", 1), ("thermal", 2), ("power", 3)):
            de = per_tick_drain(idx, early_t)
            dl = per_tick_drain(idx, late_t)
            r[f"{name}_drain_early_per_tick"] = de
            r[f"{name}_drain_late_per_tick"] = dl
            r[f"{name}_drain_ratio"] = (dl / de) if de else None
            r[f"{name}_buffer_early"] = at(early_t)[idx]
            r[f"{name}_buffer_late"] = at(late_t)[idx]

        r["mult_ratio_expected"] = r["mult_expected_late"] / r["mult_expected_early"]

        # Unlock: first tick a zone-5 node reports accessible=True.
        unlock_tick = None
        first_state = frames[0][5]
        for f in frames:
            if f[5] is True:
                unlock_tick = f[0]
                break
        r["zone5_initial_accessible"] = first_state
        r["zone5_unlock_tick"] = unlock_tick
        if unlock_tick is not None:
            r["zone5_mean_thaw_at_unlock"] = at(unlock_tick)[4]
            # zone 5's own thaw level at unlock (from the agent's view of zone 5)
        # Verdicts.
        ratio = r["biofilter_drain_ratio"]
        r["PASS_thaw_drain_ramp"] = bool(
            ratio is not None and ratio > 1.2 and abs(ratio - r["mult_ratio_expected"]) < 0.1
        )
        r["PASS_thaw_unlock"] = bool(
            unlock_tick is not None and first_state is False and 9000 < unlock_tick < 13000
        )
    finally:
        sim.stop()

    # Trim frames out of the JSON (large); keep a coarse thaw trajectory.
    traj = [{"tick": frames[i][0], "mean_thaw": round(frames[i][4], 5),
             "biofilter": round(frames[i][1], 5), "z5_acc": frames[i][5]}
            for i in range(0, len(frames), 1000)]
    r["thaw_trajectory_every_1000"] = traj
    print(json.dumps(r, indent=2, default=str))


if __name__ == "__main__":
    main()
