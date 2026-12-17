# First supply

Take Fourier’s place. Kepler is looking for power supplies. Margulis needs samples for the biofilter. Wegener watches Nansen and can cover an overdue crew delivery. Your job is heat.

## Start your shift

In the [human-playable game](install.md#human-playable-game), choose **First supply**. Press **B** for shift setup. Leave **Crew** and **Learning** selected. If you need to change them, **C** switches who you control and **P** changes the pace. At this pace the shift lasts four minutes. **T** toggles the field guide. Press **Enter** or click **Start shift** when you’re ready. The clock starts once the field is ready. Continue to [Bring heat back to base](#bring-heat-back-to-base).

### Using the Python launcher instead

Finish the [viewer setup](install.md#add-the-player-view), then run these commands from the project root.

```sh
.venv/bin/python tools/worlds/verify.py --mission first_supply
.venv/bin/python tools/seat/continuous.py --mission first_supply --seat 0 --scripted-crew --pace 10
```

The first command checks that a scripted team can win, repeat and replay the mission. You can skip that step next time if the build and mission are unchanged. The second command gives you a slow clock. Take a moment on the ready screen. Once you press **Enter**, time keeps running, even while a menu is open.

## Bring heat back to base

Try the manual trip the first time. In the native game the field guide follows your cargo and location. If your hands are busy, let the current action finish before giving the next command.

1. Click **Basin Site 2**, or press **M**, type **114** and press **Enter**. Use **V** to look through the helmet and **V** again to return to the map.
2. At the site, press **G** to gather geothermal ore. Wait for the ore to appear in your cargo.
3. Click **Station Nansen** to return. The keyboard destination is **100**.
4. Press **P** at the station. Choose the heat cell recipe if the station offers a choice. If every processing slot is busy, wait for a teammate to finish.
5. Press **D** to deliver the heat cell. Check the three shipments. The time beside a finished delivery tells you when Nansen received it.

For a quick replay, press **O** and choose **1** for the full thermal trip. Fourier will walk, gather, return, process and deliver. Issuing another work command replaces this order.

| Station system | Gather | Deliver |
| --- | --- | --- |
| Heat | Geothermal ore | Heat cell |
| Power | Cryo crystal | Fuel rod |
| Biofilter | Xenoflora sample | Filter compound |

If the heat counter hasn’t moved, press **H** for the log. A queued command is still waiting to take effect. If the trip stopped, check the reason, your position and your cargo. **B** opens the actions you can take now.

## Set the pace and save your shift

In the human-playable game, hold **F** during play with the menus closed to advance time quickly. Release it to return to your chosen pace. Try it after all three deliveries. The station still uses supplies while time runs faster. In later missions, fast-forward stops when a scientist you control can repel a leviathan. After the threat passes, release **F** and press it again to speed up.

Press **Esc** to pause a running shift. Choose **Save shift and return to menu** to stop here. There’s one local save slot. Saving again replaces the previous shift. At the expedition menu, press **L** or choose **Resume save** to continue. Finishing a resumed shift clears that save. Changing missions leaves it intact. A shift saved by the original desktop build keeps its original crew behavior. If a newer build made the save or its mission is missing, the menu explains why it cannot open the file.

After a win, see what Fourier found under the station floor. Press **Enter** to advance the scene or **Esc** to skip it. You can revisit it later with **J** at mission selection.

On the result screen, press **B** to see the shipment times. If you missed a delivery, check which supply trip would fill it. Press **R** to retry or **N** to return to mission selection. After a win, **Changing habitat** will be ready to start.

## Direct the crew

To issue orders to all four scientists, press **C** to choose **Commander** before entering the station. With the Python launcher, restart with the following command.

```sh
.venv/bin/python tools/seat/continuous.py --mission first_supply --pace 10
```

Select a scientist with **Tab** or a portrait. Try giving Fourier the thermal trip, Kepler the power trip and Margulis the biofilter trip. They keep working when you switch. Those jobs are a plan you can change. The names and suits give no special abilities.

Press **Z** for an overview. As commander you see what your crew can currently observe. In a single seat you get one scientist’s view and the reports that reach you by radio.

The local companions use fixed rules and need no network or model. Each plans from its own observations, visible open routes and the public map. In the native game a scientist weighs travel times, waits for a processing slot and can retry a blocked run. A free teammate can scout a nearby harvest. You still handle heat. Take command yourself for [missions](missions.md) that need research, custom recipes or a decision about a teammate.
