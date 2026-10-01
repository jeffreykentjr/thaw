#!/usr/bin/env python3
"""Rebuild the viewer's sound samples from their CC0 sources.

Downloads the three Kenney packs (CC0) into CACHE, cuts and shapes one clip
per cue with ffmpeg, trims silence, sets loudness, and writes mono 44.1 kHz
OGG Vorbis files to thaw-viewer/assets/audio/. The wind loop is synthesized here (own
work). Needs ffmpeg with libvorbis, numpy and scipy.

    python3 tools/viewer/build_audio_samples.py [CACHE]
"""

import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from scipy import signal

RATE = 44_100
OUT = Path(__file__).resolve().parents[2] / "thaw-viewer" / "assets" / "audio"
PACKS = {
    "interface": "https://kenney.nl/media/pages/assets/interface-sounds/"
    "fa43c1dd4d-1677589452/kenney_interface-sounds.zip",
    "scifi": "https://kenney.nl/media/pages/assets/sci-fi-sounds/"
    "6b296f9ecf-1677589334/kenney_sci-fi-sounds.zip",
    "impact": "https://kenney.nl/media/pages/assets/impact-sounds/"
    "87b4ddecda-1677589768/kenney_impact-sounds.zip",
}

# name: (pack, file, ffmpeg filter or None, loudness class)
# Loudness classes: "world" and "alert" are world cues, "ui" the interface.
CUES = {
    "deposit_thermal": (
        "scifi",
        "doorClose_000",
        "atrim=0:0.35,lowpass=f=3000,afade=t=out:st=0.2:d=0.15",
        "world",
    ),
    "deposit_power": ("impact", "impactMetal_light_002", None, "world"),
    "deposit_bio": ("impact", "impactGlass_medium_001", None, "world"),
    "process": ("scifi", "computerNoise_002", "atrim=0:0.45,afade=t=out:st=0.25:d=0.2", "world"),
    "gather": ("impact", "footstep_snow_001", "asetrate=37485,aresample=44100", "world"),
    "critical": (
        "scifi",
        "forceField_000",
        "asetrate=22050,aresample=44100,lowpass=f=1200,afade=t=in:d=0.6",
        "alert",
    ),
    "failed": ("scifi", "explosionCrunch_000", None, "alert"),
    "power_down": ("scifi", "doorClose_001", "asetrate=30870,aresample=44100", "alert"),
    "ice": ("impact", "impactGlass_heavy_001", "asetrate=35280,aresample=44100", "world"),
    "front": (
        "impact",
        "impactGlass_heavy_004",
        "asetrate=26460,aresample=44100,apad=pad_dur=0.6",
        "alert",
    ),
    "flood": (
        "scifi",
        "thrusterFire_002",
        "atrim=0:1.4,lowpass=f=1100,afade=t=in:d=0.15,afade=t=out:st=0.9:d=0.5",
        "alert",
    ),
    "plague": ("scifi", "slime_000", None, "alert"),
    "grazer": ("impact", "impactSoft_heavy_001", "asetrate=35280,aresample=44100", "world"),
    "stalker": (
        "scifi",
        "forceField_003",
        "asetrate=26460,aresample=44100,lowpass=f=1800",
        "alert",
    ),
    "leviathan": ("scifi", "lowFrequency_explosion_000", None, "alert"),
    "repel": ("scifi", "laserLarge_001", None, "world"),
    "message": ("interface", "drop_002", None, "world"),
    "rejected": ("interface", "glass_003", "asetrate=26460,aresample=44100", "world"),
    "quarantine": ("scifi", "forceField_001", None, "world"),
    "win": ("interface", "confirmation_004", None, "alert"),
    "loss": ("interface", "minimize_005", "asetrate=35280,aresample=44100", "alert"),
    # Interface: glass taps, not beeps (the frosted instrument glass HUD).
    "ui_click": ("interface", "glass_005", None, "ui"),
    "ui_hover": ("interface", "glass_006", "asetrate=52920,aresample=44100,highpass=f=1500", "ui"),
    "ui_open": ("interface", "glass_001", None, "ui"),
    "ui_close": ("interface", "glass_003", "asetrate=37485,aresample=44100", "ui"),
    "ui_confirm": ("interface", "glass_004", "afade=t=out:st=0.3:d=0.35", "ui"),
    "ui_error": ("interface", "glass_002", "asetrate=28665,aresample=44100", "ui"),
    "ui_toast": ("interface", "glass_002", None, "ui"),
}
# The "front" cue layers a low boom under the pitched ice crack.
FRONT_LAYER = ("scifi", "lowFrequency_explosion_001")

