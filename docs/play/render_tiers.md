# Render tiers

The viewer draws with one look (`thaw-viewer/assets/look.ron`) and a quality
preset per renderer: `full` for native and WebGPU, `webgl2` for the reduced
web build. This page records what the full tier adds on top of the shared
look and what it leaves out, with the reason for each. The code is
`thaw-viewer/src/render_tier.rs`; the values are `look.tier` and the preset
flags `ssao`, `contact_shadows` and `atmosphere`.

## What changed for a viewer

Only first person changes. The map, follow and seat cameras draw exactly as
before, also after a visit to first person: everything the tier adds (the
atmosphere entity, the sun's disk setting and contact shadows, SSAO and
contact shadows on the camera and the prepasses they bring, SMAA) is added
on entering first person and taken off on leaving it. Bevy 0.19 leaves the
atmosphere's render state on a camera that loses its settings (the sky pass
kept drawing over the frame and the sun stayed dimmed), so
`drop_stale_atmosphere` clears it in the render world.
`tools/viewer/ego_toggle_check.sh BIN` renders the seat's camera directly
and after the view key went into first person and back, and requires
identical pixels.

- **Sky.** On the full tier, first person draws its sky with Bevy's
  atmosphere (Hillaire's scattering LUTs) through a custom medium for the red
  dwarf's world: a gas that scatters blue and absorbs heavily, which gives a
  steel teal zenith, and a low, fine copper dust that scatters forward round
  the sun into a copper aureole. The red dwarf's disk and the cirrus streaks
  still come from the hand drawn sky, added over the atmosphere
  (`look::ego_sky_features_cubemap`), with the disk at 3x so the dust's glow
  does not wash it out. WebGL2 keeps the hand drawn cubemap sky, and so
  does any renderer where Bevy skips its atmosphere plugin (no compute
  shaders or storage textures): the viewer repeats Bevy's own check when
  the app finishes building (`AirSupport`), and without it the sky, the
  light compensation, the haze color and the sun disk setting all stay on
  the cubemap path.
- **Ground light.** Bevy dims each directional light on the ground by the
  air's transmittance toward it. The viewer raises the light's color by the
  same transmittance, integrated on the CPU for the same medium
  (`AtmosphereLook::transmittance`), so the ground is lit as on the other
  tiers. The transmittance LUT takes 256 samples (Bevy's default 40 steps
  over the thin dust layer and left the ground 1.3 L* too bright).
- **Haze.** The look's aerial fog stays the haze on the ground. The map spans
  only a few meters of the atmosphere's air (`world_per_meter` 100), so the
  atmosphere adds no haze of its own, and under it the fog takes
  `fog_color` `#c2d4e4`, measured to meet the atmosphere's horizon away from
  the sun.
- **SSAO** (native only): a soft dark contact where objects meet the ground
  and in creases close to the eye. First person then anti-aliases with SMAA
  High instead of 4x MSAA, since Bevy's SSAO needs MSAA off.
- **Contact shadows** (native and WebGPU): the sun marches the depth buffer
  6 units toward it in 32 steps. With the first values (16 steps, thickness
  0.1) they drew a toothed, dithered edge under the pole bases; at thickness
  0.5 and 32 steps the edge is clean.

Before and after, the sun side and the station, at eye level:
`docs/play/shots/render-tiers.jpg` (top: before, bottom: after).

## How to see it

```
thaw-viewer --frames thaw-viewer/tests/art_fixtures/art_thaw.thawrec --at-tick 3000 \
    --camera ego --ego-at 0.5,0.5,225,0,-20
THAW_LOOK_PRESET=webgl2 thaw-viewer ...      # the WebGL2 tier natively
```

On the web, `?camera=ego&follow=1` opens first person; `?renderer=webgpu`
gets the full tier's contact shadows and atmosphere.

## Measured

- Ground light with the atmosphere against without it, mean L* over three
  ground patches of one eye-level frame: +0.26, +0.30, +0.36 (61.49 to
  61.75 on the lit ground). The dataset frame (seat capture, tick 400):
  61.21 to 61.69 over the whole frame, sky included.
- Horizon seam, eye lifted 1200 units looking level away from the sun: sky
  at the horizon `rgb(157,172,187)`, fogged ground `rgb(154,167,179)`.
- Determinism (`CAMERA=all determinism_check.sh`): every still byte
  identical over three runs, every clip frame byte-equal or within the
  bloom tolerance.
- Void check (`ego_void_check.sh`, both worlds, 13 eyes, 8 headings):
  `EGO_VOID_OK`. The probe removes the atmosphere: it would draw over the
  probe's magenta and green alike, and it draws no geometry, so what the
  world covers is the same without it.
- Web (`web_check.py` on a `trunk build --release`): WebGPU and WebGL2 both
  load with no failed requests, exceptions or panics. The page opens on
  the title screen, so the check does not reach first person in the
  browser; the WebGPU atmosphere was not seen rendered there.
- Art-bible A/B (`ab_merge.sh`, main 67852d1bf against this branch): 46
  of 48 on both sides (full 12, follow 12, seat 3244 10, seat 1040 12).
  Every world frame (full, follow, both seats and the mirrored seat 3244)
  is byte identical; the seat 3244 frame with the HUD differs in 1 pixel.
- Leaving first person (`ego_toggle_check.sh`): the seat camera after the
  view key went into first person and back is byte identical to a direct
  capture (the first build of this branch differed in 918725 of 921600
  pixels).
- Frame time: see Limits.

## Not done, and why

- **SSAO and contact shadows on the map, follow and seat cameras.** Bevy
  0.19's SSAO divides its sample radius by view depth and its contact
  shadows march with the perspective near plane, so on an orthographic
  camera neither draws anything useful. Those cameras keep the shadow maps
  and the blob shadows.
- **SSAO's radius.** It is fixed in Bevy at 0.73 world units, about 7 cm at
  the scientist scale (18.6 units), so it shows only near the eye.
- **SSAO on WebGPU.** Bevy does not run it there.
- **TAA.** Tried in first person in place of MSAA and SMAA. It smoothed the
  contact shadow dither and edges, but `CAMERA=ego determinism_check.sh`
  failed: the fauna still differed in one run of three (8050 pixels,
  21388 bytes), where the same build without TAA was byte identical. TAA
  also blends the CPU particles (snow, steam), which write no motion
  vectors. It was removed; first person keeps 4x MSAA, or SMAA with SSAO.

## Limits

- Frame time could not be measured cleanly: about a dozen other viewers
  shared the GPU, and `--frame-stats 10` at 1920x1080 swung from 11 ms to
  65 ms for the same binary. The best runs: riding scientist 1 of
  art_thaw, 11.06 ms before and 15.73 ms after; facing the sun at the map
  middle, 16.56 ms before and 13.53 ms after. Rerun on an idle GPU before
  relying on the 16.7 ms budget.
- The red dwarf's disk now reads brighter and creamier than the hand drawn
  sky's copper disk: the atmosphere's light is added over the skybox, so
  the disk cannot be darker than the glow round it.
- The fill light, a second directional light, also scatters in the
  atmosphere, a faint cool glow opposite the sun.
- The atmosphere's sky and the hand drawn specular sky map (which lights
  reflections in first person) differ slightly in hue.


