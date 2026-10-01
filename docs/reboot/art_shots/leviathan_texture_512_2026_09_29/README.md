# Leviathan texture-size screen, 29 September 2026

The [formed Leviathan milestone](../leviathan_rig_2026_09_29/README.md) shipped two packed 1024×1024 RGBA images in a 6,138,992-byte GLB. This bounded asset-only follow-up rescales both images to 512×512 in the packed editable Blender source. Geometry, armature, animation, materials, viewer source, simulation and replay remain unchanged. The re-exported GLB is 3,124,432 bytes (49.1% smaller) with 36,327 triangles.

The same pinned native binary loaded both the accepted GLB and the candidate through `--asset-override`. This avoids relying on which asset that already-built binary embedded. Both captures use `art_repel.thawrec` tick 700, Scientist 1 fog/follow at zoom 2.3, 120 waited frames, and the same 900×740 or 1920×1080 resolution.

| Size | 1024px baseline | 512px candidate |
| --- | --- | --- |
| 900×740 | [baseline](baseline_900.webp) | [candidate](candidate_900.webp) |
| 1920×1080 | [baseline](baseline_1920.webp) | [candidate](candidate_1920.webp) |

**Accepted:** the creature's face, wings, ribbed body and value separation look unchanged at both review sizes. At 900, 778 pixels differ by more than four RGB levels; at 1920, 8,057 do. These counts are evidence of a texture difference, not a quality metric. The animated/contact limitations in the earlier rig milestone remain.

The new packed source is `tools/viewer/source/thaw_leviathan_hover.blend`, SHA-256 `b8dd7c55ed2d3055901ff177ba80890b5620af2ceba9f05f4d681ed82e4e6649`. The production GLB SHA-256 is `5bf456007eb33c809cc4b334216ae937b43b058de9dbded3124f91a74e5f72e0`; the existing `tools/viewer/export_leviathan_rig.py` re-exports it byte for byte. The review binary SHA-256 was `e9b9517f479e83485cad72c89603314e0f7c55a2bc43116b68dccb6683fc6c50`, and replay SHA-256 was `37e8698dcefd889a506377b8489f2b17876a0985852c07be2431ad78908fec0b`.
