# Thaw art bible

The locked art direction for the Thaw viewer (2026-09-29). Read it before viewer art, lighting,
terrain, asset, VFX, HUD or audio work, and before judging a viewer frame.

## 1. Direction

Illustrated stylized PBR: a warm ochre biosphere and a bright modular station held inside blue-white
ice, lit by one low golden key light, with strong value structure and no outlines. Reference range:
Frostpunk 2 (cold value frame, one warm light family), Stranded: Alien Dawn (hard sun, full value
range, colony camera), Against the Storm (the settlement glows inside a darker frame).

Locked by the owner on 2026-09-29:
- World: this direction. Painterly ink was second and is not the target.
- Station: the bright modular kit (teal dome, cream Quonset huts, brass tanks, rust stack) with amber
  lit windows and snow on the roofs. The dark brown compound is retired from the default.
- HUD: frosted instrument glass.

## 2. Target frames and how to use them

In `docs/reboot/art_shots/game_look_targets/` (1920x1080 JPEG; the README there gives provenance).
They are image-model paintovers of real viewer captures: art-direction targets, not evidence of any
implemented feature.

| Camera | Target | Use it for | World crop |
|---|---|---|---|
| Full map | `full.jpg` | value map, ice-to-biosphere balance, station kit, haze framing, sun direction | `0,0,1640,990` |
| Follow | `follow_s0.jpg` | materials at play scale, station kit detail, scientist read | `0,0,1640,990` |
| Seat, vent pass | `seat_3244.jpg` | rock, vent cracks, steam, ice cliff, actor on ground | `0,0,1920,1080` |
| Seat, camp | `seat_1040.jpg` | snow on props, sun haze, fungus, sun direction | `0,0,1920,1080` |
| HUD, seat | `hud_seat.jpg` | HUD layout and tokens only | n/a |
| HUD, replay | `hud_full.jpg` | replay HUD layout only | n/a |
| Dusk preset | `preset_dusk_full.jpg` | an optional later preset; never the default | `0,0,1640,990` |

Rules:
- Compare at the real game camera, whole frame, and again downscaled to 900 px wide. Never judge an
  asset from an isolated render.
- The targets are paintovers, so layout matches the capture. Differences are look, not camera.
- The two seat targets were repainted on 2026-09-29 over the centered seat camera (no HUD sidebar)
  and show the kit station. Since 2026-10-01 the seat stats use the whole frame with no compound mask
  (section 3, "Seat band").
- Sun direction: `full.jpg` and `seat_1040.jpg` are lit from the upper left (glare top left, shadows
  fall right and down). `follow_s0.jpg` and `seat_3244.jpg` were painted with the key on the right.
  One sun cannot match all four; the rig follows the first two. Never match or judge shadow direction
  against follow or seat 3244. The seat 3244 pass band scores its sun-dependent checks on a render
  with the rig mirrored (section 3, "Seat band").
- The HUD targets sit over the old dark world. Take the HUD from them, never the world.
- Painted detail (brush streaks in snow, cloud banks) is a mood guide. Match value, hue and light
  structure, not brushwork.

## 3. Measured value map, gaps and pass band

Measure with `measure_targets.py` beside this file (same definitions as `tools/viewer/judge_stats.py`):

```
uv run --with 'numpy>=2.3' --with pillow python3 tools/viewer/art_bible/measure_targets.py \
    [--captures DIR] [--check CANDIDATE.png --camera follow_s0] [--json OUT.json]
```

L* is CIE lightness 0-100. Value groups: dark L* < 33, mid 33-66, light >= 66. `cool` and `warm` are
saturation-weighted hue shares (cool hue 170-270, warm 0-70 and 330-360); balance runs -1 (all cool)
to +1 (all warm). `cool light` is the share of pixels with L* > 60, hue 170-270 and saturation >= .08,
which only lit blue snow and ice can move. `center` is the middle half of the crop in each direction.
"Current" is the pre-sprint capture at the same camera. The seat rows below are the 2026-09-29
measurement (old seat targets, old crop and compound masks) and are superseded by "Seat band" below.

