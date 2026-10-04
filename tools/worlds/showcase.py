#!/usr/bin/env python3
"""Capture a gallery and motion reel from actual granted-seat recordings.

Run capture.py first. This tool stages no world state and invents no activity.
The curated recordings use a scripted legal controller, not human playtests.
Radio audio is added only at an actual delivered message matching its sender
and text. Requires a native viewer, a display and ffmpeg.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.worlds.collection import MISSIONS

CLIPS = (
    ("changing_habitat", "ego", 60),
    ("living_colony", "follow", 245),
    ("reconnect_expedition", "ego", 1400),
    ("field_emergency", "follow", 430),
    ("research_fieldwork", "follow", 465),
    ("conflicting_reports", "full", 2000),
)
SHOT_SIZE = (1920, 1080)
CLIP_SIZE = (1280, 720)
CAMERAS = ("full", "follow", "ego")
# Helmet shots show actual work instead of a late, idle view of the camp.
# These are recorded playheads, not staged poses or injected world state.
HELMET_TICKS = {
    "first_supply": 50,
    "changing_habitat": 50,
    "living_colony": 250,
    "reconnect_expedition": 310,
    "field_emergency": 475,
    "research_fieldwork": 540,
    "conflicting_reports": 50,
}


def clip_selection(value):
    try:
        name, camera, tick = value.split(":")
        tick = int(tick)
        if name not in MISSIONS or camera not in CAMERAS or tick < 0:
            raise ValueError
        return name, camera, tick
    except ValueError:
        raise argparse.ArgumentTypeError("Use MISSION:full|follow|ego:NONNEGATIVE_TICK") from None


def shot_ticks(names, at_tick=None, selections=None):
    ticks = {(name, camera): (at_tick if at_tick is not None else
                              HELMET_TICKS.get(name, 2100) if camera == "ego" else 2100)
             for name in names for camera in CAMERAS}
    for name, camera, tick in selections or []:
        if name not in names:
            raise ValueError(f"The shot's mission {name} is not in the gallery.")
        ticks[name, camera] = tick
    return ticks


def recording_views(path):
    with path.open() as stream:
        return [row for line in stream if (row := json.loads(line)).get("type") == "view"]


def check_range(rows, start, stop, source):
    ticks = [row["tick"] for row in rows]
    if not ticks or start < min(ticks) or stop > max(ticks):
        bounds = f"{min(ticks)} through {max(ticks)}" if ticks else "no granted views"
        raise ValueError(f"{source}: requested ticks {start:g} through {stop:g}, recorded {bounds}")


def check_image(path, size=SHOT_SIZE):
    from PIL import Image, ImageStat
    with Image.open(path) as image:
        image.load()
        if image.size != size:
            raise ValueError(f"{path}: expected {size}, received {image.size}")
        if max(ImageStat.Stat(image.convert("RGB")).stddev) < .5:
            raise ValueError(f"{path}: blank rendered image")


def check_raw(path, frames):
    expected = CLIP_SIZE[0] * CLIP_SIZE[1] * 4 * frames
    if path.stat().st_size != expected:
        raise ValueError(f"{path}: expected {frames} complete RGBA frames ({expected} bytes), "
                         f"received {path.stat().st_size} bytes")


def check_movie(path, frames):
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,nb_read_frames", "-of", "json", str(path)],
        capture_output=True, text=True, check=True)
    streams = json.loads(probe.stdout).get("streams", [])
    if len(streams) != 1 or (streams[0]["width"], streams[0]["height"]) != CLIP_SIZE:
        raise ValueError(f"{path}: missing video or wrong encoded dimensions")
    if int(streams[0].get("nb_read_frames", 0)) != frames:
        raise ValueError(f"{path}: expected {frames} decoded frames, received "
                         f"{streams[0].get('nb_read_frames')}")


def delivered(rows, start, stop):
    phrases = json.loads((ROOT / "tools/viewer/radio/phrases.json").read_text())
    seen = set()
    for row in rows:
        for message in row["obs"].get("radio", []):
            tick = message["received_tick"]
            text = message["payload"].get("Note", {}).get("text")
            key = (message["sender"], message["tick"], text)
            if key in seen or not start <= tick < stop:
                continue
            seen.add(key)
            for phrase in phrases:
                if phrase["sender"] == key[0] and phrase["text"] == text:
                    yield tick, ROOT / f"thaw-viewer/assets/audio/radio_{phrase['id']}.ogg"


def run(command, log, outputs=(), cwd=ROOT / "thaw-viewer"):
    for path in outputs:
        path.unlink(missing_ok=True)
    with log.open("w") as stream:
        subprocess.run([str(v) for v in command], cwd=cwd,
                       stdout=stream, stderr=subprocess.STDOUT, check=True)


def gallery(output, names):
    from PIL import Image, ImageDraw, ImageFont
    cameras = (("full", "Expedition overview"), ("follow", "Isometric crew"),
               ("ego", "Helmet view"))
    width, height, label = 522, 284, 29
    sheet = Image.new("RGB", (width * 3, label + len(names) * (height + label)), "#101820")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        font = ImageFont.load_default(size=16)
    for column, (camera, title) in enumerate(cameras):
        draw.text((column * width + 10, 6), title, font=font, fill="white")
        for row, name in enumerate(names):
            y = label + row * (height + label)
            draw.text((column * width + 10, y + 6), MISSIONS[name][0], font=font, fill="white")
            check_image(output / f"{name}_{camera}.png")
            with Image.open(output / f"{name}_{camera}.png") as frame:
                sheet.paste(frame.convert("RGB").resize((width, height), Image.Resampling.LANCZOS),
                            (column * width, y + label))
    sheet.save(output / "worlds.jpg", quality=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--viewer", type=Path, required=True)
    parser.add_argument("--captures", type=Path, default=ROOT / "target/play-tour-captures")
    parser.add_argument("--output", type=Path, default=ROOT / "target/play-showcase")
    parser.add_argument("--shots-only", action="store_true")
    parser.add_argument("--mission", action="append", choices=tuple(MISSIONS),
                        help="Include this mission; repeat for several. Defaults to all non-control missions.")
    parser.add_argument("--at-tick", type=int,
                        help="Use one gallery playhead for every camera instead of the curated work moments.")
    parser.add_argument("--shot", action="append", type=clip_selection,
                        help="Set a recorded MISSION:CAMERA:TICK gallery shot; repeat to override individual views.")
    parser.add_argument("--clip", action="append", type=clip_selection,
                        help="Add a recorded MISSION:CAMERA:TICK excerpt; replaces default excerpts.")
    parser.add_argument("--clip-seconds", type=int, default=4)
    args = parser.parse_args()
    viewer, captures, output = args.viewer.resolve(), args.captures.resolve(), args.output.resolve()
    if (args.at_tick is not None and args.at_tick < 0) or args.clip_seconds <= 0:
        parser.error("The gallery tick must be nonnegative and clip seconds positive.")
    output.mkdir(parents=True, exist_ok=True)
    # A failed rerun must not leave a previous finished gallery or reel.
    for filename in ("worlds.jpg", "richer-worlds.mp4", "commands.json", "README.txt"):
        (output / filename).unlink(missing_ok=True)
    commands = []
    names = list(dict.fromkeys(args.mission or
                              [name for name in MISSIONS if name != "conflicting_reports_null"]))
    try:
        moments = shot_ticks(names, args.at_tick, args.shot)
    except ValueError as error:
        parser.error(str(error))
    clips = args.clip if args.clip is not None else [clip for clip in CLIPS if clip[0] in names]
    if not args.shots_only and not clips:
        parser.error("No default motion excerpt for these missions. Supply --clip or --shots-only.")
    needed = list(dict.fromkeys(names + ([] if args.shots_only else [clip[0] for clip in clips])))
    recordings = {name: recording_views(captures / name / "seat.jsonl") for name in needed}
    for (name, _), tick in moments.items():
        check_range(recordings[name], tick, tick, name)
    if not args.shots_only:
        for name, _, start in clips:
            check_range(recordings[name], start, start + args.clip_seconds * 30, name)
    for name in names:
        source = captures / name / "seat.jsonl"
        for camera in ("full", "follow", "ego"):
            stem = f"{name}_{camera}"
            image = output / f"{stem}.png"
            command = [viewer, "--seat-capture", source, "--at-tick", moments[name, camera],
                       "--camera", camera, "--world-only", "--screenshot-size", "1920x1080",
                       "--wait-frames", "30", "--screenshot", output / f"{stem}.png"]
            run(command, output / f"{stem}.log", outputs=[image])
            check_image(image)
            commands.append([str(v) for v in command])
            print(f"Captured {MISSIONS[name][0]} in {camera}.", flush=True)
    gallery(output, names)
    if not args.shots_only:
        movies = []
        frames = args.clip_seconds * 30
        for index, (name, camera, start) in enumerate(clips):
            source = captures / name / "seat.jsonl"
            stem = f"{index:02d}_{name}_{camera}_{start}"
            raw = output / f"{stem}.rgba"
            command = [viewer, "--seat-capture", source, "--at-tick", start,
                       "--camera", camera, "--screenshot-size", "1280x720", "--clip", raw,
                       "--clip-seconds", args.clip_seconds, "--clip-fps", "30", "--clip-speed", "30"]
            run(command, output / f"{stem}_motion.log", outputs=[raw])
            check_raw(raw, frames)
            commands.append([str(v) for v in command])
            caption = output / f"{stem}_caption.txt"
            camera_label = {"full": "Expedition overview", "follow": "Isometric crew", "ego": "Helmet view"}[camera]
            caption.write_text(f"{MISSIONS[name][0]} | {camera_label}\nRecorded scripted play | 30 simulation ticks per second")
            movie = output / f"{stem}.mp4"
            ffmpeg = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgba",
                      "-video_size", "1280x720", "-framerate", "30", "-i", raw,
                      "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
            radio = list(delivered(recordings[name], start, start + args.clip_seconds * 30))
            for _, path in radio:
                ffmpeg += ["-i", path]
            filters = [f"[0:v]drawtext=textfile='{caption.name}':expansion=none:fontsize=20:"
                       "fontcolor=white:box=1:boxcolor=black@0.65:x=12:y=h-65[v]"]
            sounds = ["[1:a]"]
            for index, (tick, _) in enumerate(radio, 2):
                delay = round((tick - start) / 30 * 1000)
                filters.append(f"[{index}:a]adelay={delay}:all=1[a{index}]")
                sounds.append(f"[a{index}]")
            filters.append("".join(sounds) + f"amix=inputs={len(sounds)}:normalize=0[a]")
            ffmpeg += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]", "-t", args.clip_seconds,
                       "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", movie]
            run(ffmpeg, output / f"{stem}_encode.log", outputs=[movie], cwd=output)
            check_movie(movie, frames)
            raw.unlink()
            movies.append(movie)
            print(f"Captured {MISSIONS[name][0]} motion; {len(radio)} matching deliveries.", flush=True)
        playlist = output / "concat.txt"
        playlist.write_text("".join(f"file '{movie.name}'\n" for movie in movies))
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", playlist,
             "-c", "copy", "-movflags", "+faststart", output / "richer-worlds.mp4"], output / "reel.log")
        check_movie(output / "richer-worlds.mp4", frames * len(clips))
    (output / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    (output / "README.txt").write_text(
        "Actual native rendering of granted-seat recordings. Scripted controllers, not human playtests.\n"
        "World-only screenshots at recorded playheads in commands.json; motion retains the recorded HUD.\n"
        "The reel has no music; any voice comes from an actual matching delivered radio phrase.\n"
        "Viewer commands and their logs are included. See docs/play/richer_worlds.md for limits.\n")


if __name__ == "__main__":
    main()
