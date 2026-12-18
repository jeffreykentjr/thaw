# Positional sound

The viewer places its sound in the world. This page covers what a listener
hears from where, how to try it, how it was measured, and its limits. The
code is `thaw-viewer/src/audio.rs` and `thaw-viewer/src/audio/`.

## Field recordings

In the desktop game a newly visible herd calls once. The leviathan's
arrival and departure are distinct. A successful signal plays a pulse.
Only a confirmed retreat in the scientist's observations plays the
departure sound. Switching scientists can change which events you hear.

Listen for a glass fracture and a ringing sheet of ice when collecting
crystal. Ore lands with a low metal knock and loose grit. Biological
samples pull apart with a wet rustle. These contacts, generic gathering,
processing, repelling, grazing and interface clicks each have three takes.
The mixer advances each sequence only when a sound plays. Seeking starts
the sequences over. An explicit pack keeps its own recording for every take.

The [Yellowstone sound library](https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm)
supplies the animal calls, geysers and lake ice. The leviathan combines
a low grizzly growl with the upper register of an elk bugle. Its departure
uses two surges of steam recorded at Beehive Geyser. The grazer breathes
and chews at close range. See [credits](../../thaw-viewer/assets/LICENSES.md)
for recordists and prop sources.

Run `.venv/bin/python tools/viewer/build_field_sounds.py CACHE` for the
foreground sounds or `.venv/bin/python tools/viewer/build_audio_samples.py CACHE`
to include the loops. Install NumPy and SciPy in the project environment
and use ffmpeg with libvorbis. The first run downloads source clips into
CACHE. Keep that directory for offline rebuilds.
The [radio recordings](../../tools/viewer/radio/README.md) are separate.

## What a viewer hears

- **First person hears from the eye.** In `--camera ego` the listener stands
  where the first-person camera stands and turns with it, mouse look
  included. A sound to the scientist's right plays in the right ear however
  far off it is: pan follows the bearing, not the distance across the
  screen. Sounds behind the head are duller than the same sound in front.
  The isometric cameras still hear from the camera's focus as before.
- **Distance takes the highs.** World sounds pass a low-pass filter whose
  cutoff falls with distance: nothing is filtered within about half the
  listener's reach, a sound at half gain is cut near 8 kHz, and a far one
  down to 700 Hz. Alerts (a leviathan, power loss, a failing subsystem) are
  never cut below 2.5 kHz, so they stay legible. The ambience layers (wind,
  station hum, vents) are filtered the same way from their emitters.
- **The station sounds enclosed.** A reverb takes a send from every placed
  world sound. The send is low out on the open ice and grows to five times
  that within about 80 units of the outpost, fading over the next 140. The
  world and the radio each have their own reverb, whose return follows that
  bus's slider, so muting World or Radio mutes its reverb too. Interface
  sounds, team-message chimes and the win and loss stingers stay dry and
  centered.
- **The radio comes from the sender when the seat can see them.** A radio
  clip plays from the sender's position, with the same distance filter and
  reverb, when the seat's own view places the sender (a teammate in view in
  a zone, or a granted scientist) within earshot of the listener. Otherwise
  it plays head-locked in the headset, centered and dry, as before. Only the
  seat's own frame is read, so a teammate out of view is never placed; the
  `no_spectator_reads` test now also scans `audio.rs`, `audio/mix.rs` and
  `audio/radio.rs`.

Everything is a function of the replay, the camera pose and the mix
settings, so the offline mixdown is byte-identical between runs.

## How to hear it

Native, with sound on from the start:

```
cd thaw-viewer
THAW_AUDIO=1 cargo run --release -- --replay tests/art_fixtures/art_repel.thawrec --camera ego
```

In the browser, press the sound button. Offline, render a mixdown of a
fixture through the real mixer without a device:

