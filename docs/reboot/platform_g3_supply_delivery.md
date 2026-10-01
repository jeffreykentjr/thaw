# G3 generated supply delivery task

Status: provisional public development task, 2026-09-28. This composes the
G2 `train` generator with its remote resource-site spawn. The version 1 goal
is for scientist 0 to gather GeothermalOre, process at least two HeatCells,
and deposit those HeatCells into the outpost thermal buffer by tick 900.
`generators/g3_supply_delivery_v1.json` fixes the goal and deadline. The map,
hazard, and resources come from the named G2 seed, with one task-specific
accessibility repair: if static thaw and travel rule out the required raw
material, an existing spawn raw node is opened at the spawn zone's initial
thaw level. This task does not require a terminal survival win.

The claim contains the named seed, task and binary hashes, a claimed delivery,
and at most 64 ordered wire actions. An action's tick is the observation tick
after which it is sent. The verifier regenerates the task, checks the hashes,
and replays the actions through the manual-clock simulator. It accepts only
when the simulator's resolved action outcomes show successful gather and
process steps, followed by a successful deposit on the acting seat. The
deposit must remove at least two HeatCells from that seat's inventory and
increase the thermal buffer on the same tick. The buffer check also ties the
deposit to the outpost, rather than another target. The report records the
actual milestones and the task and binary hashes used in preflight. A claimed
result or the reference controller's phase is never used to score delivery.

`--reference-seed` records the existing `check_g2_supply.SupplyReference`
policy's wire commands from its filtered scientist observation and public
registration map. The policy does not read spectator or global state. It is a
scripted example, not part of the verifier's scoring rule. A claimant can
instead submit any bounded transcript with `--claim`.

Run the free public sample from the repository root after building a matching
simulator binary:

```sh
CARGO_TARGET_DIR=/tmp/thaw-g3-supply-target cargo build
.venv/bin/python tools/g3_verify_supply.py \
  --reference-seed sample-04 \
  --sim-binary /tmp/thaw-g3-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-supply-sample-04
THAW_SIM_BINARY=/tmp/thaw-g3-supply-target/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/test_g3_verify_supply.py
```

The free sample used named seed `sample-04` (sim seed
`57310723798846491`) and six wire commands. The simulator resolved gather at
tick 542, process at 733, and deposit at 734. The thermal buffer rose from
17.251362 to 19.247612. The episode also survived to tick 900.

A matched forged report replaced all six actions with Noops for both seats at tick 1,
while still claiming delivery. It survived to tick 900 but the verifier
rejected it: no gather, process, or deposit was observed. This control shows
the delivery condition adds a check that the survival-only task lacks. The
generated `reference_claim.json`, `task.toml`, and `verification.json` are
local outputs; the claim and report contain the exact replay schedule. The test also
checks task and binary hash tampering is rejected before a simulator starts.

This is one public seed and one scripted trip. It does not establish a pass
rate, broad seed solvability, adversarial robustness, a private held-out
partition, or benchmark admission. The generated disaster is scheduled after
the tick 900 deadline, so this slice does not test hazard handling. Future G3
certification needs calibrated seed studies and independent exploit testing.

## Fixed public train sample

`tools/g3_sample_supply.py` evaluates the same task on eight fixed, explicitly
public train seeds: `sample-04`, `local-nav-01`, `local-nav-02`, and
`supply-train-01` through `supply-train-05`. It records the existing
filtered-seat reference's wire schedule even when the reference misses the
goal, then passes that schedule to the verifier. Each seed also gets a Noop
command for every seat through the same verifier. The command prints one line
per seed and a total, and writes a compact `sample.json`. Its per-seed verifier
reports retain the exact action schedules for local replay.

```sh
.venv/bin/python tools/g3_sample_supply.py \
  --sim-binary /tmp/thaw-g3-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-supply-public-sample
```

