# Viewer finish, 10 November 2026

This comparison preserves the visible snow, rock and scientist-clearance
changes that the value checks alone cannot judge. One native contact sheet
shows the handoff build on the left and this follow-up on the right, with
the same recordings, ticks and camera framing. Four review cameras and two
first-person views are included. Each side is reduced to 800 pixels; no
pixels are repainted.

[Before and after](viewer_finish_2026_11_10.jpg)

The follow camera now leaves the scientist clear of the mast. The surveyor's
four sensor parts are 25 percent smaller and sit lower and farther back;
body, skinning, animation, UV and paint bindings are preserved. The source
builder applies the same sensor transform. The migration refuses already
compacted sensors, transformed attachments, sparse positions and morphs.
The large standalone fungus moves beside the recorded work stance while
its public action target stays fixed. The mast moves west and retains the
old service apron in its camera clearance; this preserves the first-person
route. Neither change moves the scientist or simulator resource.

Gentle frozen edges keep broader connected sheets instead of fine gravel
holes. Snow has stronger drift shading and less shadow fill; rock shadows
retain a small sky bounce. Camp uses more cool skylight, while vent key and
exposure preserve the darker frame. Small first-person stones have broader
crowns. First-person fog no longer repeats the sky's warm solar haze on the
distant terrain. Station tanks use metalness 0.8 for the body and 0.95 for
the bands; windows have a small emission increase. Pollution stains and
structure scorch marks cover more ground.

## Validation

The final production build passes the native and wasm lint and test gate
(918 passed, 12 ignored). Python checks pass separately: equipment 80,
procedural surfaces 289, motion metrics 52. Independent source and asset
review passes. The final native captures retain 12/12 on each of the four
review cameras, with separate independent visual approval for every camera
and HUD and motion regression review. These counts alone do not certify
form, material response or motion.

Repeatability passes nine three-run still families with zero decoded-byte
differences and three clip pairs within the unchanged tolerances. All five
motion clips, 208 first-person void samples and the HUD-toggle check pass.
Both production browser builds load in Chromium with zero failed requests,
exceptions or panics. Hosted CI is green for the code change.

The extra HUD-only gallery check saves no frames on either the before or
after build. A readiness conflict with the hidden world is a plausible
cause; it has not been traced conclusively.
The baseline probe timed out after 30 seconds; the current run was stopped
after more than four minutes. This legacy tool is not counted as passing.
The final full-frame HUD states received independent regression review.

## Reproduce

The before build is `7a7ff8a67`, the handoff commit; the after code build is
`4683b8654`. Use separate worktrees
and separate target directories for the before and after builds. Build both
native release viewers, then use the current checkout's helpers against
each binary with a separate output folder:

```sh
B=/absolute/path/to/built/thaw-viewer
OUT=/absolute/path/to/captures
unset THAW_LOOK_FILE THAW_LOOK_PRESET
export JOBS=1
tools/viewer/shotset.sh "$B" "$OUT" --jobs 1
tools/viewer/ego_review.sh "$B" "$OUT/ego"
CAMERA=all tools/viewer/determinism_check.sh "$B" "$OUT/determinism"
tools/viewer/motion_check.sh "$B" "$OUT/motion"
tools/viewer/ego_void_check.sh "$B" "$OUT/void"
tools/viewer/ego_toggle_check.sh "$B" "$OUT/toggle"
tools/viewer/gallery_still_check.sh "$B" "$OUT/gallery"
```

The [handoff](../../reboot/VIEWER_HANDOFF_2026_11_10.md#how-to-reproduce-and-check)
explains pkg-config and private headless display setup. Serialize GPU
captures. The capture helpers now default to one job; a relative shotset
binary is resolved before changing directory.

The station is rebuilt with `build_station_kit.py` and painted with
`paint_surfaces.py --recipe tools/viewer/materials/station_paint.json`.
For the surveyor migration, extract the before asset from the handoff
commit, then run:

```sh
.venv/bin/python tools/viewer/build_scientist_organic_trio.py \
  --compact-existing-surveyor BEFORE.glb AFTER.glb
```

## Limits

Tank bodies still have weaker highlights than the illustrated targets, and
the survey equipment remains bulky. Open snow shadow is still too bright
in places. Ground detail, crystals and fungus retain repetition. Pollution
and damage are more visible but remain modest at overhead scale. Selected
HUD controls have inherited backing brighter than the L* 30 floor, and the
hover capture still does not demonstrate visible feedback. First-person
glove and crystal clipping also remains in inherited poses, and visible
physical tool-to-resource contact is still unfinished.

On the before build, twenty repeated stills per mode matched with bloom
both on and off. That probe did not reproduce or resolve the historical long-clip two-state report.
No tolerance or witness baseline was changed. No paid calls, generated
images or cloud hosts were used. Local source artifacts, failed trials,
logs and independent reviews remain in
`~/Documents/scratch/thaw-viewer-finish-evidence`.
