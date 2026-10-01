# A research choice in a changing ecosystem

This small scenario combines research, extraction, and a changing ecosystem in
one episode:

- Research commits when a team deposits a HeatCell or FilterCompound. The
  choice permanently reduces either thermal drain or biofilter drain.
- Gathering geothermal ore raises pollution in that zone. Pollution spreads
  through connected map zones, adds load to the outpost biofilter, and slows
  xenoflora regrowth wherever it reaches.
- Gathering xenoflora from that zone cleans the pollution. Xenoflora regrowth
  also alternates between slow and fast seasons every ten ticks.
- Choosing thermal research triggers a new geothermal deposit on the next
  director tick. Choosing biofilter research instead triggers a xenoflora
  deposit. Each branch changes the world as well as the station's resource
  drain.

The team's goal is to commit either research branch by the 80-tick horizon.
The HeatCell route supports thermal systems but creates pollution. The
FilterCompound route strengthens filtration, and harvesting xenoflora can
restore the local growth rate after ore extraction. Both choices are valid;
the episode makes their environmental tradeoffs observable rather than
prescribing one winner.

Pollution spillover is controlled by
`params.extraction_pollution_spread_per_tick` in the episode. It transfers the
configured fraction of each polluted zone's level evenly to its route neighbors
before regrowth; closing a travel route does not block environmental spread.
The example uses `0.12`, so ore extraction can slow plants beyond its own work
site. The value is absent by default, preserving local-only behavior in other
episodes.

Run the episode with the simulator from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/ecology_research_choice_dev.toml
```

For a free live check of both research routes, their changing pollution and
regrowth readouts, and the scenario objective, build the simulator and run:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
    tools/test_ecology_research_choice.py
```

This is an illustrative development episode. Its fixed map, thresholds, and
short horizon are not a certification or a claim that the same choices are
balanced across arbitrary worlds.