In the free sample, five of eight reference runs delivered by tick 900. Their
completion ticks were 734, 674, 549, 683, and 559 in seed order. On
`supply-train-02`, the reference deposited FuelRod, so the specified HeatCell
goal failed. On `supply-train-04` and `supply-train-05`, the reference was on
its return leg when tick 900 ended the episode. All three failures also
selected CryoCrystal rather than the required GeothermalOre, so a longer
deadline alone would not solve them. The general supply reference chooses a
visible resource for a supply trip without conditioning on this task's good.
All eight Noop claims were rejected, although all eight episodes survived to
tick 900. The rebased local debug run took about 90 seconds. This is a chosen public
development sample of one scripted policy, not a calibrated pass rate or
evidence about private held-out seeds. The deadline and reference were not
changed to hide these failures.

## Target-aware reference comparison

The supply reference now accepts an optional desired good. In that mode it
selects a visible site with the raw material for the good, gathers that raw
material, and checks the processed good before depositing it. With no desired
good, the existing nearest-resource behavior is unchanged. The policy still
uses only the public route map and its filtered scientist observation; the
verifier and the tick 900 goal are unchanged. A caller can request the mode
with `--reference-good HeatCell` on `g3_verify_supply.py` alongside
`--reference-seed`.

This free comparison runs both modes on the same eight public train seeds and
passes each recorded action schedule, plus matched Noop controls, through the
same authoritative verifier:

```sh
.venv/bin/python tools/g3_sample_supply.py --compare-target-aware \
  --sim-binary /tmp/thaw-g3-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-supply-target-aware
```

Both references delivered on five of eight seeds, at ticks 734, 674, 549,
683, and 559 in seed order. On `supply-train-02`, the original reference
deposited FuelRod; the target-aware reference chose GeothermalOre but was
still returning at the deadline. On `supply-train-04` and `supply-train-05`,
both references were still returning at the deadline; the target-aware one
chose GeothermalOre where the original chose CryoCrystal. Thus the target-aware
mode fixes the raw-material choice in all three misses, but does not improve
delivery under this deadline. All eight Noop claims were rejected. The
command writes a local `comparison.json` with both outcomes and failure
reasons. This remains a public development sample, not a calibrated pass rate
or benchmark admission.

## Immediate spawn gather comparison

The opt-in `--gather-at-spawn` reference mode checks the scientist's first
filtered observation for a visible, accessible, positive-quantity raw node at
its spawn and a matching `can_gather` offer. If one exists, it gathers there
before traveling to the outpost. Otherwise it follows the target-aware
outpost-first route. This mode requires `--reference-good`; it does not read
spectator state or change the task or verifier.

```sh
.venv/bin/python tools/g3_sample_supply.py --compare-spawn-gather \
  --sim-binary /tmp/thaw-g3-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-supply-spawn-comparison
```

The free command runs all three references and matched Noop controls on the
same eight public train seeds through the unchanged verifier. Completion
ticks were:

| Seed | Default | Target-aware | Spawn gather |
| --- | ---: | ---: | ---: |
| `sample-04` | 734 | 734 | 734 |
| `local-nav-01` | 674 | 674 | 354 |
| `local-nav-02` | 549 | 549 | 549 |
| `supply-train-01` | 683 | 683 | 683 |
| `supply-train-02` | miss | miss | 363 |
| `supply-train-03` | 559 | 559 | 559 |
| `supply-train-04` | miss | miss | 585 |
| `supply-train-05` | miss | miss | 585 |

Spawn gathering delivered on all eight seeds versus five of eight for each
earlier reference; all eight Noop claims were rejected. On `supply-train-02`,
the original spatial generator places ore at spawn behind a thaw level 0.5
gate, while the zone starts at 0 and cannot thaw. The alternate ore trip needs
at least 1,222.6 movement ticks before work, beyond the tick 900 deadline.
The generated supply task now lowers that existing spawn ore gate to the
zone's initial thaw level when static thaw and the optimistic travel check
rule out delivery. The spawn-gather reference gathers it at tick 1 and
deposits HeatCells at tick 363. The other seven generated configurations and
their completion ticks are unchanged. `admit_task(named_seed)` accepts all
eight public seeds; its travel check remains only a necessary screen, not a
solvability proof. The free comparison writes `spawn_comparison.json` and
the verifier reports. These are public development results, not a calibrated
pass rate or benchmark admission.

