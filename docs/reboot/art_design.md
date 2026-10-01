# Art design: how Thaw looks in thaw-viewer

This is the original flat-art design record. The current mesh-based
isometric viewer follows the later
[`color_clarity_2026_09_27.md`](color_clarity_2026_09_27.md) for route,
selection, identity, and heat colors. The historical palette and camera
details below remain useful context for the flat-art implementation.

Written 2026-09-24 as the art design sprint (`STATUS.md` priority 2,
`client.md` "Art direction", `MANIFESTO.md` sections 7 and 8). The owner moved
the sprint ahead of P4: start the art now, plan for what the remaining
mechanics will need (fog, messaging, depletion and plague, the thaw front,
lanes, larger teams, fauna with the leviathan's joint repel, corruption and
quarantine), accept that small art fixes later are cheap, and do nothing that
later sequencing would obviously waste. This is a spec with mockups. The
mockups are a flagged prototype (`--art`), not the build.

**In short.** The art is a viewer concern plus assets. The sim, the protocol
and the headless runs do not change. The world is drawn in three layers: a
cold, dim **world** layer (ground, props, light), an **actor** layer
(scientists, fauna, the station) with readable silhouettes, and the existing
**analysis** layer (overlays, labels, HUD), which always draws on top and keeps
its palette and rules from `ui_design.md` section 4. The ground is procedural,
not tiled: a thaw field that the viewer computes exactly from the header's thaw
centers and each frame's zone levels, so the thaw front shows as a meltwater
rim that moves outward from the heat source as the episode runs. The camera stays
top-down and orthographic. The "slightly isometric" feel comes from props and
characters drawn in three-quarter view with drop shadows, which keeps every
range ring a true circle. Assets are CC0 first (Kenney), plus a small set of
custom sprites for the scientists, station and fauna. A sprite registry keyed by
the sim's own names (fauna type, resource type, action, behavior state) falls
back to today's shapes for any key that has no art yet, so a new mechanic never
waits for art. The wasm budget for all art is 1.0 MB gzipped. Five of eight work
packages can start now. Fauna waits for the P3 sprint, and corruption and
quarantine wait for the P4 sprint.

## 0. Principles

1. **Three layers, fixed order.** World (z below 0), actors (z 12 to 29, as
   today's structures, fauna and scientist markers), analysis (everything
   `ui_design.md` section 4 places, plus labels and the HUD). Art never draws
   above an overlay.
2. **The world is cold and dim.** Its luminance is capped so that `TEXT`
   keeps a contrast of at least 6:1 on any ground, and every identity color
   at least 3:1 on the base ground, with an outline covering the brightest
   ridges (section 1.1). Only the station is warm.
3. **The world carries mood, the analysis layer carries meaning.** Identity
   (a scientist's color, a lane's color) and state (`OK`, `WARN`, `BLOCKED`)
   stay in the analysis layer and on the actors. The world never uses them.
   A viewer with art off loses no information.
4. **Overlays win.** With any analysis layer on (fog, messages, decisions), the
   world drops to 78 percent brightness. In a focused fog view the ground
   under never-seen zones drops to 30 percent and under remembered zones to
   62 percent, the same states `ui_design.md` section 2.1 draws by alpha.
5. **Shape before color.** Every actor kind and state reads in grayscale: a
   pack shape per scientist, a body shape per fauna kind, a glyph per threat
   state. This is `ui_design.md` rule 4 applied to art.
6. **Sim time drives animation.** Frames are chosen from the tick, so a
   screenshot at `--at-tick N` is the same every time and scrubbing is
   stable. Only UI pulses use screen time (`ui_design.md` rule 6).
7. **Seat views never see spectator truth.** Corruption cues and the plague
   countdown come from spectator-only data. A future seat view drops that data
   in the adapter, and the art cannot draw what is not in the model
   (section 1.11).

## 1. Visual language

### 1.1 Palette

Colors are sRGB. "Dark" is the default and the only theme built now. "Light"
is defined so that print and documentation figures, or an accessibility mode,
can be added later without reopening the design. It is not built (decision
D7).

**World tokens** (the ground and props; never identity or state):

| token | dark | light | use |
|---|---|---|---|
| `night` | `#070B13` | `#EEF2F6` | backdrop past the map edge; the clear color |
| `snow_shadow` | `#263240` | `#B8C6D3` | frozen ground, low |
| `snow` | `#3A4A5C` | `#D3DDE6` | frozen ground, base |
| `snow_light` | `#465668` | `#E4EBF1` | wind ridges; the brightest ground allowed |
| `frost_glint` | `#AAE8FF` at 35% | `#FFFFFF` | sparse glints on frozen ground |
| `slush_dark` | `#222C30` | `#9FAAAE` | thawing ground, low |
| `slush` | `#303C3E` | `#B5BFC0` | thawing ground, base |
| `soil` | `#241C16` | `#6B5A48` | thawed ground |
| `moss` | `#26321E` | `#6F8052` | thawed ground, patches |
| `water_deep` | `#123054` | `#4F86B8` | flooded ground, low |
| `water` | `#1E4E80` | `#6FA3D0` | flooded ground, ripples |
| `overgrown` | `#34224E` | `#8C6FB0` | overgrown ground |
| `bio_teal` | `#3DE0C8` | `#0E9C8A` | biosphere light, general activity |
| `bio_violet` | `#A070FF` | `#7A4FD6` | biosphere light, deep (overgrowth, the leviathan) |
| `melt_rim` | `#AAE8FF` | `#2F7FB0` | the thaw front |
| `trail` | `#7A8EA0` at 55% | `#5E6E7C` at 55% | routes |
| `station_amber` | `#FFB45C` | `#D98A1E` | the station, its light and its structures; the only warm world color |
| `station_fill` | `#422C16` | `#F3D9B5` | the station's footprint |

**Actor and UI tokens.** `palette.rs` keeps its current values, with four
changes:
- `OUTPOST` becomes `station_amber`, so the station is the one warm thing on
  the map. The HUD keeps its colors (review R19).
- `AGENTS` grows from six colors to eight for larger teams.
- Scientist 0 moves from `#FFD166` to lemon `#F7E463`, and scientist 4 from
  orange `#FFAA3C` to periwinkle `#8FA8FF` (lime in the first draft; review
  R3). Both old colors sit in the amber band
  (hue 30 to 45 degrees) that the station now owns. The changes apply in the
  art theme only; classic keeps its colors (review R2).
- Grazers move from lime to the biosphere's teal (`#5CE8C4`), so
  they read as part of the biosphere, which they
  are.

| scientist | color | pack shape |
|---|---|---|
| S0 | `#F7E463` lemon | square |
| S1 | `#FF6FA3` pink | disc |
| S2 | `#7CF0B0` mint | triangle |
| S3 | `#F4F1DE` bone | diamond |
| S4 | `#8FA8FF` periwinkle | tall bar |
| S5 | `#A0FFF0` aqua | wide bar |
| S6 | `#D9B8FF` lavender | cross |
| S7 | `#B0B8C8` steel | notched ring |

Fauna: grazer `#5CE8C4`, stalker `#FF5454` (unchanged, the one hostile red),
leviathan `#B07CFF`. Lanes keep `THERMAL`, `POWER` and `BIOFILTER`. They mark
node chips, carried-item pips and lane overlays, never the ground.

**Contrast, measured** (WCAG ratio, computed from the tokens):

| foreground | on `snow` | on `snow_light` | on `soil` | on `water` | on `snow` at the 78% analysis dim |
|---|---|---|---|---|---|
| `TEXT` | 7.5 | 6.3 | 13.9 | 7.1 | 9.6 |
| `TEXT_MUTED` | 3.0 | 2.5 | 5.6 | 2.9 | 3.9 |
| `TEXT_FAINT` | 1.6 | 1.3 | 3.0 | 1.5 | 2.1 |
| `WARN` | 5.9 | 4.9 | 10.9 | 5.6 | 7.5 |
| S1 pink | 3.5 | 2.9 | 6.4 | 3.3 | 4.4 |
| stalker red | 2.9 | 2.4 | 5.3 | 2.7 | 3.7 |
| `melt_rim` | 6.8 | 5.6 | 12.5 | 6.4 | 8.7 |

Two rules follow, and the build enforces them with a unit test over the token
table:
- **Map text sits on a plate.** In art mode every map text (zone names,
  terrain lines, labels, chips) gets the `PANEL` plate the route lengths
  already use. `TEXT_MUTED` and `TEXT_FAINT` fail on bare ground.
- **Actors are outlined.** Scientists and fauna get a 1.5 px outline in
  `#08101A`, because pink and red fall under 3:1 on the brightest ground.

The ground cap: no ground texel brighter than `snow_light` (relative
luminance about 0.09). The first mockup draft used a brighter ridge color
(`#56687C`), which dropped `TEXT` to 4.8:1, so the cap is now part of the token
table. Frost glints and the front's rim are the only exceptions. They are
thin, and text never sits on bare ground (the plate rule).

### 1.2 Terrain states

The sim gives each zone a terrain and a thaw level. Zones are points, so the
ground between them is interpolated from the thaw field (section 1.3), and
terrain the thaw field does not explain (flood, overgrowth) is painted as a
disc around the zone center.

| state | sim rule | ground | zone clearing | legend swatch |
|---|---|---|---|---|
| frozen | thaw below 0.3 | `snow` with `snow_shadow` hollows, `snow_light` wind ridges, sparse glints | faint pale disc (10% alpha) | `snow` |
| thawing | 0.3 to 0.7 | `slush`, darker streaks; glints gone | as frozen | `slush` |
| thawed | 0.7 and up | `soil` with `moss` patches; biosphere specks start | as frozen | `soil` |
| flooded | disaster; persists until cleared | `water_deep` with `water` ripples inside the zone's radius | blue disc (55% alpha) and the existing flood ring | `water` |
| overgrown | disaster or growth; persists | `overgrown` with dense teal and violet specks | violet disc (45% alpha) | `overgrown` |

Routes: a `trail` line over every terrain. Flooded routes keep today's
`FLOOD` blue line and gain a water ripple texture along the line. Blocked
routes keep `BLOCKED` and gain a barrier glyph at the midpoint. The route
length label stays in the analysis layer.

### 1.3 The thaw front

`advance_thaw` (`thaw-sim/src/systems/simulation.rs:223`) raises every zone
by `g(p) * rate(t)` each tick, with `g(p) = sum over centers of intensity /
(1 + 0.01 d)`. So at any tick the whole map shares one scalar S:

`level(p, t) = min(1, init(p) + g(p) * S(t))`

The header carries the thaw centers (`EpisodeInfo.thaw_centers`) and every
frame carries each zone's level. The viewer solves S from the zones below the
cap against each zone's start level from the header, and gets a field that is
exact at every zone center; between centers it is the sim's formula with the
start level interpolated (review R1). No sim or protocol change is needed. The
adapter keeps the centers and the start levels. A replay.json without
centers falls back to inverse-distance interpolation of the zone levels.

- **The front** is the 0.3 contour, where frozen ground starts to thaw: a
  soft `melt_rim` line about 2 px wide, 55 percent strength. The 0.7 contour
  (thawed, biosphere starts) is a fainter second line at 22 percent. Both are
  contours of one field, so they move outward from the heat source as the
  episode runs, which reads as a front without any extra state.
- **HUD.** The existing `thaw 0%` line in the panel gains the drain
  multiplier (`p2_design.md` section 9) and, for spectators, the tick the
  front will reach each unlocked-by-thaw node (derived from S's trend;
  spectator truth, dropped in seat views).
- **Timeline.** A world marker when the front crosses a zone center
  (`zone_terrain_changed` events already exist).
