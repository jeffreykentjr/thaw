# Promotional images

Final-look stills of the Thaw viewer as of 1 October 2026, at the end of the
game-look sprint (see [the handoff](../reboot/ART_HANDOFF_2026_10_01.md)).
Everything here shows the shipped build, with no before-and-after.

- `contact_hero.jpg` and `contact_showcase.jpg` show the whole set at a glance.
- `hero/`: in-game frames at 3840x2160, captured with the HUD hidden.
- `hud/`: the seat and replay HUDs at 1920x1080, the size the HUD is laid
  out for. At 4K the panels do not scale up and read small.
- `characters/`, `creatures/`, `world/`: Blender renders of the shipped
  meshes on a studio backdrop, lit like the game (a warm key from the upper
  left, a cool fill).

The images here are JPEG (quality 90). The full-resolution PNGs, the motion
clips and the sizzle reel are not in git; they are backed up to S3 (see
[the run archive](../reboot/run_archive.md), label `promo-2026-10-01`).

## Picks

For a single key image: `hero/04_colony_at_the_ice_edge.jpg`. For a threat
beat: `hero/11_leviathan_threat.jpg`. For the characters:
`characters/scientists_lineup.jpg`. For scale: `creatures/fauna_lineup_to_scale.jpg`.
For the game UI: `hud/seat_hud_vent_pass_1080p.jpg`.

## Hero frames

| File | What it shows |
|---|---|
| 01_full_map_establishing | The ochre valley and the station inside the snowfields, the ice crater and meltwater basin to the right, vents steaming in the foreground |
| 02_full_map_leviathans | The same map under threat: leviathans with threat rings over the fungus grove at the edge of camp |
| 03_camp_and_vents | Two scientists working the vent field below the station, glowing fissures and steam, the fungus grove and a grazer behind |
| 04_colony_at_the_ice_edge | All three scientists, the dome, huts, tanks and stack against the crater cliff, the blue basin and the glacier ridges |
| 05_station_close_trio | The teal dome with lit windows, brass tanks and the stack, with all three scientists at the door |
| 06_haul_to_the_dome | Two scientists striding to the dome door to deposit |
| 07_biologist_vent_gather | The biologist gathering in the vent hollow: sparks, glowing fissures, two steam plumes |
| 08_biologist_crystal_field | The biologist walking out to the crystal field on blue-shadowed snow |
| 09_fungus_grove | The orange fungus grove beside the crawler and the field instruments |
| 10_crystal_gather_pair | Two scientists gathering at a crystal cluster, with a spark burst |
| 11_leviathan_threat | The leviathan over the engineer inside its threat ring on the frozen basin, a stalker at lower left |
| 12_stalker_at_crystals | A stalker closing on the engineer at the crystal cluster below the crater cliff |
| 13_ice_cliff_and_glacier | The crater's ice cliff, the frozen basin and the glacier ridges |

## How they were made

Each hero frame is one viewer capture of a committed fixture. Run from
`thaw-viewer/` with a release build:

```
thaw-viewer --frames tests/art_fixtures/<fixture> --paused --at-tick <tick> \
    --camera <camera> [--follow <scientist> --zoom <zoom>] --world-only \
    --screenshot <out>.png --screenshot-size 3840x2160 --wait-frames 30
```

| File | Fixture | Tick | Camera |
|---|---|---:|---|
| 01 | art_pacing3 | 800 | full |
| 02 | art_fauna | 2300 | full |
| 03 | art_fauna | 2300 | follow 0, zoom 1.6 |
| 04 | art_pacing3 | 600 | follow 2, zoom 1.3 |
| 05 | art_pacing3 | 1350 | follow 0, zoom 3.5 |
| 06 | art_pacing3 | 300 | follow 0, zoom 5 |
| 07 | art_pacing3 | 900 | follow 2, zoom 4.5 |
| 08 | art_pacing3 | 600 | follow 2, zoom 4.5 |
| 09 | art_pacing3 | 1470 | follow 2, zoom 3 |
| 10 | art_pacing | 400 | follow 1, zoom 5 |
| 11 | art_repel | 740 | follow 1, zoom 2.4 |
| 12 | art_repel | 1020 | follow 1, zoom 3.5 |
| 13 | art_repel | 450 | follow 1, zoom 1.4 |

The HUD frames drop `--world-only` and use 1920x1080: the seat frame is
`--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244
--seat-play`, and the replay frames are art_pacing3 at tick 800 (full) and
1350 (follow 0, zoom 3).

A desktop compositor clamps the window to the monitor, so a 4K capture on a
smaller or ultrawide screen comes out at the wrong size and framing. Capture
on a headless compositor with a large virtual monitor:

```
setsid nohup mutter --headless --wayland --no-x11 --virtual-monitor 4096x2400 \
    --wayland-display thaw-promo-4k >/dev/null 2>&1 < /dev/null &
WAYLAND_DISPLAY=thaw-promo-4k thaw-viewer ...
```

The same `--zoom` frames tighter at 4K than at 1080p, so scout at the final
size.

The studio renders come from `tools/viewer/promo/render_showcase.py OUT
NAME...` (Blender 5.2.1, Cycles, 128 samples, AgX). Each NAME is a spec in
`tools/viewer/promo/specs/`. To render a new creature the same way, copy
`grazer_hero.json` and change the mesh. The suits' authored emission is
turned off for these renders because it washes out under studio light, as
`tools/viewer/render_scientist_portraits.py` also does.

The sizzle reel is cut by `tools/viewer/promo/build_reel.py PROMO_DIR` from
twelve viewer clips and the stills, with the game's own ambient beds and
cues as the soundtrack.
