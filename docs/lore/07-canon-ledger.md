# 7. Canon and current-game ledger

This ledger protects one concrete workflow: an episode writer or copy editor
can check whether a world statement describes shared fiction, an enabled
game behavior, or a proposal that still needs implementation. It detects
false promises such as exposure causing current benchmark corruption,
a portrait revealing an affected teammate, or a remote processor becoming
a second fully habitable outpost. It is a reading aid, not a CI manifest
or a claim to fingerprint the simulator.

The review date is October 1, 2026. The announce trailer adoptions below
were added on October 2, 2026. This approved world bible lives in the
Thaw repository. Its publication changes no mechanics or frozen paper.
Source links below point into this checkout; they are pointers for creators,
not files a player must read.

## Authority and disagreements

The selected episode, content registry, and enabled rules determine a
playable attempt. Use the current [rulebook](../rulebook.md)
and [episode index](../../episodes/README.md) to understand those
settings. [thaw-rules.json](../../thaw-rules.json) is a compact
machine-facing summary and useful recipe reference, but does not enumerate
every opt-in development capability. Where prose summaries disagree about
an enabled rule, inspect the current implementation and the selected config.
Do not preserve an older summary merely to keep the lore tidy.

For example, the compact rules call a zero-health power collapse permanent.
The current rulebook documents opt-in outpost maintenance that can restore
power health. These statements can coexist if the summary describes
ordinary episodes without maintenance. Player instructions must disclose
the available recovery in an episode that enables it. The bible uses
the conditional form rather than promising permanent loss everywhere.

## Shared premise and invented continuity

| Claim | Status | Boundary |
| --- | --- | --- |
| Arrhenius b is an icebound red dwarf world; Station Nansen is the human foothold; CSA sponsors the mission. | Fixed inherited fiction. | Does not establish a real exoplanet, a surface colony, precise orbit, or atmospheric numbers. |
| Geothermal thaw changes ground through frozen, thawing, thawed, flooded, overgrown. | Kernel and current world model. | Fictional views of mixed surfaces describe these states; a mission controls the advancing rates and local timing. |
| GeothermalOre becomes HeatCell; CryoCrystal becomes FuelRod; XenofloraSample becomes FilterCompound. | Kernel and built-in recipes. | Chemical cartridges and cold-preserved energetic constituents are narrow technological inventions, not real scientific findings. |
| Xenoflora protection requires entering the changing habitat. | Fixed dramatic relationship supported by the filter resource chain. | A full biofilter is not immunity from scheduled corruption. |
| An integrative fungal biosphere can disturb human reliability. | Fixed fiction; fungal analogy elaborated here. | No Earth fungal ancestry, central planetary mind, host-copying organism, or erased subjective experience is established. |
| Fourier, Kepler, Margulis, Wegener; extended Curie, Dewar, Pasteur, Turing. | Fixed mission surnames; current viewer naming surface. | Fictional future people honoring historical figures. No obligatory role or character bonus. |
| Expedition days, CSA offices, Registry, Cooperative, civil biographies, physical module layout. | Authored continuity in this bible. | Provides consistent motives and scenes; creates no hidden victory requirements. |
| Seven-site reference basin and its named routes. | Authored stage using a familiar graph shape. | Active maps and viewer fixtures can assign names differently. Never substitute this diagram for an episode's actual graph. |
| No faster-than-light assistance; transit not waiting over Nansen. | Authored default continuity. | A departure mission or local rescue premise must state its specific circumstances. No universal launch tick is fixed. |
| Chapters 2 through 6 scene excerpts. | Illustrative fiction proposals. | Not mandatory chronology events, executable survey controls, or guaranteed resource allocations. |

## What the current simulator supports

