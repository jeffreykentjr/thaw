#!/usr/bin/env python3
"""Stage three original contact sound recipes for listening, without downloads.

Writes PCM WAV and OGG candidates into a new directory only. Nothing is
registered in the game sound bank or accepted for runtime playback.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np

RATE = 44_100
PEAK_DB = -1.0
# Leave codec/interpolation headroom while retaining the encoded -1 dB ceiling.
SOURCE_PEAK_DB = -2.0
WORLD_DB = -15.0
PROFILES = {"crystal": (0.28, 17), "ore": (0.26, 29), "biological": (0.34, 43)}


def contact(profile, seed=0):
    """A short contact: damped resonances and grit, or a softer fiber pulse."""
    seconds, stream = PROFILES[profile]
    time = np.arange(round(seconds * RATE), dtype=np.float64) / RATE
    noise = np.random.default_rng(np.random.SeedSequence([seed, stream])).standard_normal(len(time))
    if profile == "biological":
        kernel = np.hanning(31)
        fiber = np.convolve(noise, kernel / kernel.sum(), mode="same")
        pulse = np.sin(2 * np.pi * 280 * time) * np.exp(-24 * time)
        body = fiber * np.exp(-20 * time) + 0.12 * pulse
        attack = 1 - np.exp(-time / 0.012)
    else:
        frequencies = (2300, 3700, 6100) if profile == "crystal" else (650, 1100, 1850)
        decays = (28, 40, 55) if profile == "crystal" else (20, 34, 42)
        body = sum(np.sin(2 * np.pi * frequency * time) * np.exp(-decay * time) / (i + 1)
                   for i, (frequency, decay) in enumerate(zip(frequencies, decays)))
        grit = np.diff(noise, prepend=noise[0])
        body += 0.12 * grit * np.exp(-65 * time)
        attack = 1 - np.exp(-time / 0.0015)
    release = np.clip((seconds - time) / 0.025, 0, 1)
    return body * attack * release


def short_term_db(samples):
    window = min(round(0.1 * RATE), len(samples))
    power = np.square(samples)
    # A running sum avoids a convolution proportional to the window length.
    total = np.concatenate(([0.0], np.cumsum(power)))
    loudest = np.max((total[window:] - total[:-window]) / window)
    return float(10 * np.log10(max(loudest, 1e-15)))


def normalized(samples):
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim != 1 or len(samples) < round(0.15 * RATE) or len(samples) > round(0.5 * RATE):
        raise ValueError("contact must be a mono waveform lasting 0.15 to 0.5 seconds")
    if not np.isfinite(samples).all() or not np.any(samples):
        raise ValueError("contact must contain finite, nonzero samples")
    samples = samples / np.max(np.abs(samples))
    gain = 10 ** ((WORLD_DB - short_term_db(samples)) / 20)
    ceiling = 10 ** (SOURCE_PEAK_DB / 20)
    gain = min(gain, ceiling / np.max(np.abs(samples)))
    result = samples * gain
    # Prevent accidental late, looping or sustained recipes from becoming contacts.
    first = result[:round(0.1 * RATE)]
    tail = result[-round(0.04 * RATE):]
    if np.argmax(np.abs(result)) >= len(first) or np.mean(np.square(tail)) >= 0.01 * np.mean(np.square(first)):
        raise ValueError("contact must peak in its first 100 ms and decay by at least 20 dB")
    return result


def pcm(samples):
    return np.rint(samples * 32767).astype("<i2").tobytes()


def decoded_samples(path, oversample=1):
    """Decode the actual Vorbis bytes, optionally reconstructing at 4x rate."""
    command = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path)]
    if oversample != 1:
        command += ["-af", f"aresample={RATE * oversample}:filter_size=32:filter_type=kaiser:kaiser_beta=9:exact_rational=1"]
    result = subprocess.run(command + ["-f", "f32le", "pipe:1"],
                            capture_output=True, check=True, timeout=20)
    return np.frombuffer(result.stdout, dtype="<f4")


def encoded_levels(path):
    decoded = decoded_samples(path)
    reconstructed = decoded_samples(path, 4)
    for samples in (decoded, reconstructed):
        if not len(samples) or not np.isfinite(samples).all() or not np.any(samples):
            raise ValueError("encoded contact must contain finite nonzero samples")
    peak = float(20 * np.log10(np.max(np.abs(decoded))))
    true_peak = float(20 * np.log10(np.max(np.abs(reconstructed))))
    if max(peak, true_peak) > PEAK_DB:
        raise ValueError(f"encoded contact exceeds {PEAK_DB} dB ceiling: {peak:.3f} dBFS, {true_peak:.3f} dBTP")
    return peak, true_peak


def stage(out, seed=0):
    out = Path(out)
    if os.path.lexists(out):
        raise FileExistsError(f"refusing existing output: {out}")
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError("seed must be an integer from 0 to 4294967295")
    # Validate every recipe before creating output or starting an encoder.
    candidates = {name: normalized(contact(name, seed)) for name in PROFILES}
    version = subprocess.check_output(["ffmpeg", "-version"], text=True, timeout=10).splitlines()[0]
    out.mkdir(parents=True, exist_ok=False)
    record = {"status": "started", "purpose": "staged listening candidates, not accepted game audio",
              "source": "original procedural work in stage_contact_audio.py",
              "seed": seed, "sample_rate": RATE, "ffmpeg": version, "clips": {}}
    primary_error = None
    try:
        for name, samples in candidates.items():
            wav = out / f"contact_{name}.wav"
            with wave.open(str(wav), "wb") as stream:
                stream.setnchannels(1)
                stream.setsampwidth(2)
                stream.setframerate(RATE)
                stream.writeframes(pcm(samples))
            ogg = out / f"contact_{name}.ogg"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(wav),
                            "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "3",
                            "-fflags", "+bitexact", "-flags:a", "+bitexact", str(ogg)],
                           check=True, timeout=20)
            decoded_peak, true_peak = encoded_levels(ogg)
            record["clips"][name] = {
                "frames": len(samples), "peak_dbfs": float(20 * np.log10(np.max(np.abs(samples)))),
                "short_term_dbfs": short_term_db(samples),
                "decoded_peak_dbfs": decoded_peak, "reconstructed_4x_peak_dbtp": true_peak,
                "wav_sha256": hashlib.sha256(wav.read_bytes()).hexdigest(),
                "ogg_sha256": hashlib.sha256(ogg.read_bytes()).hexdigest(),
            }
        pack = {"version": 1, "root": ".", "contact_sounds": {
            name: f"contact_{name}.ogg" for name in PROFILES}}
        (out / "contact-pack.json").write_text(json.dumps(pack, indent=2) + "\n")
        record["status"] = "staged"
    except Exception as error:
        primary_error = error
        record.update(status="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        try:
            (out / "recipe.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
        except Exception as record_error:
            if primary_error is None:
                raise
            primary_error.add_note(
                f"Failed to record candidates: {type(record_error).__name__}: {record_error}")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="new directory for staged WAV/OGG clips")
    parser.add_argument("--seed", type=int, default=0, help="deterministic recipe seed")
    args = parser.parse_args()
    try:
        result = stage(args.out, args.seed)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        details = [f"{type(error).__name__}: {error}", *getattr(error, "__notes__", [])]
        parser.exit(1, "\n".join(details) + "\n")
    print(f"Staged {len(result['clips'])} contact candidates for listening in {args.out}")


if __name__ == "__main__":
    main()
