"""Offline Foley for Nansen. Rebuild from the bundled Kenney source cuts.

Use the same mono Vorbis writer as the original pack. All times are seconds.
Keep the source cuts independent so consecutive runs give the same samples.
"""

import numpy as np
from scipy import signal

from build_audio_samples import OUT, RATE, decode, encode, short_term_db


def track(duration):
    return np.arange(round(duration * RATE)) / RATE


def layer(dst, src, start, gain):
    first = round(start * RATE)
    n = min(len(dst) - first, len(src))
    if n > 0:
        dst[first : first + n] += gain * src[:n]


def cut(name, speed=1.0):
    data = decode((OUT / f"{name}.ogg").read_bytes(), None)
    return np.interp(np.arange(0, len(data), speed), np.arange(len(data)), data)


def band(x, low, high):
    filt = signal.butter(2, (low, high), btype="bandpass", fs=RATE, output="sos")
    return signal.sosfilt(filt, x)


def air(t, low, high, seed):
    breath = band(np.random.default_rng(seed).normal(size=t.size), low, high)
    return breath / np.std(breath)


def hit(t, base, decay, seed, hardness=1.0):
    """Small imperfect enclosure with a short broadband attack."""
    wave = air(t, 340, 7400, seed) * np.exp(-t / 0.003) * hardness
    for i, ratio in enumerate((1, 1.81, 2.47, 4.15, 6.22)):
        freq = ratio * base
        wave += (
            np.sin(2 * np.pi * freq * t) * np.exp(-t * (1 + 0.7 * i) / decay) / (i + 1)
        )
    return wave * (1 - np.exp(-t / 0.0005))


def throat(t, notes, seed, formants):
    """Breathy call with an irregular pulse train and independent air path."""
    low = air(t, 3, 26, seed)
    rate = np.interp(t, *zip(*notes)) * (1 + 0.023 * low)
    cycle = 2 * np.pi * np.cumsum(rate) / RATE
    source = np.tanh(2 * np.sin(cycle) + 0.44 * np.sin(0.5 * cycle))
    source += 0.38 * air(t, 55, 1550, seed + 1)
    voice = 0.37 * source
    for low_hz, high_hz, gain in formants:
        voice += gain * band(source, low_hz, high_hz)
    return voice * (0.87 + 0.13 * low)


def ice():
    # A tension release and the much longer, descending plate resonance.
    t = track(1.16)
    x = 0.11 * air(t, 55, 320, 5) * np.exp(-t / 0.3)
    for start, freq, strength in ((0, 380, 0.4), (0.031, 260, 0.7), (0.158, 310, 0.19)):
        layer(x, hit(t, freq, 0.074, 13), start, strength)
    for speed, amp in ((0.59, 0.9), (0.91, 0.37)):
        layer(x, cut("ice", speed), 0.022, amp)
    x += (
        0.16
        * np.sin(2 * np.pi * (116 * t - 22 * t * t) + 0.48 * np.sin(52 * t))
        * np.exp(-t / 0.38)
    )
    return x


def wildlife():
    t = track(2.92)
    call = throat(
        t,
        [(0, 46), (0.38, 57), (0.95, 78), (1.25, 71), (1.89, 49), (2.8, 39)],
        65,
        [(94, 165, 1.1), (315, 378, 1.6), (570, 790, 0.65)],
    )
    swell = np.interp(
        t,
        [0, 0.2, 0.74, 1.22, 1.39, 1.62, 2.56, 2.91],
        [0, 0.2, 0.92, 0.83, 0.56, 0.62, 0.04, 0],
    )
    call += 0.34 * air(t, 48, 160, 61) + 0.13 * air(t, 620, 1750, 64)
    yield "leviathan", call * swell, -16
    # A bank of the wings and a fading exhalation. Only the witnessed
    # departure plays this sound.
    t = track(2.38)
    wing = air(t, 44, 225, 63) + 0.25 * air(t, 510, 1630, 47)
    wing *= np.exp(-(((t - 0.33) / 0.21) ** 2)) + 0.56 * np.exp(
        -(((t - 1.06) / 0.3) ** 2)
    )
    voice = throat(
        t,
        [(0, 87), (0.46, 126), (1.34, 81), (2.38, 54)],
        56,
        [(148, 281, 1.34), (480, 605, 0.68)],
    )
    wing += voice * np.interp(t, [0, 0.14, 0.43, 1.6, 2.38], [0, 0.85, 0.95, 0.19, 0])
    yield "retreat", wing, -17
    t = track(0.96)
    snort = throat(
        t,
        [(0, 84), (0.16, 148), (0.39, 108), (0.6, 82), (0.95, 70)],
        32,
        [(360, 485, 1.4), (880, 1180, 0.73)],
    )
    snort *= np.interp(
        t, [0, 0.065, 0.15, 0.34, 0.5, 0.55, 0.95], [0, 0.4, 0.76, 0.48, 0.05, 0, 0]
    )
    snort += 0.21 * air(t, 180, 1650, 14) * np.exp(-(((t - 0.54) / 0.15) ** 2))
    layer(snort, cut("gather", 0.72), 0.38, 0.58)
    yield "grazer", snort, -20
    t = track(1.16)
    cry = throat(
        t,
        [(0, 156), (0.16, 242), (0.23, 185), (0.58, 112), (1.16, 97)],
        55,
        [(490, 650, 1.5), (1340, 1730, 1.25)],
    )
    yield "stalker", cry * (1 - np.exp(-t / 0.016)) * np.exp(-t / 0.31), -17


