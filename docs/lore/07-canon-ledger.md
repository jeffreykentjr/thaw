# 7. Canon and current-game ledger

This ledger protects one concrete workflow: an episode writer or copy editor
can check whether a world statement describes shared fiction, an enabled
game behavior, or a proposal that still needs implementation. It detects
false promises such as exposure causing current benchmark corruption,
a portrait revealing an affected teammate, or a remote processor becoming
a second fully habitable outpost. It is a reading aid, not a CI manifest
or a claim to fingerprint the simulator.

The review date is October 1, 2026. This approved world bible lives in the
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
