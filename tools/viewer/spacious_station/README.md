# Optional spacious station

This raw development candidate separates the habitat, utilities, storage,
communications, two huts and four work bays. It is optional, retains authored
scale and does not replace the bundled compact camp or curated missions.
The GLB comes from `build_station_kit.py --layout spacious`; its original
export, preliminary rejected claim and measurements remain in the external
development record described by [the blockout](../../../docs/play/spacious_station_blockout.md).
Surfaces, camera framing and listening acceptance are still open.

Compose it with the retained physical machinery and repel sounds:

```
.venv/bin/python tools/viewer/spacious_station/stage.py --out-dir /tmp/spacious-pack
```

Pass `/tmp/spacious-pack/pack.json` to the viewer's `--presentation-pack`
option or a capture producer's matching option. Its existing native and browser
stager binds the actual GLB and six OGG files and serves the same inputs.
This command makes no paid requests. It refuses an existing output directory.

A separate rear-pad candidate keeps the same task hardware and moves each
standing pad behind the bench. Its loaded `fx_service_approach_0` through
`fx_service_approach_3` markers identify exterior work stances. Select it
explicitly:

```
.venv/bin/python tools/viewer/spacious_station/stage.py --rear-service-pads --out-dir /tmp/rear-pad-pack
```

For this candidate, the body and eye share the cleared exterior stance.
First person acquires the owned destination facing during an observed move to
a known camp, then the measured task assembly during work, while retaining the
existing turn limits and field of view. Final
visible crew placements receive a bounded separation correction whose segments
must clear the loaded decks and walls. Hidden, partial, moved or duplicate
approach markers cannot silently select the older stance. The original pack
and compact camp retain their existing behavior.

Use the separate spacious world prototypes, whose resource sites lie outside
the enlarged compound. The original small missions have nearby resources
around the candidate's outbuildings and remain paired with the compact camp.

The runtime consumes loaded scene meshes and named anchors together. The ten
module labels identify ownership; measured triangles provide occupied solids
and walkable low pads, and measured module bounds provide ground wear. Each
`fx_service_contact_0` through `fx_service_contact_3` identifies a bay: its
work target is selected on an actual visible, outward-facing hardware triangle,
rather than treating an empty node between ports as a surface. Distinct crew
approaches, first-person clearance, action effects and causal replay prefixes
use that loaded snapshot. Missing assets, hidden hierarchy, changed anchors or
unseen camp state cannot publish usable work targets. Future layouts need the
same ownership and anchor contract; this candidate is not a generic collision
mesh importer.

Process pulses use private material copies belonging to the validated window
meshes. Another instance sharing the original material, or copying a private
handle, cannot receive subsequent camp pulses. Known-camp capture readiness
requires the current loaded meshes and contacts, including their material and
image bindings; an unloaded or invalid optional camp cannot settle silently.
The compact default retains its existing material and readiness behavior.

Loaded compounds follow bounded safe paths from their own bay to public camp
routes. Approaches stay outside measured low-deck skirts, whose support can
otherwise appear abruptly above neighboring terrain. Local loaded vertices
provide bounded corner detours. Each segment is checked against the actual
occupied mesh triangles;
an unconnectable path holds its last certified point or its validated owned
bay. Historical placement uses fixed causal samples, and a raised pad's edge
uses the camera's existing ground easing. Unseen camp geometry cannot change
the body or eye. The [small recorded Rust fixtures](../../../thaw-viewer/tests/station_fixtures/README.md)
exercise approaches, work, delivery, controlled cancellation and departure
without replacing the compact station's original placement path. These are
headless engineering controls; installed whole-pose, live-camera and art
acceptance remain open.

An explicit wider-ice derivative adds four closed, two-centimeter floors at
the original exterior approaches. It retains the rich station's original
geometry, materials, contact locators and approach transforms. Select it with:

```
.venv/bin/python tools/viewer/spacious_station/stage.py --stable-aprons --out-dir /tmp/stable-apron-pack
```

The new floors have actual downward-facing undersides at the station datum;
the existing foundation sampler grades primary terrain beneath those outlines.
Loaded horizontal floor triangles within five centimeters of the datum provide
standing support without becoming route obstacles. Raised or sloping decks
retain their clearance checks. Selection is optional and cannot be combined
with `--rear-service-pads`. Native loaded-scene checks and rendered validation
are pending. Soles, posed hands, tool contact and work-camera acceptance remain
open. The [authoring record](../../../docs/play/stable_station_aprons.md)
records the derivative and its limits.