| Area | Grounded claim | Authoring consequence |
| --- | --- | --- |
| Resources | Nodes specify access through `requires_thaw_level` and optional upper degradation threshold. Quantity can regenerate below its configured maximum, including from zero. | Do not state universal original thaw thresholds or permanent death for every emptied node. Recovery depends on rate and optional effects. |
| Quality | Built-in output is rounded `quantity * quality * yield`, minimum 1. Quality acts once at processing. | A low-quality raw load gives fewer finished units, not a weaker deposit per finished unit. Alternate registry recipes must be checked separately. |
| Throughput | Four default inventory slots; repeated gathering, finite processor slots, and time for work. | A raw load, processed good, depot commitment, and station reserve are distinct quantities. Defaults can be varied. |
| Station | Thermal, power, biofilter consume buffers; mean thaw progress increases drain. Integrity reaching zero ends an attempt. | Match the mission's rates. Do not convert expedition days into ticks or promise one universal return margin. |
| Power failure | Processing remains available. Zero-health recovery requires enabled maintenance where offered. | A screenplay must not invent a locked processor as an unavoidable rule. |
| Structures | FieldStation gives remote processing. CommRelay supports local communication range. Construction and repair consume configured goods. | Neither offers automatic shelter, independent buffers, global visibility, or guaranteed message receipt. |
| Fauna | Grazers, stalkers, leviathans have specific threat behaviors; scheduled arrivals can ignore natural gates. No kill action. | Avoid, flee, wait, or coordinate a supported repel. Threshold, completion window, and group-retreat options belong to the mission. |
| Information | Fog, remembered nodes, local fauna visibility, radio range, optional delay/loss/garbling, shared-route reports. | Remembered stock and published routes are historical evidence. Name and age do not make them live truth. |
| Scheduled corruption | Hidden onset affects any scientist; mimic may Noop; sabotage spoils station deposits; assimilation overrides work and raises station drain. | Do not infer onset from exposure or offer inner phase labels. Disclose that the condition is active without leaking its schedule. |
| Exposure corruption | Engine machine exists, but `base_rate = 0` in current episode configurations. | Wider fictional exposure fear does not justify telling current players that outdoor exposure caused their scheduled onset. |
| Quarantine | Enabled with a corruption schedule; timed restrictions; stops affected sabotage/drain. Optional cure; no cure verdict announced. Movement and receiving messages remain possible. | Ordinary rest is separate. An innocent loses work too. Known sender restrictions are not evidence of chosen silence. |
| Logs | Recent station deposit history is public; detailed mode adds before/after buffer values; shorter mode omits them. | Write investigations using available fields. Do not promote a vague later buffer reading into an exact deposit witness. |
| Ecology options | Pollution, cleanup goals/effects, resource spread, foragers, seed carriers, reproduction, seasons, weather effects are opt-in. | State enabled effects. No default promise that a spared patch thanks the crew or that every harvest permanently damages it. |
| Research and interaction | Opt-in tech trees can unlock supported effects; one-use controls release an authored gate or add stock to an existing node. | Proposed surveys, sample retention goals, and branch outcomes still need actual content. A released gate does not override a flooded route. |
| Campaign persistence | Episode setup and snapshots support simulator runs, not an automatic narrative campaign across distinct episodes. | Authored continuity must carry each chosen consequence into the next setup. |

The principal implementation inspected was
[simulation.rs](../../thaw-sim/src/systems/simulation.rs), including
resource access, degradation, and regeneration. Current capability limits
are described in the [local rule slice](../reboot/platform_k6_slice.md).
The [viewer word mapping](../../thaw-viewer/src/ui/words.rs) establishes
the mission surnames and ordinary display vocabulary. These implementation references ground the fiction in existing mechanics;
they do not make the illustrative scenes playable episodes.

## Announce trailer adoptions

Each change below was adopted for the announce trailer, 2026-10-02. They
are expedition fiction unless the boundary says otherwise. None changes a
mechanic, and none should be quoted to a player as a rule.

| Change | Chapters | Reason | Consequences and boundary |
| --- | --- | --- | --- |
| Leviathans are buoyant: their layered bodies hold warmed gas and ride rising warm air, shedding water and sediment. The crew has recorded them holding over warm ground, once over the station bench itself. "Massive" becomes "huge." | 4 (leviathans); 3 (Meltwater Basin, which now has the body holding over the water rather than emerging into it and swimming) | Adopted for the announce trailer, 2026-10-02. It ties the hook (the warm station) to the climax (a leviathan over the lit dome) without claiming causation, and it explains why the body hovers on screen. | A crew observation, not a motive. Arrivals follow schedules and natural gates; no heat-seeking is modeled. Copy must never say the station draws or wakes them; chapter 2 already refuses to make Nansen the cause of the thaw. Occupied ground can be described as wet and fouled afterward. |
| Leviathan size and hover: over the station bench the body holds about one and a half dome heights up, clear of every roof and stack, with ground showing beneath it, and its side lobes held out flat span two to three times the dome's width. Its shadow on the ground marks it. | 4 (leviathans) | Adopted for the announce trailer, 2026-10-02. The viewer's creature presentation patch raised the hover and scaled the body (1.5 times the old pose scale, wings spread), and both trailer judges then read it as huge and airborne instead of lying on the roof at about one dome wide. | Presentation and fiction, not a rule. The simulation still places a leviathan at a zone point and draws no collision with structures; size and height imply nothing about reach, drain or repel requirements. The viewer's scale chart still lists the leviathan at 3.64 scientist heights long (`tools/viewer/families/pbr.json`) until the patch goes upstream; the trailer body is about 5.5. Give sizes relative to the dome and the crew, not in meters. |
| The Desk: the crew member keeping the station radio and reserve figures inside each shift, call sign "Desk," usually Dewar. | 2 (duty register); 5 (cast note and Dewar); 6 (lexicon) | Adopted for the announce trailer, 2026-10-02. A radio story needs one ear on every channel, and chapter 5 already lets named crew work off screen. | Authored convention, not a game seat, rank, or role lock. Any crew member can hold it. A story may add a Desk voice to a smaller field complement. |
| The count: one voice times a cooperative repel aloud, "On my count. Three. Two." | 4 (cooperative repelling); 6 (lexicon) | Adopted for the announce trailer, 2026-10-02. It shows coordination without combat and captions well. | Procedure, not a military order. The number of scientists, completion window, and duration stay per mission. A counted start still fails if one person is interrupted. |
| A suit radio narrows its band as suit energy falls, as well as with range and fear. The Desk set keeps its full band. | 6 ("Voice under pressure") | Adopted for the announce trailer, 2026-10-02. It makes the trailer's narrowing radio band part of the world and matches it to the on-screen energy bars. | Fiction only. The simulator does not model radio audio; a narrowed voice reveals nothing the energy display does not. Optional message delay, loss, and garbling remain separate configured behaviors. |
| Station markings are stenciled, and every repair kit carries stencils and paint. | 2 (how Nansen is put together) | Adopted for the announce trailer, 2026-10-02. It makes the stencil title face part of the station. | Fiction. Implies nothing about structure health or repair rules. |
| A wetter basin costs Nansen more heat: meltwater at the footings, icing on the fairings, and wet suits in the airlock. | 2 (three systems) | Adopted for the announce trailer, 2026-10-02. It gives "Reserve's low" a cause that is not a crew mistake. | Grounded: the engine raises subsystem drains with mean thaw progress. The named causes are illustrative and are not simulated separately; the engine also raises power and biofilter drains. |
| "The dome" is crew shorthand for the glazed common module at the center of the hull. | 2 (how Nansen is put together); 6 (lexicon) | Adopted for the announce trailer, 2026-10-02. The voice lines use it and the viewer renders a glazed central module. | Fiction matching the art. The dome is the existing common module, not a new structure or a shelter outside the hull. |
| Stalkers carry the growth they lie in on their backs, so a resting stalker matches its patch. | Not yet written into chapter 4 | Adopted conditionally for the announce trailer, 2026-10-02. It would make the stalker's camouflage read as fair. | Pending until the stalker asset tint ships; the trailer does not depend on it. On ship, extend chapter 4's stalker paragraph: the low profile carries a skin of the local growth, so a still stalker in Moss Hollow wears Moss Hollow's color. Until then chapter 4's existing "difficult to distinguish from rooted growth at a distance" stands alone. |

