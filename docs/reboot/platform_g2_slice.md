# G2 first map and hazard generator slice

Status: development-only implementation, 2026-09-27. This slice emits an
ordinary episode TOML from `episodes/level0_1x.toml`. It changes no simulator
rules or committed episode. Its generated episodes are not benchmark admitted.

`generators/g2_map_hazard_v1.toml` defines separate public `train` and
`heldout` profiles. Each has a route-length limit, an extra-route count, and
a scheduled-hazard tick interval. The held-out profile parameters are public.
The `public-smoke-*` held-out seeds in tests are public development fixtures,
excluded from any future held-out evaluation. Every generated report in this
slice says `heldout_evaluation_eligible = false`; private evaluation seed
governance remains future work. A lowercase named seed, profile, generator
schema, manifest hash and base-episode hash derive a
SHA-256 counter stream and a sim seed. This avoids Python's mutable global
random stream. The generator connects every zone with a spanning tree, adds
the profile's extra routes, and places one scheduled plague on a real resource
node that has another zone supplying the same type.

One free command generates an episode and a JSON report:

```sh
.venv/bin/python tools/map_hazard_generator.py \
  --profile train --seed local-example-1 \
  --output /tmp/thaw-g2-episode.toml --report /tmp/thaw-g2-report.json
```

The command checks that every zone is reachable from the outpost, route IDs
and endpoints are valid, the hazard targets a resource node inside the
episode, and all three resource types remain reachable after removing the
affected node. The report includes the named seed, sim seed, chosen edges and
hazard, SHA-256 hashes of the manifest, base episode and generator source,
the canonical effective config hash and emitted TOML hash. Repeating the same
command with the same build and sources reproduces the same files. The
`benchmark_admitted` field is always false and `certification_status` is
`development_only`.

The structural check alone does not prove travel, energy, processing, timing,
or economic solvability. A second free command now runs the existing
heuristic-v2 reference on a bounded train sample and public held-out smoke
sample at the generated episode's full 18,000-tick horizon:

```sh
.venv/bin/python tools/check_g2_gameplay.py \
  --sim-binary target/debug/thaw-sim \
  --out-dir /tmp/thaw-g2-gameplay
```

`report.json` records each named and simulator seed, terminal outcome,
survival ticks, effective config and emitted TOML hashes, generator source
hashes, the binary SHA-256, and source hash inventories for measurement code
and the free controller's local behavior, bridge, and reward modules. The command
keeps each episode and log. A non-win row becomes a `scripted_counterexample`
in the assessment. A win only shows that this controller survived that seed;
it is not an oracle solvability proof. The committed `public-smoke-*` names,
including those under the heldout profile, are development fixtures excluded
from any future held-out evaluation. `--train-seeds` and `--heldout-seeds`
accept separate comma-separated named seed lists to scale the free sample.

The first four-seed full-horizon sample is recorded in
`g2_gameplay_sample_2026_09_27.json`. Both train seeds and both public
held-out-profile smoke seeds reached 18,000 of 18,000 ticks with the scripted
controller, using debug simulator SHA-256
`645d0735c19ed39394bfb3517c0d2a3dd60cb82a2003a9ae08111e82d8358482`.
Each episode took about 38 to 40 seconds on this busy host. The focused test
suite uses a short live negative: a generated route graph remains structurally
reachable, but impossible buffer drain makes the controller lose, and the
assessment flags that failure. It does not rerun four full horizons in CI.

G2 remains partial: the original generator uses fixed existing zones and
resource nodes and one hazard type. A creator-facing follow-up adds two
seeded layouts and a route-storm option over the same seven zones; see the
[seeded map guide](seeded_world_layouts.md) and its runnable example. The
public smoke sample gives no statistical certification, calibrated difficulty
trend, private held-out evaluation, or guarantee for other seeds or
controllers. The UI handoff calls for verifying that generated route geometry
and scheduled hazards display correctly.

An opt-in spatial travel example starts both scientists at a seeded resource
zone away from the outpost while retaining G2's routes and hazard. It checks
that all zone centers are distinct and finite, the outpost matches its zone
center, each route is traversable and within the profile length limit, and a
path from the scientist spawn reaches the outpost and every resource site.
The normal G2 outputs and public smoke sample are unchanged. Generate it with:

```sh
.venv/bin/python tools/generate_spatial_episode.py \
  --profile train --seed sample-04 --output /tmp/thaw-remote-spawn.toml
```

The free navigation reference uses the public episode zone centers and routes
from registration. Its first scientist follows a route from the remote spawn
to the outpost, then selects a different resource zone from its own visible
resources and moves there. Arrival and traversed routes come from that
scientist's filtered observations. The second scientist remains idle. A
reusable three-seed train sample, including one multi-hop spawn route, runs
with:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python tools/check_g2_navigation.py \
  --out-dir /tmp/thaw-g2-navigation --noop-control-ticks 120
```

On `sample-04`, `local-nav-01`, and `local-nav-02`, the first scientist reached
the outpost at ticks 366, 306, and 181, then a distinct visible resource zone
at ticks 526, 466, and 341. The Noop control remained at its remote spawn
through tick 121. The output contains the generated episode TOMLs and one
small navigation summary. This demonstrates movement on these public
development seeds only. It does not show full-episode survival, collecting a
resource, or a certified map distribution.

The follow-up free supply reference runs on the same three generated train
seeds. Starting from the remote spawn, it uses registration's public routes
and outpost location to reach the outpost, selects a different resource zone
from the scientist's visible resources, and gathers a node offered by that
scientist's `can_gather`. It returns to the outpost, processes the carried raw
stack using `can_process`, and deposits the resulting good using
`can_deposit`. The runner requires successful seat action outcomes, nonempty
raw and processed stacks, an emptied deposited slot, and a rise in the
corresponding outpost buffer. A separate Noop run of each same episode and
simulator seed advances to the exact deposit tick; it must remain at spawn
with empty inventory and a lower corresponding buffer.

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python tools/check_g2_supply.py \
  --out-dir /tmp/thaw-g2-supply
```

The free sample deposited two HeatCells from five GeothermalOre on each seed.
Deposit ticks were 734, 674, and 549 in seed order above. The thermal buffer
rose by about 2.0 on each deposit; at the matched ticks the passive buffers
were about 2.0 lower than the supplied buffers. `supply.json` and the
generated episode TOMLs are local generated output. This is a bounded public
development sample of one trip per seed. It establishes neither full-horizon
survival nor general solvability or benchmark admission.

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/test_map_hazard_generator.py
```
