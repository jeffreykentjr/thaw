# Licensed field equipment spike, rejected

On 2026-09-27 we tried four meshes from the
[Arctic Station FPS Kit](https://3dassets.dev/packs/arctic-station-fps-kit),
whose publisher lists the pack as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
and AI made. We selected a weather balloon winch, ice core drill, sample rack,
and thermal camera, not its military assets. They were placed in resource
regions as static visual dressing and hidden until the seat knew the region.
The prototype did not change simulation state or action affordances.

The publisher's GLBs required `KHR_mesh_quantization` and, for three of the
four, `EXT_texture_webp`. Bevy 0.19 rejected those files. Re-exporting through
Blender 5.2.1 expanded the mesh data and embedded PNG textures, and the
adapted GLBs loaded without asset errors. This is a viable conversion path
for future licensed asset work.

The visual result failed the art gate. At 1920 by 1080 in the fixed fauna
replay, the equipment reads as isolated dark frames among the crystal cones
and as small specks on the full map. It has fine geometry up close but does
not make the resource site look occupied or raise the scene toward the
commercial target. We did not integrate the meshes or placement code.

| View | Before | Prototype |
|---|---|---|
| Rime Shelf follow, tick 217, scientist 0, zoom 2.1 | [PNG](art_shots/kitbash_rejected/rime_before_1080.png) | [PNG](art_shots/kitbash_rejected/rime_after_1080.png) |
| Full map, tick 2000 | [PNG](art_shots/commercial_paths_camera/world_1080.png) | [PNG](art_shots/kitbash_rejected/world_after_1080.png) |

Both views use `art_fauna.thawrec` at 1920 by 1080, captured with the native
Vulkan viewer on the AMD Radeon 8060S. The source viewer binary was 155.7 MB;
embedding the four converted meshes raised it to 160.8 MB. In a five-second
follow replay at tick 2000, resident memory was 357 MB before and 437 MB
with the kit. Visible 3D primitives rose from about 158,000 to 197,000.
Mean/p99 frame work was 3.12/4.39 ms before and 3.02/3.99 ms with the kit;
this short comparison does not establish a speed change. The memory cost is
real, while the visual benefit is too small.

Next: build one coherent resource site at node scale, with a clear silhouette,
ground contact and material language, and check it in full, follow and seat
views before expanding the asset count.
