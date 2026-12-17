# Check play without a human tester

Use three layers before asking a person to test:

1. `.venv/bin/python tools/worlds/verify.py` proves each curated mission has a legal
   initial-state win, repeats it, and replays the exact action schedule.
2. The viewer and bridge tests check keyboard routing, offers, grants, orders,
   receipts, and reconnect behavior. These run in CI.
3. `tools/viewer/selfplay.py` opens a real viewer on a fresh live mission,
   sends keyboard and mouse input, and checks the resulting observations and
mission outcome. It does not submit commands directly to the bridge or sim.

For signal input, use [the explicit creator-config exercise](pings.md#exercise-signals-with-an-explicit-creator-config).
The canonical supply config currently does not offer pings through the player
tools. Its retained `--test-pings` flag refuses that unavailable offer before
launching resources; historical signal-enabled supply wins keep their original
configuration scope.

## Single seat with scripted companions

### Optional creator worlds

To inspect a spacious prototype through real input, provide its config and
select the existing supply, emergency or living-colony input schedule:

```sh
.venv/bin/python tools/viewer/selfplay.py --config /path/to/ice_excavation.toml \
  --mission first_supply --renderer native --record-video
```

The coordinator owns this development path. The config is copied unchanged
before launch, its declared seed is passed explicitly, and inherited simulator
modifiers are cleared for the creator host. Recorded capture rejects a changed
copy or a live action header with different config, seed or simulator inputs.
These bindings protect human review from a movie silently captured with the
wrong prototype or the host's default seed. The selected mission label names
the input schedule; it does not establish curated admission. A prototype must
offer that schedule's commands and goals. Failed attempts retain their evidence.
This path has source controls; actual native and browser prototype sessions
remain required. Without `--config`, curated admission remains required.

### Canonical supply companions

```sh
.venv/bin/python tools/viewer/selfplay.py --mission first_supply --seat 0 --scripted-crew --renderer native
.venv/bin/python tools/viewer/selfplay.py --mission first_supply --seat 0 --scripted-crew --renderer webgpu --start-click --enable-sound --browser-size 900x650
.venv/bin/python tools/viewer/selfplay.py --mission first_supply --seat 0 --scripted-crew --renderer webgl2 --start-click --enable-sound --browser-size 900x650
```

On October 4, the native loop completed seven checks and won from the original
First supply config. It moved Fourier in helmet view, gathered ore, returned
in isometric view, processed and delivered heat, received Margulis's actual
radio report after her supply job, and reconnected with only Fourier granted.
Kepler and Margulis supplied the other goals through ordinary orders.
Generated evidence is in `target/ui-selfplay/native-first_supply-dcc81610`.

The companion test runs the same config with independent controller grants,
checks that the human heat goal remains untouched while both companion jobs
finish, then supplies it through a legal order and verifies a terminal win.
Its exact atomic action record replays. Additional checks cover ready-screen
inactivity, private observation boundaries, visible route closures, and
transport polling that cannot resubmit within a tick. No paid calls are used.
Both browser renderers also completed nine checks and won at a 900 by 507
viewport with Start mission, sound and radio mixer input, companion radio,
and reconnect. Generated evidence is under
`target/ui-selfplay/webgpu-first_supply-2c2b8b08` and
`target/ui-selfplay/webgl2-first_supply-b207f642`.
Initial visual review caught a radio caption displaying the Note tag and raw
receipt timing instead of the message. The viewer now displays the delivered
text, labels the single controlled scientist You and other scripted scientists
Scripted companion, and uses Not in view for unknown locations. That location
label makes no claim about radio contact. The revised native sample
`native-first_supply-aa46ec9a` again wins all seven checks. Regression tests
cover delivered Note text, receipt time, resends, and unknown teammate locations.
The revised WebGPU sample `webgpu-first_supply-37b79d89` and WebGL2 sample
`webgl2-first_supply-76517d9f` again pass all nine checks and win. Independent
review accepts all six native frames at full size and 900 pixels and all nine
frames in each actual narrow browser viewport. Longer radio captions and
companion labels fit, and tooltips, mixer, notices, and debrief remain clear.
The sound checks establish startup and controls, not subjective audibility.

After integrating the landed animal-coordinate protocol, strict native and
WASM checks pass 430 tests. The companion tests pass ten checks on the matching
simulator, and First supply repeats its legal win and exact replay. Integrated
native actual input `native-first_supply-af9850b1` again passes seven checks and
wins. The browser copy review above uses the same unchanged companion HUD.

These checks do not establish autonomous completion of research, gates,
custom recipes, threat coordination, or human acceptance.

## Confinement timing in conflicting reports

The runner files the named public quarantine offer at mission start, displays
its actual deadline in isometric view, then reconnects and checks the same
active deadline in first person. It next gathers crystal, processes and delivers
fuel, and inspects the public delivery receipt and buffer change in isometric
view, including both paging controls. Drawer gestures must still submit zero
world commands. Finally it checks the authoritative expiry and displays the
released scientist in first person before the ordinary mission debrief.

This order gives the unchanged 1200-tick confinement time to expire within
the unchanged 2400-tick mission while browser travel and receipt inspection
consume the running clock. It also handles expiry during the supply trip.
The source controls exercise both canonical missions and both early and late
supply completion. Complete browser producer wins still require fresh actual
input runs; these controls establish runner ordering only.

## Run the UI loop

After building and verifying the collection:

```sh
.venv/bin/python tools/viewer/selfplay.py --renderer native
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission field_emergency
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission changing_habitat
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission reconnect_expedition
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission research_fieldwork
.venv/bin/python tools/viewer/selfplay.py --renderer webgpu --web-dist thaw-viewer/dist
.venv/bin/python tools/viewer/selfplay.py --renderer webgpu --enable-sound --start-click --web-dist thaw-viewer/dist
.venv/bin/python tools/viewer/selfplay.py --renderer webgpu --enable-sound --start-click --browser-size 900x650 --web-dist thaw-viewer/dist
.venv/bin/python tools/viewer/selfplay.py --renderer webgl2 --web-dist thaw-viewer/dist
```

Native input sends X11 keyboard events to the owned viewer client on its
own headless Mutter/Xwayland display. Optional pointer input uses that
compositor's remote-input session on a private D-Bus socket in its temporary
runtime. The bus has no service directories, so it cannot launch unrelated
desktop portals or keyrings. Pointer coordinates must reach the displayed
control before the test presses the button.
Native attempts in one checkout serialize ownership of that display; concurrent
Mutter sessions on this machine can otherwise lose focus or return black frames.
It never sends keys or clicks to the owner's desktop. Install Mutter, Xwayland,
libX11, dbus-daemon and the GLib/GIO runtime libraries for that path.
Browser input uses Chrome DevTools; install Chromium
and `websocket-client` in the repository virtual environment. The browser must
support the chosen renderer. The native binary defaults to
`thaw-viewer/target/release/thaw-viewer`, and the bridge to
`target/debug/thaw-bridge`. Override either with `--viewer-binary` or
`--bridge-binary`; `THAW_SIM_BINARY` selects the simulator.

Add `--start-click` to exercise the visible Start button instead of Enter.
Native clicks use the private compositor connection because this machine's
headless Xwayland input-emulation setup ignored XTEST pointer events. A failed
mouse path does not fall back to Enter.

The October 4 integrated native emergency run passed five checks and won;
the single-scientist supply run with companions passed seven and won. Both
used actual Start clicks through the private compositor and ordinary keyboard
actions. The strict native/WASM viewer gate passed 436 tests with two ignored.
Records are `native-field_emergency-7f2359eb` and
`native-first_supply-ec289221` under `target/ui-selfplay/`.
Independent native review accepts the ready instruction and HUD spacing.
The emergency first-person screenshot does not show a readable creature-directed
impact, and the arm/tool quality remains unfinished.
Selfplay enables `--seat-ui-probe` (browser `?ui_probe=1`), a read-only log
of currently visible action buttons and menu rows, their enabled state, and
computed click bounds. The native loop selects labels with their actual
keyboard shortcuts; the browser loop clicks the rendered buttons.
Missing, disabled, or ambiguous choices fail. The probe also reports the
current camera and visible debrief, so those checks wait for the viewer rather
than treating a host receipt as display evidence. It contains no world state
and does not send commands. It is off in normal play.

Use `--browser-size WIDTHxHEIGHT` to exercise a real narrow viewport. Scaling
an ordinary screenshot down does not exercise responsive layout. Menu and crew
clicks must produce exactly their expected command; a second world command
from the same gesture fails immediately rather than waiting for a stalled goal.

Each attempt gets a unique directory under `target/ui-selfplay/`, containing
ready, travel, delivery, reconnect, and debrief screenshots; the granted seat
capture; exact action records; and a result listing the checks passed. Failures
exit nonzero and retain a failure screenshot and records. Private launcher
logs containing bearer routes are deleted after cleanup.

Recorded screenshot witnesses wait for the same scene-detail check used by the
decoded movie, including isometric ready and reconnect views. The existing
ten-second acquisition limit and geometry, camera and displayed-tick checks
remain in force. A dark background that passes the brightness check cannot
become an accepted movie witness. This catches preparation frames; it does not
establish art quality or complete scene contents. The original blank reconnect
attempt remains failed, and new runtime checks are still required.

The living-colony exercise reaches the grove and harvests with the documented G
key before waiting for first-person geometry, helmet inspection or screenshots.
That shortcut requires one positive local flora offer and observed accessible
stock, and its receipt must identify that node. It then chooses processing,
delivery or another legal harvest
from actual carried quantities, public offers and unmet delivery goals. A
partial batch does not count as a completed goal. Missing or exhausted observed
stock fails explicitly; the original two-sample harvest and partial mission
remain preserved. A second attempt lost the offer while first-person geometry
loaded, so the picker legally refused Gather; that failure also remains. The
mission config, seed, clock, goals and admission replay
are unchanged. Source controls do not establish a successful new mission run.

## What it checks

The introduction run starts the clock, travels in first person, gathers ore,
returns in isometric view, processes a heat cell, deposits it, and checks the
changed mission progress. It switches scientists with Tab on native and clicked
crew portraits in the browser, assigns power and biofilter
orders, reloads or restarts the viewer while the clock runs, and requires a
mission win. It selects all four crew members and checks that Margulis's order
continues while controlling Wegener. The emergency run performs the heat supply
chain and repels the arriving leviathan through the same keyboard surface. Supply orders use the
visible Orders button rather than fixed context-menu numbers.

The standing-order check accepts either the same active biofilter order or
its attributed completed delivery. A public refresh can skip the short
depositing phase. In that case, the first completion view must show the order
gone, a new Margulis completion event, Margulis's last executed deposit action,
and increased biofilter delivery after the same order was observed processing.
Stock progress alone, another delivery, replacement, cancellation and missing
completion evidence fail. Later views retain a validated completion when the
bounded event history rolls off. Rechecking a retained failed session does not
turn it into a successful actual-input run.

The habitat run reaches the frozen ore and crystal site, checks the arrival
thaw and unlocked harvest, mines ore and observes pollution, processes and
delivers both supplies, reconnects, and observes weather cleanup. The expedition
run selects creator material recipes through displayed menu labels, builds a
relay in first person, reconnects, waits for quake damage, and repairs it with
Glass in isometric view. Both require an authoritative mission win.

A receipt alone is insufficient: the runner waits for arrival, cargo, delivered
goals, and the debrief. It fails on missing or rejected receipts and missing
world effects. Screenshots need inspection for visual problems; a successful
script is not evidence of enjoyable pacing or novice comprehension.

The current loop covers these four curated missions and the exercised controls.
The research expedition extends the loop to a fifth mission: it checks the
displayed locked field control, funds research with a heat delivery, reconnects,
operates the unlocked control, observes both thawed sites, gathers their newly
accessible supplies, and requires a win. Native passed seven actual-input
checks on October 4. Both browser renderers passed nine, with independent
inspection of their field views, menus, and debriefs as recorded below.
It does not certify every creator seed, every context-menu entry, visual polish,
or human cooperation. Add a scenario when a new failure or interaction needs
coverage, and keep actual UI input in the test. Human feedback is deferred to a
later milestone by the owner and does not block these engineering checks.

## Failure reproduced and repaired

On October 3, actual browser input reproduced a ready mission whose title card
consumed B and 1. No command landed and the tick stayed at 1. The native UI loop
also exposed repeated destination digits being lost within a slow frame. Local
seats now open directly into mission readiness, with Start and Enter controls,
and keyboard events preserve their order and repeated digits. CI covers those
keyboard regressions and the runner's partial-record and refusal handling.

The richer browser paths then exposed a short window whose Actions picker
placed its first gather choices above the viewport. Long menus now move beside
the team channel when they cannot fit above it. Compact keys retain captions,
and tooltips clear the whole command panel. The UI log reports only the portion
of a control inside the viewport.

Browser `--enable-sound` clicks the displayed sound button and requires an
actual running Web Audio context. It opens the mixer, changes Radio volume
through mouse and keyboard input, closes it with Escape, and refuses accidental
game commands from those controls before completing the mission. A test-only
parallel output tap also requires finite, nonzero sampled sound. It sums the
destination's inputs and inspects each output channel, using one analyser per
channel instead of accumulating one for every scheduled audio buffer. Original
speaker connections remain intact. Reload requires enabling sound again; the
runner clicks the sound control after reconnect and checks the fresh signal.
This checks sound startup, sampled output, and input routing. It does not prove
subjective mix quality, voice intelligibility, or that every cue is audible.

The research expedition's first native attempt delivered heat but stalled
waiting for research. The raw scientist observation had committed the choice;
the continuous player projection had omitted its `research_unlocked` field,
leaving the HUD research goal at zero. The projection now forwards the selected
scientist's observed research, with a live regression test. That failed input
run is distinct from the simulator's successful legal win and replay.

The next native attempt won through actual controls, but independent visual
review rejected its evidence: the ready and reconnect images were black,
field images showed only sky, and captures could precede the displayed arrival
or research progress. The browser attempt reached the processing stage but
ran out of mission time before depositing both supplies. Neither establishes
visual readiness. The loop now waits for the seat replay's displayed tick and
location, discards the old native process's UI log on restart, and rejects blank
captures and field captures with no central scene detail. The pixel check is a
tripwire for this observed failure, not an art-quality score. Revised rendered
runs subsequently passed the native and browser checks recorded below. Standing orders live in Orders; Actions no longer repeats
them, reducing paging during local work.

Repeated actual-input runs still reached their final processing stage too late
for the original 40-second mission clock. The research expedition now allows
1:20 of simulation time so players can inspect the lock and research feedback
and explore beyond the crossing. The revised untouched config has another legal
win, identical repeat, and exact replay. The native input path also wins.
The loop reads each mission's time limit for its debrief wait.

The native research sample `native-research_fieldwork-af5b2c82` passes seven
checks and wins. Independent review accepts correct field scenes, displayed
research and locations, the debrief, and the repaired startup and reconnect
station views. A slow shader-load frame had allowed the follow spring to pan
far beyond the scientist. Its update now bounds the frame duration; a camera
regression tests a 4.5-second stall and subsequent recovery. Selfplay also
requires the selected scientist's projected position inside the viewport at
startup and reconnect. This catches the observed framing failure, but does not
prove the actor is unoccluded or the composition is attractive.

The combined native sample `native-research_fieldwork-5b377b92` also wins with
the framing check enabled. The narrow WebGPU sample
`webgpu-research_fieldwork-3267c72a` then exposed the station's own-action badge
covering the first process row: clicking closed the picker without a process
receipt. The badge now hides during pickers, composition, and the call log;
picker and composer panels sit above world controls. A viewer regression
checks that the station badge returns after the picker closes. Browser samples
retain their read-only UI states and click coordinates in `viewer-ui.jsonl`
so a failed gesture can be inspected alongside the screenshot and receipts.
The old build won on a repeat (`webgpu-research_fieldwork-a526e90d`), confirming
that the obstruction was intermittent. The repaired build wins nine checks in
each renderer at an actual 900 by 507 viewport:
`webgpu-research_fieldwork-d33b1342` and
`webgl2-research_fieldwork-e8640981`. Both cover clicked Start, sound, the
research lock and unlock, opened crossing, thawed habitat, first-person
arrival, reconnect, delivery, and debrief. Independent browser inspection
accepts the badge clearance, startup and reconnect framing, field locations,
goal readability, and debrief spacing in both renderers. The native camera
and field captures were already accepted. Inventory slot and small-map zone
numbers, retained travel acknowledgments after arrival, crowded world labels,
and partially obscured teammates remain. These samples do not establish sound
quality, enjoyable pacing, or matched before-and-after thaw at every site.

The four native paths now win from their original configurations, with 22 checks
covering displayed cameras, visible menu choices, world effects, reconnect,
and rendered debriefs. Native restart resets the camera; the loop selects the
requested view from the current displayed mode rather than blindly toggling V.
All four paths also pass with clicked Start and menu controls in both browser
renderers. The expedition's quake now occurs at tick 1600, giving the manual
material and build sequence time to finish before damage. Its revised legal win
also repeats and replays exactly. Commands, results, retained failures, and review limits
are recorded in the [input follow-up](https://github.com/jeffreykentjr/thaw-full/pull/648)
and [world delivery](https://github.com/jeffreykentjr/thaw-full/pull/647).
Rendered checks require a graphics-capable machine and currently run locally;
CI exercises the input and bridge regressions without a rendering display.


The October 4 crew follow-up passed seven introduction checks on native,
WebGPU, and WebGL2, including every crew selection and another scientist's
active order. Independent review accepted the revised HUD. The earlier
four-mission matrix remains the evidence for the other missions; this follow-up
reran the introduction that exercises the changed controls.

## Browser output signal

The emergency follow-up exposed a playback scheduling defect: overdue CPAL
browser buffers started together, after the mixer limiter. One actual-input
run recorded 327 late buffers, a maximum lateness of 4.715 seconds and estimated
overlap of four buffers; sampled combined peak was 1.012. Another sampled 1.033.
Failed runs remain under `target/ui-selfplay/` as
`webgpu-field_emergency-59199726` and `webgpu-field_emergency-78a2c8a3`.
The [local dependency patch](../../thaw-viewer/vendor/README.md) repairs the
overdue playback cursor. Both repaired browser renderers won the emergency
and companion supply missions with actual Start clicks and enabled sound.
Sound selfplay now introduces a 250 ms main-thread stall before Start and
requires recovery without late or overlapping buffer starts. The observer
records requested scheduling and final mixed samples without changing either.
Failures retain `audio-output-invalid.json` when output statistics are invalid.

The optional browser observer also returns `buffer_coverage` in each
`audio-output*.json`. It counts successful finite buffer starts connected
directly to output, as used by CPAL, and observes when their maximum scheduled
end has expired before the next start. `expired_seconds` counts only elapsed
context time through that observation, not a later planned start. A future
buffer may still bridge a future scheduling hole. Initial startup and a new
context do not count as expirations. State changes, explicit source stops,
output disconnection and unsupported scheduling mark unknown boundaries.
Offset/duration starts, looping and nondefault playback rate or detune are
unsupported. The last 64 gap/boundary events retain wall time, context time
and context identity; aggregate counts remain after older events are dropped.

This diagnostic can expose starvation even when recovery records zero late
starts and a nonzero output signal. Zero expirations do not prove continuous
coverage, audible output, device delivery or sound quality: intermediate
holes, cancelled sources and unobserved intervals remain outside its scope.
The diagnostic does not change the audio queue, mixer, recordings or admission
checks. The runtime audio repair and listening review remain open.

On October 4, the First supply mission won through actual input in WebGPU and
WebGL2 at a 900 by 507 viewport, with twelve checks per run. Both used clicked
Start, `--enable-sound`, `--browser-size 900x650`, the matching admitted mission,
and the current sim and bridge pair. Records are
`webgpu-first_supply-412b056a` and `webgl2-first_supply-dd04a291` under
`target/ui-selfplay/`. The generated `audio-output.json` files retain the sampled
peak and RMS, context state, analyser count, and invalid-sample flag.

The four repaired emergency and companion samples recorded zero late buffers
and a maximum estimated overlap of one buffer, including the deliberate stall.
The largest sampled peak was 0.841 and window RMS was 0.285. Emergency records
are `webgpu-field_emergency-5b9d31cf` and `webgl2-field_emergency-f6620c0d`.
Both companion runs also passed a fresh output check after reload and another
real sound-button gesture. A running context
without a tap or with zero output cannot pass. Invalid samples and sampled
peaks above full scale refuse the run. These are sampled windows, not a
continuous recording or proof that every radio phrase played. No production
telemetry or audio asset changes are needed for the check.

## Narrow-window HUD and sound

The October 4 spacing follow-up passed the native introduction and nine checks
in each browser renderer with sound enabled and clicked Start. The browser
launch size was 900 by 650, producing an actual 900 by 507 viewport. This tests
the narrow layout directly rather than resizing a larger capture.

Independent review accepted full-frame notices, crew rows, goal totals, Orders,
and collapsed and expanded sound at that size. Sound clears the Orders panel
by 12 pixels and the debrief by 71 pixels horizontally. The probe measures the
inner debrief panel and visible menu; the input loop rejects overlap with both.
UI clicks also retain ownership after a picker closes, preventing a menu
selection from issuing an accidental map move.

The completed local samples are
`target/ui-selfplay/webgpu-first_supply-9d730089` and
`target/ui-selfplay/webgl2-first_supply-b2e6eb4a`. Each retains screenshots,
input results, and a winning mission. The earlier narrow sample
`webgpu-first_supply-6bee0d20` reproduced the sound/debrief collision. This is
spacing and input evidence; countdown badge overlap and glass frost contrast
gaps remain, and subjective sound quality is untested. Reload still requires
another browser gesture to enable sound.


## Shared-stock colony

The living-colony input path grants only Fourier. It travels in helmet view,
requires both configured species in the granted observations, gathers finite
flora and ore, processes both supplies, and delivers the required heat cell
and filter compounds. Native and both browser renderers won on October 4.
The narrow browser viewport was 900 by 507. These inputs demonstrate the
mission's supply chain; seeing a species in an observation is not proof that
its body is visible in the helmet camera.

Independent review initially rejected the browser field layout: sound obscured
the scientist, the wildlife shortcut collided with the clock, and menus exposed
inventory slot wording. The revised sound docks at the edge; wildlife follows
the measured scientist card, and menus name goods. Captures wait for settled
debrief counters rather than sampling their count-up. Independent whole-frame
and 900-pixel review accepted the revised native, WebGPU, and WebGL2 layout,
action wording, goals, and debrief. Animal crowding and readable helmet fauna
remain separate follow-up work.

![Colony field, menu, and winning debrief across native and browser renderers](shots/colony.jpg)

The browser helmet check drags the middle mouse button, requires a changed
displayed camera direction, presses Home, and requires the restored direction
without any game command or backward display time. Its first run
(`webgpu-living_colony-8dd3a4f6`) exposed Home also rewinding the live playhead
from tick 227 to tick 1. Interactive live seats now keep replay shortcuts from
stopping or rewinding their display. Read-only analysis retains scrubbing.
The focused regression covers Home, End, pause, live-follow, step, and speed
keys. The revised WebGPU (`webgpu-living_colony-7dd99dfd`) and WebGL2
(`webgl2-living_colony-63681d6c`) input runs each pass seven checks and win.
The native revised run (`native-living_colony-b8b6765b`) passes four checks and
wins; mouse-look coverage comes from the browser paths. Both browsers have an
actual 900 by 507 viewport, launched with `--browser-size 900x650`,
`--start-click`, and `--enable-sound`. All three use `--mission living_colony`
and `--seat 0`. Commands, observations, captures, and result JSON remain local
generated evidence under `target/ui-selfplay/`.


## Ready, clock and debrief follow-up

The ready instruction keeps the Start control in place while the map is hovered.
The scientist action badge sits below the measured mission-clock capsule. The
survey map closes at the debrief, leaving the browser sound controls clear of
its title. Independent full-frame and 900-pixel review accepts the native and
browser emergency samples and the native companion sample recorded above.
The narrow companion browser sample exposed an additional team-channel gap
problem as the scientist status text grew. The channel now has a measured height
limit below the scientist card while retaining scrolling. Independent review
accepts all 28 repaired native and browser companion screenshots, including
complete captured radio text, all three companion cards, reconnect and debrief.
The superseded `webgpu-first_supply-0a3d349d` capture retains the touching borders.
The actual-input probe measures both panels and rejects a gap below seven
window pixels; this check protects growing status and radio text. The repaired
companion runs pass seven native checks and twelve checks in each browser.
The visual review does not establish that scrolling works in every window.
These checks do not accept the first-person equipment or establish readable
creature impact. See the [gameplay visual inventory](visual_gameplay.md).


### Native screenshot settling failures

Native screenshots evaluate settling in `Last`, after the current geometry
readiness update. A screenshot must not rely on a previous settled frame when
new geometry becomes pending in `PostUpdate`. The shared screenshot installer
keeps this order in production and in its regression check. The check starts
from a settled view, adds pending geometry later in the frame, requires no
screenshot, then verifies capture resumes after three complete frames. The
old `Update` registration fails by queuing a screenshot before that reset.
This protects capture chronology; it does not establish visible art quality.

A native `--screenshot` waits for consecutive settled frames. If the view stays
incomplete for the existing settling limit, the viewer exits with code 1 and
saves no new image. Previously it forced a screenshot and reported success.
Callers must check the exit code and use a fresh output path. This change does
not add a new asset-readiness guarantee or change clips and browser captures.

The production-system regression reaches the deadline and verifies an error
exit without a screenshot request. Fresh independent review also checks a
nonzero wait, interrupted readiness, zero/one-frame waits, terminal refusal
and recovery at the deadline; reverting the old behavior fails the negative
and interrupted-readiness assertions. Its fresh ordinary native repeat is
identical in decoded RGB pixels. A development structure-state renderer
control supplied a valid empty requested scene: the former path saved the old
normal scene, while the repaired path exits 1 without an image. Its ordinary
scene still saves a screenshot with code 0 and identical decoded RGB pixels.
These runtime controls include the separate, unmerged structure-state CPU
settling extension; they are not evidence that stock main detects empty scenes.
Exact commands, builds, failed controls and outputs remain at
`~/Documents/scratch/thaw-structure-appearances-work/capture-guard/`.

## Action menus and completed-state captures

The Actions picker uses the measured scientist-card height when deciding
whether it fits above the team channel. At narrow browser sizes it moves beside
the channel rather than covering the selected scientist's status. The input
probe rejects overlap between the picker and scientist card, and choices are
captured through the ordinary screenshot checks. Regression checks also keep
the old target IDs behind readable comm relay names, including distinct ordinal
labels when several relays can be repaired.

Structure goals name the public site and use health and target percentages.
They do not expose internal structure enums, IDs or comparison notation.
The ready capture requires a loaded visible scientist mesh as well as an
on-screen root; a selection ring alone cannot satisfy it. Construction and
damage snapshots wait until their completed observation reaches the display.
This does not prove that a mesh is unoccluded or that damaged geometry exists.

The actual-input construction, reconnect, quake and repair mission wins six
native checks and eleven in each browser, at actual 900 by 507 browser size.
Records are `target/ui-selfplay/native-reconnect_expedition-07fb7c1c`,
`target/ui-selfplay/webgpu-reconnect_expedition-7cc11e4b`, and
`target/ui-selfplay/webgl2-reconnect_expedition-870dd5a9`. Both browser runs
include the scheduling stall, final mixed audio and fresh sound after reconnect.
Reproduce with the existing `reconnect_expedition` command above, `--seat 0`,
`--start-click`, and matching simulator, bridge and viewer builds. Browser runs
add `--enable-sound --browser-size 900x650`.

Independent review accepts the repaired ready models, completed built
status, menu placement and structure copy after inspecting all six native whole
screenshots at original and 900-pixel dimensions and all twenty-two browser
PNGs recursively at their actual 900-by-507 resolution. The earlier native
`native-reconnect_expedition-79fe39af` shows its ring without the model and a
pre-completion construction snapshot; the revised captures show the model and
built status with 100% health. A later attempt,
`native-reconnect_expedition-717484a9`, stopped before input because verification
named a different registry checkout path. Regenerating the free admission from
the hosting checkout fixed the mismatch without bypassing the check.


The combined controls and witnessed-departure build also wins the emergency
mission with five native checks and nine in each browser. Records are
`target/ui-selfplay/native-field_emergency-69cbd5ac`,
`target/ui-selfplay/webgpu-field_emergency-732a8c47`, and
`target/ui-selfplay/webgl2-field_emergency-11a93e54`. Use `--mission field_emergency`
with the same actual-input options and matching builds.

The preceding WebGL2 sample, `webgl2-field_emergency-0aae5b79`, stopped before
Start because adjacent audio times differed by 2.22e-16 seconds. The output
observer now tolerates one nanosecond of floating-point roundoff. Its regression
evaluates the actual JavaScript observer and still rejects real overlapping
buffers and millisecond lateness. Production audio scheduling did not change.
The revised WebGL2 run passes both scheduling and mixed-output checks. All
fourteen selfplay unit checks pass; strict native and WASM viewer checks pass
444 tests with two ignored.

## Capture determinism validation

`tools/viewer/determinism_check.py` now requires exactly 450 frames for the
15-second isometric clip and 300 for each 10-second first-person clip, at
1280 by 720 RGBA. Every still must be a single 1920 by 1080 PNG. The checker
decodes PNG filters before comparing pixels and removes each previous output
before recording. Matching short clips, trailing partial frames, tiny stills,
and stills with different dimensions fail. PNG rasters must contain every row
and a complete zlib stream; Pillow otherwise silently pads some missing rows.
The bounded length check uses Pillow's PNG reader and supports standard sample
formats and Adam7 interlace. Identical pixels saved with different
PNG filters pass. The existing allowances remain 16 RGB pixels per clip frame
with a channel difference greater than 8 levels, and 16 differing channel bytes
per still.

Run both camera sets with
`PYTHON="$PWD/.venv/bin/python" CAMERA=all tools/viewer/determinism_check.py <viewer-binary> <output-directory>`.
The script requires the repository virtual environment or an explicit `PYTHON`.
The reusable checker is `tools/viewer/capture_pixels.py`; its focused checks run
with `.venv/bin/python -m pytest -q tools/viewer/test_capture_pixels.py` and need
no display or GPU. The inherited checker was reproduced accepting a matching
one-frame clip with three trailing bytes, 1 by 1 stills, and a 1 by 1 versus
2 by 1 pair, and rejecting identical decoded pixels with different PNG filters.
The repaired checker reverses those four results. These checks establish
capture completeness and pixel comparison behavior; a real viewer capture is
still needed to measure rendering determinism.

### World labels after transform propagation

World label culling now reads the propagated transform before visibility is
propagated. The label's lift away from a panel and its projected position
therefore describe the same frame. Previously, their unordered updates could
leave the Ember Flats label at different heights in a fixed capture.

The local before and after check uses main's ordinary fauna recording and the
retained 48-scientist recording from `docs/play/crowd_scale.md`, at tick 2000,
full map, 1280 by 720, with 120, 121 and 122 settled frames. The original
ordinary captures differ by up to 5,775 channel bytes; the crowd captures by
up to 8,326. With only the scheduling change, all three captures in each scene
are identical. No pixel allowance changes. The original failures, source and
binary bindings, and exact commands remain under the sibling
`thaw-crowd-scale-work/reconcile/label-order-diagnostic/` directory; the command
is `source/label-capture-phase-v2.sh SIDE BINARY` in that record's parent.
The display-free lifecycle regression moves a label's parent outside the
viewport and back. Both the label visibility and inherited visibility must
change in the same frame. The old scheduling order fails this regression;
the repaired production registration passes.
Native and WASM viewer checks pass 575 tests with four ignored, and the
existing all-camera determinism check passes. This establishes the label
ordering repair; browser first-person shader noise remains a separate issue.

### Browser replay starting tick

Add `at_tick=1200` to a browser replay URL to begin at that tick. The browser
now passes this value to the same playback startup used by native captures;
previously it ignored the query and began at the replay's first tick.
Fractional values such as `at_tick=1200.5` remain fractional. Values use f32
precision and clamp to the replay's first or last tick when outside its range.
An absent or empty value keeps the ordinary first-tick default. Malformed,
negative or nonfinite values stop startup instead of silently selecting a
different tick. A live seat still follows the observed present and cannot be
rewound with this parameter.

Camera, follow, zoom, layers, presentation pack, seat token, watch and shader
capture options retain their existing behavior. Native frame statistics stay
native-only. Display-free tests exercise the production URL argument parser
and real playback startup, including fractional starts, clamping and live
following. Actual browser rendering remains a separate runtime check.

### Paused browser shader clock

An explicit `capture_frame=0` browser query pins only the shader globals frame
number while replay playback is paused. The browser reads all decoded values:
the parameter must occur exactly once with value `0`. An absent, invalid or
duplicate value installs no override. Both playing and following the live
stream must be stopped. Loading, active playback, live following, resumed
playback and an unloaded replay retain the natural shader frame number.
Ordinary human play, including its pause screen, uses the natural clock.

Bevy prepares the normal globals uniform first. The capture override then
changes its reflected `frame_count` field and uploads the uniform before
resource flushing. The main and render engine frame counters and both shader
time fields remain unchanged. This fixes the changing noise sample used by
WebGPU first-person contact shadows without freezing engine asset ages.

The bounded causal check uses the retained 48-scientist recording at tick
2000, first person, the original Look and two 45-second waits at the actual
1280 by 577 viewport and DPR 1. Both worlds finish building, both browser
failure lists are empty, and every decoded channel byte matches. This is
one scene diagnostic, not a general quality or cache pixel-identity claim.
Original failed controls, the invalid startup attempt, corrected commands
and exact source and binary bindings remain under the sibling
`thaw-crowd-scale-work/reconcile/` directory in `render-frame-diagnostic.md`.
The display-free tests exercise query rejection, extraction through loading,
pause, resume and unload, the actual advancing live-follow clock, preservation
of actual shader time fields and engine counters, and rejection of missing or type-changed shader fields.
Strict native, WebGL2 and WebGPU viewer checks pass; native tests pass 581
checks with four ignored.

Independent review found active live following being mistaken for a pause.
The repair requires both clock modes to be stopped. Its regression executes
the actual playback advance and extraction schedules across all four flag
states and a pause resumed by live following. Restoring the old condition
fails that test. The original rejection and focused repair review are retained
in `/tmp/thaw-paused-shader-capture-review.md`; the local repair gate and
negative are in `.cache/paused-live-follow-gate.log` and
`.cache/paused-live-follow-negative.log` in the coordinator checkout.

## Camera surfaces in native motion captures

Smooth camera motion can still cross a wall. Native motion logs now include
the imported scene roots that have visible mesh descendants, their asset
paths, and their propagated world transforms. A local geometry check uses
those transforms and Blender's actual glTF importer to measure the camera
against a selected static asset:

```sh
.venv/bin/python tools/viewer/camera_surface_check.py /absolute/path/viewer.log \
  --asset thaw-viewer/assets/mesh/thaw_station.glb \
  --asset-path 'embedded://mesh/thaw_station.glb#Scene0' \
  --expected-frames 90 --out /absolute/path/station-surfaces.json
```

Use the GLB that the captured build loaded, including an override when one
was used. The report binds that GLB and the log by checksum. The default
clearance is the first-person near plane, 0.5 world units. Exit 0 means no
sample was closer than that distance and no straight segment between
consecutive samples hit a triangle; exit 1 records measured contacts; exit
2 means the check could not complete. Missing frames, roots or transforms,
and changed or moved roots are incomplete checks.
Use a new output path for each run; existing reports are preserved.

This is a sampled static-mesh diagnostic. It does not prove that a camera
starts outside a closed volume, cover curved motion between samples, check
animated geometry, or test other assets and terrain. The selected GLB must
be static and contain exactly one scene, selected as `Scene0`. Inspect the video with the report, and increase capture sampling
when a curved path could make a straight segment misleading. It is not a CI
acceptance gate while the station return path has a known clipping defect.
Camera smoothing, input behavior and the existing motion baseline are unchanged.

Independent review passes six imported hierarchy and world-transform controls
against a separate triangle oracle, 31 incomplete-input controls, three
reconstruction mutants, strict native checks and WASM compatibility. The actual
90-frame return clip retains every original RGBA byte. Its station check
correctly fails: one sample is 0.19691 world units from the mesh and two sampled
segments cross it. This validates the diagnostic, not the camera path.
Commands, original failures, immutable capture and the independent report remain
under the sibling `thaw-ego-station-path-work/` and
`thaw-camera-surface-review-evidence/` directories. The review report is
`~/Documents/scratch/thaw-camera-surface-independent-review.md`.

### Station walking sample repair

A direct four-scientist public-route probe found a sampling jump in the drawn
body path on an approach opposite the scientist's station apron position. The
sixteen midpoint samples changed one diameter contribution at once, producing
3.1276 world units of movement across 0.001 tick. Integrating the cells that
span that turn reduced the same probe to 0.0068 units; other cells retain their
ordinary midpoint sample. Independent review of the first prototype found
new 0.16 to 0.17-unit jumps when the sampling method changed on nearby
approaches. The revised estimate blends smoothly across that transition.
Regressions cover the original pole and those two nearby approaches at
shrinking time intervals, with matching four-agent, 60 Hz metadata.

The proposed body-path repair is isolated from the unaccepted camera route.
It does not change simulation positions, replay data or camera clearance.
The local investigation and retained failed camera trials are at
`~/Documents/scratch/thaw-ego-hab-clearance-work/README.md`.
Strict native checks pass 591 tests with four existing ignores. All five
unchanged native motion checks pass. Independent source review approves the
isolated repair, executes both old-kernel negatives, checks ordinary cells
against the original arithmetic, and exercises translated, interrupted,
replaced, rewound and random-seek routes. Its report is
`~/Documents/scratch/thaw-apron-plane-source-review.md`.

Packaged WebGPU and WebGL2 first-supply runs each win through actual input with
12 checks, including both cameras, manual work, all four scientists, crew
orders, reconnect, audio and the settled debrief. The command is
`tools/viewer/selfplay.py --renderer webgpu --mission first_supply
--browser-size 900x507 --enable-sound --start-click`, repeated for `webgl2`
with the source-bound package, explicit bridge and fresh verification recorded
in `~/Documents/scratch/thaw/.cache/apron-turn-browser-input-v4.sh`.
The actual canvas is 900 by 364, because this argument sets the outer window.
The original stale-verification failure and clipped crew-card failure remain
in the preceding runs. The successful consumer uses the separate scroll
repair; its source and command bindings are preserved in
`~/Documents/scratch/thaw-apron-turn-integration-work/browser-input-88-v4/`.

These checks accept the bounded walking-sample correction. They do not approve
the rejected camera route or establish complete visual quality. Physical
habitat camera contacts, first-person equipment and work framing remain open.

### Clipped crew controls in browser self-play

An October 6 narrow browser run completed manual supply work and reconnected,
then clicked Margulis below the team channel's clipped area. The viewer probe
reports window-clipped button bounds; that alone does not establish that a
scroll parent's contents are clickable. The failed card occupied y=247..290
while its channel occupied y=148..238. The requested outer window was 900 by
507; its actual canvas was 900 by 364.

Browser crew selection now finds the granted scientist by its `crew:N` control
identity, intersects its bounds with the displayed team channel, and uses real
wheel input over that channel when the card is above or below it. It clicks
only the stable visible intersection and retains the existing single-receipt
and selected-scientist checks. It adds no API command or receipt fallback.
Three focused regressions cover scrolling down, scrolling back up, disabled
cards and mismatched identities. The viewport follow-up below brings the
complete runner suite to 18 passing tests.

The original failure and read-only click diagnostics remain under
`~/Documents/scratch/thaw-apron-turn-integration-work/browser-input-88-v2/`
and `browser-input-88-v3/`. The repair's actual-input rerun is at
`browser-input-88-v4/`. WebGPU and WebGL2 each win with 12 checks, including
all four scientists, both crew orders, reconnect, audio and the settled
debrief. Each uses 17 real clicks and three wheel inputs. A runtime old-consumer
control fails the real clipped-card regression; its original name-only method
clicks the hidden card without scrolling. The command and consumer hashes are
preserved with the run.

The first review attempt reached the session's agent thread limit. A subsequent
fresh independent review approved the unchanged consumer after the viewport
follow-up below. The repair does not certify general ancestor clipping in the
viewer's control probe.

### Actual browser viewport dimensions

Chrome's outer window includes decoration height. One settled 900 by 594
window produced a 900 by 451 canvas; the earlier 900 by 507 window produced
900 by 364. An initial `about:blank` reading before Chrome settled differed
from the later production page, so compensating with an assumed decoration
height is unreliable.

The browser runner now sets the requested page viewport through CDP before
loading the viewer, at a device scale of one, and checks the viewer's actual
viewport before the first game command and after reconnect. `--browser-size`
therefore specifies the game viewport. A focused regression rejects both
observed wrong dimensions and a missing report. The actual commander rerun
with this consumer is under `browser-input-88-v5/` in the walking repair's
evidence directory. WebGPU and WebGL2 each win all 12 checks, with actual
900 by 507 ready and debrief captures and matching initial/reconnect viewport
reports. Both source-bound runs use the same frozen viewer package as the
earlier input checks; the later CLI help edit only clarifies the dimension
description.
Earlier wins retain their original 900 by 364 dimensions.

Fresh independent review approved the exact consumer at
`a65c850916e4725d0d0538cceaf59d81ab0700a5`. It reran all 18 runner checks and
eight live-session checks, reproduced the old hidden-card click, and exercised
scrolling both directions, wrong identities, disabled controls, no click at
the retry deadline, viewport setup order and wrong reported dimensions.
Fresh commander missions won through actual browser input: WebGPU at 900 by
364 used 17 clicks and three wheel inputs; WebGL2 at 900 by 507 used 17 clicks.
Both passed all 12 checks including crew selection, orders, reconnect, audio
and debrief. Two bridge tests skipped for a missing private binary and are not
counted as passes.

The [durable review record](https://github.com/jeffreykentjr/thaw-full/pull/719)
includes the report and reproduction commands. Raw runs and the report are
under `/run/user/1000/thaw-crew-scroll-current-review/`; this temporary location
was required after the host filesystem became read-only. The repair is merged
and main's full CI passes.

## First-person capture readiness

The opt-in player UI probe reports `ego_geometry_ready` after open-ground and
zone geometry are constructed for the current replay generation, visible meshes
and material textures are available, observed structure scenes settle and render
pipelines compile. A lost dependency or replaced scene requires three new
complete frames. Zone geometry does not substitute for open-ground construction.
The observer runs on native and browser viewers without altering the clock.

The explicit creator signal run on the previous viewer delivered look, go and
help, then stopped because that readiness field was absent. These partial inputs
are retained failures. A subsequent native run completed all six signals,
both-camera cancellation and reconnect. Independent review then rejected the
observer's acceptance of missing thermal textures and bare meshes. The repair
checks the base material and all five terrain extension image bindings explicitly;
each missing binding or material restarts the three-frame wait. The generic
extended-material dependency visitor does not enumerate those image bindings.
Fresh independent source and runtime review accepts matching native, WebGPU
and WebGL2 repeats: each delivers all six signals, cancels drafts in both cameras
and reconnects with the same session and advancing clock. All forty-five full
screenshots and raw action/receipt/UI records were independently checked. Earlier
WebGL2 readiness and active-browser reconnect failures remain preserved.
Capture-only `THAW_READY_WAIT` logs identify changing construction, asset and
pipeline waiting states. The narrow WebGL2 exception requires Bevy's complete
default sparse-update compute descriptor, actual device storage limits below
three and an existing empty job queue. Excluded entries cannot establish a
nonempty pipeline cache; every other queued, creating or failed entry blocks.

This flag checks construction and asset availability; a stored empty mesh can
pass it. Pipeline extraction observes the preceding processed render cache,
so the three-frame guard does not establish zero-latency arbitrary late pipeline
insertion or device recovery. It does not establish nonempty rendered pixels,
physical contact, polished art or an unoccluded camera view. Normal-speed
listening and canonical mission acceptance remain open.

## Held async terrain composition

The renderer continuation connects the capture probe to actual completed ground
and publicly known zone installation, including valid empty constructor layers.
A missing installed slot, stale key, wrong material, removed mesh, hidden required
layer or replaced scene restarts settling. Readiness runs before the same-frame
player probe and retains the existing explicit thermal image checks. Capture
and geometry availability checks include the base texture and all five terrain
extension images, since the generic extended-material visitor omits them.

This composed source needs new independent review and actual renderer evidence.
The accepted creator-signal runs above remain bound to their earlier source.
Historical supply-radio and terrain/movie records are preserved in Git and the
external merge-stage evidence; they do not establish current canonical mission
or listening acceptance. The canonical supply config currently offers no player
pings. Performance measurements, physical art and complete audible chronology
remain separate gates in the production course.
