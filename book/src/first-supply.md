# First supply

Take Fourier’s place. Kepler is looking for power supplies. Margulis needs samples for the biofilter. Wegener handles visible maintenance needs. Your job is heat.

## Start your shift

In the [native preview](install.md#native-game-preview), choose **First supply**. Choose Fourier with three companions and Learning pace. Press **C** to change the crew or **P** to change the pace. Choose **Start shift**, then press **Enter** when you’re ready to start the clock. Continue to [Bring home heat](#bring-home-heat).

### Using the Python launcher instead

Finish the [viewer setup](install.md#add-the-player-view), then run these commands from the project root.

```sh
.venv/bin/python tools/worlds/verify.py --mission first_supply
.venv/bin/python tools/seat/continuous.py --mission first_supply --seat 0 --scripted-crew --pace 10
```

The first command checks that a scripted team can win, repeat and replay the mission. You can skip that step next time if the build and mission are unchanged. The second command gives you a slow clock. Take a moment on the ready screen. Once you press **Enter**, time keeps running, even while a menu is open.

## Bring home heat

1. Press **O** for Orders. Choose the thermal supply trip. You can click an entry or press its number.
2. Watch Fourier go out for geothermal ore. Press **V** to see the trip from inside her suit. Press **V** again to return to the map.
3. Let the order finish. Fourier brings the ore back, processes it into heat cells and deposits them. A new work command would replace her order.
4. Check the three delivery counters. You need at least one of each finished item. Wait for the debrief when the clock runs out.

| Station system | Gather | Deliver |
| --- | --- | --- |
| Heat | Geothermal ore | Heat cell |
| Power | Cryo crystal | Fuel rod |
| Biofilter | Xenoflora sample | Filter compound |

If the heat counter hasn’t moved, press **H** for the log. A queued command is still waiting to take effect. If the trip stopped, check the reason, your position and your cargo. For manual work, click a destination on the map, use **G** at the ore site, return to the station, then use **P** and **D** as processing and deposit become available. **B** opens the actions you can take now.

## Set the pace and save your shift

In the native preview, hold **F** during play with the menus closed to advance time quickly. Release it to return to your chosen pace. Try it after all three deliveries. The station still uses supplies while time runs faster.

Press **Esc** to pause a running shift. Choose **Save shift and return to menu** to stop here. There’s one local save slot. Saving again replaces the previous shift. At the expedition menu, press **L** or choose **Resume saved shift** to continue. Finishing a resumed shift clears its save.

At the debrief, press **R** to retry. Press **N** to return to the expedition menu. After a win the next mission is selected if one remains.

## Direct the crew

To issue orders to all four scientists, press **C** to choose **Commander** before entering the station. With the Python launcher, restart with the following command.

```sh
.venv/bin/python tools/seat/continuous.py --mission first_supply --pace 10
```

Select a scientist with **Tab** or a portrait. Try giving Fourier the thermal trip, Kepler the power trip and Margulis the biofilter trip. They keep working when you switch. Those jobs are a plan you can change. The names and suits give no special abilities.

Press **Z** for an overview. As commander you see what your crew can currently observe. In a single seat you get one scientist’s view and the reports that reach you by radio.

The scripted crew works from its own observations and the public map. In First supply each supply order covers a single trip. Take command yourself for [missions](missions.md) that need research, custom recipes or a decision about a teammate.
