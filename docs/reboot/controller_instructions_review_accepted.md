# Independent follow-up review of the controller instruction repair

Decision: APPROVE the bounded repair at
`1e4a3dcf013ac3142e7aa5bb8fa10605197f9805`.

The original capacity blocker is fixed in actual model requests. All eight
newly captured full-vision and fog requests have constant mechanics matching
their own scientist's one-slot or three-slot inventory, movement speed and
action durations. Gather/Process tools and the processing strategy agree with
those durations. No additional blocking finding was found within this repair.
This decision does not replace the original rejection or admit model runs,
task calibration, cost equivalence or advanced-mechanic claims. Full CI and
merging remain with the main orchestration.

## Verified identity and retained evidence

- Reviewed checkout:
  `~/Documents/scratch/thaw-controller-prompt-scope`.
- `git rev-parse HEAD` and
  `git ls-remote origin refs/heads/research/controller-prompt-scope` both identify
  `1e4a3dcf013ac3142e7aa5bb8fa10605197f9805`.
- Repair delta: the exact previously rejected
  `6d211595a5527d5ff5ffbf5a8caf8e494a0fe1da` to this revision. Read the actual
  source delta and revised `docs/reboot/controller_instructions.md` directly.
- The pinned simulator remained
  `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`,
  SHA256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
- Original `REVIEW.md` is untouched and still says REJECT for the old target.
  It exactly matches the newly committed
  `docs/reboot/controller_instructions_review_initial.md`; both SHA256 values
  are `5d919597a934b65974197d6b32e83db90a8dea52b437b79eb5cfc7bd7a51e5dc`.
  Original `capacity-finding.json` remains
  `5ac776d030c0132c0584331afbc2cd3c587213bcddd8a5f9eec3288d0230b4b6`.
  No original report, request capture, negative control or failed audit was
  overwritten by this follow-up.

## Findings and contract coverage

1. **Original medium-severity blocker resolved.** The original capacity
   reproducer was copied to `audit_capacity_repair.py`, changing only the
   captured-request directory and output artifact name. It parses newly
   executed requests rather than old artifacts and exits zero. Results are in
   `repair-original-capacity.json` and `repair-original-capacity.log`. All
   eight actual requests bind observed and declared capacity to one or three.
   The original reproducer and its failing old-request evidence remain intact.

2. **Original timing limitation repaired for the exercised role modifiers.**
   Independent request checks find scientist 0 using speed 0.5, Gather 15,
   Process 30 and offline Process 60; scientist 1 uses speed 1, Gather 8,
   Process 15 and offline Process 30. The constant appendix, own initial
   observation, tool descriptions and strategy agree. Both generated SOP and
   fallback text label their shared processing-duration example. These results
   validate instruction consistency for these role fields, not calibration of
   heterogeneous-skill tasks. See `repair-capacity-finding.json` and captured
   `repair-own/test_live_scope_private_state_{0,1}/request-*.json`.

3. **No JSON semantic drift or input mutation found.** The reviewer loads the
   exact rejected revision's `openreward/observation.py` using `git show` into
   a separate in-memory module and compares its complete JSON output against
   the new renderer. Four live configurations cover default/heterogeneous
   scientists crossed with full vision/fog. Both a full team roster and an
   own-only roster are compared for both scientists: 16 complete JSON
   comparisons. Twelve further comparisons cover absent optional fields,
   empty inventory and zero-valued overrides. Default shared mechanics are
   also identical. Deep copies of the original episode info and all scientist
   observations remain equal after rendering constant/per-turn mechanics,
   building tools and building systems. The existing centralized and separate
   homogeneous prompt/context pins also pass unchanged.

4. **Correct scientist and privacy boundary retained.** The original live
   checks were reexecuted unchanged: unequal scientists get their own views,
   the poisoned teammate's private numeric values do not appear in the
   selected scientist's initial prompt, fog omits the node directory, and
   centralized full vision retains team scope. Each of the four context
   builders was additionally executed for scientist 1 with unequal role
   modifiers. All four get three slots, double movement speed, halved rounded-up
   action times, matching tools and strategy, and the selected scientist's
   initial observation. The wildlife channel builder also exercises fog.
   Source inspection confirms each runner/builder passes only
   `get_latest_observation(agent_id)` to the new optional argument. The numeric
   renderer reads only the named own-observation overrides and does not mutate
   the shared configuration.

