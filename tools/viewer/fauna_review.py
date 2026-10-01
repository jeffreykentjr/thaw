"""Capture fixed 1080p replay frames for the three isometric fauna states.

Run with the repository virtual environment and an already built native viewer:

    .venv/bin/python tools/viewer/fauna_review.py \
        --viewer /absolute/path/to/thaw-viewer --out /tmp/thaw-fauna-review

This is an on-demand presentation review, not a simulator or CI test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
VIEWER_DIR = ROOT / "thaw-viewer"
FIXTURES = VIEWER_DIR / "tests" / "art_fixtures"
SCENES = (
    ("leviathan", "art_repel.thawrec", (31, 71, 121), 0, 2.3),
    ("stalker", "art_repel.thawrec", (479, 489, 499), 0, 2.6),
    ("grazer", "art_fauna.thawrec", (1533, 1537, 1541), 0, 2.6),
)
DETAIL_CENTERS = {"leviathan": (800, 400), "stalker": (800, 550), "grazer": (800, 470)}


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--viewer", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    viewer = args.viewer.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"viewer_sha256": sha256(viewer), "size": [1920, 1080], "frames": []}
    cells = []
    detail_cells = []
    for species, fixture_name, ticks, seat, zoom in SCENES:
        fixture = FIXTURES / fixture_name
        for tick in ticks:
            shot = out / f"{species}_{tick}.png"
            command = [
                str(viewer), "--frames", str(fixture), "--at-tick", str(tick),
                "--paused", "--camera", "follow", "--follow", str(seat),
                "--zoom", str(zoom), "--screenshot", str(shot),
                "--screenshot-size", "1920x1080", "--wait-frames", "120",
            ]
            result = subprocess.run(
                command, cwd=VIEWER_DIR, capture_output=True, text=True, timeout=60
            )
            if result.returncode or not shot.is_file():
                raise RuntimeError(f"{species} {tick}: {result.stderr[-1200:]}")
            with Image.open(shot) as image:
                thumb = image.convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
                cx, cy = DETAIL_CENTERS[species]
                detail = image.crop((cx - 480, cy - 270, cx + 480, cy + 270))
                detail = detail.convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            cells.append((f"{species}  tick {tick}", thumb))
            detail_cells.append((f"{species}  tick {tick}", detail))
            manifest["frames"].append({
                "species": species, "tick": tick, "fixture": fixture_name,
                "fixture_sha256": sha256(fixture), "file": shot.name,
                "sha256": sha256(shot),
            })
            print(shot, flush=True)
    for name, chosen in (("fauna_motion_sheet.png", cells),
                         ("fauna_detail_sheet.png", detail_cells)):
        sheet = Image.new("RGB", (1920, 1140), (8, 19, 30))
        draw = ImageDraw.Draw(sheet)
        for index, (label, thumb) in enumerate(chosen):
            x = index % 3 * 640
            y = index // 3 * 380
            sheet.paste(thumb, (x, y + 20))
            draw.text((x + 10, y + 4), label, fill=(230, 240, 241))
        sheet.save(out / name)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(out / "fauna_motion_sheet.png")


if __name__ == "__main__":
    main()
