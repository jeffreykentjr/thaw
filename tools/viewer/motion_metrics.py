#!/usr/bin/env python3
"""Motion-level numbers for a review clip, from its `motion` log lines.

Usage:
    motion_metrics.py CLIP.log... [--json OUT.json] [--fps 30]
        [--check BASELINE.json [--update]]

The viewer's --clip writes, beside each `clip frame` line, one line
    motion {json}
with the camera (mode, world position, rotation, vertical field of view),
each scientist's root, feet (Foot.L, Foot.R) and wrists (Wrist.L,
Wrist.R) in world space, where its current beat lands with the tick the
action resolved, and each drawn creature's position, kind and footprint
radius (thaw-viewer/src/devtools.rs, `log_motion_frame`).

Distances are in suit meters: world units divided by that scientist's
logged scale, the root's scale times the shell it sits in, since the suit
is authored in meters. Creature distances use the
scientists' mean scale in that frame. The numbers, lower is better for all:

- foot slide: the horizontal speed of a planted foot, in cm a second
  (p95 and mean over planted frames), and the slide over one contact, in
  cm (p95 and max). A foot is planted while it is within PLANT_M of the
  lowest that foot gets in the clip, relative to its root, and that
  scientist is drawn;
- reach: the nearer wrist's distance from where the beat lands, in m, at
  the frame nearest the tick the action resolved (median and max over
  gathers and deposits, and the median per beat kind), with the closest
  the wrist gets over the beat (median);
- view-model contact: in first person, the distance from the glove's or
  the instrument's contact point to the work site at the frame nearest
  each beat's impact (median and max per beat kind, in m), from the
  `view_model` field of the motion line; a repel fires at its creature
  from where it stands and is reported, not touched;
- camera turn: angular speed in degrees a second (p95, max), angular jerk
  in degrees a second cubed (p95), and the largest one-frame turn, with
  the vertical and horizontal fields of view seen;
- camera jerk: the camera's linear jerk in m a second cubed (p95), in
  suit meters, and camera pops: one-frame changes of its velocity over
  POP_CAMERA_M; in first person also the head bob, the eye's height off
  its running mean in cm (p95, reported, not gated: the target is a band);
- overlap: the share of frames where two drawn scientists stand closer
  than two suit radii, or a scientist stands inside a creature's core
  (CORE of its footprint radius), with the deepest overlap in m;
- pops: one-frame changes of velocity (the second difference of the
  ground position) over POP_SCIENTIST_M for a drawn scientist or
  POP_CREATURE_M for a drawn creature, counted for each; and the scientists' path
  acceleration in m a second squared (p95). The world is drawn at a larger
  scale than the suits walk in, so travel itself is fast in suit meters; a
  pop is a sudden start, stop or turn, not a fast step.

Every metric is a function of the logged transforms, so a clip measured
twice gives the same numbers.
"""

from __future__ import annotations

import argparse
import json
import math
import sys

PLANT_M = 0.03
# A planted step longer than this is a cut or a respawn, not a slide.
SLIDE_CAP_M = 3.0
SUIT_RADIUS_M = 0.3
CORE = 0.5
POP_SCIENTIST_M = 1.0
POP_CREATURE_M = 1.0
POP_CAMERA_M = 1.0
BOB_WINDOW = 15
# The beats whose landing point a hand can touch. A process lands on the
# station's stack top and a repel on the creature, both out of reach.
REACHABLE = {"gather", "deposit", "beat"}


def pct(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * (len(ordered) - 1) + 0.5))]


def r3(value: float | None) -> float | None:
    return None if value is None else round(value, 3)


def parse(path: str) -> list[dict]:
    frames = []
    for line in open(path, errors="replace"):
        at = line.find("motion {")
        if at < 0:
            continue
        frames.append(json.loads(line[at + len("motion ") :]))
    validate_frames(frames)
    return frames


