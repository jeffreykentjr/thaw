# Landscape dressing pass

The landscape geometry in `thaw-viewer/src/art/iso_dressing.rs` is original,
source-controlled procedural work. It uses no external mesh, texture, image,
or audio asset. Stable zone IDs select positions and shapes. The renderer
batches each zone's decoration into one mesh, so additional formations do
not add a draw call per stone or plant.

This pass gives the glacier a broken ridge vocabulary, vents a layered basalt
rim with hot fissures, and the moss hollow three growth silhouettes: branching
fronds, ochre reeds, and broad caps. Short ice ridges also sit at the outpost,
crystal sites, and warm hollow edge. Route clearance keeps the tactical lanes
visible. The forms are deliberately static. A focused seat sees a zone's
dressing only after that zone is known; no frame, resource quantity, hidden
fauna, or current terrain state is read by this module.

Review captures use the committed `art_fauna.thawrec`, `art_thaw.thawrec`,
`art_fog.thawrec`, and seat fixture through `tools/viewer/commercial_review.py`
at 1920 by 1080. The gallery and its manifest belong under
`docs/reboot/art_shots/commercial_landscape/` after the final visual check.

This is one landscape iteration, not full coverage of the terrain row in
`commercial_presentation.md`. Broad terrain color, surface water, weather,
lighting, changing frontier, and scene composition are separate passes.
