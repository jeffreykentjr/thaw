# Visual and arXiv handoff checkpoint, 29 September 2026

> Superseded on 2026-10-01 by the [game-look handoff](ART_HANDOFF_2026_10_01.md),
> which is the current state of the viewer's look. The reboot branch named
> below has since merged into `main`. Kept as the record of this checkpoint.

Start from `reboot/manifesto` after the integrated CI run is green. The
current accepted viewer is recorded in the [four-camera integration
review](art_shots/integrated_checkpoint_2026_09_29/README.md); the broader
[visual review index](art_shots/README.md) links each accepted change and its
matched before and after images. The newest 42-page arXiv draft is
`output/pdf/thaw-arxiv-draft.pdf`, built from the latest platform manuscript
with updated first-page and replay screenshots. Its gates passed without an
edit to the manuscript text or captions for the image refresh.

The former remote `wip/art-composite` and `wip/handoff-integration` tips are
ancestors of this reboot checkpoint. The `wip/gather-contact`,
`wip/grazer-family`, `wip/rime-site-family`, `wip/rime_glass_macro_landform`,
and `wip/vent-cinder-art` branches were exploratory art spikes. Their accepted
pieces, if any, were integrated through the composite; their remaining unique
commits were held or rejected by the fixed-size scene reviews. They are
retired as production branches. The current work should begin from reboot
and the documented scene gate, without a branch-by-branch merge exercise.

## What this checkpoint closes

The integrated viewer now has the connected outpost, a shared Rime and Glass
terrain field, three formed role-colored scientist suits, the original
ridgeback stalker, a compact human field desk, station condenser motion,
better Cryo site placement, and camera-correct speaker labels. These are
replay-driven presentation changes; the attached fixed full, follow, and
restricted-seat captures show them together. The `wip/art-composite` source
tree had no uncommitted trial assets or code at integration. Do not revive the
rejected Glass cliff overlays, flat Cryo source reconstruction, or detached
station kit from their archived screenshots.

The current 900-pixel and 1080p frames remain short of a commercial game
presentation. The pale Rime foreground, broad smooth ground, and Glass basin
still lack a coherent connected scene. The crystal host and some other node
forms remain simple beside the formed station and suits. Work, threat, and
state-change motion often reads only through labels or thin effects; the
scientists remain small in full-map views. The HUD, audio, weather, and
event treatment still need a sustained game-feel pass. No commercial-quality
completion claim follows from this integration.

## Next production unit

Author one complete Rime-to-Glass route section as a single site: continuous
snow cap, exposed stratified face, basin bed, talus toe, intact road cut,
and mineral growth rooted in the bed. Use the actual public terrain heights
and the real Glass-visible restricted-seat camera. Approve the clay silhouette
at 900 pixels before adding scanned detail, textures, or another isolated
hero asset. Then review full, follow, and restricted-seat frames plus 10 to
20 seconds of ordinary-speed travel and Gather. Preserve the fog visibility
contract: a seat must not gain geometry, effects, or baked shadows from an
unseen state. The specific rejected attempts and why they failed are linked
from `STATUS.md` and `art_shots/glass_macro_wall_gate_2026_09_29/README.md`.

After that scene passes, the next jobs are the actual hand/tool/mineral
contact beat, role and fauna motion at play size, coherent materials across
all site families, and a human-play HUD and sound pass. Keep testing new work
at normal game scale instead of promoting isolated asset renders. For the
larger project sequence, use `STATUS.md`, `platform_roadmap.md`, and
`pixel_dataset_roadmap.md`; the pixel-observation controller remains an
assessment only until separately approved.

## Reproduce and extend

- Build from a fresh target tied to this sim and protocol revision; run the
  viewer's native release build and the arXiv `gates` target before pushing.
- `tools/viewer/scene_review.sh BIN OUTDIR` captures the fixed 1080p full,
  follow, and two restricted-seat images. Use `--asset-override DIR` for a
  Blender GLB trial without rebuilding the viewer.
- Check the accepted 900-pixel scene, ordinary-speed motion, genuine seat
  visibility, and Chromium WebGL2 before merging another visual slice.
- The official reboot branch, not a parked art or figure worktree, is the
  successor's base once the integration CI is green. The arXiv writing branch
  remains available to its paper owner.
