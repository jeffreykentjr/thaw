# Shared field-kit authoring

## Handover

The authoring continuation produces forearm, glove, instrument, sealed cargo
vessel and station transfer panel previews from one offline recipe. The source
tools have merged after independent review and exact-head green CI. Actual
preview integration remains open. The new panel
has no runtime consumer. The existing arm/tool construction has been preserved;
its known surface and grip defects still need full-family visual inspection
and repair. No generated candidate asset is committed or visually accepted.

The [creator recipe](../../tools/viewer/MATERIALS.md#close-view-field-equipment)
gives the commands, units, named parts, attachment dimensions and socket
placement. Use the existing native asset override for the arm, tool and vessel.
The runtime owner must integrate the staged panel at the usable station
workface before its input/output contact can be reviewed. Resource workfaces
remain the world-composition track's responsibility.

## Local source check

On October 7, the repository environment ran:

```sh
.venv/bin/python -m pytest -q tools/viewer/test_procedural_surfaces.py
```

All 138 checks passed in 2.23 seconds. Added negative cases reject nonfinite,
closed, colliding and overhanging construction, including latch and webbing
corners wider than the pressure cap. No simulator run or paid call was needed.

Fresh source review rejected a narrower socket recipe: its circular radius
admitted the cap, while actual cap vertices intersected the polygonal bore by
0.845 mm. The repair compares all passing envelopes with the bore's minimum
face clearance and shares the collar side count with the builder. Executable
polygon half-plane regressions cover that recipe and the unchanged default,
plus latch and webbing envelopes. The original rejected source and evidence
remain preserved. The fresh successor review approved the repaired generator.
Integration with current main left all authoring code and recipe unchanged;
fresh affected review and exact-head green CI passed before merge. This is
developer-tool approval; no generated
asset is bundled, and station runtime and visual acceptance remain open.

The bounded local source and export record is
`~/Documents/scratch/thaw-restart-evidence/field-kit/`.
`build.sh` produces baseline raw exports from the preceding canonical builder
and candidate raw/three-map GLBs. `audit.py` compares decoded geometry and
attachments, checks the existing cargo envelope and root units, and uses the
established source-frame tolerance. Run it with the repository Python:

```sh
.venv/bin/python ~/Documents/scratch/thaw-restart-evidence/field-kit/audit.py
```

Forearm/instrument raw exports are byte-identical to that builder baseline.
Finishing preserves every original mesh, accessor, node, scene and binary
prefix for all four GLBs. The new vessel's exported meter bounds match the
bundled vessel within 1 micrometer. These checks establish compatibility, not
finished first-person anatomy or surfaces.

## Next checks

Capture the complete unchanged supply sequence with the staged family beside
the existing suit and station. Include gather, carrying, process insertion,
recipe-specific output pickup, deposit and interruption/recovery, all role
pigments, neutral and game light, low sun, both playable cameras, original
resolution and exact 900-pixel frames. Inspect normal-speed chronology.

Repair visible anatomy, grip, material or contact defects before independent
visual acceptance. Then run the native viewer checks, the four art-bible
camera comparisons, WebGPU and WebGL2 loading/rendering and actual frame/memory
measurements. Source approval or a static socket fit does not close those
gates. The coordinator owns fresh review, the PR, CI, integration and merge.
