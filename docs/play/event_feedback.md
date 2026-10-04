# Observed gameplay event feedback

Human seats retain a short event history between display refreshes. This keeps
one-tick events such as an earthquake from disappearing before the viewer
receives its next update. It does not change simulator behavior or the model
controller observation format.

## What reaches the viewer

The controller reads only its granted scientists' filtered observations. Each
record keeps the event kind, original tick, affected observed zones, an effect
name when present, and the small set of creature IDs and contributors used by
existing response effects. Arbitrary simulator event data is not forwarded.
Disaster zone lists are intersected with currently visible granted zones.

The live session remembers the latest 64 records for each controller and sends
them as the optional `observed_events` seat field. Old captures without that
field still load. The viewer inserts a newly observed event once, preserving
its original tick; later refreshes do not restart sound or visual effects.
Reconnect can recover retained events, but an effect that has already ended
does not play as if it just happened. This history is not a permanent event log.

## Earthquake and flood

A `structure_damage` disaster produces a brief ochre flash and a quarter-second
camera jolt when an affected zone is currently in view. Floods use the existing
cold flash and jolt. Both are functions of replay time: pausing holds the phase,
and seeking to the same tick restores it. A remembered or never-seen zone does
not trigger a disaster response. Presentation does not move simulator agents.

Authors configure earthquakes through the existing
[quake and repair episode](../../episodes/quake_repair_dev.toml) and
[structure-damage guide](../reboot/quake_structure_damage.md). No visual flag
is required in episode data. A camera shake alone does not show which component
is damaged; dust, readable broken structure surfaces, and repair contact remain
open in the [gameplay visual inventory](visual_gameplay.md).

## Verification and limits

The real simulator test retains an observed tick-six quake at a tick-ten refresh
and refuses the same quake for a scientist whose perception cannot see its zone.
A separate bridge test checks both cases through the actual player WebSocket
route. Viewer checks cover event timing, repeated refreshes, same-tick
replacement, future-event refusal, and quake visibility.

Run backend checks with a simulator and bridge built from this protocol version:

```sh
cargo build --workspace
THAW_SIM_BINARY=target/debug/thaw-sim THAW_BRIDGE_BINARY=target/debug/thaw-bridge .venv/bin/python -m pytest -q openreward/test_live_session.py
THAW_SIM_BINARY=target/debug/thaw-sim THAW_BRIDGE_BINARY=target/debug/thaw-bridge .venv/bin/python -m pytest -q tools/seat/test_continuous.py
```

The strict native and WASM viewer checks passed 438 tests with two ignored.
An actual native Start click, creator-material gathering and processing, relay
construction, reconnect, quake and repair won the unmodified mission in six
checks. A separately admitted legal win repeats and replays exactly. The
actual player record retains quake tick 1600 and affected zone 107, first
delivered at view tick 1601.

This provisional native integration used the repaired isolated input harness
from the concurrent input/audio change with this branch's host, matching
simulator/bridge and viewer. The record is
`target/ui-selfplay/native-reconnect_expedition-e95da031/session/seat.jsonl`.
The control does not inject state or commands into the host directly.
Rendered three-second follow and helmet clips start at tick 1590, use
quarter-speed playback at 30 frames per second and retain all 90 frames each.
The comparison uses the same build with shake off and on. It is not an old
viewer comparison. Files are in `.cache/playable-worlds/observed-quake-review/`.

Transport and input tests establish filtered delivery and mission outcome, not
readable first-person harvest, creature impact, retreat, or human comfort.
Independent fresh review accepts the scoped quake cue in both cameras after
inspecting all 360 decoded frames, full-size impact frames and selected whole
900-pixel frames. The cue begins at frame 22, replay tick 1601, when the seat
first observes the event. The helmet jolt is visible at impact; follow movement
is subtle at 900 pixels and its flash carries the cue. HUD panels stay anchored.
The [impact comparison](shots/quake-feedback.jpg) pairs the same frame with
the effect off and on. Both camera and rig positions match the quiet clips from frame 50 to the end,
with no lasting drift. This is not acceptance of damaged structure appearance.
Packaged actual Start, creator-material gathering and processing, construction,
reconnect, observed quake damage and repair also won on native in six checks,
and on WebGPU and WebGL2 in eleven each. Browser canvases were 900 by 507.
The records are `target/ui-selfplay/native-reconnect_expedition-4db4bee6`,
`target/ui-selfplay/webgpu-reconnect_expedition-87364054`, and
`target/ui-selfplay/webgl2-reconnect_expedition-439c6b71`. Both final browser
output observers report finite nonzero audio, zero late buffers and maximum
buffer overlap one, including fresh sound after reconnect.

Independent review inspected all 24 packaged screenshots, with all six native
originals also resized whole to 900 pixels. Ready, reconnect, damage status,
companion cards, sound controls and debrief are readable. These stills do not
certify browser quake onset or decay. Both narrow browser action menus overlap
the selected scientist card, and several goals and choices expose structure
identifiers, zone numbers and comparison notation. These existing player
presentation defects are being repaired separately. The native construction
snapshot precedes its completed status; subsequent reconnect shows built and
100% health, damage shows 65%, and debrief shows restored 100%.
Live creature framing, damaged surfaces and first-person actions remain open.

After integrating the authored equipment, the strict native and WASM checks
again passed 438 tests with two ignored, and actual native emergency input
won five checks in `target/ui-selfplay/native-field_emergency-6e05bc1b`.
The preceding attempt, `native-field_emergency-834fac34`, stopped before input
because its admission named the older simulator build. Regenerating the free
emergency win, repeat and exact replay with the matching simulator under
`target/observed-event-missions` corrected the mismatch; no gate was bypassed.
