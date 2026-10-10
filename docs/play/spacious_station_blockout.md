# Spacious station blockout

October 9, 2026. The coordinator is continuing the owner-reviewed camp
composition. An optional raw authored kit separates the habitat, two huts,
storage, communications and utilities around an open southwest service court.
Four waist-height service bays provide individual work areas. This is a
geometry checkpoint, not an installed or accepted station.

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

## Next runtime work, owned by the coordinator

- Consume the loaded layout for ground wear, camera solids, station effect
  anchors, distinct crew positions and actual service targets together.
- Check installed ground, all four scientists, nearby routes and camera-safe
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
