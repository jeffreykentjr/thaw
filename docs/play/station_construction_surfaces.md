# Optional station construction surfaces

October 10, 2026. The coordinator owns this optional material checkpoint.
Panel joints, recessed fittings, steel tread and restrained brushed relief
give the existing station parts construction detail without changing their
shape or replacing the bundled asset.

The recipe also covers the optional front-console control faces, formed shells
and cantilever rails. Earlier finishing skipped these three material names,
leaving the workface untextured even when the rest of the camp had construction
maps. Faces and shells use the panel finish; rails use brushed metal. Original
pigments, contacts and indexed geometry remain unchanged. The actual six-console
kit still needs composed renderer inspection and owner art approval.

Finish an untextured raw station builder export:

```
.venv/bin/python tools/viewer/station_surfaces.py \
  /path/to/review/ice-raw.glb /path/to/review/ice-surfaced.glb
```

The input must be a rigid, indexed, single-buffer raw station scene with the
builder's material names. The tool refuses skins, animations, existing textures,
shared mesh instances, morphs and unsupported extensions. It preserves the
original scene hierarchy, ownership, transforms, locators and indexed position
and normal values. Selected triangle corners are duplicated to add charts and
tangents; original vertex and triangle identifiers are not an output contract.
No palette-collapse material pass should precede this command.

Existing role pigments multiply the neutral construction texture. The maps
contain physical relief and roughness, with white ambient occlusion and no
baked illumination. A tile represents 0.6 by 0.3 meters for panels, 0.4 meters
for deck tread and 0.2 meters for brushed finishes; the builder's scale is ten
viewer units per meter. Half-shells use longitudinal and arc charts; their
metric density assumes uniform radial scale, as in the actual builder outputs.
Existing cylinder and box charts retain continuity at their typical physical density;
curved caps can differ. This is not a universal metric unwrap for arbitrary
geometry, and the original cylinder/cap chart seams remain. The continuous
communication-dish finish requires the spacious builder's named
`communications_` ownership. Unnamed legacy exports lack that role distinction
and retain the shared ivory panel treatment. Texture sizes are limited to
128, 256 or 512 pixels; input and output caps are 64 and 128 MiB, with at most
20,000 charted triangles.

The development record is
`thaw-restart-evidence/station-surface-construction/`. Its `index.html` compares
raw geometry, the rejected first pass and repaired charts with identical full
and follow cameras across the three optional camp layouts. `surface04/` holds
the actual command, executed source, three outputs and indexed checks:
11,194 triangles per scene, including 7,528 charted triangles, exact position
and normal values, unchanged nodes and locators, and finite nondegenerate
charts and tangent frames. Its finite render job completed with all sampled
process identities gone and its control group absent.

The first planar charts exposed seams on curved surfaces and remain preserved.
A later half-shell attempt collapsed end-cap charts; the invalid output is
retained and was never rendered or accepted. The current tool refuses collapsed
charts before writing an output. The dedicated tests also cover transformed
geometry, chart continuity, end caps, material channels and unsupported inputs.

Whole-scene inspection at full resolution and 900 pixels still rejects camp
placement and art. Ice and living-world huts intersect terrain, crew surfaces
remain unfinished, and these captures use the retained older viewer without
the joint approach repair. This checkpoint does not prove first-person framing,
body clearance, normal-speed input flow, browser parity or owner art approval.
The next work is installed placement and composed camera inspection with the
repaired runtime, followed by richer authored equipment and crew detail.

## Habitat paint and opaque doors

October 11, 2026. The optional recipe now finishes `hab dome teal` and
`door charcoal`, which earlier passes left without construction maps. The dome
keeps its existing physical ribs and continuous authored charts. Its coating
adds shallow paint application relief and roughness variation, with neutral
albedo multiplication between 0.985 and 1.0. Doors use the existing recessed
panel treatment. Original pigments, geometry, normals, ownership and contacts
remain unchanged; snow, windows and existing structural seams retain their
original surfaces.

The small local candidate is
`thaw-restart-evidence/station-habitat-material-finish/candidate/pack.json`.
Reproduce it with the original repository environment:

```
.venv/bin/python -B /path/to/thaw-restart-evidence/station-habitat-material-finish/build_candidate.py
```

That retained script finishes the actual untextured ice station from
`station-layout-variety/generate01/ice.glb` at 128 pixels, then imports only
the new door and coating dependencies into the current raised-console station.
It requires exact indexed positions and normals for each transferred part.
The 3,082,248-byte candidate contains 15,994 triangles, with all original nodes,
scenes, indexed positions and normals preserved. Existing finished materials
and their embedded data remain unchanged. The compact raw six-console kit is
different geometry and layout; it cannot stand in for this ice source.

