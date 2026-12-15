# Direct the expedition

Local play lets one person command the crew or control one scientist. The same
restricted observations drive the isometric map and first-person view. The
clock runs continuously after you start, including while disconnected. This
launcher uses no paid controller, accounts, rooms, or microphone.

## Start a mission

Live wildlife uses the positions in the controller's current observations.
It vanishes when no granted scientist can see it. Older seat recordings that
contain only an animal's zone retain their approximate zone placement.

From the repository root, with the development environment installed:

```sh
cargo build --workspace
(cd thaw-viewer && cargo build --release)
.venv/bin/python tools/worlds/verify.py
.venv/bin/python tools/seat/continuous.py --mission first_supply
```

Verification plays each curated config from its original state using legal
human commands, repeats the run, and replays its exact action ticks. It takes
several minutes. Rebuilds or edits can invalidate verification; the launcher
then tells you to verify again. This is a scripted solvability check. Novice
human playtesting is deferred to a later milestone.

For a browser seat, build the viewer as described in the
[viewer guide](../../thaw-viewer/README.md#build-for-the-web-webgl2), then launch:

```sh
.venv/bin/python tools/seat/continuous.py --mission first_supply --viewer web --web-dist thaw-viewer/dist
```

Use `--viewer-binary PATH` or `--bridge-binary PATH` for custom build locations.
`THAW_SIM_BINARY` selects the simulator. Add `--seat 0` to grant only Fourier;
other scientists receive no player commands. Choose the one-scientist emergency
for a mission designed around that role. `--pace 10` gives a slower fixed clock;
set the pace before starting. The default is 30 simulation ticks per second.

### Play one scientist with companions

```sh
.venv/bin/python tools/seat/continuous.py --mission first_supply --seat 0 --scripted-crew
```

You control Fourier and handle heat supplies. Kepler collects and delivers
power supplies, Margulis handles filtration, and Wegener maintains a visibly
damaged station subsystem when the ordinary maintenance order is available.
The other two supply lanes also stay assigned when you choose Kepler or
Margulis instead. Their jobs begin only after Start mission.

Companions use their own filtered observations, ordinary standing orders, and
the same continuous clock. They report departures, processing, completion,
and blocked jobs through the radio. Range, bandwidth, delay, and message loss
still apply. Margulis's delivered "Check the station receipts." uses the
existing voice bank when sound is enabled. Other reports have captions. The scientist card labels your seat You, and
the team channel labels the others Scripted companion. Not in view describes
location knowledge; it does not mean the radio is silent.
Receiving a report does not reveal the companion's private map or inventory.
Tab still selects only your granted scientist. A reconnect keeps the crew
working; it does not transfer their control to you.

This supply crew is a local scripted policy. It completes one trip per supply
lane, can explore adjacent public routes, and reacts to observed maintenance
needs. It does not research, open authored gates, choose custom recipes,
coordinate attacks, or investigate corruption. Start with First supply;
other creator missions may require manual commander play. After delivering
all goals, wait for the mission deadline and debrief.

## Controls

| Control | Action |
|---|---|
| Enter, or click Start mission | Start the ready mission |
| B, click Actions, or click the selected scientist | Open available actions |
| O, or click Orders | Assign or stop this scientist's standing order |
| Tab / Shift+Tab | Select the next / previous granted scientist |
| Click a crew portrait in Team channel | Control that granted scientist directly |
| 1 through 9 | Choose an action or page in the menu |
| M | Move; click a zone in isometric view, or type its ID and press Enter in first person |
| G / P / D | Gather / process / deposit, using current offers |
| V | Switch between isometric and first person |
| Z | Toggle the expedition overview and local follow camera |
| Mouse wheel | Zoom the isometric camera |
| Middle mouse drag | Look around in live first person |
| Home | Recenter first-person look |
| C / H | Compose a radio message / open the command and receipt log |
| Esc | Close a menu |
| F5 / F9 / F10 / F11 | Select radio volume / enable audio / lower / raise volume |

In the browser, click Enable sound to start audio. Mix adjusts the five sound
groups; its focused sliders keep their keyboard input, and Escape closes the
mixer and returns focus to the game. A browser reload requires enabling sound
again. Captions remain available while sound is off.

Every listed mission goal is required unless the card says Complete either.
The counters report actual team deliveries, including quantities above the
requirement.

Click Actions or press B for construction, repair, maintenance, quarantine,
field controls, and radio phrases. Click Orders or press O for supply trips,
repeating work, and stopping the selected scientist's current order. More actions opens another page. A control appears only
when the selected scientist has the corresponding offer. Click a destination
for travel; the simulator routes the scientist along connected paths. First
person uses the same destination commands and observation limits.

The survey map prioritizes the selected scientist's site and the station.
Other site names appear when there is room; their markers and routes remain
visible. Press Z for the expedition overview when choosing a distant site.
Dense overviews show separated site names; zoom in to reveal nearby labels.
The selected scientist's location also appears in the HUD. Local isometric
framing keeps a useful work area on small maps as well as large expeditions.
Use the mouse wheel to move closer when inspecting a resource or crew member.

An order can gather, return, process, and supply a station subsystem, or make
material and build a relay. Repeat orders gather until full or depleted,
process eligible raw inventory, deposit eligible goods, or maintain a subsystem.
They continue when you switch scientists. Cancel order interrupts that
scientist's order and current work. A new work command replaces its old order.
Sending a message preserves the order. Read the HUD for the current order phase
and the log for completion, cancellation, or a blocked order. The team channel
also shows granted scientists' current orders, so you can check their progress
while controlling someone else. Crew portrait buttons are disabled in a
single-scientist seat and while watching a recording.

A queued receipt means the host accepted a request for a future tick. It does
not mean gathering, construction, or travel finished. Offers are checked again
when the command lands; a target can become unavailable in the meantime.

For an automated check of actual keyboard input, live command delivery, cargo,
mission progress, and reconnects, use the [UI selfplay loop](selfplay.md).

### Read what the crew is doing

Each scientist at work carries a short caption over its helmet with its
current task in plain words: "GATHERING CRYO CRYSTAL", "TO EMBER FLATS",
"DEPOSITING", on a small dark chip so it reads over snow and ground. A task
that takes time adds a thin progress bar. In isometric view a seat's
teammates are named on the chip ("KEPLER  PROCESSING"); your own scientist and
a replay's crew show the task alone, since the scientist card and the Team
panel name them. A waiting teammate shows only its name, and a waiting
scientist in a replay shows nothing. In first person (V) every teammate in
view is named on its chip. Captions fade with distance in first person and
stack rather than overlap. With the analysis layer on, the detailed research
labels replace them in isometric view.

In first person a radio message draws as an arc from the sender's chest to each
recipient's. The arc grows from the sender over three quarters of a second, so
you can see who is talking to whom, then fades with the message after four
seconds. The newest arc carries what was said ("sighting at Ember Flats"). A
teammate the message was meant for but did not reach gets a broken amber arc.

Everything comes from what your seat knows. A teammate's caption is the team
report's action word, without a target, since your seat is not told where a
teammate is heading. Arcs show only the messages that reached you; a
teammate's message to someone else, and your own sends, draw no arc in a seat.
A replay or a live spectator view shows every send with its recipients. An arc
never draws to or from a teammate your view does not show, and with a
scientist in focus, messages that do not involve it fade, as the map's message
lines do. World-only captures (`--world-only`, the dataset frames) draw no
captions or arcs.

To see it, play or open a recording in first person:

```sh
cd thaw-viewer
cargo run --release -- --seat-capture ../target/local-play/SESSION/seat.jsonl --camera ego
```

Limits: a caption needs an action word the viewer knows (move, gather,
deposit, process, repel, build, repair); other actions show none. Seat
teammates appear only at zone centers, so their arcs start there. Older
replays without per-send records show no first-person arcs. The determinism
check renders one first-person moment with an arc and its caption up
(`ego_arc`, art_fog at tick 3250). The tests are in
`thaw-viewer/src/intent.rs`, and the seat boundary test now covers it.
Before and after stills of the full map and of first person are in
`docs/play/shots/legibility_*.jpg`. The
shared ping vocabulary that builds on these marks is specified in
[pings](pings.md).

## Supply chains

| Gather | Process | Deposit for |
|---|---|---|
| Geothermal ore | Heat cell | Thermal buffer |
| Cryo crystal | Fuel rod | Power buffer |
| Xenoflora sample | Filter compound | Biofilter buffer |

Gathered stacks occupy inventory slots. Processing transforms a stack at a
station. Depositing processed goods supplies the station. Ore can also become
construction material when that option is offered. The expedition mission adds
Obsidian to Ceramic and Silica to Glass; the relay uses Ceramic to build and
Glass to repair. Recipe choice,
quality, and available inventory determine yield. Read the actual offers.

## Choose a world

| Mission argument | World | What to do |
|---|---|---|
| `first_supply` | Five sites around Nansen | Deliver each of the three core supplies; assign different scientists to the three supply orders |
| `changing_habitat` | Twelve sites in a valley | Travel to the frozen ore and crystal site; observe thaw, gather and deliver heat and power, then let the weather clean up ore pollution |
| `living_colony` | Twelve sites around a living grove | Gather shared ore and flora reserves beside two feeding species; return one heat cell and two filter compounds |
| `reconnect_expedition` | Twenty-four sites along a ridge | Find Obsidian and Silica, process Ceramic and Glass, build the relay at the expedition site, and repair quake damage |
| `field_emergency` | Twelve sites, one scientist | Supply heat and repel the arriving leviathan before the survival deadline |
| `research_fieldwork` | Eighteen sites along a ridge | Fund thermal research with a heat delivery, release the field crossing at Gate camp, and return with power and biofilter supplies |
| `conflicting_reports` | Forty sites across a valley | Supply power and survive while comparing radio claims, receipts, and direct observations; quarantine has a cost |
| `conflicting_reports_null` | The same trust world without the hidden corruption intervention | Play the matched control with the same public tools and goals |

### Open the living basin

Start with Fourier and travel to Gate camp. Gather geothermal ore, return to
Nansen, process a heat cell, and deposit it. That delivery also funds thermal
research; the research goal records the committed choice. Return to Gate camp
and select **Release the field crossing** from Actions. Before the heat delivery,
that control explains the missing research and cannot be used.

The expedition allows 1:20 of mission time, twice the introduction's window.
Use that time to inspect the control, confirm the research result, and explore
the newly opened ridge. The clock reflects simulation time; a slower local
pace gives more wall time for decisions.

The control opens the only crossing into the outer ridge and warms the Crystal
crossing and Living basin. Gather crystal for a fuel rod and living samples for
filter compound, then process and deposit both at Nansen. All three deliveries
and thermal research are required. A supply order does not operate a field
control for you. Other scientists can help with the supply chains after you
open the crossing, or one scientist can complete the entire mission.

The trust mission scores supply and survival. It does not certify successful
corruption detection. A confident radio claim is still a claim. The UI shows
message age and actual delivered text; changed payloads are not voiced as the
original phrase. Delayed and dropped messages keep their simulator behavior.

In Share the living colony, the small ore mites eat geothermal ore and the
larger trellis grazers eat xenoflora. Feeding can grow the trellis colony to
three animals. Scientists and animals draw from the same reserve: wildlife
does not create free supplies. The grove has no resource recovery, so gather
the two biofilter supplies before its finite stock is consumed. A Heat cell
delivery and two Filter compound deliveries complete the mission. The visible
mission briefing describes the two diets; current animal models
reuse the existing grazer at two sizes.

The crew can send 16 short voiced phrases through the radio menu. They reuse
Fourier, Kepler, and Margulis from the trailer cast. Wegener currently uses text
and the ordinary receipt cue. Audio plays after delivery to a granted recipient,
with captions available even when audio is muted. Choose a phrase only when you
want that scientist to make that statement.

Kepler and Margulis can also voice six reports automatically during a shift.
Listen for blocked supply runs, crystal collection, nearby foragers and
changes in valley pollution. The wind and field sounds ease back while a
voice plays. Muting the radio leaves the rest of the mix alone.

## End, reconnect, and review

Reloading the browser resumes this local controller with its grants, selected
scientist, remembered sites, orders, and delivered radio. It does not pause the
clock. Keep the launcher running. Ctrl-C closes it and its child processes.

The debrief reports the simulator outcome and goal progress. Each session writes
`actions.jsonl`, `seat.jsonl`, and logs under `target/local-play/`. The action
record pins config, seed, binary, external rules, and the exact landing schedule.
Check its final state with:

```sh
.venv/bin/python -c 'from openreward.live_record import replay; print(replay("target/local-play/SESSION/actions.jsonl"))'
```

Open `seat.jsonl` with the viewer's `--seat-capture` option to review exactly the
controller's views. These are granted observations, not a full spectator reveal.
Referenced registries and rule files must still exist for exact simulation replay.

Human test results and visual limitations are tracked in
[richer worlds](richer_worlds.md). Existing research and paused-seat launchers
remain documented in the [play roadmap](README.md).

For the outstanding novice, emergency, and creator checks, use the
[playtest handoff](playtest_handoff.md). The screenshot and reel workflow is
in the [creator guide](../../tools/worlds/README.md#capture-the-collection-as-a-gallery-and-reel).