## Numeric catalog supply trip

The opt-in catalog reference chooses only from the acting scientist's numeric
observation and masked candidate rows. It gathers offered GeothermalOre at
spawn, waits until the seat-local numeric inventory shows the ore, follows
public route links to the outpost with offered Move rows, processes the ore
with the default HeatCell recipe, and deposits an offered HeatCell stack. It
does not read wire JSON, spectator state, or hidden resources. The small
inventory projection in `ThawCatalogSeatEnv` makes multi-tick Gather and
Process completion observable to numeric policies.

Run this free public development example from the repository root:

```sh
CARGO_TARGET_DIR=/tmp/thaw-catalog-supply-target cargo build -p thaw-sim
.venv/bin/python tools/g3_catalog_supply.py \
  --seed supply-train-04 \
  --sim-binary /tmp/thaw-catalog-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-catalog-supply-example
```

The runner submits its recorded wire schedule to the unchanged supply
verifier, then submits a matched all-Noop control. In the free local run, the
catalog schedule sent Gather at tick 1, Process at tick 553, and Deposit at
tick 584. The verifier resolved gather at tick 17, process at tick 584, and
deposit at tick 585. It accepted delivery and rejected the
passive control. The reference expects accessible ore at spawn and a public
open route to the outpost. This one selected public train seed is a live
adapter example, not a pass-rate estimate or benchmark admission.

## Biofilter delivery goal

The same public `train` generator and replay verifier now accept an explicit
`filter_compound` goal. Scientist 0 must gather XenofloraSample, process at
least two FilterCompounds, and deposit them into the outpost biofilter by tick
900. The verifier checks the acting seat's resolved gather, process, and
deposit outcomes, the inventory changes, and the biofilter increase. The goal
is bound to the generated task in the claim; changing it to the HeatCell goal
fails the task check before replay. Claims without a goal retain the original
HeatCell behavior. No simulator mechanics or default episode changed.

```sh
.venv/bin/python tools/g3_verify_supply.py \
  --reference-seed local-nav-01 --goal filter_compound \
  --gather-at-spawn \
  --sim-binary /tmp/thaw-g3-supply-target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-filter-example
```

On this one public train seed, the filtered-seat reference gathered at tick
17, processed at 353, and deposited at 354; the biofilter rose from 19.391342
to 21.389618. A matched all-Noop claim was rejected by the same verifier.
This is a free development example, not a measured success rate or benchmark
admission. Some other public seeds have a longer xenoflora route than the
900-tick deadline permits; the generator's travel screen can identify those
obvious misses.

## Full episode after delivery

`tools/g3_full_supply_episode.py` plays the public `sample-04` generated
episode to its original 18,000-tick horizon. Scientist 0 first runs the
filtered-seat spawn-gather HeatCell reference. Scientist 1 starts the existing
seat-local survival policy immediately; scientist 0 joins it after delivery.
For maintenance, a scientist with an empty inventory heads for visible,
accessible raw material matching its most urgent assigned subsystem instead
of repeatedly gathering the wrong nearby raw material. The controller reads
each scientist's own observation and the public route and outpost layout.
Delivery is scored from scientist 0's resolved gather, process and deposit
outcomes; the win comes from the simulator's terminal result. A second run
uses the same generated episode and sim seed with no commands from either
scientist.

```sh
.venv/bin/python tools/g3_full_supply_episode.py \
  --seed sample-04 --sim-binary target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-full-supply
```

In this free public example, scientist 0 delivered at tick 734, the
scheduled plague occurred at tick 6,356, and the reference won at tick
18,000. The matched passive team made no delivery and lost at tick 5,066.
The runner writes the episode, commands and compact result under the output
directory. A shorter live CI test checks the same seed through tick 7,000,
past the plague, against its passive control. This is one scripted public
development example. It does not establish a success rate on other seeds or
admit a benchmark task. The passive team loses before the plague, so this pair
does not isolate a response to that event. The original 900-tick delivery
verifier and its goal are unchanged.
