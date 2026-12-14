# Choose a mission

The expeditions are separate scenarios. You can start with a problem that interests you. In the [native preview](install.md#native-game-preview), use the left and right arrows to browse seven chapters. You can replay completed chapters. Press **C** to switch between Fourier with companions and Commander in First supply, Changing habitat and Share the living colony.

As Fourier, you handle heat. Kepler covers power in the first two missions. Margulis covers filtration in First supply and Share the living colony. You play Field emergency alone and direct the whole crew in the remaining three missions.

With the [Python launcher](install.md#add-the-player-view), change the mission name in both commands to try another scenario.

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
