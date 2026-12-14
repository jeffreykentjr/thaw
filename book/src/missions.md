# Choose a mission

In the [native preview](install.md#native-game-preview), use the left and right arrows to browse eight story chapters. **X** opens six [challenge cases](#try-a-challenge). All are available on your first visit. After a win the expedition menu selects the next chapter if one remains. Completed shifts keep their marks. Each replay starts fresh.

Press **C** to switch between **Crew** and **Commander** in First supply, Changing habitat, Share the living colony and [The far shore](#the-far-shore). As Fourier, you handle heat. Kepler covers power in the first two chapters. Margulis covers filtration in First supply and Share the living colony. You play Field emergency alone. Open the living basin, Reconnect the expedition and Conflicting reports put you in command of the crew.

The [Python launcher](install.md#add-the-player-view) supports the first seven story chapters. Use the same mission name in both commands. The far shore and the challenges run in the native game only.

```sh
.venv/bin/python tools/worlds/verify.py --mission field_emergency
.venv/bin/python tools/seat/continuous.py --mission field_emergency --pace 10
```

## Field emergency

In `field_emergency`, one scientist can drive off a leviathan. Gather geothermal ore at **Basin Site 2**. Return to Station Nansen, process the ore into a heat cell and deposit it. Stay at the station. When the animal arrives, press **R** to repel it, or open **Actions** with **B** and choose Repel while it’s available. You need both the delivery and a timely response to win.

## A changing landscape

- **Share the living colony** (`living_colony`). Trellis grazers feed on xenoflora, and ore mites compete for ore. Send Fourier on a thermal supply trip to **Mineral ledge**. Collect samples at **Trellis grove** before the grazers eat them. Deliver one heat cell and two filter compounds.
- **Changing habitat** (`changing_habitat`). Visit **Valley Site 1** to thaw the ore. Wait until you can gather it, then order a thermal supply trip. The same site has cryo crystal for power. Check both deliveries and watch the weather clear the pollution.
- **Open the living basin** (`research_fieldwork`). Bring ore from **Gate camp** and deliver heat to fund research. Return to camp and use the control to open the crossing. Crystal crossing supplies the crystal for a fuel rod. Living basin has the sample for a filter compound. Deliver both.

## A divided crew

- **Reconnect the expedition** (`reconnect_expedition`). Process obsidian into ceramic and silica into glass at Nansen. Take both to the relay site. Build the relay with ceramic, then wait there and use the glass to repair it after the quake.
- **Conflicting reports** (`conflicting_reports`). Bring cryo crystal from **Valley Site 1**. Deliver a fuel rod and keep Nansen running. Check radio reports against sightings and station receipts. A mistaken quarantine can cost you a healthy scientist’s work. Use the Python launcher to play `conflicting_reports_null` for a comparison without an affected teammate.

The mission goal panel tells you what counts. A station that’s still standing at the deadline can miss a delivery target.

## The far shore

From First supply, press **Left** once. Choose **Learning** for nine minutes or **Standard** for three. All seven sites share one clock. A delivery at Station Nansen can power equipment on the other side of the map.

The camera follows your scientist. Arrows point to open trails nearby and the way home. Use **Z** to fit the whole map and again to return. To travel by number, press **M**, type the number and press **Enter**.

1. **Rime Shelf (107)** lies west of **Station Nansen (100)**. Use **O** then **1** to collect ore and deliver a heat cell. The shipment powers a pump.
2. Go to **Vent Ridge (114)**. Press **B** and choose **Open Glass Basin**. The crossing opens and the crystal thaws.
3. Take the trail through **Glass Basin (121)** to **Outer Ridge (128)**. In Crew, Kepler brings the fuel rod home. In Commander, assign that trip with **O** then **2**. Once the fuel arrives, use **B** at Outer Ridge to open Moss Hollow.
4. Meet Margulis at **Moss Hollow (135)**. Leave the colony there for the grazers. Head to **Meltwater Basin (142)** for living samples. Margulis will follow. In Commander, stage two scientists at the hollow and send both to the shore.
5. When the leviathan appears at the shore, press **R**. Stay there while Margulis responds. In Commander, use **Tab** to select the other scientist on the shore and send the second signal yourself. You have 36 seconds between signals at Learning pace or 12 at Standard. Energy drains while the animal is overhead.
6. After the leviathan leaves, use **O** then **3** for a filtration trip. Bring three filter compounds home to complete the expedition.

## Try a challenge

In the native game press **X** on the briefing screen to switch between story missions and challenges. Use the arrows to choose a challenge and **S** to switch between its two cases. Each seed selects a fixed layout and event schedule. Replaying a seed lets you try a different plan under the same starting conditions. Each case records its own completion.

| Challenge | Seeds | Who you control |
| --- | --- | --- |
| The broken causeway | 714 and 733 | Fourier with companions or Commander |
| Three signals | 229 and 251 | Commander |
| The other channel | 654 and 693 | Commander |

### The broken causeway

Bring heat and power to Nansen. The direct routes to Split vent and Glass Basin flood early. Check the high route over Ice bridge and the spur. In Crew, use **O** then **1** to handle heat while Kepler brings power. In Commander, send another scientist for power with **Tab**, **O**, **2**. Expect one shipment to wait for the station’s single processing slot.

### Three signals

Deliver heat and power while keeping three scientists near Nansen. When the leviathan arrives, press **R**, switch with **Tab** and repeat with two more scientists. All three calls must land within the same response window. The later arrival gives you 24 seconds at learning pace. The earlier arrival gives you 18. Standard pace runs three times faster.

In The broken causeway, Three signals and The far shore, you can pass a raw sample to a nearby teammate with **U** or use the station cache with **S** to store and **K** to take. Check **More** for route sharing and team notes.

### The other channel

Use **O** then **2** to bring a fuel rod home. Press **J** to check the station receipt and compare the radio alert’s time and location with what the crew can see. An empty site outside your sight tells you nothing. If the site is visible and the report conflicts with the map, check the sender. At Nansen, press **B** and choose whose work to suspend. Filing takes time. A mistaken quarantine costs a worker, and ignoring a real problem can drain every reserve. Keep the station alive through the deadline.
