# Scientist pressure-garment trio

S0 and S2 now use the same skinned pressure garment, helmet, boot and joint
construction as the accepted S1 engineer. S0 keeps lemon panels, a raised
survey optic, a forearm scanner and a shallow telemetry pack. S2 keeps mint
panels, paired specimen vessels, a forearm sampler and a hard rack with a mint
rear panel. S1's GLB is unchanged. This is a partial character milestone;
fine garment materials and broader animation work remain.

## Source and rights

The editable sources are `thaw-viewer/assets/mesh/thaw_scientist_surveyor_hero.blend`
and `thaw-viewer/assets/mesh/thaw_scientist_biologist_hero.blend`.
`tools/viewer/build_scientist_trio.py` derives both from the pinned S1 editable
source, SHA-256 `901dedc31693c92424fc6a26b297c22cf702cb5b94f9ddbf861117e39559b46b`.
The S1 source in turn derives from the pinned 2022 Quaternius CC0 astronaut,
whose URL and SHA-256 are in `thaw-viewer/assets/LICENSES.md`. No image
generation, downloaded texture or additional third-party mesh enters these
assets. From the repository root, use Blender 5.2.1:

```
blender -b thaw-viewer/assets/mesh/thaw_scientist_engineer_hero.blend -t 4 --python tools/viewer/build_scientist_trio.py -- surveyor
blender -b thaw-viewer/assets/mesh/thaw_scientist_engineer_hero.blend -t 4 --python tools/viewer/build_scientist_trio.py -- biologist
```

| Role | Old bytes / triangles / primitives | New bytes / triangles / primitives | New GLB SHA-256 |
|---|---:|---:|---|
| S0 surveyor | 1,664,892 / 12,104 / 19 | 1,610,008 / 18,492 / 29 | `18850cc2981867474bc3070b1c04a03070cf93f1f441458242f784af070b3230` |
| S2 biologist | 1,741,040 / 12,900 / 19 | 1,629,420 / 18,668 / 33 | `9885513b14e4860e1877e6a38770f86735f3c2d9717d2b1ec1041ad508c6e389` |

Each GLB retains five clips and has zero image textures. Total embedded GLB
bytes fall by 166,504 while the two visible suits add 12,156 triangles.
Blender 5.2.1 repeated export preserved the GLB JSON and file lengths but
changed binary buffer bytes, so a re-export is not guaranteed to reproduce
the committed SHA-256. The hashes above and the pinned viewer identify the
exact assets reviewed in the native A/B.

## Visual gate

The [native A/B sheet](native_ab.png) compares the exact integrated
`ba9e48e8` baseline above the candidate, at fixed 1920 by 1080 cameras.
The columns show all three roles at play scale, S0 and S2 walking at zoom 4,
and S0 and S2 gathering at zoom 4. The [Blender proof](blender_proof.png) and
[grayscale silhouette proof](blender_proof_gray.png) are 540 by 220 and
preceded the native review. The authored [motion](trio_motion_stage.json) and
[work](trio_work_stage.json) fixtures change only replay actions and poses,
not simulation or seat filtering.

The pinned baseline viewer SHA-256 is
`e7bd8b6e28c223d19d2b847e66d96c5680f4e5d09eee3e6e13cb1ab0a1e55b2c`;
the candidate viewer SHA-256 is
`a9af8d823d4b4904afc024033de9d9ee8b1a06a84c717584ae3a06889b488625`.
The viewer was built with `cargo build --release --bin thaw-viewer`. From
`thaw-viewer/`, replace `BIN` and `OUT` in these capture commands:

```
BIN --replay tests/art_fixtures/scientist_ground_stage.json --at-tick 105 --camera follow --follow 1 --zoom 2.3 --paused --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
BIN --replay ../docs/reboot/art_shots/scientist_pressure_trio/trio_motion_stage.json --at-tick 140 --camera follow --follow 1 --zoom 4 --paused --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
BIN --replay ../docs/reboot/art_shots/scientist_pressure_trio/trio_work_stage.json --at-tick 140 --camera follow --follow 1 --zoom 4 --paused --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
```

S0's optic and S2's rack distinguish the otherwise shared construction in
grayscale and in the native walk view. Their lemon, rose and mint panels stay
separate at play scale. The S2 rear panel was added after the first native
pass showed its dark rack suppressing mint in side view. The old S0/S2 models
had segmented body panels and packs that conflicted with S1's softer
pressure suit. The new three-role camera view is more coherent while keeping
the three job silhouettes. The source rig still limits hand and finger detail.

## Build and frame cost

The candidate release viewer built successfully; its final incremental link
took 49.77 seconds in the shared release target. The two GLBs add no decoded
image memory. A three-scientist authored [performance fixture](trio_perf_stage.json)
was sampled on the AMD 8060S GPU with `--replay` and
`--at-tick 100 --camera follow --follow 1 --zoom 2.3 --frame-stats 2`.
In a baseline, candidate, candidate, baseline order, mean frame times were
4.91, 11.64, 2.99 and 2.94 ms; load was 0.14 seconds in all four runs and
resident memory ranged from 499 to 527 MB. The large within-order variation
does not support a reliable frame-time difference from this short diagnostic.
