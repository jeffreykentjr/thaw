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
    ("reconnect_expedition", "follow", 180),
    ("field_emergency", "ego", 430),
    ("conflicting_reports", "full", 2000),
)


def delivered(recording, start, stop):
    phrases = json.loads((ROOT / "tools/viewer/radio/phrases.json").read_text())
    seen = set()
    for line in recording.read_text().splitlines():
        row = json.loads(line)
        if row.get("type") != "view":
            continue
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


def run(command, log):
    with log.open("w") as stream:
        subprocess.run([str(v) for v in command], cwd=ROOT / "thaw-viewer",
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
    args = parser.parse_args()
    viewer, captures, output = args.viewer.resolve(), args.captures.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    commands = []
    names = [name for name in MISSIONS if name != "conflicting_reports_null"]
    for name in names:
        source = captures / name / "seat.jsonl"
        for camera in ("full", "follow", "ego"):
            stem = f"{name}_{camera}"
            command = [viewer, "--seat-capture", source, "--at-tick", "2100",
                       "--camera", camera, "--world-only", "--screenshot-size", "1920x1080",
                       "--wait-frames", "30", "--screenshot", output / f"{stem}.png"]
            run(command, output / f"{stem}.log")
            commands.append([str(v) for v in command])
            print(f"Captured {MISSIONS[name][0]} in {camera}.", flush=True)
    gallery(output, names)
    if not args.shots_only:
        movies = []
        for name, camera, start in CLIPS:
            source = captures / name / "seat.jsonl"
            raw = output / f"{name}.rgba"
            command = [viewer, "--seat-capture", source, "--at-tick", start,
                       "--camera", camera, "--screenshot-size", "1280x720", "--clip", raw,
                       "--clip-seconds", "4", "--clip-fps", "30", "--clip-speed", "30"]
            run(command, output / f"{name}_motion.log")
            commands.append([str(v) for v in command])
            caption = output / f"{name}_caption.txt"
            camera_label = {"full": "Expedition overview", "follow": "Isometric crew", "ego": "Helmet view"}[camera]
            caption.write_text(f"{MISSIONS[name][0]} | {camera_label}\nRecorded scripted play | 30 simulation ticks per second")
            movie = output / f"{name}.mp4"
            ffmpeg = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgba",
                      "-video_size", "1280x720", "-framerate", "30", "-i", raw,
                      "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
            radio = list(delivered(source, start, start + 120))
            for _, path in radio:
                ffmpeg += ["-i", path]
            filters = [f"[0:v]drawtext=textfile='{caption}':expansion=none:fontsize=20:"
                       "fontcolor=white:box=1:boxcolor=black@0.65:x=12:y=h-65[v]"]
            sounds = ["[1:a]"]
            for index, (tick, _) in enumerate(radio, 2):
                delay = round((tick - start) / 30 * 1000)
                filters.append(f"[{index}:a]adelay={delay}:all=1[a{index}]")
                sounds.append(f"[a{index}]")
            filters.append("".join(sounds) + f"amix=inputs={len(sounds)}:normalize=0[a]")
            ffmpeg += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]", "-t", "4",
                       "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", movie]
            run(ffmpeg, output / f"{name}_encode.log")
            raw.unlink()
            movies.append(movie)
            print(f"Captured {MISSIONS[name][0]} motion; {len(radio)} matching deliveries.", flush=True)
        playlist = output / "concat.txt"
        playlist.write_text("".join(f"file '{movie.name}'\n" for movie in movies))
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", playlist,
             "-c", "copy", "-movflags", "+faststart", output / "richer-worlds.mp4"], output / "reel.log")
    (output / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    (output / "README.txt").write_text(
        "Actual native rendering of granted-seat recordings. Scripted controllers, not human playtests.\n"
        "World-only screenshots at tick 2100; motion retains the recorded HUD at its playhead.\n"
        "The reel has no music; any voice comes from an actual matching delivered radio phrase.\n"
        "Viewer commands and their logs are included. See docs/play/richer_worlds.md for limits.\n")


if __name__ == "__main__":
    main()