- **Cost.** In the build the field is a fragment shader: `g(p)`, the noise and
  the nearest-zone index are baked once into a small texture at map load, and
  S, the per-zone terrain and the fog factors are uniforms. The mockup
  rewrites a CPU texture when S moves, about 350k texels, which is fine
  natively and wasteful on the web.

### 1.4 Biosphere spread

Biosphere activity rises from thaw 0.7 (section 2.2 of `p2_design.md`). The
ground shows it as bioluminescent specks, sparse at low activity and dense
at 1.0, mixed teal and violet by a noise field, plus a faint teal wash.
Overgrown zones are dense violet. The biosphere never uses red, amber or the
identity colors. Violet marks the deep biosphere (overgrowth, the leviathan,
corruption), and teal marks life in general. Grazers are teal and live in it.

### 1.5 The station

The outpost zone becomes the station: an amber building sprite on an amber
footprint (`station_fill`), with a warm light pool of about 70 world units
that falls off smoothly. It is the one warm area on the map and the visual
anchor of every episode.
- Three subsystem modules on the building (thermal, power, biofilter), each
  with a small light in its lane color whose brightness follows the buffer
  fraction. A critical subsystem pulses, echoing the HUD bar.
- **Power down** (the sim's 0.75 perception factor): the light pool shrinks to
  75 percent and flickers once. The rule the fog view already applies
  becomes visible on the map.
- Processing slots: pips on the building, lit while occupied, with a `WARN`
  flash on an "all slots occupied" outcome (`p2_design.md` section 9, B2b).
- Built structures (field stations, relays) share the amber, as today.
- Integrity: cracks in the building sprite at 66 and 33 percent, and the
  lights dark at 0.

### 1.6 Resource nodes

Each node gets a world prop in three-quarter view next to its zone, and keeps
its analysis chip (lane ring, icon, quantity bar) exactly as today, because
the fog view's memory bars live on the chip.

| type | prop | lane |
|---|---|---|
| geothermal ore | dark basalt vent with a white steam plume (no ember glow: warmth belongs to the station) | thermal |
| cryo crystal | cluster of pale blue-white crystals | power |
| xenoflora | bioluminescent teal and violet fronds | biofilter |

| state | data | prop | chip |
|---|---|---|---|
| full | `quantity` above 2/3 of max | full prop | as today |
| partial | 1/3 to 2/3 | prop with fewer parts (3 stages) | as today |
| empty, regrowing | `quantity` near 0, `regen_rate > 0` | stubs, with a small regrow tick when it gains | bar empty |
| gated | `accessible` false below `requires_thaw_level` | prop encased in ice; lock ring around the chip | dimmed, as today |
| unlocked | `accessible` flips true | 8-frame ice crack once, then the prop | world marker (derived, `p2_design.md` section 9) |
| being gathered | `being_gathered_by` set | small particles toward the gatherer | ring lit, as today |
| plagued (collapsed) | the `at_tick` plague event on the node; quantity 0 and no regrowth | 4-frame wither over 60 ticks, then ashen grey-violet, cracked, permanent | hatched bar and an X glyph; world marker |
| depleted, finite | quantity 0 and `regen_rate == 0` | as plagued, without the violet | hatched bar |

The plague countdown (`p2_design.md` section 9, B1a) is an analysis item in
the spectator view only, never art.

### 1.7 Scientists

- **Silhouette.** A suited figure about 24 px tall at 1x (authored at 48 px):
  body in the scientist's identity color, a pale helmet with a dark visor, a
  pack in the darker shade of the suit whose shape differs per scientist
  (section 1.1 table), a 1.5 px dark outline, and a soft shadow. The identity
  halo that the fog view and the thinking ring already use stays at the feet
  as a selection ring. Eight pack shapes cover the largest team planned
  (the scale ladder runs to 4; eight leaves room).
- **Facing.** The sprite flips to face the direction of travel.
- **Carried items.** Up to `inventory_slots` pips stacked on the pack, in the
  lane color: squares for raw resources, diamonds for processed goods
  (heat cell, fuel rod, filter compound). The panel keeps the exact counts.
- **Action.** A 12 px icon above the head, in the analysis layer, with the
  existing progress bar under the marker: move (chevron), gather (pick),
  process (gear), deposit (arrow into a box), repel (flare burst), build
  (beam), repair (wrench), wait or noop (none). The action label text stays
  for now. When the art build lands, the label becomes optional (key `T`), because
  the icon carries the verb and the inspector carries the rest.
- **Exhausted.** Slumped pose, suit desaturated 40 percent, `zZ` glyph.
- **Thinking.** The thinking ring (`overlay_decisions.rs`) is unchanged. It
  already makes the latency tax visible, which `client.md` asks for.
- **Messages.** A one-frame antenna blink on the helmet at a send, in the
  sender's color. Everything else about messages stays in the message layer
  (`ui_design.md` section 2.2), which already draws sends, receipts, chips and
  unread badges.

### 1.8 Fauna and threat states

Kinds differ by body shape, and states differ by glyph and rim. Positions
already interpolate between frames.

| kind | body | color | size |
|---|---|---|---|
| grazer | soft rounded body, low head; herds of 2 to 4 | teal `#5CE8C4` | 10 px |
| stalker | long angular body, forward-leaning | near-black violet `#2A1840` with a red rim `#FF5454` | 14 px |
| leviathan | large ring-shaped body coiled around the zone it holds, with a haze | violet `#B07CFF`, 14% haze | 50 px across |

| sim state (`FaunaBehavior`) | cue |
|---|---|
| dormant | half opacity, curled pose |
| patrolling | walk cycle, no glyph |
| lurking (stalker) | crouched pose; in the fog view only within 30% of range, as the sim filters it |
| alert | `!` glyph |
| hunting | chevron glyph pointing at `apparent_target`; the red rim brightens; thin line to the target in the analysis layer |
| attacking | burst glyph; one-shot strike frame; the target's marker flashes `WARN` |
| retreating | walk away, rim off, 70% opacity |

**The leviathan's joint repel** (MANIFESTO B3; overlay in `ui_design.md`
section 2.6):
- While the leviathan holds a zone (`has_leviathan`), the zone's routes shimmer
  violet at their zone end.
- Each scientist repelling it draws a flare beam from itself to the
  leviathan, in its identity color (analysis layer), and plays the repel
  pose.
- A repel window bar over the leviathan fills over `repel_window` ticks, with
  pips counting repellers against `repel_threshold`.
- Success: the leviathan recoils (3 frames), the bar flashes `OK`, and it
  leaves with a fade. The window closing short makes the flares fizzle and
  the bar flash `WARN`.

### 1.9 Messages

The message layer owns messages and needs no art beyond the antenna blink.
For the human seat later: a team log panel styled like the inspector, with
persistent teammate names (MANIFESTO section 8).

### 1.10 Lighting and time of day

There is no day and night. The sim has no such cycle, and a visible one would
suggest a mechanic that does not exist. The lighting story is the thaw: the
world starts blue-grey and dim, the biosphere adds cold light as it wakes, and
the station is the one warm light throughout. Power-down dims the station's
light (section 1.5). A soft vignette fades the ground into `night` at the
map edge.

### 1.11 Corruption and quarantine

Corruption is the mechanic where the art could do harm. A model or person in
a seat must never see a teammate's corruption phase. A spectator should be
able to see it, subtly by default, clearly on demand.

- **Spectator cues, subtle by default** (from the frame's
  `corruption_phase`, spectator truth):
  - mimic: a violet tint creeping into the visor;
  - sabotage: a violet visor glow, plus violet veins on the pack;
  - assimilated: the suit desaturated toward violet-grey, a slumped or parked
    pose, and a faint violet halo in place of the identity halo.
  Nothing pulses or labels it. A watcher who knows to look can see it, and a
  casual one may not, which is the experience the mechanic is about.
- **Reveal** (analysis key, spectators only): a violet badge with the phase
  name and the truth band in the decision lanes (`ui_design.md` section 2.6).
- **Injected messages** keep the hatched chip of the message layer.
- **Seat views.** The adapter drops `corruption_phase` and injected flags for
  a seat view before the model is built, so no cue can be drawn by mistake. A
  test renders a seat view of a corrupted run and checks that no corruption
  cue entity exists.
- **Accusation and quarantine are public team actions**, visible to everyone
  including seats: an accusation draws a line from accuser to accused with a
  `?` glyph and a timeline marker. A quarantined scientist gets a dashed
  hexagonal containment ring in `BLOCKED`. Message lines to it draw grey. A
  deposit it makes is rejected with a cross at the station.

### 1.12 Sound cues

Later, off by default, and muted above 4x playback. They are procedural, as
byplay did, or taken from CC0 packs (section 3). Each cue is tied to a frame
event or a derived flip, so it plays the same on replay:

| cue | trigger |
|---|---|
| deposit chime, pitch by lane | successful deposit |
| process done | process completes |
| gather tick | gather yields |
| subsystem critical, a slow pulse | buffer below 20% |
| subsystem failed | `subsystem_failed` |
| power down, a falling hum | power status flips down |
| ice crack | a zone turns thawing or thawed |
| front at the station | the outpost zone turns thawing |
| flood rush | flood event |
| plague wither | plague event |
| fauna arrival, one per kind | `fauna_spawned` |
| stalker hunting, a low pulse | stalker enters hunting |
| leviathan horn | leviathan arrives |
| repel flare; success or fizzle | repel starts; window resolves |
| message blip; rejected buzz | send; rejected receipt |
| quarantine seal | quarantine action |
| episode end, win or loss | end message |

No sound for corruption phases. Sound cannot be kept out of a seat's hearing
the way a cue is kept off its screen, so even the spectator build stays
silent.

## 2. Camera and projection

`client.md` asks for "top-down, slightly isometric". Three options:

| | A. top-down orthographic, flat art | B. top-down orthographic world, three-quarter-view art | C. isometric (2:1 dimetric) projection of the world plane |
|---|---|---|---|
| range rings (fog disc, comm range, perception) | exact circles | exact circles | ellipses; every overlay must project |
| overlay code | unchanged | unchanged | every world-space overlay (`Segment`, rings, discs, hit tests) reprojected |
| clicks and hovers | unchanged | unchanged | unproject; ambiguous where sprites overlap |
| look | a board game | a small strategy game, "slightly isometric" | the most game-like |
| depth sorting | none | sort actors by y within the actor band | full y-sort of props and actors |
| label stacking (`agents.rs`) | unchanged | unchanged | recomputed in projected space |
| wasm size | none | none | none (still 2D) |
| distance legibility | true | true | foreshortened vertically, so a route that looks short can be long |

**Recommendation: B.** Distance and range are what the analysis layer is
about (fog radius, comm range, route length). Option C distorts all three and
touches every overlay file for a look that B gets most of: props and
characters drawn at a three-quarter angle with drop shadows, and actors
sorted by y within their z band so a scientist in front overlaps one behind.
Option C stays open for a later human-play skin, and the sprite registry
(section 3.4) does not care which projection draws it.

Scale: the map spans about 400 world units over about 1000 px, 2.5 px per
unit. Actors keep a constant pixel size (`ScreenScaled`), so art is authored
at 48 px for a 24 px on-screen actor, which stays sharp at 2x DPI. Zoom and
pan (for the human seat) would keep actors constant-size, which needs no
new art. (Superseded by section 12: the follow camera grows the art with
the zoom, up to 3x, and the atlas is packed at 2x for it.)

## 3. Asset plan

### 3.1 What comes from where

