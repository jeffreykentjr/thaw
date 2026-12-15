# Stage original contact sounds

`stage_contact_audio.py` produces three original procedural listening candidates:
a bright crystal strike, a lower ore strike and a softer biological contact.
They await independent source, runtime and listening review. The default game
continues to use its existing sound bank. A creator can explicitly select the
generated contact pack to hear candidates in the runtime. This does not approve
or replace bundled audio. No paid service, source download or new voice cast is
used.

From the repository root, use a new output directory:

```sh
.venv/bin/python tools/viewer/stage_contact_audio.py \
    --out target/art/contact-listening-42 --seed 42
```

The directory must not exist, even if empty. Existing files and symlinks are
refused before encoding. The tool writes mono 44.1 kHz, 16-bit PCM WAVs,
Vorbis OGGs, an opt-in `contact-pack.json` and a small `recipe.json` with the seed,
encoder version, levels and checksums. Waveforms are shorter than half a second,
peak during their first 100 ms and decay by at least 20 dB. Normalization uses
the current world-cue short-term target, with a -2 dBFS source ceiling to leave
codec headroom. Every actual OGG is decoded at its native rate and reconstructed
at four times the rate; either exceeding the unchanged -1 dB ceiling fails
staging and retains the prefix. The record reports both measured peaks. These
technical checks do not establish a good mix or listening approval.

Each encode or decode has a 20-second deadline. A failure retains the created
prefix and writes a failed recipe record. Inspect it and use a new directory for
another attempt. The tool never retries over old output. A successful record
says `staged`, which does not approve a runtime sound. If the record cannot be
written, the original encoder or decode failure remains primary and the CLI
reports the record failure separately. Successful encoding still fails when its
record cannot be written.

The recipes use NumPy already in the development requirements. FFmpeg with
libvorbis is required to stage OGGs. The fast test file exercises waveform,
failure and preservation behavior without FFmpeg; its real encode/decode
control runs only when FFmpeg is installed:

```sh
.venv/bin/python -m pytest -q tools/viewer/test_contact_audio.py
```

The recipes and generated candidates are original Thaw work under the
repository license. They do not reuse the ElevenLabs radio cast or relabel
the bundled recordings. The default game has three takes for each material
made with `build_field_sounds.py` from CC0 props and public domain recordings.

## Hear candidates with an explicit pack

Version-one presentation packs accept optional `contact_sounds`. Each supplied
key is `crystal`, `ore` or `biological`; each value is a relative `.ogg` path under
the pack's root. Contact paths and their root must be literal paths without
percent escapes, URL query/fragment markers or control characters. Native
loading refuses symlinks, directories, pipes and files larger than 1 MiB;
unsupported native platforms retain Gather. Omit a key to keep the bundled material sound for that class.
Native loads the supplied bytes, and both browser renderers fetch the same files
through their pack asset source. Runtime decoding rejects an overlarge, empty,
nonfinite, over-peak, long, late-peaking or sustained clip and uses Gather.
Both native and browser admission check decoded peaks and four-times
reconstructed peaks against the unchanged -1 dB ceiling. Reconstruction uses
32-tap Kaiser-windowed sinc interpolation, beta 9, with mirrored edges, matching
the explicit [FFmpeg resampler settings](https://github.com/FFmpeg/FFmpeg/blob/n8.0/libswresample/resample.c)
in the authoring command. The check runs on the actual decoded bytes, so a
creator clip cannot bypass headroom validation by skipping the authoring tool.
Capture staging binds the actual optional clips alongside the pack's other files.

For current input and audible video, run the generated pack from the repository
root with the existing self-play runner. First admit the mission with the same
simulator; the launcher checks that legal win, repeat and exact replay record:

```sh
.venv/bin/python tools/worlds/verify.py --mission first_supply \
    --out target/art/contact-mission-admission
.venv/bin/python tools/viewer/selfplay.py --renderer native \
    --viewer-binary /path/to/matching/thaw-viewer \
    --bridge-binary /path/to/matching/thaw-bridge \
    --presentation-pack target/art/contact-listening-42/contact-pack.json \
    --mission first_supply --pace 60 --enable-sound --record-video \
    --verification target/art/contact-mission-admission \
    --out target/art/contact-native-input
```

Set `THAW_SIM_BINARY` to the matching simulator before this command. Repeat with
`--renderer webgpu` and `--renderer webgl2`, supplying `--web-dist` from matching
builds. The candidate path changes sounds only; it does not improve work contact,
camera framing or normal-speed choreography by itself.

Material identity comes from the already frozen successful observed action and
its conservative inventory evidence. The runtime selects distinct material
cues on the same supported BeatTable contact schedule as the body and effects.
Missing, custom and ambiguous material evidence retains generic Gather,
regardless of a pack's visual biome mapping. Later targets and later discoveries
cannot change earlier sound. Delayed receipts, prefix, pause, seek, rewind,
replacement, reset and hidden/depleted contact behavior retain the shared schedule.

Device-free world/ambience diagnostics can consume the actual pack and a filtered
seat capture through the production mixer, without opening an audio device:

```sh
THAW_AUDIO_MIXDOWN=/tmp/contact-one.wav \
THAW_AUDIO_MIXDOWN_PACK="$PWD/target/art/contact-listening-42/contact-pack.json" \
THAW_AUDIO_MIXDOWN_SEAT=/path/to/filtered-seat.jsonl \
THAW_AUDIO_MIXDOWN_TPS=60 THAW_AUDIO_MIXDOWN_SECONDS=20 \
    cargo test --manifest-path thaw-viewer/Cargo.toml audio::tests::mixdown \
        -- --exact --ignored --nocapture
```

This isolated test asserts that every selected sample was actually decoded and
differs from the bundled fallback. Render twice into distinct new files and
compare bytes; use `_MUTE=world` for the existing world-bus stem diagnostic.
The filtered capture must contain observed successful work, such as a completed
First supply self-play. Spectator recordings retain generic Gather because they
do not publish the executed-result node. Opening a capture without a motion clip
starts at its newest view, so that still view is not a listening example.
Radio delivery/privacy has separate production tests and actual input evidence.
Runtime acceptance also needs mute/reverb and alert priority, delivered-radio
privacy, actual browser output and fresh listening review. Candidate differences
and finite nonzero samples do not replace those checks.
