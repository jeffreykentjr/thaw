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

ROOT=Path(__file__).resolve().parents[3]
LEDGER=ROOT / "docs/play/radio_spend.jsonl"
PHRASES=Path(__file__).with_name("phrases.json")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phrase",help="Generate a second take for this phrase only")
    parser.add_argument("--lore",type=Path,default=ROOT.parent / "thaw-lore")
    parser.add_argument("--cast",type=Path,default=ROOT.parent / "thaw-trailer-media/casting/cast.env")
    args=parser.parse_args()
    os.environ["THAW_ELEVEN_LEDGER"]=str(LEDGER)
    os.environ["THAW_ELEVEN_CAP_CHARS"]="5000"
    sys.path.insert(0,str(args.lore / "trailer/tools"))
    import eleven
    cast={}
    for line in args.cast.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key,value=line.split("=",1);cast[key.strip()]=value.strip().strip("\"'")
    phrases=json.loads(PHRASES.read_text())
    if args.phrase and args.phrase not in {p["id"] for p in phrases}:
        raise ValueError("unknown phrase")
    for phrase in phrases:
        if args.phrase and phrase["id"] != args.phrase:continue
        rows=[json.loads(line) for line in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
        takes=sum(1 for r in rows if r.get("note", "").startswith(phrase["id"]+":"))
        if takes >= 2: raise ValueError("two-take limit reached")
        if takes and not args.phrase:continue
        take=takes+1
        raw=ROOT / f"target/art/radio/{phrase['id']}_{take}.mp3"
        text=phrase["text"]
        try:
            eleven.tts(cast[f"THAW_VOICE_{phrase['cast']}"],text,raw,
                       settings={"stability":.55 if phrase["cast"] == "FOURIER" else .4,"similarity_boost":.8},
                       seed=202,note=f"{phrase['id']}:{take}")
        except Exception:
            # A failed or unknown-charge request still counts against both
            # the character cap and take limit. No automatic retry.
            LEDGER.parent.mkdir(parents=True,exist_ok=True)
            with LEDGER.open("a") as f:
                f.write(json.dumps({"t":int(time.time()),"kind":"failed_or_unknown","chars":len(text),
                                    "note":f"{phrase['id']}:{take}"})+"\n")
            raise RuntimeError(f"radio generation failed for {phrase['id']}; reservation retained") from None
        out=ROOT / f"thaw-viewer/assets/audio/radio_{phrase['id']}.ogg"
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(raw),"-af",
                        "highpass=f=220,lowpass=f=4800,loudnorm=I=-21:TP=-3:LRA=5",
                        "-ac","1","-c:a","libvorbis","-q:a","4",str(out)],check=True)
        print(f"Generated {phrase['id']}, take {take}.",flush=True)


if __name__ == "__main__":main()