def validate_frames(frames: list[dict]) -> None:
    """A fixed-clock clip has contiguous frames and a steady tick step.
    It may hold its final tick when the recording ends. Reordering a log
    would conceal dropped, duplicated or late records, so retain its order.
    """
    def finite(value):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("motion record contains a nonfinite number")
        if isinstance(value, dict):
            for v in value.values():
                finite(v)
        elif isinstance(value, list):
            for v in value:
                finite(v)

    def vector(value, size, label):
        if (not isinstance(value, list) or len(value) != size
                or any(type(v) not in (int, float) for v in value)):
            raise ValueError(f"motion record has invalid {label}")

    held, stride = False, None
    for i, f in enumerate(frames):
        finite(f)
        if type(f.get("frame")) is not int or f["frame"] != i:
            raise ValueError(f"motion frame {i}: expected contiguous frame id, got {f.get('frame')}")
        if not isinstance(f.get("mode"), str) or not f["mode"]:
            raise ValueError(f"motion frame {i}: missing camera mode")
        if type(f.get("tick")) not in (int, float):
            raise ValueError(f"motion frame {i}: invalid tick")
        vector(f["camera"]["p"], 3, "camera position")
        vector(f["camera"]["q"], 4, "camera rotation")
        if not math.isclose(sum(v * v for v in f["camera"]["q"]), 1, abs_tol=0.001):
            raise ValueError(f"motion frame {i}: camera rotation is not a unit quaternion")
        for k, s in f["scientists"].items():
            if not isinstance(s["scale"], (int, float)) or s["scale"] <= 0:
                raise ValueError(f"motion frame {i}: invalid scale for scientist {k}")
            if s["drawn"] and (s["p"] is None or len(s["bones"]) != 4):
                raise ValueError(f"motion frame {i}: missing drawn scientist {k} transforms")
            if s["drawn"]:
                vector(s["p"], 3, f"scientist {k} position")
                for bone in s["bones"]:
                    if bone is not None:
                        vector(bone, 3, f"scientist {k} bone")
            if s.get("reach"):
                vector(s["reach"]["at"], 3, f"scientist {k} reach target")
        for k, creature in f["fauna"].items():
            vector(creature["p"], 3, f"creature {k} position")
        if f.get("view_model"):
            vector(f["view_model"]["contact"], 3, "view-model contact")
            vector(f["view_model"]["target"], 3, "view-model target")
        if i == 0:
            continue
        step = f["tick"] - frames[i - 1]["tick"]
        if step < 0 or (held and step > 0):
            raise ValueError(f"motion frame {i}: tick did not follow the fixed clock")
        if step == 0:
            held = True
        elif stride is None:
            stride = step
        elif not math.isclose(step, stride, rel_tol=0.001, abs_tol=0.002):
            # Clamping to the recording's last tick may shorten its final
            # step; the remaining frames must then hold there.
            if step < stride and all(g["tick"] == f["tick"] for g in frames[i + 1:]):
                held = True
            else:
                raise ValueError(f"motion frame {i}: tick step {step} differs from {stride}")


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def norm(v) -> float:
    return math.sqrt(sum(x * x for x in v))


def flat(a, b) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )


def rotvec(q0, q1):
    """The rotation from q0 to q1 as an axis times its angle, radians."""
    x, y, z, w = qmul(q1, (-q0[0], -q0[1], -q0[2], q0[3]))
    if w < 0:
        x, y, z, w = -x, -y, -z, -w
    s = math.sqrt(x * x + y * y + z * z)
    if s < 1e-12:
        return [0.0, 0.0, 0.0]
    angle = 2.0 * math.atan2(s, w)
    return [x / s * angle, y / s * angle, z / s * angle]


def diff(vectors, dt):
    return [[(b[i] - a[i]) / dt for i in range(3)] for a, b in zip(vectors, vectors[1:])]