| Camera | Frame | Part | L* p5 | p50 | p95 | key contrast | light share | sat | cool | cool light | balance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full | target | frame | 27.5 | 63.3 | 89.9 | 53.9 | .46 | .28 | .173 | .289 | -0.27 |
| full | target | center | 24.9 | 56.5 | 85.0 | 54.2 | .32 | .33 | .112 | .171 | +0.27 |
| full | current | frame | 21.3 | 35.6 | 51.3 | 25.2 | .01 | .26 | .001 | .001 | +0.99 |
| follow | target | frame | 18.0 | 49.0 | 84.5 | 58.3 | .21 | .37 | .083 | .065 | +0.52 |
| follow | target | center | 22.0 | 48.5 | 81.5 | 47.9 | .13 | .43 | .048 | .008 | +0.76 |
| follow | current | frame | 10.8 | 35.8 | 56.4 | 37.1 | .02 | .42 | .002 | .001 | +0.99 |
| seat 3244 | target | frame | 17.0 | 39.9 | 73.7 | 47.7 | .12 | .34 | .076 | .081 | +0.52 |
| seat 3244 | target | center | 10.7 | 32.7 | 59.2 | 40.1 | .03 | .44 | .019 | .001 | +0.91 |
| seat 3244 | current | frame | 19.2 | 37.4 | 71.8 | 45.8 | .12 | .30 | .000 | .000 | +1.00 |
| seat 3244 | current | center | 17.1 | 33.0 | 46.0 | 28.4 | .02 | .49 | .001 | .000 | +1.00 |
| seat 1040 | target | frame | 25.7 | 61.2 | 89.5 | 53.0 | .41 | .33 | .115 | .269 | +0.30 |
| seat 1040 | target | center | 23.7 | 58.6 | 89.1 | 55.8 | .29 | .33 | .049 | .108 | +0.69 |
| seat 1040 | current | frame | 20.4 | 36.1 | 54.6 | 28.6 | .02 | .38 | .001 | .000 | +0.99 |
| dusk | target | frame | 16.0 | 32.9 | 55.1 | 34.2 | .00 | .34 | .260 | .006 | -0.54 |

What the gaps say, largest first:
1. **No cool light anywhere.** Current cool weight is .000-.002 and cool light .000-.001 on every
   camera; targets carry .076-.173 and .065-.289. Snow in shadow, ice and far haze must go blue.
2. **No light values.** Full map p95 89.9 vs 51.3, seat 1040 89.5 vs 54.6; light share .21-.46 vs
   .01-.02. Lit snow must be the brightest large field in the world.