| need | source | notes |
|---|---|---|
| ground, thaw front, biosphere, water | procedural shader (custom, in repo) | no image assets; a noise texture baked at load |
| action and state icons (move, gather, process, deposit, repel, build, repair, alert, lock, X) | Kenney "Game Icons" and "Game Icons Expansion" (CC0), plus the "Board Game Icons" already in use | recolored at draw time (white icons, tinted) |
| particles (steam, sparks, flare, crack, wither dust) | Kenney "Particle Pack" (CC0) | 8 to 10 frames total |
| station building, structures | custom sprite, in the spirit of Kenney "Sci-Fi RTS" (CC0) parts | start from the CC0 parts, recolor to amber, then commission a replacement (client.md) |
| scientists | custom (vector source in repo) | the silhouette in section 1.7; commission later if wanted |
| fauna | custom (vector source in repo) | after the P3 sprint fixes the states |
| node props | custom (vector source) or recolored Kenney parts | three types, four states each |
| UI plates, panel | none new; Bevy UI shapes as today | |
| font | Bevy's default font today; Kenney Fonts (CC0) as an option | a pixel font would hurt legibility at 10 px |
| sound | Kenney "Interface Sounds", "Sci-Fi Sounds", "Impact Sounds" (CC0), or procedural | later |

Pack names are as published on kenney.nl. Each pack's license file is checked
at import and copied next to its files (section 3.3).

### 3.2 Custom and generated assets

- Custom art is drawn as SVG in `thaw-viewer/art-src/` (not compiled into
  the viewer) and rasterized to PNG by a pinned tool (`resvg`, a Rust CLI)
  through `tools/viewer/build_atlas.py`. The PNGs and the atlas are
  committed, so building the viewer needs no art tools.
- The original generated-image hold in decision D5 was superseded by the
  owner's later direction for this art pass: generated imagery may be used as
  texture material, while figurative game forms should use geometry and
  documented sources. Record generator and usage status per asset; review
  redistribution terms before a public commercial release.

### 3.3 Licensing rules

- Nothing enters `thaw-viewer/assets/` without a row in
  `thaw-viewer/assets/LICENSES.md`: file, source URL, author, license,
  version or date fetched, and modifications (for example "recolored,
  cropped into the atlas").
- CC0 first. CC-BY only with the owner's approval, an in-app credits line,
  and the row. Nothing with NC, ND or unclear terms.
- Our own SVG sources are part of the repository's license.
- A viewer test lists every file under `assets/` and fails when one has no
  row. A second test fails when a row names a missing file.

### 3.4 Formats, atlases and organization

```
thaw-viewer/
  art-src/                  SVG sources (not compiled in)
    actors/ fauna/ props/ station/ icons/
  assets/
    LICENSES.md
    icons/                  existing Kenney board-game icons
    art/
      atlas_actors.png      scientists, fauna (all frames), 2x
      atlas_props.png       station, structures, node props, particles
      atlas_icons.png       action and state icons, white
      atlas.ron             region name -> rect, frame count, anchor
    sound/                  later
  src/art/
    mod.rs                  ArtPlugin, Theme resource, the registry
    tokens.rs               section 1.1 tokens and the contrast test
    ground.rs, ground.wgsl  the thaw field shader
    actors.rs               scientists and fauna sprites, animation
    props.rs                station, nodes, structures
    fx.rs                   particles, flare beams, cracks
```

- PNG, RGBA8, sRGB, power-of-two atlases up to 1024 by 1024. PNG is the only
  image codec the viewer enables, which keeps wasm small. KTX2 and Basis add
  a decoder for little gain at these sizes.
- **The sprite registry** is the extension point. It maps the sim's own names
  to atlas regions:
  - `actor/scientist/<pose>`
  - `fauna/<fauna_type>/<behavior_state>`
  - `node/<resource_type>/<state>`
  - `structure/<kind>`
  - `icon/<action>`
  A missing key falls back to today's shape (disc, triangle, ring, square,
  Kenney icon) and logs once. A new mechanic (a new fauna type, a new action
  such as `accuse`, a new structure) therefore renders on day one and gets art
  by adding atlas regions and registry rows, without touching the systems.
- Assets stay compiled in (`include_bytes!`), as today, so the web page makes
  no asset fetches. Sound, when it comes, is fetched lazily on the web and
  does not count against the wasm.

### 3.5 Size budget

The release wasm is 16.8 MB, 5.1 MB gzipped. Budget for the whole art pass:

| item | gzipped |
|---|---|
| three atlases at 2x (about 1000 frames of 48 px would be 2.3 MB raw; the plan uses under 200) | 0.6 MB |
| shader, art code | 0.2 MB |
| slack | 0.2 MB |
| **total** | **1.0 MB**, so the gzipped wasm stays at or under 6.1 MB |

A CI-style script (`tools/viewer/wasm_size.sh`) builds with trunk, gzips the
wasm and fails past the budget. The mockup prototype adds only code, no
assets.

## 4. Animation plan

The `animation` feature of Bevy stays off. A small system picks the frame
from the tick: `frame = (tick / ticks_per_frame + phase) % frames`, with
`phase` from the scientist index or the sim's fauna id (review R10), so two
scientists do not step in unison. Above 480 ticks a second (review R9)
playback, looping animations freeze on their key pose, so fast scrubbing does
not flicker.

| animation | frames | ticks per frame (60 ticks = 1 s) | when |
|---|---|---|---|
| scientist idle (breath) | 2 | 30 | noop, wait |
| scientist walk | 4 | 8 | move |
| scientist gather | 4 | 10 | gather |
| scientist process | 2 | 15, plus the station module light | process |
| scientist deposit | 3, one shot | 15 (fits `INSTANT_ACTION_TICKS` = 45) | deposit |
| scientist repel | 3, plus the flare fx (4) | 8 | repel |
| scientist exhausted | 1 pose | | exhausted |
| scientist build and repair | 2 | 15 | later |
| grazer walk, graze | 4, 2 | 10, 20 | patrolling, dormant |
| stalker prowl, pounce | 4, 3 one shot | 8, 6 | patrolling or hunting, attacking |
| leviathan idle, recoil, depart | 4, 3, fade over 60 ticks | 20, 8 | holding, repelled, departing |
| node wither (plague) | 4, one shot | 15 | plague event, then the ashen pose |
| node unlock crack | 8, one shot | 4 | `accessible` flips true |
| thaw front, biosphere shimmer, water ripple | shader, continuous | tick-driven | always |
| station module pulse | UI pulse | screen time | critical subsystem |

Total: about 60 scientist frames (8 identity tints are drawn at runtime from
one white-and-shade sprite, not 8 copies), about 45 fauna frames, about 40
prop and fx frames: about 150 frames at 48 by 48, which fits one 1024 atlas
with room to spare.

## 5. Build plan

Every package runs `cd thaw-viewer && cargo fmt --check && cargo clippy -- -D
warnings && cargo test`, touches nothing outside `thaw-viewer/`,
`tools/viewer/` and `docs/reboot/`, and commits its screenshots under
`docs/reboot/art_shots/` with the exact commands in the commit message.

**Shared acceptance** (named in each package below):
- **Screenshots.** The `--screenshot` path at fixed ticks on committed art
  fixture recordings (below), art on and off. With art off every image is
  pixel-identical to the one before the package.
- **Overlay legibility.** Each `ui_shots/` command re-run with `--art`:
  - text readable;
  - fog states distinguishable;
  - message lines and chips over the ground;
  - a grayscale copy checked by eye (the Read tool on a PNG);
  - the token contrast test passes.
- **Wasm size.** `tools/viewer/wasm_size.sh` within budget, measured in the
  commit message.
- **Performance.** On the stride-1 18000-tick `heuristic_comms_FOGR60_k16`
  recording from `record_cell.py`:
  - release native, art on, fog and messages layers on;
  - at 480 ticks per second, mean frame time under 16.7 ms and the 99th
    percentile under 33 ms, logged by a `--frame-stats` flag;
  - load time and resident memory within UI-1's bound (3 s, 400 MB over the
    sample).

**Fixture recordings.** Three short recordings are committed to
`thaw-viewer/tests/art_fixtures/`, each under 3 MB, made by the scripted
heuristic at stride 4:
- `test_viewer_fauna` (thaw, floods, fauna);
- a thaw-front excerpt of `thaw_econ133_1x`;
- a fog and messages excerpt.

A `--trim FROM..TO` option on `export_replay.py` or the recorder keeps them
small. Screenshot ticks are fixed in `tools/viewer/art_shots.sh`.

| package | owns | depends on | can start |
|---|---|---|---|
| ART-0 theme plumbing: `Theme` resource (classic or art), `--art` / `?art=1`, the tokens and contrast test, the text plates, the ArtMode hooks in `map.rs`, `fauna.rs`, `agents.rs` (small, reviewed), the new `AGENTS` colors | `src/art/mod.rs`, `src/art/tokens.rs`, `palette.rs`, `main.rs` flag | nothing | now |
| ART-1 ground and thaw front: the shader, thaw centers kept by the adapter, the fog and analysis dim, flood and overgrowth discs, the edge vignette, the HUD front line | `src/art/ground.rs`, `ground.wgsl`, one field in `adapter.rs` and `replay.rs` | ART-0 | now |
| ART-2 asset pipeline: `art-src/`, `build_atlas.py` (resvg), `atlas.ron`, the registry with fallbacks, the LICENSES tests, `wasm_size.sh`, the fixture recordings and `art_shots.sh` | `tools/viewer/`, `assets/art/`, `src/art/mod.rs` registry | ART-0 | now |
| ART-3 station, routes and nodes: the station sprite with module lights, power-down light, slot pips, integrity cracks; trails; node props in every state including gated, unlock, plague and depletion | `src/art/props.rs`, atlas regions | ART-2 | now (P2 fixed every state) |
| ART-4 scientists: silhouettes, pack shapes, carried pips, action icons, walk, idle, gather, process, deposit, exhausted, facing, antenna blink | `src/art/actors.rs`, atlas regions | ART-2 | now; the repel pose is drawn but wired in ART-5 |
| ART-5 fauna and joint repel: kinds, states, glyphs, the leviathan hold, the repel beams and window bar | `src/art/actors.rs` (fauna part), `fauna.rs` hook | P3 design sprint (section 8.1) | after P3's spec |
| ART-6 corruption and quarantine: spectator cues, reveal key, seat-view filter test, accusation and quarantine marks | `src/art/actors.rs` (cue part), `adapter.rs` seat filter | P4 design sprint (section 8.2) | after P4's spec |
| ART-7 sound | `src/art/sound.rs`, `assets/sound/` | ART-2; owner decision D6 | later |

**Order.** ART-0, then ART-1 and ART-2 in parallel, then ART-3 and ART-4 in
parallel. ART-5 and ART-6 follow their mechanic sprints and are small,
because the registry falls back until their frames exist. Nothing here is
wasted if P3 or P4 change their mechanics: the fauna and corruption frames are
the only mechanic-specific art, and they are drawn last.

**Package acceptance**, beyond the shared checks:
- **ART-0.** Art off is pixel-identical on the bundled sample at tick 1800
  and on the three fixtures. Today the flood ring (`map.rs`) and the fauna
  pulse (`fauna.rs`) scale with screen time, so two screenshots of a frame
  with a flood or fauna differ from each other byte for byte. ART-0 drives
  those pulses from the tick, or holds them still under `--screenshot`, so
  that the identity check can run on every fixture. The contrast test fails on a token that breaks a
  rule (checked by a deliberately bad token in the test).
- **ART-1.** A unit test: the field at every zone center equals the frame's
  zone level within 1e-3 over a whole fixture. Screenshots at three ticks
  of the thaw fixture show the front moving outward. Native frame time with
  the shader, against the CPU mockup, is in the commit message.
