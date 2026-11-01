# Independent review of scientist-specific controller instructions

Decision: REJECT.

The observation and control selection repair works in the exercised full-vision
and fog paths, and the movement formula agrees with the live simulator. The
carrying-capacity contract remains unsatisfied in the actual model request:
the constant mechanics appendix still asserts four slots for scientists whose
observed capacities are one and three. Repair that input and rerun a bounded
delta review before accepting this change.

## Target identity and scope

- Reviewed checkout: `~/Documents/scratch/thaw-controller-prompt-scope`.
- Exact reviewed HEAD and pushed `research/controller-prompt-scope`:
  `6d211595a5527d5ff5ffbf5a8caf8e494a0fe1da`, associated with PR842.
  Verified with `git rev-parse HEAD`, `git status --porcelain` and
  `git ls-remote origin refs/heads/research/controller-prompt-scope`.
- Base and independently executed historical checkout:
  `~/Documents/scratch/thaw` at
  `e8935f442a677b093d03f641d35c955264f04551`.
- Active contract read directly: `docs/reboot/controller_instructions.md`, plus
  repository `CONTRIBUTING.md`, `docs/reboot/STATUS.md` and
  `docs/reboot/headless_validation.md`. Reviewer followed the fresh-reviewer
  role in a local review checklist; no other reviewer
  was spawned.