All 152 tests at the material checkpoint in the registered procedural-surface suite pass, including the
actual raw station's chart areas, tangent frames, unchanged indexed geometry,
ownership, contacts and excluded surfaces. No Blender, GPU render or browser
build ran for that checkpoint. Later native comparisons used the original public
journal, body pack, paused ticks, Free camera controls and unedited client
captures. Both actual camera poses and viewports matched the original views.
Mean absolute channel changes were only 0.0215 and 0.0382 out of 255: the finish
was visually subtle, and the habitat remained blocky with plain equipment.
`thaw-restart-evidence/station-habitat-material-render01/review.html` links the
original images and coordinator receipt. Habitat form, whole material appearance,
browser comparison and owner art approval remain open.

## Formed habitat panels and equipment

October 11, 2026. An explicit offline NumPy recipe replaces the habitat's coarse
teal hemisphere with closed curved construction panels. It measures the loaded
rib chains instead of assuming their layout: this station has twelve meridians,
sixty sloping rib pieces and forty-eight pieces in two latitude rows. Thirty-six
plates have smooth interiors, recessed hard edges and a closed crown beneath
the existing snow and cap. Original ribs, crown fittings, snow and node
transforms stay unchanged. The panels stay inside the original hemisphere's
axis bounds; this derivative changes its surface geometry and normals.

Each service cabinet gains a recessed rear maintenance door, side ventilation,
hinges and a latch. The receiver above it gains a sloped hood and two pressure
rims with captive closed dust covers. These additions face the original Free
inspection views, where the equipment's rear and side had been flat. Existing
cream, teal, charcoal and steel materials are reused without palette changes.
The cabinet's front, bevels and full underside remain exact; the original
receiver body, underside and mounting geometry are retained. Console workfaces,
rails, mounts, support legs, aprons, contacts and approach anchors do not move.
All other indexed geometry, nodes, scenes, materials and embedded data remain
unchanged. This does not repair the existing crew pose or station placement.

Generate an optional station from the committed raised-console input:

```
.venv/bin/python -B tools/viewer/spacious_station/formed.py \
  --source tools/viewer/spacious_station/candidate/assets/mesh/station-ice-raised-console-aprons.glb \
  --out /path/to/review/formed-station.glb
```

The tool accepts an explicit rigid, single-buffer station with the actual part
ownership, complete finite affine frames, translated target parts, original
construction materials and measured rib rows. Frame-tube endpoints must fit
the hemisphere at the builder's quarter-unit offset, and each meridian must
span the five connected authored height intervals. Maintenance-face corners
must exactly match the replacement perimeter. It refuses repeated forming,
rigs, shared meshes, scaled target frames and incompatible parts. It does not select or replace an
asset by default. Input and output limits are 8 and 16 MiB, and the station must
stay below 20,000 triangles. This is a small CPU command with no Blender,
downloads, GPU or renderer changes.

The local textured candidate is
`thaw-restart-evidence/station-formed-construction01/candidate/pack.json`.
It uses the exact earlier optional habitat-paint station as its input, retaining
the 128-pixel construction maps. Run the same command with `--source` pointing
to `station-habitat-material-finish/candidate/assets/mesh/station.glb` and
`--out` pointing to `station-formed-construction01/candidate/assets/mesh/station.glb`
inside that evidence root. The result is 3,733,272 bytes and 19,832 triangles;
the committed-input derivative is 3,587,988 bytes at the same triangle count.

All 173 registered procedural-surface tests pass in under three seconds. The
new controls check exact retained geometry and materials, actual owned
workfaces, contact clearance, closed welded shells, outward winding for each
connected shell, smooth interiors and hard joints, nondegenerate UVs, unit
normals and tangent frames. One initial hood had inverted winding; the
per-shell control detected it and the source was corrected before generation.
Fresh review then found three accepted incompatible inputs: a shifted rear-face
outline could leave an open cabinet, a nonfinite translation could be retained,
and a complete but detached rib frame could be accepted. The recipe now refuses
those cases, with registered closed-input perimeter, full-transform and
radial/height fit controls. The exact valid input still regenerates the original
candidate byte for byte. Fresh source review and green CI remain required.

