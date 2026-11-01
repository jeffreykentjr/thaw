# Independent review: opt-in model world details

Decision: APPROVE for the bounded interface change at 3a4639ff4e176b9ba4f4484938b05167bba3c01c.

No blocking findings. This approves exposing existing acting-seat observations through the explicitly requested model option. It does not admit any task, information-sufficiency claim, completing reference, or model benchmark result.

## Exact identity and scope

Reviewed ~/Documents/scratch/thaw-advanced-tool-surface, branch research/advanced-tool-surface. HEAD, origin tracking ref, live git ls-remote branch, and PR 840 head all equal 3a4639ff4e176b9ba4f4484938b05167bba3c01c. PR base is main. Final git status is empty. The diff against origin/main changes nine files: documentation, Python rendering/runner plumbing, and tests. No simulator, mechanics, episode config, Rust protocol, frozen paper, or historical run artifacts change.

Pinned simulator: ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim, SHA256 cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657. The actual matrix manifest independently binds this hash and the reviewed pushed clean source. I read CONTRIBUTING.md, STATUS.md, and docs/reboot/model_world_details.md directly. Review executed in a fresh reviewer context without delegation.

## Findings, ordered by severity

Low, nonblocking developer workflow gap: an explicit --llm-world-details is omitted from the --plan-only printed instrument line. The flag is accepted and the live invocation, batch llm_instrument, actual launched model command, model trace header, and tool JSON all agree that it is enabled. The documentation promises enabled trace and manifest recording, which holds. Printing world_details=True only when enabled would make prelaunch review clearer while preserving default output. This is not a false live recording or a failure to thread the option.

No other in-scope findings. Default model and matrix parsed-argument dictionaries compare exactly equal to origin/main. Absent and explicit false renderer output also compare equal to origin/main on a fixture containing newly supported fields. No legacy header key is added when disabled. The existing fork gate rejects both directions of option change; a real saved rich checkpoint also rejects continuation without the flag.

## Independent execution and acceptance coverage

Five requested suites were run separately, using the repository venv and the pinned simulator:

- openreward/test_observation_action_offers.py: 7 passed.
- tools/baselines/test_llm_agent_integrity.py: 60 passed, 6 subtests passed.
- tools/baselines/test_llm_agent_fake_loop.py: 32 passed.
- tools/baselines/test_fork_resume.py: 21 passed.
- tools/experiments/test_run_level_matrix.py: 276 passed, 3 existing skips.

Exact per-file command template, from the reviewed checkout:

```
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python -m pytest -q -p no:cacheprovider FILE
```

Logs are observation-tests.log, integrity-tests.log, fake-loop-tests.log, fork-tests.log, and matrix-tests.log.

The independent executable probes are probe.py, matrix_probe.py, and fork_probe.py in this review directory. Each was executed with the same PYTHONDONTWRITEBYTECODE, THAW_SIM_BINARY, and repository venv settings. They do not replace the simulator or tool renderer with fake observations in their live portions. The provider is offline fake. matrix_probe.py wraps Popen only to record the command, then calls the original Popen unchanged. Its actual-launched-commands.json proves --world-details appears exactly once on the real llm_agent invocation.

probe.py additionally executes origin/main source loaded from git to compare old/new CLI argument dictionaries and renderer defaults. Its synthetic negative controls mutate hidden teammate structures/zones/routes and add unseen-zone/future-weather config decoys. None change the acting-seat rich world details or expose their sentinel content. It exercises structural JSON truncation and verifies the dropped world section is explicitly recorded. An additional direct matrix parser/prereg comparison, recorded in matrix-parser-prereg.log, verifies unchanged default argument shape and the explicit historical args.world_details false-to-true instrument divergence.

The real cold_snap_dev runs use development seed 9002, scripted observe, advance_ticks(3), advance_ticks(3), observe, and both option settings. Captured tool ticks are 1, 4, 7, 7. The rich tick-4 response contains weather_active=true, weather_energy_drain_per_tick=0.5, movement_speed_multiplier=0.5, slowdown_ends_at_tick=6. Tick 1, before the event, and tick 7, after it, omit the active weather and route slowdown fields; no future schedule is exposed. Disabled responses omit all those added fields at every tick. All captured results fit the 6000-character limit; rich samples span 2534 to 2772 characters. See cold-rich-samples.json, cold-default-samples.json and their raw traces. Commands are recorded in cold-rich-command.json and cold-default-command.json.

fork_probe.py creates an actual rich per-agent source checkpoint and launches an otherwise matching continuation without --world-details. It exits 1 at check_resume_compatible with exactly the world_details source=true/branch=null mismatch. Commands, source log, checkpoint, and refusal log are retained. The direct compatibility probe also rejects the reverse direction.

Three actual short matrix runs use fake pricing, registration none, a local ledger, and development seeds 9001, 9003, and 9004. They settle at cost_usd=0 and action-budget censoring, not task success. The first two run terra_L0_paused. The third runs terra_E133B50_paused_peragent from the econ family. All enabled manifests and headers record world_details=true. The captured launch checks actual model tool JSON contains own position. The common invocation shape is:

```
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python tools/experiments/run_level_matrix.py --out-dir OUT --batch-id BATCH --family FAMILY --conditions CONDITION --seeds SEED --llm-provider fake --registration none --max-spend-usd 0.000001 --spend-ledger LEDGER --llm-max-steps 2 --max-attempts 1 --llm-wall-cap-seconds 60 --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --llm-world-details
```

For the econ run, FAMILY=econ, CONDITION=terra_E133B50_paused_peragent, SEED=9004, plus --architecture per-agent. Its raw trace has four actual model tool results, ticks 2/3, scientists 0/1. They measure 4251, 4254, 4258, and 4260 characters against the unchanged 6000-character limit. No sections are truncated. All retain agent, available_actions, base, sim_time, team, tick, visible_routes, and world, with seven visible world zones and seven routes. available_actions retains can_build, can_deposit, can_gather, can_move, can_process, and can_repel. Mechanics are in the system prompt under the matrix default. No structures or scenario goal rows are present in these early observations; this probe does not witness those task requirements. Exact section measurements are in matrix-econ-sections.json. The level0 samples likewise retain world/routes without truncation at 4265 to 4273 characters.

## Limits and state

The matrix parser rejects a literal --max-spend-usd 0 before launch; this is existing validation. The free probes therefore use the minimum positive review cap of 0.000001 with fake pricing and recorded zero costs. No paid calls or evaluation seeds 701 through 830 were used. Early probe-only assertions initially assumed the sim started at tick 0 and that inactive optional wire fields were present; inspection showed initial tick 1 and absent inactive fields. The assertions were corrected to the actual wire contract, and the retained probe scripts pass. An initial centralized fork attempt was correctly refused because forks require per-agent; the final probe uses per-agent and reaches the intended instrument check.

This review does not establish delivery of every rich field in every scenario or under every context size. Large or later observations can drop optional sections or exhaust the existing contract. Future weather or construction calibration must witness its required fields at the actual decision points. The supplied documentation explicitly retains that requirement, and these short interface checks do not replace it. The early supply probes do not prove mechanic information sufficiency, task success, difficulty, or a benchmark admission.

No broad Rust rebuild or full determinism replay was run because the change does not touch world mechanics. CI was still partly running when sampled; no failure was visible. pr-status.json records that sample and does not assert that the PR is ready to merge. All reviewer-created reports and explicit run outputs are under this review directory. No repository/source edits, commits, pushes, merge, or paid campaign changes were performed. The other checkout and its running scientific campaign were not changed.
