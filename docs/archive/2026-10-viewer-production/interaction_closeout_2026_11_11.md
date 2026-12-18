# First-person interaction and capture closeout

Implementation and validation accepted November 12, 2026. Started November 11.
Final CI, squash merge and cleanup follow the delivery steps below.

The player should see the instrument touch the work, keep a clear view of
the target, and finish a supply mission through the same controls on native
and both browser renderers. The developer should be able to capture the HUD
without hanging and distinguish a reproduced bloom fault from an inconclusive
probe. This plan tracks that bounded follow-up to the
[accepted viewer finish](../../play/shots/viewer_finish_2026_11_10.md).

The starting code is `27b540df5`. Implementation and evidence belong to this
change; the existing production course remains the broader release program.
This work does not claim completion of every curated mission, novice testing,
hosting, protocol publication or the repository rename. It needs no paid
models, image generation or cloud hosts. Simulator rules, mission configs,
the frozen paper and witness references stay unchanged.

## Work and exit criteria

### HUD capture

- [x] Reproduce the HUD-only gallery stall and identify the actual blocking
  readiness condition before changing it.
- [x] Repair the readiness lifecycle without allowing incomplete fonts,
  images, shaders or required world captures to pass as successful images.
- [x] Add focused behavior checks for the failure and repair, including an
  unfinished dependency that must still block or fail explicitly.
- [x] Run `tools/viewer/gallery_still_check.sh` to completion. Both seat and
  replay galleries must contain every requested state at both sizes; their
  short and long waits must satisfy the existing equality checks. Retain
  actor-position, text-overflow and glass checks. Repair blocking UI defects
  exposed by the restored check rather than lowering its thresholds.

### Visible work contact

- [x] Capture the current gather and process failures before editing. Freeze
  a small case list covering ore, crystal, biological resources and the
  station panel, including the previously failing distant fauna sequence.
- [x] Make the instrument contact the actual visible work surface. The point
  used by the pose, effect and measurement must agree with the drawn asset's
  transform and observed state. Moving a logical target alone is not a fix.
- [x] Meet the existing 0.1 suit-meter view-model contact target at gather and
  process impacts in those cases, with independently inspected approach,
  hold and release in timed frames and retained normal-rate playable copies. The target and instrument must stay in
  frame; hands must not pass through crystals or other work geometry.
- [x] Preserve recorded scientist positions and legal simulator actions.
  Camera approach and recovery must pass the existing motion, collision,
  void and toggle limits. The two stale queued gestures have the narrow
  coverage migration described below; other reference values and allowances
  remain unchanged.
- [x] Check pending work, missed start observations, interruption, target
  changes, completion followed by delivery, seek, rewind and prefix replay.
  Unobserved outcomes must not produce contact or success effects.

### Complete supply mission through controls

- [x] Complete canonical First supply on native, WebGPU and WebGL2 from its
  original configuration, using the existing actual-input selfplay driver.
  It must send keyboard, pointer and wheel input, not submit hidden commands
  directly to the bridge or simulator.
- [x] Exercise both playable cameras, an actual work interruption or command
  replacement, reconnect, resumed control, real processing and delivery,
  all mission requirements and the authoritative winning debrief.
- [x] Use the ordinary scripted companions where a single scientist is
  granted. Preserve controller grants and restricted observations. Record
  the exact mode and checks; scripted testing is not novice playtesting.
- [x] Repeat the canonical solvability check and replay each actual-input
  action record at its recorded landing ticks with the matching simulator.
  Retain failed attempts and full loading-to-debrief video, not just a win
  screenshot. Review the visible chronology on every renderer.

- [x] Review initial scene load, camera changes and reconnect in the full live videos. An unfinished world
  must show explicit preparation until actual geometry, materials and pipelines
  are ready. Preserve loading failures, ordinary work and world-only frames.

### Bounded bloom investigation

- [x] Run fresh-process matched 30-second clips with bloom on and off, up to
  20 clips per mode. Use the same build, recording, camera, clock, dimensions
  and schedule, and compare decoded frames within each mode, including
  differences smaller than the ordinary clip tolerance.
- [x] The fault did not reproduce, so the conditional rendering repair was
  not entered. A reproduced failure would require causal isolation, a negative
  control and repeated comparisons with the existing acceptance limits.
- [x] If it does not reproduce within that bound, record the exact sample,
  commands and limits as inconclusive. Do not call the historical fault
  fixed, raise tolerances or disable production bloom to conceal it.

## Shared acceptance and delivery

- [x] Run native and WASM format/lint/tests and affected Python suites.
  The existing five motion cases must retain coverage and pass unchanged.
  All four official art cameras, including the vent mirror, retain 12/12
  and independent visual approval. Numeric bands alone are insufficient.
- [x] Pass repeated capture, first-person boundary, toggle, gallery and actual
  browser checks on the combined production build. Test new observation
  consumers under fog and replay boundaries. Keep informational overlays
  out of world-only frames.
- [x] Obtain fresh built-in source review and independent HUD/contact/motion
  and full mission chronology review, and repair blocking findings. The tested
  runtime code passes CI. Final-head CI and merge remain delivery steps below.
- [x] Update this plan with completed checks and links to one short accepted
  record and comparison sheet. Keep large clips, lossless diagnostic samples,
  failed attempts and logs outside disposable build folders at
  `~/Documents/scratch/thaw-interaction-closeout-evidence`.
Delivery requires completed green CI on the exact final pull-request head and
current main before squash merge. After merge, preserve the required evidence,
stop owned processes by verified identity, inspect ignored and untracked files,
clean private targets, remove completed worktrees and update the status board.
The [pull request completion note](https://github.com/jeffreykentjr/thaw/pull/923)
records those post-commit actions after they actually happen. An unexplained
draft or running local job is not a completed delivery.

## Progress

The [accepted record and comparison](../../play/shots/interaction_closeout_2026_11_12.md)
close the implementation and validation criteria above. Native and WASM lint,
960 viewer tests with 12 existing ignores, 1,092 driver tests, affected Python
suites, all original motion/art/ground/capture checks and independent source,
artifact, visual and control reviews pass. Each renderer completes canonical
First supply through actual controls and replays exactly to the win at tick
2400: three final attempts, three wins, no retries.

View preparation now covers initial scene load, camera changes and reconnect
until actual renderer readiness. Earlier control wins, rejected native loading
videos and rejected paused fixtures remain retained separately. The normal
motion limits, actor positions, game rules and production bloom remain intact.
The bounded bloom investigation is inconclusive, not a fix.

Large source/build/frame/video/audio evidence, exact action records, failed
candidates and independent reviews are retained outside disposable targets at
`~/Documents/scratch/thaw-interaction-closeout-evidence`. Timed frame
review and scripted companions are not novice or real-time human playtesting.
Final CI, merge and cleanup follow the delivery procedure above.