- Executed simulator:
  `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`.
  SHA256 verified before and after execution:
  `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
  The manager emits an mtime-based older-binary warning in the old checkout;
  this review intentionally uses the exact required binary, not a rebuild.
- Changed-file inventory has 14 files. No Rust file, frozen ICLR file, paid
  trace, ledger or committed witness changed relative to the supplied base.

## Findings, ordered by severity

1. **Blocking, medium severity: the actual per-scientist request contradicts
   observed inventory capacity in its constant mechanics appendix.** The
   independently authored fixture sets capacities `[1, 3]`. In both full
   vision and fog, actual stateless fake-provider requests have the right
   scientist's initial inventory but append `"inventory_slots": 4` under
   `MECHANICS (constant for this episode, JSON)`. All eight captured requests
   show the mismatch. The runner enables this appendix by default, and the
   experimental runner also defaults to it. This can tell a controller that it
   can gather more slots than its scientist possesses. The prose-only checks
   and current hash pins pass without detecting this semantic contradiction.

   Evidence: `capacity-finding.json`, `capacity-finding.log`, and the original
   `own-corrected/test_live_scope_private_state_{0,1}/request-*.json` artifacts.
   `audit_capacity.py` extracts the actual request, reads its initial inventory
   and parses the appended mechanics JSON; its assertion fails as expected.

   Source binding: `tools/baselines/llm_agent.py:3473` appends
   `mechanics_block_text(episode_info or {})`; the runner's per-scientist kwargs
   at approximately line 6971 override perception range only.
   `openreward/observation.py:1167` obtains `inventory_slots` from the shared
   episode value, which is four, instead of the controlled scientist's
   observed inventory. Apply a scientist-specific mechanics input in the runner
   and the four context builders and validate actual requests, including
   preservation of centralized team scope. This finding is within the declared
   carrying-capacity repair, despite the underlying appendix behavior predating
   this change.

2. **Informational scope limit: heterogeneous action skills remain internally
   inconsistent in appended strategy/tools.** The same request for scientist 1
   has initial Gather time 8 and Process time 15, but its gather tool says 15
   and the strategy says processing takes 30, doubled to 60. The mechanics
   appendix also uses the shared timings and movement speed. These are
   preexisting advanced-role limitations, not an additional demand to expand
   this bounded repair. The document's final paragraph explicitly declines
   certification of heterogeneous skills. The initial formatter itself does
   select the correct action durations. Do not interpret this review as
   validating complete advanced-role instructions or admitting model runs.

## Executed checks and evidence

All Python commands used the applicable repository `.venv/bin/python`.
All checks set `PYTHONDONTWRITEBYTECODE=1`, and pytest caches and basetemps
were directed into this review tree. Simulator-backed checks set
`THAW_SIM_BINARY` to the pinned binary above. No paid provider was called.

From the reviewed checkout, each file was run in its own process with:

```
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-controller-instructions-review-20261101 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -o cache_dir=/tmp/thaw-controller-instructions-review-20261101/cache-<name> --basetemp=/tmp/thaw-controller-instructions-review-20261101/<name> <file>
```

| File | Result | Log |
| --- | --- | --- |
| `tools/baselines/test_llm_agent_per_agent.py` | 67 passed | `test_llm_agent_per_agent.log` |
| `openreward/test_local.py` | 101 passed, 86 preexisting return-value warnings | `test_local.log` |
| `openreward/test_seat_sensing_range.py` | 5 passed | `test_seat_sensing_range.log` |
| `tools/baselines/test_llm_agent_integrity.py` | 60 passed plus 6 subtests | `test_llm_agent_integrity.log` |
| `tools/experiments/test_legibility_probe.py` | 61 passed | `test_legibility_probe.log` |

Own checks ran with the same environment and:

```
.venv/bin/python -m pytest -q -o cache_dir=/tmp/thaw-controller-instructions-review-20261101/cache-own --basetemp=/tmp/thaw-controller-instructions-review-20261101/own-corrected /tmp/thaw-controller-instructions-review-20261101/test_independent.py
```

Eight checks passed (`independent.log`). They execute live full-vision and fog
views with unequal movement/gather/process rates and one/three inventory slots;
verify scientist control scope, own inventory, speed and initial action times;
poison another scientist's private energy and speed and check exclusion from
the selected scientist's prompt; verify centralized full-vision still includes
team state; capture actual SOP fake-provider requests for both scientists in
both vision modes; and build nonzero-scientist contexts through all four
legibility builders. These checks initially tested prose capacity only and do
not override the subsequent failed numeric capacity check.

The movement test independently exercises route entry, continuation, clipped
arrival and stationary ticks at two scientist speeds, with route base cost
two, base movement cost 0.5, and weather multiplier one or 0.5. For a 3.6-unit
route without weather, energy losses include 2, 3.6 and 1.6, matching actual
distance and rejecting constant-per-tick or unclipped-speed costs. Measurements
are in `own-corrected/test_energy_actual_distance_on{0,1}/energy.json`.
Direct inspection of `thaw-sim/src/systems/simulation.rs:830` and `:919`
confirms both paths multiply base movement cost, actual distance, route base
cost and terrain multiplier. Frozen terrain was exercised live; other terrain
multipliers were inspected in Rust, not independently changed live.

Negative control from the historical checkout, with the same environment:

```
REVIEW_SOURCE=~/Documents/scratch/thaw .venv/bin/python -m pytest -q -o cache_dir=/tmp/thaw-controller-instructions-review-20261101/cache-negative --basetemp=/tmp/thaw-controller-instructions-review-20261101/negative /tmp/thaw-controller-instructions-review-20261101/test_independent.py -k live_scope
```

Both cases fail on the missing scientist-only control statement, as intended
(`negative-old-producer.log`). Thus the scope tests distinguish the old broken
behavior from the reviewed change.

The decisive capacity check ran in the reviewed checkout:

```
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-controller-instructions-review-20261101/audit_capacity.py
```

It exits 1 with the explicit mismatch assertion (`capacity-finding.log`).

An initial version of the reviewer's independent fixtures had four invalid
failures: a mismatched display-label assertion and an unsupported authored
route-length field. Those were corrected to `Gather time`/`Process time` and
geometric endpoint clipping. The invalid attempt is retained separately in
`independent-invalid-fixtures.log`; it is not a product finding or valid
negative experiment.

## Historical producer and calibration boundary

From the untouched historical checkout, same environment and review-local
cache/basetemps:

```
.venv/bin/python -m pytest -q -o cache_dir=/tmp/thaw-controller-instructions-review-20261101/cache-historical --basetemp=/tmp/thaw-controller-instructions-review-20261101/historical tools/baselines/test_llm_agent_per_agent.py -k 'full_vision_surfaces_are_unchanged_byte_for_byte or the_p1_gate_prompts_rebuild_byte_for_byte'
.venv/bin/python -m pytest -q -o cache_dir=/tmp/thaw-controller-instructions-review-20261101/cache-historical-context --basetemp=/tmp/thaw-controller-instructions-review-20261101/historical-context tools/experiments/test_legibility_probe.py -k 'the_p1_context_is_the_one_the_paid_b0_probe_used'
```

Five plus one tests pass (`historical-surfaces.log`,
`historical-context.log`), independently reproducing both old full-vision
surface references, all three historical paid prompt references and the
historical paid legibility context. An AST literal comparison using `git show`
of the exact old source confirms those historical constants remain unchanged
beside current pins (`historical-and-rulebook-audit.log`). The same small
Python check generates the rulebook and loads its fallback, finding available
slot advice and the complete movement formula in both. New strategy IDs are
distinct from the old IDs. Documentation explicitly denies transferring old
calibration admission or cost/context behavior to this input revision.

I did not independently claim whole-trace, context-cost, or summary-boundary
equivalence. Historical surface reproduction does not establish that a new
input contract is calibrated. The separate route-weather checkout was neither
edited nor reused. No calibration campaign or new model confirmation was run.

## Write, commit and validation state

Reviewer writes are confined to
`/tmp/thaw-controller-instructions-review-20261101/`, including scripts,
temporary configs, captured requests, measurements, pytest caches and logs.
The reviewed and historical source checkouts were clean at final inspection;
the reviewed HEAD remained exactly the revision above. No reviewer commit,
push, source change or corpus change was made. Rust compilation, full CI,
paper gates, paid behavior, other advanced mechanics and complete weather-task
calibration were not rerun; none is used to support this rejection.