Rejected for the same trailer and not canon: "chord" as a crew word,
"drift" as a crew word, marketing job titles for the crew, Nansen as "the
warmest ground in the basin," "the warmth is what wakes them," "best ore
at the active edge," Fourier at the station console, Earth weekdays in the
chronology, and adding Ember Flats and Cinder Gap to chapter 3. A writer
who reaches for one of these should read the reason in section 9 of
the announce trailer brief, which lives with the lore supplement.

## Science, craft, and uncertainty

Internally heated icy worlds and water-rock chemistry are plausible setting
scaffolding. NASA describes suitable chemistry and energy beneath ice as
ingredients for habitability, while distinguishing those ingredients from
proof of life. The Nansen biosphere's existence, speed, and human effects
are invented. [NASA, Europa ingredients for life](https://science.nasa.gov/mission/europa-clipper/why-europa-ingredients-for-life/).

Modeling of icy exoplanets supports the possibility of internally maintained
liquid reservoirs and plumes. It does not establish Arrhenius b's composition
or the energy budget of its rapid local front. Drainage, fracture, and
undermined ice give the fiction physical causes for quick route loss without
claiming that biology instantly melts a planetary ice sheet.
[NASA, icy exoplanets and geysers](https://www.nasa.gov/science-research/planetary-science/astrobiology/nasa-some-icy-exoplanets-may-have-habitable-oceans-and-geysers/).

Returning to a once attractive place with a changed interpretation is an
editorial choice informed by published horror-design discussion, not proof
that every player wants the same progression. Clear controls and a bounded
objective coexist with uncertain motive. The underlying craft sources include
[Frictional Games' horror-design lessons](https://frictionalgames.com/2019-10-9-years-9-lessons-on-horror/)
and [SOMA's design pillars](https://frictionalgames.com/2013-12-the-five-foundational-design-pillars-of-soma/).

The name *Thaw* collides with other entertainment titles, and cold research
stations with quarantine and mistrust are familiar genre material. This
bible's distinction is dependence on an ecology that supplies protection
as well as danger, coupled to changing ground and accountable work. It
does not claim trademark clearance or absolute originality. The organism
is not called "the Thaw," and the default story has no copied crewmate,
blood-test vote, lost precursor crew, or ancient parasite whose only
purpose is a return-to-Earth outbreak.

## Review use

Before publishing an episode brief, identify its objective, cast, map,
enabled threats, communication assumptions, and supported actions. Check
any sentence that promises a resource window, defensive response, diagnosis,
or recovery against the active configuration. Keep its history and motives
consistent with the bible while allowing its local mechanics to decide
what happens. Add a continuity exception only when it changes a concrete
scene or player expectation; do not accumulate lore bookkeeping without
a consumer.
