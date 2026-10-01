# Human seat presentation review

The field guide in the human seat now follows the observation the seat already
receives. It leads a new player through exploration, gathering, return,
processing, and deposit. The current priority remains the station condition;
the field guide names the next part of the supply loop. A move target is still
selected with the existing M key or a direct map click, and every action still
sends immediately using the existing tool vocabulary and command clock.

The last command panel translates a seat result into a short receipt. It shows
the requested action, target when present, result status, landing tick, and
decision charge. Parsing happens when the result changes, not every frame.
Automatic waits no longer hide the last deliberate command receipt. The text
comes from the seat's result message and does not inspect spectator state.

Connection status now explains whether the viewer is rejoining a seat and
whether an unanswered command is held for resume. A takeover points the
player to the other tab. The end card uses the exact reported outcome and
survival time, and stops offering commands. It only mentions a full replay
when the session provides a reveal token.

## Review captures

The native captures use the committed free fake-provider seat session
`thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl`. `--seat-play` enables
the controls for a screenshot while capture mode sends nothing. The fixture
includes an open turn, a move receipt, messages, and an end state. Captures
are presentation review, not evidence of a human training session.

| State | Capture |
| --- | --- |
| First open turn at 1920 by 1080 | `ui_shots/onboarding_turn.png` |
| First open turn at 900 by 740 | `ui_shots/onboarding_turn_900.png` |
| Move targeting at 900 by 740 | `ui_shots/onboarding_target_900.png` |
| Move receipt at 1920 by 1080 | `ui_shots/onboarding_receipt.png` |
| End state at 1920 by 1080 | `ui_shots/onboarding_end.png` |
| End state at 900 by 740 | `ui_shots/onboarding_end_900.png` |

The live Chromium captures are `ui_shots/onboarding_web_turn.png`,
`ui_shots/onboarding_web_turn_900.png`,
`ui_shots/onboarding_web_target_900.png`,
`ui_shots/onboarding_web_message_900.png`, and
`ui_shots/onboarding_web_rejoined_900.png`. Chromium reported WebGL2, no page
errors, and the seat reattached after a page reload. The browser used its
SwiftShader WebGL2 path, so these captures do not establish AMD GPU browser
frame time.

The map input now accepts a stationary one-finger tap as the same immediate
selection as a left click. A drag continues to pan the camera, and a pinch
does not issue a command. The touchscreen review uses a real live seat and
checks the outgoing command log for exactly one `move_to` after one map tap.
The Chromium emulated-touch run selected M, then tapped Zone 6; the log held
one `move_to` command with `target_zone=6`, and the page reported no errors.
The captures are `ui_shots/onboarding_web_touch_turn_900.png`,
`ui_shots/onboarding_web_touch_target_900.png`, and
`ui_shots/onboarding_web_touch_after_900.png`.

The native viewer used the AMD Radeon 8060S Vulkan adapter. The browser run
uses a live paused human seat with a scripted teammate. It is a free
interaction check, not a certified result or a novice human training episode.

## Remaining presentation limits

- The 900-pixel layout fits, but the action bar and current prompt occupy much
  of the map's lower portion. It works as an interaction surface and still
  needs a more refined compact layout.
- The message composer exposes the research channel's raw kinds, byte budget,
  and validation errors. A first-time player can use it, but the wording is
  still technical.
- The fixture's `max_steps_reached` outcome is shown faithfully as "max steps
  reached." A scenario-specific explanation would need a new, explicit seat
  field rather than a guess from spectator state.
- Browser checks used Chromium SwiftShader and emulated touch. A physical
  touchscreen and AMD GPU browser performance remain unmeasured. A novice
  human Training session remains the separate P5 acceptance check.