```
cd thaw-viewer
THAW_AUDIO_MIXDOWN=/tmp/ego.wav THAW_AUDIO_MIXDOWN_EGO=0 \
    cargo test --release mixdown -- --ignored --nocapture
```

`_EGO=k` hears as scientist k's eye, `_FOLLOW=k` as the follow camera. Each
cue prints its time, gain, pan, cutoff and send.

## Measured

`art_repel.thawrec`, the default 20 s busiest window, 19 cues, energy in the
0.5 s after each cue, measured October 4, 2026:

| Cue (time) | Before, follow 0 | After, follow 0 | After, first person 0 |
|---|---|---|---|
| Leviathan near (0.2 s) | L -10.6 R -10.6 dB, 2952 Hz | L -10.6 R -10.6, 2921 Hz | L -10.9 R -11.5, 2003 Hz |
| Stalker near (4.0 s) | L -8.8 R -9.3, 353 Hz | L -8.8 R -9.9, 348 Hz | L -8.6 R -10.3, 343 Hz |
| Repel far right (4.9 s) | L -20.6 R -10.6, 1200 Hz | L -21.1 R -11.0, 415 Hz | L -11.8 R -14.9, 387 Hz |
| Repel far right (5.4 s) | L -26.9 R -18.4, 1615 Hz | L -26.3 R -19.7, 704 Hz | L -19.3 R -23.9, 681 Hz |

The Hz figure is the spectral centroid. Near cues keep their level and
brightness; far cues lose about half their centroid. In first person the
same far repel moves to the left, because scientist 0 faces away from the
screen's right. Whole-file and ambience-tail levels move by under 1 dB.
Unit tests in `audio/mix.rs` pin the filter, the bearing pan, the room
send and the radio routing; `audio/radio.rs` checks that a sender is placed
only where the seat frame puts it.

In the browser, the First supply self-play with `--enable-sound` (WebGPU,
900 by 650) won with all 12 checks on the final mixer (ten world voices,
two reverbs); its output tap saw finite, nonzero sound on both channels
with no late audio buffers, so the added voices, filters and reverbs do not
starve the Web Audio scheduler on that run. It is one machine and one
mission, not a load test.

## Limits

### Observed gather contacts

The material-contact source candidate depends on the combined terrain and
observed-work source described in [the integration handover](../archive/2026-10-viewer-production/terrain_pending_work.md).
It freezes an own gather's executed node and material from the filtered seat
observation, then confirms material specificity with a positive gain in that
raw resource. Missing, custom or conflicting descriptors and ambiguous cargo
changes retain a generic classification. Unknown occupied or malformed
inventory slots cannot establish specific material; empty slots, split stacks
and unchanged known unrelated cargo remain valid. A later target or later node
discovery cannot change an earlier receipt's classification or color lane.

The successful contact uses the hand's displayed beat boundary. A late finite
receipt begins its reach only once observed; held work completes at its existing
contact without another reach and reuses that reach's public work surface.
Camera aiming, the glove and extraction effects use work points frozen from
the observation's public layout and terrain, including authored pack contacts.
Later crystal or ore discovery cannot move an earlier contact. Missing or
unreachable physical targets produce no successful contact or compensating cue.
Each own observation also supplies current physical support from its public
fog and packed resource stock. Aiming, the glove and impact use that support.
Audio and extraction effects test support at the contact's historical boundary,
including boundaries between replay frames. A hidden finite impact or held
completion cannot sound, and later rediscovery or restocking cannot revive its
missed sound or result burst. Pending, canceled and interrupted work produce no
successful contact. Replay replacement and rewind discard contacts from the removed future; pause does not repeat them.

