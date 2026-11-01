# Independent review of historical pins and registration admission

Decision: APPROVE the bounded follow-up at
`abcc3aa9a950b3498dfacd7d727c13dce5a2d1fb`.

The historical references remain unchanged and executable from the historical
producer. Current references explicitly identify the corrected inputs while
continuing to require the historical first-two-observation hashes. A default
historically registered Mantle launch rejects the new instruction contract
before credential preflight or simulator resolution. No blocking finding was
found in this delta.

## Identity and preserved scope

- Reviewed checkout:
  `~/Documents/scratch/thaw-controller-prompt-scope`.
- `git rev-parse HEAD` and
  `git ls-remote origin refs/heads/research/controller-prompt-scope` both bind
  the exact reviewed revision above. The source checkout was clean before and
  after review.
- Historical checkout independently executed:
  `~/Documents/scratch/thaw`, still clean at
  `e8935f442a677b093d03f641d35c955264f04551`.
- Read the actual delta from accepted
  `1e4a3dcf013ac3142e7aa5bb8fa10605197f9805`, the current controller repair
  document, the prompt-reference test and the matrix admission code and tests.
- Verified that initial instruction, observation renderer, controller tools,
  legibility builders, rulebook generator and fallback source files have no
  delta from that accepted revision. Its prior independent approval therefore
  remains the applicable semantic review for those files.
- Simulator SHA256:
  `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`, at
  `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`.
- `docs/reboot/controller_instructions_review_accepted.md` is byte-identical
  to the preserved `REPAIR_REVIEW.md`, SHA256
  `78bbdaa1d27420e00974069f0ab8bceaad280787f1f9dc77ba1546608b43f858`.
  Original rejection, accepted repair report and all earlier evidence remain
  untouched.

## Findings and tested contracts

No new findings are raised. The following checks support the decision:

1. **Historical and corrected identities stay separate.** An independent AST
   comparison against the exact historical Git source proves the complete
   `PINS` and `PINS_BEFORE_AMENDMENT2` dictionary values are unchanged. All
   29 historical and current case keys match. Every current observation hash
   remains equal to its historical pin. The full test suite passed independently
   on both sources: 32 tests each. Thus the old system/tool identities remain
   executable assertions under their own producer, while current system/tool
   identities are asserted separately under the corrected producer. The
   observation hash covers the first two tool-result payloads per scientist;
   it is not a claim about entire historical traces or cost.

2. **The tool delta matches the intended wording repair.** Independently
   parsed supplied actual old/current fake-provider requests for all 29 cases,
   grouping by the scientist declared in the system prompt instead of request
   order. Across 71 scientist/centralized pairs, all tool names, parameter
   schemas and non-description fields are identical. The sole changed tool
   description in each pair is `move_to`, replacing route-terrain-only energy
   wording with actual-distance wording. Repeated requests for the same
   scientist also retain identical tools. Evidence:
   `ci-followup-tool-schema-comparison.json`. Supplied request inputs were read
   from the historical root's `target/controller-prompt-historical-cases` and
   current checkout's `target/controller-prompt/scoped-cases`; neither directory
   was written. The fresh 32-case executions above separately verify both
   producers' prompt and observation bindings, rather than relying only on the
   supplying agent's claims.

3. **Default registration rejects before downstream work.** An independently
   constructed argument set using the actual parser and actual `run` function
   returns 2 for a default historically registered paid Mantle condition and
   reports `instrument.controller_instructions`. Interceptors for credential
   preflight, simulator resolution and Git setup record no calls. A negative
   control removes only the new instrument divergence from the real
   `prereg_check` result: the otherwise identical launch then reaches the
   intercepted AWS preflight. This shows the new guard itself causes the
   observed rejection, rather than an unrelated cap or numerical mismatch.
   No downstream function was actually invoked in either control.

4. **Existing explicit paths remain distinguished.** The independent launch
   checks show explicit `registration=none` reaches the intercepted preflight,
   has no claimed registration divergences and prints that it is a probe.
   Explicit `allow_prereg_divergence=True` reaches intercepted preflight while
   retaining the instruction divergence in `args.prereg_divergences`. Fake
   and scripted cases reach intercepted simulator resolution without AWS;
   plan-only returns zero before either. Both division-hint selections and
   mixed scripted/model cell lists report the new instruction divergence;
   scripted-only cells do not receive it. These are intercepted interface
   tests, not free campaigns or paid launches. The preexisting explicit paths
   do not become an authorization or a transfer of historical task admission.

5. **No frozen registration or evidence edits.** The runtime change is confined
   to adding a divergence in the matrix launcher's check of the existing
   historical numeric registration. `tools/experiments/prereg.py` and frozen
   paper/spec trees have no changes from the historical base. The two adjusted
   credential-test fixtures stub registration only to isolate credential
   behavior; the new regression and independent checks exercise real
   registration rejection. The full matrix suite passes.

## Exact executed test commands

All Python commands used the appropriate repository `.venv/bin/python`.
The exact common pytest prefix was:

```
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-controller-instructions-review-20261101 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q
```

In the reviewed checkout, appended:

```
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/ci-followup-current-identity-cache --basetemp=/tmp/thaw-controller-instructions-review-20261101/ci-followup-current-identity tools/baselines/test_prompt_identity_p3.py
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/ci-followup-matrix-cache --basetemp=/tmp/thaw-controller-instructions-review-20261101/ci-followup-matrix tools/experiments/test_run_level_matrix.py
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/ci-followup-independent-cache --basetemp=/tmp/thaw-controller-instructions-review-20261101/ci-followup-independent-final /tmp/thaw-controller-instructions-review-20261101/test_ci_followup.py
```

Results respectively: 32 passed; 279 passed with three existing skips; ten
independent checks passed. Logs are `ci-followup-current-identity.log`,
`ci-followup-matrix.log` and `ci-followup-independent.log`.

In the historical root checkout, appended the following to the same prefix:

```
-o cache_dir=/tmp/thaw-controller-instructions-review-20261101/ci-followup-historical-identity-cache --basetemp=/tmp/thaw-controller-instructions-review-20261101/ci-followup-historical-identity tools/baselines/test_prompt_identity_p3.py
```

Result: 32 passed (`ci-followup-historical-identity.log`). Actual simulation
and model interface exercised by identity tests used the pinned binary and
fake provider only. The ten independent checks are fully reproduced by
`test_ci_followup.py`, including the literal/source comparisons, actual request
schema comparison and intercepted positive/negative launch controls. Their
earlier nine-check run also passed before adding the instrument-removal
negative control; no failed product or invalid-fixture result occurred in this
follow-up.

## Limits and write state

This review covers only the historical/current reference split and the new
registration divergence. It does not claim whole-trace equivalence, identical
summary boundaries/costs, task calibration, new model confirmation or complete
advanced-mechanic instruction coverage. The accepted instruction renderer and
tool sources are unchanged, so their earlier semantic review was not repeated
in full. The current CI run was not independently awaited; the main
orchestration retains the CI and merge gates.

All reviewer output, caches, temporary configs, traces and evidence are under
`/tmp/thaw-controller-instructions-review-20261101/`. No source/corpus edit,
commit, push, paid call, calibration campaign or weather-checkout access was
made. No AWS SDK request or real credential preflight was executed. Historical
and current source checkouts remained clean at their identified revisions.
