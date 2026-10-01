# Glacier and biome material review

These are native Bevy viewer captures at 1920 by 1080 pixels. The material
work started from `reboot/manifesto` at `dfe6c235`; its first pushed
checkpoint was `a9c5e1c5`.
It draws one pale glacier shelf with a continuous irregular border, low
fracture relief, and faceted ground colors in each known biome. No texture,
third-party asset, simulation change, or action change is involved.

| View | Earlier material baseline | Revised material |
|---|---|---|
| Full map, fauna fixture, tick 2000 | [Before](art_shots/commercial_materials_before_world_1080.png) | [After](art_shots/commercial_materials_world_1080.png) |
| Thaw front, economy fixture, tick 9000 | [Before](art_shots/commercial_materials_before_front_1080.png) | [After](art_shots/commercial_materials_front_1080.png) |

The [scientist follow frame](art_shots/commercial_materials_follow_1080.png)
shows the surface at play scale. The [focused fog frame](art_shots/commercial_materials_fog_1080.png)
shows the same neutral shelf over unknown ground, while known biome regions
are cut out of it. Ground decoration is batched by known zone. Dynamic thaw,
flood and overgrowth patches appear only for zones in current sight. The shelf
geometry draws from world coordinates and the view's known zone set. It never
uses the positions or resource types of unknown zones to make a gap.

The after viewer binary had SHA-256
`63e014b025655189837ade69ff6fe2d56b3320d294a4ef3ed4ba6185235db70d`.
The baseline binary had SHA-256
`a8dc9644bef12b8138eb0c0dc880971e817af888becdd9dfe0782c81a6e72a20`.
It used the prior material sources with an independent action effects worktree,
so the pair is a material review, not a pixel-identical code ablation.
The fixtures were `art_fauna.thawrec` SHA-256
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`,
`art_thaw.thawrec` SHA-256
`441d801baadb64b5eb7f65c928a8d79c085d833716d91d205ec28bad3a98663f`,
and `art_fog.thawrec` SHA-256
`69a878ba235f7d60d1e3da0972cc06082354dc0095c08f3e4aae55b39c6d7c5d`.
All captures used `--paused --wait-frames 120`; the fixed ticks, focus and
camera arguments are those in `tools/viewer/commercial_review.py`. These
replays are visual fixtures, not model experiment results.

The shelf and fracture pieces are two static meshes. Their shapes rebuild
only when the set of fog-known zones changes. The state patch mesh for a zone
still rebuilds only when its displayed terrain state or thaw step changes.
The current world retains the viewer's bright amber route inlay and native
flat-shaded geometry; this material pass establishes the broad ice-to-warm
value contrast for later polish.