## Capture without bloom

For a native capture that needs to exclude bloom, derive a temporary look from
this checkout. Use the same derived file for every sample in the comparison.
This disables only the two quality presets' bloom switches; fog, exposure,
materials, camera, atmosphere and other renderer effects keep their values.
Run these commands from the repository root:

```sh
.venv/bin/python - <<'PYTHON'
from pathlib import Path
import re
source = Path("thaw-viewer/assets/look.ron").read_text()
look, count = re.subn(r"(?m)^(\s*bloom: )(?:true|false)(,)$", r"\g<1>false\2", source)
assert count == 2, "Inspect the quality presets before deriving a capture look"
output = Path(".cache/capture-profile/bloom-off.ron")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(look)
PYTHON
THAW_LOOK_FILE="$PWD/.cache/capture-profile/bloom-off.ron" \
  /absolute/path/to/thaw-viewer --seat-capture thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl \
  --at-seq 3244 --seat-play --paused --wait-frames 120 \
  --screenshot-size 1920x1080 --screenshot "$PWD/.cache/capture-profile/seat.png"
```

Replace the binary path with the matching build. Record that build, the source
revision, generated look, fixture, selected sequence and command with exported
captures. The usual [decoded-image checks](selfplay.md#capture-determinism-validation)
still apply, including their existing tolerances. This is a native file override;
browser builds embed their look and require a separate build to change it.

### October 5 diagnostic and limits

A free local check of the inherited still variance rendered twenty default-look
and twenty bloom-free captures at sequence 3244, with 120 settling frames and
1920 by 1080 output. Each group produced one decoded raster, zero differing
channel bytes and zero renderer errors. The two looks were compared within
their own groups. They are different looks.

The failure did not reproduce. This sample establishes neither a bloom root
cause nor determinism across states, devices or longer clips. The experimental
bloom branch remains unmerged; settling and mip initialization remain open if
the failure returns. The explicit bloom-free command is a capture fallback,
not a change to the accepted game look or a repair claim.

Reproduction, exact build and look hashes, full images, logs and per-file pixel
comparisons are retained once at
`~/Documents/scratch/thaw-radio-mesh-uploads/.cache/bloom-profile-probe/`.
The command and inputs are in `run.sh` and `context.txt`; `README.md` records
results and limits. No frozen paper files or paid services were changed.
