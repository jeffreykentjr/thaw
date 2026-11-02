# Changed-component CI review

Decision: REJECT

Fresh bounded follow-up review, 2026-11-01, exact target `e583df37cb2036186164506c23b6d8969649932b` in `~/Documents/scratch/thaw-ci-local-validation`.

## Blocking finding

High severity: the smoke test silently skips for Python-only and viewer-only changes. `.github/workflows/ci.yml:276` still gives `smoke-test` the dependency list `[changes, check]`, while the Rust `check` job now runs only when `rust == 'true'`. For example, changing `openreward/core.py` produces `code=true, sim=true, rust=false, viewer=false`. The Rust job skips. The smoke job's plain output comparison has no status function to override GitHub's default dependency-success condition, so it skips too. The final aggregate allows skipped jobs and reports success when all remaining jobs succeed.

GitHub documents that a skipped prerequisite skips jobs that need it unless an appropriate conditional overrides the behavior: [Using jobs in a workflow](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs). The target's actual smoke dependency and conditional were extracted directly. The target's actual aggregate Bash was executed with an otherwise successful result map and `check=skipped, smoke-test=skipped`; it exited 0. Failure and cancellation maps correctly exited 1. The classifier's real Git diff independently reproduced the Python-only flags above.

Repair the obsolete smoke dependency or explicitly handle its skipped prerequisite while keeping smoke execution selected by `code`. This issue prevents approval of the leaner workflow even though the classifier and baseline probes below pass.

## Passing bounded evidence

- All 20 committed classifier cases passed in 0.45 s.
- Four independent real-Git deletion/rename cases passed: deleting simulator source selects Rust/sim; moving protocol source into documentation preserves Rust/sim/viewer selection; moving documentation into viewer source selects viewer; deleting a paper test uses the always-on paper route.
- Seven cases executed the actual classifier Bash extracted from the workflow, with stubbed `gh` responses and real commit ancestry. They cover verified-green main fallback, current-branch preference, ignoring HEAD/nonancestor/invalid hashes, branch API failure with safe main fallback, all API failure, no safe ancestor, and a failed/cancelled code push followed by documentation. The code change remained selected relative to the prior green ancestor. No-safe-base cases selected every flag. The stub asserted that every API request filters `status=success`.
- The actual final aggregate Bash accepted skipped jobs and rejected failure/cancellation as described above. The `changes`, authorship, and paper jobs remain mandatory successes; the aggregate includes every feature job.
- The paper job is unconditional and runs `python -m pytest tools/paper paper/arxiv -q`, then the frozen paper gates and arXiv reproduction. The target has no arXiv pytest files yet; its actual combined collection found 565 tools/paper tests. For the forthcoming table module, supplemental checkout `0bd8f519b326f5b67119d224ce82d4211108ec7d` was used only to verify the route: the same combined collection includes all 18 arXiv table tests; all 18 passed separately in 2.65 s; `build_sampled_validation.py --check` passed and is in that checkout's Makefile `repro` target. Existing dirty review/status documentation in that supplemental checkout was preserved.
- Shared protocol selects both native components. Cargo/build inputs select both. Headless Python selects its regression tiers without selecting the viewer. The existing short determinism and protocol-check commands remain unchanged by this target. The original local-proof exclusion guard is unchanged.

## Executed commands and artifacts

From the target checkout:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/path-classifier-pytest tools/ci/test_changes.py
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest --collect-only -q tools/paper paper/arxiv
```

Independent executable probes:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp ~/Documents/scratch/thaw/.venv/bin/python -B /tmp/thaw-ci-local-validation-review-20261101/path_probe.py
```

`path_probe.py` extracts the real baseline and aggregate scripts from YAML. `actual-classify.sh` and `actual-aggregate.sh` preserve those scripts. `path-commands.json` records every executed subprocess, working directory, exit code, and output. `path-results.json` records baseline choices, query order, deletion/rename outputs, and actual smoke wiring.

From the supplemental paper checkout:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/table-tests paper/arxiv/test_sampled_validation.py
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest tools/paper paper/arxiv -q --collect-only > /tmp/thaw-ci-local-validation-review-20261101/future-paper-collection.log
```

From its `paper/arxiv` directory:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp ../../.venv/bin/python -B build_sampled_validation.py --check
```

Target SHA-256 bindings:

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `afc40fa9d31ef8a3adf16bee750e06865da638406ae8eb2142b0d4a323f1c00d` |
| `tools/ci/changes.sh` | `9f1233b1c80d3b622a03d5f6e253d5ac5d7b7246b39ef17990489f865b397a95` |
| `tools/ci/test_changes.py` | `83b2df1ec02cd1fc5e169b1b402082224abec58027ae47b5a597564aed55ebfc` |

## Limits and scope

No provider calls, full-horizon proofs, simulator episodes, builds, or long witness checks ran. No full paper suite or full Makefile reproduction was rerun; combined discovery, the 18 table regressions, their read-only builder check, and source routing were verified. GitHub scheduling behavior is established by the actual wiring plus official dependency semantics, not a newly launched hosted workflow. API behavior was stubbed; Git ancestry and diffs were real.

Only review artifacts and temporary fixtures under `/tmp/thaw-ci-local-validation-review-20261101` were written. The target remained clean, the supplemental checkout's preexisting documentation changes were preserved, and no implementation edit, commit, or push was made. The earlier approval in `REVIEW.md` still applies to the separate local-validation guard revisions; it does not approve this follow-up workflow revision.
