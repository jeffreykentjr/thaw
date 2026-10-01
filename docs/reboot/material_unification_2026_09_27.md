# Material unification for the isometric world

Status: production brief, 2026-09-27. The accepted look is grounded illustrated
3D, with the color meanings in `color_clarity_2026_09_27.md`. This brief turns
the owner's observation about mixed asset styles into a scene-wide build and
review rule. It adds no simulation, observation, or replay behavior.

## Current mismatch

The station and trellis plants carry localized surface detail, while many
neighboring objects show broad flat material colors and sharp polygon planes.
The fixed follow and full-map screenshots in `art_shots/iso_model_follow.png`
and `art_shots/erratic_trial_2026_09_27/` show the discontinuity most clearly
at Moss Hollow, the crystal field, and Vent Ridge. Scattering more faceted
stones made it worse. A uniform noisy overlay would leave the same form and
scale mismatch.

The counts below come from the checked-in GLB JSON chunks on 2026-09-27.
"Textured" means a material references a base-color image, not that its
complete PBR response is authored.

| Asset family | Current image-texture coverage | Consequence |
| --- | --- | --- |
| Station | 5 of 17 materials have base-color images; none have normal or packed roughness images | Stronger construction detail than nearby field equipment, with uneven finish inside the kit |
| Moss rocks | 1 of 1 material has base color, normal, and packed roughness images | Detailed CC0 scan contrasts with flat local rock forms |
| Trellis adult, juvenile, spent, frond | Each has one textured material | Rich organic detail sets a higher bar for adjacent ecology |
| Three scientists | 0 of 24 combined materials have images | Role color reads, but broad smooth panels and simple form remain conspicuous at follow scale |
| Grazer, stalker, leviathan | 0 of 18 combined materials have images; vertex color carries variation | Flat large forms beside textured vegetation |
| Cryo outcrop and Moss colony | 0 of 18 combined materials have images | Faceted mineral and authored organic forms do not share the surrounding material scale |
| Four transect field structures | 0 of 34 combined materials have images | Clean block colors do not inherit the station's worn metal, snow, and enamel finish |

The terrain uses the accepted, prefiltered snow aerial derivatives and color
state blending. It still lacks a compatible family of soil, scree, basalt,
ice, and route-edge surfaces. This audit concerns visible surface treatment;
triangles, anatomy, and placement need their own review.

## Shared visual contract

1. Keep the same broad palette and color semantics across every family.
   Scientist lemon, rose, and mint are identity accents; amber means heat or
   active station work; neutral stone and packed soil support routes. Preserve
   the two-value selection target. Albedo should not impersonate these cues.
2. Give each major surface a deliberate material response. At minimum it
   needs local color structure and roughness appropriate to its substance.
   Use normal detail where it changes the game-camera image. Small metal,
   glass, and ice parts may rely on shaped geometry and controlled highlights;
   a texture file is not a substitute for visible form.
3. Use a small, shared library: cold ice and snow, mineral rock and scree,
   damp soil, living Moss growth, worn painted metal, dark rubber, and suit
   fabric or composite. Reuse their value range, roughness hierarchy, and
   wear language across terrain, imported assets, and authored meshes.
4. Match detail scale at the camera. Establish texel density from a fixed
   1920 by 1080 follow view and keep it consistent by world scale or UV
   density. Prefilter and mip repeat textures to avoid the moire seen in the
   earlier 1K world-tile spike. Broad stains belong in geometry or macro
   masks; fine scratches and pores belong in the material.
5. Ground each family with contact and wear. Rock bases, root attachments,
   drift deposits, tire or foot work scars, frost on metal, and warm-side
   staining should explain why it occupies that terrain. These must follow
   the public surface and per-seat visibility rules.
6. Replace silhouettes that remain crude after a material pass. Crystal
   cones, Vent stacks, generic rocks, and simple body sections need authored
   shape families or carefully adapted rights-clean assets. Texture work
   cannot make a triangle field read as an eroded landform.

## Production order

First make one material reference plate and a fixed in-engine transect from
station through Moss to ice. Use the accepted station, scanned Moss rocks,
and trellis plants as reference anchors, then bring the ground, route edge,
one geological landmark, one field structure, and one scientist into the
same light and material range. Do not promote a single attractive GLB while
the surrounding frame still looks inconsistent.

