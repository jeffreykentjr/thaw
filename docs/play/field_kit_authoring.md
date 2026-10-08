# Shared field-kit authoring

## Handover

The authoring continuation produces forearm, glove, instrument, sealed cargo
vessel and station transfer panel previews from one offline recipe. The source
tools have merged after independent review and exact-head green CI. Actual
preview visual acceptance remains open. An optional presentation-pack consumer
can mount the new panel on the existing station's loaded airlock anchor and
route deposit and process hands to actual loaded surface points. The existing arm/tool construction has been preserved;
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

## Check an actual rigid tool grip

Before changing the camera or lengthening an arm, check the loaded tool against
the actual posed wrist. The offline check resolves scene hierarchy, scale and
rendered triangles using float64 arithmetic. Supply wrist and target positions in the same world units,
with the unit wrist quaternion in glTF order (x, y, z, w):

```sh
.venv/bin/python tools/viewer/probe_tool_grip.py \
    thaw-viewer/assets/mesh/thaw_field_instrument.glb \
    --wrist 34.41286 4.6748104 -90.72388 \
    --target 31.497175 3.4626293 -91.04872 \
    --rotation 0.686756 0.012123823 0.5220538 -0.50564724
```

These example inputs come from the held surveyor-scanner CPU solve in the
completed public supply recording. The existing instrument uses its authored
origin as the grip. For a different tool, `--local-grip x y z` supplies its
actual attachment point in the loaded scene coordinates. The wrist transform
has unit scale; baked scene scale remains part of the loaded geometry.

The loaded instrument's maximum radius about its grip is 2.12575 units. The
example wrist lies 3.17429 units from the worked facet. After the reported
roundoff allowance, the radius test still gives a 1.04854-unit lower bound. The
inherited wrist rotation itself misses the nearest actual triangle by 1.53237
units. A zero adjusted lower bound is inconclusive: it does not establish that the
tool's surface touches, the grip fits, or a suitable rotation exists.

`radius_numeric_uncertainty` retains a conservative arithmetic allowance for
scene transforms, grip subtraction and wrist/target coordinates. Exact contact
near the radius boundary stays inconclusive. Large world origins or cancelling
scene translations can dominate the allowance even when the final geometry is
small. This is a numerical estimate, not a certified interval proof or an
estimate of asset measurement error. The tool refuses unrepresentable derived
coordinates or unresolved triangle queries. Nondegenerate faces use relative
edge coordinates; a small legal node scale does not turn a face into its edges.
Viewer float32 transforms, propagated GPU geometry and actual attachment
validation still need their own checks.

The tool rejects skinned geometry without its posed joint transforms. It does
not choose a rig attachment, change camera limits, or accept an asset or stance.
The forearm-mounted world scanner and hand-held instrument still need a real
compatible attachment and an achievable body/head stance. Feet support, full
body clearance, readable contact and independent visual review remain open.
The bounded public-prefix diagnostic, inherited-wrist attempt and source
binding are retained under
`~/Documents/scratch/thaw-restart-evidence/physical-first-person-contact/`.

## Optional station-service preview

The consumer adds hardware alongside the bundled station. Packs that omit
`station_service` keep the existing station, door and chimney targeting.
The panel uses the loaded `fx_door` world position and faces outward from
the public outpost center. No held camera-framing branch is required.
Only a completed scene with actual mesh triangles matching both contacts can
publish service targets. Each contact must also have an available, unhidden
path through the loaded visibility hierarchy. Missing, unfinished, hidden or
mismatched contact meshes retain the old targets. Restoring geometry or
visibility restores readiness. Removing the scene root or public outpost
also hides the old panel. The panel and its targets follow public station fog.
Explicit `Never` and `Remembered` states suppress actionable service targets;
an absent fog entry retains the existing world view's visibility compatibility.
Publication runs after the world visibility update and before effects and
camera consumers; the consumer's temporary root hiding cannot prevent recovery.
Current local transform chains must match propagated contact transforms, and
readiness must belong to the current unchanged scene handle. Moving a contact
or replacing its scene selects fallback before effects in that first frame.
Modification events for the same scene asset also select fallback before
Bevy replaces its descendants later in that frame. The next frame checks the
loaded geometry again; repeated, debounced events cannot leave readiness stuck.

