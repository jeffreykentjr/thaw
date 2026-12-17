# Integrated world frame for the arXiv first page

The [1920 by 1080 full-map frame](full_world_1920.png) shows the connected
station, formed scientist team, rigged leviathan, connected Rime/Glass terrain,
and operating condenser together in the shared native viewer. It replaces the
earlier paper overview image. The lower rocky slope and upper cliff still need
finer detail.

The source is `thaw-viewer/tests/art_fixtures/art_fauna.thawrec`, SHA-256
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`,
at tick 2000. It is a free scripted fixture, not a model-result episode. The
viewer was built from `wip/art-composite` at `7d7200c7`; the native executable
used for this capture had SHA-256
`0030f16e0c8a7b108994a49551b9c4b2e7d6e9c0fd24c991129f3da6408fc291`.
The capture ran on AMD RADV Vulkan with:

```sh
thaw-viewer --frames thaw-viewer/tests/art_fixtures/art_fauna.thawrec \
  --at-tick 2000 --camera full --paused --screenshot-size 1920x1080 \
  --wait-frames 120 --screenshot /tmp/thaw-final-combined-full-1920.png
```

The PNG SHA-256 is
`aaf0eb0e8730512055ab8f201dfcabc8adcaf7ad2c19e2d1b4dbe8b65c148ed7`.
On 2026-09-29 it was byte-identical to the arXiv paper's
`full_world_scripted.png`. The paper now uses the December capture in
`../paper_figures_2026_12_7de22455/`.