def foot_slide(frames: list[dict], dt: float) -> dict:
    # Each foot's height over its root, in m, to find its lowest in the clip.
    heights: dict[tuple, list[float]] = {}
    for f in frames:
        for k, s in f["scientists"].items():
            for side in (0, 1):
                foot = s["bones"][side]
                if foot is not None and s["drawn"]:
                    heights.setdefault((k, side), []).append((foot[1] - s["p"][1]) / s["scale"])
    floor = {key: pct(h, 0.02) for key, h in heights.items()}
    speeds, contacts = [], []
    run: dict[tuple, float] = {}
    prev: dict[tuple, list[float]] = {}
    for f in frames:
        for k, s in f["scientists"].items():
            for side in (0, 1):
                key = (k, side)
                foot = s["bones"][side]
                planted = (
                    foot is not None
                    and s["drawn"]
                    and key in floor
                    and (foot[1] - s["p"][1]) / s["scale"] <= floor[key] + PLANT_M
                )
                if planted and key in prev:
                    slide = flat(foot, prev[key]) / s["scale"]
                    if slide < SLIDE_CAP_M:
                        speeds.append(slide / dt * 100.0)
                        run[key] = run.get(key, 0.0) + slide * 100.0
                if not planted and key in run:
                    contacts.append(run.pop(key))
                if planted:
                    prev[key] = foot
                else:
                    prev.pop(key, None)
    contacts.extend(run.values())
    return {
        "planted_frames": len(speeds),
        "speed_cm_s_p95": r3(pct(speeds, 0.95)),
        "speed_cm_s_mean": r3(sum(speeds) / len(speeds)) if speeds else None,
        "contacts": len(contacts),
        "per_contact_cm_p95": r3(pct(contacts, 0.95)),
        "per_contact_cm_max": r3(max(contacts, default=None)),
    }


def reach(frames: list[dict]) -> dict:
    # Each beat once: where it landed and the frames that showed it.
    beats: dict[tuple, dict] = {}
    for i, f in enumerate(frames):
        for k, s in f["scientists"].items():
            r = s.get("reach")
            if r is None:
                continue
            beat = beats.setdefault((k, r["tick"]), {"kind": r.get("kind", "beat"), "at": r["at"], "frames": []})
            beat["frames"].append(i)
    at_tick, closest, kinds, cases = [], [], {}, []

    def wrist_distance(s, target):
        dists = [norm(sub(w, target)) for w in s["bones"][2:] if w is not None]
        return min(dists) / s["scale"] if dists else None

    for (k, tick), beat in beats.items():
        near = min(range(len(frames)), key=lambda i: abs(frames[i]["tick"] - tick))
        if abs(frames[near]["tick"] - tick) > 2.0 * max(1.0, tick_step(frames)):
            continue
        s = frames[near]["scientists"].get(k)
        if s is None or not s["drawn"]:
            continue
        d = wrist_distance(s, beat["at"])
        if d is None:
            continue
        if beat["kind"] in REACHABLE:
            at_tick.append(d)
        kinds.setdefault(beat["kind"], []).append(d)
        cases.append([str(k), beat["kind"], tick])
        over = [wrist_distance(frames[i]["scientists"][k], beat["at"]) for i in beat["frames"]]
        over = [x for x in over if x is not None]
        if over:
            closest.append(min(over))
    return {
        "beats": sum(len(d) for d in kinds.values()),
        "at_tick_m_median": r3(pct(at_tick, 0.5)),
        "at_tick_m_max": r3(max(at_tick, default=None)),
        "closest_m_median": r3(pct(closest, 0.5)),
        "by_kind_m_median": {kind: r3(pct(d, 0.5)) for kind, d in sorted(kinds.items())},
        "cases": sorted(cases),
    }


# World units per suit meter for the view-model, which is drawn at the
# eye's scale: an 18.6-unit scientist in a 1.82 m suit.
VIEW_MODEL_UNITS_PER_M = 18.6 / 1.82