Stage the original generated panel under its own filename. From the repository
root, with `PANEL_GLB` set to that original exported GLB:

```sh
mkdir -p target/station_service_pack/assets/mesh
cp "$PANEL_GLB" target/station_service_pack/assets/mesh/thaw_station_interface.glb
cp thaw-viewer/tests/art_fixtures/station_service_pack.json target/station_service_pack/presentation.json
cargo run --manifest-path thaw-viewer/Cargo.toml -- \
    --frames thaw-viewer/tests/art_fixtures/art_pacing3.thawrec \
    --camera ego --focus 0 \
    --presentation-pack target/station_service_pack/presentation.json
```

The [runnable pack](../../thaw-viewer/tests/art_fixtures/station_service_pack.json)
contains a relative `scene`, `scale`, `offset`, two port centers and two surface
contacts. Both the direct viewer command and bounded candidate-input capture
helper consume this optional hardware. The capture helper stages the actual
panel GLB and its external textures alongside any resource appearances. It
binds the staged bytes to native pack arguments and browser JSON/private asset
delivery; a changed panel invalidates producer input checks. The shared 64 MiB
asset bound and descriptor-owned reads still apply. These input checks do not
accept panel geometry, service motion or whole-scene art. All triples use
exported meters in the scene's Y-up coordinates.
For an actual-input run, add
`--presentation-pack target/station_service_pack/presentation.json` to the
native or browser mission command in the [selfplay guide](selfplay.md).
`offset` is right, up and outward from the loaded door sill. `scale` converts
meters to world units once. The GLB's authored 0.1 meter root remains intact;
do not apply that conversion again in the pack.

The example's scale is 7.3 world units per meter, matching the existing world
cargo vessel's scientist-root attachment. The modeled scientist is about 18.6
world units tall because the 1.82-meter shell is separately enlarged by 1.4;
18.6 is a height, not a meter conversion. The panel's ports stay 0.44 meters
apart, or 3.212 world units. Its bore centers sit six world units above the
door sill. Its 0.20-meter outward offset keeps the whole panel outside the
loaded door plane, including the 0.18-meter-deep back plate.

The example contacts are actual triangle centers extracted with
`asset_contact_points.py` from the preserved original panel. Deposit touches
the input socket's entrance liner; process touches its upper registration bar. The source
contains no meter. The output bore remains visible hardware. It does not yet
drive an observed output-pickup gesture. Service work approaches the outward
face only; a straight presentation step through the habitat is rejected.

Headless source checks exercise scene loading readiness, fog, visibility
ancestors, geometry contacts, the old fallback and meter-root conversion.
The external-source oracles load the bundled station and original panel
through Bevy, check actual hidden contact meshes and ancestors, restoration,
scene reload including same-handle asset modification and changed meshes, and
check original triangles, wall occlusion
and the actual hand solver without rendering:

```sh
THAW_STATION_SERVICE_GLB="$PANEL_GLB" \
    cargo test --manifest-path thaw-viewer/Cargo.toml \
    original_external_service_geometry_and_reach -- --ignored
THAW_STATION_SERVICE_GLB="$PANEL_GLB" \
    cargo test --manifest-path thaw-viewer/Cargo.toml \
    original_station_service_visibility_recovery -- --ignored
THAW_STATION_SERVICE_GLB="$PANEL_GLB" \
    cargo test --manifest-path thaw-viewer/Cargo.toml \
    original_station_service_same_handle_asset_reload -- --ignored
```

These checks establish source placement and reach, not visual acceptance.
First-person cargo still uses scale 2.2 while world cargo uses 7.3. Vessel
insertion, port clearance during motion, process output pickup, whole-scene
composition, native/browser rendering and actual frame/memory measurements
remain open. This change neither bundles the provisional GLB nor substitutes
a generated still for a gameplay capture.
