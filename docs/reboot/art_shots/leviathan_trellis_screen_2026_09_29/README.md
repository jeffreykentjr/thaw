# TRELLIS.2 leviathan form screen, 2026-09-29

**Decision:** retain this as a formed-source prototype, not a viewer asset. A
single image produced a coherent thick body, eye masses and open jaws in 102
seconds on the local AMD Radeon 8060S. In the recorded 900-pixel follow view,
the creature's current heading reduces the face to a dark narrow profile over
the outpost roof. Its jaw and eyes do not read at play size. A bounded ivory
face treatment made a small light mark without fixing that silhouette. No
runtime source, replay, or simulation state was changed.

The [single-view input](leviathan_input.png) was generated from an earlier
internal shape concept. It is a study input, not game art. [The isolated
output](formed_oblique.webp) shows what the image-to-3D model can form. The
matched native [accepted baseline](base_follow_900.webp), [generated
candidate](generated_follow_900.webp), and [ivory trial](ivory_follow_900.webp)
use the same camera, replay tick and binary. The [full-map](generated_full_900.webp)
and [focused fog](generated_fog_900.webp) frames confirm the same weak
play-scale read. The focused spectator frame is a visibility check, not a
human-seat capture. These screenshots are from the free `art_repel.thawrec`
fixture, not a historical model episode.

The local source is [Microsoft TRELLIS.2](https://github.com/microsoft/TRELLIS.2)
and its [official TRELLIS.2-4B model card](https://huggingface.co/microsoft/TRELLIS.2-4B).
Both code and model weights are declared MIT by Microsoft. The local
[trellis.cpp port](https://github.com/pwilkin/trellis.cpp) is also MIT. This
rights chain is clearer than the earlier shark scan's disputed archive label.
The output is still an unrigged generated mesh; this screen makes no claim
about animation readiness or final commercial suitability.

The input SHA-256 is
`ded6c4f6d18bd55f1e8a913188bf22cd3410c21e6e397ec8e591aae8a64ce862`.
The local output GLB SHA-256 was
`413925f57c561a0056317ef30f83323436babd8143956707f1448fa0feebe0df`:
145,308 faces, one textured mesh, 8.5 MB. The output was deliberately not
committed because the native visual gate failed. It had 1,910 disconnected
components and was not watertight, so a production deformation rig would
also need mesh cleanup or a separate low-density cage. The generated texture
did not create enough facial contrast at this size.

To regenerate the local proof with cached GGUF weights:

```sh
trellis-cli --image leviathan_input.png --output leviathan_512.glb \
  --models <TRELLIS.2 GGUF model directory> --backend Vulkan --require-gpu \
  --res 512 --seed 42 --steps 12 --atlas 1024 --tex-res 512 \
  --webp off --dump-bg
```

The asset-only native trial uniformly scaled this GLB by 55 and passed it as
`mesh/thaw_leviathan.glb` under `--asset-override`. It used
`thaw-viewer/tests/art_fixtures/art_repel.thawrec` SHA-256
`37e8698dcefd889a506377b8489f2b17876a0985852c07be2431ad78908fec0b`
at tick 71, 900 by 740 pixels, `--camera follow --follow 0 --zoom 2.3`,
`--paused --wait-frames 120`. The pinned native binary SHA-256 was
`e03b9bcdbbd0aae3edab5ce931da5ee5e7ab12b1f32616c7bff53ff966de0f9f`.
The ivory trial assigned a stone-colored material only to forward jaw and
skull-ridge faces. It was a reversible asset override, not a texture or
runtime change. Generation took 101.6 seconds; all six native screens loaded
without renderer errors.

Next, redesign the macro profile so the face and separated jaw arms remain
visible at the recorded heading and 900-pixel camera, with strong light-dark
landmarks and roof clearance. Only after that screen passes should work proceed
to decimation, a deformation cage, causal hover/attack motion, and full/follow/
restricted-seat checks. The current viewer leviathan remains the baseline.