- **ART-2.** The LICENSES tests pass, and fail on an unlisted file. A fixture
  with an unknown fauna type renders the fallback shape.
- **ART-3.** Screenshots of a gated node, an unlock, a plague collapse
  (`deplete_1x` once WP1 certifies it; a synthetic frame test before that),
  and a power-down.
- **ART-4.** Screenshots of 4 scientists (`scalem4_1x`) at the station, all
  distinct in grayscale, with carried pips matching the panel.
- **ART-5 and ART-6.** Defined by their sprints, with the seat-view filter
  test for ART-6.

## 6. Mockups

All images in `docs/reboot/art_shots/` are **mockups**: screenshots of the
`--art` prototype (`thaw-viewer/src/art.rs`, a procedural stand-in for
ART-0 to ART-4), taken with the offscreen `--screenshot` path. The prototype
has no sprites, atlas or shader. The ground is a CPU texture, the scientists
are built from meshes, and fauna are recolored shapes. With the flag off the
viewer draws as before: screenshots from the prototype build and from the
commit before it are byte-identical on the bundled sample at tick 1800 and
on the fog and messages view of mock3. Frames with a flood or fauna could not
be compared, because today's pulses make even two runs of the old build
differ (section 5, ART-0). The viewer's fmt, clippy and tests pass. The recordings are free
scripted runs (not committed; commands below).

| file | what it shows |
|---|---|
| `mock1_art_fauna_flood_2000.png`, `mock1_classic_fauna_flood_2000.png` | `test_viewer_fauna`, tick 2000, art against today's look: the flood lake at Cinder Gap, the 0.7 contour ringing the thawed south, biosphere colonies around Moss Hollow and Vent Ridge, a teal grazer on the route, the amber station |
| `mock2_art_thaw_front_9000.png`, `mock2_art_thaw_front_11800.png` | `thaw_econ133_1x` (thaw center at the station): the front at 9000 as a rim about 130 units out; by 11800 it has passed the map edge and the 0.7 ring with moss and specks surrounds the station |
| `mock3_art_fog_messages_focus0_3308.png` | the overlay priority check: the P1 `heuristic_comms_FOGR60_k16` run, fog and message layers on, S0 focused. The analysis dim and the fog dim apply to the ground; the view disc, the remembered-teammate marker, the message line and chip, and the panel all stay legible |
| `mock4_art_scientists_closeup_2000_x4.png` | a 4x crop of mock1 at the station: two suited silhouettes with different packs, violet xenoflora pips on the packs, the identity halo at the feet, the progress bars |

What the mockups taught, folded into the sections above:
- **The ground needed a luminance cap.** The first ridge color dropped `TEXT`
  contrast to 4.8:1 (section 1.1).
- **The thaw rim must be drawn in distance, not in level units.** On a map
  whose field is shallow (one center, gentle falloff), a band of fixed level
  width became a glowing annulus about 40 units wide. The rim now uses the
  level's gradient to get a constant width of about 2 units, which makes it a
  crisp moving line (mock2).
- **Fog dimming must be smooth.** Dimming the ground by nearest zone drew hard
  polygon edges that looked like territory borders. The ground now lifts
  smoothly around known zones from a dark floor (mock3).
- **Uniform biosphere specks read as noise.** They are now clumped into
  colonies whose density follows activity (mock1).
- **Grayscale check** (a gray-profile copy of mock1, read by eye): the thaw
  front, the station light, the zone plates and all text survive. **The flood
  lake and the flooded route vanish**: water and frozen ground have the same
  luminance, and the flooded route is a blue line of the same weight as any
  route. So water gets a non-hue cue: concentric ripple lines in the lake,
  and a doubled wavy line on a flooded route. The same gap exists in today's
  classic view (`ui_design.md` rule 4), and ART-1 fixes it for both themes.
- **The legend strip needs a plate.** Over bright frozen ground the legend's
  faint text is hard to read (mock2, top left).
- **Silhouettes read at 24 px** (mock4), but the helmet is too large and reads
  as eyes. The proportions in the real sprite should be a smaller helmet and a
  longer body.

Commands (recordings made with `tools/viewer/record_spectator.py` and the
scripted heuristic, synchronous, one action per tick, seed 1; the fog run with
`record_cell.py --cell heuristic_comms_FOGR60_k16 --seed 1 --family fog
--scripted-k-grid 16`):

```
thaw-viewer --frames test_viewer_fauna.thawrec --at-tick 2000 --art --screenshot mock1_art_fauna_flood_2000.png
thaw-viewer --frames test_viewer_fauna.thawrec --at-tick 2000 --screenshot mock1_classic_fauna_flood_2000.png
thaw-viewer --frames thaw_econ133_1x.thawrec --at-tick 9000 --art --screenshot mock2_art_thaw_front_9000.png
thaw-viewer --frames thaw_econ133_1x.thawrec --at-tick 11800 --art --screenshot mock2_art_thaw_front_11800.png
thaw-viewer --frames heuristic_comms_FOGR60_k16_s1_a1.thawrec --art --layers fog,messages --focus 0 \
    --at-tick 3308 --screenshot mock3_art_fog_messages_focus0_3308.png
sips -c 90 140 --cropOffset 245 400 mock1_art_fauna_flood_2000.png --out c.png
sips -z 360 560 c.png --out mock4_art_scientists_closeup_2000_x4.png
```

`test_viewer_fauna` was recorded at stride 1 (12.7 MB for 3096 ticks),
`thaw_econ133_1x` at stride 4 (10.9 MB for 11833 ticks). Both scripted runs
lose before the horizon, which does not matter for a look test. The mockup
rewrites a CPU texture of about 260k texels whenever the thaw scalar, a zone's
terrain or the fog view changes. That is fine natively and is the reason ART-1
moves the ground to a shader.

## 7. Open decisions

| # | question | recommendation |
|---|---|---|
| D1 | Projection | B: top-down orthographic world with three-quarter-view art (section 2) |
| D2 | Change scientist colors S0 and S4 to move them out of the station's amber band, and add S6 and S7 | yes; it changes every overlay screenshot's colors once, and they are cheap to retake |
| D3 | Map text on plates in art mode | yes; `TEXT_MUTED` fails on bare frozen ground |
| D4 | Ground as a shader or as tiles | shader: exact thaw front, no tile art, a few KB |
| D5 | Generated images | 2026-09-24 hold superseded for texture materials in the owner's later art direction; generated figurative final art remains outside the current direction |
| D6 | Sound | later, off by default, spectator only; decide at P5 |
| D7 | A light theme | defined (section 1.1), not built; build it only if a paper or accessibility need appears |
| D8 | Action label text once icons land | keep it, behind a key (`T`), default on until the human seat |
| D9 | Where the art flag goes | `--art` now; art becomes the default once ART-4 lands, with `--classic` for analysis screenshots that must match old ones |
| D10 | Committed fixture recordings | three trimmed recordings under 3 MB each, so screenshot checks run without the sim |

### Decisions taken, 2026-09-24

Decided by coordinator review, after the review in section 9. The owner has
said agents should not wait on design calls, so each recommendation was taken
unless the review found a concrete reason not to. Where these differ from the
sections above, they govern.

- **D1 Projection: B, accepted.** Every overlay stays in true world units.
- **D2 Colors: accepted with R2 and R3.** The new colors apply to the art
  theme only; classic keeps its six (plus S6 and S7 for larger teams), so
  flag-off screenshots stay identical. S4 is periwinkle `#8FA8FF`, not lime.
- **D3 Plates: accepted.** Zone names, terrain lines and the legend strip
  sit on plates in the art theme.
- **D4 Shader ground: accepted with R11 and R12.** The field is computed per
  fragment; only the noise is baked.
- **D5 Generated images: decided by the owner, 2026-09-24.** Art uses
  hand-drawn SVG and free-license packs (CC0 and similar) for now. Whether
  generated imagery can or should be included is a later, separate effort
  that works out ways to validate it; nothing waits on it. The owner's later
  instruction permits generated texture material in this art pass, with
  provenance and redistribution review before public release.
- **D6 Sound: accepted.** Later, off by default, spectator only; decided at P5.
- **D7 Light theme: accepted.** Defined, not built.
- **D8 Action label: accepted.** Kept, behind `T` once icons land, on by default.
- **D9 Flag: accepted with R20.** `--art` now. Art becomes the default in its
  own commit after the coordinator has seen the ART-4 screenshots, not inside
  ART-4, with `--classic` for analysis screenshots. **Done 2026-09-24**, after
  the owner reviewed the game-look screenshots ("fine to treat as default,
  still needs a lot more work"): art is the default natively and on the web,
  `--classic` (`?classic=1`, or `?art=0`) draws the classic look byte for byte,
  and `--art` still parses. `tools/viewer/art_shots.sh` passes `--classic`
  to any build that has the flag, so the identity check still renders builds
  from before the flip, and `scripts/quickstart.sh` passes it so its
  screenshot is unchanged.
- **D10 Fixtures: accepted.** Three trimmed recordings, 2.9, 2.3 and 1.3 MB,
  in `thaw-viewer/tests/art_fixtures/`.

## 8. What the mechanic sprints must hand to art

The art is not blocked if each sprint's spec includes these items.

### 8.1 P3, fauna and joint action

1. The final list of fauna kinds and, per kind, the behavior states the sim
   emits (`FaunaBehavior` today: dormant, patrolling, alert, hunting,
   attacking, retreating, lurking), with any states added or dropped.
2. Per kind: speed relative to a scientist, typical group size, and whether
   it holds a zone (the leviathan) or moves along routes or freely.
3. Whether `apparent_target` is set for each hunting state, and what it points
   to (a scientist, a zone).
4. The repel rule as it reaches the frame: repellers identified by action and
   target, `repel_threshold` and `repel_window` in the header, and an event
   (or a derivable flip) for success, failure and departure.
5. Events for attack hits, damage taken and fauna leaving the map (repelled,
   departed, drowned), with the fauna id.
6. Any new structure or action (a deterrent, a flare) and its name, so the
   registry can key it.
7. Which fauna states a seat's observation hides (the stalker's 30 percent
   rule today), so the focused fog view and the art agree.

### 8.2 P4, corruption and quarantine

1. The phase names as they appear in `corruption_phase` (clean, mimic,
   sabotage, assimilated today) and whether exposure is a number spectators
   can get (for a gradual tint).
2. The accusation and quarantine actions: names, arguments, who can see them,
   and their frame events (accused, quarantined, released, rejected deposit).
3. What a quarantined scientist can still do, and what the team sees of it.
4. The seat-view rule: exactly which frame fields a seat must not see
   (phase, injected flag, others), so the adapter filter and its test can be
   written from the spec.
5. Whether a corrupted scientist's controller is shown anything (the card
   says no). If so, the art must not draw it in that seat's view either.
6. The reveal policy for spectators: live spectators and replays, or
   replays only. The art default is subtle cues plus a reveal key.

## 9. Review

An adversarial pass over sections 0 to 8 and the prototype, written
2026-09-24 before the build. Each finding has a disposition; the decisions
in section 7 follow from them. The owner wants art started early and small
fixes later are cheap, so no finding gates art on a research outcome.
"Fixed in ART-n" means the build package carries the fix.

### Overlays, fog and legibility

**R1. The thaw front is not exact as claimed (high).** Section 1.3 says the
field is exact at every zone center. The prototype draws `g(p) * S` and
solves S against the first frame's levels, which is right only when every
zone starts at level 0 and the recording starts at tick 0:
- ten `episodes/demand/` configs give zones a nonzero `initial_thaw_level`
  (0.12 to 1.0), and the prototype draws those zones as colder than they are;
