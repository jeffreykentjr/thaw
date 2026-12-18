# Viewer and seat development notes

These pages are for people working on the viewer, the human seats and their
content. To play the game, start with
[First supply](https://jeffreykent.dev/docs/thaw/first-supply.html) in the Thaw
book.

## Seats and sessions

- [Direct the expedition](continuous_play.md): the Python continuous-seat
  launcher, with commander orders and first-person controls.
- [Research human seat](player_guide.md): the paused research seat that
  `scripts/play.py` opens.
- [Controller grants](controller-grants.md): one shared-tick session for
  several controllers, each with its own scientists and views.
- [Observed event feedback](event_feedback.md): how seats keep one-tick events
  between display refreshes.
- [Pings](pings.md): the shared point-and-signal vocabulary for people and
  models.
- [Checking public station evidence](public_evidence.md): the Station evidence
  drawer in the conflicting reports missions.
- [Check play without a human tester](selfplay.md): verification, scripted
  play and capture.
- [Richer playable worlds](richer_worlds.md): the delivery record for local
  commander and single-scientist play.

## Presentation

- [Scientist motion](animation.md) and the
  [motion reference bar](reference_bar.md).
- [Positional sound](audio.md).
- [Presentation physics](presentation_physics.md): quake rubble, cargo sway
  and repel recoil.
- [Render tiers](render_tiers.md).
- [Gameplay visuals and open work](visual_gameplay.md).
- [Close-view field equipment](first_person_equipment.md).

## Asset authoring

The [world authoring guide](../../tools/worlds/README.md) covers generated
levels, custom resources, species and presentation packs, and
[offline surface materials](../../tools/viewer/MATERIALS.md) covers asset
authoring. These records support them:

- [Offline material review](material_review.md)
- [Shared field-kit authoring](field_kit_authoring.md)
- [Attached colony parts](colony_supported_parts.md)
- [Grazer surface review](grazer_surface_review.md)
- [Observed structure appearances](structure_appearances.md)
- [Spacious station blockout](spacious_station_blockout.md),
  [stable station aprons](stable_station_aprons.md),
  [higher station consoles](raised_station_consoles.md) and
  [station construction surfaces](station_construction_surfaces.md)

Earlier production plans, review records and the hosted-play roadmap are in
[the archive](../archive/README.md).
