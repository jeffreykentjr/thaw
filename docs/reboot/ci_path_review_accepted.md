# Changed-component CI repair review

Decision: APPROVE

Fresh bounded follow-up, 2026-11-01. Exact reviewed target: `0b3913675dac4c00723e581a9d28a105ee3214ec`, `~/Documents/scratch/thaw-ci-local-validation`. No blocking findings remain in this bounded code review. This supersedes the rejection of the earlier workflow revision in `PATH_REVIEW.md`.

## Repair and independent evidence

- The smoke job now needs only `changes`, retains `if: needs.changes.outputs.code == 'true'`, and retains its own `cargo build` and `python3 tools/smoke_test.py` steps. A skipped Rust or viewer job therefore no longer suppresses smoke through a dependency chain.
- The actual workflow aggregate Bash was extracted and executed independently. A legitimate headless result map with `code=true`, `sim=true`, Rust/viewer flags false, smoke/fast/sim success, and Rust/viewer skipped passes. Changing selected smoke to skipped, failed, or cancelled rejects the aggregate. The committed executable tests additionally cover every selected component and invalid/missing flags. This prevents the previously demonstrated false green.
- All 32 committed classifier/aggregate tests passed in 0.79 s. All five applicable scope tests passed with one expected absent-weather skip in 0.94 s.
- Repeated seven actual workflow-baseline Bash cases passed using stub `gh` responses and real Git histories: main fallback, branch preference, ignoring HEAD/nonancestor/invalid SHAs, branch API error with safe main fallback, all API error, no safe ancestor, and failed/cancelled code followed by docs. No trustworthy base still selects every check. Main fallback logic and the classifier itself are unchanged by this repair.
- Repeated four independent real deletion/rename cases passed, including protocol-to-docs and docs-to-viewer cross-component moves.
- The two newly localized complete proofs retain every prior assertion and test body. Their exact diff only adds the module marker. They are absent from automatic workflow lists. The weather proof's marker and list exclusion were independently checked in the previously reviewed weather checkout.
- All three actual module marker forms were extracted with Python AST and applied to tiny local sentinel modules. For each form, default pytest deselected without executing the sentinel; explicit `-m local_validation` executed it; the automatic file runner rejected the all-local file without executing it even with `PYTEST_ADDOPTS='-o addopts= -m local_validation'`. No actual complete proof ran.
- The local-validation default/CI guard is unchanged. Short determinism/protocol implementations and their workflow commands remain unchanged. The unconditional paper route and its previously reviewed test/reproduction steps remain unchanged.

## Reproduction commands

From the target checkout, each file ran in its own process:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/repair-classifier tools/ci/test_changes.py
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp .venv/bin/python -B -m pytest -q --basetemp=/tmp/thaw-ci-local-validation-review-20261101/repair-scope tools/ci/test_pytest_scope.py
```

Independent probe:

```sh
env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-ci-local-validation-review-20261101/tmp ~/Documents/scratch/thaw/.venv/bin/python -B /tmp/thaw-ci-local-validation-review-20261101/repair_probe.py
```

The probe exits 0 after seven baseline cases, four deletion/rename cases, four actual aggregate cases, and nine marker-selection subprocess cases. `repair_probe.py` and `repair-probe/history_probe.py` are executable reproductions. `repair-probe/path-commands.json` records exact history/classifier/aggregate commands and output; `repair-probe/marker-commands.json` records exact sentinel commands, output, expected/actual exit codes, and the SHA-256 hashes of all three actual proof modules. Extracted actual workflow scripts are under `repair-probe/`. `repair-probe/bindings.json` binds the exact commit and six relevant implementation files by SHA-256.

Source/identity checks included `git rev-parse HEAD`, `git status --short`, the complete diff from `e583df37cb2036186164506c23b6d8969649932b` for workflow/tests/proof modules, and preservation checks for `tools/engine/witness.py`, `tools/validation_suite.py`, and `tools/smoke_test.py`.

## Limits and write scope

Approval covers the reviewed source wiring and bounded executable regressions. Hosted GitHub execution was not launched or watched by this reviewer. Before merging, the exact pushed head's CI must demonstrate that Smoke test actually runs while unrelated Rust/viewer jobs skip; source approval is not evidence that hosted jobs already completed.

No full-horizon proof, scientific run, provider call, simulator episode, build, or long witness check was executed. No implementation changes were made. All reviewer writes remained under `/tmp/thaw-ci-local-validation-review-20261101`; the target remained clean. No commit or push was made by this reviewer. The previously verified weather module comes from `~/Documents/scratch/thaw-weather-supply`, exact `5c864e63c0e59aab068a9bcad60695b145077cbf`; only its marker metadata and workflow exclusion were reused here.
