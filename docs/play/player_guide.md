# Research human seat at Station Nansen

This page covers the research human seat that `scripts/play.py` opens. It is
not the desktop game. To play the game, start with
[First supply](https://jeffreykent.dev/docs/thaw/first-supply.html) in the
Thaw book. For the Python continuous-seat launcher, see
[Direct the expedition](continuous_play.md).

You are part of a fictional Colonial Science Authority (CSA) expedition on
Arrhenius b. Station Nansen is your shared home. As the ice gives way, your
crew explores, brings supplies back, and completes the episode's mission.

Fourier, Kepler, Margulis, and Wegener are the first four scientists. Larger
crews add Curie, Dewar, Pasteur, and Turing. These are fictional characters,
not portrayals of the historical scientists. Names identify people; surveyor,
engineer, and biologist suits are visual styles, not fixed job abilities.
Every scientist can perform the episode's available actions. A teammate keeps
the same name whether controlled by a human, a script, or a model.

## Your first supply mission

In [Nansen first supply](../../episodes/nansen_first_supply.toml), the four
scientists have one minute of simulated time to deliver one HeatCell, one
FuelRod, and one FilterCompound to the station. All three goals must be
complete before the deadline. The goal panel tracks the team's progress; a
standing station alone does not win this mission.

Gather geothermal ore for heat, cryo crystal for power, and xenoflora for
filtration. Process the raw cargo at the station, then deposit the finished
supplies. Keep an eye on your energy, cargo space, and the station's three
reserves.

From a built checkout, open a local human seat with scripted teammates:

```sh
scripts/play.py --config nansen_first_supply --seed 42 --arm paused
```

You control Fourier by default; `--seat 1`, `2`, or `3` selects another
scientist. As Fourier, gather geothermal ore, process it into HeatCells, and
deposit them at the station. The default scripted Kepler and Wegener service
power, while Margulis services filtration. Watch the goal panel for their
deliveries. In paused play, taking time to choose a command does not consume
mission time. Actions and explicit waits advance the simulation.

Gather (G), process (P), and deposit (D) cover all three mission goals. Use W
to let an action finish; keep supplying heat while your teammates deliver
power and filtration. The three delivery goals are shared, so you can also
gather, process, and deliver another supply yourself if its goal is unfinished.
This example uses existing rules and is not a research benchmark.

## Reading the screen

Choose from the commands the screen offers. Gather at a resource, process at
a station, deposit accepted cargo, and travel along open routes. Some tasks
take time. The next command panel explains what your scientist can do now.
Your seat shows what that scientist knows. Radio sightings and claims can
share resource information with the default scripted teammates. They follow
their station-maintenance policy and do not accept free-text job assignments.

The debrief reports the actual outcome, deliveries, and discoveries. A
completed mission means its configured objective was met. A deadline or an
early stop can leave goals unfinished. In the spectator viewer, follow each
named scientist to see how the crew worked together.

For controls and other episodes, see the [viewer guide](../../thaw-viewer/README.md)
and [episode list](../../episodes/README.md).

For the expedition's history, crew relationships, ecology, and future story
material, read the [full world bible](../lore/README.md). It includes deeper
mysteries and author-facing campaign ideas.

## Point something out to the team

On missions that offer pings, press Q or choose More > Ping. Use left and
right to choose look, go, help, danger, done, or no. Tab moves between Signal,
Place, and To. To shows all teammates or the named teammate who will receive
the request. The radio readout shows the cost and remaining budget.

In the map view, click visible ground to place a point. In first person,
choose a currently visible place with the arrow keys. Enter sends one ping;
Esc closes the draft. Choosing a point does not move your scientist. The
team log reports what happened to the send, including refused or undelivered
messages. Pings share the mission's normal radio range, delay and bandwidth.
