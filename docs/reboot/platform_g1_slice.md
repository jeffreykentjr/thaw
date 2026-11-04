# G1 first seeded research graph slice

Status: first G1 implementation slice, 2026-09-27. The generator writes a
version 1 E2 `tech_tree` into a copy of `episodes/tech_choice_dev.toml`.
Every generated episode and report is explicitly unadmitted. Existing episode
files and simulator semantics are unchanged.

The named profiles are `generator_configs/tech_train_v1.json`,
`generator_configs/tech_heldout_v1.json`, and
`generator_configs/tech_branches_v1.json`. The train profile has two research
levels with two nodes per level; the held-out profile has three levels with
three nodes per level and two prerequisites per node where possible. The
branch profile has two levels with two nodes per level. Its first level is an
exclusive choice, and each later node needs exactly one first-level branch.
The evaluator labels this profile as training development, not held-out
smoke, and defaults to the public training seeds.
Generated choice nodes now share a prerequisite and use distinct deposit
triggers, including FilterCompound for a three-way choice. This lets a team
select each branch instead of the first matching node consuming a shared
trigger. The change alters generated choice graphs; earlier samples retain
their original generator source and results.
The `branching` parameter is nodes per level, not a promised outdegree. The
profiles declare their seed-independent parameters. No held-out generated
sample is committed, and the generator refuses to write held-out samples
inside the repository.
The tests expose held-out seeds 0, 1, 7, 42 and 9223372036854775807. The
versioned held-out configuration lists all five as public smoke fixtures;
their deterministic samples are excluded from any future held-out evaluation
set. Reports mark these seeds with `seed_exclusion_reason: public_smoke_fixture`.
Every report sets `heldout_evaluation_eligible` to false until held-out
governance is defined.

The model runner accepts the generated episode's absolute TOML path. Its trace
records the actual loaded episode hash, and command replay rejects a changed or
missing file. Enable `--world-details` to expose the public research graph and
observed research progress to the controller.

From the repository root, this one free command generates and verifies a
train sample:

```
.venv/bin/python tools/generate_tech_graph.py generate \
    --config generator_configs/tech_train_v1.json \
    --seed 7 --out-dir /tmp/thaw-g1-train-s7
```

It writes `episode.toml`, `witness.json` and `report.json`. The report records
the profile name, split, seed, generator source hash, configuration and
episode source hashes, graph hash and output hashes.
The graph has one start node and a bounded layered DAG of deposit-triggered
research nodes. SHA-256 choices of parent IDs, deposit items and drain effects
make output independent of Python's random-number implementation. The E2
simulator accepts the generated episode and returns the tree through
registration `episode.tech_tree`. The train and held-out profiles require every
deposit-triggered node by the existing 3,000-tick horizon. The branch profile
uses `choice_group` on the first level and makes any final-level node a winning
goal; its prerequisites keep the chosen path separate from the rejected one.
Registration shows the goal; each filtered seat view reports the current
`research_unlocked` set, and the terminal score reports whether the goal was
met.

The witness lists successful station deposits and the nodes each would
commit. For an all-nodes task it checks every node; for a choice task it checks
that at least one named goal is reached. The independent `verify` command
recomputes E2's ordered commitment rule, including prerequisites from before
each deposit and the one-time choice:

```
.venv/bin/python tools/generate_tech_graph.py verify \
    --episode /tmp/thaw-g1-train-s7/episode.toml \
    --witness /tmp/thaw-g1-train-s7/witness.json
```

This graph witness assumes successful station deposits of its named processed
items are available. It proves graph reachability, not that the current map can
provide those items. Four public train samples separately have real-simulator
paths; their scope is described below.

To generate and check a nested research choice, run:

```sh
.venv/bin/python tools/generate_tech_graph.py generate \
    --config generator_configs/tech_branches_v1.json \
    --seed 7 --out-dir /tmp/thaw-g1-branches-s7
.venv/bin/python tools/generate_tech_graph.py verify \
    --episode /tmp/thaw-g1-branches-s7/episode.toml \
    --witness /tmp/thaw-g1-branches-s7/witness.json
```

With a built simulator, the free test plays this generated branch using only
filtered observations and offered Gather, Process, and Deposit actions. It
checks the branch choice, its dependent final node, the terminal win, snapshot
continuation, and a passive control:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
    tools/verify_generated_research.py --sim-binary target/debug/thaw-sim \
    --profile branches --seed 7
```

The physical witness uses the unchanged `tech_choice_dev.toml` source world.
It proves seed 7 for this small public train profile, not arbitrary seeds,
worlds, or calibrated difficulty.

The focused test path is also available when only one replay is needed:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
    tools/test_generate_tech_graph.py -k legal_action_path
```

