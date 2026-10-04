# Check play without a human tester

Use three layers before asking a person to test:

1. `scripts/play_worlds.sh --verify` proves each curated mission has a legal
   initial-state win, repeats it, and replays the exact action schedule.
2. The viewer and bridge tests check keyboard routing, offers, grants, orders,
   receipts, and reconnect behavior. These run in CI.
3. `tools/viewer/selfplay.py` opens a real viewer on a fresh live mission,
   sends keyboard and mouse input, and checks the resulting observations and
   mission outcome. It does not submit commands directly to the bridge or sim.

## Run the UI loop

After building and verifying the collection:

```sh
.venv/bin/python tools/viewer/selfplay.py --renderer native
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission field_emergency
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission changing_habitat
.venv/bin/python tools/viewer/selfplay.py --renderer native --mission reconnect_expedition
.venv/bin/python tools/viewer/selfplay.py --renderer webgpu --web-dist thaw-viewer/dist
.venv/bin/python tools/viewer/selfplay.py --renderer webgl2 --web-dist thaw-viewer/dist
```

Native input sends X11 keyboard events to the owned viewer client on its
own headless Mutter/Xwayland display. XTEST is used for optional mouse input.
Native attempts in one checkout serialize ownership of that display; concurrent
Mutter sessions on this machine can otherwise lose focus or return black frames.
It never sends keys or clicks to the owner's desktop. Install Mutter, Xwayland, libX11,
and libXtst for that path. Browser input uses Chrome DevTools; install Chromium
and `websocket-client` in the repository virtual environment. The browser must
support the chosen renderer. The native binary defaults to
`thaw-viewer/target/release/thaw-viewer`, and the bridge to
`target/debug/thaw-bridge`. Override either with `--viewer-binary` or
`--bridge-binary`; `THAW_SIM_BINARY` selects the simulator.

Add `--start-click` to a browser run to exercise the visible Start button
instead of Enter. Native verification uses keyboard input; XTEST clicks on the
isolated headless desktop are unreliable here and are not counted as passed.
Selfplay enables `--seat-ui-probe` (browser `?ui_probe=1`), a read-only log
of currently visible action buttons and menu rows, their enabled state, and
computed click bounds. The native loop selects labels with their actual
keyboard shortcuts; the browser loop clicks the rendered buttons.
Missing, disabled, or ambiguous choices fail. The probe also reports the
current camera and visible debrief, so those checks wait for the viewer rather
than treating a host receipt as display evidence. It contains no world state
and does not send commands. It is off in normal play.

Each attempt gets a unique directory under `target/ui-selfplay/`, containing
ready, travel, delivery, reconnect, and debrief screenshots; the granted seat
capture; exact action records; and a result listing the checks passed. Failures
exit nonzero and retain a failure screenshot and records. Private launcher
logs containing bearer routes are deleted after cleanup.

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