The paired native diagnostic completed with both actual camera and actor pixel
differences zero, unchanged original public observations and matched viewports.
The coordinator inspected both unedited captures: cabinet couplings and vents
are clearer and the dome is smoother, but art is not accepted. Original ribs,
crown, snow, crew poses and equipment placement remain unchanged. The local
`thaw-restart-evidence/station-formed-construction-render01/review.html` links
the complete original before/after PNGs and coordinator receipt. Browser
comparison, motion, body/tool contact and owner art acceptance remain open;
the original material-only comparison images stay untouched.

## Physical field hardware finish

October 11, 2026. A separate offline refinement gives selected habitat and
service hardware restrained coating variation. It composes the existing maps
rather than replacing the construction relief. Paint application and shallow
paint grain vary reflection; existing recessed seats and panel boundaries gain
small, duller wear fields. Steel fittings and console rails retain their metal
response with a quieter brushed finish. Color receives only a neutral multiplier.
There are no albedo speckles, new markings, baked lights or added geometry.

Run it on an already textured optional station with its original named owners:

```
.venv/bin/python -B tools/viewer/spacious_station/surfaces.py \
  --source /path/to/formed-station.glb --out /path/to/field-station.glb
```

The command refuses existing outputs, repeated finishing, missing visible owners,
shared target mesh ownership anywhere in the retained document, unsupported
material bindings, invalid tangent frames, collapsed charts, animated geometry
and external selected images. Existing
charts repeat at their original construction scale; this is a coating refinement,
not a new unwrap or a unique weather atlas. Curved cap density limits from the
original recipe still apply. Paint grain and brushed relief amplitudes are
20 and 10 micrometers respectively in that recipe's tile convention. The input
and output caps are 16 and 24 MiB, maps remain 128, 256 or 512 pixels, and selected
geometry has a 20,000-triangle cap.

The small explicit candidate is
`thaw-restart-evidence/station-field-material-detail01/candidate/pack.json`.
It consumes the actual formed station from `station-formed-construction01`,
not the earlier coarse textured habitat. The local `candidate-result.json`
records the input and output identities, byte retention and channel changes;
`verify.py` repeats the checks. The 3,789,308-byte output retains all 19,832
triangles, 2,033 accessors and 296 nodes. It appends five private materials and
15 embedded images for 22 selected meshes. All 261 other meshes and every
original material, image and binary byte remain unchanged. Pigments, UV charts,
active workfaces, support, approaches and hierarchy remain unchanged. Across
those five materials, maximum base-color changes are one to three byte levels,
normal changes are one byte level, and roughness gains varied reflection while
occlusion and metallic channels remain exact.

Fresh source review rejected selected accessors whose footprints exceeded their
declared views, vector indices, normalized floating-point UVs and a target mesh
shared by another scene. The narrow repair checks selected descriptor types,
counts, byte bounds, alignment and stride before decoding. Indices must be
unsigned scalars; existing float charts and normalized unsigned byte or short
UVs remain supported. Selected meshes must have one owner across all retained
nodes, including inactive scenes and detached nodes. Unrelated meshes may still
share the original materials and charts.

All 288 tests in the existing registered procedural-surface suite pass, including
80 additional repair controls. The retained review repros now write no output;
all 25 actual-input CLI controls pass, including deterministic regeneration and
no overwrite. The regenerated candidate is byte-identical to the original.
The rejection and its artifacts remain in
`thaw-restart-evidence/fresh-station-field-material-review01/`; the author repair
record is `thaw-restart-evidence/station-field-material-validation-repair01/`.
Generation and verification each finish
in under one second, using the original environment on two assigned CPU cores,
a 2 GiB address-space cap, single numerical threads and a 58-second timeout with
two-second termination grace. Those author checks used CPU only.

Fresh independent review approves the exact source and held comparison packet
after 288 registered tests, 66 actual CLI controls, three independent normalized
UV decoder controls and two byte-identical regenerations. The actual record is
`thaw-restart-evidence/fresh-station-field-material-review02/REVIEW.md`.
Its full source hash snapshots were first recorded after the tests; clean Git
identity was checked before them and all final bindings were checked again.

The paired native comparison completed in 32.24 seconds with two unedited
1280 by 763 images. Both camera and scientist pixel differences are zero,
and the original public HUD and observation are exact. The coordinator
inspected both actual images beside the formed baselines: the coating response
is restrained, with no broader equipment-art acceptance. All 97 saved process
identities, the owned cgroup and private runtime are absent. The local
`thaw-restart-evidence/station-field-material-render02/review.html` links the
actual before/after images and consumed result. This is optional authoring and
a matched native diagnostic. Default adoption, browser appearance, new motion,
first-person framing, contact and owner art acceptance remain open.
