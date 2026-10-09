# Physical machinery and leviathan sound candidate

This optional presentation pack replaces the processing computer beep with
physical machinery and gives repelling a device charge, pulse and separate
creature response. It is a playable listening candidate, pending independent
listening and native/browser integration review. The ordinary bundled bank,
existing radio cast and old packs retain their sounds.

Owner authorization on October 9, 2026 named weak sound effects, arcade-like
processing beeps and insufficient leviathan drama, explicitly identified
ElevenLabs as capable of better effects, and instructed continued work. This
scoped sound pilot supersedes the previous sound-generation prohibition.
It authorizes no voices, purchases, top-ups or unrelated paid campaigns.

## What starts each sound

| Pack key | Observed trigger |
| --- | --- |
| `process_start` | Own pending processing is first observed |
| `process_work` | Own observed processing remains pending; a quiet machinery loop stops with a 40 ms fade on completion, cancellation, pause, seek or reset |
| `process_complete` | A new successful process receipt; no completion on interruption |
| `repel_charge` | A pending repel action is first observed |
| `repel` | A new successful repel receipt, located at the scientist |
| `leviathan_retreat` | A typed, placed `leviathan_repelled` observed event, located at its visible creature or published zone |

A pulse does not prove retreat. The creature response uses the reserved alert
voices and briefly ducks ambience. Its 200 ms response delay separates it from
the device's attack. Only published observation data can place it in a seat.
Repeated, future, unplaced and legacy untyped text events cannot establish a
seat response. Prefix replacement and rewind retain the existing replay reset
path. A nearest observed processor supplies one continuous machinery layer;
it does not occupy the eight routine or two reserved alert voices.

Native and browser consumers fetch the same optional OGG bytes. The existing
confined reader refuses symlinks, pipes and files exceeding 1 MiB. Decoding
rejects nonfinite, silent, overlong and over-level action members. New phases
fall back to silence; process completion and the pulse retain their bundled
fallback. Invalid pack fields or paths fail before playback. World mute also
mutes the machinery and its reverb.

## Play and render

From the repository root, pass the pack to an ordinary native viewer:

```sh
THAW_AUDIO=1 thaw-viewer/target/release/thaw-viewer \
  --frames thaw-viewer/tests/art_fixtures/art_repel.thawrec \
  --presentation-pack tools/viewer/physical_audio/candidate/physical-pack.json \
  --camera ego
```

Spectator fixtures retain their historical completion cues; filtered seat
captures exercise observed pending processing and repel charge. Device-free
rendering through the actual mixer accepts the same pack:

```sh
cd thaw-viewer
THAW_AUDIO_MIXDOWN=/tmp/physical.wav \
THAW_AUDIO_MIXDOWN_PACK=../tools/viewer/physical_audio/candidate/physical-pack.json \
THAW_AUDIO_MIXDOWN_SEAT=/absolute/path/to/seat.jsonl \
THAW_AUDIO_MIXDOWN_START=300 THAW_AUDIO_MIXDOWN_SECONDS=8 \
THAW_AUDIO_MIXDOWN_TPS=60 THAW_AUDIO_MIXDOWN_EGO=0 \
  cargo test mixdown -- --ignored --nocapture
```

The capture tools' existing `--presentation-pack` option stages these members
for native, WebGPU and WebGL2. Compare the same seat, camera, start, speed and
length with the pack omitted. A successful decode or nonzero mixer output does
not establish listening acceptance or browser continuity.

## Source and bounded generation

Three retained six-second MP3 masters are in `sources/`. Decoded WAV masters,
original responses, commands, logs, failed attempts and quota probes remain in
`~/Documents/scratch/thaw-restart-evidence/physical-sound-production`.
The exact prompts and parameters are in `generation.jsonl`. `stage.py` makes
only local editorial cuts, downmixes, fades and an overlap seam for machinery.
Its cuts and decoded headroom are in `candidate/recipe.json`.

```sh
.venv/bin/python tools/viewer/physical_audio/stage.py \
  --sources tools/viewer/physical_audio/sources --out /tmp/physical-candidate-new
```

The four-attempt cap included the first failed machinery request, HTTP 400.
Its response body was not retained, a limitation. No retry occurred. The
provider's live OpenAPI schema admitted the original payload. The next,
distinct combined machinery/completion prompt used the established local
192 kbps format and returned successfully; this does not identify which
change resolved the rejection. The distinct device and creature prompts then
returned successfully. Each call requested `eleven_text_to_sound_v2`, six
seconds, prompt influence 0.65 and `loop=false`.

Preflight conservative ceiling: 960 included credits, based on the official
[40 credits per explicit second](https://elevenlabs.io/docs/overview/capabilities/sound-effects).
Nominal [API list price](https://elevenlabs.io/pricing/api) was 0.048 USD for the
24-second attempt ceiling, below the 5 USD cash limit. Actual returns totaled
18 seconds and response headers reported 60 credits each. Final read-only
subscription usage rose from 29,862 to 30,042, exactly 180 credits. The active
grant account retained 32,979,958 credits and both extension flags remained
false. No incremental cash charge is inferred from grant credits.

These generated effects use the existing ElevenLabs grant account under the
[ElevenLabs terms](https://elevenlabs.io/terms-of-use-eu). They are not CC0.
Prompt writing and editorial processing are Thaw work. Runtime needs no
account, network API or credentials. The original four-call authorization is
recorded before generation in the local batch README. Existing sealed sound,
radio and inspection evidence was not modified.