def view_model(frames: list[dict]) -> dict:
    beats: dict[tuple, list[int]] = {}
    for i, f in enumerate(frames):
        v = f.get("view_model")
        if v:
            beats.setdefault((v["kind"], round(v["impact"], 3)), []).append(i)
    kinds: dict[str, list[float]] = {}
    cases, distances = [], {}
    for (kind, impact), shown in beats.items():
        near = min(shown, key=lambda i: abs(frames[i]["tick"] - impact))
        if abs(frames[near]["tick"] - impact) > 2.0 * max(1.0, tick_step(frames)):
            continue
        v = frames[near]["view_model"]
        distance = norm(sub(v["contact"], v["target"])) / VIEW_MODEL_UNITS_PER_M
        kinds.setdefault(kind, []).append(distance)
        cases.append([kind, impact])
        if kind != "repel":
            distances[f"{kind}@{impact:.3f}"] = r3(distance)
    touched = [d for kind, ds in kinds.items() if kind != "repel" for d in ds]
    return {
        "beats": sum(len(d) for d in kinds.values()),
        "contact_m_median": r3(pct(touched, 0.5)),
        "contact_m_max": r3(max(touched, default=None)),
        "by_kind_m_median": {kind: r3(pct(d, 0.5)) for kind, d in sorted(kinds.items())},
        "cases": sorted(cases),
        "contact_m_by_case": distances,
    }


def tick_step(frames: list[dict]) -> float:
    steps = [b["tick"] - a["tick"] for a, b in zip(frames, frames[1:]) if b["tick"] > a["tick"]]
    return pct(steps, 0.5) or 1.0


def mean_scale(f: dict) -> float:
    scales = [s["scale"] for s in f["scientists"].values()]
    return sum(scales) / len(scales) if scales else 1.0


def camera(frames: list[dict], dt: float) -> dict:
    # Split the clip where the camera mode changes; each run is measured on
    # its own so a deliberate cut is not a turn.
    runs, run = [], []
    for f in frames:
        if run and f["mode"] != run[-1]["mode"]:
            runs.append(run)
            run = []
        run.append(f)
    runs.append(run)
    speed, jerk, step, lin_jerk, cuts, bob = [], [], [], [], 0, []
    for run in runs:
        omega = [
            [x / dt for x in rotvec(a["camera"]["q"], b["camera"]["q"])] for a, b in zip(run, run[1:])
        ]
        speed += [math.degrees(norm(w)) for w in omega]
        step += [math.degrees(norm(w)) * dt for w in omega]
        jerk += [math.degrees(norm(j)) for j in diff(diff(omega, dt), dt)]
        pos = [[x / mean_scale(f) for x in f["camera"]["p"]] for f in run]
        lin_jerk += [norm(j) for j in diff(diff(diff(pos, dt), dt), dt)]
        # A one-frame change of the camera's velocity over a suit meter is
        # a cut the viewer did not ask for.
        cuts += sum(norm(a) * dt * dt > POP_CAMERA_M for a in diff(diff(pos, dt), dt))
        if run[0]["mode"] == "Ego":
            # Head bob: the eye's height less its running mean over BOB_WINDOW
            # frames, which keeps the step rhythm and drops the terrain.
            ys = [p[1] for p in pos]
            half = BOB_WINDOW // 2
            for i in range(half, len(ys) - half):
                window = ys[i - half : i + half + 1]
                bob.append(abs(ys[i] - sum(window) / len(window)) * 100.0)
    modes = sorted({f["mode"] or "none" for f in frames})
    fovs = sorted({round(f["camera"]["fov"], 2) for f in frames if f["camera"]["fov"] is not None})
    hfovs = sorted(
        {
            round(math.degrees(2 * math.atan(math.tan(math.radians(f["camera"]["fov"]) / 2) * f["camera"]["aspect"])), 2)
            for f in frames
            if f["camera"]["fov"] is not None and f["camera"].get("aspect")
        }
    )
    return {
        "modes": modes,
        "vfov_deg": fovs[:4],
        "hfov_deg": hfovs[:4],
        "turn_deg_s_p95": r3(pct(speed, 0.95)),
        "turn_deg_s_max": r3(max(speed, default=None)),
        "turn_jerk_deg_s3_p95": r3(pct(jerk, 0.95)),
        "turn_step_deg_max": r3(max(step, default=None)),
        "jerk_m_s3_p95": r3(pct(lin_jerk, 0.95)),
        "pops": cuts,
        "bob_cm_p95": r3(pct(bob, 0.95)),
    }


