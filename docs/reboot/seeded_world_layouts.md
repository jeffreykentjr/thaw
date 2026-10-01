# Seeded map shapes and hazards

Creators can generate two different shapes for the current seven-zone world and
choose between a resource plague and a route storm. The generator starts from
the ordinary G2 episode, keeps its resources and goals, then builds routes for
the selected shape from the named seed.

The checked-in [`seeded_crater_storm_dev.toml`](../../episodes/seeded_crater_storm_dev.toml)
is a runnable crater example. Recreate it with:

```sh
.venv/bin/python tools/seeded_world_generator.py \
  --profile train --seed creator-demo-01 \
  --layout crater --hazard route_storm \
  --output /tmp/seeded-crater-storm.toml
cargo run --bin thaw-sim -- --config /tmp/seeded-crater-storm.toml
```

Choose `--layout crater` for resource zones arranged around the outpost, or
`--layout ridge` for a longer chain of connected sites. Choose `--hazard plague`
to keep the scheduled resource loss from the G2 generator, or
`--hazard route_storm` to slow the routes on the scientist's generated path to
the outpost. In the train profile, the route storm is active from tick 1 up to,
but not including, tick 6,000. The route remains open, so the team can still complete a
supply trip through it.

The generator uses a named seed to reproduce zone positions, route choices,
resource spawn, and hazard placement. It checks that all zones and resource
sites remain reachable and that generated routes fit the selected profile.
The simulator test runs all four layout/hazard combinations from their
generated remote starts. In each one, the scientist follows offered actions to
gather ore, process it, and deposit a HeatCell. For route storms, the test also
checks that the generated start path is marked slow in the scientist's visible
route observations while it is crossed.

This is a development example, not a certified map family. It still uses the
existing seven zones and resource distribution; creators can choose two map
shapes and two hazard types, but cannot yet add zones, define arbitrary
terrain, or write new hazard behavior through this generator. The held-out
profile is public and is not eligible for private evaluation.

The focused structural and legal-action checks run with:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/test_map_hazard_generator.py \
  -k 'creator_layouts_and_hazards or generated_layout_hazard_starts'
```
