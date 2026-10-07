# Stage original contact sounds

`stage_contact_audio.py` produces three original procedural listening candidates:
a bright crystal strike, a lower ore strike and a softer biological contact.
They are developer assets awaiting independent source and listening review.
The game continues to use its existing sound bank. No paid service, source
download or new voice cast is used.

From the repository root, use a new output directory:

```sh
.venv/bin/python tools/viewer/stage_contact_audio.py \
    --out target/art/contact-listening-42 --seed 42
```

The directory must not exist, even if empty. Existing files and symlinks are
refused before encoding. The tool writes mono 44.1 kHz, 16-bit PCM WAVs,
Vorbis OGGs and a small `recipe.json` with the seed, encoder version, levels
and checksums. Waveforms are shorter than half a second, peak during their
first 100 ms and decay by at least 20 dB. Normalization uses the current
world-cue short-term target and source peak ceiling. Sample peaks do not
establish a good mix or decoded true-peak acceptance.

Each encode has a 20-second deadline. If encoding fails, the tool retains the
created prefix and writes a failed recipe record. Inspect it and use a new
directory for another attempt. It never retries over old output. A successful
record says `staged`, which does not register or approve a runtime sound.
If the record cannot be written, the original encoder failure remains primary
and the CLI reports the record failure separately. Successful encoding still
fails when its record cannot be written.

The recipes use NumPy already in the development requirements. FFmpeg with
libvorbis is required to stage OGGs. The fast test file exercises waveform,
failure and preservation behavior without FFmpeg; its real encode/decode
control runs only when FFmpeg is installed:

```sh
.venv/bin/python -m pytest -q tools/viewer/test_contact_audio.py
```

The recipes and generated candidates are original Thaw work under the
repository license. They do not reuse the ElevenLabs radio cast or relabel
the bundled CC0 sounds. The full existing `build_audio_samples.py` behavior
and library rebuild command are unchanged.

Before runtime integration, bind a material to the successful observed action,
not the scientist's later current target. Crystal, ore and biological contact
need distinct cues; missing, custom and ambiguous materials retain a generic
fallback. Audio and poses must consume the same observed contact schedule,
including delayed receipts and prefix, pause, seek, rewind and reset behavior.
No new runtime fields or material inference are implemented by this tool.

Runtime acceptance also needs deterministic device-free mixdown, mute/reverb
and alert priority, delivered-radio privacy, actual browser output and fresh
listening review. Candidate differences and finite nonzero samples do not
replace those checks.