def overlap(frames: list[dict]) -> dict:
    pair_frames, creature_frames = 0, 0
    pair_depth, creature_depth = 0.0, 0.0
    for f in frames:
        drawn = [s for s in f["scientists"].values() if s["drawn"]]
        hit = False
        for i, a in enumerate(drawn):
            for b in drawn[i + 1 :]:
                scale = (a["scale"] + b["scale"]) / 2
                depth = 2 * SUIT_RADIUS_M - flat(a["p"], b["p"]) / scale
                if depth > 0:
                    hit = True
                    pair_depth = max(pair_depth, depth)
        pair_frames += hit
        hit = False
        for s in drawn:
            for c in f["fauna"].values():
                if c.get("radius") is None:
                    continue
                depth = (c["radius"] * CORE + SUIT_RADIUS_M * s["scale"] - flat(s["p"], c["p"])) / s["scale"]
                if depth > 0:
                    hit = True
                    creature_depth = max(creature_depth, depth)
        creature_frames += hit
    n = max(1, len(frames))
    return {
        "scientist_pair_share": r3(pair_frames / n),
        "scientist_pair_depth_m_max": r3(pair_depth),
        "scientist_creature_share": r3(creature_frames / n),
        "scientist_creature_depth_m_max": r3(creature_depth),
    }


def pops(frames: list[dict], dt: float) -> dict:
    """Velocity changes of drawn actors between consecutive frames."""
    tracks: dict[tuple, list] = {}
    for i, f in enumerate(frames):
        unit = mean_scale(f)
        for k, s in f["scientists"].items():
            if s["drawn"]:
                tracks.setdefault(("s", k), []).append((i, [x / s["scale"] for x in s["p"]]))
        for k, c in f["fauna"].items():
            tracks.setdefault(("f", k), []).append((i, [x / unit for x in c["p"]]))
    count = {"s": 0, "f": 0}
    scientist_accel, largest = [], 0.0
    for (who, _), track in tracks.items():
        for (i0, a), (i1, b), (i2, c) in zip(track, track[1:], track[2:]):
            if i2 - i0 != 2:
                continue
            change = math.hypot(c[0] - 2 * b[0] + a[0], c[2] - 2 * b[2] + a[2])
            count[who] += change > (POP_SCIENTIST_M if who == "s" else POP_CREATURE_M)
            if who == "s":
                scientist_accel.append(change / (dt * dt))
                largest = max(largest, change)
    return {
        "scientist": count["s"],
        "creature": count["f"],
        "scientist_accel_m_s2_p95": r3(pct(scientist_accel, 0.95)),
        "largest_scientist_change_m": r3(largest),
    }


def metrics(frames: list[dict], fps: float) -> dict:
    validate_frames(frames)
    if not frames or not math.isfinite(fps) or fps <= 0:
        raise ValueError("motion metrics require frames and a positive finite fps")
    dt = 1.0 / fps
    steps = [b["tick"] - a["tick"] for a, b in zip(frames, frames[1:])
             if b["tick"] > a["tick"]]
    scientists = {}
    for f in frames:
        for k, s in f["scientists"].items():
            counts = scientists.setdefault(k, {"drawn": 0, "bones": [0] * 4})
            if s["drawn"]:
                counts["drawn"] += 1
                for j, bone in enumerate(s["bones"]):
                    counts["bones"][j] += bone is not None
    return {
        "frames": len(frames),
        "ticks": [frames[0]["tick"], frames[-1]["tick"]],
        "clock": {"fps": fps, "step": steps[0] if steps else 0,
                  "advancing_frames": len(steps), "last_step": steps[-1] if steps else 0},
        "foot_slide": foot_slide(frames, dt),
        "reach": reach(frames),
        "view_model": view_model(frames),
        "camera": camera(frames, dt),
        "overlap": overlap(frames),
        "pops": pops(frames, dt),
        "coverage": {"modes": sorted({f["mode"] for f in frames}), "scientists": scientists},
    }


