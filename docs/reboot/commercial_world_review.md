# State surfaces and route shoulders

This viewer pass makes recorded terrain states visible in the 3D world. One
mesh per zone carries the melt, exposed soil, floodwater or overgrowth
treatment. A batched mesh gives routes compacted snow shoulders. The patches
follow the existing heightfield and use only stable zone and route identifiers
for variation. They do not change the simulation or action surface.

The screenshots are actual native AMD Vulkan viewer captures from the
committed replay fixtures. Playback was paused at the named tick, with the
default full camera and 120 asset-loading frames. They show this branch before
the separate scientist, station and second UI passes are integrated.

| Scene | Image |
|---|---|
| Fauna fixture, tick 2000, with thawed regions and a flooded vent | [Full map](art_shots/commercial_world_fauna_2000.png) |
| Advancing front fixture, tick 9000 | [Full map](art_shots/commercial_world_front_9000.png) |

The first hard-edged patch design was rejected after capture because it read
as concentric targets. The committed version blends color and height into the
base terrain with deterministic noise. In focused fog, a zone's current state
surface is hidden unless that seat currently sees the zone. Remembered zones
retain the neutral heightfield; their state memory is still a future renderer
task. The route shoulders carry no hidden state.

This is a terrain legibility milestone, not a final world material system.
The large blue ice field, warm frontier transitions and water motion still
need further art and performance review in the integrated browser build.
