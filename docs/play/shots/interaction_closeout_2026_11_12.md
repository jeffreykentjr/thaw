# First-person interaction closeout, 12 November 2026

Gathering reaches the visible ore, crystal or biological surface; station work
uses the lit control port. Camera, hand and effects share the presented eye.
The complete rigid grip clears actual side panels and receipts and stays
inside the viewport during held contact. Raise, release and stow pass smoothly
through the bottom edge. Receipts use their current measured height and move
text, glass and clipping together. HUD-only captures finish while unfinished
fonts, images and required world rendering still block.

Live view entry shows explicit preparation until geometry, materials and
pipelines are ready, including initial load and reconnect. The camera keeps
rendering behind the cover; ordinary work does not restart preparation. The
input driver also waits for the cover to clear before using controls.

[Matched before and after](interaction_closeout_2026_11_12.jpg) shows six full
frames per build, reduced to 900 pixels wide without repainting. The
[filed plan](../../archive/2026-10-viewer-production/interaction_closeout_2026_11_11.md) records scope and exits.

## Validation and limits

The tested code is `b5f0168e06c3383f36d4dc3fe58f7dd5aa5851f9`; the native viewer
SHA-256 is `6f0b24fe3e26877a0d64614f17f6674b7af41cb1e56aa81a25612135be089959`.
The final documentation commit changes none of its build inputs. Native and
WASM lint, 960 viewer tests with 12 existing ignores, Python surface/motion/
equipment checks, 1,092 driver tests and 29 package-installer checks pass.
Independent source probes include actual UI layout, clipping, picking and
readiness in every camera mode, with rejecting old-behavior controls.

Development review covers 4,500 ordered frames and four public stills through
complete comparison with reviewed frames and direct inspection of every
changed frame. All 66 reachable work impacts meet the unchanged 0.1 suit-meter
limit. Five original motion cases and 2,367 comparable scientist positions
retain coverage with zero position displacement. The only migration removes
two stale queued first-person gestures; their world events and whole-body
schedule remain.

The combined production build passes all four official art cameras at 12/12,
with separate visual approval including the vent, 48 first-person boundary
samples, repeatability, motion, 208 ground samples and HUD toggle. All 33
requested gallery views complete at both waits: 66 images and 33 passing
comparisons, with actor, overflow and glass checks. Both browser builds load
with zero failed requests, exceptions or panics. Native and browser assets
match. The tested code passes hosted CI.

Canonical First supply wins, repeats and replays from its original state.
The final build then wins through actual keyboard, pointer and wheel input
on native, WebGPU and WebGL2: three attempts, three wins, no retries. Each
recorded action schedule replays exactly to the authoritative win at tick
2400. Checks cover both cameras, a newly observed gather interrupted without
cargo, reconnect and fresh gathering, processing, delivery, all three goals,
restricted observations and the single-scientist grant with scripted crew.
Full loading-to-debrief video and finite nonzero audio are retained.

Independent chronology review covers all three movies in 1,220 timed samples
plus 183 source-rate transition frames. An ordinary native probe without
diagnostics separately covers all 358 frames of initial scene, helmet entry,
return and reconnect. Review uses ordered frames and retained playable copies,
not real-time human watching or novice play. General samples are 250 ms apart;
selected transitions use 12 fps, so shorter events can be missed. Audio checks
do not certify continuous output or listening quality. Event wall timestamps are not
separately recorded; source guards, displayed-tick records and visible frames
support the input-readiness checks. Earlier control wins and rejected native
loading videos remain retained. Paused preparation fixtures are not mission
win attempts.

The bloom result is **inconclusive**. Twenty fresh 900-frame processes per
mode on starting code `27b540df5`, native binary
`b7aced60a6b40e93fd6a0c74c389cfa4f3e42f14cafd9a1807ba5a534abde5e6`,
did not reproduce the broad historical fault. The largest within-mode change
was one RGB pixel by eight channel levels with bloom on, one level off.
Production bloom and capture limits are unchanged; this is not a bloom fix.

## Reproduce and retained evidence

Use a separate checkout and its own build folders, the repository Python
environment, the documented pkg-config headers and a private headless display.
The [handoff setup](../../reboot/VIEWER_HANDOFF_2026_11_10.md#how-to-reproduce-and-check)
explains those dependencies. Serialize GPU captures. Retained production
`scripts/` record the exact build, capture and actual-input commands, including
their original checkout paths; recreate those paths or adjust them to the
replacement checkout. Set `THAW_SIM_BINARY` to the matching retained simulator.
The action records embed the config and seed for exact replay.

Exact binaries, both browser distributions, inputs, source bundle, full clips,
mission video/audio, commands, failed candidates, replays and reviews remain
at `~/Documents/scratch/thaw-interaction-closeout-evidence`.
Final production evidence is under
`production/b5f0168e06c3383f36d4dc3fe58f7dd5aa5851f9`.
