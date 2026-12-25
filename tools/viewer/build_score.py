#!/usr/bin/env python3
"""Cut the game's music from the full CC BY recordings.

    .venv/bin/python tools/viewer/build_score.py CACHE [--only NAME ...] [--out DIR]

CACHE holds the full recordings, found by checksum under any file name. Scott
Buckley's are downloaded when missing. Chris Zabriskie's come from the album
page in the table; download them there first.

Each piece is one or more passages of a recording, joined by crossfades and
faded at both ends. `ride` lifts quiet stretches part of the way to the
average, so a slow opening is not lost under wind. Every file is then set to
-18 LUFS with its true peak at or below -1.5 dBTP. The listener's levels are
in `level`, and the game applies them (`src/audio/score.rs`, written here).

Needs numpy, and ffmpeg with libvorbis.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import subprocess
import urllib.request

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VIEWER = ROOT / "thaw-viewer"
RATE = 44100
LOUDNESS = -18.0
PEAK = -1.5
BUCKLEY = "https://www.scottbuckley.com.au/library/"
ZABRISKIE = "https://chriszabriskie.bandcamp.com/album/"


@dataclass(frozen=True)
class Piece:
    mood: str
    name: str
    title: str
    author: str
    page: str
    sha256: str
    cuts: tuple[tuple[float, float], ...]
    """Passages of the source, in seconds."""
    level: float
    """The listener's level against the first calm piece, dB, plus whatever a
    piece with one loud stroke falls short of the common loudness."""
    fade_in: float = 0.05
    fade_out: float = 6.0
    ride: float = 0.0
    soften: tuple[tuple[float, float, float], ...] = ()
    """Strokes to turn down: start and end in the finished piece, and dB."""
    url: str = ""


def buckley(mood, name, title, page, url, sha256, cuts, level, **edit):
    return Piece(mood, name, title, "Scott Buckley", BUCKLEY + page + "/", sha256, cuts, level,
                 url=BUCKLEY + "wp-content/uploads/" + url, **edit)


def zabriskie(mood, name, title, album, sha256, cuts, level, **edit):
    return Piece(mood, name, title, "Chris Zabriskie", ZABRISKIE + album, sha256, cuts, level, **edit)


NEPTUNE = "music-from-neptune-flux"
PIECES = (
    # The hollow knock and its answer, then the airy knocks of the ending.
    # The broad string tune between them is left out.
    buckley("Menu", "the_spaces_between", "Monomyth – The Spaces Between", "the-spaces-between",
            "2019/07/sb_monomyth_6_thespacesbetween.mp3",
            "d4e81700907f733d0709cbb4dae71cc261eb1a73db2515bbb3873b281f84c2c6",
            ((0, 92), (212, 258)), 5, ride=0.4),
    zabriskie("Calm", "cylinder_two", "Cylinder Two", "cylinders",
              "9a9624f2fae33ac03d10a0c948e3c81d0c3113aa9528cecb2aa91d57141733ca",
              ((0, 228),), 0),
    zabriskie("Calm", "stories_about_the_world", "Stories About the World That Once Was", NEPTUNE,
              "2ae66e0294b7c9b1ae6814887f836c29e7cd0147575a2aa170e6742398616e7c",
              ((0, 165), (366, 412)), -1, fade_in=2),
    buckley("Calm", "borealis", "Borealis", "borealis", "2019/09/sb_borealis.mp3",
            "1057bd271315aaf4267b9c09ef18ac7609a6f701b6d2bff07f40d029adaa85ea",
            ((2, 157), (328, 390)), -2, fade_in=2),
    zabriskie("Calm", "cylinder_five", "Cylinder Five", "cylinders",
              "bbd5f4135140b919705026d0f4c7b3594bcfb073b6be01cf0a7f09c3c11f9d92",
              ((0, 174),), -1, fade_out=3),
    buckley("Calm", "adrift_among_infinite_stars", "Adrift Among Infinite Stars",
            "adrift-among-infinite-stars", "2022/02/AdriftAmongInfiniteStars.mp3",
            "e26744726c5677f915d91e7d0784767a293f76ecd2ad7d4db3118c076aa12a28",
            ((0, 143), (366, 400)), -3),
    zabriskie("Calm", "cylinder_nine", "Cylinder Nine", "cylinders",
              "3bc9d9c93c851e96d9e8df1430f34bca2d2346d631bce4f0d526474364377610",
              ((0, 146), (236, 290)), -2),
    # Low air and a flutter, gone before the bowed climb at 1:16.
    buckley("Pressure", "computations", "Computations in a Snowstorm", "computations",
            "2019/01/sb_computations.mp3",
            "1f0924d25a2fe3020d354bbd578da00c5267d3faea7967c7c36c9247e4fca9e9",
            ((0, 72),), -1, fade_out=8, ride=0.4),
    # The drums come in at 1:59.
    buckley("Pressure", "intervention", "Intervention", "intervention", "2019/01/sb_intervention.mp3",
            "cc94e41771807cb354347c8a8859d5c3c49dfce44192d16702a13d989425ddf1",
            ((20, 119),), -2, fade_out=8),
    zabriskie("Stalker", "itasca", "Itasca, It's Glowing Red Hot", NEPTUNE,
              "300d2f1e8befa10b89c43c36d0224ec5b11e5d08c22962e4336f9895969f28a3",
              ((0, 107),), 0, fade_out=8),
    # The hard knocks start at about 2:20; the low swells of the end follow.
    buckley("Leviathan", "shadows_and_dust", "Shadows and Dust", "shadows-and-dust",
            "2023/11/ShadowsAndDust.mp3",
            "5ea11efb8df8df8c97f944973dee2203a7b44fa1dbc21026a80035d4619a4ae5",
            ((0, 131), (344, 402)), -2, ride=0.4),
    buckley("Story", "midvinter", "Midvinter", "midvinter", "2021/12/Midvinter.mp3",
            "1ef5ddefcce9f9dbf1725dcbb3f46bce7f46cd7ddc92e348cc62b63e6fc64641",
            ((0, 132),), 2, fade_out=8),
    buckley("Story", "chronicle", "Chronicle", "chronicle", "2018/04/chronicle.mp3",
            "1ded5ef2fac4c7d63aee722f3e0055d1e8f28e667a69f41550c2c1b31b1347a4",
            ((0, 136),), 4, fade_out=8, ride=0.6,
            soften=((22.2, 22.5, -4), (24.0, 24.3, -9), (24.65, 24.95, -5), (29.85, 30.05, -3), (29.9, 34, -7), (52.6, 57, -7))),
    buckley("Story", "permafrost", "Permafrost", "permafrost", "2022/08/Permafrost.mp3",
            "9585b9825339e7bd421db06368695bab7bc726e98611c7e15cd7d4dfc0c539ab",
            ((0, 143),), 1, fade_out=8),
    zabriskie("Win", "your_mothers_daughter", "Your Mother's Daughter", NEPTUNE,
              "9af089e9f7b7af0a1bfca76f232f71395e111572f404a06cdeaa7df185a11fa1",
              ((0, 112),), -4, fade_in=1.5, fade_out=8, soften=((27, 29.2, -5),)),
    zabriskie("Win", "to_hide_their_secrets", "To Hide Their Secrets", NEPTUNE,
              "5385ada56fd3f8e81b583b74c2055cc577bf3f813bb443b246773d23bdc59a23",
              ((0, 93),), -4, fade_in=1.5, fade_out=8),
    # One round note that frays, gone before the next attack.
    zabriskie("Loss", "the_house_glows", "The House Glows With Almost No Help",
              "the-dark-glow-of-the-mountains",
              "4dba90fe1969fad249ff8b67e58b143b35c07a346bce799adac949a6dcee41d9",
              ((0, 7.2),), 1, fade_out=2.5),
    zabriskie("Loss", "remember_trees", "Remember Trees", NEPTUNE,
              "65fccdb48ce6820cf1c9567ab14f1c461e36517aa99b29eacc657b4a78756aff",
              ((84, 131),), -1, fade_in=4),
)


def find(cache: Path, piece: Piece) -> Path:
    """The piece's recording in the cache, downloaded first when it can be."""
    for path in sorted(cache.rglob("*")):
        if path.suffix.lower() in (".mp3", ".flac", ".wav") and path.is_file():
            if digest(path) == piece.sha256:
                return path
    if not piece.url:
        raise SystemExit(f"{piece.title}: download it from {piece.page} into {cache}")
    path = cache / f"{piece.name}.mp3"
    with urllib.request.urlopen(piece.url, timeout=60) as response:
        path.write_bytes(response.read())
    if digest(path) != piece.sha256:
        raise SystemExit(f"{piece.title}: {piece.url} is not the recording this edit was made from")
    return path


