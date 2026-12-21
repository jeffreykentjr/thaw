#!/usr/bin/env python3
"""Generate the authorized bounded radio bank using the existing cast."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
LEDGER = ROOT / "docs/play/radio_spend.jsonl"
PHRASES = Path(__file__).with_name("phrases.json")


def master(raw: Path, out: Path):
    """Keep quiet consonants. Leave a short release before the radio is free."""
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-v",
            "error",
            "-i",
            str(raw),
            "-af",
            "highpass=f=145,lowpass=f=6900,equalizer=f=3100:t=q:w=1.6:g=-1.8,"
            "silenceremove=start_periods=1:start_threshold=-54dB:start_duration=0.01:start_silence=0.065,"
            "areverse,silenceremove=start_periods=1:start_threshold=-53dB:start_duration=0.01:start_silence=0.15,"
            "areverse,acompressor=threshold=0.12:ratio=2.4:attack=6:release=90,"
            "loudnorm=I=-20:TP=-4:LRA=6,aresample=44100,afade=t=in:d=0.005",
            "-ac",
            "1",
            "-c:a",
            "libvorbis",
            "-q:a",
            "5",
            str(out),
        ],
        check=True,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the command line. --lore and --cast fall back to their env vars."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phrase", help="Generate a second take for this phrase only")
    lore = os.environ.get("THAW_RADIO_LORE")
    cast = os.environ.get("THAW_RADIO_CAST")
    parser.add_argument(
        "--lore",
        type=Path,
        default=Path(lore) if lore else None,
        required=not lore,
        help="directory holding trailer/tools/eleven.py, the capped ElevenLabs "
        "client (default: $THAW_RADIO_LORE)",
    )
    parser.add_argument(
        "--cast",
        type=Path,
        default=Path(cast) if cast else None,
        required=not cast,
        help="env-style file of THAW_VOICE_<NAME>=<voice id> lines "
        "(default: $THAW_RADIO_CAST)",
    )
    return parser.parse_args(argv)


def main():
    args = parse_args()
    os.environ["THAW_ELEVEN_LEDGER"] = str(LEDGER)
    os.environ["THAW_ELEVEN_CAP_CHARS"] = "5000"
    sys.path.insert(0, str(args.lore / "trailer/tools"))
    import eleven

    cast = {}
    for line in args.cast.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            cast[key.strip()] = value.strip().strip("\"'")
    phrases = json.loads(PHRASES.read_text())
    if args.phrase and args.phrase not in {p["id"] for p in phrases}:
        raise ValueError("unknown phrase")
    for phrase in phrases:
        if args.phrase and phrase["id"] != args.phrase:
            continue
        rows = (
            [json.loads(line) for line in LEDGER.read_text().splitlines()]
            if LEDGER.exists()
            else []
        )
        takes = sum(1 for r in rows if r.get("note", "").startswith(phrase["id"] + ":"))
        if takes >= 2:
            raise ValueError("two-take limit reached")
        if takes and not args.phrase:
            continue
        take = takes + 1
        raw = ROOT / f"target/art/radio/{phrase['id']}_{take}.mp3"
        text = (phrase.get("direction", "") + " " + phrase["text"]).lstrip()
        try:
            eleven.tts(
                cast[f"THAW_VOICE_{phrase['cast']}"],
                text,
                raw,
                settings={
                    "stability": 0.55 if phrase["cast"] == "FOURIER" else 0.4,
                    "similarity_boost": 0.75 if phrase.get("companion") else 0.8,
                },
                seed=202,
                note=f"{phrase['id']}:{take}",
            )
        except Exception:
            # A failed or unknown-charge request still counts against both
            # the character cap and take limit. No automatic retry.
            LEDGER.parent.mkdir(parents=True, exist_ok=True)
            with LEDGER.open("a") as f:
                f.write(
                    json.dumps(
                        {
                            "t": int(time.time()),
                            "kind": "failed_or_unknown",
                            "chars": len(text),
                            "note": f"{phrase['id']}:{take}",
                        }
                    )
                    + "\n"
                )
            raise RuntimeError(
                f"radio generation failed for {phrase['id']}; reservation retained"
            ) from None
        out = ROOT / f"thaw-viewer/assets/audio/radio_{phrase['id']}.ogg"
        master(raw, out)
        print(f"Generated {phrase['id']}, take {take}.", flush=True)


if __name__ == "__main__":
    main()