def instruments():
    # Use the same switch body throughout. A return spring follows the press.
    for name, pitch, release, db in [
        ("ui_hover", 710, 0, -32),
        ("ui_click", 439, 0.039, -25),
        ("ui_open", 365, 0.066, -24),
        ("ui_close", 278, 0.042, -25),
        ("ui_confirm", 509, 0.083, -23),
        ("ui_error", 164, 0.074, -23),
        ("ui_toast", 612, 0, -28),
        ("message", 515, 0.052, -26),
        ("rejected", 189, 0.11, -22),
        ("quarantine", 123, 0.123, -20),
    ]:
        t = track(0.25)
        body = hit(t, pitch, 0.016, pitch, 0.45)
        if release:
            up = name in ("ui_open", "ui_confirm", "message")
            layer(
                body,
                hit(t, pitch * (1.47 if up else 0.75), 0.028, 10, 0.23),
                release,
                0.74,
            )
        if name == "message":
            body += 0.42 * air(t, 430, 2800, 29) * np.exp(-t / 0.039)
        yield name, body, db
    for name, freq in [("win", 344), ("loss", 172)]:
        t = track(1.18)
        x = hit(t, 190, 0.045, 8)
        layer(x, hit(t, 258, 0.06, 5, 0.17), 0.08, 0.64)
        x += 0.26 * air(t, 82, 204, 61) * np.exp(-(((t - 0.24) / 0.2) ** 2))
        layer(x, hit(t, freq, 0.28, 19, 0.06), 0.125, 0.75)
        yield name, x, -19


def equipment():
    t = track(0.43)
    for name, freq in [("crystal", 1120), ("ore", 291), ("biological", 174)]:
        x = hit(t, freq, 0.092 if name == "crystal" else 0.039, freq, 0.62)
        if name == "crystal":
            layer(x, cut("ice", 1.64), 0, 1.1)
        if name == "ore":
            layer(x, cut("deposit_power", 0.81), 0.023, 1.55)
        if name == "biological":
            x += 0.48 * air(t, 225, 1440, 28) * np.exp(-t / 0.043)
            layer(x, cut("gather", 1.21), 0.022, 1.4)
        layer(x, hit(t, 277, 0.017, 9, 0.34), 0.129, 0.21)
        yield "gather_" + name, x, -19
    t = track(0.88)
    x = hit(t, 178, 0.07, 8, 0.55)
    layer(x, cut("deposit_thermal", 0.91), 0.036, 1.55)
    layer(x, cut("deposit_power", 1.28), 0.196, 0.89)
    x += 0.24 * air(t, 170, 1750, 15) * np.exp(-(((t - 0.26) / 0.113) ** 2))
    yield "process", x, -19
    x = hit(t, 247, 0.07, 16, 0.31)
    layer(x, cut("gather", 1.25), 0.029, 2.05)
    layer(x, hit(t, 168, 0.054, 36, 0.25), 0.115, 0.75)
    yield "deposit_bio", x, -20
    t = track(1.47)
    # Pressure wave moving through ice, with the transducer latch in front.
    x = hit(t, 373, 0.019, 2)
    layer(x, cut("deposit_thermal", 1.31), 0.006, 0.9)
    layer(x, 0.5 * ice(), 0.039, 0.86)
    pulse = np.sin(2 * np.pi * (67 * t + 2.6 * (1 - np.exp(-t / 0.053))))
    x += (
        pulse + 0.43 * np.sin(2 * np.pi * 169 * t) + 0.52 * air(t, 60, 355, 29)
    ) * np.exp(-t / 0.235)
    yield "repel", x, -15
    yield "front", ice(), -17


def main():
    for name, x, db in (*instruments(), *wildlife(), *equipment()):
        # The final guard is before Vorbis. Check reconstructed peaks on decode.
        x = signal.sosfilt(signal.butter(2, 36, "highpass", fs=RATE, output="sos"), x)
        x[:22] *= np.linspace(0, 1, 22)
        x[-882:] *= np.linspace(1, 0, 882)
        x *= min(0.68 / np.max(np.abs(x)), 10 ** ((db - short_term_db(x)) / 20))
        encode(x, OUT / f"{name}.ogg")
        print(name, flush=True)


if __name__ == "__main__":
    main()