def digest(path: Path, _seen: dict[Path, str] = {}) -> str:
    if path not in _seen:
        _seen[path] = hashlib.sha256(path.read_bytes()).hexdigest()
    return _seen[path]


def decode(path: Path) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "2",
         "-ar", str(RATE), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def join(source: np.ndarray, cuts, crossfade: float = 5.0) -> np.ndarray:
    """The passages in order, each pair overlapped at equal power."""
    out = None
    for start, end in cuts:
        part = source[round(start * RATE):round(end * RATE)].copy()
        if out is None:
            out = part
            continue
        n = min(round(crossfade * RATE), len(out), len(part))
        t = np.linspace(0, np.pi / 2, n)[:, None]
        seam = out[-n:] * np.cos(t) + part[:n] * np.sin(t)
        out = np.concatenate([out[:-n], seam, part[n:]])
    return out


def level(x: np.ndarray, amount: float, window: float = 8.0, most: float = 9.0) -> np.ndarray:
    """Lift stretches below the average by `amount` of the gap, up to `most` dB."""
    if amount <= 0:
        return x
    hop = RATE // 2
    power = np.array([np.mean(x[i:i + hop] ** 2) for i in range(0, len(x), hop)])
    k = max(1, round(window * RATE / hop)) | 1
    power = np.convolve(np.pad(power, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    db = 10 * np.log10(power + 1e-10)
    average = 10 * np.log10(np.mean(x ** 2) + 1e-10)
    lift = np.clip((average - db) * amount, 0, most)
    at = np.arange(len(power)) * hop + hop / 2
    return x * 10 ** (np.interp(np.arange(len(x)), at, lift) / 20)[:, None]


def soften(x: np.ndarray, strokes, ramp: float = 0.05, recover: float = 0.3) -> np.ndarray:
    """Turn down a few loud strokes, with a short ramp on each side."""
    at = np.arange(len(x)) / RATE
    for start, end, db in strokes:
        x = x * 10 ** (np.interp(at, [start - ramp, start, end, end + recover], [0, db, db, 0]) / 20)[:, None]
    return x


def fade(x: np.ndarray, first: float, last: float) -> np.ndarray:
    x = x.copy()
    for n, end in ((round(first * RATE), False), (round(last * RATE), True)):
        n = min(n, len(x))
        if n:
            ramp = np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2
            if end:
                x[-n:] *= ramp[::-1]
            else:
                x[:n] *= ramp
    return x


def measure(path: Path) -> tuple[float, float]:
    """Integrated loudness (LUFS) and true peak (dBTP), by ffmpeg."""
    log = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True).stderr
    summary = log[log.rindex("Summary:"):]
    return (float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)[1]),
            float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)[1]))


