"""Cut the station effects from CC0 props and Yellowstone field recordings.

Crystal, processing, footsteps, weather and work come from
build_world_sounds.py.

    .venv/bin/python tools/viewer/build_field_sounds.py [CACHE]

The first run retrieves the source recordings. The same cache works offline.
See thaw-viewer/assets/LICENSES.md for the credits and the source pages.
"""

from functools import lru_cache
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote
from urllib.request import urlopen

import numpy as np
from scipy import signal

from build_audio_samples import OUT, RATE, decode, encode, short_term_db


LIBRARY = (
    "https://raw.githubusercontent.com/Mcamento8/open-game-sfx-index/"
    "34bbe8b525b5ceff3804915ea745532af11f6055/audio/"
)
PARK = "https://www.nps.gov/nps-audiovideo/legacy/mp3/imr/avElement/"
FIELD = {
    "bull": "yell-YELLMM8K2005914Bison.mp3",
    "chew": "yell-YELLBisonEating150313.mp3",
    "growl": "yell-YELLgrizzlyC20160626SM303143.mp3",
    "huff": "yell-YELLGrizzlyBearVocalizations20160520Android1.mp3",
    "bugle": "yell-YELLLakeElkRut20160913T004ms1.mp3",
    "lake": "yell-YellowstoneLakeSings.mp3",
    "spring": "yell-YELLAnemoneGeyser20150323T02msexcerpt01.mp3",
    "jet": "yell-090101GeyserHillBeehiveEruptionBinaural0101.mp3",
}
PACK = {
    "i": "impact-sounds",
    "r": "rpg-audio",
    "u": "interface-sounds",
    "p": "oga-rpg-pack/RPG Sound Pack/inventory",
    "s": "sci-fi-sounds",
}


def cached(cache, src):
    if src in FIELD:
        path = cache / FIELD[src]
        url = PARK + FIELD[src]
    else:
        k, name = src.split("/")
        member = PACK[k] + "/" + name + (".wav" if k == "p" else ".ogg")
        path = cache / "audio" / member
        url = LIBRARY + quote(member)
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=45) as response:
            path.write_bytes(response.read())
    return path


@lru_cache(maxsize=96)
def excerpt(cache, src, start, duration):
    path = cached(cache, src)
    if src in FIELD:
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-threads",
                "1",
                "-ss",
                str(start),
                "-i",
                str(path),
                "-t",
                str(duration),
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-f",
                "f32le",
                "-",
            ]
        )
        return np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    x = decode(path.read_bytes(), None)
    # Align props by their first contact, keeping a sliver of approach.
    edge = np.flatnonzero(abs(x) > abs(x).max() * 0.038)[0]
    return x[max(0, edge - 75) + round(start * RATE) :]


def band(x, low, high):
    return signal.sosfilt(
        signal.butter(2, (low, high), btype="bandpass", fs=RATE, output="sos"), x
    )