# Loops: (pack, file, filter) or None for the synthesized wind.
LOOPS = {
    "amb_wind": None,
    "amb_hum": ("scifi", "spaceEngineLow_000", "lowpass=f=450,highpass=f=40,bass=g=4:f=110"),
    "amb_vent": (
        "scifi",
        "thrusterFire_001",
        "asetrate=26460,aresample=44100,lowpass=f=1400,highpass=f=25",
    ),
}
LOOP_SECONDS = 6.0
FADE = 1.0

# Short-term (100 ms window) peak loudness in dBFS per class; loops use RMS.
TARGET = {"world": -15.0, "alert": -13.0, "ui": -21.0}
LOOP_RMS = -20.0
PEAK_CEILING = -1.0


def fetch(cache: Path, pack: str) -> zipfile.ZipFile:
    path = cache / f"{pack}.zip"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(PACKS[pack]) as r:
            path.write_bytes(r.read())
    return zipfile.ZipFile(path)


def decode(data: bytes, filt: str | None) -> np.ndarray:
    args = ["ffmpeg", "-v", "error", "-i", "pipe:0"]
    if filt:
        args += ["-af", filt]
    args += ["-ac", "1", "-ar", str(RATE), "-f", "f32le", "pipe:1"]
    raw = subprocess.run(args, input=data, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def load(cache: Path, pack: str, name: str, filt: str | None) -> np.ndarray:
    z = fetch(cache, pack)
    member = next(n for n in z.namelist() if n.endswith(f"/{name}.ogg") or n == f"{name}.ogg")
    return decode(z.read(member), filt)


def trim(x: np.ndarray) -> np.ndarray:
    above = np.nonzero(np.abs(x) > 10 ** (-50 / 20))[0]
    if len(above) == 0:
        return x
    start = max(0, above[0] - int(0.002 * RATE))
    end = min(len(x), above[-1] + int(0.02 * RATE))
    x = x[start:end].copy()
    fade = min(int(0.005 * RATE), len(x) // 4)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    return x


# np.square, not `x**2`: numpy 1.26 on Python 3.14 can square a caller's
# array in place when it takes it for a temporary.
def rms_db(x: np.ndarray) -> float:
    return 10 * np.log10(np.mean(np.square(x)) + 1e-12)


def short_term_db(x: np.ndarray) -> float:
    win = int(0.1 * RATE)
    if len(x) <= win:
        return rms_db(x)
    power = np.convolve(np.square(x), np.ones(win) / win, mode="valid")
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
    body = signal.sosfilt(signal.butter(2, [120, 700], "bandpass", fs=RATE, output="sos"), white)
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
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1",
         "-i", "pipe:0", "-c:a", "libvorbis", "-q:a", "3", "-fflags", "+bitexact",
         "-flags:a", "+bitexact", str(path)],
        input=x.astype(np.float32).tobytes(),
        check=True,
    )


def main() -> None:
    cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/thaw-audio-src")
    for name, (pack, src, filt, cls) in CUES.items():
        x = trim(load(cache, pack, src, filt))
        if name == "front":
            boom = trim(load(cache, *FRONT_LAYER, None))
            n = max(len(x), len(boom))
            x = np.pad(x, (0, n - len(x))) + 0.8 * np.pad(boom, (0, n - len(boom)))
        encode(level(x, TARGET[cls], short_term_db), OUT / f"{name}.ogg")
    for name, spec in LOOPS.items():
        x = wind() if spec is None else load(cache, *spec)
        x = loopable(x)
        encode(level(x, LOOP_RMS, rms_db), OUT / f"{name}.ogg")
    total = sum(p.stat().st_size for p in OUT.glob("*.ogg"))
    print(f"{len(CUES) + len(LOOPS)} clips, {total / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
