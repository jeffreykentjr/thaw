# Independent review: model-only construction and repair controls

Decision: APPROVE

No blocking or advisory source findings. This approval covers the interface and free execution witnesses in the stated contract. It makes no difficulty calibration, architecture comparison, model-performance, or model-admission claim.

## Verified identity

- Worktree: `~/Documents/scratch/thaw-model-infrastructure-tools`
- Exact reviewed revision: `587d10515eb3035d74af812895cf8a422b1a7450`
- Exact parent: `74a633f97c6e038c8a38836f279e0ea327667e17`
- Reviewed tree: `15056ce13cfd26ea2befff073751f61e8fde9a0a`
- Contract: `docs/reboot/model_infrastructure_tools.md`, SHA-256 `a7648e9c5e53b91536cc54a5b54ceb4af3d48300932dabc5dc1baff5684e0317`
- Remote `refs/heads/research/model-infrastructure-tools` matched the reviewed revision using `git ls-remote`.
- Pinned debug binary used for all simulator execution: `~/Documents/scratch/thaw/target/headless-research/debug/thaw-sim`, SHA-256 `bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.
- Release binary fingerprinted but not executed: `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`, SHA-256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

I read the fresh-review procedure, repository `CONTRIBUTING.md`, status board, contract, complete parent-to-target diff, and the existing typed dispatch, observation, and fork compatibility paths. No additional agents were used.

## Executed checks

All commands ran from the reviewed worktree. For pytest commands, the common prefix was:

```
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/debug/thaw-sim PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
```

Each listed file ran in its own process, with `--basetemp=/tmp/thaw-model-infrastructure-tools-review-20261101/<name>` and stdout/stderr redirected to its adjacent named log:

| File | Base temp / log stem | Result |
| --- | --- | --- |
| `tools/baselines/test_model_infrastructure_tools.py` | `new-tests` | 7 passed, 13.24 s |
| `tools/baselines/test_prompt_identity_p3.py` | `prompt-tests` | 32 passed, 20.54 s |
| `tools/experiments/test_run_level_matrix.py` | `matrix-tests` | 280 passed, 3 skipped, 5.42 s |
| `tools/baselines/test_fork_resume.py` | `fork-tests` | 22 passed, 6.17 s |
| `openreward/test_observation_action_offers.py` | `offers-tests` | 7 passed, 0.80 s |
| `tools/baselines/test_human_seat.py` | `human-tests` | 27 passed, 39.49 s |
| `/tmp/thaw-model-infrastructure-tools-review-20261101/test_adversarial.py` | `adversarial-rerun` | 4 passed, 2.88 s |

The three matrix skips are its opt-in integration smoke and two preexisting tests that look specifically for `target/release/thaw-sim`. They do not honor the supplied binary environment variable. The new matrix test passed. The independent binding probe below exercised a manifest against the real pinned binary, including its exact SHA-256.

Additional executable probes:

```
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/debug/thaw-sim PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-model-infrastructure-tools-review-20261101/resume_probe.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-model-infrastructure-tools-review-20261101/binding_probe.py
git diff --check 74a633f97 587d10515
git diff --name-only 74a633f97 587d10515 -- thaw-sim thaw-protocol episodes paper docs/experiments rebuttal tools/paper
git rev-parse HEAD HEAD^ 'HEAD^{tree}'
git ls-remote origin refs/heads/research/model-infrastructure-tools
git status --porcelain=v1
```

The last tree-scope diff and final status were empty. The scripts and `resume/*.command.json` preserve exact probe commands. `resume-probe.log` and `binding-probe.log` contain their successful assertions. An initial adversarial assertion incorrectly matched the substring `999` in ordinary floating-point resource values; it was replaced by structural scientist identity checks. An initial binding probe omitted required helper arguments; it was corrected before its successful run. Neither issue was a target defect.

I also directly called `llm_agent.run_agent(SimpleNamespace(infrastructure_tools=True))`; it rejected missing world details immediately with the expected `ValueError`, before requiring provider or environment attributes.

## Evidence against the acceptance contract

- The new option enables the existing Build, Repair, Maintain and material Process surface without a human seat. The actual fake-provider request schemas contain all three controls and `process.building_material`. Default requests exclude them. Centralized schemas require the scientist selector; separate-controller schemas omit it.
- Independent fake-provider negative calls ran against the actual request and dispatch path, both architectures, enabled and default surfaces. Unaffordable construction, unknown repair targets and disabled maintenance failed their current-seat preconditions. NaN build coordinates, uppercase subsystem names, negative repair IDs, and incomplete Process arguments failed validation. Calling undeclared infrastructure tools on the default path was rejected. The separate controllers submitted spoofed `agent_id=999`; trace scientist IDs and returned observation IDs remained assigned to the real controlled scientist.
- Actual enabled requests contain the new guidance, including material processing from a raw slot, and the tool descriptions specify lowercase maintenance names. The controller used in the seven-test file has no simulator handle, config data or privileged world state; it reads latest model-tool JSON and the offered schema. It gathers and processes CryoCrystal normally rather than injecting material.
- All four shipped construction and quake-repair development examples completed at tick 600 with authoritative `win` results. Both control architectures built the relay; quake examples also dispatched Repair. I independently replayed the five recorded sessions again using `load_session(trace, result=runner.log, metrics=metrics.bin)` and `replay_session(..., sim_binary=<pinned debug binary>)`. Every report passed, with zero seat commands. Saved reports are `new-tests/*/independent-replay-report.json`; concise outcomes are in `replay-audit.log`.
- The maintenance witness dispatched legal Maintain operations and observed completion. It stopped at tick 55 with `max_steps_reached`; its independent replay remained a stopped snapshot-backed fixture, not a completed survival run.
- Existing observation tests passed their hidden-teammate mutation checks and live fog checks. New code threads the existing rich observation option rather than introducing a privileged observation source. Default and human-seat tests also passed.
- Enabled trace headers contain `world_details: true` and `infrastructure_tools: true`; default headers omit both. The matrix tests cover CLI validation, exact forwarded flags, manifests, plan visibility, and historical registration divergence. The independent real-binary manifest probe confirms enabled keys, absent default keys, binary SHA-256 binding, and detection of the changed `llm_instrument` across invocations.
- The independent resume probe created an enabled source checkpoint at tick 8, continued it with both options preserved, and rejected both removing controls alone and removing both options. The saved checkpoint manifest explicitly records both flags. This complements the full existing fork suite and its new bidirectional argument-mismatch test.
- All current scoped prompt identity tests pass. The binding probe also loaded parent sources directly with `git show` and proved exact default schema equality for centralized and scientist-specific surfaces, plus exact default/endurance initial-prompt equality on representative inputs. Scenario objective text intentionally changes and the development tests assert the listed-criteria objective instead of the old survival-win claim.
- No Rust simulator, protocol, episode, or frozen-paper files changed. No physics or world rules were changed. CI registers the seven-test file in the fast tier and builds the debug simulator before running that tier; the independent run used the real pinned debug binary with no skips in the seven-test file.

## Limits and workspace state

Zero hosted inference requests and zero paid calls. I did not build new binaries, run the release binary, validate arbitrary construction missions or registry recipes, calibrate difficulty, or make claims about held-out tasks. Existing live fog and renderer checks cover information filtering; this review did not add a new instrument-wide leak scanner. Broader CI completion is the integrating agent's responsibility.

Review scripts, logs, manifests, checkpoints and replay reports are under this review directory. There are no persistent implementation edits, commits, pushes, or changes to unrelated work. The existing full fork test suite briefly creates and then deletes its unique `episodes/zz_test_fork_*.toml` fixture; this transient test behavior was discovered after execution and is the sole write outside the requested scratch scope. Final worktree status is clean.