class Cue:
    def __init__(self, cache, duration):
        self.cache = cache
        self.mix = np.zeros(round(duration * RATE))

    def add(
        self,
        at,
        src,
        gain,
        rate=1,
        *,
        start=0,
        length=None,
        low=46,
        high=14500,
        attack=0.001,
        fade=0.04,
    ):
        """Place a mono cut. Positions and fades are in playback seconds."""
        first = round(at * RATE)
        n = len(self.mix) - first
        if length is not None:
            n = min(n, round(length * RATE))
        duration = round(n * rate / RATE + 0.04, 4)
        x = excerpt(self.cache, src, start, duration)
        # Filter before speeding up a source to keep it below Nyquist.
        if rate > 1:
            x = band(x, 40, 18800 / rate)
        y = np.interp(np.arange(0, len(x), rate)[:n], np.arange(len(x)), x)
        y = band(y, low, high)
        t = np.arange(len(y)) / RATE
        y *= np.minimum(1, t / attack) * np.minimum(1, (t[-1] - t) / fade)
        self.mix[first : first + len(y)] += gain * y / np.max(np.abs(y))

    def write(self, name, db, *, contact=False, space=0.0, trim=()):
        x = self.mix.copy()
        if space:
            # Separate the direct sound from the first scattered reflections.
            echo = band(x, 100, 2900)
            for delay, gain in (
                (0.061, 0.51),
                (0.089, -0.29),
                (0.124, 0.38),
                (0.221, 0.21),
                (0.339, -0.11),
            ):
                shift = round(delay * RATE)
                x[shift:] += echo[:-shift] * gain * space
        if contact:
            # Short final crumbs leave room for the next extraction.
            t = np.arange(len(x)) / RATE
            x *= np.exp(-np.maximum(t - 0.062, 0) / 0.104)
        x[-882:] *= np.linspace(1, 0, 882)
        x *= min(0.65 / np.max(abs(x)), 10 ** ((db - short_term_db(x)) / 20))
        if trim:
            # Set by ear against the finished level: (second, dB) points.
            x *= 10 ** (np.interp(np.arange(len(x)) / RATE, *zip(*trim)) / 20)
        path = OUT / f"{name}.ogg"
        encode(x, path)
        audio = decode(path.read_bytes(), None)
        peak = abs(signal.resample_poly(audio, 4, 1)).max()
        if not 0 < peak <= 0.88:
            raise ValueError(f"{name} peak {peak:.4f}")
        if contact:
            early = np.mean(audio[: RATE // 10] ** 2)
            late = np.mean(audio[-(RATE // 25) :] ** 2)
            if np.argmax(abs(audio)) >= RATE // 10 or late >= early / 100:
                raise ValueError(f"{name} contact attack or decay")
        print(name, round(short_term_db(audio), 1), round(peak, 3), flush=True)


def wildlife(cache):
    # Different expulsions of breath and different teeth pulling up stalks.
    for suffix, breath, chew, speed in [
        ("", 1.52, 24.21, 1.16),
        ("_2", 5.46, 27.66, 0.95),
        ("_3", 9.18, 38.91, 0.84),
    ]:
        c = Cue(cache, 1.16)
        c.add(
            0,
            "bull",
            0.68,
            speed,
            start=breath,
            low=128,
            high=3600,
            attack=0.04,
            fade=0.21,
        )
        c.add(0.35, "chew", 0.39, 1.12, start=chew, low=230, attack=0.045, fade=0.13)
        c.write("grazer" + suffix, -20, space=0.21)

    # A distant low throat followed by a much higher thin upper register.
    c = Cue(cache, 2.92)
    c.add(0, "jet", 0.33, 0.56, start=124, attack=0.37, fade=0.98, high=1600)
    c.add(0.02, "growl", 0.99, 0.65, start=29.81, attack=0.17, fade=0.66, high=4800)
    c.add(
        0.28,
        "bugle",
        0.28,
        0.47,
        start=196.69,
        attack=0.21,
        fade=0.82,
        low=440,
        high=2400,
    )
    c.add(0.38, "lake", 0.23, 0.31, start=2.14, attack=0.24, fade=0.88)
    c.write("leviathan", -16.5, space=0.57)

    c = Cue(cache, 2.38)
    c.add(0, "jet", 0.88, 0.57, start=157.6, length=0.88, attack=0.16, fade=0.54)
    c.add(0.06, "growl", 0.49, 0.74, start=10.6, attack=0.07, fade=0.87)
    c.add(0.54, "bugle", 0.22, 0.42, start=76.58, low=320, attack=0.13, fade=0.71)
    c.add(0.76, "jet", 0.54, 0.76, start=162.17, attack=0.37, fade=1.08, high=1200)
    c.write("retreat", -17.5, space=0.76)

    c = Cue(cache, 1.26)
    c.add(0, "huff", 0.91, 1.15, start=66.38, attack=0.021, fade=0.32)
    c.add(0.14, "bugle", 0.24, 1.04, start=76.64, length=0.52, attack=0.025, fade=0.19)
    c.add(0.74, "chew", 0.22, 1.44, start=27.69, attack=0.012, fade=0.22)
    c.write("stalker", -17, space=0.32)

    # A blow to the body, a claw through the suit and the snarl behind it.
    c = Cue(cache, 1.35)
    c.add(0, "i/impactPunch_heavy_004", 1, 0.62, high=5200)
    c.add(0, "i/impactSoft_heavy_001", 0.8, 0.6)
    c.add(0.004, "r/chop", 0.55, 0.9)
    c.add(0.018, "r/knifeSlice", 0.62, 0.72, low=500, high=9000)
    c.add(0.05, "r/cloth4", 0.5, 0.8, low=300)
    c.add(0.03, "huff", 0.62, 0.96, start=66.38, attack=0.012, fade=0.22, length=0.46)
    c.write("struck", -13, space=0.2)


def contacts(cache):
    for i, suffix in enumerate(["", "_2", "_3"]):
        c = Cue(cache, 0.432)
        c.add(0, f"i/impactMining_00{i}", 0.92, 0.76)
        c.add(0.013, f"i/impactMetal_heavy_00{i}", 0.52, 0.65, high=1900)
        c.add(0.108 + i * 0.014, f"i/footstep_concrete_00{i}", 0.54, 1.15, low=340)
        c.write("gather_ore" + suffix, -19, contact=True)

        # A leafy pull that builds and lets go. The hard onset of a contact
        # sound made it a shot or a blow.
        c = Cue(cache, 0.4)
        c.add(
            0,
            f"r/bookFlip{i + 1}",
            0.9,
            1.0,
            start=(0.09, 0.02, 0)[i],
            length=0.24,
            low=500,
            high=3600,
            attack=0.06,
            fade=0.12,
        )
        c.add(
            0.05 + i * 0.01,
            f"i/footstep_grass_00{i}",
            0.42,
            1.2,
            low=1800,
            high=11000,
            attack=0.05,
            fade=0.15,
        )
        c.write("gather_biological" + suffix, -22, contact=True)

        c = Cue(cache, 0.4)
        c.add(0, f"i/footstep_snow_00{i}", 1, 0.83)
        c.add(0.025, f"r/cloth{i + 1}", 0.4, 1.2)
        c.write("gather" + suffix, -20, contact=True)


def equipment(cache):
    c = Cue(cache, 0.87)
    c.add(0, "r/metalLatch", 0.6, 0.78, length=0.28, attack=0.05)
    c.add(0.072, "jet", 0.56, 1.7, start=153.42, attack=0.028, fade=0.66, low=1540)
    c.add(0.123, "i/impactMetal_medium_002", 0.53, 0.59, high=2470)
    c.write("deposit_thermal", -18, space=0.15, trim=((0, -27), (0.04, -7), (0.1, -6)))

    c = Cue(cache, 0.52)
    c.add(0, "p/metal-small1", 0.6, 0.83)
    c.add(0.056, "i/impactPlate_heavy_002", 0.85, 0.71, high=4800)
    c.add(0.182, "u/switch_003", 0.52, 0.64)
    c.write("deposit_power", -18, space=0.14)

    c = Cue(cache, 0.75)
    c.add(0, "r/dropLeather", 0.88, 0.83)
    c.add(0.042, "spring", 0.55, 1.37, start=16.55, attack=0.025, fade=0.4, high=2500)
    c.add(0.22, "p/bubble3", 0.54, 0.89)
    c.write("deposit_bio", -19, space=0.13)

    # The emitter snaps open first. A column of steam and an ice return
    # carry the rest of the motion without a pitched electronic sweep.
    for i, suffix in enumerate(["", "_2", "_3"]):
        c = Cue(cache, 1.47)
        c.add(0, f"i/impactPlate_medium_00{i}", 0.82, 0.58, length=0.155)
        c.add(
            0.009,
            "jet",
            0.69,
            1.65,
            start=122 + 1.42 * i,
            low=540,
            attack=0.01,
            fade=0.72,
            length=0.76,
        )
        c.add(
            0.022,
            "jet",
            0.94,
            0.63,
            start=158 + i,
            high=550,
            attack=0.016,
            fade=0.71,
            length=0.82,
        )
        c.add(
            0.095,
            "lake",
            0.6,
            0.46,
            start=(2.28, 7.75, 78.17)[i],
            attack=0.023,
            fade=0.93,
        )
        c.write("repel" + suffix, -15.5, space=0.72)


def instruments(cache):
    # A light detent for focus, a spring switch for confirmation and a
    # sliding lock for navigation. Only latched actions have a return.
    for i, suffix in enumerate(["", "_2", "_3"]):
        c = Cue(cache, 0.123)
        c.add(0, f"u/click_00{i + 1}", 0.69, 0.81)
        c.add(0.015, f"i/impactGeneric_light_00{i}", 0.43, 0.85, high=3700)
        c.write("ui_click" + suffix, -28)

    c = Cue(cache, 0.081)
    c.add(0, "u/tick_004", 1, 0.85, high=3500)
    c.write("ui_hover", -34)

    c = Cue(cache, 0.26)
    c.add(0, "r/cloth3", 0.54, 1.54)
    c.add(0.038, "i/impactSoft_heavy_001", 0.9, 0.85, high=2300)
    c.write("ui_close", -26)

    c = Cue(cache, 0.34)
    c.add(0, "r/metalClick", 0.8, 0.76)
    c.add(0.052, "u/switch_006", 0.95, 0.71)
    c.add(0.084, "r/handleCoins2", 0.15, 1.48)
    c.write("ui_confirm", -24)

    c = Cue(cache, 0.244)
    c.add(0, "u/scratch_004", 0.8, 0.6, high=2400)
    c.add(0.037, "i/impactWood_medium_002", 1, 0.55, high=780)
    c.write("ui_error", -24)

    c = Cue(cache, 0.29)
    c.add(0, "p/cloth", 0.62, 1.63, low=780)
    c.add(0.018, "u/toggle_001", 0.64, 1.4)
    c.write("ui_toast", -29)

    # A headset keying open, then two muted taps: it repeats, so no tune.
    c = Cue(cache, 0.62)
    c.add(0, "u/switch_004", 0.2, 0.89)
    c.add(0.008, "jet", 0.2, 1.36, start=147.1, low=1840, high=4100, fade=0.2, length=0.25)
    c.add(0.08, "i/impactBell_heavy_002", 0.9, 1.7, low=500, high=5200, length=0.2, fade=0.12)
    c.add(0.2, "i/impactBell_heavy_002", 1, 2.14, low=500, high=5200, fade=0.3)
    c.write("message", -20)

    c = Cue(cache, 0.38)
    c.add(0, "u/switch_001", 0.61, 0.75)
    c.add(0.06, "u/switch_005", 0.9, 0.55)
    c.add(0.098, "r/clothBelt", 0.74, 0.76, high=1300)
    c.write("rejected", -24)


def station(cache):
    c = Cue(cache, 1.16)
    c.add(0, "i/impactGlass_heavy_002", 0.83, 0.55)
    c.add(0.05, "lake", 0.73, 0.67, start=2.36, attack=0.012, fade=0.51)
    c.write("ice", -17, space=0.6)

    c = Cue(cache, 1.82)
    c.add(0, "jet", 1, 0.72, start=160.1, high=1160, attack=0.26, fade=0.78)
    c.add(0.104, "lake", 0.64, 0.83, start=77.94, attack=0.32, fade=0.81)
    c.add(0.28, "i/footstep_snow_003", 0.53, 0.46)
    c.write("front", -17, space=0.44)

    c = Cue(cache, 1.45)
    c.add(0, "spring", 0.82, 0.7, start=18.89, attack=0.063, fade=0.53)
    c.add(0.14, "jet", 0.43, 1.04, start=164.8, attack=0.26, fade=0.69)
    c.write("flood", -16, space=0.21)

    c = Cue(cache, 1.18)
    c.add(0, "p/bubble2", 0.83, 0.66)
    c.add(0.047, "chew", 0.75, 0.86, start=27.51, low=450, attack=0.044, fade=0.64)
    c.add(0.25, "p/bubble", 0.37, 1.22)
    c.write("plague", -17)

    c = Cue(cache, 0.95)
    c.add(0, "i/impactBell_heavy_003", 1, 0.64, high=2100)
    c.add(0.266, "i/impactBell_heavy_001", 0.67, 0.64, high=1820)
    c.write("critical", -16, space=0.42)

    # The red line: the same bell, three quick strokes, called twice.
    c = Cue(cache, 3.3)
    for call in (0, 2):
        for stroke in range(3):
            c.add(call + 0.18 * stroke, "i/impactBell_heavy_003", 1, 0.86, high=2900)
    c.write("alarm", -16, space=0.3)

    c = Cue(cache, 1.6)
    c.add(0, "u/switch_007", 0.78, 0.58)
    c.add(0.042, "s/engineCircular_001", 0.58, 0.45, high=880, fade=1.13)
    c.add(0.16, "i/impactSoft_heavy_003", 0.55, 0.67)
    c.write("power_down", -17, space=0.24)

    c = Cue(cache, 1.57)
    c.add(0, "r/bookClose", 0.8, 0.74)
    c.add(0.087, "p/beads", 0.51, 1.12)
    c.add(0.183, "i/impactBell_heavy_002", 0.58, 1.25, low=520, high=3300)
    # Quieter knock before the bell, and no click on its first reflection.
    dip = ((0.08, -9), (0.16, -5), (0.22, -5), (0.235, -11), (0.255, -11), (0.28, -5), (0.4, -5), (0.45, 0))
    c.write("win", -18, space=0.53, trim=dip)

    c = Cue(cache, 1.72)
    c.add(0, "r/doorClose_3", 1, 0.64, high=900)
    c.add(0.2, "lake", 0.73, 0.36, start=7.68, attack=0.067, fade=0.85)
    c.write("loss", -18, space=0.76)


def chapters(cache):
    # Short, quiet scene changes. Each cue has a near sound and a
    # receding field layer. The mixer places the pair as one source.
    c = Cue(cache, 2.4)
    c.add(0.16, "jet", 0.41, 0.78, start=132, low=940, attack=0.09, fade=1.7)
    c.add(0.29, "s/spaceEngineLow_000", 0.64, 0.92, high=430, attack=0.41, fade=0.83)
    c.write("field_warmth", -21, space=0.23)

    c = Cue(cache, 2.17)
    c.add(0, "lake", 0.78, 1.18, start=6.34, attack=0.13, fade=0.83)
    c.add(0.48, "i/impactGlass_light_004", 0.41, 0.54)
    c.add(0.63, "spring", 0.29, 0.82, start=13.6, attack=0.07, fade=0.64)
    c.write("field_thaw", -22, space=0.46)

    c = Cue(cache, 2.32)
    c.add(0, "chew", 0.52, 0.86, start=24.01, attack=0.05, fade=0.8)
    c.add(0.28, "bull", 0.83, 0.76, start=5.24, attack=0.18, fade=0.48)
    c.add(1.35, "i/footstep_grass_004", 0.32, 0.68)
    c.write("field_herd", -21, space=0.24)

    c = Cue(cache, 2.77)
    c.add(0, "jet", 0.7, 0.87, start=115.4, attack=0.31, fade=1.66, high=1230)
    c.add(0.31, "bugle", 0.45, 0.37, start=76.47, attack=0.24, fade=1.18)
    c.add(0.41, "growl", 0.58, 0.58, start=27.7, attack=0.08, fade=1.32)
    c.write("field_horizon", -21, space=0.6)

    c = Cue(cache, 2.37)
    c.add(0, "spring", 0.51, 0.79, start=12.7, attack=0.17, fade=1.13)
    c.add(0.25, "p/bottle", 0.65, 0.78, high=4200)
    c.add(0.66, "p/bubble", 0.44, 0.92)
    c.add(0.89, "r/handleSmallLeather", 0.26, 0.67)
    c.write("field_collector", -22, space=0.17)

    c = Cue(cache, 2.06)
    c.add(0.04, "p/metal-small3", 0.7, 0.58)
    c.add(0.25, "u/switch_003", 0.87, 0.67, high=3800)
    c.add(0.35, "s/engineCircular_000", 0.51, 0.66, high=900, attack=0.29, fade=0.84)
    c.write("field_relay", -21, space=0.28)

    c = Cue(cache, 2.14)
    c.add(0.08, "u/toggle_004", 0.74, 0.79)
    c.add(
        0.13,
        "jet",
        0.47,
        1.43,
        start=103.2,
        low=950,
        high=3700,
        attack=0.061,
        fade=0.36,
        length=1.12,
    )
    c.add(0.66, "r/cloth2", 0.39, 1.03)
    c.add(1.26, "u/switch_002", 0.51, 0.88)
    c.write("field_channel", -23)

    c = Cue(cache, 2.91)
    c.add(0, "lake", 1, 0.91, start=77.14, attack=0.32, fade=1.1)
    c.add(0.17, "lake", 0.46, 0.44, start=1.61, attack=0.69, fade=1.35)
    c.write("field_lake", -21, space=0.36)


def main(cache=None):
    if cache is None:
        cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/thaw-audio-src")
    cache.mkdir(exist_ok=True, parents=True)
    for group in wildlife, contacts, equipment, instruments, station, chapters:
        group(cache)


if __name__ == "__main__":
    main()
