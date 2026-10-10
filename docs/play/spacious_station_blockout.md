# Spacious station blockout

October 9, 2026. The coordinator is continuing the owner-reviewed camp
composition. An optional raw authored kit separates the habitat, two huts,
storage, communications and utilities around an open southwest service court.
Four waist-height service bays provide individual work areas. This is a
raw geometry checkpoint. The optional [runtime candidate](../../tools/viewer/spacious_station/README.md)
now consumes the actual loaded surfaces and anchors for ground wear, standing
pads, separate crew approaches, service effects and camera clearance. Headless
loading and failure controls pass; actual-input camera, browser and visual
acceptance remain open.

Build it without replacing the bundled asset:

```
blender -b -t 2 --python tools/viewer/build_station_kit.py -- \
  --layout spacious --output /path/to/review/spacious-raw.glb
```

The command without arguments retains the previous layout and output path.
The current layout exports the same scene description as the earlier builder.
The paired raw files are not byte-identical: Blender changed a few generated
UV coordinates, tiny vertex coordinates and triangulation indices between
processes. A preliminary independent check caught the initial overstatement
that all exported positions were identical; its original evidence is retained. The bundled GLB is untouched; no deterministic export or runtime
pixel-equivalence claim follows from this authoring check.

The loaded spacious GLB contains four named service-contact anchors, each at
7.5 units above local ground, or 6.8 above its 0.7-unit pad; the closest pair is 30.02 units apart. Geometry names
identify each module for layout inspection. Preserve actual module scale when
surfacing this candidate; the existing whole-station footprint normalization
would shrink the expanded compound back into a crowded one.

The external development record is
`thaw-restart-evidence/spacious-station-blockout/`, beside the healthy checkout.
It retains builder commands, original and candidate GLBs, exported differences,
loaded geometry measurements and a plan view. The first unlabelled prototype
is preserved. The finite Blender services exited successfully with no remaining
control group. They completed before per-process identity sampling; no complete
thread-affinity history is claimed.

## Separate camp compositions and exterior approaches

Three optional compositions spread the same full-size modules and four work
areas across a broad ice workfront, a geothermal camp with utilities on one
flank, and a living-world camp with work areas on both sides of the habitat:

```
blender -b -t 2 --python tools/viewer/build_station_kit.py -- \
  --layout spacious-ice --rear-service-pads --output /path/to/review/ice.glb
```

Use `spacious-geothermal` or `spacious-living` for the other two compositions.
These are geometry candidates for the matching optional worlds, not automatic
selections in a playable level. The existing `current` and `spacious` options
retain their layouts. No whole-compound footprint normalization should shrink
these candidates.

The separate `--rear-service-pads` option moves each low service pad five
units behind its old center, under the bench. It leaves the bench, display,
opaque contact faces and effect anchors unchanged. Four new named
`fx_service_approach_<slot>` locators sit two units outside the actual exported
pad front edges. The locators have local height zero; they do not provide a
standing height or prove installed-terrain support. A viewer consumer must
certify the actual approach and ground, keep the body and eye together, and
frame the measured task assembly. The option also works with `spacious` and
is refused with `current`.

The bounded development record is
`thaw-restart-evidence/station-layout-variety/generate01/`. Eight actual Blender
exports and the invalid-option refusal complete. Indexed Scene0 measurements
find 11,194 triangles per candidate, unchanged bench/contact geometry, and
minimum service-anchor separation of 47.43, 49.24 and 55 units in the three
compositions, versus 30.02 in the earlier spacious layout. Oriented triangle
multisets of both legacy-layout controls match within 0.00003 units; their
maximum coordinate differences are below 0.000001. Export bytes and UVs need
not match. The initial triangle-row comparison failed because export ordering
changed; its script and failure remain preserved. These measurements establish
authored geometry only. Terrain, routes, full soles, suit/tool contact, actual
input, native/browser rendering, materials and visual acceptance remain open.

## Inspection timing and rendered comparisons

