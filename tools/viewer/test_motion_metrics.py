"""The motion metrics measure what they name, on synthetic motion logs."""

import json
import copy
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motion_metrics as mm

FPS = 30.0


def frame(i, scientists, camera=None, fauna=None, mode="Follow"):
    cam = camera or {"p": [0.0, 10.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "fov": None, "aspect": None}
    return {"frame": i, "tick": 2.0 * i, "mode": mode, "camera": cam, "scientists": scientists, "fauna": fauna or {}}


def suit(x, z, feet=(0.0, 0.0), wrist=None, reach=None, scale=1.0, drawn=True):
    """A suit at (x, z) whose feet sit at heights `feet` (m) over the root."""
    s = {
        "p": [x, 0.0, z],
        "scale": scale,
        "drawn": drawn,
        "bones": [
            [x - 0.1 * scale, feet[0] * scale, z],
            [x + 0.1 * scale, feet[1] * scale, z],
            wrist or [x, 1.0 * scale, z],
            [x, 1.0 * scale, z],
        ],
    }
    if reach:
        s["reach"] = reach
    if not drawn:
        # The log keeps no position for a suit the frame does not draw.
        s["p"] = None
        s["bones"] = [None] * 4
        s.pop("reach", None)
    return s


def test_still_suit_has_no_slide_pops_or_camera_motion():
    frames = [frame(i, {"0": suit(0.0, 0.0)}) for i in range(30)]
    m = mm.metrics(frames, FPS)
    assert m["foot_slide"]["speed_cm_s_p95"] == 0.0
    assert m["pops"]["scientist"] == 0
    assert m["camera"]["turn_deg_s_p95"] == 0.0
    assert m["camera"]["pops"] == 0


@pytest.mark.parametrize("field,value", [("p", [0, 0]), ("p", [0, "bad", 0]),
                                        ("q", [0, 0, 0, 0]), ("q", [0, 0, 1])])
def test_invalid_camera_transform_cannot_be_measured(field, value):
    frames = [frame(i, {"0": suit(0, 0)}) for i in range(6)]
    frames[3]["camera"][field] = value
    with pytest.raises(ValueError, match="camera"):
        mm.metrics(frames, FPS)


def test_skating_suit_slides_at_its_speed_in_suit_meters():
    # Feet stay down while the suit glides 0.05 m a frame (1.5 m/s), drawn
    # at scale 7: the slide is 150 cm/s whatever the scale.
    frames = [frame(i, {"0": suit(0.05 * 7 * i, 0.0, scale=7.0)}) for i in range(30)]
    fs = mm.metrics(frames, FPS)["foot_slide"]
    assert math.isclose(fs["speed_cm_s_p95"], 150.0, rel_tol=1e-3)
    assert fs["contacts"] == 2
    assert math.isclose(fs["per_contact_cm_max"], 5.0 * 29, rel_tol=1e-3)


def test_lifted_foot_is_not_planted():
    # The right foot is in the air on odd frames, and moves only then.
    frames = []
    for i in range(30):
        lifted = i % 2 == 1
        s = suit(0.0, 0.0, feet=(0.0, 0.3 if lifted else 0.0))
        s["bones"][1][0] += 0.2 * (i // 2)
        frames.append(frame(i, {"0": s}))
    fs = mm.metrics(frames, FPS)["foot_slide"]
    assert fs["speed_cm_s_p95"] == 0.0


def test_view_model_contact_is_measured_at_the_impact():
    target = [0.0, 10.0, -6.0]
    frames = []
    for i in range(20):
        f = frame(i, {"0": suit(0.0, 0.0)}, mode="Ego")
        # The glove closes on the door and touches it at frame 10 (tick 20),
        # the beat's impact; a repel at frame 5 fires from 2 m away.
        off = 0.5 * abs(10 - i)
        f["view_model"] = {"kind": "deposit", "impact": 20.0, "contact": [off, 10.0, -6.0], "target": target}
        frames.append(f)
    frames[5]["view_model"] = {"kind": "repel", "impact": 10.0, "contact": [0.0, 10.0, -6.0 + 2.0 * mm.VIEW_MODEL_UNITS_PER_M], "target": target}
    vm = mm.metrics(frames, FPS)["view_model"]
    assert vm["beats"] == 2
    assert vm["contact_m_median"] == 0.0
    assert math.isclose(vm["by_kind_m_median"]["repel"], 2.0, rel_tol=1e-3)


def test_reach_is_measured_at_the_action_tick():
    target = [1.0, 1.0, 0.0]
    frames = []
    for i in range(20):
        # The wrist closes on the target and touches it at frame 10 (tick 20).
        wrist = [1.0 - 0.1 * abs(10 - i), 1.0, 0.0]
        reach = {"kind": "gather", "tick": 20, "at": target} if i >= 8 else None
        frames.append(frame(i, {"0": suit(0.0, 0.0, wrist=wrist, reach=reach)}))
    r = mm.metrics(frames, FPS)["reach"]
    assert r["beats"] == 1
    assert r["at_tick_m_median"] == 0.0
    assert r["by_kind_m_median"] == {"gather": 0.0}


def test_camera_turn_rate_and_cut():
    frames = []
    for i in range(30):
        yaw = math.radians(3.0 * i)  # 90 degrees a second
        q = [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)]
        x = 0.0 if i < 15 else 5.0  # a 5 m cut at frame 15
        cam = {"p": [x, 1.6, 0.0], "q": q, "fov": 46.69, "aspect": 16 / 9}
        frames.append(frame(i, {"0": suit(0.0, 0.0, drawn=False)}, camera=cam, mode="Ego"))
    cam = mm.metrics(frames, FPS)["camera"]
    assert math.isclose(cam["turn_deg_s_p95"], 90.0, rel_tol=1e-3)
    assert cam["turn_jerk_deg_s3_p95"] < 1e-3 * 90
    assert cam["pops"] == 2  # the velocity jumps in, then out
    assert cam["hfov_deg"] == [75.0]


def test_mode_change_is_not_a_turn():
    frames = []
    for i in range(20):
        q = [0.0, 0.0, 0.0, 1.0] if i < 10 else [0.0, 1.0, 0.0, 0.0]
        cam = {"p": [0.0, 1.6, 0.0], "q": q, "fov": None, "aspect": None}
        frames.append(frame(i, {}, camera=cam, mode="Follow" if i < 10 else "Ego"))
    assert mm.metrics(frames, FPS)["camera"]["turn_deg_s_max"] == 0.0


def test_hidden_suits_count_for_nothing():
    frames = [frame(i, {"0": suit(0.0, 0.0), "1": suit(0.1 * i, 0.0, drawn=False)}) for i in range(10)]
    m = mm.metrics(frames, FPS)
    assert m["overlap"]["scientist_pair_share"] == 0.0
    assert m["pops"]["scientist"] == 0
    assert m["foot_slide"]["speed_cm_s_p95"] == 0.0


def test_overlap_and_pops():
    frames = []
    for i in range(10):
        # Two suits 0.4 m apart (closer than two 0.3 m radii), and a grazer
        # whose core covers the first; the second suit jumps 2 m at frame 5.
        jump = 2.0 if i >= 5 else 0.0
        frames.append(
            frame(
                i,
                {"0": suit(0.0, 0.0), "1": suit(0.4 + jump, 0.0)},
                fauna={"0": {"p": [0.0, 0.0, 1.0], "kind": "grazer", "radius": 2.0}},
            )
        )
    m = mm.metrics(frames, FPS)
    assert m["overlap"]["scientist_pair_share"] == 0.5
    assert math.isclose(m["overlap"]["scientist_pair_depth_m_max"], 0.2, abs_tol=1e-3)
    assert m["overlap"]["scientist_creature_share"] == 1.0
    assert m["pops"]["scientist"] == 2
    assert m["pops"]["creature"] == 0


def walking(n=30, step=0.01, bones=True, reach=False):
    frames = []
    for i in range(n):
        s = suit(step * i, 0.0, reach={"kind": "gather", "tick": 20, "at": [1.0, 1.0, 0.0]} if reach else None)
        if not bones:
            s["bones"] = [None] * 4
        frames.append(frame(i, {"0": s}))
    return mm.metrics(frames, FPS)


def recorded(tmp_path, **clips):
    baseline = tmp_path / "baseline.json"
    assert mm.check(clips, str(baseline), update=True) == 0
    return str(baseline)


def test_check_passes_at_baseline_and_fails_on_regression(tmp_path, capsys):
    baseline = recorded(tmp_path, clip=walking())
    assert mm.check({"clip": walking()}, baseline, update=False) == 0
    assert mm.check({"clip": walking(step=0.1)}, baseline, update=False) == 1
    assert "MOTION_FAIL" in capsys.readouterr().out
    stored = json.loads(Path(baseline).read_text())["clips"]["clip"]
    assert stored["frames"] == 30 and stored["foot_slide.speed_cm_s_p95"] is not None


def test_check_fails_when_a_measured_number_vanishes(tmp_path, capsys):
    # Lost bone tags or beat targets leave the foot and reach numbers empty.
    baseline = recorded(tmp_path, clip=walking(reach=True))
    assert mm.check({"clip": walking(bones=False)}, baseline, update=False) == 1
    out = capsys.readouterr().out
    assert "foot_slide.speed_cm_s_p95: no longer measured" in out
    assert "reach.at_tick_m_median: no longer measured" in out


def test_check_fails_when_a_number_appears_without_a_baseline(tmp_path, capsys):
    baseline = recorded(tmp_path, clip=walking())
    assert mm.check({"clip": walking(reach=True)}, baseline, update=False) == 1
    assert "now measured, baseline has none" in capsys.readouterr().out


def test_check_fails_on_a_short_or_missing_clip(tmp_path, capsys):
    baseline = recorded(tmp_path, clip=walking(), other=walking())
    # Cut short: fewer frames lower every number, so only the count shows it.
    assert mm.check({"clip": walking(n=10), "other": walking()}, baseline, update=False) == 1
    assert "10 frames" in capsys.readouterr().out
    assert mm.check({"clip": walking()}, baseline, update=False) == 1
    assert "other: in the baseline but not measured" in capsys.readouterr().out
    assert mm.check({"clip": walking(), "other": walking(), "new": walking()}, baseline, update=False) == 1


def test_motion_check_fails_when_the_viewer_fails(tmp_path):
    viewer = tmp_path / "viewer"
    viewer.write_text("#!/bin/sh\necho crashed\nexit 3\n")
    viewer.chmod(0o755)
    script = Path(__file__).resolve().parent / "motion_check.sh"
    run = subprocess.run(
        ["bash", str(script), str(viewer), str(tmp_path / "out")],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHON": sys.executable},
    )
    assert run.returncode == 1
    assert "clip failed: iso_follow" in run.stdout
    assert "MOTION_FAIL" in run.stdout


def test_parse_reads_motion_lines_among_other_output(tmp_path):
    log = tmp_path / "clip.log"
    lines = ["clip frame 1 tick 2.000 camera 0 0 0", "INFO something"]
    lines += ["motion " + json.dumps(frame(i, {})) for i in (0, 1)]
    log.write_text("\n".join(lines) + "\n")
    assert [f["frame"] for f in mm.parse(str(log))] == [0, 1]


@pytest.mark.parametrize("change", ["duplicate", "reorder", "missing", "tick", "nan"])
def test_malformed_sequence_is_rejected(change):
    frames = [frame(i, {"0": suit(0.0, 0.0)}) for i in range(30)]
    if change == "duplicate":
        frames[10] = copy.deepcopy(frames[9])
    elif change == "reorder":
        frames[10], frames[11] = frames[11], frames[10]
    elif change == "missing":
        frames.pop(10)
    elif change == "tick":
        frames[10]["tick"] = frames[9]["tick"]
    else:
        frames[10]["camera"]["p"][0] = math.nan
    with pytest.raises(ValueError):
        mm.metrics(frames, FPS)


def test_a_clip_can_hold_the_final_tick():
    frames = [frame(i, {}) for i in range(30)]
    for f in frames[20:]:
        f["tick"] = frames[19]["tick"]
    assert mm.metrics(frames, FPS)["frames"] == 30


def test_faster_clip_then_early_hold_cannot_match_baseline(tmp_path):
    frames = [frame(i, {"0": suit(0.0, 0.0)}) for i in range(30)]
    baseline = recorded(tmp_path, clip=mm.metrics(frames, FPS))
    for f in frames:
        f["tick"] = min(4.0 * f["frame"], 58.0)
    assert mm.check({"clip": mm.metrics(frames, FPS)}, baseline, False) == 1


def test_fixed_clock_keeps_its_final_clamp_and_frame_rate(tmp_path):
    frames = [frame(i, {}) for i in range(30)]
    for f in frames:
        f["tick"] = min(f["tick"], 37.0)
    baseline = recorded(tmp_path, clip=mm.metrics(frames, FPS))
    assert mm.check({"clip": mm.metrics(frames, FPS)}, baseline, False) == 0
    assert mm.check({"clip": mm.metrics(frames, FPS / 2)}, baseline, False) == 1


@pytest.mark.parametrize("field", ["contact", "target", "reach", "creature"])
def test_all_measured_world_vectors_have_exactly_three_coordinates(field):
    frames = [frame(i, {"0": suit(0, 0)}) for i in range(30)]
    malformed = [0, 0, 0, 999]
    if field in ("contact", "target"):
        frames[0]["view_model"] = {"contact": [0, 0, 0], "target": [0, 0, 0]}
        frames[0]["view_model"][field] = malformed
    elif field == "reach":
        frames[0]["scientists"]["0"]["reach"] = {"at": malformed}
    else:
        frames[0]["fauna"]["1"] = {"p": malformed}
    with pytest.raises(ValueError, match="invalid"):
        mm.metrics(frames, FPS)


@pytest.mark.parametrize("change", ["camera", "hidden", "bone", "deposit"])
def test_check_rejects_lost_case_coverage(tmp_path, change):
    frames = [frame(i, {"0": suit(0.0, 0.0)}) for i in range(30)]
    for f in frames:
        kind, tick = ("gather", 20) if f["frame"] < 20 else ("deposit", 40)
        f["scientists"]["0"]["reach"] = {"kind": kind, "tick": tick, "at": [0.0, 1.0, 0.0]}
    baseline = recorded(tmp_path, clip=mm.metrics(frames, FPS))
    changed = copy.deepcopy(frames)
    for f in changed:
        if change == "camera":
            f["mode"] = "Ego"
        elif change == "hidden" and f["frame"] >= 3:
            f["scientists"]["0"] = suit(0.0, 0.0, drawn=False)
        elif change == "bone" and f["frame"] >= 3:
            f["scientists"]["0"]["bones"][0] = None
        elif change == "deposit" and f["frame"] >= 20:
            f["scientists"]["0"].pop("reach")
    assert mm.check({"clip": mm.metrics(changed, FPS)}, baseline, False) == 1


@pytest.mark.parametrize("change", ["missing", "distance"])
def test_check_rejects_lost_or_distant_view_model_contact(tmp_path, change):
    frames = [frame(i, {}, mode="Ego") for i in range(30)]
    for f in frames:
        f["view_model"] = {"kind": "deposit", "impact": 20.0,
                           "contact": [0.0, 1.0, 0.0], "target": [0.0, 1.0, 0.0]}
    baseline = recorded(tmp_path, clip=mm.metrics(frames, FPS))
    changed = copy.deepcopy(frames)
    for f in changed:
        if change == "missing":
            f.pop("view_model")
        else:
            f["view_model"]["contact"][0] = 1000.0
    assert mm.check({"clip": mm.metrics(changed, FPS)}, baseline, False) == 1


def test_repel_distance_is_reported_without_requiring_physical_contact(tmp_path):
    frames = [frame(i, {}, mode="Ego") for i in range(30)]
    for f in frames:
        f["view_model"] = {"kind": "repel", "impact": 20.0,
                           "contact": [0.0, 1.0, 0.0], "target": [0.0, 1.0, 10.0]}
    baseline = recorded(tmp_path, clip=mm.metrics(frames, FPS))
    for f in frames:
        f["view_model"]["target"][2] = 100.0
    assert mm.check({"clip": mm.metrics(frames, FPS)}, baseline, False) == 0