Next, create a reproducible source-controlled material library. Keep editable
Blender or shader sources, bake compact atlases for authored GLBs, and retain
the source and rights of every imported or generated texture. Share atlases
within families and keep draw primitives, image memory, first load, and frame
time bounded for the desktop WebGL2 viewer. Generated imagery may be explored
for textures within the owner's stated small budget, with service terms and
cost recorded before use. Figurative generated images are not the target.

Roll the library across the remaining scientist, fauna, resource, station,
and landscape families, changing silhouettes at the same time when the fixed
camera shows that material alone is insufficient. The seat view needs honest
occlusion and no hidden biome detail. Each accepted family requires matched
full, follow, and restricted-seat frames, plus browser load and frame-time
review. Compare color and grayscale readability with the prior build. A
candidate that improves its close render but weakens the playable frame is
rejected with the images and diagnosis retained.

The next connected Moss and ice trial is the first opportunity to apply this
contract. Its acceptance gate includes coherent form, material response,
route and actor clearance, fog-safe placement, and a visible gain at full-map
and follow scale. The broader coverage ledger remains in
`commercial_presentation.md`.

## Asset residency and scene cost

Bevy 0.19 calculates mesh bounds and culls out-of-frustum draw work. This
does not unload an offscreen asset. Thaw currently embeds the authored GLBs
in the native executable and browser WASM with `include_bytes!` in
`thaw-viewer/src/main.rs`, then spawns the small scenario world on entering
`ViewState::Ready`. Fog visibility and zone batching protect the seat view and
reduce some draw work; they are not region streaming or distance LOD. On
2026-09-27 the checked-in viewer assets occupied about 23 MB on disk, of
which about 20 MB were GLBs. The decoded CPU and GPU footprint is larger and
must be measured, not inferred from compressed file size.

Every proposed family now records its GLB bytes, mesh primitives and
triangles, image dimensions and reuse, browser bundle bytes before and after
gzip, native load time and resident memory, native moving-frame mean and p99,
and Chromium first-load and moving-frame measurements when it passes the
visual gate. The fixed full, follow and restricted-seat captures are the
first gate: an asset outside all three cameras earns no runtime budget. A
single material atlas reused across a family is preferable to separate image
copies embedded in each GLB. The rejected scanned-glacier trial in
`art_shots/glacier_scan_trial_2026_09_27/` illustrates why: about 1.9 MB of
GLBs added 46 MB resident and barely changed the full-map frame.

If the world grows beyond this small fixed scenario, split terrain and
dressing into bounded camera-cullable chunks, instance repeated geometry, and
add distance LOD where it survives the art gate. Browser-scale content packs
should then move from the monolithic embedded WASM to versioned, lazily loaded
asset bundles with hashes carried by replay and pixel-export provenance.
That streaming change needs its own viewer and deterministic-export review;
frustum culling alone cannot reduce the initial download or resident world.

### Measured size candidates (2026-09-27)

- `thaw_moss_rocks.glb` embeds three 1024-square RGB PNGs totaling 3,005,936
  bytes. An in-memory 512-square Lanczos/PNG estimate was 760,767 bytes, about
  2.25 MB less in the embedded asset and about 9 MiB less in a mipped RGB
  texture-memory estimate. This is only a candidate: full, follow,
  restricted-seat, and close camera A/B must establish that detail survives
  before changing the accepted asset or its builder.
- A complete 748-frame fauna recording uses nine slot/species pairs while the
  eight-slot replay pool instantiates 24 species scene roots. A trial that
  prefiltered unused species variants in complete recordings and a complete
  seat capture kept fixed full, follow, and restricted-seat PNGs byte-identical.
  Eight alternating native samples showed no repeatable RSS or frame-time gain,
  so the runtime patch was rejected. Live feeds still need their full capacity.
  See `art_shots/viewer_fauna_variant_trial_2026_09_27/README.md`.
- Lossless PNG re-encoding is now integrated with the asset builders. It saved
  379,492 GLB bytes and 370,787 bytes in the optimized browser WASM under
  `gzip -9 -n`; exact native full, follow, and restricted-seat captures were
  unchanged. The compression-only change leaves decoded texture memory
  unchanged. See `viewer_asset_payload_2026_09_27.md` for hashes and checks.

The moss-rock downscale remains a visual-gated candidate. The accepted replay
slot-count pool reduction is separate from the rejected species-variant trial;
it is recorded in `art_shots/viewer_asset_residency_2026_09_27/README.md`.
The earlier guarded-write trial found no repeatable frame-time or
resident-memory gain.
