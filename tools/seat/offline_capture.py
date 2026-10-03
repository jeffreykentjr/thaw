#!/usr/bin/env python3
"""Render one exact post-tick seat frame with the existing native viewer.

Only recorded SeatServerMessage rows reach ``--seat-capture``. The full world
snapshot is checked and hashed for lineage, then kept out of the viewer input.
An optional second snapshot can change hidden route truth to test pixel
invariance while the filtered seat prefix stays byte-identical.

``--camera follow`` (the default) renders the isometric follow camera on the
seat's scientist. ``--camera ego`` renders the first-person camera from the
seat's scientist's eye, world only (no HUD). Reports name the camera and its
projection from the allowlist in ``tools.pixel.lerobot_schema``.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import msgpack
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.engine.snapshot import snapshot_header  # noqa: E402
from tools.engine.witness import canonical_snapshot  # noqa: E402
from tools.pixel.lerobot_schema import CAMERAS  # noqa: E402

# Capture camera modes: the reported camera name and the extra viewer flags.
CAMERA_MODES = {
    "follow": {"camera": "scientist_follow_snap", "viewer_args": ()},
    "ego": {"camera": "scientist_ego", "viewer_args": ("--camera", "ego", "--world-only")},
}


def camera_record(mode: str) -> dict:
    """Report fields for a capture camera mode, or refuse an unknown mode."""
    if mode not in CAMERA_MODES:
        raise ValueError(f"unknown capture camera mode: {mode!r}")
    name = CAMERA_MODES[mode]["camera"]
    return {"camera": name, "projection": dict(CAMERAS[name]["projection"]),
            "world_only": CAMERAS[name]["world_only"]}


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def seat_prefix(path: Path, *, seat: int, tick: int) -> tuple[bytes, dict]:
    """Original seat messages through the last view of exactly ``tick``."""
    messages = []
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("dir") is not None:
            if row["dir"] != "out":
                continue
            row = row.get("msg") or {}
        if not isinstance(row, dict) or row.get("type") not in {
                "hello", "view", "clock", "turn", "result", "error", "queue", "end", "pong"}:
            raise ValueError(f"line {line_number} is not a seat server message")
        messages.append(row)
    hello_indices = [i for i, row in enumerate(messages) if row["type"] == "hello"]
    if not hello_indices:
        raise ValueError("capture needs a seat hello")
    hello_index = hello_indices[0]
    hello = messages[hello_index]
    if int(hello["seat"]) != seat:
        raise ValueError(f"capture seat {hello['seat']} != requested seat {seat}")
    if any(int(messages[i]["seat"]) != seat or
           messages[i]["session_id"] != hello["session_id"] for i in hello_indices):
        raise ValueError("capture changes seat or session at a repeated hello")
    choices = [(i, row) for i, row in enumerate(messages) if i > hello_index
               and row["type"] == "view" and int(row["tick"]) == tick]
    if not choices:
        raise ValueError(f"no filtered post-tick view for tick {tick}")
    selected_index, selected = choices[-1]
    if int(selected["obs"]["tick"]) != tick:
        raise ValueError("selected seat view and observation ticks differ")
    if any(row["type"] == "end" for row in messages[hello_index:selected_index + 1]):
        raise ValueError("capture prefix contains an end message and postgame overlay")
    views = [row for row in messages[hello_index:selected_index + 1]
             if row["type"] == "view"]
    for view in views:
        obs = view.get("obs")
        agent = obs.get("agent") if isinstance(obs, dict) else None
        if not isinstance(agent, dict) or agent.get("id") != seat:
            raise ValueError("seat view scientist differs from requested seat")
        if obs.get("tick") != view.get("tick"):
            raise ValueError("seat view and observation ticks differ")
    if any(int(a["tick"]) > int(b["tick"]) for a, b in zip(views, views[1:])):
        raise ValueError("seat views go backward in time")
    prefix = b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\n"
                      for row in messages[hello_index:selected_index + 1])
    return prefix, selected


def _world_record(snapshot: bytes, tick: int) -> dict:
    header = snapshot_header(snapshot)
    if header["tick"] != tick:
        raise ValueError(f"world snapshot tick {header['tick']} != seat view tick {tick}")
    return {"tick": tick, "raw_sha256": _sha256(snapshot),
            "canonical_sha256": _sha256(canonical_snapshot(snapshot)),
            "seed": header["seed"], "config_fingerprint": header["config_fingerprint"]}


def hidden_route_delta(first: bytes, second: bytes, view: dict) -> list[int]:
    """Require only unseen route components to differ between two worlds."""
    a = msgpack.unpackb(first, raw=False, strict_map_key=False)
    b = msgpack.unpackb(second, raw=False, strict_map_key=False)
    a_routes = a["entities"].pop("routes")
    b_routes = b["entities"].pop("routes")
    if a != b or len(a_routes) != len(b_routes):
        raise ValueError("worlds differ outside route components")
    visible = {int(route["route_id"]) for route in view["obs"]["visible_routes"]
               if route.get("route_id") is not None}
    changed = []
    for old, new in zip(a_routes, b_routes):
        old_id = int(old["components"]["route_id"])
        if old_id != int(new["components"]["route_id"]) or old["entity"] != new["entity"]:
            raise ValueError("route identity or order differs")
        if old != new:
            if old_id in visible:
                raise ValueError(f"visible route {old_id} changed")
            changed.append(old_id)
    if len(changed) != 1:
        raise ValueError("negative pair must change exactly one hidden route")
    return changed


def _render(viewer: Path, prefix: bytes, *, tick: int, seat: int,
            size: tuple[int, int], wait_frames: int, output: Path,
            camera: str = "follow") -> dict:
    width, height = size
    camera_record(camera)
    if width < 640 or height < 480:
        raise ValueError("viewer offscreen capture requires at least 640x480")
    if wait_frames < 2:
        raise ValueError("wait_frames must allow the seat scene to initialize")
    if not viewer.is_file():
        raise ValueError(f"viewer binary missing: {viewer}")
    with tempfile.TemporaryDirectory(prefix="thaw_p6_seat_") as scratch:
        input_path = Path(scratch) / "seat.jsonl"
        shot_path = Path(scratch) / "frame.png"
        input_path.write_bytes(prefix)
        command = [str(viewer), "--seat-capture", str(input_path),
                   "--at-tick", str(tick), "--follow", str(seat),
                   "--screenshot", str(shot_path), "--screenshot-size",
                   f"{width}x{height}", "--wait-frames", str(wait_frames),
                   *CAMERA_MODES[camera]["viewer_args"]]
        result = subprocess.run(command, cwd=ROOT / "thaw-viewer",
                                capture_output=True, text=True, timeout=90, check=False)
        if result.returncode != 0 or not shot_path.is_file():
            raise RuntimeError(f"viewer capture failed ({result.returncode}): "
                               f"{result.stderr[-1600:]}")
        with Image.open(shot_path) as image:
            pixels = image.convert("RGBA")
            if pixels.size != size:
                raise RuntimeError(f"viewer wrote {pixels.size}, expected {size}")
            if pixels.getcolors(maxcolors=16) is not None:
                raise RuntimeError("viewer wrote an empty or incomplete frame")
            pixel_sha256 = _sha256(pixels.tobytes())
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(shot_path, output)
    return {"png": str(output), "png_sha256": _sha256(output.read_bytes()),
            "pixel_sha256": pixel_sha256, "size": [width, height]}


def capture(*, seat_messages: Path, world_snapshot: Path, viewer_binary: Path,
            seat: int, tick: int, size: tuple[int, int], out_dir: Path,
            wait_frames: int = 120, alternate_hidden_snapshot: Path | None = None,
            camera: str = "follow") -> dict:
    """Capture one seat image, optionally proving a hidden-route pixel control."""
    camera_fields = camera_record(camera)
    if out_dir.exists():
        raise ValueError(f"output directory already exists: {out_dir}")
    prefix, view = seat_prefix(seat_messages, seat=seat, tick=tick)
    first = world_snapshot.read_bytes()
    world = _world_record(first, tick)
    alternate = None
    changed_routes = None
    if alternate_hidden_snapshot is not None:
        second = alternate_hidden_snapshot.read_bytes()
        alternate = _world_record(second, tick)
        if (alternate["seed"], alternate["config_fingerprint"]) != (
                world["seed"], world["config_fingerprint"]):
            raise ValueError("negative pair seed or config fingerprint differs")
        changed_routes = hidden_route_delta(first, second, view)
    out_dir.mkdir(parents=True)
    frame = _render(viewer_binary.resolve(), prefix, tick=tick, seat=seat,
                    size=size, wait_frames=wait_frames,
                    output=out_dir / f"seat_{seat}_tick_{tick:08d}.png",
                    camera=camera)
    negative = None
    if alternate is not None:
        other = _render(viewer_binary.resolve(), prefix, tick=tick, seat=seat,
                        size=size, wait_frames=wait_frames,
                        output=out_dir / f"seat_{seat}_tick_{tick:08d}_hidden_changed.png",
                        camera=camera)
        negative = {"changed_hidden_routes": changed_routes,
                    "seat_prefix_sha256": _sha256(prefix),
                    "alternate_world": alternate, "alternate_frame": other,
                    "pixels_equal": frame["pixel_sha256"] == other["pixel_sha256"]}
    report = {"schema_version": 1, "seat": seat, "tick": tick,
              "sim_time": view["obs"]["sim_time"],
              "selected_view_seq": view["seq"],
              "seat_messages_sha256": _sha256(seat_messages.read_bytes()),
              "seat_prefix_sha256": _sha256(prefix),
              "selected_view_sha256": _sha256(json.dumps(view, sort_keys=True).encode()),
              "viewer_binary_sha256": _sha256(viewer_binary.read_bytes()),
              "world": world, "frame": frame, "hidden_route_control": negative,
              "truth_overlays": False, **camera_fields,
              "passed": negative is None or negative["pixels_equal"]}
    report["status"] = "captured" if report["passed"] else "failed"
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def capture_series(*, seat_messages: Path, snapshot_dir: Path, viewer_binary: Path,
                   seat: int, ticks: list[int], interval: int, size: tuple[int, int],
                   out_dir: Path, wait_frames: int = 120,
                   workers: int = 1, camera: str = "follow") -> dict:
    """Render an exact, evenly spaced tick schedule from a P6.1 snapshot dir."""
    camera_fields = camera_record(camera)
    if out_dir.exists():
        raise ValueError(f"output directory already exists: {out_dir}")
    if interval < 1 or not ticks or ticks != sorted(set(ticks)):
        raise ValueError("capture ticks must be sorted, unique and interval positive")
    if type(workers) is not int or workers not in (1, 2):
        raise ValueError("capture workers must be 1 or 2")
    if any(right - left != interval for left, right in zip(ticks, ticks[1:])):
        raise ValueError("capture ticks do not follow the declared interval")
    # Validate every source before writing any frame. A missing tick is never
    # filled by holding an earlier image or interpolating a later view.
    for tick in ticks:
        seat_prefix(seat_messages, seat=seat, tick=tick)
        snapshot = snapshot_dir / f"tick_{tick:08d}.msgpack"
        _world_record(snapshot.read_bytes(), tick)
    out_dir.mkdir(parents=True)
    def capture_tick(tick: int) -> dict:
        return capture(
            seat_messages=seat_messages,
            world_snapshot=snapshot_dir / f"tick_{tick:08d}.msgpack",
            viewer_binary=viewer_binary, seat=seat, tick=tick, size=size,
            out_dir=out_dir / f"tick_{tick:08d}", wait_frames=wait_frames,
            camera=camera)

    # Every viewer has its own input and output path. map retains tick order in
    # the report even when the independent native renderers finish out of order.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        frames = list(pool.map(capture_tick, ticks))
    report = {"schema_version": 1, "seat": seat, "ticks": ticks,
              "interval_ticks": interval, "size": list(size), "frames": frames,
              **camera_fields,
              "passed": all(frame["passed"] for frame in frames)}
    report["status"] = "captured" if report["passed"] else "failed"
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seat-messages", required=True, type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--world-snapshot", type=Path)
    source.add_argument("--snapshot-dir", type=Path)
    parser.add_argument("--viewer-binary", required=True, type=Path)
    parser.add_argument("--seat", required=True, type=int)
    parser.add_argument("--tick", type=int)
    parser.add_argument("--ticks", help="comma-separated exact ticks for --snapshot-dir")
    parser.add_argument("--interval", type=int,
                        help="declared spacing in sim ticks for --ticks")
    parser.add_argument("--size", default="1440x860")
    parser.add_argument("--wait-frames", default=120, type=int)
    parser.add_argument("--workers", default=1, type=int,
                        help="one renderer by default; two trade memory for speed")
    parser.add_argument("--alternate-hidden-snapshot", type=Path)
    parser.add_argument("--camera", choices=sorted(CAMERA_MODES), default="follow",
                        help="follow: isometric follow camera; ego: first person, "
                             "world only")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    out_preexisted = args.out_dir.exists()
    try:
        size = tuple(int(part) for part in args.size.split("x"))
        if len(size) != 2:
            raise ValueError("size must be WxH")
        if args.world_snapshot is not None:
            if args.tick is None or args.ticks or args.interval is not None:
                raise ValueError("--world-snapshot needs --tick and no series flags")
            report = capture(seat_messages=args.seat_messages,
                             world_snapshot=args.world_snapshot,
                             viewer_binary=args.viewer_binary, seat=args.seat,
                             tick=args.tick, size=size, wait_frames=args.wait_frames,
                             out_dir=args.out_dir,
                             alternate_hidden_snapshot=args.alternate_hidden_snapshot,
                             camera=args.camera)
        else:
            if args.tick is not None or args.alternate_hidden_snapshot is not None \
                    or not args.ticks or args.interval is None:
                raise ValueError("--snapshot-dir needs --ticks and --interval only")
            ticks = [int(value) for value in args.ticks.split(",")]
            report = capture_series(
                seat_messages=args.seat_messages, snapshot_dir=args.snapshot_dir,
                viewer_binary=args.viewer_binary, seat=args.seat, ticks=ticks,
                interval=args.interval, size=size, out_dir=args.out_dir,
                wait_frames=args.wait_frames, workers=args.workers,
                camera=args.camera)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        if not out_preexisted:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "report.json").write_text(json.dumps({
                "schema_version": 1, "status": "blocked", "seat": args.seat,
                "tick": args.tick, "ticks": args.ticks, "camera": args.camera,
                "reason": str(exc),
            }, indent=2, sort_keys=True) + "\n")
        print(f"OFFLINE CAPTURE FAILED: {exc}", file=sys.stderr)
        return 2
    print(f"{'PASS' if report['passed'] else 'FAIL'}: seat {args.seat} "
          f"ticks {report.get('ticks', [args.tick])}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
