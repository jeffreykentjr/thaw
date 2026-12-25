# Animate an authored animal

Thaw reads ordinary glTF skins and clips in the native, WebGPU, and WebGL2
viewers. Use an existing animation package or author in Blender, then stage a
GLB and inspect it in the game. No texture-generation API is required.

## Clip contract

A presentation-pack fauna entry continues to select a scene and scale. An
animated GLB supplies clips named `Idle`, `Walk`, and either `Feed` or `Attack`.
Names are case sensitive. All three clips are required for automatic playback.
A static GLB or incomplete clip set retains the existing static presentation.
The bundled ridgeback and grazer use the same loader as named species.

The viewer selects movement from observed positions and selects feeding or
attacking from the observed state. It samples clips at the replay playhead,
so pause and seek reproduce the same pose. Animation does not change resource
ranges, animal positions, births, attacks, or any simulator outcome.

To match walking cadence to the mesh, add this object to the GLB mesh's
`extras`. The viewer actually consumes both fields:

```json
{"thaw_motion": {"walk_stride": 4.2, "forward": "+Z"}}
```

`walk_stride` is the positive finite distance, in unscaled model units, covered
by one full walk cycle. The presentation scale and the species scale convert
it to world units. `forward` is `+Z` or `-Z`. Without valid metadata, the viewer
uses the existing timed cadence and negative Z convention. Distance cadence
uses restricted seat records or an unrestricted spectator. A focused full-state
spectator retains the visibility-checked timed pose rather than deriving a
walk phase from hidden travel.

Named rigs retain their last observed direction between steps. Grazers
turn toward the feeding line on arrival. A ridgeback backing away after
repulsion keeps facing forward while its stride runs in reverse. The walk
clip takes up weight in 65 ms. Other changes ease over a quarter second.
Interrupted changes start from the existing mixture. Both direction and blend
come from past observed frames, so pause, seek, replaced frames, and hidden
intervals remain stable. Focused full-state spectators retain the original
visibility restriction. A named rig stays hidden until its first sampled pose
is ready, avoiding an exposed bind pose during loading.

## Rebuild the ice ridgeback

The stalker uses a narrow, long-legged skeleton with a low hinged beak
and trailing tail. Its 8.4-unit stride alternates diagonal pairs. Each
pad carries weight through 57.5 percent of the stride. The independent
jaw animation lets the animal reach forward while keeping four feet down.

The Threat clip is one held build that doesn't loop: head low, then
crouched, then coiled with the tail over the back. The viewer holds it at
the point that matches how long one of the player's scientists has stood
still in the animal's zone (`src/art/threat.rs`). It uses only positions the
seat observes and never the configured limit. The ground mark fades in with
it, and in the helmet the eye turns to the animal once the crouch is deep.

```sh
.venv/bin/python tools/viewer/build_basin_ridgeback.py target/ridgeback/assets/mesh/thaw_stalker.glb
```

To preview the hunt and retreat use the viewer with
`--asset-override target/ridgeback/assets --frames thaw-viewer/tests/art_fixtures/art_repel.thawrec --at-tick 480`.
After installing the new GLB in the bundle, rebuild its wildlife card
and measure the actual paw contacts on both packaged animals.

```sh
blender -b --factory-startup -t 2 --python tools/viewer/render_stalker_ridgeback_portrait.py
.venv/bin/python -m pytest -q tools/viewer/test_rig_quadruped.py
```

## Rebuild the bundled grazer

The harmless trellis grazer uses this animal, and so does any custom species
without a model of its own.
Rebuild it with Python and stage a native override for inspection.

```sh
.venv/bin/python tools/viewer/build_trellis_grazer.py target/grazer/assets/mesh/thaw_grazer.glb
```

Pass `--asset-override target/grazer/assets` to the viewer. The authored
geometry, color, roughness, tangent frames, normal map and gait are generated
together. A full stride advances 7.2 model units along positive Z. The left
rear, left front, right rear and right front touch down a quarter cycle apart.
Each hoof bears weight for 60 percent of the cycle. The weighted knees and
hocks flex as the body moves above them. The feeding combs articulate with
the jaw while the soles stay planted. The exported rig assumes level ground.

After replacing the bundled mesh, regenerate its card and check both the
shipped animal and the older authoring examples.

```sh
blender -b --factory-startup -t 2 --python tools/viewer/render_grazer_portrait.py
.venv/bin/python -m pytest -q tools/viewer/test_rig_quadruped.py
.venv/bin/python -m pytest -q tools/viewer/test_grazer_surfaces.py
```

## Rebuild the striking grazer, ore mite and seed carrier

The kind `grazer` strikes people who make noise, so it has its own look: an
oxblood hide, forward horns and quills on the trellis grazer's skeleton. The
ore mite is a separate six-legged animal, and the seed carrier walks on four
stilts with its seeds on its back. The scripts use NumPy and Pillow.

```sh
.venv/bin/python tools/viewer/build_striking_grazer.py target/fauna/assets/mesh/thaw_grazer_striking.glb
.venv/bin/python tools/viewer/build_ore_mite.py target/fauna/assets/mesh/thaw_ore_mite.glb
.venv/bin/python tools/viewer/build_seed_carrier.py target/fauna/assets/mesh/thaw_seed_carrier.glb
.venv/bin/python tools/viewer/build_creature_stage.py target/fauna/stage.json
cd thaw-viewer && cargo run -- --replay ../target/fauna/stage.json \
    --asset-override ../target/fauna/assets --camera follow --follow 1
```