No remaining findings are raised for this bounded contract. The repair does
not change Rust, simulator witnesses, historical hashes or historical producer
records. It keeps the new strategy identifiers and the explicit prohibition
on borrowing historical calibration admission.

## Executed commands and results

All commands ran from the reviewed checkout with its `.venv/bin/python`.
For every pytest command the exact common prefix was:

```
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-controller-instructions-review-20261101 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q
```

Each repository file was run in its own process, appending:

```
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/repair-cache-<name> --basetemp=/tmp/thaw-controller-instructions-review-20261101/repair-<name> <file>
```

| File / name | Result | Log |
| --- | --- | --- |
| `tools/baselines/test_llm_agent_per_agent.py` / `test_llm_agent_per_agent` | 69 passed | `repair-test_llm_agent_per_agent.log` |
| `openreward/test_local.py` / `test_local` | 101 passed, 86 existing return-value warnings | `repair-test_local.log` |
| `openreward/test_seat_sensing_range.py` / `test_seat_sensing_range` | 5 passed | `repair-test_seat_sensing_range.log` |
| `tools/baselines/test_llm_agent_integrity.py` / `test_llm_agent_integrity` | 60 passed, 6 subtests passed | `repair-test_llm_agent_integrity.log` |
| `tools/experiments/test_legibility_probe.py` / `test_legibility_probe` | 61 passed | `repair-test_legibility_probe.log` |

The original own interface, privacy, context and numeric checks used the same
prefix and appended:

```
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/repair-cache-own --basetemp=/tmp/thaw-controller-instructions-review-20261101/repair-own /tmp/thaw-controller-instructions-review-20261101/test_independent.py
```

Result: eight passed, including fresh actual fake-provider requests and live
movement-distance checks (`repair-independent.log`). The original script is
unchanged.

The new independent delta checks used the same prefix and appended:

```
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/repair-cache-delta --basetemp=/tmp/thaw-controller-instructions-review-20261101/repair-delta-final /tmp/thaw-controller-instructions-review-20261101/test_repair_delta.py
```

Result: nine passed (`repair-delta.log`). The script contains the independent
actual-request consistency assertions, exact old/new JSON comparison,
no-mutation checks and four heterogeneous context-builder checks. Per-builder
contexts are retained under `repair-delta-final/test_each_context_builder_bind*/`.

The original capacity reproducer on fresh captures ran with:

```
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-controller-instructions-review-20261101/audit_capacity_repair.py
```

Result: exit zero, eight matching capacities (`repair-original-capacity.log`).
The earlier original audit still has its exit-one result against the rejected
requests, providing the negative control.

Two earlier attempts at the new delta fixture had reviewer setup errors:
omitting the required `synchronous` argument, expecting the intentionally
omitted per-turn mechanics field in legibility contexts, and passing an
invalid `None` inventory entry. The fixture was corrected to compare builder
mechanics with independent config arithmetic and use a valid empty slot dict.
Those attempts remain in `repair-delta-invalid-fixtures.log` and
`repair-delta-invalid-inventory.log`. They are not product failures or valid
negative experiments.

## Limits and write state

This is a follow-up on a specific independent review, retaining its initial
rejection and evidence. It is not a new calibration or confirmation campaign.
All model requests used the fake provider. No paid call, new calibration run,
weather-checkout access, paper change or Rust behavior change occurred.
Default/centralized shared inputs and the exercised per-scientist modifiers
are covered; this does not certify complete instructions for other advanced
mechanics, task difficulty, whole-trace/context-cost equivalence or model
performance. The unchanged homogeneous pins support preservation only for
their fixtures. Full CI and paper gates were not independently rerun here.

Reviewer writes are confined to
`/tmp/thaw-controller-instructions-review-20261101/`. The reviewed source
checkout and historical root checkout were clean at final inspection, and
their HEADs remained the repaired target and historical base respectively.
No reviewer source edit, corpus edit, commit or push was made.
