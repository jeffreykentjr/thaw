# Grounded scientist instrument trial, 2026-09-27

This trial is rejected. It changes no production viewer, simulation, seat,
or scientist asset. It followed the smaller material and fracture trials in
`scientist_action_trial_2026_09_27/` and tested a larger S0 work silhouette.

The [Blender builder](build_scientist_instrument.py) starts from the accepted
S0 editable suit (`thaw_scientist_surveyor_hero.blend`, SHA-256
`dbc53a51eda02aab5231ae608058adc34c36a0178ca05660570522ca739152fb`).
It mirrors the existing right-arm Interact pose onto the left arm so both
hands meet an asymmetric handle, then makes a long, rigid ice-core corer with
a light motor panel and a shaft reaching toward the mineral face. All added
geometry and materials are authored in the script. The underlying astronaut
source is CC0 as documented in `thaw-viewer/assets/LICENSES.md`; there are no
new external meshes or textures. The editable trial Blend and GLB are
rebuildable but were not committed because the native visual gate failed.

The isolated [runtime prototype](runtime_prototype.patch.gz) uses the own
Gather node ID and the node's current visibility before turning S0 toward a
fixed route-facing ice surface in that node's existing authored mesh. The
human-seat adapter takes this ID from its own action outcome. This patch is
not applied. From reboot commit `1d1320e6`, `gzip -dc
runtime_prototype.patch.gz | git apply` restores it for inspection. The
authored [node-face stage](node_face_stage.json) moves S0 to a plausible
approach in the same node and is art evidence, not a recorded sim episode.

The candidate release viewer built successfully and loaded its GLB. The
matched 1920 by 1080 captures used the accepted outcrop and follow S0 at
2.3x, then the real restricted seat fixture at tick 1872:

- [Play, tick 170](play_170.webp): the corer changes the figure's silhouette,
  but its shaft and tip disappear into the front bank. The pose does not
  communicate a probe touching ice.
- [Seat, tick 1872](seat_1872.webp): S0 turns toward the own Gather node 10,
  but the bank hides the contact again. The readable parts are a raised arm,
  pack and boxy motor.

The baseline viewer from exact `1d1320e6` had SHA-256
`195d9da89aac7607056dfcd3e91d0950b31851faea8de552b46b2eb674bdb9a9`;
the final trial binary had
`4866b22f9e5b04e0d110e2312cc8faab7a4251a8dd43cc28572cff626aba72ec`.
The rejected GLB had SHA-256
`6878f886c8472a9f764ccaf8ba5db9e6b975464d448223b45bdbd150128529ae`.
It would add 91,932 bytes, 676 triangles, and 17 primitives to S0, with the
same five clips and no images. Frame cost was not measured after this visual
failure.

The next interaction needs an outcrop with a clear reachable surface and a
tool pose designed with that surface. A generic shaft hidden by the current
crystal spires is not enough. Do not promote this GLB or the orientation
patch without a new play and restricted-seat visual gate.