`build_creature_stage.py` puts the first two, three scientists and an overgrown
zone in one frame. It is an art fixture, not a recording. After installing a
model, render its card with `render_grazer_portrait.py -- grazer_striking`,
`-- ore_mite` or `-- seed_carrier`, then run `test_rig_quadruped.py` and `test_grazer_surfaces.py`.

## Add a provisional quadruped rig offline

For one static triangle mesh node with identity transform, facing positive Z:

```sh
.venv/bin/python tools/viewer/rig_quadruped.py \
  tools/viewer/rigs/source/thaw_grazer.glb \
  target/grazer-motion/thaw_grazer.glb \
  --profile tools/viewer/rigs/grazer.json
```

Write a separate output. The tool refuses to overwrite its input or replace an
existing rig. It retains original geometry, normals, UVs, vertex colors,
materials, embedded images, and their binary data. It appends a fifteen-joint
skin, weights, inverse bind matrices, three looping clips, and consumed stride
metadata. It does not rebake textures or add model detail.

The static grazer authoring source preserves the earlier palette model
for the example and the optional projected material tool. Its profile
belongs to that model. See `thaw-viewer/assets/LICENSES.md` for provenance.

Start from the example profile. X coordinates are fractions of half-width from
the mesh center; Y runs from the bottom to the top; Z runs from the back to the
front. `front` and `rear` each contain hip, knee, and foot positions for the
positive X side. The tool mirrors them for the other side. Hip, knee, and foot
must descend. `head` and `tail` set pivots. Region thresholds determine which
vertices receive leg, head, or tail weights. Cycle duration and stride are
bounded by the tool. The walk uses diagonal leg pairs, level feet, and a
swing-and-contact cycle. Unreachable foot targets are clamped without extending
bones. `feed_pitch` contains the low and high head-bow angles in radians.
Feeding rotates the weighted head without pitching the whole shell or feet.

This is a provisional rig for a broad quadruped silhouette. It is not automatic
anatomical understanding. Joined overlapping parts, unusual limbs, and tightly
packed vertices can need manually authored weights. It does not provide foot
contact on arbitrary slopes, steering blends, a birth animation, or behavior
logic. Use a standard authored skin for those requirements.

## Review before shipping

Stage the GLB through a presentation pack. Compare against the current accepted
asset in a complete generated-world view and the official review cameras, at
full size and 900 pixels. Render complete travel, feeding, and idle clips.
Inspect every decoded frame for bent shells, folded feet, stretched UVs,
sliding, transition pops, clipping, and ground contact. A successful export or
valid skin is not visual acceptance. Follow the art bible's independent review
and retain its camera pass counts. Keep rejected trials out of committed assets.

Independent in-game review of the earlier palette grazer accepted its
corrected slow walk and stop into basic feeding. See
`docs/play/animation.md#authored-animal-clips` for inputs, camera counts, and
limits. The tooling itself does not establish animation quality or human
enjoyment. Other silhouettes and profiles require their own review.

## Retarget humanoid library clips onto the scientists

The three scientist suits share the 2022 CC0 Quaternius Astronaut skeleton
(`CharacterArmature`, 62 joints). Each suit GLB keeps the five clips it was
built with. Extra motion comes from one shared file,
`assets/mesh/thaw_scientist_clips.glb`: the same skeleton with no mesh, so
the clips download once and play on every suit by bone name.

The source is the CC0 Quaternius Universal Animation Library, Standard tier
(free), whose itch.io page serves the zip without a login. Its license, hashes
and the clip list are in `thaw-viewer/assets/LICENSES.md`. Rebuild with
Blender 5.2.1:

```sh
blender -b --python tools/viewer/retarget_humanoid.py -- \
  "Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb" \
  thaw-viewer/assets/mesh/thaw_scientist_clips.glb
```

The script refuses a source or target whose SHA-256 differs from the pinned
one. Both rigs rest in a T pose facing -Y, so every mapped bone takes the
source bone's world rotation change from rest. The body follows the pelvis,
scaled by the hip-height ratio. The Astronaut's feet hang from `Root`, not
from the shins, so each foot follows the source ankle and the legs are
solved as two-bone chains onto it, bending toward the source knee; planted
feet stay planted on the shorter-shinned suit. Looping clips ease their last
six frames into the first. The carry walk is the rig's own walk (so its
measured 18-unit stride still holds) with a forward lean and the arm swing
held in. The script prints the run's stride against the walk's and the phase
of its left-foot plant; `art/scientist_clips.rs` holds both as `RUN_STRIDE`
and `RUN_PHASE`.

Clip channels that no clip of the suits or the library moves are dropped,
since the viewer leaves a channel at its last written value. Every kept
channel is written by every library clip. To add a clip: add it to `CLIPS`
in the script, rebuild, add a `Clip` variant with its index in name order,
and run the viewer test `clip_indices_match_the_files`, which reads the
shipped GLBs.

The Standard tier has no point, turn-in-place or dedicated carry clip, and
the hand and finger poses come from a bare-handed mannequin, so gloves can
intersect at the tightest grips. Review every new clip on the real suits in
Blender before shipping; a valid export is not visual acceptance.
