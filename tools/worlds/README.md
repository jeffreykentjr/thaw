# Author a playable world

Start with a runnable [episode](../../episodes/README.md) and the
[gameplay authoring workflow](../../docs/gameplay_authoring.md).
Level topology, simulation rules, appearance, and winning evidence are separate
inputs. A connected map alone does not prove a mission can be won.

For a local single-scientist demonstration, add `--seat 0 --scripted-crew` to
the launcher. Companions use independent grants and the standard supply and
maintenance orders; the [player guide](../../docs/play/continuous_play.md#play-one-scientist-with-companions)
explains their assignments and limits. A custom mission still needs its own
initial-state playthrough. The companion policy does not implement research,
authored field controls, or custom-material chains.

## Generate a landscape

```sh
.venv/bin/python tools/worlds/generate.py --seed 731 --zones 12 --layout valley --output target/my_world.toml
.venv/bin/python tools/seat/continuous.py --config target/my_world.toml --seed 731 --pace 10
```

`basin`, `ridge`, and `valley` create deterministic layouts with three to 128
zones, a spanning network, nearby optional loops, resource sites, a station,
and core supply goals. The Python API also accepts unique noncontiguous u32
zone IDs. IDs label sites; they do not index drawing arrays. A generated world
is experimental until played from its initial state. The viewer rejects more
than 128 zones, 256 routes, or eight thaw centers instead of truncating them.

The viewer samples deterministic pressure ridges, basin rims, and weathered
shoulders from public site positions and IDs. Routes and working sites remain
clear. Snow, exposed rock, ice, soil, and moss use shared terrain materials.
Known resource families add reusable clusters. Unknown sites cannot supply
hidden biome or material information to a restricted seat.

Edit the TOML to set start terrain, thaw, resource amounts, perception, speed,
work durations, buffer drains, weather, pollution, fauna, controls, and goals.
Use the existing guides for [ecology](../../docs/reboot/ecology_research_choice.md),
[recipes](../../docs/reboot/registry_processing_recipes.md),
[quake damage](../../docs/reboot/quake_structure_damage.md), and
[events](../../docs/reboot/event_condition_composition.md).
Custom resource and recipe semantics belong in the content registry; new action
semantics require a compiled mechanic or engine change. Presentation never
changes a resource's yield, behavior, recipe, or scoring.

`collection.py` composes the committed curated missions in `episodes/play/`.
To regenerate them after editing their authoring source:

```sh
.venv/bin/python tools/worlds/collection.py
.venv/bin/python tools/worlds/verify.py
```

The verifier covers that collection, including its null intervention control.
It uses a controller that reads granted observations and sends the same offered
tools as a person. Admission requires an original-state win, identical repeat,
and exact replay. Files under `target/play-missions/` are generated and consumed
by the launcher to reject changed configs, seeds, binaries, external modules,
or winning schedules. They are local development artifacts, not a paper dataset.
Other creator worlds need their own legal-action winning controller or human
playthrough; they are not automatically admitted by this collection's verifier.

The [living-basin expedition](../../episodes/play/research_fieldwork.toml)
demonstrates a longer authored loop: a heat delivery commits research, research
unlocks a field control, the control releases a route gate, and a world event
thaws two resource sites. The generated ridge has local loops, so the authoring
source removes every alternative crossing between the starting camp and the
outer ridge. Gating one edge while leaving a bypass would erase the mission's
challenge. Its live test checks the locked control, rejects early use, observes
the open crossing and thawed basin, wins through legal commands, and replays.
To make another variant, edit `mission_config` in `collection.py`, regenerate,
and verify it. The passing sample is this configuration and seed, not all ridges.

## Add a species

The continuous human controller forwards only positions already present in
its granted observations. Current seat clients use them for placement and
known movement. Historical model observation summaries remain unchanged;
older seat captures without positions retain approximate zone offsets.
Rebuild the bridge and viewer together after pulling this seat type change.
An older bridge refuses the new field rather than dropping it silently.

Use the episode's existing fauna or configurable forager species declarations
for behavior. Follow the [fauna examples](../../episodes/README.md) rather than
inventing new behavior fields. A presentation pack maps the observed snake-case
species name to its model. Unmapped custom foragers use the existing generic
grazer presentation; unmapped resource types get a neutral sample marker.

Custom species appear when observed, including animals born after the session
starts. Each live fauna slot retains at most one custom scene rather than
preloading every species in the pack. A species without a pack entry uses the
generic grazer in both isometric and first-person views. Its observed species
name and behavior remain unchanged in the recorded seat view.

Replacing a built-in fauna kind reuses its existing animation path. Such a rig
replacement must preserve compatible hierarchy, bones, clips, and bind pose.
Models assigned to new species IDs currently use generic grazer root motion;
they do not inherit a rig clip merely by naming another species' GLB.
Arbitrary rig clip mapping and new behaviors require a viewer or mechanic
extension; a GLB alone does not introduce those capabilities.

The playable `living_colony` world combines two supported diets, a growing
three-animal trellis colony, finite living reserves, and supply goals. Its
default appearances reuse the accepted grazer at two sizes; they are visual
variants rather than newly authored species anatomy. Verify it before launch:

```sh
.venv/bin/python tools/worlds/verify.py --mission living_colony
.venv/bin/python tools/seat/continuous.py --mission living_colony
```

Legal one-scientist admission, repeat, and exact replay pass for seed 1209.
Independent whole-frame inspection demonstrates the custom appearance and
scale in isometric play. Three grove animals overlap behind the scientist;
first-person fauna visibility and animal motion are not yet established by
those static captures. The four matched official look checkpoints retain
12/12, 12/12, 12/12, and 10/12 checks, with identical before/after images.

## Load an appearance pack

Place `pack.json` beside an `assets/` directory:

```json
{
  "version": 1,
  "root": "assets",
  "resources": {
    "moon_ice": {"scene": "mesh/moon_ice.glb#Scene0", "scale": 0.5, "biome": "cryo_crystal"}
  },
  "fauna": {
    "ice_forager": {"scene": "mesh/ice_forager.glb#Scene0", "scale": 1.0}
  },
  "structures": {
    "comm_relay": {"scene": "mesh/relay.glb#Scene0", "scale": 0.65}
  }
}
```

Launch the native viewer with `--presentation-pack PATH/pack.json`. Paths are
relative to the pack's root, require `.glb#Scene0`, and cannot traverse parent
folders. `embedded://mesh/NAME.glb#Scene0` reuses a bundled scene. A resource's
optional biome reuses `geothermal_ore`, `cryo_crystal`, `xenoflora_sample`, or
`ice` terrain. The committed default pack demonstrates registry resources.

For browser builds, serve the pack's asset root with the page and pass the JSON
as the URL-encoded `pack` query value. The browser cannot access a native file
path. Test both WebGPU and the reduced WebGL2 bundle. Native
`--asset-override DIR` previews replacement bundled assets; see the
[viewer guide](../../thaw-viewer/README.md).

## Staging candidate structure states

The capture-input tool stages optional `damaged` and `inactive` structure
scenes for the observed-structure viewer consumer. Use the composed viewer and
verify that offered scenes settle before runtime capture; input staging alone
does not establish renderer readiness or accepted damage art.

```json
{
  "scene": "mesh/relay.glb#Scene0",
  "scale": 0.65,
  "states": {
    "damaged": "mesh/relay_damaged.glb#Scene0",
    "inactive": "mesh/relay_inactive.glb#Scene0"
  }
}
```

This appearance belongs in `structures`, keyed by the observed structure kind.
An offered state requires a complete relative `.glb#Scene0` path or a bundled
`embedded://` scene; an empty state object is rejected. Each scene must share
the normal scene's authored origin and scale. The held consumer selects an
offered inactive scene for a nonoperational structure before considering an
offered damaged scene for finite health below one. The normal scene is used
when neither offered state condition matches. These conditions read the current
projected state and fog.

`tools/viewer/presentation_input.py` stages every local state GLB and its external
buffers/images, deduplicates shared files, and binds their bytes in the existing
native/browser capture inputs. All scenes share the existing 64 MiB asset bound,
source-root confinement and no-symlink requirement. Native inputs receive a
staged pack path; browsers receive URL-encoded JSON and the private asset mount.
Packs without states and packs with station service retain their existing routes.
Embedded scenes remain supplied by the selected viewer build, not copied into
the private mount. Test this staging workflow with the repository environment:

```sh
~/Documents/scratch/thaw/.venv/bin/python -m pytest -q tools/viewer/test_presentation_input.py
```

The state extension, complete normal/damaged/inactive geometry, repair motion,
rewind/fog behavior and native/WebGPU/WebGL2 readiness still require independent
source and full-view runtime review. A synthetic material recolor is not damage
art acceptance.

### Observed structure appearance states

The recovered viewer consumer is a separately reviewed continuation. It retains
complete scene instances while selecting from the current observed health and
operational flag. Health below one selects an offered damaged scene. An offered
inactive scene takes precedence when operation is false. Missing states fall
back to normal, except that offered damage still applies without an inactive
scene. An appearance without states keeps its ordinary single-scene behavior.

Export every scene with the same origin, orientation and scale. Keep the
foundation, footprint and working contacts aligned across states. Model a
recognizable broken part or instrument condition; a color change alone is a
selection control. Review actual damage and repair at follow and helmet views
in motion. Fog hides the complete site, and the previous selected scene remains
while the requested one has incomplete dependencies or geometry. Rewind reuses
the retained instances.

Use [the structure-state checks](../../docs/play/structure_appearances.md) for
the actual glTF/instantiation controls and integration limits. Renderer
preparation, complete native and browser captures and bundled damage art remain
open. The ordinary default pack is unchanged.

## Terrain and dressing

Generated maps use the public map for broad relief and place art on the same
mesh surface sampled by the player. Routes and resource sites reserve space
around their contacts. Prefer continuous terrain for surface color and
separate closed meshes for actual raised formations. The generated ice
builder follows this rule: ground swatches reuse the terrain's textures and
smooth normals, while ridges retain their own broad volume facets.

Use [the generated dressing review](../../docs/play/material_review.md#generated-terrain-dressing)
for reproduction and current limits. Inspect whole follow and helmet frames
at multiple mission states when adding a layout; graph reachability and a
successful supply run do not prove that every prop is grounded or readable.
Rigid equipment foundations still need slope-aware support, and the reference
art-bible cameras remain a separate regression check.

## Create coherent materials offline

The [material workflow](../viewer/MATERIALS.md) covers fresh UVs, local PBR
bakes, rig preservation, surface scale, budgets, and visual acceptance. It
needs no paid image API. Use existing asset families and palette conventions
from the art bible. Geometry that has a poor silhouette or malformed normals
must be repaired as geometry.

## Verify, capture, and hand off

1. Load the config in the actual simulator with its registry or rule arguments.
2. Play from its untouched initial state using only observed offers. Check the
   score and every goal. Retain actions with landing ticks and replay them.
3. Try loss, delay, changed claims, cancellation, and returning to a depleted or
   thawed site. Verify that single-scientist grants do not expose another seat.
4. Capture isometric and first-person views at useful distances, whole frame
   and 900 pixels wide. Include movement, work, a state change, and return travel.
5. Follow the example from a fresh output directory and verify the created
   world through legal actions, repeat and replay. A fresh creator walkthrough
   and novice/emergency human sessions are deferred to a later milestone;
   they do not block current engineering or scripted validation.

Capture a controller view, without privileged observer access:

```sh
(cd thaw-viewer && target/release/thaw-viewer --seat-capture ../target/local-play/SESSION/seat.jsonl --at-tick 600 --camera ego --world-only --screenshot ../target/ego.png)
```

Use `--camera follow --follow 0` for isometric play. For motion, replace the
screenshot arguments with `--clip ../target/play.rgba --clip-seconds 8
--clip-fps 30 --clip-speed 30`; the viewer guide explains encoding RGBA output.
Label scripted captures as scripted. They show supported play, not human
playtest completion or arbitrary-seed solvability.

## Capture the collection as a gallery and reel

After admission, record actual granted-seat scripted play, then render it:

```sh
.venv/bin/python tools/worlds/capture.py --out target/play-tour-captures
.venv/bin/python tools/worlds/showcase.py --viewer thaw-viewer/target/release/thaw-viewer --captures target/play-tour-captures
```

Use a fresh capture directory. The showcase produces fifteen screenshots
across the five mission worlds, a labeled contact sheet, and a four-scene
1280 by 720 motion reel under
`target/play-showcase/`. It includes commands and logs. It needs a display and
ffmpeg. `--shots-only` omits video. Full map, isometric crew, and helmet views
all come from the controller's granted views. The recording uses a scripted
controller and is labeled that way. The reel includes a radio phrase only
when its exact sender and text were actually delivered during that scene;
it does not add a narrator or pretend to contain a live microphone.

Animated fauna use the [GLB clip contract](../viewer/ANIMATION.md). Static assets
remain supported. A successful rig export still needs in-game motion review.