Six static full and follow views at tick 200 compare the new layouts in
`thaw-restart-evidence/station-layout-variety/render01/index.html`. The retained
older viewer ignores the new approach locators, so these views do not include
the joint body and camera repair. Ice and living camp views expose buildings
and pads overlapping terrain. The suit surface and station materials remain
unfinished. These are rejected placement and art checkpoints, with the actual
commands, images and completed finite-job cleanup retained.

The earlier full-mission and sound pages called a selected 30 ticks per second
normal speed. Actual recorded observations advance simulation time at 60 ticks
per second, so those sessions advance simulation time at half speed; the
12-tick engineering sessions advance at one-fifth speed. The source movies and
original records remain unchanged. The consolidated owner page corrects their
labels and links the observed clock samples in
`thaw-restart-evidence/presentation-owner-review/recorded-clock-audit.json`.
These paced sessions do not establish normal-speed flow. New flow captures
must match the source simulation clock and keep video frame rate separate.

## Remaining runtime work, owned by the coordinator

- Inspect the composed loaded layout for ground wear, camera solids, station
  effects, distinct crew positions and actual service targets together.
- Check rendered ground, all four scientists, nearby routes and camera-safe
  approach/work/recovery. The existing small canonical maps may need a more
  compact layout; do not move their resource sites or rewrite witnesses to fit
  an enlarged compound.
- Connect three optional spacious worlds with visibly different landforms,
  worksite placement and routes. Prove legal initial-state wins and exact replay.
- Author panel, fabric, rubber and metal surfaces after the composed blockout
  reads in all cameras. Inspect at full size and 900 pixels against the art bible.

The source remains a draft until fresh independent review and green CI. Actual
native and browser input, contact, privacy, terrain, motion, camera-return and
visual review are required before the candidate becomes a production station.

## Optional world prototypes

Generate separate configurations without rewriting the curated missions:

```
.venv/bin/python tools/worlds/spacious_worlds.py --out-dir /path/to/review/worlds
```

The ice excavation retains the supply loop on an open shelf; the geothermal
workcamp retains the emergency but moves resources out of camp onto thawed
working ground; the living basin retains finite shared food and two fauna diets
on overgrown terrain. Sites are farther apart and outside the candidate camp.
These are actual initial-terrain and geometry changes, with the original goals
and legal command vocabulary retained. They are not admitted by the curated
launcher and do not yet establish distinct installed world art. Original-state
legal runs win on all three prototypes at tick 2400. Separate repeats match
their offered-command schedules and results, and exact recorded replay passes
using the frozen Bevy 0.19 debug simulator. These are free controller runs,
not keyboard play or performance measurements. The external development record
retains the configurations, commands and complete replay journals. Integrated
layout, camera and actual-input captures remain required before adding these
prototypes to a playable collection.

### Distinct route compositions

The optional route composition goes beyond widening the original basin:

```
.venv/bin/python tools/worlds/spacious_worlds.py --distinct-routes \
  --out-dir /path/to/review/distinct-worlds
```

The ice shelf has one camp exit and a linked cutting loop. The geothermal
workcamp has two separated approaches into connected vent and cold-storage
loops. The living valley has two banks and successive crossings toward a
distant valley head. Zone and resource identities remain attached to their
original mission settings; only site positions, names and route connections
change from the spacious prototypes. Goals, timing, crew, fauna, hazards and
all other settings are unchanged. Without `--distinct-routes`, the earlier
prototype output remains unchanged.

All three distinct compositions pass original-state legal wins, independent
repeat schedules/results and exact recorded replay at tick 2400 using the
same frozen Bevy 0.19 debug simulator. The development record is
`thaw-restart-evidence/distinct-world-compositions/`, beside the healthy
checkout. It contains the actual configurations, controller, complete journals,
results and source binding. These checks establish playable route compositions,
not distinct installed landform art or human playtests. Actual terrain relief,
grouped growth, worksite surfaces and full/follow/eye inspection remain required.
