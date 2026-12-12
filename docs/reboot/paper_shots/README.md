# Candidate gameplay screenshots for the mechanics paper

A resource of options, not chosen figures. Every image is a 1440x860 offscreen
capture from the viewer, rendered from committed fixtures, so the set is
reproducible with `make_shots.py` (it takes about 20 seconds after
`cd thaw-viewer && cargo build --release`).

Nothing here is under `paper/`; copy a chosen image there when a figure is
decided.

| file | shows | good for |
|---|---|---|
| `01_overview_fauna_flood_t2000.png` | whole map in the default art: zones as biome regions, the station, a flood lake, grazers, a leviathan coiled on a zone | the "what Thaw looks like" overview figure |
| `02_thaw_front_t6400.png`, `03_thaw_front_t9000.png`, `04_thaw_front_t11800.png` | the thaw front advancing on `thaw_econ133_1x` | a three-panel strip for the non-stationarity mechanic |
| `05_leviathan_arrives_t110.png` | a leviathan lands on the station | joint action, before |
| `06_joint_repel_t140.png` | both scientists repelling it at the station | joint action, during |
| `07_stalker_t500.png` | a stalker hunting a scientist | threat response |
| `08_after_repel_t1310.png` | the world after the repel | joint action, after |
| `09_fog_team_view_t3308.png` | the team's fog view on `fog_r60_1x` | fog of war, team level |
| `10_fog_focus_s0_messages_t3308.png` | one scientist's own fogged view, with its memory, comm range and a message on the wire | fog plus messaging; the clearest "partial information" image |
| `11_fog_focus_s1_t3600.png` | the other scientist's fogged view | pairs with 10 to show two different pictures of one world |
| `12_fog_decisions_t3308.png` | fog with message and decision layers | analysis layers over play |
| `13_follow_s0_repel_t140.png` | follow camera at 2.5x on the repel | close-up of joint action; the most legible single image |
| `14_follow_s0_fauna_t2000.png`, `15_follow_s1_station_t2000.png` | follow camera close-ups | scientist-level detail |
| `16_markers_world_fauna_t2000.png` | timeline markers by category | how a run is read in the viewer |
| `17_classic_fauna_t2000.png`, `18_classic_thaw_t9000.png`, `19_classic_fog_messages_focus0_t3308.png` | the classic analysis look of 01, 03 and 10 | figures that should read as a diagram rather than a game; they print better in grayscale |
| `20_seat_start_t60.png` to `23_seat_end_t6225.png` | the human seat: exactly what a scientist is shown (own fog, team log, turn strip, end card) | the "same observation for humans and models" claim |

Caveats for paper use:
- The fixtures are short test recordings played by scripted controllers and
  the fake provider, not model runs. The side panel shows fixture names such as
  `test_viewer_repel` and, for the repel fixture, an `UNKNOWN` outcome badge
  (the recording stops before the episode ends). Crop the panel, or re-record
  a fixture from a model trace, before using a panel in a figure.
- The art is not final (`art_design.md` section 11); the classic look is
  stable and byte-reproducible.
- For a figure that needs a model run, record one with
  `tools/viewer/record_spectator.py` during a run, or rebuild frames from a
  trace with `tools/viewer/export_replay.py`, and add a line to
  `make_shots.py`.
