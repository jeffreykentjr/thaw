# Author attached decorative colony parts

By default this optional authoring path keeps each decorative bush's upright
`stem_canopy`, separates `basal_core` at the trunk's actual first ring, and adds
a rounded socket around that joint. Existing buttress wedges and tendrils keep
their exact coordinates and gain their own attachment sockets. Pods, nodules
and foot cups are separate root children with explicit authored support points.
Each bush owns its meshes. The gatherable fungus and the default builder and
restyle recipes keep their existing behavior.

The additional sockets are intentional candidate morphology. The original recipe's
faces, UVs, shade, material choices and random draws stay unchanged before
that addition. Attachment points come from the generated trunk/tendril rings,
wedge tops, cup base rings and sphere poles. They are not inferred by a height
cutoff. Object extras store these points in Blender's local Z-up coordinates;
they are not glTF accessor indices. An external consumer must account for the
glTF basis before using them.
Basal support uses the mound's actual lower pole; buttress support uses its
three authored foot vertices; tendril support uses its actual last ring. The
`colony_attachment` and `colony_support` extras keep these two roles explicit.

The legacy sphere builder assigns pod pores by BMesh face enumeration. That
enumeration can change between two unchanged baseline builds, so a seed does
not guarantee identical pore faces. The comparison preserves the existing
palette and selector, compares complete geometry with pod/pore faces grouped,
and requires an actual baseline repeat witness for differing pore assignments.
It does not claim byte-identical generated GLBs.

Run the existing Blender returned by `tools/viewer/blender_path.py`. Outputs
must stay outside `thaw-viewer/assets`:

```sh
BLENDER --background --factory-startup --threads 8 \
  --python tools/viewer/build_fungus_family.py -- \
  --supported-parts --out /tmp/colony-candidate/raw
.venv/bin/python tools/viewer/restyle_family.py tools/viewer/families/pbr.json \
  --supported-colony-source /tmp/colony-candidate/raw \
  --out /tmp/colony-candidate/restyled --jobs 1
```

The opt-in restyle retains the object hierarchy, local geometry, sockets and
original surface UVs. It adds `PaletteUV` for the existing palette atlas and
applies the existing scale chart to bush roots. It refuses geometry-changing
bevels and refuses a source above the unchanged triangle budget rather than
decimating attachment seams. An over-budget adult remains a negative candidate.
After export it restores exact source child transforms, having first checked
unchanged parentage and extras and refused changes beyond serialization error.
Roots retain the existing chart transform. This prevents floating point parent
decomposition from opening an authored seam during the material pass.

The supported material pass now validates the actual input and final exported
`Scene0`, including indexed surfaces, all parent transforms, authored points,
socket closure and the rest seam. It converts the extras from Blender Z-up to
glTF Y-up before matching their real surface vertices. Exact duplicate socket
positions at UV or material seams are joined only in a temporary validation
copy; the GLB and emitted surface records retain their original indices.
An invalid source is rejected before Blender starts. A broken final export
raises an error before a successful asset result or contact sheet is produced.

Inspect an exported candidate without running Blender:

```sh
.venv/bin/python tools/viewer/probe_colony_support.py /tmp/colony-candidate/restyled/mesh/thaw_trellis_moss_adult.glb \
    --snapshot /tmp/colony-surface-records.json
```

The report gives complete bounds and authored support points in world Y-up
coordinates. The optional snapshot contains each actual primitive's local
vertices, triangle indices and parent-resolved matrix for a later placement
consumer. It requires a new output file and cannot overwrite an earlier
snapshot. The decoder accepts at most 64 MiB, 512 nodes, 200,000 vertices and
50,000 triangles; these resource limits do not replace the smaller art budget.
The retained budgeted adult passes this exported check for all three bushes
and all 13,758 triangles. This establishes usable source geometry, while
installed-terrain support and a mature grove composition remain open.

`--supported-parts --budgeted-adult --only adult` selects a separate authored
adult topology. It retains all three grown bush layouts and every support part,
but constructs fewer angular samples and profile rings in the cups, and fewer
socket faces. The full rim, three lip bevel rings and deep throat remain. This
candidate intentionally changes cup surfaces and does not claim legacy rest
geometry identity. Existing adult, juvenile, spent and default recipes are
unchanged. Its exported indices and attachments must pass the same budget and
support checks before the material pass.

The separate real topology checker is
`tools/viewer/check_budgeted_adult.py`. Set `THAW_BUDGETED_ADULT_CONTROLS=1`
when running the source suite in a reserved Blender CPU slot to execute it.
It compares unchanged trunk and host surfaces, layout random state and origins,
checks every actual attachment and socket under articulation, and exports and
imports all three bushes against the existing budget.

`tools/viewer/render_colony_comparison.py` takes `--reference`, `--candidate`
and `--out` paths under Blender. It renders the complete reference on the left
and candidate on the right from front, oblique and overhead views, with matched
orthographic framing and neutral light. It explicitly uses Cycles CPU, eight
threads and 16 samples. These shape images support engineering review and do
not replace the production whole-frame gate.

The registered source controls run with:

```sh
.venv/bin/python -m pytest -q tools/viewer/test_colony_support.py
```

Real Blender controls require a preserved baseline builder and a reserved CPU
slot. They compare all five original decorative bushes, including full face
coordinates, UVs, shade and random state; verify unchanged upper rest geometry,
closed seams, actual socket surfaces, core rotation, parent scale and independent
meshes; and export/import real GLBs. They also compare the default gather bush.
Supply `THAW_COLONY_AUTHORING_BASELINE=/path/to/baseline_build_fungus_family.py`
to the same pytest command to run them. They write only under the pytest
temporary directory. A reproducible provisional command and its limits belong
in one development record, not a duplicate source fingerprint registry.

These checks cover authoring only. There is no installed-terrain placement
consumer here, and no renderer, basin composition or asset acceptance claim.
Production placement, whole-frame review and native/browser captures remain
separate gates in [the production course](../archive/2026-10-viewer-production/production_course.md).
The [provisional check record](../archive/2026-10-viewer-production/colony_supported_parts_record.md) gives the
single reproduction command, results and limits, including the adult rejection.
The separate [budgeted adult check](../archive/2026-10-viewer-production/colony_budgeted_adult_record.md) records the
new topology, strict material round trip and neutral full-shape comparisons.
