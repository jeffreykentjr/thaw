# Continuing the playable-world work

The [October 6 production course](production_course.md) adds whole-scene and
equipment-family production to this sequence. It retains every curated mission
action below and distinguishes integrated gameplay acceptance from narrow
source, still-image or motion checks.

The owner authorized this course after the October 5 viewer handover. Finish
all curated mission actions before calling the first playability milestone
complete. Broader worlds, creator workflows and engine improvements follow;
this sequence does not remove them from scope. Human playtesting is deferred
and does not block implementation or automated actual-input checks.

## Restore trustworthy checks

The inherited push finished its merges with green CI. The continuation replayed
the integrated main build, rather than relying on the per-branch records.
Its display-free adversarial probes found capture and motion checks accepting
incomplete evidence. Five fixed-clock native motion captures also found two
camera regressions that were not rerun after the last rebases.

| Check | Required repair |
| --- | --- |
| Capture comparison | Exact frame lengths and PNG dimensions, complete raster data, decoded pixels rather than PNG filter bytes, no stale captures |
| Motion comparison | Contiguous frames and fixed tick progression, camera modes, drawn actor and bone coverage, named action cases, first-person contact from propagated transforms |
| Camera motion | Repair work-camera linear jerk and repel angular jerk without increasing the existing allowances |
| Queued merges | Completed successful CI on current main and the exact PR head, confirmed merge results, preserved local worktrees |

These additions protect concrete workflows: a failed recording must not count
as a deterministic capture, and hiding an actor or dropping an action must not
make its motion score improve. Existing numeric motion limits stay unchanged.
New action-contact coverage is measured from the rendered attachment and
does not establish that its distance is already acceptable to a player.

## Complete the curated actions

Use one observed target and outcome for body poses, close-view attachments,
effects, carried goods and UI. Present anticipation, contact, result and
recovery in complete actual-play sequences. An action receipt is not a success;
resource changes, delivery and damage must follow observed world outcomes.

| Player activity | Representation to finish |
| --- | --- |
| Gather crystal, ore, biological and custom goods | Resource-specific reachable contact, extraction, changed stock and visible sample |
| Process and deposit | Inputs, recipe-specific work and output, item-specific carry, transfer and accepted delivery |
| Repel fauna | Visible target, hit and observed retreat together, with readable recovery |
| Build, repair and maintain | Work component, placement or replacement, construction and damaged/repaired states |
| Field controls and research | Offered control, operated state, committed research and observed consequence |
| Quarantine and conflicting reports | Recognizable action location and confinement; discrepancies based on known evidence, without a hidden corruption tell |
| Cancel, reconnect and change scientists | Released work, retained observations, recovered control and settled idle |
| Human pings | Six explicit signal choices, visible placement, recipients, current cost and channel availability, actual delivered receipts |

Extend presentation packs with optional contact anchors, state variants, item
appearances and rig clips. Existing packs must continue loading, and generic
fallbacks must remain usable. Update player help and runnable creator examples
alongside their features. The [visual inventory](../../play/visual_gameplay.md) tracks
the unaccepted gaps.

## Continue engine and world breadth

Reconcile crowd-scale caches with the merged avoidance memo before reviewing
them. Measure ordinary and 48-scientist native and browser frame pacing, with
the actual scene and camera settings. Do not merge the bloom probe branch as
production code. Compare repeated baseline, bloom-free, settling and mip
initialization captures; isolate a fix or make the deterministic bloom-free
capture profile explicit. Keep approach and planted-foot quality in the motion
review. GPU effects, a shoulder camera and engine upgrades remain queued until
their dependencies and renderer fallbacks are ready.

Then build reusable landscape generation, authored level rules, distinct
missions, fauna using supported behaviors and rigs, and coherent offline
materials. Demonstrate breadth through a fresh multiworld gallery and reel,
including both playable cameras. Asset production should follow reusable
recipes and authoring contracts rather than repeated manual agent tuning or
required paid image generation.

## Acceptance and review

Exercise native, WebGPU and WebGL2 actual input, including narrow browser
layouts. Cover every curated mission from its unchanged initial state,
including research, authored controls and conflicting reports. Preserve legal
wins, repeats and exact action replay. Do not substitute an API-only scripted
win for an input or visual check.

Review full chronological motion independently, plus original-size and
900-pixel stills; retain the art bible's per-camera regression rule. Capture
the HUD and ordinary recovery, not just the best pose. Keep CI green on the
exact PR head and check main after each merge. Paid calls require authorization;
the frozen paper remains outside this work.
