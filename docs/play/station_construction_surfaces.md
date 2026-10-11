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
original surfaces. This is an engineering candidate awaiting visual review.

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

All 152 tests in the registered procedural-surface suite pass, including the
actual raw station's chart areas, tangent frames, unchanged indexed geometry,
ownership, contacts and excluded surfaces. No Blender, GPU render or browser
build ran for this checkpoint. It does not resolve habitat faceting, whole
material appearance, composed native/browser comparison or owner art approval.