An explicit creator pack can select a bright crystal strike, a lower ore strike
and a softer biological contact through optional `contact_sounds`. The
[runnable authoring example](../../tools/viewer/CONTACT_AUDIO.md#hear-candidates-with-an-explicit-pack)
stages original clips and passes their actual bytes to native and browser
consumers. Each material cue retains the executed contact's frozen identity and
position. If the pack omits a material, the game uses its bundled sound for
that material. A rejected clip falls back to generic Gather, as does missing,
custom or ambiguous material evidence. The staged examples are separate from
the bundled clips.
Spectator recordings retain generic behavior because they do not publish an
executed-result node. Encoded headroom checks and deterministic mixer output do
not establish visible contact, browser continuity or listening acceptance.

The focused executable fixtures are `material_contact_` tests in
`thaw-viewer/src/seat/model.rs`. They cover actual projection, delayed target
switching, held completion, duplicate and replaced receipts, uncertain cargo,
later discovery, real particle and work-surface consumers, packed contacts,
partial inventory, prefix rebuild, visibility and stock loss before contact,
rediscovery across a playback interval, replacement and generation reset. The
existing mixer, mute/reverb, alert reservation, radio privacy and cast are retained.

- Panning is stereo with a distance and facing filter, not HRTF. There is
  no front and back cue beyond the duller sound behind, and no elevation.
- The room is one reverb setting with a varying send, keyed to the distance from
  the outpost. Terrain, cliffs and the station's individual buildings do not
  occlude or reflect anything.
- Ten placed world sounds can ring at once, each on a filtered voice; two
  of those voices take only alerts, so routine work (deposits, gathers,
  processing) cannot crowd an alert out. Sounds with no place, the team
  chimes and the win and loss stingers need no voice and always play. A
  routine cue that finds its eight voices ringing or fading is dropped,
  not cut in over one of them, and an alert still sounding is not stacked
  on itself (a low buffer repeats its alert every few frames). In a 40 s
  first-person mixdown of `art_fauna.thawrec`, every alert dropped was such
  a repeat.
- A sound already ringing blocks a second copy of itself, even from
  elsewhere on the map: an alert until it ends, a routine sound for its
  first 0.15 s. The second event is seen but not heard twice.
- At most four cues sound per update. Alerts are taken first, so a burst
  of work (or fast playback) drops routine cues, never an alert.
- In a seat, a teammate is placed at their zone's center (that is all the
  seat knows), so a positional radio voice comes from the zone, not the
  person.

## bevy_seedling and HRTF

`bevy_seedling` 0.8 (Firewheel, Bevy 0.19) has an HRTF node behind its
`hrtf` feature, with IRCAM datasets. Its browser backend (`web_audio`) needs
Wasm threads, which means SharedArrayBuffer and cross-origin isolation
headers on every page that hosts the viewer, and we found no documented
way to pull its output by hand the way the mixdown test pulls kira's.
Switching would lose the offline render the captures and the mixdown test
depend on, and would change how the viewer is served. We stay on kira; HRTF
is worth a second look if Firewheel gains a single-threaded web path and a
manual render entry point.

### Physical machinery and repel candidate

An explicit version-one pack can now supply optional `action_sounds` for
`process_start`, `process_work`, `process_complete`, `repel_charge`, `repel`
and `leviathan_retreat`. The
[runnable physical sound candidate](../../tools/viewer/physical_audio/README.md)
contains preserved ElevenLabs effects from the owner's bounded October 9 pilot,
local editorial cuts and reproduction commands. It keeps the default sound bank
and radio cast unchanged while independent listening and runtime review remain
open.

Observed pending processing starts the ramp and a quiet machinery loop;
completion, interruption and replay lifecycle stop the loop. Only a new success
receipt plays the output handoff. A pending repel starts the charge, its success
plays the pulse, and a typed placed observed event separately establishes the
creature response. A successful pulse alone does not claim retreat. The response
uses reserved alert voices; world mute also mutes machinery and its room return.
In a seat view, omitting the retreat clip keeps the bundled response.
Processing startup, machinery and charge need a pack. A selected phase clip
that fails validation stays silent. Invalid completion and pulse clips fall
back to the bundled sounds. The same optional bytes flow through
native and browser staging and deterministic offline mixdown.