# The gated numbers: (allowed rise over the baseline in the metric's own
# units, on top of RELATIVE of the baseline; the target the motion work
# aims for, from docs/play/reference_bar.md). All are lower-is-better. The
# check enforces the baseline, not the target.
RELATIVE = 0.05
GATES = {
    "foot_slide.speed_cm_s_p95": (2.0, 10.0),
    "foot_slide.per_contact_cm_p95": (1.0, 2.0),
    "reach.at_tick_m_median": (0.02, 0.1),
    "view_model.contact_m_max": (0.02, 0.1),
    "camera.turn_deg_s_p95": (1.0, 120.0),
    "camera.turn_jerk_deg_s3_p95": (10.0, None),
    "camera.jerk_m_s3_p95": (2.0, None),
    "camera.pops": (1, 0),
    "overlap.scientist_pair_share": (0.01, 0.0),
    "overlap.scientist_creature_share": (0.01, 0.0),
    "pops.scientist": (1, 0),
    "pops.creature": (1, 0),
    "pops.scientist_accel_m_s2_p95": (5.0, None),
}


def lookup(m: dict, path: str):
    for part in path.split("."):
        m = m.get(part) if isinstance(m, dict) else None
    return m


def summary(name: str, m: dict) -> str:
    fs, rc, cam, ov, pp = m["foot_slide"], m["reach"], m["camera"], m["overlap"], m["pops"]
    return (
        f"{name}: {m['frames']} frames, ticks {m['ticks'][0]:.0f}-{m['ticks'][1]:.0f}; "
        f"foot slide p95 {fs['speed_cm_s_p95']} cm/s, per contact p95 {fs['per_contact_cm_p95']} cm "
        f"({fs['contacts']} contacts); reach at tick median {rc['at_tick_m_median']} m "
        f"({rc['beats']} beats); view-model contact median {m['view_model']['contact_m_median']} m "
        f"({m['view_model']['beats']} beats); camera {'/'.join(cam['modes'])} turn p95 {cam['turn_deg_s_p95']} deg/s, "
        f"turn jerk p95 {cam['turn_jerk_deg_s3_p95']}, jerk p95 {cam['jerk_m_s3_p95']} m/s3, pops {cam['pops']}; "
        f"overlap {ov['scientist_pair_share']:.0%} pairs, {ov['scientist_creature_share']:.0%} creature; "
        f"pops {pp['scientist']} scientist, {pp['creature']} creature, accel p95 {pp['scientist_accel_m_s2_p95']} m/s2"
    )