3. **Compressed range.** Full map key contrast 53.9 vs 25.2. The olive-brown mid band (#4F5A4E,
   #434D42, half the old full frame) is the murk to remove.
4. **Seat 3244 matches whole-frame value but not the center**: center p95 59.2 vs 46.0. Lit rock
   faces and ridge tops (L* 60-75) must rise, as well as the hue shift to cool shadow and blue ice.
5. **Saturation is not the problem.** Mean saturation is within .06 of target everywhere, and the
   current follow and seat frames are slightly over. Never raise global saturation.

**Pass band** (`--check` prints each line and the hit count). Against the same camera's target:
frame L* p95 within 4, p50 within 6, key contrast within 6, light share within .08, mean saturation
within .06, balance within 0.2, cool weight 0.6-1.5x, cool light 0.6-1.5x, `clip_light` at most .01;
center p95 within 5, center light share within .08, center cool 0.6-1.5x. The lit snow and snow
shadow token samples it prints should land within 6 L* and 15 degrees of hue of section 4; the script
prints them but does not count them in the 12 checks, so judges and reviewers check them by hand. A frame that
meets the band only through edge haze or a global tint fails the center or token checks by design.

**Seat band** (owner-approved, 2026-10-01; reviewed independently, numbers reproduced). Both seat
cameras are measured over the whole frame (`0,0,1920,1080`) with only the flat `#0E141B` HUD blocks
of the targets masked: the HUD sidebar and the dark compound that the old crop and boxes cut are gone
from the repainted targets. `seat_3244.jpg` was painted with the key on the screen right, while the
rig keys from the left. In a sweep of the rig's sun azimuth over the same scene, eight seat 3244
checks moved by more than half their tolerance (ratio checks: outside 0.8-1.25) between the rig
(280) and the mirror (100): key contrast, light share, saturation, balance, cool, cool light, center
light share and center cool (`SUN_CHECKS` in `measure_targets.py`). Those eight score a second render
of the same build with the rig mirrored (`--sun-azimuth 100 --fill-azimuth 280`, nothing else
changed) against the raw target; the other four (p95, p50, `clip_light`, center p95) score the
normal frame. shotset captures that render as `seat_3244_world_mirror.png` and passes it as
`--mirrored`. Tolerances are unchanged. seat 1040's target matches the rig's sun side (12 of 12 at
the rig against 11 at the mirror), so it has no mirrored checks.

Seat targets under this band: seat 3244 p95 83.2, p50 47.3, key contrast 63.5, light share .251,
sat .326, balance .37, cool .102, cool light .139, center p95 71.5, center light .099, center cool
.040. Seat 1040: 90.9, 59.5, 57.1, .395, .290, .26, .106, .125, 90.4, .351, .043.

History (world-only frames; each build's mirrored render made with its own binary and look, the
frame checked byte-identical to the checkpoint's):

| Build | seat 3244 old band | seat 3244 seat band | seat 1040 old | seat 1040 seat band |
|---|---|---|---|---|
| cp1_base (HUD frames, old look; not comparable) | 4 | n/a | 1 | 1 |
| base_world_936b2aa2 | 7 | 9 | 5 | 6 |
| cp5 (44f98a7a) | 8 | 8 | 11 | 11 |
| cp6 (a9efcb0c) | 7 | 7 | 11 | 11 |
| cp7 (66e9d8ff) | 9 | 8 | 11 | 10 |
| 0a95575d | 7 | 9 | 12 | 12 |
| final build 05edd6f7 | n/a | 10 | n/a | 12 |

At seat 3244 the final build scores 10 against the pre-sprint world baseline's 9 (0a95575d tied it at
9). The remaining gap there is real: the snow and midtones are too bright (frame p95 93 against 83, p50 59 against 47), and key
contrast on the mirrored render is short (57 against 63.5). At seat 1040 the look leads 12 to 6.

Superseded (2026-09-29 to 2026-10-01): seat crops `0,0,1640,1010`, compound boxes seat 3244
`560,0,1080,200` and seat 1040 `770,460,870,550`, and every seat check scored on the normal frame.

**Value order** in every day frame, brightest first: emissive cores (lit windows L* 93-95, vent crack
core, sun glare) > lit snow and ice (L* 78-86) > lit suits (L* 72-82) and cream huts (L* 78-85) > lit
ochre ground and fungus (L* 50-63) > snow in shadow (L* 30-60, saturated blue) > rock and ground in
shadow (L* 22-36, cool). A suit's lit side sits at least 20 L* above the ground beside it and its
contact shadow at least 15 below.

## 4. Palette tokens

Hex values are rendered screen colors from the targets, not albedo. Snow, vent and ochre tokens are
medians of color classes that `measure_targets.py` finds and prints; the rest are box medians
(emissives use the brightest tenth). Albedo hints are linear starting points; tune until the rendered
sample lands within 6 L* and 15 degrees of hue. Emissive "Nx" means `EmissiveRule.strength` x
`emissive.gain` in look.rs units, where 1 is display white before the tonemapper.

| Group | Token | Rendered | L* | Hue / sat | Albedo hint (linear) | Rough | Metal |
|---|---|---|---|---|---|---|---|
| Ice | snow.lit | #B9CDD1 / #BED1DA | 79-83 | 190-200 / .07-.15 | 0.80 0.82 0.85 | 0.55-0.75 | 0 |
| Ice | snow.shadow.open | #538CB1 | 53-58 | 204 / .53 | (light) | | |
| Ice | snow.shadow | #3C6A8B / #427396 | 43-47 | 205 / .56-.57 | (light) | | |
| Ice | snow.shadow.deep | #2C4D65 | 28-33 | 205 / .56 | (light) | | |
| Ice | haze.far | #8CA4A9 / #B6C8CC | 66-79 | 190 / .11-.17 | fog color | | |
| Ice | ice.face.lit | #B0CBD9 | 80 | 200 / .19 | 0.20 0.52 0.85 (2026-10-01; was 0.45 0.65 0.78) | 0.15-0.35 | 0 |
| Ice | ice.face.shadow | #3C6D90 (2026-10-01; was #457A90) | 45 | 205 / .58 | same | | |
| Ice | crystal | #AECDCD / #BDE0DC | 80-87 | 173-180 / .15 | 0.50 0.75 0.72 | 0.1-0.25 | 0 |
| Ice | meltwater | #137B6E | 46 | 172 / .85 | 0.01 0.20 0.16 | 0.05-0.15 | 0 |
| Ground | ochre.lit | #A2804E / #A8834E | 56-57 | 35 / .52 | 0.30 0.20 0.07 | 0.8-0.95 | 0 |
| Ground | ochre.dust (path) | #8F8169 | 55 | 38 / .27 | 0.28 0.22 0.14 | 0.9 | 0 |
| Ground | ground.shadow | #3B4D40 / #2F4142 | 26-31 | teal-grey | (light) | | |
| Ground | moss.lit / dark | #A48847 / #443A19 | 58 / 25 | 42 / .57 | 0.25 0.15 0.02 | 0.85-1.0 | 0 |
| Ground | lichen | #7F7351 | 49 | 44 / .36 | 0.21 0.17 0.08 | 0.9 | 0 |
| Ground | fungus.cap.lit | #CB8840 / #C2874A | 61-63 | 30-31 / .62-.68 | 0.55 0.24 0.06 | 0.6-0.8 | 0 |
| Ground | fungus.stalk | #7B613F | 43 | 34 / .49 | 0.20 0.12 0.05 | 0.8 | 0 |
| Rock | rock.lit (warm) | #A08153 | 56 | 36 / .48 | 0.20 0.16 0.11 | 0.7-0.9 | 0 |
| Rock | rock.face (cool) | #4C5860 | 36 | 204 / .21 | same | | |
| Rock | rock.shadow | #2E3E45 / #443827 | 24-25 | | | | |
| Vent | vent.crack | #D38338 / #CD7F34 | 60-62 | 29 / .73-.75 | emissive #FF8A3D-#FFB35C, >= 2x bloom threshold | | |
| Vent | steam.lit / shade | #F5EEDD / #AFA093 | 94 / 67 | | unlit particle, alpha .25-.6 | | |
| Sky | sky.glare (sun corner) | #FEFFED / #E6D9C2 / #FBE6D0 | 87-99 | warm cream | overlay, not fog | | |
| Station | hut.cream | #CABDAE / #E4D2B8 | 78-85 | 32-35 / .14-.19 | 0.60 0.52 0.42 | 0.5-0.7 | 0 |
| Station | dome.teal | #84C0B3 lit, #6B9D91 | 61-74 | 167 / .31 | 0.20 0.50 0.42 | 0.3-0.5 | 0 |
| Station | tank.brass | #BBA163 / #C29D5F | 67-68 | 38-42 / .47-.51 | 0.55 0.38 0.14 | 0.3-0.45 | 0.8-1.0 |
| Station | stack.rust | #6B4A37 / #593B2D | 28-35 | 19-22 / .49 | 0.16 0.06 0.03 | 0.6-0.8 | 0.2-0.4 |
| Station | window.lit | #FDEDA9, core #F1F0E2 | 93-95 | | emissive #FFC870, >= 2x threshold | | |
| Station | trim steel | #4C5860 range | 30-40 | | 0.10 0.11 0.12 | 0.4 | 0.9 |
| Actor | suit.yellow (lit) | #E5CA5E / #DDC075 | 79-82 | 43-48 / .47-.59 | 0.62 0.45 0.06 | 0.5-0.7 | 0 |
| Actor | suit.pink (lit) | #E08A98 (owner: saturated) | 63-72 | 350 / >= .40 | 0.70 0.25 0.30 | 0.5-0.7 | 0 |
| Actor | visor | near black, one sky glint | < 15 | | 0.02 | 0.05-0.1 | 1 |
| Actor | leviathan | #5A4A6A range, cool rim | 30-45 | | | 0.4-0.6 | 0 |

Notes:
- Lit snow is cool white. The warm cream #E6D9C2 in the full target is sun glare and lit steam in the
  top-left corner, not snow; snow never renders cream.
- Snow shadow is saturated cerulean (about a fifth of the full frame), not grey-teal.
- The dome's hue (167) sits just outside the cool range, so it counts neither warm nor cool. Do not
  tint it bluer to raise cool weight.
- Owner decision (2026-09-30): role colors are saturated, overriding the washed-out suits in the target
  frames. Each role color keeps lit-side saturation of at least .40 and reads by hue at 900 px: pink
  about #E08A98, lemon about #E8E63E (greener than the ochre ground; the warm seat key pulls a yellower lemon onto it), mint about #7CF0B0. Judges count
  a role color below that saturation as off-token.
- Roof snow uses the snow tokens and covers 20-40% of each roof.

## 5. Lighting rig

The rig is `thaw-viewer/assets/look.ron` read by `thaw-viewer/src/look.rs` (`src/art/look.rs` is a
different module, the analysis-mark look). Debug builds and `THAW_LOOK_FILE` hot-reload it. Azimuth convention:
0 = light from the camera, 90 = screen right, 180 = screen top, 270 = screen left. Values are starting
points; section 3 decides.

- **Key (sun):** upper left on screen; the shipped rig uses `sun.azimuth_deg` 280 with the fill at
  100 (the 215-235 range below predates the camera-side key and is superseded), `sun.elevation_deg` 32-38 (ground shadow
  1.3-1.6x object height), shadows on. Start at `#FFEBD0` (about 5000 K) and warm toward `#FFD9A0`
  only while the lit snow sample still measures hue 185-200 and saturation .15 or less. Judge the key
  by the rendered snow, not by the light color. Ground warmth comes from ochre albedo and point lights.
- **Fill:** native and WebGPU only: a non-shadowing directional light at `fill.azimuth_deg` =
  sun azimuth + 180, `fill.lux` = sun lux / 8 to / 12 (1100-1600 at 13000), color `#A8C8F0`.
  WebGL2 has one directional light (`MAX_DIRECTIONAL_LIGHTS = 1`), so the `webgl2` preset sets
  `fill.lux = 0` and carries the cool fill in `sky.zenith #6F93C4`, `sky.intensity` and
  `ambient.color #B0C8E0`. On every renderer, tune `sky.intensity` and `ambient.brightness` together
  until snow in shadow measures L* 30-60 at hue 200-210 with saturation .45 or more. A look test must
  fail if any preset spawns more than one directional light on WebGL2.
- **Shadow:** `ShadowFilteringMethod::Gaussian` on the camera. Check the penumbra on the follow camera
  only; if it reads under 2 px, lower `shadow_map_size` or tighten the cascade range in
  `fit_shadows_and_fog`, never a blur. Full map on WebGL2 (one cascade, 2048) may have a harder edge.
  PCSS needs `experimental_pbr_pcss`, which is off.
- **Fog:** `DistanceFog` Linear, color #B6C8CC, `fog.near` 0.6-0.7, `fog.far` 1.3-1.5, `density` at
  most .45, `sun_exponent` left at 12 (at this camera the in-scatter term is near zero). Bevy fog has
  no height term and look.rs maps near/far to screen bottom-to-top, so it only hazes the top of the
  frame. The center half loses no more than 10 L* of contrast to fog (the center p95 check).
- **Sun-corner warmth:** a screen-space `RadialGradient` on the order-1 overlay camera under the HUD,
  #FBE6D0 at alpha .25-.35, centered past the top-left corner, fading to 0 by 45% of frame width.
  Side framing comes from the vignette and optional edge cloud sprites on that overlay. Height haze,
  if wanted, is a mix toward the fog color by world height inside `ground.wgsl` or
  `iso_thermal_material.wgsl`.
- **Bloom:** measure the pre-tonemap value of lit snow once (bloom off, read the HDR target or invert
  the tonemapper). Set `bloom.threshold` at 1.5x that and `threshold_softness` 0.2 or less (the current
  1.1 / 0.4 blooms snow). Every blooming emissive (windows, vent cracks, glare) is at least 2x the
  threshold; raise strength, not bloom intensity. Crystal fracture faces stay faint and below the
  threshold: they do not bloom.
- **Tonemap and grade:** AgX or TonyMcMapface, whichever reaches full-map p95 near 90 with
  `clip_light` at most .01. Cool shadows come from the lights, not the grade: `temperature`, `tint`
  and `hue` 0; `post_saturation` 1.0; `midtones.saturation` 0.95-1.0; `shadows.saturation` 1.0-1.1;
  contrast 1.0-1.1 on midtones only. Vignette intensity .25-.35, color #0B1524.
- **Point lights:** warm pools at the station and vents only. `point_lights.station.range` 100-150
  viewer units (one station footprint, 5.37 su x 18.6), `shadow_maps_enabled: false` (WebGL2 has one
  point-light shadow cube in total). No emissive wash on terrain beyond one station footprint.
- **Dusk (optional preset only):** cool weight about .26, balance about -0.54, no light share; windows
  and vent carry all the warmth. Never the default.

## 6. Materials

- **Snow:** an `ExtendedMaterial<StandardMaterial, _>` fragment replaces N.L with (N.L + w) / (1 + w),
  w = 0.3, for a soft terminator. Top-face snow on props and roofs is smoothstep(0.55, 0.8,
  world_normal.y); cavity snow is a baked vertex mask; drifts follow the slope. Sparkle is a hash of
  floor(world_pos * 8), shown when hash > 0.995 and N.L > 0.3 (under 1% of snow pixels). Snow is never
  grey, green or olive.
- **Ice:** smoother than snow, blue depth in shadow (#3C6D90; deepened 2026-10-01 so the full map's shadowed ice matches the target's cerulean, sat .56), bright grazing glints, faceted cliff
  faces at the seats. Crystals keep clean planar facets, shaded, with a faint cyan emissive below the
  bloom threshold.
- **Rock:** warm on the lit face, cool in shadow, broad planar facets with a hand-painted edge
  highlight. AO is baked (vertex color or AO texture) into rock, props and the station kit. No scratch,
  crackle or noise overlays as detail.
- **Ochre ground:** the warm field around the camp and vents. Worn paths are lighter than the ground
  around them. Moss and lichen patches break the ochre, gold-olive on the lit side.
- **Biosphere:** fungus caps are the warmest non-emissive color in the frame; gills and stalks go
  darker and redder. Clusters are grouped, never scattered evenly.
- **Vent:** thin glowing cracks (emissive, bloom) in dark rock, a small warm light pool, and steam.
  Heat is never a broad orange wash across the terrain.
- **Station kit:** simple bevelled hard surface with painted wear. Cream ribbed huts, teal faceted
  dome, brass tanks with a real specular, rust stack with a lighter band, amber windows, snow on every
  roof. The station is the brightest built object at the full camera.
- **Suits:** saturated role color on torso and limbs, off-white joints, black visor with one sky glint.
- **Contact shadow:** every actor gets a blob shadow, an unlit multiply-style quad of radius 0.45 su,
  center alpha .55 fading to 0, under the actor on every renderer. Real shadows stack on top where
  the renderer has them. SSAO and `ContactShadows` are not options (unsupported on WebGL2, and SSAO
  on WebGPU too).
- **Texture budget:** custom terrain and snow extensions use 6 or fewer textures of their own, as
  texture arrays like `iso_thermal_material.wgsl`. WebGL2 guarantees only 16 sampled textures per
  fragment stage and Bevy's view bindings use part of that.

## 7. Scale chart and readability

The scale chart is the `scale_chart` block of `tools/viewer/families/pbr.json` (1 su = one scientist =
18.6 viewer units; the station, props, flora, rocks and leviathan match the target frames, grazers and
stalkers are 1.8 su long). Restyle through `tools/viewer/restyle_family.py`; never size by eye.

Readability floor: a scientist is at least 9% of frame height at the follow camera and at least 4.5%
on the full map (the targets show about 11-12% and 5.5%, estimated from the frames). Dressing near the
actor stays under one scientist tall so the actor reads.

## 8. Motion and VFX vocabulary

One strong beat per event: anticipation, one clear impact, a short hold, a fast decay. Never three
effects layered on one event.

| Event | Beat | Timing |
|---|---|---|
| Move command | ground ring at the destination, ice #8FE3FF, pulses once | 250 ms in, hold, 400 ms out |
| Gather | 6-12 amber sparks #FFB35C from the node, small dust puff | 300 ms burst |
| Deposit | one expanding ring at the station door, ice color | 400 ms |
| Process | window brightens +30%, a steam puff from the stack | 600 ms |
| Threat | ground telegraph, amber to red, drawn before the event lands | holds until resolved |
| Vent | steady steam, lit side bright; occasional heavier puff | 3-6 s particle life |
| Weather | fine blown snow streaks across ice, sparse | continuous, low alpha |

Build rules:
- Rings and telegraphs are unlit alpha-blended flat meshes (an annulus or a quad with an SDF ring
  shader) at the sampled terrain height plus 0.05 units, with a depth bias. On uneven ground the ground
  shader may draw rings from a uniform list (at most 8 active). Bevy decals are not used: `ForwardDecal`
  needs a depth prepass and MSAA off, and clustered decals do not run on WebGL2.
- Never line gizmos for selection or action cues.
- World VFX are pure functions of replay time. An event effect's phase is t_replay - t_event. Looping
  emitters (vent steam, weather) derive each particle's age and position from t_replay and a hash of
  (emitter id, particle index), with no per-frame accumulated state, so pause and seek are exact.
- Particles are CPU-driven instanced camera-facing quads on an unlit alpha material, at most 256 per
  emitter (no bevy_hanabi: it needs compute). Steam color is lerped from #AFA093 to #F5EEDD by the dot
  of the particle's offset from the emitter center with the sun direction, on the CPU.
  Deliberate deviation (coordinator decision, 2026-09-30): vent plumes lerp their shaded
  flank from #8E8578 instead of #AFA093, so a white plume keeps an edge against pale snow; the lit
  flank stays #F5EEDD. Station stack steam keeps the #AFA093 lerp.
- Only HUD tweens run on `Time<Real>`. Nothing moves recorded positions.

## 9. HUD kit: frosted instrument glass

Source of truth for layout and tokens: `A_frost_seat.html` and `A_frost_full.html` (the HUD style
frames); the frames are `hud_seat.jpg` and `hud_full.jpg`. Build it in bevy_ui 0.19, which has no
backdrop filter, no blend modes, no inset shadow, and no arcs, polygons or skew.

- **Fonts (OFL), six static TTFs, each its own `Handle<Font>`:** BarlowCondensed-SemiBold and -Bold
  (captions, headings, labels, world markers), Barlow-Regular and -Medium (body), JetBrainsMono-Medium
  and -Bold (numbers and timestamps only). Each gets a row in `thaw-viewer/assets/LICENSES.md`.
  Tracking .22em is `LetterSpacing::Rem(0.22)` (a multiple of font size).
- **Colors:** ink #EEF4F8, dim #9FB3C2, ice (accent, focus) #8FE3FF, amber (warning) #FFB547,
  thermal #FF8A3D, power #4FD2FF, biofilter #B58CFF, ok/energy #7EF0B8, loss #FF6B5A on
  rgba(120,20,10,.35).
- **Panel:** fill rgba(10,18,28,a) with a starting at .88 (alert fill rgba(40,22,4,a)); a tileable
  frost texture as a child `ImageNode` (256 px, white noise and streaks, alpha .06-.10); 1 px edge via
  `BorderColor` rgba(214,236,255,.38); radius 3 px; inner top highlight as a 1 px child node, white
  .22; inner glow as a child linear `BackgroundGradient` rgba(160,220,255,.08) to 0 over 12 px;
  `BoxShadow` offset 0,6 spread 0 blur 24 rgba(0,0,0,.35); corner frost as `RadialGradient` white
  .12 (top left) and .08 (bottom right), kept out of the text rows. Hairline dividers
  rgba(214,236,255,.16). A real backdrop blur is optional native/WebGPU polish, not part of the spec.
- **Contrast floor (the acceptance test):** the rendered glass behind text measures L* 30 or lower on
  every camera. The target glass measures L* 14-29 over the old world. UI blends in linear light, so
  alpha .52 over lit snow at L* 90 lands near L* 67; the floor needs alpha about .90 or more there.
- **Bracket:** 14x14 px, 2 px, ice color, top-left and bottom-right corners only, 2 px outside the
  edge. Alert panels use amber brackets.
- **Shapes:** gauge arcs, the turn-clock ring, hexagon keys and their glows are `UiMaterial` SDF
  shaders (runs on WebGL2). Skewed cargo pips are pre-rendered PNGs (-20 degree skew). Icons are
  rasterized from `icons.svg` to PNG at 2x (Bevy has no SVG loader). `BoxShadow` glow works only on
  rectangles and circles.
- **Gauges:** 88 px, 270 degree arc, 6 px round-cap stroke, track rgba(214,236,255,.14), value in
  mono 20 px centered, icon below, label under the arc. Low values turn label and value amber.
- **Turn clock:** 300x128 capsule (radius 64/64/8/8), 108 px ring, 5 px stroke, ice with a 4 px glow,
  four tick marks; "YOUR TURN" caption, turn number mono 36 px, secondary line mono 12 px.
- **Command keys:** flat-top hexagons 78x86, fill rgba(10,18,28,.72) inside a 1.5 px light rim, 28 px
  line icon, label Condensed 13 px under the key, hotkey mono 10 px top right. Selected: ice rim, ice
  icon with glow, ice label.
- **Bars:** segmented energy (10 segments, 7 px high, 2 px gaps), skewed cargo pips, 4-6 px reserve
  bars.
- **Scrubber (replay):** 76 px glass bar, 48 px round play button, 4 px track with the done part in
  ice with glow, 2x28 px white head, amber diamond event marks, red hatch for the loss zone.
- **World markers:** 9 px rotated-square pip in ice, Condensed 600 14 px caps, .14em tracking,
  `TextShadow { offset: (1,1), color: rgba(0,0,0,.65) }` (no blur). The actor's current zone gets a
  filled pip; far zones drop to 70% opacity.
- **Type scale (logical px at 1080p):** caption 13 (.22em, caps, dim); body 14; panel title 30 (700,
  .04em); turn number 36; big stat 28; alert 18 (.08em caps); gauge label 14 (.16em); mono small 12.
  `UiScale` = clamp(window_height / 1080, 0.83, 1.0); body never renders below 12 px after scale.
- **Spacing:** panels 28 px from the screen edge (26 at the top), padding 14-18 px, 10-12 px row gaps.
  Corners hold panels; the center of the frame stays clear.
- **Motion:** panel enter 180 ms ease-out with a 6 px rise; value tweens 250 ms; alert pulse 1.2 s on
  amber only; key press 90 ms. Tweens run on `Time<Real>`, never on the tick.
- **Copy:** a mission clock (turn number first; ticks as a small secondary line); role names and
  portraits ("Field scientist", "SCIENTIST 0", "SURVEY-1") in place of bare "S0"; plain verbs on keys
  (Move, Gather, Deposit, Process, Message, Wait); sentence case in body copy. No developer wording on
  the seat: no config names, seeds, node or slot ids, "bandwidth", "drain x1.32", "recorded seat
  preview", "this view sends no commands", or layer-toggle legends. Research overlays stay behind the
  F/M/D toggles. The replay header's wording ("REPLAY", episode name, seed) is still open.

## 10. Audio mood

Cold air and a low steady wind across open ice, with the station as a warm mechanical hum that grows
as you get closer: vents hiss, the stack breathes, doors clunk. Actions answer with short, dry,
physical sounds (a crunch for gather, a soft latch for deposit). UI sounds are small, glassy and quiet,
matched to the frosted panels. Threats come in low and rising, never as a blaring alarm. No music
sting on routine events; save musical cues for turn start, win and loss.

## 11. Hard constraints

- **Fog visibility contract:** a restricted seat gains no geometry, effect, sound, UI or baked shading
  from state it has not seen. Splat weights, lights, particles and audio read only seat-visible state.
  The seat-honesty tests in thaw-viewer keep passing.
- **Determinism:** presentation only. World animation is a function of replay time (section 8), stable
  under pause and seek, and never changes recorded positions or sim state.
- **WebGL2 fallback:** WebGPU and native get the full look. The `webgl2` preset (one directional light,
  one shadow cascade at 2048, no compute, no SSAO, no decals) must load and run, and still land in the
  pass band for p95, p50 and light share even with reduced bloom and fog.
- **Licenses:** CC0, OFL or own work only, with a row in `thaw-viewer/assets/LICENSES.md` for every
  new file. Reference screenshots are mood only, never shipped or traced.

## 12. Ban list

From the previous sprint and the current captures:
- Isolated hero renders judged as progress, and one-shot spikes dropped after one round.
- The murky olive-brown mid band: large areas near #4F5A4E, #434D42, #534632 with nothing above L* 66.
- A whole-frame colored haze veil; fog stays at the edges. Snow that reads grey, green or olive.
- Vent heat as a broad orange-red wash on terrain; emissive color beyond one station footprint.
- Scratch, crackle or noise overlays on rock as detail. Flat unshaded low-poly crystal shards.
- A global cool grade tint in place of blue shadow on snow.
- Ink or edge outlines on world geometry.
- Debug monospace labels in the world, and line-gizmo action cues.
- Flat navy dashboard panels with a full-height side column; every panel the same rounded card.
- Style mixing: photoreal scans, cartoon toys and untextured primitives in one frame.
- The dark brown compound station as the default.
- Inter or Roboto anywhere in the HUD.

Generic tells:
- Purple-to-blue gradients, neon edges, glow as decoration.
- Bloom haze over the whole frame, halos around silhouettes, lens flares, chromatic aberration.
- Global saturation boosts to fake richness.
- One roughness everywhere; visible texture tiling; noise grain as detail.
- Hex grids or circuit patterns as filler (hexagons are for command keys only).
- Emoji or mixed-weight icons; gradient text; centered-everything layouts; decorative text.

## 13. Judge rubric

The judge reads this bible and gives pairwise A/B verdicts, not 1-10
scores: the candidate (A) against the best-so-far (B), then the remaining gaps to the target. World
and HUD are judged separately.

Get the numbers first, per camera:
```
uv run --with 'numpy>=2.3' --with pillow python3 tools/viewer/judge_stats.py \
    CANDIDATE.png BEST.png TARGET.jpg --crop 0,0,1640,990    # full, follow; seats: whole frame
uv run --with 'numpy>=2.3' --with pillow python3 tools/viewer/art_bible/measure_targets.py \
    --check CANDIDATE.png --camera follow_s0                 # pass band, center, tokens
    # seat 3244: add --mirrored SEAT_3244_WORLD_MIRROR.png (section 3, "Seat band")
```

World rubric:

| # | Criterion | Weight | What wins |
|---|---|---|---|
| 1 | Value structure and readability | 35 | frame and center pass-band checks; section 3 value order holds; actors and station read at 900 px |
| 2 | Palette and material cohesion | 25 | snow and shadow tokens on target; cool light near target; one material language; no banned look |
| 3 | Lighting and atmosphere | 25 | one low key from the upper left, cool shadow, haze only at the edges, only emissives bloom |
| 4 | Actors and action readability | 15 | scientist over the size floor, role hue reads, blob shadow, action beat readable without text |

HUD rubric (own A/B against `hud_seat.jpg` and `hud_full.jpg`): kit fidelity to section 9 (40),
contrast floor measured over lit snow and over dark ground (30), copy rules (20), layout and spacing
(10).

Verdict format, one line per criterion and one overall:
```
camera: follow   pass band: A 9/12, B 7/12
A vs B: A (criterion 1: A p95 71.2 vs B 58.0, target 84.5; light share .12 vs .03, target .21)
overall: A, weighted 70/30
remaining gaps to target: cool light .02 vs .065; center p95 72 vs 81.5
```

Rules for the judge:
- Every claim about value, color or balance cites a number for A, B and the target.
- Look at the whole frame at full size and at 900 px before deciding. Name what you see.
- Never judge sun or shadow direction against `follow_s0.jpg` or `seat_3244.jpg` (section 2).
- Record each camera's pass-band hit count every round. A winner that lowers the hit count on any
  camera is not accepted, whatever the pairwise verdict.
- Every fifth round, also compare the best-so-far against the previous accepted best with the target
  in view, to catch drift away from the target.
- A candidate that improves the stats but breaks a hard constraint or adds a banned look loses.
- Ties go to B. The owner can veto any verdict.
