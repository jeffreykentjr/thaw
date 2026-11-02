# Local research validation execution review

Decision: APPROVE

Fresh reviewer, 2026-11-01. No blocking findings within the bounded acceptance contract.

## Targets and bindings

- Generic checkout: `~/Documents/scratch/thaw-ci-local-validation`, exact commit `0d1494451225163ade7ae2c8bde58e3b0e69f1f2`.
- Weather checkout: `~/Documents/scratch/thaw-weather-supply`, exact commit `5c864e63c0e59aab068a9bcad60695b145077cbf`.
- Both were verified with `git rev-parse HEAD` before execution and had empty `git status --short` after the probes.
- `bindings.json` records SHA-256 bindings for both pytest configurations, CI runners, scope-test modules, and workflow files. The first three files are byte-identical across the two targets.
- Actual weather proof module SHA-256: `b28a394bb88cd88a3b6c6a0591bb5edd3aedd169f7187ad6614c806c452fbfe0` (`sha256sum tools/experiments/test_weather_supply_winnability.py`).

Read the red-team skill, repository `CONTRIBUTING.md`, status board, changed pytest configuration, runner, scope tests, weather proof module, and relevant CI workflow changes directly. No implementing-agent conclusions were used as evidence.

## Acceptance evidence

1. Default selection is `-m "not local_validation"`; the marker is registered. Independent mixed-file execution ran the ordinary sentinel and neither the marked proof nor its proof fixture.
2. CI repeats the exclusion as its own command-line option. Independent tests supplied both `PYTEST_ADDOPTS='-m local_validation'` and the stronger `PYTEST_ADDOPTS='-o addopts= -m local_validation'`. Neither caused proof execution. The ordinary test still ran in both checkouts.
3. Accidentally listing an all-local module produced pytest exit 5, a visible `1 deselected` result, the runner's `::error::pytest failed:` message, and runner exit 1. Neither its autouse fixture nor proof body ran.
4. Explicit local selection, `-m local_validation`, ran a tiny marked sentinel and its fixture while deselecting the ordinary sentinel. This used no research proof.
5. The actual weather module has a module-level `local_validation` marker and is absent from the automatic CI file lists. Default collection of that actual module returned exit 5 with one deselection. Its full playthrough was never executed.
6. Existing short determinism witness and protocol-check commands remain in the workflow. The generic workflow diff only adds the scope regression file; the weather workflow diff adds that file and removes the full weather playthrough. Neither target changes `tools/engine/witness.py`, `tools/validation_suite.py`, `tools/smoke_test.py`, or `thaw-protocol` in the reviewed commit.
7. The new automatic tests exercise small execution-selection behavior rather than complete research runs.

## Commands and results

From the generic checkout:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/generic-pytest tools/ci/test_pytest_scope.py
```

Result: exit 0, 3 passed and 1 skipped in 0.83 s. The skip is expected because the weather development proof does not exist in this revision.

From the weather checkout:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/weather-pytest tools/ci/test_pytest_scope.py
```

Result: exit 0, 4 passed in 1.56 s.

Independent probe command:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp ~/Documents/scratch/thaw/.venv/bin/python -B /tmp/thaw-ci-local-validation-review-20261101/probe.py
```

Result: exit 0, 13 independent subprocess commands passed in approximately 4 s. `probe.py` is the executable reproduction; `commands.json` records every exact subprocess argument, working directory, environment overrides, output, expected code, and actual code. Intentional all-deselected executions are checked as negative cases, not counted as passing proofs.

Source checks included these commands in the applicable checkout:

```sh
git rev-parse HEAD
git status --short
git show --stat --oneline HEAD
cat CONTRIBUTING.md
cat CONTRIBUTING.md
cat docs/reboot/STATUS.md
cat pytest.ini tools/ci/run_pytest_files.sh tools/ci/test_pytest_scope.py
git diff HEAD^ HEAD -- .github/workflows/ci.yml
git diff HEAD^ HEAD -- tools/engine/witness.py tools/validation_suite.py tools/smoke_test.py thaw-protocol
```

The weather review additionally read its proof module and its exact marker/workflow diff, and independently checked the path's absence from the workflow text.

## Limits and write scope

This approves only local/default/automatic execution scoping and preservation of the existing regression-check commands. It does not audit weather science, results, holding or winnability claims, historical evidence, declarations, or other weather implementation changes. Marker exclusion permits collection and module import; it prevents execution of deselected test bodies and fixtures. The actual weather import and collection completed safely in this review.

No long-running proofs, simulator episodes, provider calls, builds, full witness runs, or broad test suites were run. Existing witness/protocol runtime correctness was not re-proved; those implementations and commands were checked for preservation.

All review artifacts and temporary test files were written beneath `/tmp/thaw-ci-local-validation-review-20261101`. Neither implementation checkout was modified. No commit or push was made by this reviewer, and remote CI/push state was not part of this bounded audit.
