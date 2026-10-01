"""Capture a small, reproducible presentation review in the real viewer.

Run with the repository virtual environment, for example:

    .venv/bin/python tools/viewer/commercial_review.py \
        --viewer /absolute/path/to/thaw-viewer --out /tmp/thaw-review

This is an on-demand art review tool, not a CI integration test. It never
starts a simulator or calls a controller. The captures come from committed
replays and the seat fixture.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[2]
VIEWER = ROOT / "thaw-viewer"
FIX = VIEWER / "tests" / "art_fixtures"
SEAT = VIEWER / "tests" / "seat_fixtures" / "session_fog_r60.jsonl"

SHOTS = (
    ("world", "Full world, fauna fixture, tick 2000", ("--frames", str(FIX / "art_fauna.thawrec"), "--at-tick", "2000", "--camera", "full")),
    ("follow", "Scientist follow, fauna fixture, tick 2000", ("--frames", str(FIX / "art_fauna.thawrec"), "--at-tick", "2000", "--camera", "follow", "--follow", "0", "--zoom", "2.3")),
    ("front", "Advancing thaw, tick 9000", ("--frames", str(FIX / "art_thaw.thawrec"), "--at-tick", "9000")),
    ("encounter", "Leviathan at the outpost, tick 71", ("--frames", str(FIX / "art_repel.thawrec"), "--at-tick", "71", "--camera", "follow", "--follow", "0", "--zoom", "2.0")),
    ("repel_result", "Repel aftermath, tick 140", ("--frames", str(FIX / "art_repel.thawrec"), "--at-tick", "140", "--camera", "follow", "--follow", "0", "--zoom", "2.0")),
    ("fog", "Focused scientist fog and messages, tick 3308", ("--frames", str(FIX / "art_fog.thawrec"), "--at-tick", "3308", "--focus", "0", "--layers", "fog,messages")),
    ("seat", "Human seat, open turn", ("--seat-capture", str(SEAT), "--at-seq", "3244")),
    ("seat_action", "Human seat, targeting action", ("--seat-capture", str(SEAT), "--at-seq", "3244", "--seat-play", "--seat-keys", "m 3")),
)


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def capture(viewer: Path, out: Path, size: str, name: str, label: str, args: tuple[str, ...]) -> dict:
    shot = out / f"{name}.png"
    # Waiting for the embedded GLBs must not advance a replay past its named
    # tick. A seat capture is already frozen at its recorded message.
    fixed_args = ("--paused",) if "--frames" in args else ()
    command = [str(viewer), *args, *fixed_args, "--screenshot", str(shot), "--screenshot-size", size, "--wait-frames", "120"]
    result = subprocess.run(command, cwd=VIEWER, capture_output=True, text=True, timeout=45)
    if result.returncode or not shot.is_file():
        raise RuntimeError(f"{name} failed ({result.returncode}):\n{result.stderr[-1800:]}\n{result.stdout[-1800:]}")
    return {"name": name, "label": label, "file": shot.name, "sha256": digest(shot), "args": list(args)}


def gallery(shots: list[dict], baseline: Path | None) -> str:
    cards = []
    for shot in shots:
        name = html.escape(shot["name"])
        label = html.escape(shot["label"])
        current = html.escape(shot["file"])
        previous = baseline / shot["file"] if baseline else None
        old = ""
        if previous and previous.is_file():
            # An absolute file URL keeps the comparison usable when the two
            # review folders have different parents.
            old = f'<figure><img src="{html.escape(previous.resolve().as_uri())}"><figcaption>Previous</figcaption></figure>'
        cards.append(
            f'<section><h2>{name}: {label}</h2><div class="pair">'
            f'<figure><img src="{current}"><figcaption>Current</figcaption></figure>{old}'
            "</div></section>"
        )
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<title>Thaw presentation review</title><style>
body{margin:0;background:#081421;color:#dce9ee;font:16px system-ui,sans-serif}
header{position:sticky;top:0;background:#0c2032;padding:12px 20px;z-index:2}
main{max-width:1800px;margin:auto;padding:20px}h2{font-size:18px;font-weight:600}
section{margin-bottom:30px;border-bottom:1px solid #385064;padding-bottom:20px}
.pair{display:flex;gap:16px;flex-wrap:wrap}figure{margin:0;flex:1 1 660px}
img{display:block;width:100%;height:auto;background:#13283a}figcaption{padding:6px 0;color:#9ab7c9}
</style><header>Thaw presentation review: fixed replay and seat scenes</header><main>""" + "".join(cards) + "</main></html>"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--viewer", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--size", default="1920x1080", help="native capture size, WxH")
    args = parser.parse_args()
    viewer = args.viewer.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    shots = [capture(viewer, out, args.size, *shot) for shot in SHOTS]
    sources = {str(path.relative_to(ROOT)): digest(path) for path in (FIX / "art_fauna.thawrec", FIX / "art_thaw.thawrec", FIX / "art_repel.thawrec", FIX / "art_fog.thawrec", SEAT)}
    manifest = {"viewer": str(viewer), "viewer_sha256": digest(viewer), "size": args.size, "sources": sources, "shots": shots}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out / "index.html").write_text(gallery(shots, args.baseline))
    print(out / "index.html")


if __name__ == "__main__":
    main()
