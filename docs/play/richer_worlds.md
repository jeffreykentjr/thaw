# Richer playable worlds

Implementation began on 2026-10-03. This work connects the headless simulation
to local commander and single-scientist play, with a reusable art workflow.
The existing engine, research clocks, recordings, and determinism references
remain compatibility requirements.

## Delivery order

1. Expose construction, repair, maintenance, and quarantine through the human
   action surface. Render only structures and world effects that the controller
   knows. Add live first-person mouse look while keeping capture cameras
   deterministic.
2. Add a local continuous controller session with explicit scientist grants,
   one monotonic scheduler, cancellable standing orders, reconnect state, and
   an exact action landing schedule for replay.
3. Remove reference-map assumptions. Generate connected maps with configurable
   zone counts, noncontiguous IDs, resource placement, and goals. Reuse local
   landform stamps, seeded relief, and route clearance. Test worlds beyond the
   old 32-zone rendering limit.
4. Load presentation packs for resources, fauna, structures, and materials;
   show a readable fallback for unsupported appearances. Reuse accepted asset
   families, rigs, and attachment conventions.
5. Establish local procedural material baking with base color, tangent normal,
   and packed occlusion/roughness/metal maps. Accept a crystal, fungus, suit,
   and tool together under neutral and game lighting before migrating families.
   Fix UVs and geometry where textures cannot solve the problem. Measure native
   and browser texture memory, load time, and frame cost.
6. Ship five curated missions: introduction, changing habitat, reconnecting an
   expedition, field emergency, and conflicting reports (with a null variant).
   Admission requires an initial-state winning run using human-available actions,
   a repeat, and replay. The launcher rejects stale or absent verification.
7. Deliver a 16-phrase radio bank using the accepted trailer cast, at most two
   takes and 5,000 ElevenLabs characters. Playback follows actual delivered
   messages, including changed payloads, delay, loss, range, and bandwidth.
   Captions distinguish receipt, acknowledgment, and completed work.
8. Publish player and creator walkthroughs covering controls, orders, resource
   chains, state changes, radio, goals, debrief, levels, species, appearances,
   materials, rigs, licensing, budgets, verification, and capture. Produce
   screenshots and a reel from actual play in several distinct worlds.

## Release gates

- Preserve restricted knowledge in pixels, audio, UI, and controller state.
- Preserve existing clock and record formats; test grants, cancellation,
  replacement, reconnects, and recorded action ticks.
- Check 5-, 12-, 24-, and more-than-32-zone maps without silent truncation.
- Rebuild the new material pipeline offline without paid image generation.
- Judge representative assets at both camera distances, including motion,
  seams, surface scale, weather, thaw, and depletion. Use an independent visual
  reviewer under the art bible.
- Run applicable native, browser, protocol, Python, and determinism checks.

The owner deferred human feedback to a later milestone on October 3. It does
not block this engineering delivery. Future human checks are a fresh creator
walkthrough, five novice introduction sessions with at least four completions,
and a separate emergency session. Scripted controllers do not count toward them.

This delivery is local native and desktop-browser play. Accounts, public rooms,
live microphones, and a hosted human server follow the separate play roadmap.
Arbitrary creator seeds are experiments until verified; the human collection
opens only admitted configurations and seeds.

## Implementation evidence

Engineering checks on October 3 passed the workspace Rust checks, viewer native
and WASM checks, protocol fixtures, smoke and end-to-end validation, and both
existing determinism references on their two-condition schedules. The changed
Python suites passed, including the actual bridge WebSocket path for start,
orders, delivered radio, scientist switching, and reconnect.

All five missions and the trust control completed initial-state legal-action
wins, identical repeats, and exact action replay at 2,400 ticks. Commands are
in [the player guide](continuous_play.md) and
[the creator walkthrough](../../tools/worlds/README.md). Generated admission
and capture records are generated under `target/`; they are scripted development
evidence. The recorded demonstrations below use legal commands and granted-seat
observations, including their actual radio and order history.

The [radio batch](../../tools/viewer/radio/README.md) produced 16 first takes,
using 427 of the authorized 5,000 characters with no failed or second calls.
The ledger and asset license record distinguish these generated phrases from
the viewer's CC0 and owned assets.

Independent review rejected the full material prototype group. A subsequent
review accepted the revised crystal with the existing fungus, suit, and tool;
follow measurements remain 11 of 12 art-bible checks. Only that crystal shipped.
Rejected assets stay in ignored staging. The offline pipeline is available,
but broad texture consistency and the remaining geometry defects are unfinished.
[The material record](material_review.md) covers source history, reproduction,
review, and measured native cost.

## Recorded demonstrations

![Seven worlds in overview, local isometric, and helmet views](shots/worlds.jpg)

[Watch the 24-second motion reel](shots/richer-worlds.mp4). It shows gathering,
feeding animals, expedition travel through successive terrain, emergency
response, research, and the forty-site overview. Its voice plays at an actual matching
delivered radio message. These are recorded scripted sessions, not human
playtests. [Capture instructions](shots/README.md) reproduce the gallery and reel.

Large local follow views keep nearby scientists readable independently of the
map's full extent. Overview depth includes terrain beyond the original small
map's clipping planes. Known crew roots persist as maps grow, and action poses
blend between clips. Existing gait and facial limitations remain; this is not
a completed animation overhaul.
Dense maps keep separated site labels instead of joining long lists across
the landscape; zoom reveals additional names.

The [human playtest handoff](playtest_handoff.md) is retained for the later
milestone. No scripted result is counted as human feedback.
