# Review milestone and Bevy 0.20 continuation

Approved by the owner on October 9, 2026. Implementation is in progress.
This is the next stage of [the presentation restart](production_course.md),
with [the working record](restart_progress.md) retaining failed attempts and
source handoffs. The owner chose a reviewable engineering milestone with
explicit art defects, then a compatibility port while inspecting the bundle.

## Finish a coherent Bevy 0.19 reference

Land accepted engineering through fresh independent review and green pull
requests. Keep unaccepted geometry opt-in and checkpoint its actual failures.
A milestone does not require every physical or material defect to be fixed.

| Work | Milestone gate | Owner |
|---|---|---|
| Terrain, discovery, public evidence and pending work poses | Compose the recovered source on current main. Verify privacy, installed-height continuity, lifecycle and controls. Narrow source approvals do not approve the entire composition. | Coordinator and integration worker |
| Renderer preparation and pacing | Freshly review preparation of current visible meshes and the full restored-visibility delay. Admit matching ordinary and crowd samples on native, WebGPU and WebGL2; retain failures and compare a matching baseline before claiming a gain. | Renderer worker and fresh reviewer |
| Capture receipts, cleanup and contact sound | Review typed receipt identity and real-child cleanup fixtures, then retry actual input. Check source continuity, device-free and muted behavior, reverb, radio and contextual listening. Keep transport failures separate from successful gameplay. | Sound and capture worker |
| Repair camera and relay appearance | Use matching release artifacts for both camera views on all three renderers. Check normal, damaged and inactive scenes, fog, rewind, reset and complete legal repair chronology. | Coordinator and camera worker |
| Station hardware, colonies and field kit | Inspect installed terrain, approach, transfer and readability. Optional authoring and source tests do not establish installed art acceptance. | World and equipment workers |
| Shared scanner and supporting feet | Execute the prepared mounted scanner and connected workface through the actual loader and animation pipeline. Compare complete native and independent geometry, support and framing. Checkpoint unresolved anatomy rather than extend an open-ended pose search before the bundle. | Equipment worker and fresh reviewer |
| Retained drafts and caches | Verify unique residual source before closing a covered draft. Preserve raw evidence and necessary executable artifacts, audit readers and locks, then remove only completed owned work. | Coordinator and fresh residual reviewer |

Every retained workstream gets an explicit milestone disposition: integrated
engineering, experimental asset with a reproducible defect, or a named next
task with its pushed source and evidence. No silent abandonment and no asset
acceptance inferred from an engineering test.

## Human inspection bundle

Create a self-contained HTML index and downloadable archive outside build
caches. Keep the review package at or below 20 GiB; link larger audit evidence
separately. Include:

- A 90-second audible native sizzle at 1280 by 720 and 30 frames per second.
- Three roughly one-minute review chapters: supply work, geothermal emergency
  and the living-basin expedition. Show work, damage, recovery and delivery.
- Full-resolution 1080p and 900-pixel comparison stills, the four official
  cameras, vent mirror, HUD and equipment. Keep defects and experimental
  assets visibly identified alongside the current reference.
- Listening examples and contextual mixes for contact, environment and radio.
  Distinguish live source sound from audio added during replay editing.
- Matching runnable native, WebGPU and WebGL2 reference artifacts, consumed
  inputs and recordings, and commands that reproduce the demonstrated views.

Run all eight unchanged canonical missions through actual input on all three
renderers, using both cameras, plus First supply with companions on each
renderer. Preserve complete loading-to-debrief videos and failed attempts.
Label actual-input footage and scripted replay accurately. Independently
decode complete delivered media and review the bundle before handing it to
the owner. Remove session bearer routes from the shareable package.

The bundle is for human inspection, not a claim that every asset passes.
The current motion, contact, surface, void, toggle, privacy, lifecycle and art
bands remain unchanged. The native reference preserves its within-version
deterministic captures.

## Port the viewer, then the simulator

