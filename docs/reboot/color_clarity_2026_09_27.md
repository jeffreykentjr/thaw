# Isometric color clarity sprint, 2026-09-27

## Problem seen at play scale

In the 1920 by 1080 Moss follow view, the orange scientist foot ring, glowing
amber path, ochre plant cups, station lights, and warmed earth converge into
one visual band. The selected scientist is consequently hard to acquire at a
glance. More saturation everywhere would amplify the problem. This sprint
assigns color to meaning and reserves value and shape for selection.

## Adopted scene grammar

| Meaning | Treatment | Boundary |
| --- | --- | --- |
| Selected scientist | Concentric charcoal and near-white ground target outside the identity ring | Works on pale ice and dark soil; selection does not claim a semantic hue |
| Scientist identity | Existing art-palette lemon, rose, mint, then later seat colors on ground ring and HUD | S0 is lemon rather than the former orange; identity persists when focus changes |
| Walkable route | Packed earth shape and a subdued, neutral mineral guide `#525E5C` | No default orange glow; flood turns cyan and blocked turns red |
| Heat and station operation | Physical amber light, warm pools, thermal HUD | Amber is a thermal or occupied-place signal, not a general navigation color |
| Terrain and biome | Ice blue-grey; thawed earth dark umber; Moss ochre/olive; Glass pale mineral; Vent deeper rock | Local material variation may be rich, but it must not mimic a selectable actor |
| Water and flood | Deep blue surface plus bright cyan route exception | Keep a non-color surface and route shape cue |
| Threat and failure | Red for blockage/danger, violet for deep biosphere/leviathan | Do not use these as focus colors |

The 3D suit materials still differ from the art-palette identity tokens. Their
next rig build should use the same role hues on large, separated suit panels,
with different pack silhouettes. A tiny bright trim change alone would not
solve play-scale recognition. The near-term ground-ring correction is a legible
bridge until that asset pass is accepted.

## Review gate

Capture the same replay tick, camera, zoom, resolution and wait frames before
and after, in full map, follow, and restricted seat views. Check normal color,
grayscale, and a simulated red-green deficiency on the resulting pixels. A
selected seat should be located without reading the HUD; the white/charcoal
target should stay visible on both ice and thawed soil. A normal route should
remain traceable without competing with station heat. Fog must still hide the
scientist and its target together. The HUD redesign is a separate visual
hierarchy pass, built around this meaning table rather than new unrelated
colors.

This is a presentation change only; it does not affect the replay, sight,
movement, route state, or underlying simulation.

## Result and next iteration

The [fixed-camera A/B review](art_shots/color_clarity_2026_09_27/README.md)
passes the selected-seat and color-collision checks at follow and restricted
seat scale. The target remains readable in grayscale and a simulated red-green
deficiency, while ordinary routes no longer share the amber identity of warm
territory and station light. The packed-earth road carries route shape after
the thin guide is dimmed. Full-map actor discovery still needs a larger
silhouette or HUD link. The next character pass should match the role hues on
the suits themselves; the HUD pass should give the selected seat, its current
command, remaining clock, and the urgent station state a clear hierarchy.
