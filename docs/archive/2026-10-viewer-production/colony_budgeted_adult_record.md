# Provisional budgeted adult authoring check

The optional adult recipe constructs new cup and socket topology while retaining
all three grown bush layouts. It uses the existing heights, spreads, offsets,
four/three/three crown cups, pods, nodules, buttresses, tendrils and foot cups.
Default and legacy recipes, smaller forms, palette, scale charts, family budget
and ambient occlusion settings remain unchanged. The legacy adult still exports
34,738 triangles and rejects the unchanged 14,000 budget.

The real geometry checker ran at `7a6d457a80dda275146813c663390e4e5e3f9c80`;
the repaired material pass and comparison ran at
`291749db3679fa4476a80eec583657376dd0eb68`, with unchanged authoring source.
The reference is the complete legacy adult raw export from
[the earlier check](colony_supported_parts_record.md). The reproduction commands
use the existing Blender returned by `tools/viewer/blender_path.py` and write
outside the installed bundle:

```sh
BLENDER -b --factory-startup -t 8 --python-exit-code 1 \
  --python tools/viewer/check_budgeted_adult.py -- \
  --out /tmp/colony-adult/raw
.venv/bin/python tools/viewer/restyle_family.py tools/viewer/families/pbr.json \
  --supported-colony-source /tmp/colony-adult/raw \
  --only thaw_trellis_moss_adult --out /tmp/colony-adult/restyled --jobs 1
BLENDER -b --factory-startup -t 8 --python-exit-code 1 \
  --python tools/viewer/render_colony_comparison.py -- \
  --reference /path/to/preserved/legacy/thaw_fungus_adult_raw.glb \
  --candidate /tmp/colony-adult/raw/thaw_fungus_adult_raw.glb \
  --out /tmp/colony-adult/comparison
```

All three bushes retain the original random state, complete unchanged trunk and
host surfaces, and primary joint origins. Actual authored support vertices,
closed rest seams, convex socket overlap under core rotations of 20 degrees in
both directions around X and Y, upright canopies, nonuniform parent transforms
and independent meshes pass. Real GLB export/import retains all 115 named nodes
and 112 mesh parts. Every exported body face has finite geometry, valid shading
normals and source UVs; cups retain spatial UV charts.

Independent binary decoding counts 13,758 actual indexed triangles in both raw
and material outputs. It validates all three actual attachment hierarchies and
socket surfaces after explicit glTF basis conversion. The material output has
exactly the same oriented triangle position/source-UV surfaces, parentage and
authored extras as the raw input. Existing palette UV set 1 and CPU ambient
occlusion at 48 samples remain in use. The existing scale chart reports 1.43
scientist heights. Raw output is 571,840 bytes; material output is 720,728 bytes.

Front, oblique and overhead comparisons show the reference on the left and the
candidate on the right, including every complete bush. Both use the same
orthographic camera, uniform directional light and neutral floor. Actual Blender
camera projections keep all body vertices inside the image with at least six
percent horizontal margin. Cycles explicitly uses CPU, eight threads and 16
samples. Broad grown silhouettes and deep cups remain recognizable; fluting
and torn-rim detail are visibly coarser. Cup geometry and UVs intentionally
change from the legacy form; no legacy rest-geometry identity is claimed.

Two earlier outputs remain as rejected witnesses in the external adult evidence
peer: the first material export changed a child translation through floating
point parent decomposition and opened a rest seam beyond its fixed tolerance;
the first comparison used an incorrect orthographic aspect assumption and
cropped bodies. The repair restores exact source child transforms only after
checking hierarchy, extras and bounded serialization error. It retains root
chart transforms, geometry, UVs and the original seam tolerance. Comparison
framing now checks Blender's actual camera projection.

The registered source suite passes 60 controls; its two optional Blender entries
are explicitly skipped in the source-only run. The adult checker above was
executed separately. Authoring, material and comparison commands used reserved
CPUs 8-15, at most eight threads and an 8 GiB memory limit. All units closed
with no remaining processes. No GPU, paid generation or installed asset was used.

These are provisional authoring outputs for independent review. Installed-terrain
fitting, whole-frame native/browser review and asset acceptance remain separate
gates in [the production course](production_course.md).