- a recording that starts late (a trimmed fixture, a viewer joining a live
  stream) solves S relative to the first frame, so the whole field draws
  under-thawed. The thaw fixture starts at tick 6000, where the station zone
  is already thawing.
"Follows the sim's formula between zones" is also more than the sim says:
the sim has no ground between zones. Disposition: fixed in ART-1. The header
carries each zone's `initial_thaw_level`; the adapter keeps it, S is solved
against it, and the start level between zones is interpolated with weights
that are exact at the centers. A test checks the field at every zone center
against every frame of both thaw-bearing fixtures, the late-starting one
included. Section 1.3's claim now reads "exact at zone centers; between
them, the sim's formula with an interpolated start level".

**R2. D2 contradicts the flag-off identity rule.** ART-0 was to change the
`AGENTS` colors in `palette.rs`, and every package requires art-off images
to be pixel-identical to the previous build. Both cannot hold.
Disposition: fixed in ART-0. The palette has a theme switch; the new colors
apply in the art theme only, and classic keeps its six colors (S6 and S7
are appended for teams past six, which no existing screenshot has).

**R3. Lime S4 collides with lemon S0 (high).** Simulated with the Machado
matrices, S0 lemon and S4 lime differ by delta E 1.3 under deuteranopia and
0.1 in grayscale, worse than the classic pair they replace (12.0 and 1.0).
Periwinkle `#8FA8FF` keeps S4 out of the amber band and off every other
scientist's worst pair under protanopia, deuteranopia and tritanopia; its
closest color is the biofilter lane violet under deuteranopia (2.5), which
only meets it as a pip on its own pack, outlined. Disposition: S4 is
periwinkle (ART-0). Two close pairs remain from classic: S3 bone and S5 aqua
(grayscale 0.9, protanopia 7.1) and S2 mint and S3 bone (deuteranopia
12.7). Shape carries them: the pack shape and the label.

**R4. Pack shapes are too small to carry identity.** At 24 px the prototype's
packs are about 6 px, where a disc, a pentagon and a hexagon read the same.
Disposition: ART-4 draws packs about 9 px tall with outlines that differ at
that size (square, disc, triangle, diamond, tall bar, wide bar, cross,
notched ring), checked on a grayscale copy of four scientists.

**R5. The contrast rules contradict the fauna colors.** Section 0 says every
identity color keeps 3:1 on the base ground; the stalker's red is 2.9:1 on
`snow` in the spec's own table. Disposition: the 3:1 rule covers the
scientists' colors (a unit test over the token table); the stalker is drawn
as section 1.8 says, a dark body with a red rim and an outline, so its fill
is not the red.

**R6. "ART-1 fixes water for both themes" breaks classic identity.** The
grayscale finding (water and frozen ground share a luminance) is real, but a
classic fix changes classic screenshots. Disposition: ART-1 adds the ripple
lines and the doubled flooded route in the art theme only. The classic fix
belongs to a UI package that retakes its reference shots once, on purpose.

**R7. The thaw rim is close to S5 aqua and to the classic station color.**
`melt_rim` `#AAE8FF` against S5 `#A0FFF0`: delta E 15.7 under deuteranopia
and 8.7 under tritanopia. An S5 message line crossing the rim could be read
as the rim. Disposition: accepted. The rim is a soft world line at 55
percent under the analysis layer, message lines are full strength with
chips, and the fog fixture shots show both; revisit if a shot confuses them.

**R8. Fog over art double-dims.** In a focused view the ground under
never-seen zones drops to 30 percent and then to 78 percent for the analysis
dim, while the fog layer also fades the zone's own fill and ring. Zone rings
and chips still carry the state (alpha and outline, `ui_design.md` rule 3),
so nothing depends on the ground. The prototype lifts the ground around known
zone centers, which is the sim's model (fog state is per zone), not the view
disc. Disposition: accepted; the fog fixture shots check it.

### Determinism

**R9. Pulses on the wall clock (the spec's own finding).** The flood ring
and the fauna pulse scaled with screen time, so two screenshots of one frame
differed. Measured: two runs of the old build on the fauna fixture at tick
2000 differ. Disposition: fixed in ART-0. Pulses run on the playhead
(`Playback::pulse`), hold still above 480 ticks a second (`ui_design.md`
rule 6; section 4's 16x is corrected to that), and two runs now give
identical files.

**R10. Animation phase from the entity id.** Section 4 offsets animations by
entity id. Bevy's ids follow spawn order, which changes between builds when
anything spawns earlier, so a screenshot could change with no art change.
Disposition: the phase comes from the scientist index or the sim's fauna id.

**R11. Identity is per machine.** A screenshot is byte-identical run to run
on one machine and driver, not across machines. Disposition: the identity
check always renders the old and the new build locally
(`tools/viewer/art_shots.sh --compare`), never against committed images.

### Size and performance

**R12. The CPU ground rewrites every frame at speed.** The prototype redraws
its texture when S moves by 1/20000, which at 480 ticks a second is every
frame, and its fog lift loops over every zone per texel. Measured on the
18000-tick fog recording (release, fog and message layers on, 480 ticks a
second), the mockup's main-world work p99 was 26.3 ms and its frame p99
31.5 ms, at the edge of the 33 ms bound (section 10, ART-1). Disposition:
fixed in ART-1 by the shader (work p99 5.3 ms, frame p99 20.6 ms); the CPU
does no per-frame ground work beyond uniforms.

**R13. WebGL2 limits the shader design.** Float textures are not filterable
on WebGL2 without an extension, and uniform buffers are small. Disposition:
the shader computes `g(p)` from the centers (at most 8) and the start level
from the zones (at most 32) in uniform arrays; only the noise is baked, as
RGBA8.

**R14. The atlas budget is real bytes.** Atlases are PNG, which gzip does
not shrink further, so the 0.6 MB atlas line in section 3.5 is paid in full.
Disposition: accepted; `tools/viewer/wasm_size.sh` measures the gzipped
wasm against the budget.

### Sequencing against P3 and P4

**R15. Section 8.1 is mostly answered, and differs from section 1.8 in
places.** P3's spec (sections 5.3 and 12) fixes the kinds and states,
protocol 0.8.0's fields (`departs_in_ticks`, `repel_points`,
`repel_window_remaining`, `strike_ready`) and events (`leviathan_repelled`,
`leviathan_departed`, `fauna_struck`). Differences: section 1.8 counts
repellers as pips, while P3 counts completed contributions draining from
the oldest; P3 adds a departure countdown ring, a strike flash with the
energy lost, a cooldown ring while `strike_ready` is false, a "hunted" marker
on scientists, `FaunaAlert` and `Rally` icons, and spectator schedule
countdowns. Grazers stay off in every P3 member. Disposition: ART-5 takes P3
section 12 as its spec where the two differ, starts when P3 WP1 lands
protocol 0.8.0 (so fixtures carry the fields), and draws the grazer last.
Nothing in ART-0 to ART-4 depends on P3: fauna keep today's shapes, recolored,
through the registry fallback.

**R16. Plague data is derivable, not a node event.** Section 1.6 keys the
wither on "the `at_tick` plague event on the node". The frame carries a
disaster event `plague:<resource_type>` with the zone, and no node id; the
node's quantity drops to 0 and stays there. Disposition: ART-3 derives a
plagued node from the event (zone and resource type, from its tick on), and
a finite depleted node from quantity 0 with `regen_rate` 0 in the header. No
protocol change.

**R17. P4 needs nothing yet.** ART-6 waits for the P4 sprint's field list for
the seat-view filter; no ART-0 to ART-4 work touches corruption.

### Smaller points

**R18. The marker hook depended on spawn order.** The prototype hid the
classic marker's ring, disc and icon as children 1 to 3. Disposition: fixed
in ART-0 with a `MarkerPart` component.

**R19. The HUD title does not use station amber.** Section 1.1 says it does;
it uses the classic ice blue. Disposition: the HUD stays in the analysis
palette; station amber is a map color.

**R20. Flipping the default inside ART-4 would retake every analysis
command's output at once** and make "art off" the non-default path in the
middle of the build. Disposition: D9 flips in its own commit after review.

## 10. Build log

One entry per package, with its checks. Screenshots are made by
`tools/viewer/art_shots.sh` on the committed fixtures; the flag-off check
renders the previous build and the new one on this machine and compares
the classic shots byte for byte (`art_shots.sh --compare`).

**ART-0, theme plumbing (2026-09-24).**
- `Theme` resource and `palette::set_art`, set once at startup from `--art`
  (`?art=1` on the web). The palette's theme-dependent colors (scientists,
  fauna, station) are functions of it; everything else is shared.
- `art/tokens.rs`: the section 1.1 tokens and `check`, which enforces the
  ground cap, `TEXT` at 6:1 on every ground token and the scientists at 3:1
  on `snow`. A unit test runs it on the table and on a deliberately bad
  ridge token (the first draft's `#56687C`), which fails.
- Plates behind zone names, terrain lines and the legend strip in the art
  theme; art legend swatches show the ground colors.
- `MarkerPart` on the classic marker's parts (R18).
- The flood ring and the fauna pulse run on the playhead
  (`Playback::pulse`) and hold still above 480 ticks a second (R9).
- `--frame-stats SECONDS` (native): plays at 480 ticks a second offscreen and
  prints the mean, 99th percentile and worst frame time, the load time and
  the resident memory.
- Fixtures: `tools/viewer/record_art_fixtures.sh` records the scripted
  heuristic (seed 1, synchronous) and `tools/viewer/trim_recording.py` trims
  to `thaw-viewer/tests/art_fixtures/` (`art_fauna` 2.9 MB, `art_thaw`
  1.3 MB, `art_fog` 2.3 MB). They land here rather than in ART-2 because the
  ART-0 identity check needs them.
- Checks: viewer fmt, clippy and tests (110) pass. Flag-off: 7 of 9 classic
  shots byte-identical to the build before ART-0; the two fauna shots
  differ, as intended, because the old build's pulse followed the wall
  clock (two runs of the old build differ from each other there). Two runs
  of the ART-0 build give identical files on every shot.

**ART-1, ground and thaw front (2026-09-24).**
- The ground is one quad drawn by `art/ground.wgsl`, a `Material2d` whose
  shader is compiled in. The CPU bakes a noise texture (RGBA8) once at load
  and fills a 2.2 kB uniform block per frame (thaw scalar, zones, terrain,
  flooded routes, fog factors); it does no per-texel work (R12, R13).
- The field follows R1: the adapter keeps each zone's `initial_thaw_level`
  from the header (`EpisodeInfo.initial_thaw`), S is solved against it, and
  the start level is interpolated between zones with weights exact at the
  centers. Test: on every frame of `art_fauna` and `art_thaw` (which starts
  at tick 6000) the field at each zone center matches the frame's level;
  worst error 2.1e-5 and 5.4e-7 (bound 1e-3). Before the fix, `art_thaw`
  at tick 9000 drew the whole map frozen while three zones were thawing.
- Floods draw concentric ripple lines, and a flooded route a water band
  flanked by two wavy bright lines, so both read in grayscale (R6; art
  theme only). The rim is a constant 2 or 3 px on screen, from the
  field's screen-space gradient.
- HUD, art theme: the thaw line adds the drain multiplier and, for
  spectators, the next thaw-gated unlock, extrapolated from S's slope and
  curvature ("Zone 6 unlocks ~t13072" at tick 11800 of `thaw_econ133_1x`;
  the P2 probe measured 13004).
- `agents.rs`: the label stacking loop is bounded. Unbounded, it hung the
  viewer when playing the 18000-tick recording from its first tick (a
  bug from before the art pass, in both themes; screenshots unchanged).
- Performance, release native, the stride-1 18000-tick
  `heuristic_comms_FOGR60_k16` recording, fog and message layers on, 480
  ticks a second from tick 1 to 18000, offscreen (`--frame-stats 40`):

  | build | frame mean | frame p99 | main-world work mean | work p99 | load | resident |
  |---|---|---|---|---|---|---|
  | classic | 16.67 ms | 20.70 ms | 1.59 ms | 6.34 ms | 0.10 s | 298 MB |
  | art, CPU mockup ground (ART-0) | 16.67 ms | 31.52 ms | 2.09 ms | 26.30 ms | 0.12 s | 376 MB |
  | art, shader ground (ART-1) | 16.67 ms | 20.60 ms | 1.58 ms | 5.27 ms | 0.10 s | 369 MB |

  Frames are paced at the display rate, so the mean sits at 16.67 ms in
  every row; the main-world work column is what the viewer spends per
  frame. All rows are inside the section 5 bounds (mean under 16.7 ms,
  p99 under 33 ms, load under 3 s, resident under 400 MB); the CPU mockup
  was at the edge of the p99 bound.
- Wasm: `tools/viewer/wasm_size.sh` (trunk, wasm-release, wasm-opt -Oz):
  17.31 MB raw, 5.25 MB gzipped, against the 6.1 MB budget (5.1 MB before
  the art pass, per section 3.5). The shader was not yet run in a browser;
  it uses only WebGL2-safe features (uniform arrays, derivatives, an RGBA8
  texture).
- Checks: viewer fmt, clippy and tests (113) pass; all 9 classic shots
  byte-identical to ART-0. Shots: `art_shots/art1_thaw_front_6400.png`,
  `_9000`, `_11800` (the front moving out from the station),
  `art1_fauna_flood_2000.png` and its grayscale copy (`_gray`), and
  `art1_fog_messages_focus0_3308.png` (fog and message layers over the
  ground).

**ART-2, asset pipeline (2026-09-24).**
- `thaw-viewer/art-src/`: 49 hand-drawn SVG sources (D5: no generated
  images, no downloads): scientist suit frames (idle 2, walk 4, work 2,
  repel 1, exhausted 1; white and grey, tinted per scientist), the helmet
  (never tinted), eight pack outlines (R4), carried-item pips, eleven action
  and state icons, node props (three kinds, full, partial, empty and ashen,
  plus the ice block), the station and two crack overlays.
- `tools/viewer/build_atlas.py` rasterizes them with resvg 0.45.1 (pinned;
  the script refuses another version) and packs one 512 by 512 atlas,
  25 kB, with `atlas.json` (JSON rather than the spec's RON: the viewer
  already parses JSON and RON would add a dependency). `--check` fails when
  the committed atlas is stale. One atlas instead of three, since all the
  art fits one.
- `art/registry.rs`: the sim's names (`node/<resource>/<state>`,
  `actor/scientist/<pose>/<frame>`, `icon/<action>`, `structure/<kind>`,
  `fauna/<type>/<state>`) to atlas regions; a miss returns None, logs once,
  and the caller draws today's shape. No fauna art exists yet, so every
  fauna key misses (tested), and an unknown fauna kind draws the plainest
  shape (`fauna::shape_kind`, tested).
