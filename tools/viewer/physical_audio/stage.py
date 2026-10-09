#!/usr/bin/env python3
"""Shape the retained ElevenLabs masters locally; this makes no API calls."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.viewer.stage_contact_audio import encoded_levels, short_term_db

RATE = 44100
# These are editorial cuts from three retained six-second generated masters.
# The machinery source has its clearest dry latches at the beginning.
CUTS = {
    'process_start': ('completion', 0.80, 1.80, 0.55, -19.0),
    'process_work': ('completion', 2.20, 3.40, 1.20, -23.0),
    'process_complete': ('completion', 0.00, 0.68, 0.68, -16.0),
    'repel_charge': ('repel', 0.00, 1.70, 0.42, -20.0),
    'repel': ('repel', 1.70, 3.35, 1.65, -14.0),
    'leviathan_retreat': ('retreat', 0.00, 5.65, 5.65, -17.0),
}


def decode(path):
    # A literal average, not ffmpeg's power-preserving stereo downmix, keeps
    # headroom while preserving the original source bytes separately.
    result = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
                             '-af', 'pan=mono|c0=0.5*c0+0.5*c1', '-ar', str(RATE),
                             '-f', 'f32le', 'pipe:1'], capture_output=True, check=True, timeout=20)
    return np.frombuffer(result.stdout, dtype='<f4').astype(np.float64)


def cut(samples, start, end, duration, level, loop=False):
    segment = samples[round(start * RATE):round(end * RATE)].copy()
    n = round(duration * RATE)
    segment = np.interp(np.linspace(0, len(segment)-1, n), np.arange(len(segment)), segment)
    if loop:
        # Overlap the tail into the head with equal-amplitude fades. The loop
        # begins inside this seam, rather than falling through a silence gap.
        seam = round(0.08 * RATE)
        weights = np.linspace(0, 1, seam)
        joined = segment[-seam:] * (1 - weights) + segment[:seam] * weights
        segment = np.concatenate((joined, segment[seam:-seam]))
    else:
        attack = min(round(0.008 * RATE), len(segment)//2)
        release = min(round(0.08 * RATE), len(segment)//2)
        segment[:attack] *= np.linspace(0, 1, attack)
        segment[-release:] *= np.linspace(1, 0, release)
    if not np.isfinite(segment).all() or not np.any(segment):
        raise ValueError('Source cut must contain finite nonzero audio')
    gain = min(10 ** ((level - short_term_db(segment)) / 20),
               10 ** (-3 / 20) / np.max(np.abs(segment)))
    return segment * gain


def stage(sources, out):
    if out.exists():
        raise FileExistsError(out)
    masters = {name: decode(sources / (name + '.mp3')) for name in ('completion', 'repel', 'retreat')}
    out.mkdir(parents=True)
    record = {'status': 'candidate, listening review pending', 'sample_rate': RATE,
              'source': 'ElevenLabs eleven_text_to_sound_v2, October 9 scoped pilot',
              'ffmpeg': subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0],
              'masters': {name: hashlib.sha256((sources/(name+'.mp3')).read_bytes()).hexdigest() for name in masters},
              'clips': {}}
    for name, (source, start, end, duration, level) in CUTS.items():
        samples = cut(masters[source], start, end, duration, level, loop=name == 'process_work')
        wav = out/(name+'.wav')
        with wave.open(str(wav), 'wb') as stream:
            stream.setnchannels(1); stream.setsampwidth(2); stream.setframerate(RATE)
            stream.writeframes(np.rint(samples*32767).astype('<i2').tobytes())
        ogg = out/(name+'.ogg')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-n', '-i', str(wav),
                        '-map_metadata', '-1', '-c:a', 'libvorbis', '-q:a', '4',
                        '-fflags', '+bitexact', '-flags:a', '+bitexact', str(ogg)], check=True, timeout=20)
        peak, true_peak = encoded_levels(ogg)
        record['clips'][name] = {'source': source, 'cut_seconds': [start, end],
                                 'duration_seconds': len(samples)/RATE, 'short_term_dbfs': short_term_db(samples),
                                 'decoded_peak_dbfs': peak, 'reconstructed_peak_dbtp': true_peak,
                                 'ogg_sha256': hashlib.sha256(ogg.read_bytes()).hexdigest()}
    (out/'physical-pack.json').write_text(json.dumps({'version': 1, 'root': '.',
        'action_sounds': {name: name+'.ogg' for name in CUTS}}, indent=2)+'\n')
    (out/'recipe.json').write_text(json.dumps(record, indent=2)+'\n')
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True, help='retained completion/repel/retreat MP3 masters')
    parser.add_argument('--out', type=Path, required=True, help='new candidate directory')
    args = parser.parse_args()
    stage(args.sources, args.out)