An explicit higher-console derivative starts from the stable apron station.
It raises all six connected parts and the owned contact marker in each bay by
5.05 units, adding closed textured uprights, a header and diagonal braces from
the real apron to the measured shell underside. Idle approaches stay unchanged:

```
.venv/bin/python tools/viewer/spacious_station/stage.py --raised-consoles --out-dir /tmp/raised-console-pack
```

This choice is mutually exclusive with the two earlier station selections.
The original assets and default remain available. Its
[authoring record](../../../docs/play/raised_station_consoles.md) describes the
geometry and refusal controls. All 203 registered tests and 285 independent
review checks pass. Actual silent Process captures reach the faces in follow
view, but full-map body growth breaks reach; soles penetrate the aprons and the
close engineer is cropped. Camera-independent body placement, soles, palms,
tools, first-person framing and art acceptance remain open.

The earlier rendered candidate cropped the equipment housing and left peers
too close. Those failures remain preserved. The rear-pad continuation passes
the original recorded root and eye continuity controls, a final root-gap
control and upper housing projection checks; controlled owner
permutations are distinct from the genuine scientist-zero chronology.
Installed terrain, soles, hands, tool contact and camera transitions still
require rendered validation. The source recordings use 60 ticks per simulated
second. A selected replay speed of 30 ticks per wall second is half-speed;
video frame rate is a separate choice.

Complete-history runtime captures still reject the rear-pad first-person
framing. Three separate raw geometry controls are included under `candidate`:
`work-assembly-pack.json` moves only exterior approach markers farther out;
`front-console-pack.json` adds a five-unit cantilever console;
`front-console-six-pack.json` adds a six-unit console. The original bench data,
rear-pad pack, compact camp, arm lengths, field of view and frame/contact
limits remain unchanged. Added consoles use formed panels and raised braces
connected to the original body, with actual face contact locators and no
near-eye floor supports. These explicit pack declarations are candidates,
not selected by the standard staging command.

The farther marker and five-unit console preserve physical reach failures.
The six-unit console passes all 13 actual equipment part projections and real
face contact controls at 240/270 for all four bay identities in the original ice
history and this one rear-pad station kit. This does not cover the three
separately authored ice, geothermal and living station layouts. It uses actual
owned vertices rather than a bounding box that invents near-floor corners,
and the actual propagated camera/aspect. Only scientist zero is genuine
recorded work; the other identities are controlled permutations. Installed
support, full posed wrists/body, rendered framing, real-input missions and art
acceptance remain open. CPU contactpoint checks do not certify those gates.

For a local diagnostic clip, set `THAW_CAPTURE_GEOMETRY` to a fresh JSON path.
The first admitted motion sample exports the actual visible primary terrain,
owned station meshes and visible crew CPU mesh buffers, including current
skin joints, weights and inverse bind poses. Rigid attachments retain their
propagated world transforms. The complete serialized byte count is checked
before creating the file; incomplete geometry or an exceeded cap rejects the
dump. The default cap is 32 MiB. An explicit local
`THAW_CAPTURE_GEOMETRY_MAX_MIB=64` selects 64 MiB: complete three-world CPU
budget samples required 32,339,702, 44,640,838 and 43,625,893 bytes, so the latter
two exceeded the original cap. Those failures remain preserved. These size
samples use constructor geometry and static crew; they do not establish a
rendered pose. This supports full posed-mesh comparison against installed triangles;
it does not measure device memory, raster depth or certify sole contact.

An explicit offline field finish refines an already textured optional station.
It retains all original construction data and rebinds only the named habitat,
cabinet, receiver, fitting and console-rail surfaces to private coating maps:

```
.venv/bin/python -B tools/viewer/spacious_station/surfaces.py \
  --source /path/to/formed-station.glb --out /path/to/field-station.glb
```

This adds restrained reflection variation and shallow paint or brushed relief,
with wear guided by existing recesses. It refuses repeated finishing and
incompatible ownership, images or frames. It changes no geometry, contacts,
support or approach markers. The generated GLB can be selected through a fresh
optional pack declaration; staging and the bundled default remain unchanged.
See the [material record](../../../docs/play/station_construction_surfaces.md#physical-field-hardware-finish)
for actual input measurements and the outstanding rendered review.
