# Action and station effect review

This is the first small 3D action response pass over the recorded viewer. It
uses reusable meshes and replay tick driven transforms. It does not change
simulation behavior, action timing, or the replay file.

The captures below come from the native Vulkan viewer on the AMD Radeon 8060S,
at 1440 by 860, after 120 render frames so embedded meshes have loaded. They
show real recorded episodes or the committed seat session. Spectator replays
were paused at the named tick.

| Capture | Source | What to inspect |
|---|---|---|
| [Gather](art_shots/commercial_action_gather.png) | `art_fauna.thawrec`, tick 17, scientist 0 follow | A cyan tool scan connects the worker to the ore outcrop, with chips at its endpoint. |
| [Process](art_shots/commercial_action_process.png) | `art_fauna.thawrec`, tick 61, scientist 0 follow | Two amber work lights pulse above the processing bays, with short exhaust and sparks. |
| [Repel](art_shots/commercial_action_repel.png) | `art_repel.thawrec`, tick 110, scientist 0 follow | Repel charges at the hands and a beam connects only to a visible fauna target. |
| [Strike](art_shots/commercial_action_impact.png) | `art_repel.thawrec`, tick 500, scientist 0 follow | A short shock pulse accompanies the recorded strike. |
| [Station warning](art_shots/commercial_action_warning.png) | `art_fauna.thawrec`, tick 2500, scientist 0 follow | The low power bank has a physically mounted amber signal mast. |
| [Seat gathering](art_shots/commercial_action_seat_gather.png) | `session_fog_r60.jsonl`, seq 188 | The own scientist's tool scan lands on the ore outcrop; unknown zones receive no spatial action effect. |
| [Seat deposit](art_shots/commercial_action_seat_deposit.png) | `session_fog_r60.jsonl`, seq 600 | A recent deposit lights the outpost entry apron. |

Action cues require a known scientist position. In a playing seat they are
limited to that seat's own action. Repel beams require a fauna entry in the
restricted frame and do not target hidden fauna. The station lamps use only
public subsystem buffers and power status. A strike's spectator history is
not used for spatial effects in focused fog views because current sight does
not prove the strike was visible when it happened.

[Matched crop comparison](commercial_action_comparison.html) shows the same
recorded tick or seat sequence before and after the final legibility pass for
gathering, processing, and the station warning. The gather cue uses the same
cosmetic offset as the scientist model when two agents share one world
position; this does not move either scientist in the simulation.

The effects are intentionally restrained and still small at full map scale.
Repair and construction have authored hand sparks but no recorded condition
in these committed fixtures that shows them in action. Their locations and
readability need a later real episode review before those coverage rows are
closed. The station's equipment does not yet change its base material when a
subsystem fails; these lamps are a state cue, not that final response.