Four public train samples also have real-simulator paths. With the sim built,
run the focused test from the repository root:

```
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
tools/test_generate_tech_graph.py -k legal_action_path
```

## Check whether a generated mission is playable

The graph witness above checks prerequisites and deposit order only. To check
one generated mission against the actual resources, recipes, action offers,
inventory capacity, and 3,000-tick deadline, run the deterministic filtered-seat
reference twice in the live simulator and compare both plans. The same command
also runs a no-action control. It prints `physically_verified` only when both
reference runs produce the same legal-action plan and the simulator reports a
research win, while the control remains partial:

```sh
cargo build --bin thaw-sim
.venv/bin/python tools/verify_generated_research.py \\
    --sim-binary target/debug/thaw-sim --profile train --seed 123
```

The output includes the ordered research deposits, action plan with arguments,
terminal result, repeatability check, and no-action result. If the reference
cannot make progress or the simulator does not award a win, the command prints
`not_verified`, explains the failure, and exits unsuccessfully. For
`public-heldout-dev`, the command accepts only the five listed public smoke
seeds. Generated graphs, even ones that pass this check, remain development
examples: this verifies one seed on the fixed `tech_choice_dev` world. It does
not certify arbitrary worlds, every possible seed, calibrated difficulty, or
benchmark admission.

Train seeds 0, 7, 42 and 9223372036854775807 use different generated deposit
schedules: HeatCell then two FuelRods; HeatCell, FuelRod, HeatCell, FuelRod;
FuelRod then HeatCell; and two HeatCells, respectively. The last seed needs no
crystal trip. One scientist gathers and processes only the goods
needed by that seed. The route uses filtered seat views and the public
generated episode config for the outpost position; process stations and
deposit targets come from current action offers. Every required research node
commits before the 3,000-tick horizon for all four seeds, including cases
where one deposit commits two nodes. Snapshot restore preserves completed
progress, all four episodes win at tick 3,000, and short no-action controls
are partial. These fixed development samples do not prove arbitrary seeds or
profiles are physically solvable. General physical
solvability, calibrated verifier pass rates, held-out governance, difficulty
trends, optional rule shifts and contamination resistance remain open. The
samples carry no benchmark admission or empirical difficulty claim.

Local real-simulator checks also play the nested choice graph from the
branching profile at seed 7, including its exclusive first-level choice and
dependent final-level goal. Another local check plays all five public smoke
seeds of the deeper held-out profile, with a matched no-action run for each.
These full-horizon checks are excluded from CI. Both use the same source world
and only prove the listed profiles and seeds; they do not establish that any
arbitrary seed or profile can be completed.

A reusable public train controller now derives the next deposits from the
registered graph's prerequisite and trigger fields. It gathers and processes
the required goods using one scientist's filtered resource, inventory and
action-offer view; the teammate remains idle. To replay a small development
sample and its matched passive controls with a built simulator:

```
.venv/bin/python tools/generated_research_policy.py \
    --sim-binary target/debug/thaw-sim --seeds 0,1,2,3,7,42,99
```

On these seven public train seeds, all seven controller episodes completed the
research goal by tick 981 and reached the simulator's full win at tick 3,000;
all seven passive controls ended
partial with zero of four required nodes committed. This measures only the
small train profile and these public development seeds. It does not establish
held-out performance or physical solvability for every seed or profile.

## Public train development evaluation

The paired evaluation expands the same physical task to 13 public train seeds.
It generates a fresh episode for each seed, runs the graph-aware filtered-seat
reference and a matched passive team, then checks the authoritative terminal
research criterion and the final filtered-seat unlocks. It fails if any
reference misses the goal or its 2,000-tick development budget, if a passive
team advances research, or if a pair's generated episodes differ. Run it from
the repository root with a binary built from this checkout:

```
.venv/bin/python tools/evaluate_generated_research.py \
    --sim-binary target/debug/thaw-sim \
    --out /tmp/thaw-g1-development-report.json
```

The JSON report retains per-seed graph and episode hashes, ordered deposit
plans, action schedules, simulator outcomes, goal observation windows, steps,
simulator energy, and generation-plus-episode wall time. The goal tick is the
first filtered-seat observation showing completion, at 10-tick resolution; the
window field gives its possible first tick. Simulator energy is counted over
the full 3,000-tick episode, while submitted actions and environment steps
describe controller work and full-horizon verification, respectively. No paid
model calls are made.

