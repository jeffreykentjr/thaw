# Gameplay visuals and open work

This inventory helps players and content authors see which simulation behaviors
have a readable representation in the playable viewer. It also directs the next
art work toward missing feedback instead of adding unrelated decorative assets.
It is a manual source audit dated October 4, 2026, not a visual acceptance gate.
An implemented cue does not establish that it is readable in both cameras.

## First-person quality

The owner judged the arm, held object, and their surfaces too crude on October 4.
They remain unfinished. The earlier [helmet work review](animation.md#helmet-work-model)
accepted a narrower geometry correction, not the quality of a finished game asset.
The [authored equipment pass](first_person_equipment.md) replaces the plain sleeve,
mitten and shaft with a textured forearm, formed glove grip and field instrument.
Independent complete motion review accepts this incremental asset improvement.
Since October 5 the glove reaches the station's door for a deposit and
hands a cargo cartridge into it, a gather aims its instrument at the node's
near face, and the fingers curl from a grip
([reach, grip and handover](first_person_equipment.md#reach-grip-and-handover)).
Sample extraction and recipe-specific processing remain unfinished.

The next action pass needs readable contact surfaces, visible sample handling,
and enough articulation to communicate grip and work. Reuse authored geometry,
spatial UVs, offline material recipes, seams and fittings.
Keep the accepted suit role colors. Inspect gathering, processing, delivery,
and repelling in motion at actual native and narrow browser sizes. Include
anticipation, contact, result, and recovery, not only the best pose.

## Player actions

The action inventory follows [the protocol](../../thaw-protocol/src/types.rs).
The current close-view beat queue covers only gather, process, deposit, and repel.

| Gameplay | Current representation | Missing or unverified |
| --- | --- | --- |
| Travel and arrival | Moving scientist, distance-driven gait, camera movement and settled idle | Foot contact on arbitrary slopes, readable turns, first-person comfort |
| Harvest crystal | Gather pose, generic strike burst, quantity-dependent resource look | Recognizable cutting/mining instrument, visible contact on the crystal, chips and changed working surface |
| Harvest ore | Gather pose, generic strike burst, vent steam follows reserve | Resource-specific contact, excavation and loaded sample |
| Harvest fungus or custom resource | Gather pose and shared burst; custom appearances can scale with quantity | Sampling action distinct from mining; contact at actual biological height; creator-defined cues |
| Process | Glove beat, station puff and brighter windows, cargo result in HUD; observed completion preserves result effects without restarting the long pose | Input insertion, recipe-specific transformation and visible output; custom processing stations |
| Deposit | Glove beat, cargo arc and destination ring, supply counters; immediate delivery after processing retains its own pose | Held item and socket contact; distinguish accepted supply from spoiled supply |
| Build | Isometric work pose and completed structure appearance | Construction stages, material placement and a first-person build beat |
| Repair | Isometric work pose and health progress in HUD | Damaged versus repaired surface, correct component contact and close-view repair beat |
| Maintain station | Command receipt and subsystem state | Identify the serviced subsystem; replace parts and show restored operation |
| Repel fauna | Tool pulse, impact sparks, repel pips and window; witnessed leviathan departure requires an explicit observed ID and visible zone | Reliable target framing in live seats, instrument identity, impact and retreat visible together |
| Send message | Radio receipt, captions and matched delivered phrases | Human microphone flow; message quality must not be inferred from a decorative signal |
| Quarantine | Pose/status and audio cue | Recognizable station location and transition; distinguish action receipt from actual confinement |
| Set marker, claim or release task | Shared note/task UI | Field marker and clear ownership/state change if world-space presentation is added |
| Store or take raw goods | Inventory/cache UI | Cache prop, stack insertion/removal and carried sample |
| Give raw goods | Inventory result | Handoff between nearby scientists and the transferred stack |
| Publish route | Team-map knowledge changes | Visible survey/report action and distinguish newly shared from already known routes |
| Use authored control | Offered interaction, receipt and its resulting world state | Generic control prop, operated state and creator-selectable interaction animation |
| Wait or cancel work | Command/order state | Consistent release of held objects and return to idle without popping |

## World changes and challenges

| Gameplay | Current representation | Missing or unverified |
| --- | --- | --- |
| Earthquake and structure damage | Observed quakes trigger a brief jolt and ochre flash; complete follow/helmet motion review accepts the scoped cue | Dust and damaged structure appearance; packaged browser quake checks |
| Flood | Observed disaster events retain kind, tick and visible zones for existing shake/flash | Rendered restricted live flood response |
| Station failure or integrity loss | HUD warnings; failure/integrity jolt in supported recordings | Clear affected equipment, failure versus low stock, live event path and recovery feedback |
| Leviathan arrival, strike and retreat | Creature, timing/pips, beam, strike and exit effects in spectator history | Full-motion review accepts witnessed departure continuity; complete first-person visibility remains open and some strike cues are suppressed in focused fog views |
| Fauna feeding, travel and birth | Observed positions, separated groups, grazer clips | Feeding back into walk, turns, arbitrary speeds/slopes, birth appearance and prop/crew overlap |
| Fauna consumes or changes resources | Reserve/quantity changes | Show the animal's actual contact and consumed resource, distinguish from human harvest |
| Thaw or refreeze | Ground dressing, biome changes and mist | Transition readability and access becoming available in both cameras |
| Resource depletion, regrowth and quality | Resource stages, custom quantity scaling and vent activity | Distinct renewal and grade changes; harvested amount must match feedback |
| Pollution and cleanup | Observed pollution influences terrain dressing; HUD readings | Source, spread and cleanup clearly distinguished; confirm visibility at play scale |
| Weather and seasons | Snow/steam/mist plus observed weather text | Weather modifiers and seasonal growth require a readable common vocabulary |
| Research completion | Progress/goals and resulting route/resource/world changes | Visible experiment, commitment, completion and consequence; no universal research work animation |
| Route opens, closes or becomes hazardous | Known route state and map presentation | A readable physical crossing, obstruction or hazard at eye level |
| Corruption or misleading reports | Restricted telemetry, actual radio text and status | Evidence-based visual discrepancies; never reveal hidden corruption with a special glow or pose |
| Custom goods, species, structures and Lua effects | Presentation pack or generic fallback, actual known state | A documented creator contract for animation/contact/effect cues beyond static appearances |
| Exhaustion, injury and recovery | Scientist pose, energy/status and some strike cues | Live feedback at the affected body and clear recovery transition |
| Win or loss | Settled mission debrief and result | In-world end beat and continuity into the next session |

## Source audit and next work

The main implementation points are [first-person geometry and targeting](../../thaw-viewer/src/ego.rs),
[action beats](../../thaw-viewer/src/fx/beats.rs),
[camera shake](../../thaw-viewer/src/fx/shake.rs),
[creature effects](../../thaw-viewer/src/art/beasts.rs),
[custom appearances](../../thaw-viewer/src/art/presentation.rs), and
[live seat projection](../../thaw-viewer/src/seat/model.rs).
Live seats now retain a short [observed event history](event_feedback.md),
preserving kinds, original times, visible affected zones and creature IDs used
by effects. This repairs one-tick quake loss between display refreshes; it does
not establish that every creature response is readable.
Completed custom structures are drawn at fixed growth regardless of health.
Those are functional gaps, not problems a texture generator can fix.

Work first on close-view articulation, correct target/contact framing for harvest
and repel, visible samples and carried goods, and smooth recovery. Observed event
delivery and witnessed departure continuity now have scoped checks. Then add
construction/repair/maintenance beats
and the corresponding damaged/working/complete prop states. Accept each change
in a complete actual-play sequence with the HUD visible. Preserve earlier failed
captures and name the remaining gaps. A legal-action win alone is insufficient.
