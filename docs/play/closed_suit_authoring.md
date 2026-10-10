# Optional closed suit authoring

This authoring checkpoint reconstructs a closed garment on the existing
scientist rig. It preserves the original GLB, joint hierarchy, inverse binds,
scale, attachments and five named clips. Bundled assets and runtime animation
selection stay unchanged. The result is an optional geometry preview, with
new triangle identities, rather than an accepted working scientist.

The source garment is broadly fragmented, including before role decimation.
Treating it as an oriented solid produced rejected voxel surfaces. This recipe
instead authors 45 closed torso, helmet, collar, limb, boot and glove parts
around the actual mesh-space bind origins. A static Exact Boolean union joins
them. Canonical seam vertices and a boundary-preserving hip-cap triangulation
remove the retained union slivers. The rig never enters Blender.

Skin fields follow anatomy. Palm and webbing follow the wrist, separated finger
branches activate continuously outside the palm, and limb shafts blend at their
distal joints. These fields fit within four influences without discarding a
fifth joint. Nearest original UV and vertex-color projection is provisional;
it does not establish spatial fabric panels, material quality or art approval.

## Reproduce a preview

Use the repository virtual environment, a fresh output directory and Blender
5.2.1. Set `THAW_BLENDER` to the installed executable. The source below is the
bundled surveyor; a compatible optional surveyor source can be supplied instead.
All dimensions and silhouette limits are in raw mesh meters. In the retained
loaded fixture, one raw meter spans approximately 10.22 world units.

```bash
mkdir /tmp/thaw-closed-suit-preview
.venv/bin/python tools/viewer/author_closed_suit.py extract \
  thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb \
  /tmp/thaw-closed-suit-preview/source.json
"$THAW_BLENDER" --background --factory-startup --disable-autoexec \
  --threads 4 --python-exit-code 1 \
  --python tools/viewer/closed_suit_geometry.py -- \
  /tmp/thaw-closed-suit-preview/source.json \
  /tmp/thaw-closed-suit-preview/geometry.json
.venv/bin/python tools/viewer/author_closed_suit.py project \
  thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb \
  /tmp/thaw-closed-suit-preview/geometry.json \
  /tmp/thaw-closed-suit-preview/projected.json
.venv/bin/python tools/viewer/author_closed_suit.py apply \
  thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb \
  /tmp/thaw-closed-suit-preview/projected.json \
  /tmp/thaw-closed-suit-preview/candidate.glb --max-source-deviation-m .15
```

Run Blender in a finite CPU job. The Python exit-code option propagates authoring
failures; a zero Blender process status alone is insufficient. Every stage
refuses an existing destination. `project` recomputes closest-point barycentrics
in f64 against the actual selected source triangles, preserving the original
f32 projection as a separate development control.

`apply` checks oriented two-face edges, circular vertex links and one connected
body. It checks all candidate triangle pairs with exact predicates on their
binary coordinates, including coplanar interior overlaps and nonlocal touches.
Shared indexed vertices and edges are the only permitted surface contacts.
Only then does it append the new surface arrays to the original binary and
redirect the suit primitive. The old buffer prefix and other document fields
remain available for independent comparison.

The registered equipment tests exercise open and folded surfaces, a sub-epsilon
interior crossing, a nonindexed touch, disconnected vertex links, projection
boundaries, unknown or excess influences, silhouette bounds and preservation
of the original rig, clips, attachments and binary prefix:

```bash
.venv/bin/python -m pytest -q tools/viewer/test_scientist_equipment.py
```

## Retained controls and limits

Development artifacts remain under
`thaw-restart-evidence/crew-tool-mount-repair`, with exact commands, source,
GLB, executable and process-closure bindings. Original archived tool geometry
and public own prefixes 400 and 415 remain unchanged.

The authored surface has 3,731 vertices and 7,458 triangles, below the original
26,281-triangle cap. It has one oriented closed component and Euler
characteristic two. Independent exact checks find no rest-surface overlaps or
nonlocal contacts. The earlier union's 43 edge/face pairs remain rejected.
The canonical-weld control still has one edge/face pair; the independent exact
checker exposes five coplanar overlaps and three nonlocal contacts in it.

Actual headless loading at an admitted 0.6-second library phase resolves the
optional scene and five clips at both roots. Independent reskinning matches all
4,379 decoded vertices and 8,226 triangles across 11 primitives, within
1.53e-5 world units. This verifies decoding and skin computation, not installed
rendering or the original observed animation clock.

The retained authored working-body controls preserve the original Root and
measured terrain/station geometry. Both complete positive-foot-weight surface
selections have full primary-surface coverage and about +0.0001 world-unit
clearance. The first continuous garment field introduces six hip-cap/thigh
crossings; joint-local limb fields remove those six. Exact checks also find no
nonlocal contacts in the supported f64 suit controls. The 61 inherited sensor
and survey-head hardware pairs remain explicit, with no suit/rack or
suit/housing crossings in that control. The arms have not yet been driven into
working contact.

Original observed mixed poses still produce 1,128 and 1,178 new-surface suit
pairs. Candidate-to-source silhouette deviation reaches 0.149 raw meter and
source-to-candidate reaches 0.207 raw meter. Those changes are substantial;
the command's explicit bound is a development limit, not art acceptance.
The initial invalid f32 projection and stale-output-name packaging failures
are retained too. No earlier failed control is relabeled as passed.

Reachable instrument contact, whole housing and hardware repair, physical
helmet-origin framing, the complete animation envelope, native/WebGPU/WebGL2
installation and owner art approval remain open. Default adoption waits for
those gates and fresh source review. Sewn panels and material detail follow
physically coherent usable work.
