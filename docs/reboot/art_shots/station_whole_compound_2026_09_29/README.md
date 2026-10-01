# Connected station compound, 29 September 2026

This is an accepted, bounded replacement for the isometric viewer's station
mesh. The round inhabited habitat, three shelter wings, front pressure door,
shared work deck and tall thermal condenser now read as one worksite at the
normal game camera. The [900 px scene before](before_scene_900.png) and
[after](after_scene_900.png), [S1 follow before](before_follow_900.png) and
[after](after_follow_900.png), and [restricted S0 seat before](before_seat_900.png)
and [after](after_seat_900.png) are matched native captures. The front airlock
and tower survive 900 px play scale; the Cinder approach, S1 marker and zone
labels remain visible. The seat screenshot shows only the public station in
its camera and no hidden teammates or resources. The [browser sample
view](browser_sample_900.png) confirms the embedded GLB loads in Chromium.

The concept is still more detailed than the game mesh. The generated source
softens small roof/window forms, and the in-game steel remains dark. This
improves the station's silhouette and inhabited read without completing the
larger commercial presentation target.

## Source and rights

The [isolated original concept](../../art_concepts/station_whole_compound_source_2026_09_29.png)
was made for Thaw from its own camera-matched station concept and viewer
screenshot. It is a 3D reconstruction input, not a flat image displayed in
the game. Input SHA-256:
`91c2e2b4b7784d8861d3068f29ae9a9f94454834f35e38762a23a1d74a16c4a9`.
No downloaded building mesh, external image, paid service, or OpenRouter credit
was used.

The local AMD Vulkan generator was `pwilkin/trellis.cpp` v0.8.1 at
`c0bed38c1578f7e36e3e50c8ff1e38fa0d47583f`, with the
`microsoft/TRELLIS.2-4B` model at
`af44b45f2e35a493886929c6d786e563ec68364d`. The GGUF conversion and
DINOv3 image-encoder terms are recorded in the [local TRELLIS workflow](../trellis2_moss_family/README.md).
TRELLIS.2 code and weights are MIT; DINOv3 has separate terms. Their weights
and the raw generated GLB are not redistributed. The raw GLB SHA-256 is
`587c281474bc8affee41c0ce62ee4b0f1b69aef5bb1829c65a021d783116fc0a`.
The production mesh is original Thaw concept output adapted in Blender 5.2.1;
its [asset-ledger row](../../../../thaw-viewer/assets/LICENSES.md) records the
redistributed result.

The successful 512-shape, 1024-atlas inference took 125.4 seconds on the
Radeon 8060S. It produced 139,278 triangles and two 1024 px maps in a
10,938,376-byte raw GLB. An initial direct-shell invocation was terminated
after mesh decoding and before export; it made no raw GLB. The same fixed
command completed as a user service. The source command from the repository
root is:

```sh
trellis-cli \
  --image docs/reboot/art_concepts/station_whole_compound_source_2026_09_29.png \
  --output /tmp/thaw-station-raw.glb --models MODELS_DIR \
  --backend Vulkan --require-gpu --res 512 --seed 42 --steps 12 \
  --atlas 1024 --tex-res 512 --webp off --dump-bg
THAW_STATION_SOURCE=/tmp/thaw-station-raw.glb \
  blender -b -t 4 --python tools/viewer/prepare_station_compound.py
```

The [editable conversion](../../../../tools/viewer/prepare_station_compound.py)
fits the whole source to the old 100 m pad, turns its front toward Cinder,
reduces the mesh to 97,493 triangles and both PBR maps to 512 px, and adds one
warm `KHR_lights_punctual` task light near the airlock. It preserves the raw
metal/roughness response; a low-metal variant was rejected because it looked
like brown clay in the [900 px gate](rejected_clay_scene_900.png).
The committed GLB is 5,447,980 bytes, SHA-256
`6a690faf0ade9bd06cfa7bb276ccc42245ca00864c94bc7ecf6f501e2d2eaca0`.
Its binary buffer is byte-identical to the native-reviewed optimized trial;
only glTF copyright metadata changed when the reproducible script replaced
the temporary conversion. No sim, route, fog or seat code changed.

## Capture and runtime gate

All six comparison images use the same native viewer binary built from
`a45ba551`, SHA-256
`65defbeb0343910471f7a3063683a440461751d917da51dab71ee9ed6c2891ef`.
The before frames use its embedded prior station; the after frames add
`--asset-override /tmp/thaw-station-full-optimized-v1`. The spectator fixture
is `thaw-viewer/tests/art_fixtures/art_fauna.thawrec`, SHA-256
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`.
Scene and follow are paused tick 2000 at 900 by 740, using respectively
`--camera scene --follow 1` and `--camera follow --follow 1 --zoom 2.3`.
The restricted seat fixture is `session_fog_r60.jsonl`, SHA-256
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`,
at sequence 3244 with `--seat-play`. Every capture waited 120 rendered frames.
The source binary predates later terrain/fauna commits; integrated screenshots
should be retaken for publication.

`trunk build --release` succeeded in the isolated station worktree. The
optimized WebGL2 bundle was 52,538,878 bytes of WASM; the 5.45 MB station
asset is embedded in it, so there is no separate GLB request. Chromium at
900 by 740 used `ANGLE (AMD, Vulkan 1.4.328, RADV GFX1151)` and rendered the
bundled sample replay without a model or WebGL error. A warm five-second
`requestAnimationFrame` sample recorded 301 frames, 16.666 ms mean, 16.8 ms
99th percentile and no interval over 33 ms. This is a browser presentation
measurement, not a GPU command-time profile. The static server returned one
unrelated `/favicon.ico` 404; no application asset failed to load. JS heap
was about 10.2 MB, excluding WASM and GPU allocations.

The existing isometric station GLB already had static windows and no dynamic
3D buffer lamps, integrity cracks or process-slot pips. The classic 2D view
still has those state cues; the isometric HUD still shows station reserves,
integrity and action state, while the ground shader dims its warm pool when
power is down. This replacement does not add dynamic 3D state cues. A later
pass can animate the new compound's three subsystem faces and occupied slots
from the same seat-safe frame data.