def encode(x: np.ndarray, gain: float, path: Path) -> None:
    """Vorbis at about 110 kbit/s, with a fixed stream serial so a rebuild matches."""
    subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-",
         "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", "1",
         "-c:a", "libvorbis", "-q:a", "3", str(path)],
        input=(x * 10 ** (gain / 20)).astype(np.float32).tobytes(), check=True)


def build(piece: Piece, cache: Path, out: Path) -> dict:
    x = join(decode(find(cache, piece)), piece.cuts)
    x = fade(soften(level(x, piece.ride), piece.soften), piece.fade_in, piece.fade_out)
    path = out / f"{piece.name}.ogg"
    encode(x, 0, path)
    loudness, peak = measure(path)
    gain = min(LOUDNESS - loudness, PEAK - 0.4 - peak)
    encode(x, gain, path)
    loudness, peak = measure(path)
    if peak > PEAK:
        raise SystemExit(f"{piece.name}: true peak {peak} dBTP")
    return {"name": piece.name, "mood": piece.mood, "seconds": round(len(x) / RATE, 1), "lufs": loudness,
            "peak": peak, "bytes": path.stat().st_size}


def rust(pieces) -> str:
    """The table the game compiles."""
    rows = "\n".join(
        f'    {p.mood} "{p.name}" "{p.title}" "{p.author}" {float(p.level)};' for p in pieces)
    return ("// Written by tools/viewer/build_score.py. Edit the table there.\n"
            f"score! {{\n{rows}\n}}\n")


def license_rows(pieces) -> str:
    """The rows of assets/LICENSES.md."""
    def cut(piece):
        return ", ".join(f"{int(a) // 60}:{int(a) % 60:02}-{int(b) // 60}:{int(b) % 60:02}" for a, b in piece.cuts)
    return "\n".join(
        f"| `music/{p.name}.ogg` | \"{p.title}\", {p.page} | {p.author} | "
        f"[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 2026-12-23 | "
        f"{cut(p)} of the original, faded and leveled by `tools/viewer/build_score.py`; stereo Vorbis |"
        for p in pieces)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="folder of full recordings")
    parser.add_argument("--only", nargs="*", default=None, metavar="NAME")
    parser.add_argument("--out", type=Path, default=VIEWER / "assets" / "music")
    parser.add_argument("--licenses", action="store_true", help="print the license rows and stop")
    args = parser.parse_args(argv)
    if args.licenses:
        print(license_rows(PIECES))
        return
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    for piece in PIECES:
        if args.only is None or piece.name in args.only:
            print(json.dumps(build(piece, args.cache, args.out)), flush=True)
    if args.only is None and args.out == VIEWER / "assets" / "music":
        (VIEWER / "src" / "audio" / "score.rs").write_text(rust(PIECES))


if __name__ == "__main__":
    main()