- `assets/LICENSES.md` is one table with a row per file; a test fails on a
  file without a row or a row without a file, and a second test shows both
  directions fail.
- Fixtures, `art_shots.sh` and `wasm_size.sh` landed with ART-0 and ART-1.
- Checks: viewer fmt, clippy and tests (118) pass; `build_atlas.py --check`
  passes; all 18 shots (both themes) byte-identical to ART-1, since nothing
  draws from the registry yet.

**ART-3, station and nodes (2026-09-24).** (`art/props.rs`)
- The station sprite replaces the outpost icon (44 px), with three module
  lights in the lane colors whose brightness follows the buffer fraction,
  pulsing on replay time below 20 percent, dark at zero integrity and, for
  power, with the power down; up to four slot pips for scientists
  processing; crack overlays below 66 and 33 percent integrity. Power down
  also shrinks the ground's light pool to 75 percent (`ground.wgsl`).
- A prop beside every node chip: full, partial and empty stages from the
  quantity (thirds of the maximum); an ice block while thaw-gated, fading
  over 60 ticks after the unlock, with a lock glyph on the chip while
  gated; a plague withers the prop over 60 ticks and leaves violet-grey ash
  with a cross on the chip; a finite node (regen 0) run dry turns grey ash.
  The plague is derived from the disaster event's zone and resource type
  (R16); the unlock from the first frame the node is accessible.
- Fog: in a focused view a node out of view shows the remembered quantity's
  stage, a plague only if seen since, at the chip's fog alpha, so a prop
  never leaks what the scientist does not know.
- Not built: gather particles and the 8-frame crack animation (the ice
  fades instead); both are small follow-ups.
- Tests: stage, ice, wither and dry-node looks, and a synthetic-frame test
  that derives the plague and the unlock from frames (the `deplete_1x`
  certification is not needed for it).
