#!/usr/bin/env python3
"""Rebuild the foreground sounds and three ambient loops.

    .venv/bin/python tools/viewer/build_audio_samples.py [CACHE]

Requires ffmpeg with libvorbis, numpy and scipy. The cache holds the source
recordings used by build_field_sounds.py and the two Kenney engine tracks.
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

RATE = 44_100
OUT = Path(__file__).resolve().parents[2] / "thaw-viewer" / "assets" / "audio"
LOOPS = {
    "amb_wind": None,
    "amb_hum": ("s/spaceEngineLow_000", "lowpass=f=450,highpass=f=40,bass=g=4:f=110"),
    "amb_vent": (
        "s/thrusterFire_001",
        "asetrate=26460,aresample=44100,lowpass=f=1400,highpass=f=25",
    ),
}
LOOP_SECONDS = 6.0
FADE = 1.0

LOOP_RMS = -20.0
PEAK_CEILING = -1.0


def decode(data: bytes, filt: str | None) -> np.ndarray:
    args = ["ffmpeg", "-v", "error", "-i", "pipe:0"]
    if filt:
        args += ["-af", filt]
    args += ["-ac", "1", "-ar", str(RATE), "-f", "f32le", "pipe:1"]
    raw = subprocess.run(args, input=data, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


# np.square, not `x**2`: numpy 1.26 on Python 3.14 can square a caller's
# array in place when it takes it for a temporary.
def rms_db(x: np.ndarray) -> float:
    return 10 * np.log10(np.mean(np.square(x)) + 1e-12)


def short_term_db(x: np.ndarray) -> float:
    win = int(0.1 * RATE)
    if len(x) <= win:
        return rms_db(x)
    energy = np.concatenate(([0.0], np.cumsum(np.square(x), dtype=np.float64)))
    power = (energy[win:] - energy[:-win]) / win
    return 10 * np.log10(power.max() + 1e-12)


def level(x: np.ndarray, target_db: float, measure) -> np.ndarray:
    gain = 10 ** ((target_db - measure(x.copy())) / 20)
    peak = np.abs(x).max() * gain
    ceiling = 10 ** (PEAK_CEILING / 20)
    if peak > ceiling:
        gain *= ceiling / peak
    return x * gain


def loopable(x: np.ndarray) -> np.ndarray:
    """Crossfade the tail into the head so the clip loops without a seam."""
    n = int(LOOP_SECONDS * RATE)
    f = int(FADE * RATE)
    while len(x) < n + f:
        x = np.concatenate([x, x[::-1]])
    body = x[:n].copy()
    ramp = np.linspace(0, 1, f)
    body[:f] = body[:f] * ramp + x[n : n + f] * (1 - ramp)
    return body


def wind() -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int((LOOP_SECONDS + FADE) * RATE)
    white = rng.standard_normal(n)
    # Two gusting bands: a low body and a thin whistle, each with a slow
    # random swell.
    t = np.arange(n) / RATE
    body = signal.sosfilt(
        signal.butter(2, [120, 700], "bandpass", fs=RATE, output="sos"), white
    )
    whistle = signal.sosfilt(
        signal.butter(4, [900, 1500], "bandpass", fs=RATE, output="sos"), white
    )

    def swell(seed: int, rate: float) -> np.ndarray:
        r = np.random.default_rng(seed)
        knots = r.uniform(0.35, 1.0, int(t[-1] * rate) + 3)
        return np.interp(t * rate, np.arange(len(knots)), knots)

    return body * swell(11, 0.7) + 0.25 * whistle * np.square(swell(12, 1.3))


def encode(x: np.ndarray, path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-c:a",
            "libvorbis",
            "-q:a",
            "3",
            "-fflags",
            "+bitexact",
            "-flags:a",
            "+bitexact",
            str(path),
        ],
        input=x.astype(np.float32).tobytes(),
        check=True,
    )


def main() -> None:
    cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/thaw-audio-src")
    from build_field_sounds import cached, main as build_field_sounds

    for name, spec in LOOPS.items():
        x = (
            wind()
            if spec is None
            else decode(cached(cache, spec[0]).read_bytes(), spec[1])
        )
        encode(level(loopable(x), LOOP_RMS, rms_db), OUT / f"{name}.ogg")
    build_field_sounds(cache)
    total = sum(p.stat().st_size for p in OUT.glob("*.ogg"))
    print(f"Audio bank: {total / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
