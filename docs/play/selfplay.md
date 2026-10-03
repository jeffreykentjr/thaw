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
.venv/bin/python tools/viewer/selfplay.py --renderer webgpu --web-dist thaw-viewer/dist
.venv/bin/python tools/viewer/selfplay.py --renderer webgl2 --web-dist thaw-viewer/dist
```

Native input uses XTEST on its own headless Mutter/Xwayland display. It never
sends keys or clicks to the owner's desktop. Install Mutter, Xwayland, libX11,
and libXtst for that path. Browser input uses Chrome DevTools; install Chromium
and `websocket-client` in the repository virtual environment. The browser must
support the chosen renderer. The native binary defaults to
`thaw-viewer/target/release/thaw-viewer`, and the bridge to
`target/debug/thaw-bridge`. Override either with `--viewer-binary` or
`--bridge-binary`; `THAW_SIM_BINARY` selects the simulator.

Add `--start-click` to exercise the visible Start button instead of Enter.
Each attempt gets a unique directory under `target/ui-selfplay/`, containing
ready, travel, delivery, reconnect, and debrief screenshots; the granted seat
capture; exact action records; and a result listing the checks passed. Failures
exit nonzero and retain a failure screenshot and records. Private launcher
logs containing bearer routes are deleted after cleanup.

## What it checks

The introduction run starts the clock, travels in first person, gathers ore,
returns in isometric view, processes a heat cell, deposits it, and checks the
changed mission progress. It switches scientists, assigns power and biofilter
orders, reloads or restarts the viewer while the clock runs, and requires a
mission win. The emergency run performs the heat supply chain and repels the
arriving leviathan through the same keyboard surface.

A receipt alone is insufficient: the runner waits for arrival, cargo, delivered
goals, and the debrief. It fails on missing or rejected receipts and missing
world effects. Screenshots need inspection for visual problems; a successful
script is not evidence of enjoyable pacing or novice comprehension.

The current loop covers these two curated missions and the exercised controls.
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

The native introduction run subsequently completed all six UI checks and won
from its original configuration. The real GPU runs and their commands are
recorded in the [delivery pull request](https://github.com/jeffreykentjr/thaw-full/pull/647).
Rendered checks require a graphics-capable machine and currently run locally;
CI exercises the input and bridge regressions without a rendering display.
