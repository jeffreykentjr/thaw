# Gameplay visuals and open work

This inventory helps players and content authors see which simulation behaviors
have a readable representation in the playable viewer. It also directs the next
art work toward missing feedback instead of adding unrelated decorative assets.
It is a manual source audit updated October 6, 2026, not a visual acceptance gate.
An implemented cue does not establish that it is readable in both cameras.

## Integrated work and active reviews

The tables below describe integrated behavior. Each addition has its own
review scope and remaining gates:

- A candidate [observed-work repair](first_person_equipment.md#observed-human-work-under-review-2026-10-06)
  makes the human seat's own pending gather and process visible without waiting
  for completion. Continuous contact, interruption and replay checks pass
  locally. Full renderer review remains open; equipment art and usable station
  framing are unfinished.
- Merged shared authored resource placement and contact anchors repair alignment
  through fog discovery and replay rewind. Physical gathering contact and
  station framing remain open. A smaller processing target-distance metric
  came from correcting the target, without moving the glove into contact.
- The merged offline equipment authoring workflow uses named material roles, packed
  construction charts and three shared texture maps. Its selected preview
  stills improve glove and instrument form. The maps remain nearly plain;
  finished texture quality, carried-item fit and complete action motion are
  unaccepted. The preview assets have not replaced the bundled assets.
- A public evidence drawer names observed supply deliveries and confinement.
  Full trust-mission input and visual checks across native and both browser
  renderers remain open. A legal mission win alone does not accept its UI.
- Background near-field geometry preparation and a readiness check address
  stalls and incomplete captures when changing views or discovering ground.
  First-person transition completeness and live browser checks remain open.
  Earlier client video showed a discovery blackout. A connected native repair
  retains terrain through discovery and wins the same mission. Independent
  source review accepts the subsequent repair for hidden rebuilt decoration;
  captures from the earlier build do not validate that repair. Installed height
  publication, thermal replacement and complete browser coverage remain open.

## Generated-world defects under repair

The October 5 actual-input and fixed-view diagnoses separate three inherited
defects. None is repaired merely by completing near-field geometry:

- Discovery removes the primary terrain and detail slots while the HUD keeps
  running. A paired retained-ground-cache control still blacks out, rejecting
  that cache as the cause. The required scene-lifetime repair must preserve
  same-session scenery, update newly observed layers and still clear a new
  session. Public geothermal discoveries can also change terrain inputs.
- Huge first-person sky slabs are scientist role equipment. Meter-authored
  additions inherit the imported armature's scale and rotation when parented
  without preserving their world transforms. Independent review approves
  the two-role asset repair and verifies original failures, five clips,
  preserved body surfaces and complete native before/after frames. The repair
  is merged; finished first-person equipment art remains open.
- The floating-looking fungus colony has the correct center height. Its wide,
  rigid contact skirt crosses steep terrain, leaving low vertices far above
  nearby ground. Root stretching and a compact-form trial both fail visual
  acceptance. A reusable habitat rule must select supported decorative
  placements using known terrain; actual harvestable resources remain
  separate. Camera-specific hiding cannot establish correct placement.

These findings are bounded to the retained generated trust-mission view and
paired discovery runs. Their corrected whole views and complete live
transitions still need acceptance on native and both browser renderers.

October 6 packaged crystal controls also expose first-person station-shell
clipping during the recorded return and sparse WebGPU contact speckling on
both old and new crystals, rocks and colonies. The speckle cause remains
unestablished. The [accepted dressing improvement](material_review.md#shared-dressing-cluster-continuation)
does not close those renderer/camera gaps or finish the equipment surfaces.

The [continuation course](../archive/2026-10-viewer-production/continuation_2026_10_05.md) defines the gates. Update
these entries when the corresponding change integrates and its scope changes.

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
Sample extraction, item-specific carried goods and recipe-specific processing
remain unfinished. A shared cartridge currently represents every cargo type;
the deposit gesture does not establish distinct held items or accepted quality.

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
| Travel and arrival | Moving scientist, distance-driven gait, camera movement and settled idle | Foot contact on arbitrary slopes, readable turns, first-person comfort and station-shell clipping during return |
| Harvest crystal | Gather pose, a crystal burst (pale shards, glints and snow dust), quantity-dependent resource look | Recognizable cutting/mining instrument, visible contact on the crystal and changed working surface |
| Harvest ore | Gather pose, an ore burst (amber sparks, rock chips and ochre dust), vent steam follows reserve | Resource-specific contact, excavation and loaded sample |
| Harvest fungus or custom resource | Gather pose and a spore puff with no sparks; custom resources take the ore burst; custom appearances can scale with quantity | Sampling action distinct from mining; contact at actual biological height; creator-defined cues |
| Process | Glove beat, station puff and brighter windows, cargo result in HUD; observed completion preserves result effects without restarting the long pose | Input insertion, recipe-specific transformation and visible output; custom processing stations |
| Deposit | Glove and cartridge handover at the station door, cargo arc and destination ring, supply counters; immediate delivery after processing retains its own pose | Item-specific cargo, arbitrary destination contact, distinguish accepted supply from spoiled supply |
| Build | Isometric work pose; a scaffold with the model rising by observed progress, a strike beat (sparks and dust) and a dust ring on completion; completed structure appearance | Material placement and a first-person build beat; the built-in relay is small at the isometric cameras |
| Repair | Isometric work pose and health progress in HUD; a damaged structure leans in a scorch with rubble, smoke and sparks scaled by health; a strike beat and an ice ring when the repair lands | Damage on the model's own surface, correct component contact and close-view repair beat |
| Maintain station | Command receipt and subsystem state | Identify the serviced subsystem; replace parts and show restored operation |
| Repel fauna | Tool pulse, impact sparks, repel pips and window; witnessed leviathan departure requires an explicit observed ID and visible zone | Reliable target framing in live seats, instrument identity, impact and retreat visible together |
| Send message | Radio receipt, captions and matched delivered phrases | Human microphone flow; message quality must not be inferred from a decorative signal |
| Send a placed ping | Six signal choices, explicit recipients, visible place, current cost and channel offer; rings and arcs follow actual simulator receipts in both cameras | Wider mission and narrow browser visual coverage; signals do not establish spoken human communication |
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
| Earthquake and structure damage | Observed quakes trigger a brief jolt and ochre flash; complete follow/helmet motion review accepts the scoped cue; damaged structures show their health (see Repair) | Damage art on the model itself; packaged browser quake checks |
| Flood | Observed disaster events retain kind, tick and visible zones for existing shake/flash; a lit water surface rises over a flooded zone or route and recedes when the flood ends, in replays and for zones a restricted view has in sight | Live seat review of the water; first-person view of it |
| Station failure or integrity loss | HUD warnings; failure/integrity jolt in supported recordings; windows go dark without power and dim without heat, and the stack stops steaming with the thermal system down (replays) | Clear affected equipment, failure versus low stock, live seat path and recovery feedback |
| Leviathan arrival, strike and retreat | Creature, timing/pips, beam, strike and exit effects in spectator history | Full-motion review accepts witnessed departure continuity; complete first-person visibility remains open and some strike cues are suppressed in focused fog views |
| Fauna feeding, travel and birth | Observed positions, separated groups, grazer clips | Feeding back into walk, turns, arbitrary speeds/slopes, birth appearance and prop/crew overlap |
| Fauna consumes or changes resources | Reserve/quantity changes | Show the animal's actual contact and consumed resource, distinguish from human harvest |
| Thaw or refreeze | Ground dressing, biome changes and mist | Transition readability and access becoming available in both cameras |
| Resource depletion, regrowth and quality | Resource stages, custom quantity scaling and vent activity | Distinct renewal and grade changes; harvested amount must match feedback |
| Pollution and cleanup | Observed pollution influences terrain dressing in seats and replays; dark slicks with a sulfur crust and low smog scale with the level; a soot plume marks a source and low wisps a zone it is spreading into; pollution that decays by itself only thins; a cleanup event (and only the event) sweeps one pale ring across the zone and lifts the stain off as glints; HUD readings | The slicks are small at the full map; a seat draws the cleanup beat only when its own observations carry the event; live seat review |
| Weather and seasons | Snow/steam/mist plus observed weather text; a storm cell (ground shade, blown-snow haze, driven streaks, spindrift at the rim) over a zone under weather, and streaks along a slowed route in replays | Seat views get the zone cell only; which modifier a storm carries is not shown; seasonal growth |
| Research completion | Progress/goals and resulting route/resource/world changes | Visible experiment, commitment, completion and consequence; no universal research work animation |
| Route opens, closes or becomes hazardous | Known route state and map presentation | A readable physical crossing, obstruction or hazard at eye level |
| Corruption or misleading reports | Restricted telemetry, actual radio text and status; an unrestricted replay marks the corruption stage with a quiet ring and motes and a quarantine with an amber cordon, and no seat or focused view draws either | Evidence-based visual discrepancies; never reveal hidden corruption with a special glow or pose |
| Custom goods, species, structures and event effects | Presentation pack or generic fallback, actual known state | A documented creator contract for animation/contact/effect cues beyond static appearances |
| Large teams | Scientists, work captions and crew cards are drawn; a 48-scientist fixture exercises the scene | Overlapping commander captions and crew cards extending below the viewport; performance improvement does not establish readable large-team play |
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
Built-in structures now lean, smoke and shed rubble by health, with effects
drawn around the model; their own surfaces do not change, and pack structures
still select whole damaged or inactive scenes.

Work first on close-view articulation, correct target/contact framing for harvest
and repel, visible samples and carried goods, and smooth recovery. Observed event
delivery and witnessed departure continuity now have scoped checks. Then add
construction/repair/maintenance beats
and the corresponding damaged/working/complete prop states. Accept each change
in a complete actual-play sequence with the HUD visible. Preserve earlier failed
captures and name the remaining gaps. A legal-action win alone is insufficient.