Freeze the Bevy 0.19 reference and begin the compatibility port after producing
the inspection bundle. Target Bevy 0.20.0. The installed Rust 1.99 toolchain
meets its Rust 1.97.1 minimum. Use the official
[migration guide](https://bevy.org/learn/migration-guides/0-19-to-0-20/)
and [release source](https://github.com/bevyengine/bevy/blob/v0.20.0/Cargo.toml).

Port the viewer first. Migrate its three custom shaders to WESL, extraction,
materials, pipeline diagnostics, atmosphere cleanup, retained UI, pointer
events, clipping, fonts and explicit system ordering. Preserve the local cpal
patch. Keep optional development BRP available with a compatible dependency
and focused checks rather than silently removing it. Validate native and both
browser renderers, ordinary play, replay, capture and camera toggles.

The compatibility draft preserves the original failed camera-return check:
two RGB pixels and three channel bytes differed under zero tolerance. A
reproducing readback pair identified crossing fracture-piece and shelf
triangles among the potential contributors. The bounded repair translates
each rigid piece against the current actual clipped shelf triangles, preserving
its authored 0.17 world unit relief, shape and material. Its recorded-view Rust
negative and slope, edge, disjoint and fog controls pass. The resulting
executable passes the original native motion, repeatability, 208 void probes,
material and exact camera-return gates. This is CPU geometry and resolved-image
evidence, not measured device depth or a complete internal draw census.

Eight canonical mission outcomes pass on that historical compiled executable. The
conflicting-reports mission won, but its final public view was not reached by
the displayed scene, so the unchanged admission check failed. Terminal-follow
source now selects the actual last observed frame after an episode end while
preserving unfinished interpolation and paused analysis. Current-main carry
also includes the merged installed-geometry snapshot diagnostic refactor.
New native/browser producers include that reviewed repair. A native retry
actually reaches the final frame, but its correct receipt screenshot crosses
the episode end and the unchanged post-screenshot assertion fails as the drawer
closes. That attempt remains failed. The narrow input continuation starts the
same currently visible, accessible crystal trip before reconnect and field-view
acquisition, binds the single real keyboard receipt, and still waits for actual
idle arrival and the displayed frame before gathering. Expiry, receipt, paging,
body, zero-command and terminal checks remain unchanged. That continuation
reached Process but stopped before Deposit on UI log JSON parsing. Retained
completed producer records are valid; an actual-record partial-read control
reproduces the parser failure. The attempt remains failed. The reader now decodes
only complete newline-delimited records; malformed completed UI or evidence
still fails. Actual-record controls retain both the old-reader failure and the
new complete-record behavior without changing timeouts. Its next actual native
attempt showed the correct delivery receipt but crossed episode end during the
required screenshot/postcheck; it remains failed. The earlier-return attempt
passed the screenshot and immediate postcheck, then failed required paging
when episode end closed the drawer. The runner now queues the offered return
after completed gathering, requires actual idle arrival and the displayed
station frame, and queues the currently public Process before expiry and camera
inspection. Its receipt must match the selected scientist, offered station,
raw inventory slot and canonical command identity in every result update, as
must each outbound and return Move receipt. Identical updates remain valid;
changed owners, boolean or floating-point aliases and conflicting nested bodies
fail. Fresh review rejected the earlier first-row-only binding; whole-runner
red and repaired controls preserve that failure. Actual FuelRod cargo and
idle completion still precede Deposit. Every failed attempt remains preserved.
The mission clock, receipt, paging, expected body, zero-command and screenshot
predicates and timeouts stay unchanged. All 24 final-build
outcomes are required separately from the eight historical successes.
Final-build actual-input coverage and independent
review remain required. Earlier builds and failures retain their own identities.
The local source and runtime records are in
`thaw-restart-evidence/bevy020-glacier-clearance/README.md`.

Port the simulator separately. Replay every committed deterministic witness
unchanged; a mismatch is a repair task, not permission to re-record a reference.
Keep thaw-protocol free of Bevy and preserve wire, recording and presentation
pack compatibility. Cross-version pixels may differ, but explain differences
under the same acceptance bands with matched inputs and cameras.

After compatibility passes, measure retained UI and atmosphere switching.
Then trial mipmapped and compressed terrain or rock textures with preserved
source assets and portable fallbacks. Keep those measured visual changes
separate from the migration. Solari, DLSS and mesh shaders are later work.

## Work bounds and cleanup

Use at most four active agents: coordinator, two implementers and a rotating
fresh reviewer. At most two heavy builds use separate eight-core, 32 GiB
lanes; one GPU capture uses its four-core lane. Keep version and branch build
targets private. Every long command has a finite supervised service, actual
process and CPU identity observations, terminal results and verified closure.

Push each commit and open its pull request. Merge only after a fresh-context
review and green checks for the current source on current main. Preserve
required evidence, verify residual coverage and retire completed worktrees
without force. Audit live readers and Cargo locks before removing a completed
cache. A timeout observation does not prove process termination.

The October 11 owner follow-up sets sound revisions aside, superseding the
earlier effects pilot. Continue the [presentation work](owner_review_continuation.md)
on travel, foot placement, camera framing, richer assets, varied layouts and
complete mission review. Other new paid generation, voices, subscriptions,
public release and frozen-paper edits remain outside this stage.

The narrow geometry-cache repair and its current-main input continuation
completed all twelve bounded build stages, including 852 native tests, strict
lint, four WASM checks and both browser packages. The latest fresh independent
review passed 25 compiled controls and 17 package-binding tests, then consumed
all 149 files through HTTP. This actual producer and review are recorded under
`thaw-restart-evidence/bevy020-combined-port-build04` and
`thaw-restart-evidence/fresh-reconnect-input-entry-review01/artifact-followon/attempt02`.
The build and review are physically closed. The separately bounded original
reconnect pilot failed the unchanged damage/repair check: site readiness was
sampled at tick 1485, but Build landed at 1702, after the quake at 1600. All
367 saved starts, the cgroup and private runtime are closed. No compatibility
outcome was accepted. Original failures and clocks remain preserved under
`thaw-restart-evidence/bevy020-combined-browser-wave02`. The scoped reconnect
entry repair reuses ordered real move keys and delivers the original three
mouse events without artificial post-event sleeps. It preserves displayed
button checks, picker screenshots and original receipt/readiness waits. All
810 selfplay tests and fresh CPU/artifact review pass; its exact head also has
green hosted CI. The original-mission retry still failed: Build queued at 1571,
construction completed at 1693, and the quake at 1600 found no completed relay
to damage. All 326 sampled starts, its cgroup and private runtime are closed.
The original failure, clock and public timing record remain under
`thaw-restart-evidence/bevy020-combined-browser-wave03`.

The following candidate replaced only the reconnect browser's fixed
half-second action-picker wait with acknowledgment of a current complete menu.
It requires the same live scientist and session, current zone and geometry,
finite clickable menu rows and unique numeric keys. Independent review found
11 valid ownership and site-change failures; its rejected audit and physical
closure remain under `thaw-restart-evidence/fresh-reconnect-picker-ack-review01`.
The repaired candidate pins the original owner before menu entry, preserves
that same session and site through the required screenshot, and checks again
after the final display poll and pointer movement before pressing a choice.
All 868 selfplay tests, the fresh 72 independent and 88 selected controls, and
17 independent source-only reuse controls passed. Hosted CI also passed.
The unchanged original runtime still failed: Build queued at tick 1598, its
pending countdown predicted completion at 1719, and the first direct built
observation was at 1723. The quake at 1600 found no completed relay to damage.
There is one actual Build receipt; the later standing Build precondition
outcome is not a duplicate input receipt. Root consumed the failure and closed
all 376 saved starts, the cgroup and private runtime. The raw original failure
and concise comparison remain under
`thaw-restart-evidence/bevy020-combined-browser-wave04/diagnosis01`.

The input-readiness repair uses reconnect-only readiness in place of the repeated
quarter-second presentation pauses and generic half-second pre-Move pause.
It pins the live scientist, session, site and tick before waiting, preserves
that owner through Move and arrival, and refuses ownership loss or backward
ticks across the last UI poll and real key or mouse dispatch. The original
15-second readiness deadlines, complete displayed geometry, stable controls,
screenshot settling and all required screenshots remain. The duplicate-command
observation, original actions, 120-tick construction, quake schedule, assets
and video/audio-signal checks are unchanged; native and other missions retain
their prior pacing. Seven source-order-associated CDP quiet gaps measured
2.055 seconds, roughly 123 nominal ticks. Those gaps include observation and
scheduling overhead; removing pauses does not guarantee equivalent recovered
ticks or sufficient quake margin. No timing benefit or compatibility outcome
is claimed from CPU checks.

The initial readiness candidate passed 136 focused and 911 full selfplay
controls, with all 433 saved starts and its private runtime closed. Its earlier
test-selector failure remains under `thaw-restart-evidence/reconnect-input-readiness-tests01`.
Fresh imported probes then exposed 16 display changes between events; 48 other
probes and 106 registered controls passed. Root consumed the rejection and
closed all three saved starts, the cgroup and four private directories. That
failure remains under `thaw-restart-evidence/fresh-reconnect-readiness-review01`.
The repaired candidate refreshes the current display before every reconnect
Move key event and before mouse Pressed and Released. Pressed still requires the
same enabled button and bounds after pointer movement; Released permits the
normal menu transition while checking owner, site, tick and complete geometry.
It removes redundant reconnect-only per-key polling. The 64 retained probes
pass unchanged, all 215 focused registered cases pass, and
`.venv/bin/python -B -m pytest -q -p no:cacheprovider tools/viewer/test_selfplay.py`
passes all 990 cases in 44.56 seconds. Root consumed the actual results and
closed all 463 saved starts, the cgroup and private runtime. Commands, limits
and raw results remain under `thaw-restart-evidence/reconnect-input-readiness-tests03`.
Fresh independent review of that committed repair passed all 64 unchanged
retained probes, 39 new independent controls and 220 selected cases. Root
consumed the approval and physically closed all four saved starts, the cgroup
and four private directories. Its exact head also passed hosted CI. The review
remains scoped engineering evidence under
`thaw-restart-evidence/fresh-repaired-reconnect-readiness-review01`.

The unchanged original retry still failed the quake-damage condition. It queued
one actual Build at 1507; the last pending observation was 1627 with one tick
remaining and the first direct built observation was 1633. The standing Build
precondition outcome at 1629 is not another input command. Construction was
incomplete at the quake at 1600. Root consumed entry and supervisor exit 1 with
no observer errors and closed all 321 saved starts, the cgroup and private
runtime. The failed 85.2-second recording and original raw chronology remain
under `thaw-restart-evidence/bevy020-combined-browser-wave05/diagnosis01`.
Site geometry was first ready at 1334, Actions entry at 1395, Build choice at
1470 and command receipt at 1507. The five required picker screenshot spans
totaled 3.333 seconds. Build was queued 91 ticks earlier than the prior failed
run; this two-run comparison does not establish a causal gain or enough margin.

The remaining Actions lookup enforced half a second of elapsed stability on
each of five pre-Build entries. The next reconnect-only repair instead requires
the same enabled Actions control and bounds across two strictly advancing
displayed ticks. Changed or missing controls reset that evidence; owner, site,
backward tick, geometry and context checks still run on every poll. The original
15-second deadline and current-button checks before each real event remain.
Generic, native and other mission button pacing is unchanged. Screenshots and
their presentation settle, duplicate receipt observation, canonical actions,
120-tick construction, quake schedule, assets and full video/audio-signal
oracles remain unchanged. The 64 and 39 retained probe sets pass unchanged,
252 focused cases pass, and the full selfplay file passes all 1023 cases in
45.68 seconds. Root consumed the actual results and closed all 508 saved starts,
the cgroup and private runtime. Commands and limits remain under
`thaw-restart-evidence/reconnect-input-readiness-tests04`. Fresh independent
review of this committed repair and original runtime acceptance remain
required. Advancing display evidence performs real CDP work; no guaranteed
reclaimed duration or mission win is claimed.
Current-main integration carries the merged optional higher console authoring
and requires renewed final validation.

The later original reconnect diagnostic still failed the live owner guard at
the terminal tick. Root consumed the failure and physically closed all 294
saved starts, the cgroup and private runtime. Its trace has an incomplete tail;
two bounded CPU analyses retain 238,584 complete objects and pass six attribution
controls. Reload DOM content arrived in 0.204 seconds, followed by a 4.705-second
renderer task containing a 4.099-second generic Rust callback and overlapping
the delayed UI call. Missing late child events prevent attribution to terrain,
decoded assets, shader preprocessing or GPU waits. Raw timing, limits and actual
closure are recorded once under
`thaw-restart-evidence/bevy020-combined-browser-wave09/diagnosis01`.

The browser query `startup_timing=1` now opts into bounded initialization records
for `spawn_world`, its nested primary terrain constructor and the whole existing
render stage. It uses browser monotonic time and observes at most eight frames
after world initialization begins. Only fixed phase names and numeric timing,
frame and generation fields reach the console; invalid clocks stop observation.
Nested times must not be added, and render-stage time is not pipeline time.
Default browser and native runs remain uninstrumented. This experiment changes
no original mission input, wait, readiness or media oracle. Its Rust change
requires a new compiled producer and independent engineering review; retained
old packages cannot count as its build. The new actual producer passes all
twelve bounded stages in 16.84 minutes: strict native lint, the complete native
suite with 861 passed and 12 ignored, a newly emitted native executable, all four
WASM configurations and both browser packages containing 149 files and all 141
canonical assets. All nine new timing and opt-in cases and the three retained
geometry regressions pass. Root rehashed all 751 source rows and 23 protected
executables, consumed the actual results and physically closed all 2146 saved
starts, the cgroup and private runtime. Commands, exact source and artifact
bindings, logs, limits and closure are retained once under
`thaw-restart-evidence/reconnect-startup-timing-build01`.
The three compiled Rust files remain byte-identical through the tracking-only
validation update. Fresh independent source review passes 93 parent controls
and one unchanged-geometry subprocess control; Root consumed the exact committed
binding and physically closed the reviewer and its preserved failed probe.
Its engineering report and closure are retained under
`thaw-restart-evidence/fresh-startup-timing-source-review01`.
The current-main carry preserves the merged optional habitat panels, opaque
doors and field hardware authoring. No viewer Rust, Cargo input, canonical
package asset or original reconnect runner input changed. Rust formatting and
all 160 selected station authoring controls pass in the bounded 6.26-second
validation. The first validation stopped after 84 progress dots on an unlabelled
infrastructure assertion; an output limit is likely but not proved. The completed
validation retained 20.24 MB of fixture files. Both attempts and physical closure
are preserved once under `thaw-restart-evidence/reconnect-startup-timing-integration01`.
Fresh current-main integration review passes all 160 actual authoring tests and
177 independent checks; Root consumed the exact source and package binding and
physically closed the reviewer. Its record remains under
`thaw-restart-evidence/fresh-startup-current-main-integration01`. Exact-head hosted
CI also passed for that carry.

The original new-package diagnostic retained 20 valid, context-owned startup
measurements across initial load and reload. Reload world construction took
3329.3 ms, including the nested primary terrain constructor's 397.2 ms; these
nested times must not be added. The render-stage brackets are neither isolated
GPU timings nor coverage of all initialization work. The original mission still
failed the live input guard at End, with no evidence of owner/session/site drift
and no repair input command. Root consumed the failure and physically closed
all 311 saved starts, the cgroup and private runtime. Concurrent native
compilation prevents a matched performance claim. Public chronology, numeric
records and their limits are retained once under
`thaw-restart-evidence/bevy020-combined-browser-wave10/diagnosis01`.

The narrow constructor candidate takes the minimum squared route distance before
one final square root. It keeps the original 59 m chord rejection, projection,
candidate order, route-index salt and floating-point expressions. Infinity keeps
the empty/culled fallback separate from a genuine squared distance of f32::MAX.
Six native regressions compare the old independent calculation at curves,
junctions, near ties, endpoints, the chord boundary, empty and nonfinite inputs;
they also compare complete 710656-byte route images and the incremental builder
against the original byte oracle. All six pass in the actual retained full suite
of 867 passed and 12 ignored, matching the actual 879-case ELF inventory.
The single full-suite CPU image sample measured 28962 microseconds for the
reference and 28789 for the candidate. That tiny uncontrolled difference does
not demonstrate a meaningful speedup or recovery of the mission window.

The first bounded producer completed five commands but its wrapper rejected the
full log after `--show-output` exposed 17 successful filtered child summaries
alongside the terminal unfiltered parent result. Root preserved that failure and
closed all 1139 saved starts, its cgroup and private runtime. The continuation
validates the unique anchored terminal unfiltered result, actual inventory and
required parent pass lines; 15 local positive/refusal parser controls pass,
including expected-panic labels. It reuses those five actual successes and runs
only the seven remaining native, WASM and package commands. All seven pass in
14.21 minutes, emitting a new native executable and both actual browser packages
with 149 files and all 141 canonical assets. Root rehashed the exact 754-file
candidate, retained artifacts and 26 protected executables, consumed the combined
proof and physically closed all 1014 continuation starts, its cgroup and private
runtime. This is a completed build across two owners, not a fresh twelve-command
invocation. The failed wrapper, actual command logs, source and artifact bindings,
limits and closures remain under
`thaw-restart-evidence/reconnect-route-distance-build01` and
`thaw-restart-evidence/reconnect-route-distance-build02`. Cargo was locked and
offline, but Trunk downloaded wasm-bindgen 0.2.128 and wasm-opt 123 into its private
cache; no build-wide no-download claim applies.

The numerical candidate passed fresh independent source review and exact-head
CI. Its original reconnect retry still failed at End before a Repair receipt;
Root consumed the failure and closed all 324 observed starts, the cgroup and
private runtime. The checked reconnect-to-damaged artifact interval was 4.503
seconds, including the required renewed sound inspections. Reload construction
measured 3320.3 ms, only 9 ms below the earlier single sample, with no meaningful
speedup demonstrated. Public ticks, constructor coverage and their clock limits
remain once under `thaw-restart-evidence/bevy020-combined-browser-wave11/diagnosis01`.

The browser-only input repair pins the original scientist, session,
site and tick across reload, retains the checked damaged image before Repair,
and submits the existing real guarded picker with its menu screenshot, sound
panel overlap check and unique accepted receipt before reconnect presentation
and mixer inspection. Every existing settle, screenshot, renewed sound/output
check, idle and restored-health oracle still runs. Native order and the habitat
callback's separate proof semantics remain unchanged. The bounded Python run
passed 460 focused controls and all 1047 selfplay tests in 57.08 seconds. Root
rehashed the 754 source rows and raw results, consumed the run, and physically
closed all 484 sampled identities, the cgroup and private runtime. Actual logs,
limits and closure remain under
`thaw-restart-evidence/reconnect-repair-before-inspection-tests01`.
Fresh independent review passes 18 separately authored probes and 460 focused
controls; the implementation checkpoint's exact-head CI passes. The original
WebGPU reconnect retry now wins:
Build receives its receipt at tick 1422, Repair at 2205, and End reports a win at
2400. The checked damaged and Actions-menu images precede Repair; reconnect
presentation and renewed mixer inspection follow it. All eleven listed runtime
checks pass. Reload construction still takes 3329.3 ms, including 394.3 ms of
nested primary terrain work, so this is input ordering acceptance rather than
a demonstrated startup speedup.

The actual Python runner was the reviewed `fe47a4196` checkpoint. Viewer and
browser bytes came from the retained combined five-plus-seven-command producer
above, whose compile source was `32d64f433` plus the route-distance change.
All compiler inputs and 149 package files matched; this documentation update
is not a new compiled producer.

Root consumed the unchanged seed 919, horizon 2400, pace 60 and 1280 by 720
mission with all original actions, waits, guards, construction and quake timing,
receipt uniqueness, screenshots, health and audio-signal oracles. The complete
59.97-second H.264/AAC recording passes full AV decode and the strict 30 fps grid
over all 1799 frames. The movie SHA256 is
`ea9de6febf9f664f21dd3339422aef5ba6ef08c03a90f8e109d65a5b61691713`.
The admitted launch command, original inputs, compiled package identity, results,
media audit and Root consumption are retained once under
`thaw-restart-evidence/bevy020-combined-browser-wave12/final-handoff.json` and
`webgpu-wave/webgpu-reconnect-expedition-terminal-1/root-outcome-consumption.json`
in that directory. The runtime used CPUs 24-27, 8 GiB memory, zero swap, 400%
CPU, 256 tasks, a 300-second service with 15-second stop, a 1 GiB output cap
with 32 MiB reserve and one finite 525-second clock. Root physically closed all
307 sampled runtime identities and 16 audit identities, both owned cgroups and
private runtimes. Samples are not a complete historical process census. Art,
subjective listening, whole integration and performance acceptance remain open;
sound revisions remain withdrawn. This WebGPU outcome brought coverage to
thirteen of 24 canonical outcomes.

The [local chronological human review](~/Documents/scratch/thaw-restart-evidence/bevy020-combined-browser-wave12/webgpu-wave/webgpu-reconnect-expedition-terminal-1/human-review.html)
contains the complete movie and eleven retained original session-witness images.
This migration mission uses the default camp and older assets; it does not
accept the proposed spacious station, replacement art or new sound design.

The first original WebGL2 attempt stopped before navigation because the passive
observer still required a WebGPU URL. It produced no input receipts or startup
measurements. Root consumed the source-equal failure and physically closed all
187 sampled identities, the owned cgroup and private runtime. The observer now
requires WebGL2 through a one-literal change, with every other observer byte
unchanged. Fresh independent review passes nine registered and seven independently
authored test methods, including URL refusal, numeric schema, context ownership
and output-cap controls. The failure remains excluded and preserved under
`thaw-restart-evidence/bevy020-combined-browser-wave13/root-failure-consumption.json`;
the scoped helper approval is under
`thaw-restart-evidence/fresh-webgl2-observer-literal-review01/root-consumption.json`.

The original WebGL2 retry now wins with all eleven listed runtime checks and
both observed adapters using `Gl`. Repair receives its receipt at tick 2092,
before the win at 2400. All original mission inputs, waits, guards, screenshots,
health, unique receipts and audio-signal predicates remain. Its full 59.97-second
1280 by 720 H.264/AAC movie passes AV decode and the strict 30 fps grid over all
1799 frames. The movie SHA256 is
`e977cd06a5b4d1d0b30c6aa8a0297e5561583ae4df808832da14aadd270163fb`.
The actual command, separate runner/compiled identities, unchanged package
proofs, results and media consumption are retained under
`thaw-restart-evidence/bevy020-combined-browser-wave14/final-handoff.json` and
`webgl2-wave/webgl2-reconnect-expedition-terminal-1/root-outcome-consumption.json`
in that directory. Root physically closed all 307 sampled runtime identities
and 16 audit identities, their cgroups and private runtimes, under the same
finite resource limits above. The [local WebGL2 chronological review](~/Documents/scratch/thaw-restart-evidence/bevy020-combined-browser-wave14/webgl2-wave/webgl2-reconnect-expedition-terminal-1/human-review.html)
contains the complete movie and eleven original session-witness images.
Reload construction measured 3459.6 ms, including 435.7 ms of nested primary
terrain work; no startup speedup is demonstrated. These missions retain the
default camp and older scientist assets. Art, smoothness, listening, performance
and whole integration remain unaccepted, and new sound design remains withdrawn.
This reconnect outcome brought coverage to fourteen of 24 canonical outcomes.

The distinct original WebGL2 living-colony mission now wins all nine runtime
checks, including real grove harvest and first-person inspection beside both
authored species, shared ore and flora processing and delivery, helmet-look
input, audio-signal recovery and the winning debrief. Root consumed the unchanged
seed 1209, horizon 2400, pace 60, original waits, guarded inputs, command receipts,
screenshots and audio predicates. The complete 56.833333-second 1280 by 720
H.264/AAC movie passes full AV decode and the strict 30 fps grid over all 1705
frames, with eleven chronological witnesses and the actual adapter using `Gl`.
Its movie SHA256 is
`bf2732d0933bf06b5f8023c948668dbdd0f8f549eb581fbc15f71541a1510fc2`.
The current runner head was `8107efe12`, with reviewed Python bytes unchanged;
all 505 compiler inputs and 149 package files still match the actual producer
above and its consumed HTTP proof. This documentation checkpoint creates no
new compiled producer. The command, input/package bindings, results and full
media consumption are retained once under
`thaw-restart-evidence/bevy020-combined-browser-wave15/final-handoff.json` and
`webgl2-wave/webgl2-living-colony-terminal-1/root-outcome-consumption.json` in that
directory. Root physically closed all 295 sampled runtime identities and 16
audit identities, their owned cgroups and private runtimes, under the same
finite resource limits above. The [local living-colony chronological review](~/Documents/scratch/thaw-restart-evidence/bevy020-combined-browser-wave15/webgl2-wave/webgl2-living-colony-terminal-1/human-review.html)
contains the complete movie and eleven original session-witness images.
Initial construction measured 1438.0 ms, including
148.1 ms of nested primary terrain work. This is a different world and scene;
the measurements establish no matched performance improvement. The default
camp and older assets remain, with no new sound design or
art, smoothness, subjective listening or performance acceptance.

The original WebGL2 research-fieldwork mission now wins all twelve runtime
checks through real research deliveries, field-control travel, newly thawed
resource sites, processing, reconnect and the winning debrief at tick 4800.
Root consumed its unchanged seed 883, horizon 4800, pace 60, original inputs,
waits, command receipts, screenshots and audio-signal predicates. The same
retained 97.4-second 1280 by 720 H.264/AAC movie passes full AV decode and the
strict 30 fps grid over all 2922 frames, with fifteen chronological witnesses
and the actual adapter using `Gl`. Its movie SHA256 is
`8ac2c6f561e165f8ff4c2fc9e9a18c3698126d9e89f765d00a8470919b07d8f3`.
The original 525-second shared clock refused CPU audit admission before any
audit service started. That failure remains preserved; the clock was not
renewed. A separately admitted later CPU audit checked this same movie without
a gameplay retry, preserving all 45 original audit assertions and source,
protocol, artifact and media predicates. It used CPUs 18-19, 4 GiB memory,
zero swap, 200% CPU, 128 tasks, an independent 180-second owner deadline,
160-second service runtime, 15-second stop and a 128 MiB output cap with
8 MiB reserve and 20 GiB free-space floor. Inherited no-new-privileges, affinity
denial and a filesystem sandbox prevented GPU-device access and writes outside
the separate audit folder; actual GPU open-denial probes and process checks
are retained. Source and original evidence hashes were identical before and
after the audit. Root physically closed all 371 sampled GPU runtime identities
and 17 CPU audit identities, both owned cgroups and private runtimes.
The accepted outcome and original GPU closure are retained under
`thaw-restart-evidence/bevy020-combined-browser-wave16/webgl2-wave/webgl2-research-fieldwork-terminal-1/root-outcome-consumption.json`.
The original clock refusal, separate admission, full audit and CPU closure are
retained once under `thaw-restart-evidence/retained-research-movie-audit01/actual-summary.json`.
The [local research-fieldwork chronological review](~/Documents/scratch/thaw-restart-evidence/bevy020-combined-browser-wave16/webgl2-wave/webgl2-research-fieldwork-terminal-1/human-review.html)
contains the complete movie and fifteen actual chronological witness images.
The original WebGL2 emergency also wins through its nine checks and unchanged
keyboard schedule at seed 227, pace 60 and horizon 2400. The observed end delivers
four HeatCells and records Repel at tick 1008. Its complete 55.93-second,
1678-frame movie passes full audio/video decode and every decoded timestamp
and duration check. Root rehashes the original producer artifacts and source,
then consumes physical closure of all 294 sampled starts across GPU, audit,
owner and final host closure. The unchanged original clock remains bounded.
See the [local complete emergency review](../../../thaw-restart-evidence/remaining-browser-mission-continuation01/human-review.html)
and [consumed outcome](../../../thaw-restart-evidence/remaining-browser-mission-continuation01/root-outcome-consumption.json).
The threat appears briefly overhead, but first-person recovery remains aimed
into the station dome. This is a visual defect despite mission success.
Seventeen of 24 canonical outcomes now have accepted evidence; seven and whole
integration stay open. The default camp and unfinished scientist assets remain,
with no new sound design or art, smoothness, subjective listening or performance
acceptance.