def check(results: dict, path: str, update: bool) -> int:
    """Compare each clip's gated numbers with the baseline. A clip must
    have as many frames over the same ticks as when it was recorded, every
    clip in the baseline must be measured, and a number must neither rise
    past its allowance nor appear or vanish (a null baseline is recorded as
    not measured, so a number that now appears needs UPDATE=1)."""
    try:
        baseline = json.load(open(path))
    except FileNotFoundError:
        baseline = {"clips": {}}
    failed = []

    def fail(line: str) -> None:
        failed.append(line)
        print(f"  {line}")

    if not update:
        for name in sorted(set(baseline["clips"]) - set(results)):
            fail(f"{name}: in the baseline but not measured")
    for name, m in results.items():
        if name not in baseline["clips"]:
            if not update:
                fail(f"{name}: no baseline; record one with UPDATE=1")
            continue
        base = baseline["clips"][name]
        span = [m["frames"], m["ticks"]]
        if span != [base.get("frames"), base.get("ticks")]:
            fail(f"{name}: {m['frames']} frames over ticks {m['ticks']}, baseline {base.get('frames')} over {base.get('ticks')}")
        if not update:
            clock = base.get("clock")
            if clock is None:
                fail(f"{name}: baseline has no fixed-clock schedule")
            elif (m["clock"]["advancing_frames"] != clock["advancing_frames"]
                  or any(not math.isclose(m["clock"][key], clock[key], rel_tol=0.001, abs_tol=0.002)
                         for key in ("fps", "step", "last_step"))):
                fail(f"{name}: fixed-clock schedule changed from {clock} to {m['clock']}")
            coverage = base.get("coverage")
            if coverage is None:
                fail(f"{name}: baseline has no case coverage; record it from the reviewed build")
            else:
                if m["coverage"]["modes"] != coverage["modes"]:
                    fail(f"{name}: camera modes changed from {coverage['modes']} to {m['coverage']['modes']}")
                for k, was in coverage["scientists"].items():
                    now = m["coverage"]["scientists"].get(k, {"drawn": 0, "bones": [0] * 4})
                    if now["drawn"] < was["drawn"] or any(a < b for a, b in zip(now["bones"], was["bones"])):
                        fail(f"{name}: lost drawn or bone samples for scientist {k}: {now}, baseline {was}")
            for metric in ("reach.cases", "view_model.cases"):
                required = base.get(metric)
                if required is None:
                    fail(f"{name}: baseline has no {metric} coverage")
                else:
                    missing = {tuple(c) for c in required} - {tuple(c) for c in lookup(m, metric)}
                    if missing:
                        fail(f"{name}: missing {metric}: {sorted(missing)}")
            for case, was in base.get("view_model.contact_m_by_case", {}).items():
                now = m["view_model"]["contact_m_by_case"].get(case)
                if now is None or now > was * (1 + RELATIVE) + 0.02:
                    fail(f"{name}: view-model contact {case}: {now}, baseline {was}")
        for metric, (slack, target) in GATES.items():
            now, was = lookup(m, metric), base.get(metric)
            note = "" if target is None else f" (target {target})"
            if was is None and now is None:
                print(f"  {name} {metric}: not measured, as in the baseline")
            elif was is None:
                fail(f"{name} {metric}: {now} now measured, baseline has none")
            elif now is None:
                fail(f"{name} {metric}: no longer measured (baseline {was})")
            elif now > was * (1 + RELATIVE) + slack:
                fail(f"{name} {metric}: {now} WORSE than baseline {was}{note}")
            else:
                print(f"  {name} {metric}: {now} (baseline {was}){note}")
    if update:
        for name, m in results.items():
            entry = {metric: lookup(m, metric) for metric in GATES}
            entry["frames"], entry["ticks"] = m["frames"], m["ticks"]
            for metric in ("clock", "coverage", "reach.cases", "view_model.cases", "view_model.contact_m_by_case"):
                entry[metric] = lookup(m, metric)
            baseline["clips"][name] = entry
        with open(path, "w") as f:
            json.dump(baseline, f, indent=1, sort_keys=True)
            f.write("\n")
        print(f"baseline written to {path}")
        return 0
    if failed:
        print("MOTION_FAIL")
        for line in failed:
            print("  " + line)
        return 1
    print("MOTION_OK")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("logs", nargs="+")
    parser.add_argument("--json", help="write every clip's metrics here")
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--check", metavar="BASELINE", help="compare the gated numbers with BASELINE")
    parser.add_argument("--update", action="store_true", help="with --check, rewrite the baseline")
    args = parser.parse_args(argv)
    results = {}
    for log in args.logs:
        name = log.rsplit("/", 1)[-1].removesuffix(".log")
        try:
            frames = parse(log)
        except (ValueError, KeyError, TypeError) as error:
            print(f"{log}: invalid motion log: {error}", file=sys.stderr)
            return 1
        if len(frames) < 4:
            print(f"{log}: too few motion lines ({len(frames)})", file=sys.stderr)
            return 1
        try:
            results[name] = metrics(frames, args.fps)
        except (ValueError, KeyError, TypeError) as error:
            print(f"{log}: invalid motion log: {error}", file=sys.stderr)
            return 1
        print(summary(name, results[name]))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(results if len(results) > 1 else next(iter(results.values())), f, indent=1)
    if args.check:
        return check(results, args.check, args.update)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
