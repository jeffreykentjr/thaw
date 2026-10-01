# Game-look target frames

Owner-approved target frames of 2026-09-29 for the viewer's game look: the illustrated stylized
PBR world, the bright modular kit station (teal dome, cream huts, brass tanks, rust stack), the
frosted instrument glass HUD, and an optional dusk preset. How to use them, and the numbers
measured from them, are in the `thaw-art-bible` skill (`tools/viewer/art_bible/`).

These are image-model paintovers of real viewer captures (Gemini 3 Pro Image via OpenRouter). The
two HUD frames are HTML/CSS with OFL fonts (Barlow, Barlow Condensed, JetBrains Mono) drawn over the
captures. They are art-direction targets, not evidence of implemented features.

JPEG, quality 85, 1920x1080. Source captures come from `tools/viewer/scene_review.sh`: full and
follow from `tests/art_fixtures/art_fauna.thawrec` at tick 2000, seats from
`tests/seat_fixtures/session_fog_r60.jsonl` at the given seq.

| File | Painted over | Notes |
|---|---|---|
| `full.jpg` | full-map capture | world and station kit |
| `follow_s0.jpg` | follow capture of scientist 0 | world and station kit; key light on the right |
| `seat_3244.jpg` | seat capture, seq 3244 | world; repainted 2026-09-29 with the kit; key light on the right |
| `seat_1040.jpg` | seat capture, seq 1040 | world; repainted 2026-09-29 with the kit |
| `hud_seat.jpg` | seat capture, seq 3244 (old look) | HUD only |
| `hud_full.jpg` | full-map capture (old look) | replay HUD only |
| `preset_dusk_full.jpg` | full-map capture | optional dusk preset, never the default |

Seat targets repainted, 2026-09-29: the seat camera is now centered on the whole window (the HUD
sidebar is gone), so `seat_3244.jpg` and `seat_1040.jpg` were repainted over the centered engine
captures in the approved style (Gemini 3 Pro Image via OpenRouter, 5 generations, $0.72), keeping
the old frames as `*_v1_sidebar.jpg`. The new seat_1040 also shows the approved kit station where
the old one still had the retired compound. For the vent pass, the v1 frame remains the reference
for material cues (cool blue-grey rock shadow, moss, glowing crack seams).