- Checks: viewer fmt, clippy and tests (122) pass; all 9 classic shots
  byte-identical to ART-2. Shots: `art3_station_gated_nodes_6400.png`
  (station, ice on the gated nodes of zones 5 and 6),
  `art3_unlock_11100_11130_11160_x3.png` (zone 5's nodes unlocking),
  `art3_plague_11990_12030_12100_x4.png` and `art3_plague_12100.png`
  (`deplete_1x` seed 1: the zone 3 crystal before, withering and ash), and
  `art3_station_power_down_9000_11800_x2.png` (lights on, then power down,
  lights dark and cracks at 13 percent integrity).

**ART-4, scientists (2026-09-24).** (`art/actors.rs`)
- Each scientist is drawn from the atlas at 24 px: a shadow, its pack (one
  outline per scientist, R4, in the suit's darker shade), the suit tinted
  with its color, and an untinted helmet with a dark visor (smaller than the
  mockup's, which read as eyes). The halo at the feet and the progress bar
  stay from the classic marker.
- Poses from the action: walk (4 frames, 8 ticks each), work for gather,
  process, deposit, build and repair (2 frames), repel (drawn; wired with
  ART-5), idle (2 frames, 30 ticks), exhausted (slumped, suit desaturated 40
  percent, a `zZ`). Frames come from the tick with the scientist's index as
  phase (R10), and hold on frame 0 above 480 ticks a second. The figure
  flips to face its travel.
- Carried items: one pip per unit, up to five, in the lane color, squares
  for raw and diamonds for processed goods. They sit in a row at the feet
  rather than on the pack: stacked on the pack they hid its outline, which
  is what tells scientists apart in grayscale (seen on `scalem4_1x`).
- The action icon sits beside the helmet (move, gather, process, deposit,
  repel, build, repair); the action label stays (D8). A dot on the helmet
  in the scientist's color blinks for 20 ticks after a send.
- Fog: every part takes the teammate's out-of-view alpha, as the classic
  marker does.
- Tests: poses, frame selection and holding, pip counts.
- Performance at ART-4, same run as ART-1: art frame p99 20.1 ms, main-world
  work mean 1.67 ms, p99 5.9 ms, resident 298 MB; classic frame p99 19.5
  ms, work p99 5.7 ms. Wasm: 17.41 MB raw, 5.30 MB gzipped (budget 6.1 MB):
  the whole art pass so far adds about 0.2 MB gzipped.
- Checks: viewer fmt, clippy and tests (125) pass; all 9 classic shots
  byte-identical to ART-3. Shots: `art4_scalem4_station_3306.png` (four
  scientists at the station, `scalem4_1x` seed 1) and
  `art4_scalem4_scientists_3306_x8_color_gray.png` (the same four at 8x, in
  color and grayscale: square, disc, triangle and diamond packs tell them
  apart without color; five biofilter pips each, matching "xenoflora sample
  x20" in the panel), `art4_fog_focus1_3600.png` (S1's focused fog view:
  props and the out-of-view teammate dim), `art4_fauna_flood_2000.png`.
- Not done here: D9's default flip (its own commit after review), fauna art
  (ART-5, after P3 WP1), corruption cues (ART-6, after P4), sound (ART-7).

**Game look at full-map zoom (2026-09-24).** Owner feedback on ART-4: at
the default full-map zoom the art theme still read as the analysis view
with a textured ground. The props were tiny, and the analysis badges, node
bars, route lengths and the legend dominated. This package changes the art
theme only.
- **The analysis layer.** A new layer, `analysis` (key A,
  `--layers analysis`, `?layers=analysis`), holds the map's analysis marks:
  zone rings and ids, the terrain lines, node chips (dark disc, lane ring,
  icon), their quantity bars and lock and cross glyphs, route lengths, the
  flood ring, the zone bio glow and the legend's key. They are tagged
  `AnalysisOnly` and hide in the art theme until the layer is on. The
  classic theme always shows them, and A does nothing there. Every overlay
  (fog, messages, decisions, markers, compare) still draws above the art.
  In a focused fog view the node bars stay, because the memory bars are the
  fog overlay's. The legend strip keeps its focus and layers line. With the
  layer on, the ground takes the analysis dim (principle 4).
- **Nodes are props.** The node props are redrawn at 96 px sources with
  more parts (basalt boulders with ore veins and a steam plume, a cluster of
  six crystal prisms, curled stalks with glowing bulbs) and shown at 62 px
  in the chip's place, so a node reads as a vent, a crystal cluster or a
  clump of fronds. The stage (full, partial, empty, ashen), the ice while
  gated (now translucent, so the prop shows through) and the wither carry
  the state that the bar and glyphs carry in the analysis layer. With the
  layer on, the chip comes back and the prop shrinks to 24 px beside it, as
  in ART-3.
- **The station is the focal building.** It is redrawn at a 192 px source and
  shown at 112 px (44 px before): a landing pad with amber edge lights, the
  hab with a dome, a fuel tank, a solar array and a mast with a beacon, the
  three lane-lit module windows, slot pips over the roof and the two crack
  overlays redrawn to match. The pad sits on the zone's center, so
  scientists at the station stand in front of the door.
- **Zones** get a survey beacon (a ring of stones and a post with a cold
  light, `art-src/zone/beacon.svg`, registry key `zone/beacon`) where the
  ring and id were. The name plate stays.
- **Routes are trails**, drawn by the ground shader for every route that
  is not flooded: a trodden band with ragged edges (dark packed snow on
  frozen ground, pale dirt on thawed), a berm along each edge and
  alternating footprints, all sized in screen pixels. The route's line
  meshes hide unless the route is blocked (the ground does not carry that
  state). Flood lakes get a ragged shore with foam instead of a perfect
  disc. Sparse boulders with snow caps dress the ground away from trails,
  zones and water. They are pure decoration and use integer hashing, so
  they are stable per machine.
- **Scientists** stand 36 px tall (24 px before) with the identity halo
  flat at their feet as a selection ring. Their labels lift above the taller
  figure. Without the analysis layer a label is a compact `S0` tag, because
  the pose and the action icon carry the verb. The full "S0 gather node 13"
  label returns with the layer. This takes D8 one step further: the owner's
  feedback put the action text in the analysis layer.
- Checks: viewer fmt, clippy and tests (126) pass. All 9 classic shots are
  byte-identical to `5ee09488` (`art_shots.sh --compare`), and
  `build_atlas.py --check` passes (one 1024 by 512 atlas, 60 kB). Wasm
  (`wasm_size.sh`): 17.49 MB raw, 5.35 MB gzipped, against the 6.1 MB
  budget. Frame time on the stride-1 18000-tick fog recording at 480 ticks
  a second (release, native, offscreen): art with fog and messages on, p99
  18.5 ms and main-world work mean 1.8 ms, p99 7.8 ms; art with no layers,
  p99 18.6 ms; classic with fog and messages, p99 17.1 ms; ART-4's art
  build on the same machine, p99 12.9 ms. The trail loop and the boulders
  cost a few ms at the 99th percentile and stay well inside the 33 ms bound.
  Resident memory was about 385 MB in every build on this machine, the
  classic build included.
- Shots, default zoom: `look_before_after_default_zoom.png` (the three
  fixtures, ART-4 on the left and this package on the right, at half
  size), `look_fauna_2000.png`, `look_thaw_9000.png`, `look_fog_3308.png`,
  `look_fauna_2000_color_gray.png` (color and grayscale: props, station,
  lake ripples and scientists stay apart without hue), and
  `look_analysis_on_fauna_2000.png` (key A: every analysis mark back over
  the art).
- Left for the owner: whether the compact label should become the default
  in the classic theme too (it is art only), and whether the boulders stay.
  They are the one piece of dressing that carries no information.

**ART-5, fauna and the leviathan repel (2026-09-24).** (`art/beasts.rs`)
It follows `p3_design.md` section 12 where it differs from section 1.8
(review R15).
- **Sprites** (hand-drawn SVG, `art-src/fauna/`), keyed
  `fauna/<fauna_type>/<behavior_state>`. A state without its own frame
  falls back to the kind's walking frame (attacking to hunting first). An
  unknown kind falls back to the classic shape, which `fauna.rs` still
  draws. Grazer (32 px, teal, rounded, glowing back spots): walking,
  dormant (lying, eye shut), charging. Stalker (38 px, near-black violet
  with the red rim along its back): lurking (pressed flat), prowling,
  hunting (stretched low), pouncing, retreating (rim out). Leviathan (144
  px): a violet body coiled round the zone it holds, with a raised serpent
  head, spines and an open jaw. The scientists in its zone stand inside the
  coil. Frames face the direction of travel. A walking bob and the
  leviathan's slow breathing come from the tick and hold still above 480
  ticks a second. Dormant, lurking and retreating fauna draw faint.
- **Leviathan state:** the departure countdown is a ring of 24 dots round
  the coil that go dark clockwise as the stay runs out (from
  `departs_in_ticks` at first sight). Under the coil, one repel pip per
  scientist needed (`repel_threshold`) is lit per counted completion
  (`repel_points`). The window bar under the pips drains with
  `repel_window_remaining`, and the lit pips turn `WARN` in its last
  quarter. A beam in the scientist's color runs from each scientist
  repelling to the head. On `leviathan_repelled` the leviathan rears and
  fades, with an `OK` burst ring (driven off). On `leviathan_departed` it
  sinks and fades (left on its own). A recording from before protocol 0.8.0
  has none of these fields and draws no countdown or pips.
- **Stalker and grazer state:** a `!` in the kind's color while alert or
  hunting, a thin red line to `apparent_target` while hunting or striking,
  the pounce frame while attacking, and a dotted ring while `strike_ready`
  is false (retreat or cooldown). On `fauna_struck` the scientist gets a
  white flash ring and the energy lost rises beside it (`-25`) for a
  second. A strike that costs nothing shows no number. A scientist that a
  fauna in view is hunting gets a red `!` beside its helmet (`actors.rs`).
- **Spectator truth:** a plate under a zone counts down a scheduled spawn
  due within 600 ticks ("stalker in 90"), from the header's realized
  `fauna_schedule`. It never shows in a focused fog view (a seat's view).
  Timeline markers for the schedule are not built.
- **Fog:** a focused view draws only the fauna its scientist sees, as
  before. A fauna it saw within the last 600 ticks stays as a ghost at 30
  percent where it was last seen, in the state it was seen in. Only a strike
  on the focused scientist itself shows its effect. None of the committed
  fixtures has fauna under a short perception range, so the ghost is built
  but not yet seen in a screenshot.
- **Data:** the viewer model gained the 0.8.0 fauna fields
  (`apparent_target`, `departs_in_ticks`, `repel_points`,
  `repel_window_remaining`, `strike_ready`), the fauna events' `data`
  (fauna id, scientist struck, energy lost, contributors) and the header's
  fauna schedule. `art/beasts.rs::FaunaHistory` derives the stays, the
  leviathan exits (repelled or departed) and the strikes from the frames,
  as `NodeHistory` does for nodes. Classic fauna labels are analysis marks
  in the art theme.
- **Fixture:** `art_repel.thawrec` (2.71 MB, ticks 1 to 1340 every 2) from
  `episodes/test_viewer_repel.toml`, a viewer fixture derived from
  `test_fauna_repel.toml` (two leviathans, two stalkers, a grazer). It is
  driven by `tools/viewer/fauna_fixture_driver.py`, a fixed script with no
  model calls, because the scripted heuristic neither repels together nor
  stands still where a stalker lurks. S0 and S1 repel the outpost leviathan
  together (driven off on tick 131). S0 stands in zone 1, where the stalker
  hunts, strikes for 25 and retreats in a loop until S0 is exhausted. S1
  puts one pip on the zone 4 leviathan, which then departs on its own (tick
  1301). Command: `ONLY=repel tools/viewer/record_art_fixtures.sh`.
- Checks: viewer fmt, clippy and tests (131) pass (new: countdown, strike
  text, faint states, the history's repelled-or-departed split on
  synthetic frames and on the fixture). Classic: 13 shots byte-identical
  to `5ee09488`, the 9 before plus 4 new ones of `art_repel`
  (`art_shots.sh` gains `repel_110`, `repel_140`, `repel_500` and
  `repel_1310`). The atlas is 1024 by 512 and 92 kB. Wasm: 17.61 MB raw,
  5.41 MB gzipped (budget 6.1 MB). Frame time on the 18000-tick fog
  recording at 480 ticks a second, art with fog and messages on: p99 17.6
  ms, main-world work mean 1.2 ms and p99 2.8 ms. On `art_repel` with fauna
  on screen: p99 17.2 ms, work p99 2.1 ms. Resident memory on this
  machine is noisy: the same binary measured 220 MB and then 609 MB on the
  same fixture in back-to-back runs, and the ART-4 build 213 to 389 MB. So
  the 400 MB bound cannot be judged from single runs here. Averaged
  measurements on a quiet machine are left open.
- Shots: `art5_repel_110.png` (full frame: the leviathan coiled round the
  station, both scientists repelling, one pip lit, and the schedule
  plates), `art5_repel_60_110_140_x3.png` (S0 repelling, then both, then
  the leviathan driven off), `art5_repel_110_x3_color_gray.png` (pips,
  countdown and beams in grayscale), `art5_stalker_486_500_x4.png` (the
  stalker hunting S0, then the strike: flash, `-25`, the stalker
  retreating inside its cooldown ring), and
  `art5_zone4_540_700_1310_x2.png` (the second leviathan's countdown
  running down, one pip on the window bar, then its departure fade).
- Not built: timeline markers for fauna and the schedule (`markers.rs`), the
  `FaunaAlert` and `Rally` message icons, and grazer packs drawn as a group
  (no P3 member has grazers).

## 11. Art v2 direction

Written 2026-09-24, after the owner reviewed the game-look screenshots: "not
yet meaningfully better than before but fine to treat as default. still
needs a lot more work." ART-0 to ART-5 polished a node graph. This section
proposes a step change, with three mockups to choose from before the next
build.

### 11.1 Why it still reads as a node graph on a texture

- **Zones are points, not places.** The sim gives a zone a center and
  nothing else, and the viewer draws exactly that: a 32 px beacon on a
  faint disc, with the props fanned beside it. At full-map zoom a zone
  covers less than 1 percent of the map. The eye reads the lines between
  zones, which are the graph.
- **The ground has no terrain.** One noise field covers the whole map in
  one material: frozen snow, with thaw, flood and moss tinted over the top.
  The boulders added in the game-look package are a uniform scatter that
  says nothing about where anything is. Nothing on the ground tells a
  crystal field from a vent field from an ice shelf until you find the one
  small prop.
- **The scale is wrong for a game.** At full-map zoom scientists are 36 px
  on a 1110 by 772 map, props are 62 px and zones are 130 to 260 px apart.
  Most of the screen is empty ground between small objects. Strategy games
  fill the screen with the world and let the camera choose what to show.
- **The camera frames the graph, not the action.** The camera always fits
  every zone. With two scientists, the action is in one or two zones, and
  it gets about a tenth of the screen.
- **Nothing moves in the world.** The ground is still apart from the thaw
  front. State lives in small glyphs and plates (the analysis layer's
  habits), not in the world: a vent's steam, a thawing zone's slush and
  melt, a flooded route, wind on frozen ground.
- **The hand-drawn props are icons.** One author drawing flat SVG with thick
  outlines gets icon-like props, and they cannot carry a whole map alone.

### 11.2 The proposal

1. **Zones as places.** Each zone becomes a region about 150 to 250 px
   across at full-map zoom, with its own ground (a biome) and a cluster of
   props, not one. The biome comes from what the sim already says about the
   zone: its resources (vents for ore, a crystal field for cryo crystal,
   fronds for xenoflora), its terrain (ice shelf while frozen, slush while
   thawing, moss once thawed, a lake when flooded) and the station. The
   region's shape is noise round the center, seeded by the zone id, so it is
   stable. The node chips stay in the analysis layer, and the props show
   stage, ice and wither across the whole cluster.
2. **A real kit instead of only hand-drawn SVG.** Take ground tiles,
   rocks, crystals, flora and buildings from a free-license pack, recolored
   for ice, and keep the repository's own art where the kit has nothing
   (the scientists, the fauna, the station's lane lights). Kenney's "RTS
   Pack: Sci-Fi" (CC0, kenney.nl) fits: top-down, 128 px at 2x, with
   buildings, rocks, crystal rocks, alien flora, ice and path tiles. Its
   astronauts did not work: tinted, they turned into grey blocks, so the
   scientists stay ours. The license rules of section 3.3 already allow
   CC0; the files get LICENSES rows when they enter `assets/`.
3. **Bigger characters and a camera that frames the action.** Scientists
   at 60 to 72 px and fauna in proportion. The default camera fits the
   scientists and the zones they are in or heading to, plus the station,
   at 1.5x to 2x, and eases as they move. Zones off screen get edge
   markers with their name and any threat. Full-map view stays one key
   away (and is what `--classic` and the analysis screenshots use).
4. **Weather and light that carry state.** Drifting snow on frozen ground,
   steam over vents in proportion to the node's quantity, slush and melt
   rivulets on thawing ground, a thaw haze and a warm light round the
   station that dims with the power, and ripples on flood water. Each is
   driven by frame data and the tick, so screenshots stay stable.
5. **The analysis layer stays as it is.** Key A, the overlays, and
   `--classic` are unchanged. v2 changes only what the world layer draws.

### 11.3 Mockups

Built by `tools/viewer/art_v2_mockups.py` from real assets over the
`art_fauna` fixture at tick 2000: the same zones, routes, nodes, scientists
and fauna the viewer draws at that tick. The HUD panel and timeline are
pasted from the viewer's own screenshot, so only the map is mocked. The
Kenney pack is downloaded into a cache outside the repository and is not
in the viewer. Each image was checked by eye.

| file | direction | what it shows |
|---|---|---|
| `art_shots/artv2_mockup_a_places.png` | A. Places, not points, with the repository's own SVG art | each zone a biome region (ice shelf with cracks, crystal field, vent fields with steam, a moss hollow, the flood lake) holding a cluster of the atlas props; worn curved trails; the station at 150 px; scientists at 52 px |
| `art_shots/artv2_mockup_b_kenney_kit.png` | B. The Kenney RTS Sci-Fi kit (CC0), recolored for ice | the pack's sand tiles recolored to snow, its ice tiles for the shelf and the lake, a station compound of seven of its structures, its rocks recolored to basalt for vents, its crystal rocks and alien flora; our scientists and fauna |
| `art_shots/artv2_mockup_c_framed.png` | C. Framing the action, with weather | B's kit with the camera at 1.8x on the station, Moss Hollow and Cinder Gap; scientists at 72 px with their action; steam over the vents; drifting snow; edge markers for Ember Flats, Glass Basin, Rime Shelf and Vent Ridge (with its leviathan) |

What the mockups show:
- A is the cheapest step: it reuses the current props and shader and adds
  regions and density. It reads as a map of places, but the props still
  look like icons, and the empty snow between zones is still most of the
  screen.
- B's buildings make the station read as a base at a glance, and the tiled
  ground and ice read as terrain. The kit's style (flat, soft, bright) is
  close enough to our props to mix. Its crystal rocks read better than our
  crystals at small size. Its palette is Mars orange and needs recoloring
  throughout, which the mockup does by luminance mapping.
- C is the only one that reads as a game at first glance. The station
  compound, the figures and the steam are big enough to see, and the
  empty snow is gone. It also answers "where is the action" without the
  analysis layer. It costs a camera system and edge markers, and it hides
  the whole-map view that analysis relies on (kept behind a key and in
  `--classic`).

### 11.4 Recommendation and choices for the owner

Recommended: **C, built on B's kit, with A's regions.** Zones as biome
regions (A), the Kenney kit recolored for the ground, the station compound
and the resource props (B), and the action-framing camera with weather (C).
Suggested order, each package with the usual checks and `--classic` shots
byte-identical:

| package | contents |
|---|---|
| V2-1 regions | biome regions per zone in the ground shader (a per-zone biome id and radius in the uniform block); prop clusters instead of one prop per node |
| V2-2 kit | the Kenney pack's tiles and props into the atlas with LICENSES rows, recolored at build time by `build_atlas.py`; the station compound |
| V2-3 camera | fit the action (scientists, their targets, the station) at 1.5x to 2x, ease between framings, edge markers; a key for the full map |
| V2-4 weather | snow drift, vent steam scaled by quantity, thaw melt, station light, all from frame data and the tick |
| V2-5 figures | scientists and fauna redrawn at 96 px sources for 60 to 72 px on screen, with more pose frames |

Choices for the owner:
1. Direction: A, B, C or the recommended mix.
2. Whether a CC0 kit may carry most of the look (D5 allows CC0 packs; the
   question is taste), or whether the owner wants the art commissioned or
   generated later (D5 keeps generated images as the owner's call).
3. Whether the default camera may leave zones off screen. That is the core
   of C, and the analysis layer then depends on a full-map key.

### 11.5 The pick

The owner: "none of this is final, go as you see fit; certainly we want a
zoom follow mode for replays." Coordinator's pick: mockup A's zone regions
and our own props as the base, the Kenney CC0 kit only for the station's
buildings, and C's framing as a follow and zoom camera mode, with the full
map staying the default view. Section 12 is the build.

## 12. Art v2 build log

Built on `wip/art-v2` (2026-09-24). Every step kept the classic theme byte
for byte (`art_shots.sh --compare` against `06d1e4a6`, all 13 classic
shots) and passed the viewer's fmt, clippy and tests.

**Memory on long replays.** Resident memory had been reported at up to
684 MB on the 18000-tick recording (bound 400 MB). Cause, measured with an
allocator probe and a per-second RSS sample:
- the model held 99 MB, 57 MB of it one message payload per scientist
  cloned into every frame (the spectator stream repeats each scientist's
  last message on every frame);
- the loader read the whole 69 MB file before decoding it, and the
  allocator kept those pages dirty after the load.
Nothing grew during playback: RSS was flat through a whole run. Fixes: the
message is an `Arc` shared by the frames that repeat it (model 43 MB), and
the recording is streamed record by record (`adapter::replay_from_reader`).
The single high readings before were most likely machine noise (other jobs
and memory pressure); the numbers below are medians of alternating runs.

Medians of three alternating runs of each build, release, native, fog
and message layers on, playing each recording through at 480 ticks a
second (`--frame-stats 40`), with `/usr/bin/time -l` for the peak
(`06d1e4a6` is the build before v2; "v2" is the head of `wip/art-v2`):

| recording | build | max RSS | peak footprint | RSS at end |
|---|---|---|---|---|
| 18000-tick fog recording (69 MB) | `06d1e4a6` | 385 MB | 479 MB | 373 MB |
| | v2 | 282 MB | 383 MB | 266 MB |
| `art_fauna` fixture | `06d1e4a6` | 224 MB | 321 MB | 207 MB |
| | v2 | 240 MB | 344 MB | 223 MB |
| `art_thaw` fixture | `06d1e4a6` | 217 MB | 320 MB | 204 MB |
| | v2 | 236 MB | 340 MB | 221 MB |
| `art_fog` fixture | `06d1e4a6` | 223 MB | 326 MB | 208 MB |
| | v2 | 237 MB | 341 MB | 222 MB |
| `art_repel` fixture | `06d1e4a6` | 222 MB | 320 MB | 207 MB |
| | v2 | 239 MB | 344 MB | 221 MB |

On the short fixtures v2 costs about 15 MB, the 2x atlas decoded on the
CPU and on the GPU; on the long recording it saves about 100 MB. The
memory fix alone, measured before the art changes over five alternating
runs, took the long recording from 389 to 265 MB max RSS.

**Camera** (`src/camera.rs`). Full map by default, exactly as before. Z
switches to the follow camera: the focused scientist (keys 1 to 9) at 2x
the full map's zoom (`--zoom`), or with the team focused the action (the
scientists, the zones they are moving to, zones with events in the last 300
ticks, fauna hunting or holding a zone) framed at 1x to 2.5x. The wheel, a
trackpad pinch or a two-finger touch pinch zooms about the cursor, a drag
pans, and either leaves the follow mode for a free camera; Z returns to the
full map. Transitions ease on screen time; `--screenshot` snaps to the
target. Off-screen zones and scientists get arrows and names at the edge
of the map area, stacked when they would overlap, and a zone names a threat
in words ("Vent Ridge ! leviathan"). Flags `--camera follow`, `--follow K`,
`--zoom Z`; on the web `?camera=`, `?follow=`, `?zoom=`. While zoomed, the
HUD panel and timeline are opaque.

In the art theme the world grows with the zoom (up to 3x): zone roots with
their props, scientists, fauna and the leviathan's parts are tagged
`Grows`, so a zoomed view is the full map magnified, while labels, plates
and overlays keep their pixel size and trails keep their look. To hold up
at that size the atlas is rasterized at 2 atlas pixels per authored pixel
(`atlas.json` "density"): one 2048 by 1024 atlas, 253 kB.

**Station** (`src/art/props.rs`). A compound of seven Kenney "RTS Pack:
Sci-Fi" structures (CC0), vendored as the files used in
`thaw-viewer/art-src/kenney/` (19 kB with the pack's license) and recolored
by `build_atlas.py` (greys to a steel ramp, orange to station amber, blue to
the power lane, green to the biofilter lane), on a hand-drawn pad: the hab
with the slot pips, the generator (thermal light), the battery bank (power
light), the greenhouse (biofilter light), a depot, a dish and a mast. Module
lights and cracks keep ART-3's rules. `assets/LICENSES.md` has a row per
vendored file, and its test covers `art-src/kenney/`.

**Zones as places** (`src/art/regions.rs`, `ground.wgsl`). Each zone is a
region with a biome from its resources: vent field (ore), crystal field
(cryo crystal), moss hollow (xenoflora), ice sheet (none), and the camp
round the station. The region is a noisy disc, 0.42 of the distance to the
nearest zone (14 to 46 world units). It carries the zone's state, each cue
with a form that reads without color:

| state | what the region shows |
|---|---|
| thaw | ice-sheet cracks open into meltwater channels and then open water; moss spreads through snow hummocks; crystal hollows go wet; snow leaves the basalt; seracs and rocks sink |
| depletion | craters in a vent field, pits in a crystal field, bare soil in a moss hollow; satellites empty at 3/4, 1/2 and 1/4 of the node's maximum |
| plague | grey-violet ash, hatched; satellites wither with the node |
| flood | the lake takes the region's size, with its ripples |
| fog memory | never seen by the focused scientist: no biome, no satellites or dressing; remembered: greyed and cross-hatched, with the remembered depletion |

Each node gets three satellites (smaller copies of its prop, off the routes
and the name plate), and ice sheets, crystal fields and vent fields get
seracs or basalt rocks.

**Weather** (`src/art/weather.rs`, `ground.wgsl`). Steam over every vent
and its satellites, as thick as the vent is full and none when run dry,
iced or withered; mist over a thawing zone, thickest at level 0.5; drifting
snow streaks over frozen ground that die away as it thaws. All run on the
playhead and hold still above 480 ticks a second.

**Checks at the head of the branch.**
- Wasm (`wasm_size.sh`): 17.88 MB raw, 5.60 MB gzipped against the 6.1 MB
  budget (5.41 before v2; the 2x atlas and the kit add about 0.19 MB).
- Frame time, stride-1 18000-tick fog recording, fog and messages on, 480
  ticks a second, release, native: frame mean 16.7 ms (display-paced), p99
  19.0 to 19.7 ms, main-world work mean 1.6 ms, p99 3.9 to 5.5 ms; with
  the follow camera p99 20.8 ms, work p99 6.6 ms. Inside the section 5
  bounds.
- Shots (inspected; `docs/reboot/art_shots/v2_*`): default zoom
  `v2_regions_fauna_2000.png` (and `_color_gray`), `v2_regions_thaw_9000.png`,
  `v2_regions_fog_focus1_3600.png`, `v2_station_fauna_2000.png`; follow
  mode `v2_regions_follow_s0_2000.png`, `v2_station_follow_s1_2000.png`,
  `v2_camera_follow_action_fauna_2000.png`,
  `v2_camera_follow_s0_repel_110.png`.

**Open.**
- The plague's region look is tested on synthetic node looks, not seen in
  a shot: no committed fixture has a plague (ART-3 used an uncommitted
  `deplete_1x` recording).
- No committed fixture has a zone without resources, so the ice-sheet
  biome is seen only in the thaw of other biomes' shots, not on its own.
- Pinch on a touch screen and the web URL parameters were built and
  compiled for wasm but not tried in a browser.
- Figures are still the ART-4 and ART-5 drawings, rasterized at 2x; the
  proposal's 96 px redraws with more pose frames (V2-5) are not done.

**Follow-mode fix (wip/art-v2b, 2026-09-25).** The coordinator found
`v2_camera_follow_action_fauna_2000.png` showing the pre-v2 station and
bare zones. Follow mode itself was fine: that shot and
`v2_camera_follow_s0_repel_110.png` were taken in the camera commit
(`a0c94ebe`), before the station compound and the regions existed, and
were not retaken. Nothing in the regions, props or station keys on the
camera mode or the zoom. Both are retaken with the head build, with the
other follow shots, and checked against the default-zoom shots of the
same tick (`v2_regions_fauna_2000.png`, `v2_station_fauna_2000.png` and the
new `v2_repel_110.png`): the same regions, props, compound, steam and
fauna. The edge markers change:
- a zone gets no marker while its name plate is on screen (the map area
  plus the legend strip over it), so a zone is never named twice;
- scientists with their labels, fauna and on-screen name plates are
  obstacles: a marker slides along its edge off them, so a marker on the
  top edge no longer covers a figure. Tests cover both.
All 13 classic shots stay byte-identical to `06d1e4a6`; viewer tests 147.