In the free 2026-09-29 sample, seeds 0 through 9, 42, 99, and 2026 produced
13 distinct graphs using a debug simulator built at `18b7d2a1`.
All 13 references completed between
observed ticks 461 and 981 (median 911); all 13 passive teams stayed partial
through tick 3,000. The plans required two, three, or four deposits across
nine distinct deposit orders. The references submitted 43 Gather, 43 Process,
43 Deposit, and 50 Move commands, used 3,900 environment steps, and spent
631.738 simulator energy units in total. The passive controls used 195 steps
and zero simulator energy. These figures come from a local debug binary and
are development measurements, not a cross-machine speed claim. This sample
does not establish held-out performance, arbitrary-seed solvability,
difficulty calibration, or benchmark admission.

## Public held-out-profile development smoke

The deeper `tech_heldout_v1` profile has ten total research nodes and four to
six required deposits on its five explicitly public smoke seeds. These seeds
are excluded from any future held-out evaluation. They are development
fixtures, not a private test set. The first physical controller failed on
seeds 0 and 42: at tick 711 on seed 0 its filtered inventory held three
HeatCells and one CryoCrystal, so no further Gather action was offered.
The controller now uses the acting scientist's filtered inventory length and
deposits useful goods before gathering another bounded batch when the plan
exceeds that seat's capacity. A live two-slot seat override checks this
boundary against the episode's four-slot team default.
The train profile's existing preparation path remains in use for plans that
fit. The generator, goal, and 3,000-tick horizon are unchanged.

With a simulator built from this checkout, this free command runs the five
public smoke graphs, their filtered-seat references, and matched passive
controls through the authoritative simulator goal:

```
.venv/bin/python tools/evaluate_generated_research.py \
    --profile public-heldout-dev --sim-binary target/debug/thaw-sim \
    --out /tmp/thaw-g1-heldout-dev.json
```

The command rejects seeds outside the profile's declared public smoke list,
writes per-seed outcomes, deposit plans, completion windows and action costs,
and exits unsuccessfully if any reference misses the scenario horizon or a
passive control advances research. The five references all won: four first
showed the complete goal by tick 1051 or earlier, while seed 42 needed a
third resource trip and first showed it at tick 1501. All five passive
controls stayed partial. One reference plan needed four deposits, three
needed five, and one needed six. Together they submitted 25 each of Gather,
Process, and Deposit plus 22 Move commands.
The five episodes spent 281.070 simulator energy units and 12.178 seconds of
generation-plus-episode wall time on this local debug build. The passive
episodes spent zero simulator energy and 10.585 seconds. Wall time is a local
measurement, not a speed claim across machines.

For a same-seed development comparison, run the command again with
`--profile train --seeds 0,1,7,42,9223372036854775807` and a separate
output path. On those five seeds, train required 2 to 4 deposits and first
showed goal completion at ticks 461 to 981 (median 911), while the deeper
profile required 4 to 6 deposits and first showed it at ticks 981 to 1501
(median 1051). Each deeper task took more actions and more observed ticks for
this controller. This is a small, publicly exposed and all-pass sample; it
does not establish calibrated difficulty, arbitrary-seed solvability,
private held-out performance, or benchmark admission.

A separate public choice generator emits a 20-tick scenario from the same
development source. Its HeatCell and FilterCompound station deposits commit
mutually exclusive research branches; either branch wins, and each halves a
different subsystem's drain. Seed parity assigns thermal and biofilter
protection to the two materials. Both routes have real near-spawn gather,
process, and deposit paths. Generate one episode with:

```
.venv/bin/python tools/generate_research_choice.py --seed 0 \
    --out /tmp/thaw-research-choice.toml
```

The simulator's `complete_any_research` terminal result is the verifier. A
free live test plays both branches on two public seeds, checks snapshot
continuation and a no-action partial result. This is a small development
fixture, not a general guarantee that arbitrary generated graphs are solvable.

A small numeric catalog policy plays either route from one filtered scientist
seat. Choose the subsystem to protect; the generated seed determines whether
HeatCell or FilterCompound protects it. Build the sim, then run from the
repository root:

```
.venv/bin/python tools/research_choice_catalog.py \
    --sim-binary target/debug/thaw-sim --seed 0 --protect thermal
```

The command prints the selected resource route, action ticks and final result.
Use `--protect biofilter` for the other effect or `--noop` for a passive
control. The policy reads only the Gymnasium numeric catalog arrays, and the
other scientist idles. Public seeds 0 and 1 win through both choices at tick
20; the no-action control is partial. The sample is a development baseline,
not a learned policy or a held-out evaluation.

For the configurable research graph, a local simulator regression also plays
all three choices in three-level trees with the exclusive choice at level one
or two, and in five-level trees with the choice at level three. On development
seeds 201 and 202, all eighteen playthroughs reached the requested final node
by tick 1591, with exactly the requested exclusive branch committed. Run the
full playthroughs locally with:

```
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
    -m local_validation tools/test_generated_research_policy.py -k deeper
```

This checks authored choice placement and legal play, not difficulty,
unseen-seed generalization, or model performance.
