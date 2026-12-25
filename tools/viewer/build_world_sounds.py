#!/usr/bin/env python3
"""Build the ground, weather, work and creature sounds from field recordings.

    .venv/bin/python tools/viewer/build_world_sounds.py CACHE [NAME ...]

`world_sounds.json` holds the recordings (page, author, license, checksum) and,
for every sound, its layers: the cut, speed, filters, gain, offset and fades.
All times are in seconds except tail_samples; fades are [in, out]. The first
run downloads what CACHE lacks. Every layer is a recording; nothing here
generates a tone or noise. `level_db` is the playing level against speech,
which the game applies (`Sound::level` in src/audio/bank.rs).

Needs numpy, and ffmpeg with libvorbis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "thaw-viewer" / "assets" / "audio"
RATE = 44100
CEILING = -1.5


def db(value: float) -> float:
    return 20 * np.log10(max(1e-10, value))


def ffmpeg(args: list[str], data: bytes | None = None) -> bytes:
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *args], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def decode(path: Path, *options: str) -> np.ndarray:
    raw = ffmpeg(["-i", str(path), *options, "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").astype(np.float64)


def recording(cache: Path, key: str, source: dict) -> Path:
    path = cache / (key + Path(source["url"]).suffix)
    if not path.exists():
        with urllib.request.urlopen(source["url"], timeout=60) as response:
            path.write_bytes(response.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        raise SystemExit(f"{path} is not the recording {key} was cut from ({source['page']})")
    return path


def fade(x: np.ndarray, first: float, last: float) -> np.ndarray:
    for samples, seconds in ((x, first), (x[::-1], last)):
        n = min(round(RATE * seconds), len(x))
        if n:
            samples[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    return x


def render(layer: dict, path: Path) -> np.ndarray:
    """One cut: trimmed first, then changed in speed and pitch together."""
    filters = [f"atrim=start={layer['start']}:end={layer['end']}", "asetpts=PTS-STARTPTS",
               f"aformat=sample_rates={RATE}:channel_layouts=mono",
               f"asetrate={round(RATE * layer['playback_rate'])}", f"aresample={RATE}", *layer["filters"]]
    x = decode(path, "-af", ",".join(filters))
    if not len(x):
        raise SystemExit(f"empty cut in {layer['source']}")
    return fade(x, *layer["fades"]) * 10 ** (layer["gain_db"] / 20)


def loop(y: np.ndarray, count: int) -> np.ndarray:
    """Fold the tail into the opening, so the end runs into the start."""
    if not count:
        return y
    phase = np.linspace(0, np.pi / 2, count)
    y[-count:] = y[-count:] * np.cos(phase) + y[:count] * np.sin(phase)
    return y[count:]


def mix(tracks: list[tuple[float, np.ndarray]]) -> np.ndarray:
    placed = [(round(RATE * offset), x) for offset, x in tracks]
    y = np.zeros(max(start + len(x) for start, x in placed))
    for start, x in placed:
        y[start:start + len(x)] += x
    return y


def trim(y: np.ndarray, points: list[list[float]]) -> np.ndarray:
    """A level curve set by ear: (second, dB) points."""
    return y * 10 ** (np.interp(np.arange(len(y)) / RATE, *zip(*points)) / 20)


def patch(y: np.ndarray, start: float, end: float, source: float, edge: float = 0.6) -> np.ndarray:
    """Cover a stretch with another of the same sound, crossfaded at both edges."""
    a, n, b = round(start * RATE), round((end - start) * RATE), round(source * RATE)
    at = np.minimum(np.arange(n), np.arange(n)[::-1]) / (edge * RATE)
    phase = np.clip(at, 0, 1) * np.pi / 2
    out = y.copy()
    out[a:a + n] = y[a:a + n] * np.cos(phase) + y[b:b + n] * np.sin(phase)
    return out


def build(name: str, book: dict, cache: Path, out: Path) -> None:
    sound = book["sounds"][name]
    y = mix([(layer["offset"], render(layer, recording(cache, layer["source"], book["sources"][layer["source"]])))
             for layer in sound["layers"]])
    y = fade(loop(y, round(RATE * sound["loop_crossfade"])), *sound["master_fades"])
    for start, end, source in sound.get("patches", []):
        y = patch(y, start, end, source)
    if "trim" in sound:
        y = trim(y, sound["trim"])
    y = np.pad(y, (0, sound["tail_samples"]))
    path = out / f"{name}.ogg"
    ffmpeg(["-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "4",
            "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", "1",
            str(path)], y.astype("<f4").tobytes())
    x = decode(path)
    peak = db(np.max(np.abs(x)))
    if peak > CEILING:
        raise SystemExit(f"{name}: peak {peak:.1f} dBFS")
    if not sound["loop_crossfade"] and (db(np.max(np.abs(x[:441]))) < -45 or db(np.max(np.abs(x[-132:]))) > -65):
        raise SystemExit(f"{name}: a late start or an open tail")
    print(f"{name:20} {len(x) / RATE:6.2f} s  peak {peak:5.1f} dBFS", flush=True)


def license_rows(book: dict) -> str:
    """The rows of assets/LICENSES.md."""
    rows = []
    for name, sound in book["sounds"].items():
        used = list(dict.fromkeys(layer["source"] for layer in sound["layers"]))
        sources = [book["sources"][key] for key in used]
        pages = [f"[{key}]({source['page']})" for key, source in zip(used, sources)]
        unique = lambda field: ", ".join(dict.fromkeys(s[field] for s in sources))
        rows.append(f"| `audio/{name}.ogg` | {', '.join(pages)} | "
                    f"{unique('author')} | {unique('license')} | 2026-12-23 | cut, filtered and layered by "
                    f"`tools/viewer/build_world_sounds.py`; mono Vorbis, 44.1 kHz |")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="folder for the source recordings")
    parser.add_argument("names", nargs="*", help="sounds to build; all of them by default")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--licenses", action="store_true", help="print the license rows and stop")
    args = parser.parse_args(argv)
    book = json.loads((HERE / "world_sounds.json").read_text())
    if args.licenses:
        print(license_rows(book))
        return
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.names or book["sounds"]:
        build(name, book, args.cache, args.out)


if __name__ == "__main__":
    main()
