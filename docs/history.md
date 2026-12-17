# History

This repository is a filtered copy of the private development repository
`jeffreykentjr/thaw-full`. The filter removed the paper sources and their
tooling, local development configuration, private correspondence and large
media, and rewrote home paths, account identifiers and local worktree names in
the files and commit messages that remain. Run records were path-scrubbed
and each recorded sha256 of a rewritten file was recomputed, so their
`SHA256SUMS` files verify against the published bytes; `thaw-full` holds
the originals. Pull request numbers in commit subjects refer to
`thaw-full`.

The 464 commits below map each public commit to its original.

| Public | thaw-full | Date | Subject |
|---|---|---|---|
| `32979c589d42` | `344c7d90a30c` | 2026-03-22 | Phases 0-4: project skeleton, ECS types, config, thaw, ZMQ, movement |
| `d403dcabe866` | `d0e03c23ee21` | 2026-03-22 | Phase 5a: resource nodes, gathering, inventory |
| `1a63dfaa38f1` | `c16052718451` | 2026-03-22 | Phase 5b: processing, deposit, base consumption |
| `61e2a58ff438` | `42f1a5a65168` | 2026-03-22 | Phase 6: outpost subsystem failure cascades |
| `bdfe0b28d32a` | `4dace4bd1151` | 2026-03-22 | Fix red team findings: spec-compliant string formatting |
| `cce505929fe4` | `749482f3e30f` | 2026-03-22 | Phase 7: fauna system (grazers, stalkers, leviathans) |
| `f0b6dd355490` | `0bd6a16156ac` | 2026-03-22 | Phase 8: communication system |
| `a9a790a8dafb` | `773483b9e410` | 2026-03-22 | Fix 15 critical issues from red team reviews (phases 4-7) |
| `4418166cbc2e` | `7ff0591c6a69` | 2026-03-22 | Phase 9: corruption system (exposure, blending, biosphere intent) |
| `b326776fd7e3` | `39bfcdea374f` | 2026-03-22 | Fix phase 9 red team findings |
| `01f352c6b0d5` | `49178bf48db1` | 2026-03-22 | Add web platform roadmap docs (#1) |
| `ef3547059a6e` | `22f249052414` | 2026-03-22 | Phases 10+11: disaster system, building, repair, field stations |
| `6a71eaad25a5` | `423c42ca16e4` | 2026-03-22 | Phases 12+13: scoring, metrics, game modes, standard configs |
| `dd64fc8411c2` | `78ead72df6d4` | 2026-03-22 | Gitignore metrics binary |
| `3d08cd2ff299` | `4f0f5c80fc9b` | 2026-03-22 | Phase 14: documentation + phases 12-13 code on main |
| `4442a7b93932` | `8ac48e18f204` | 2026-03-22 | Fix red team findings from phases 10-13 |
| `b4b48032a780` | `ed06b249b327` | 2026-03-22 | Add GitHub Actions CI and fix all lints (#2) |
| `608098ef7f8d` | `873624b1cb44` | 2026-03-22 | Fix all moderate red team findings |
| `7ed0225e8a6f` | `bcbf80b226ba` | 2026-03-22 | Add README and fix CommRelay health in thaw-rules.json (#3) |
| `3d90b2290dd0` | `61911258f958` | 2026-03-22 | Fix README: remove hallucinated Design and License sections (#4) |
| `13500039043a` | `877c04ae176c` | 2026-03-22 | Validation suite and bug fixes (#5) |
| `adc6ccca07b6` | `7a2f6e6e0483` | 2026-03-22 | Add the cargo-husky commit hook dependency |
| `37fcc0b17c32` | `f9de0f58dea3` | 2026-03-23 | Split into Cargo workspace, add release process (#6) |
| `c8448717a83f` | `5c807ccdeabb` | 2026-03-23 | Add configurable ZMQ endpoint CLI args (#7) |
| `8d0a516e85b4` | `e596491a78d3` | 2026-03-23 | Add GitHub Actions release workflow for thaw-sim binary |
| `77ef6eb7b63c` | `3c964d51e082` | 2026-03-24 | Fix fast-forward mode and add agent readiness gate (#8) |
| `e587204e4b9e` | `9723214b9126` | 2026-03-25 | Add OpenReward environment wrapper and baseline agents (#9) |
| `48d09f71d337` | `a9b6f2f8b15b` | 2026-03-25 | Add credentials file to gitignore |
| `3004bf12711f` | `b9696d31120d` | 2026-03-25 | Add Tinker RL training section to environment card |
| `c24c10bea5f1` | `ae28df3a4c7f` | 2026-03-26 | Refresh root README and add banner image |
| `9a1baf618d66` | `1a65c8965096` | 2026-03-26 | Fix release workflow: use modern cross images for C++11 |
| `37c305061095` | `0341dc9e29d1` | 2026-03-26 | Add research motivation document |
| `0c79e607cfed` | `d486809e08f0` | 2026-03-27 | Paper experiment infrastructure and results (#10) |
| `8cfeb394c744` | `c0cf6057348d` | 2026-03-27 | Add heuristic communication and move plague timing (#11) |
| `37905716b085` | `783ae812d461` | 2026-03-29 | Paper experiment infrastructure and results (#12) |
| `7fa7c9b19612` | `d4def7c1b254` | 2026-03-31 | Add synchronous extended experiment support |
| `0fc6cfd611bc` | `eccf06affb33` | 2026-03-31 | Trigger OpenReward redeploy |
| `f26f79c163e9` | `56ea94c0fe85` | 2026-03-31 | Trigger OpenReward redeploy retry |
| `5bf5020ed931` | `34b121962735` | 2026-03-31 | Consume gather after one completed cycle (#14) |
| `70b2bade41f7` | `8b7919be5c35` | 2026-04-02 | Make all simulation systems tick-counted (remove dt-scaling) (#33) |
| `1f14461792e4` | `a1ba54df8898` | 2026-04-02 | Carry sim-0.1.1 compatibility fixes (#34) |
| `631b07454c45` | `e3e180c31f07` | 2026-04-03 | Fix simulation rule mismatches in bug bash (#36) |
| `42f47d8ad380` | `2e3060aabc60` | 2026-04-03 | Add playability feasibility analyzer (#35) |
| `ff5b4c855b04` | `c2d508d744c3` | 2026-04-03 | Fix collapse, stalker, and comm tuning (#37) |
| `55c6bec658f9` | `0b317f2e8e81` | 2026-04-05 | Add extended experiments tooling and sync validation (#38) |
| `798a129ff1a8` | `9dbf87c5efb7` | 2026-04-05 | Add sync progress heartbeats for blocking OR actions (#39) |
| `14b6275d84e6` | `f9f463c9371b` | 2026-04-07 | Ground OR observations with map geometry |
| `16aca2a1f73f` | `e659b2b35246` | 2026-04-08 | Add reproducible OR session probe |
| `654b897e59d0` | `6cd477effeef` | 2026-04-09 | Add continuous prompt-surface ablation splits |
| `9cf5e1c3067d` | `55ad09113a67` | 2026-04-10 | Add validation sync fallback and RL eval manifests |
| `662220486990` | `6c95941a3f65` | 2026-04-10 | Archive RL/sync reruns and grounded eval artifacts |
| `e69aa78c8dc9` | `b3372c29a3cb` | 2026-04-22 | Dp feasibility analyzer (#42) |
| `1cfa211cc1a1` | `56f6c08c2695` | 2026-04-24 | Warn when thaw-sim binary is older than the source tree (#117) |
| `043ccc31ca73` | `c6412dd503ac` | 2026-04-24 | Constrain tick_energy to run after tick_base (#116) |
| `b41fae754d21` | `1179b8099f72` | 2026-04-27 | Route refactor: graph-topology movement with point-zones and analyzer updates (#130) |
| `310dbb512575` | `b42cfde3fd67` | 2026-04-27 | Integrity drain overhaul + station buffer recovery (closes #114, #24) (#129) |
| `264b40494b15` | `605725c50dc2` | 2026-04-27 | Heuristic: filter depleted nodes from step 6 movement targeting (#127) (#132) |
| `154419bfd9f1` | `9ad5a38579ac` | 2026-04-27 | config_feasibility: do-nothing TTL simulator with per-subsystem depletion (#133) |
| `1359df291135` | `8d2015c7af61` | 2026-04-27 | sim: clear ActionBuffer after successful deposit/process (closes #147) (#149) |
| `4b30f97acbe3` | `1213f2da8217` | 2026-04-27 | OpenReward: sync + trim tool surface for route refactor (#146) |
| `7a1ddf24dea5` | `e83c34b142f7` | 2026-04-28 | sim: tick_compression + 6x mini configs + heuristic graph-topology (#151) |
| `b55f2b657d8a` | `7423d8e1dc5b` | 2026-04-28 | tinker: rollout self-timeout + task_spec_overrides + tick_rate in prompt (#150) |
| `9b4a31e1c29a` | `e1dcedcc4b6b` | 2026-04-28 | sim: f32 tick_rate (sub-Hz support) + cookbook upload merged task_spec (#152) |
| `d7d3e498d49a` | `0f59cfbb34ea` | 2026-04-28 | OpenReward: cleanup pass on LLM-facing surface from observed-run feedback (#153) |
| `b87e3e5794f0` | `ca40fe01a809` | 2026-04-28 | sim+or: endurance-win on max_ticks + survival-graded terminal reward (#154) |
| `c6cc8f4a00bf` | `8e227d8265c4` | 2026-04-28 | openreward: redesign step + terminal rewards (#156) |
| `f12d699c3c8b` | `ac219c763aa5` | 2026-04-29 | sim+or: drop XY from LLM surface, surface thaw + node directory, fix gather error (#158) |
| `7fbd34de8093` | `8bfcd24b3a9f` | 2026-04-29 | openreward/reward: action-failure penalty fires only on transitions (#157) |
| `e67a35e8b4fa` | `3d8e3fb978e6` | 2026-04-29 | reward: per-event breakdown + cross-agent credit re-routing (#159) |
| `436a2d12a686` | `438b8c61ff5b` | 2026-04-29 | sim: fix sub-Hz realtime pacing (closes #162) + cargo fmt simulation.rs (#164) |
| `c7124bdc8a09` | `22dcd93c0f04` | 2026-04-29 | experiments: unified sweep tooling (session-stamped names + in-repo logs) (#167) |
| `b41e49973b8d` | `9149ffc282d6` | 2026-04-30 | tinker: off-by-one fix + per-turn diagnostics + watchdogs (#168) |
| `c8ef921611e7` | `02c2f652e42a` | 2026-05-01 | docs: post-PR-168 run inventory + per-turn sim-state evidence (#170) |
| `9fbcc8601a74` | `5236d0d4122a` | 2026-05-01 | Emit per-event rewards at dispatch (fix process credit loss) (#174) |
| `64b13c6dc472` | `8af34dd40f70` | 2026-05-01 | Tune training: γ=0, cispo, revert noop alias, sharpen ACTIONS prompt (#176) |
| `03cc31a38fc6` | `d4ca325f916c` | 2026-05-03 | baselines: K-tick action-interval ablation + jitter + sweep harness (#175) |
| `cb93639a39d3` | `5be2b9278f20` | 2026-05-04 | Robustness: Tinker 402 backoff + OR agent_id ValueError → tool-error (#180) |
| `38a4ee5e2a2d` | `b69e1f227a4b` | 2026-07-26 | Add NeurIPS rebuttal evidence and responses |
| `c4a4cb03a928` | `0e2636d968f7` | 2026-07-26 | Archive frontier experiment logs |
| `97c6bed6c8cd` | `eb8ea51068c3` | 2026-07-26 | Preregister rebuttal follow-up experiments |
| `6c0105f310cc` | `ad3c44a25181` | 2026-07-26 | Tighten rebuttal protocol after red team |
| `e523a506a0e4` | `4be4d617bff7` | 2026-07-26 | Resolve second protocol red team findings |
| `e117618adea6` | `c7b1ab93e176` | 2026-07-26 | Close protocol edge cases from red team |
| `b7d889aed983` | `7c58a3f68b58` | 2026-07-26 | Finalize rebuttal protocol audit definitions |
| `5c7c11717d48` | `5492cdfe7cae` | 2026-07-26 | Add planner-guided real-latency controller |
| `51d427793de6` | `e95bd71cc1a0` | 2026-07-26 | Harden guided controller after red team |
| `4d5780019d11` | `754a9baac2cf` | 2026-07-26 | Close guided controller red-team failures |
| `dc03139af024` | `eccfce5fbc92` | 2026-07-26 | Make guided evidence runs fail closed |
| `e883519da442` | `a3c8eb79109e` | 2026-07-26 | Freeze guided attempt provenance before execution |
| `95f9471f836c` | `4a3ef8820063` | 2026-07-26 | Close guided resume and parsing edge cases |
| `a5e47821aaea` | `d579cfe1fdb9` | 2026-07-26 | Make guided cleanup resilient to repeated signals |
| `6d4567bab817` | `bafd678ee8ef` | 2026-07-26 | Serialize guided phases and freeze extensions |
| `6ab249b3f575` | `1b6dfba3c051` | 2026-07-26 | Retain guided smoke as paused seed zero |
| `658889ad7400` | `59aee94cce0d` | 2026-07-26 | Record winning paused guided smoke |
| `02ce4305089a` | `d5b9d4d82f05` | 2026-07-26 | Include guided smoke execution log |
| `4ad3b8745109` | `70c68d737ea5` | 2026-07-26 | Restore guided smoke JSONL packaging |
| `64dd6e834b33` | `1cd0835b170e` | 2026-07-26 | Record guided cadence pilot boundary |
| `03be54bcad2d` | `f995d76ca5c6` | 2026-07-26 | Record held-out guided cadence confirmation |
| `01ab97782643` | `6c92c7a0fc62` | 2026-07-26 | Record guided paused controls |
| `a2c57a8b8ed7` | `0e0dcdefc176` | 2026-07-26 | Harden fresh frontier evidence runner |
| `b4e5aa0bbab7` | `917cd32edec3` | 2026-07-26 | Close frontier evidence integrity gaps |
| `20803751fd3c` | `50fd6d74d1de` | 2026-07-27 | Add preregistered factorial configurations |
| `c8b6fef6b1de` | `c846955ad094` | 2026-07-27 | Close frontier round five integrity gaps |
| `790549ba4706` | `0628c321b61d` | 2026-07-27 | Harden evidence analysis and prepare follow-up audits |
| `599a740af822` | `b445956a875e` | 2026-07-27 | Close frontier round seven integrity gaps |
| `5c5ce281454f` | `725292eb65a9` | 2026-07-27 | Verify recovered process groups exit |
| `e67e851e367a` | `31a79b385122` | 2026-07-27 | Record Terra continuous frontier cell |
| `7c256bc46350` | `6d6a8d0ba510` | 2026-07-27 | Persist Terra continuous execution logs |
| `85b1ba6edc1f` | `8294e59d4e55` | 2026-07-27 | Record Terra paused frontier control |
| `bb5a2f7bfe75` | `0025ed1d2c6e` | 2026-07-27 | Record Luna continuous frontier cell |
| `32555b101850` | `5c1ea3e6d9a7` | 2026-07-27 | Record Qwen-4B continuous frontier cell |
| `d5533a4473f5` | `d2961c5a4075` | 2026-07-27 | Record complete factorial evidence |
| `ae938e12e2a7` | `6f69bb56288d` | 2026-07-27 | Regenerate systematic rebuttal evidence |
| `0e927961ea46` | `cf8fa782cd87` | 2026-07-27 | Complete systematic trajectory audit |
| `b7fd9b65cce2` | `60e3eb2428a4` | 2026-07-27 | Repair rebuttal evidence pipeline and blinded sample |
| `037332b4ff76` | `8b94d5e6107c` | 2026-07-27 | Remove stale paths from evidence summary |
| `fff17bd89b67` | `068792f349e2` | 2026-07-27 | Add provenance-bound blinded reliability audit |
| `40795221762f` | `84a0aa77eae1` | 2026-07-27 | Resolve final claims red-team findings |
| `d8c28ebbfe55` | `aecd717ad773` | 2026-07-27 | Correct trajectory rater provenance |
| `ec0022a0fbdf` | `674f6373f207` | 2026-08-17 | Add reliable final-score fetch and deterministic action-system ordering |
| `9262961a669d` | `1bbc8b0ca13f` | 2026-08-17 | baselines: instrument latency gate cadence, add scripted terminal reward, derive LLM durations |
| `303d33250409` | `65d9105f816f` | 2026-08-17 | openreward: reliable terminal fetch, interrupt penalty, reward unification, buffer-gated prompts, poll-timeout fix |
| `ff641c6b7697` | `21e120a6e2d1` | 2026-08-17 | ci: run Python test suite; add remediation and workstream handoff docs |
| `af891f9ed02c` | `c77f5bdf6b5a` | 2026-08-17 | openreward: reliable episode-end detection for scripted synchronous runs |
| `db5ad6ec23ca` | `663a699332af` | 2026-08-18 | sim: re-publish terminal score during manual-step exit grace (#181 hardening) |
| `08b000ea9bca` | `38e6bdec28f4` | 2026-08-18 | baselines: commit-window heuristic variant (--commit-window, B2) |
| `156f53071430` | `63a0d5dfcf31` | 2026-08-18 | docs: workstream B/C/D handoff plans; add one-command quickstart |
| `d1ef526178a4` | `ff755eb3d4ec` | 2026-08-18 | openreward: drop vestigial _authoritative_terminal stash |
| `e60b61e5d935` | `170a94f88da2` | 2026-08-18 | merge: rebuttal runners + Bedrock adapter into A-fixed instrument |
| `3b0968a2b636` | `b4f5ee9cfc5b` | 2026-08-18 | B3 harness + repro fixes: cv=0 single-seed, action logs, commit-window arm, honest analysis |
| `05a43398e674` | `70bf96f7988e` | 2026-08-18 | B6: delta-report generator comparing fixed sweep vs contaminated baseline |
| `1e2870ac567d` | `a644b1dd586e` | 2026-08-18 | B6: fixed-harness delta report + regenerated scripted evidence |
| `90769a62924c` | `8186d39edf39` | 2026-08-18 | B7 (#200): commit ablation configs as real files; stop runtime materialize-and-delete |
| `19a68cb20084` | `7e52263f1886` | 2026-08-18 | B6: correct full-horizon mislabel count to near-horizon (67), reconcile with #181 |
| `4ce8de012871` | `2d0bb593a032` | 2026-08-18 | factorial: drop inert graph factor, add jitter error term (#191) |
| `e7ebdb7e63df` | `468b1c821927` | 2026-08-18 | factorial: pin reward_attribution to the current +terminal tag (#191) |
| `307926c40dd1` | `8ff972c7ac46` | 2026-08-18 | factorial: correct K=0 determinism wording after v2 run (#191) |
| `66a5aeb6eb4d` | `eb4677b9a215` | 2026-08-18 | B4 (#191): commit redesigned factorial records (v2) |
| `2025557ce555` | `5f321399b1f4` | 2026-08-18 | Add Bedrock frontier-band harness for Workstream C1 |
| `06bd78ff3f22` | `06be3b41bc63` | 2026-08-18 | chore: gitignore local run artifacts (r7 data, per-run actions/attempts/logs, frontier_band output) |
| `583047468805` | `000243ad0954` | 2026-08-18 | chore: gitignore frontier band dry-cell output dirs |
| `f01e9b45be2a` | `24013b22b48c` | 2026-08-18 | C1/C4: preregister frontier-band estimand (win-rate over valid runs; provider_failure excluded from denominator; fixed knobs) |
| `289ec6b261db` | `c6efcd7c0dde` | 2026-08-18 | C1: frontier band results + D1 overlay data (Terra/Luna 16-40Hz, n=10) |
| `c48ca895a2ff` | `55d94b93bede` | 2026-08-18 | chore: gitignore C2/C3 band output dirs |
| `d1beb8806499` | `ef9a259a64ff` | 2026-08-18 | frontier band: paused (C2) and injected-latency (C3) arms + deposits metric |
| `c936dc5ee1cf` | `1d8ee3c612c8` | 2026-08-18 | C5: record judge provenance in rater metadata (#198) |
| `c4c05d60c63d` | `7625d82dfceb` | 2026-08-18 | C2/C3: matched paused-vs-continuous + latency-injection results |
| `138ed0f8968e` | `9ecae4fdbadf` | 2026-08-18 | records: consolidated rescue summary + C-arm red-team calibration |
| `1b937a01c886` | `ee95c5384ccb` | 2026-08-18 | E1: archive post_retune_r7 via git-lfs (252 files, 311MB) + SHA256SUMS manifest |
| `9128069aa91a` | `bbd2fcfcdf66` | 2026-08-27 | Merge paper-docs-combined into main (paper work + ICLR revision plan) (#16) |
| `1e6ac61922eb` | `877d3dca136a` | 2026-08-27 | Soundness bug bash: fix everything that could invalidate experimentation (#205) |
| `17ee887d7970` | `52f29837a5ea` | 2026-08-27 | protocol: bump to 0.4.0 for the additive interrupted_prior field (#182) |
| `1d39cdaa0d17` | `c0a42a257b21` | 2026-08-27 | Phase 1 experiment design: DoE declaration + certified level configs (S1+S2) (#213) |
| `be3e822a6037` | `581ed577ce06` | 2026-08-27 | Phase 1 harness: JSON observation, LLM cadence, campaign runner, survival analysis (S3-S6) (#214) |
| `1c11530fb08b` | `a3f3423f8f39` | 2026-08-28 | Phase 1: fix the two pilot blockers (heuristic-at-K1, DP-roofline-under-K) (#215) |
| `f1a421ba1894` | `eff0ef05c014` | 2026-08-28 | Phase 1 pilots + first campaign: P1 calibration, run, and honest results (#216) |
| `744ea837f31a` | `631f2909d2c1` | 2026-08-28 | Phase 1 follow-up: cadence-floor fix confirmed (fair LLM capability test) (#217) |
| `7c1d67fa54d1` | `c35a7cb908fd` | 2026-08-28 | Phase 1 trust review: mid-experiment red team, DoE-review response, corrected specs (#221) |
| `7dc0f1406ef3` | `c0a30cbd674f` | 2026-08-28 | Phase 2: cadence-fair capability campaign (Terra holds L0-fast, Luna does not) (#223) |
| `601799f1acda` | `2f6097c9b787` | 2026-08-28 | tools: automatic S3 preservation of experiment out-dirs (#224) |
| `c880197df864` | `590715d39b9c` | 2026-08-28 | docs: phase-3 direction; reframe the ladder, guard against regression (#225) |
| `431f40c8534e` | `3096f8563817` | 2026-08-28 | Phase 3 R0: behavioral readouts on phase-2 traces (diagnostic thesis validated) (#226) |
| `bd901f69c7b2` | `843b7da7f446` | 2026-08-28 | Phase 3 R1: recalibrate the economy level (L1-fast to lambda 1.20) (#227) |
| `a91c340c98df` | `1902100310e2` | 2026-08-28 | Phase 3 R2 foundation: heuristic-v2 lane-assignment baseline + specialization design study (#231) |
| `a63c6eb166fb` | `1259d1736b6c` | 2026-08-28 | Phase 3 R2: certified specialization config (spec_6x_fast) + cadence-pressure crossover finding (#238) |
| `3b33d1844799` | `9a08e663dbe9` | 2026-08-28 | R2: division-of-labor readout (the specialization instrument) (#239) |
| `aacb7c8209ba` | `9b1da0220bea` | 2026-08-28 | R3: certified non-stationarity config (nonstat_6x_fast, depletion mechanism) (#240) |
| `2bd2817f70e6` | `84b86e64509c` | 2026-08-28 | R4: certified scale measurement axis (scale4_6x_fast, 4 agents) (#242) |
| `3fca5d363757` | `44a9361f5cc4` | 2026-08-28 | phase 3: wire axis families into the runner + LLM confirmation runbook (#244) |
| `3d197a5f1370` | `98e05d51f85d` | 2026-08-28 | R2: full specialization crossover curve across the cadence axis (#246) |
| `fdc86fef31a8` | `5791a64f3ef1` | 2026-08-28 | R1: full recalibrated-L1 baseline gradient across cadence (#248) |
| `6896d2bbdf7d` | `2fea83d68ad1` | 2026-08-29 | R1: full LLM confirmation on recalibrated L1 (lambda 1.20) (#254) |
| `80495649c27d` | `be8dec24a15c` | 2026-08-29 | R2: full LLM confirmation on specialization (spec_6x_fast) (#255) |
| `6a34c4b89301` | `cd090f4dcebb` | 2026-08-29 | R3: full LLM confirmation on non-stationarity (nonstat_6x_fast) (#256) |
| `1bbc5813e780` | `4e13abb6d371` | 2026-08-29 | R4: full LLM confirmation on scale-as-measurement (scale4_6x_fast) (#257) |
| `a4af2e98e7f2` | `1bf04f4d7d7c` | 2026-08-29 | phase3: mark the plan COMPLETE (all four LLM confirmations merged) (#258) |
| `dcc2803b3b68` | `a128a0936258` | 2026-08-29 | Fix paused concurrency and move completion timing (#259) |
| `e4f66e9a8095` | `b8638552cb1f` | 2026-08-29 | Make 1x physics and exhaustive schedules authoritative (#260) |
| `be2ac158b6a6` | `ce4f56241f1a` | 2026-08-29 | Prepare long-running corrected campaigns (#261) |
| `9f2ca23e4803` | `fe4d2cba134d` | 2026-08-29 | Add authoritative 1x phase-three axes (#262) |
| `ec4d27c29eeb` | `f9e4acecbdae` | 2026-08-29 | Allow analysis across split run strata (#263) |
| `02ae90fbd537` | `d303f9da74d9` | 2026-08-29 | Update analysis language for latency replay (#264) |
| `7b7001bb90ba` | `215b8950bb7a` | 2026-08-29 | Publish corrected 1x scripted evidence (#265) |
| `4d79dc89f57f` | `5b53893ffeba` | 2026-08-29 | Add specialization lane-assignment baseline (#266) |
| `6695558662d0` | `e3849176f1e0` | 2026-08-29 | Publish corrected phase-three scripted evidence (#267) |
| `852ee265afd3` | `465d094fb4b5` | 2026-08-30 | Publish corrected 1x LLM evidence (#268) |
| `1aa5ae8bc2ef` | `fa272d4b84da` | 2026-08-30 | Document corrected campaign findings (#269) |
| `775adb0eea07` | `6e71c5b46ebe` | 2026-08-31 | Fix LLM harness integrity and censored evidence (#274) |
| `11a8ab0d95c9` | `f1978b8c3b97` | 2026-09-03 | Log every scripted dispatch, with node quantities and full agent state (#280) |
| `a72060d175d1` | `736eed7718f1` | 2026-09-19 | Bring the ICLR 2027 paper and tooling to main (#286) |
| `63de7ef9b010` | `5326a31e6160` | 2026-09-23 | Add Jev as a fast typed-judgment Thaw controller (#287) |
| `ca75907ff683` | `f3e3c3bc5b7c` | 2026-10-01 | Integrate the Thaw reboot into main |
| `4767dc88651f` | `119906c70fd4` | 2026-10-01 | Fix authored interaction mapping and prove the combined mission plays (#621) |
| `4d7095c69476` | `78a50b0447a9` | 2026-10-02 | Prove the forager example reaches its configured population cap (#622) |
| `b65ab58a33df` | `196e4f97e9c4` | 2026-10-02 | Make weather effects and generated research easier to discover (#620) |
| `edb9781f087e` | `ca0ade9c075c` | 2026-10-02 | Let player controls start world events (#623) |
| `f863da524870` | `d6235e42681b` | 2026-10-02 | Add event-driven local thaw surges (#624) |
| `1beb1810824b` | `59541daedcf4` | 2026-10-02 | Let Lua rules adjust local thaw (#625) |
| `d0c3c1fb12f2` | `20e0badfa728` | 2026-10-02 | Let Lua rules respond to player controls (#626) |
| `796b9de1c680` | `8335a6d0b4f4` | 2026-10-02 | Add Lua-only player interaction triggers (#627) |
| `8332bb9b4165` | `425c3631a2c5` | 2026-10-02 | Let players trigger custom resource discovery |
| `3b61c52908bf` | `ea1af19010cd` | 2026-10-02 | Allow research as an alternate scenario goal (#629) |
| `e2a43dc5f657` | `25be8e3fbbba` | 2026-10-02 | Let research improve raw resource gathering (#630) |
| `ee3c79a12a90` | `0ad7afc94fda` | 2026-10-02 | Unlock authored controls through research (#631) |
| `03156f2a6a32` | `3cbe5342ece0` | 2026-10-02 | Let research improve recovery of selected resources |
| `2e92ae44551a` | `bf54abfbb4a7` | 2026-10-02 | Let scheduled weather change local thaw |
| `923d32686817` | `ef974b6fd0b2` | 2026-10-02 | Add win checks for custom delivery missions (#634) |
| `95495b09fd3c` | `43a8e1c7ea9e` | 2026-10-02 | Prove custom gameplay examples can be won |
| `70730bfb80ef` | `2a5cedcc155a` | 2026-10-02 | Add shared calendars for seasonal growth |
| `67b09eb658cb` | `b5734b0ab528` | 2026-10-02 | Make resource spread follow shared seasons (#637) |
| `d281dfe318e7` | `a6410dee3558` | 2026-10-02 | Let research choices shape colony spread (#638) |
| `7f6fe370e1aa` | `1d7548679f9c` | 2026-10-02 | Publish the announce trailer lore in the world bible (#640) |
| `7b88aef806dc` | `e3da1b19aa8a` | 2026-10-02 | Ease the crew spread, fade out a repelled leviathan, and lift the creatures (#641) |
| `7abfa959b7a4` | `6f64d7fcdc87` | 2026-10-02 | Tidy status and tracking after the reboot merge (#643) |
| `e528bf3424d6` | `2af77f51eac3` | 2026-10-02 | arXiv draft: cite tau2-bench in related work (#642) |
| `2c099e669d6f` | `451cd9436526` | 2026-10-03 | First-person seat camera for play and pixel datasets (#644) |
| `17ed780b6353` | `103a4a1b6546` | 2026-10-03 | Fix the OpenReward image build: copy thaw-bridge and use Rust 1.99 (#646) |
| `dbfb497c70d7` | `945d599f0920` | 2026-10-03 | arXiv draft: the egocentric view and its datasets (#645) |
| `0a0939acb885` | `be90ffb9585a` | 2026-10-03 | Connect crew play to generated worlds and reusable presentation (#647) |
| `6b3275e08ca8` | `b04a20fa864b` | 2026-10-04 | Make crew work discoverable and broaden actual-input selfplay (#648) |
| `7e34d9717a16` | `8b83bd6e0a2b` | 2026-10-04 | Make crew portraits selectable and show readable work progress (#649) |
| `97f4dd956f9c` | `ad62fde0c229` | 2026-10-04 | Give offline material authors UV coverage and geometry budgets (#650) |
| `1347f3dd6874` | `d2763aeaeaf5` | 2026-10-04 | Reject failed and stale visual review captures (#651) |
| `dd8378cd4f87` | `10a3fdea068c` | 2026-10-04 | Keep notices and sound controls clear of mission information (#652) |
| `328c6b28ecf3` | `172faad7725b` | 2026-10-04 | Preserve continuous source charts in offline material bakes (#654) |
| `1feaee23be67` | `938a393d59b0` | 2026-10-04 | Add a research-funded expedition into the living basin (#653) |
| `5a9518b2204f` | `5800863cb162` | 2026-10-04 | Match scientist walk cadence to recorded travel (#655) |
| `ca9f2e5b9af8` | `c7ded2070366` | 2026-10-04 | Keep helmet work clear of the central scene (#658) |
| `bd5dc596949a` | `3ccd06db31a3` | 2026-10-04 | Render authored species and add a shared-stock colony mission (#656) |
| `97affe70e800` | `25bef6172b30` | 2026-10-04 | Ground generated formations and share terrain materials (#660) |
| `fc7da274f3a6` | `2346f4b1bfe4` | 2026-10-04 | Select showcase missions and verify complete presentation captures (#661) |
| `6d9c313744f4` | `9c5677b0bfe9` | 2026-10-04 | Ease helmet pitch when observed work changes (#659) |
| `97bf8ef3b913` | `a4988c3c0832` | 2026-10-04 | Connect observed animal positions to human-seat rendering (#657) |
| `f65247e3dea1` | `cedeeda86afb` | 2026-10-04 | Add independent scripted companions for a local single human seat (#662) |
| `4d0d182606e1` | `80d9715b0369` | 2026-10-04 | Verify actual browser audio output and restart it after reconnect (#664) |
| `54bfdde5421b` | `9866ebf070d3` | 2026-10-04 | Keep showcase missions staffed and show recorded field work (#665) |
| `3fad54c98515` | `fd962e744c50` | 2026-10-04 | Keep local work visible on small human-seat maps (#666) |
| `7e95b5ed91d0` | `e797fa0852b2` | 2026-10-04 | Stage offline quadruped rigging and named animal clips (#663) |
| `82ed3145cef8` | `b93afb92aa88` | 2026-10-04 | Repair Start input, browser audio scheduling and compact HUD spacing (#667) |
| `c0a9d46e2338` | `e436be7821a7` | 2026-10-04 | Author textured close-view field equipment offline (#668) |
| `6cb4b29fbea8` | `07eee2598208` | 2026-10-04 | Keep observed events for live quake and creature feedback (#669) |
| `d6ed168f4e9e` | `96549d1d9f4c` | 2026-10-04 | Keep delivery visible after processing completion (#670) |
| `c3bb9e276151` | `67852d1bf8fb` | 2026-10-04 | Keep player controls clear and show witnessed fauna departures (#672) |
| `141abfad82b6` | `2fddf7761cd4` | 2026-10-04 | Ease scientist motion on a body path with turn lead and arm reach (#673) |
| `609e0ff1d3e9` | `bdfce372f985` | 2026-10-04 | Measure motion against main's baseline and a reference bar (#676) |
| `daec887ffcbe` | `9110d043ca16` | 2026-10-04 | Add retargeted library clips and a tick-driven clip state machine for scientists (#674) |
| `726d9bc41395` | `5ef28e0b3aba` | 2026-10-04 | Give first person a settled near field and keep the eye clear of actors and structures (#675) |
| `94bcc01caad1` | `61816727b008` | 2026-10-04 | Hear first person from the eye with distance filtering, per-bus reverb and positional radio (#679) |
| `243d49b4879a` | `129fda94f796` | 2026-10-04 | Draw the first-person sky with Bevy's atmosphere and add SSAO and contact shadows per tier (#678) |
| `354fb1b9e2c4` | `948d6cb30d9d` | 2026-10-05 | Caption each scientist's work and draw first-person message ribbons (#677) |
| `814ba5c35b0b` | `16df6ca793b5` | 2026-10-05 | Record the motion baseline on current main (#680) |
| `f1e841b74926` | `032b64505d91` | 2026-10-05 | Refresh the arXiv viewer screenshots from the current build (#682) |
| `cab286403a9f` | `07c12908f81d` | 2026-10-05 | Leave default forager and seed-cargo fields out of fauna snapshots (#681) |
| `5d581ebabce7` | `8cad168846b0` | 2026-10-05 | Survey the engine gap and the Bevy crates that close it (#671) |
| `fb4cb94f9345` | `dae956132ad1` | 2026-10-05 | Add a ping vocabulary shared by humans and LLM agents (#685) |
| `fda5c5aa3bb0` | `73db91b07c86` | 2026-10-05 | Ease first-person turns and stop the eye from jumping (#683) |
| `a8312b82fe67` | `5afba04ca935` | 2026-10-05 | Add presentation physics: quake rubble, cargo sway and repel recoil (#687) |
| `03212b676bbb` | `70469a3dd6cc` | 2026-10-05 | Reach the glove to the station door, aim the gather, and curl the fingers in first person (#688) |
| `9efa87143d47` | `e5934a929507` | 2026-10-05 | Keep scientists and creatures from passing through each other (#686) |
| `3f7fb392afd7` | `b2d7b00b65f9` | 2026-10-05 | Reject incomplete captures and compare decoded PNG pixels (#690) |
| `ce13c9a7c007` | `66ec1be66f02` | 2026-10-05 | Ease first-person terrain height and repel acquisition (#694) |
| `4be5e3d5c9a9` | `5a392f8e172f` | 2026-10-05 | Reject missing motion evidence and measure rendered contact (#692) |
| `adf50af25984` | `29d37c2ce2c8` | 2026-10-05 | Keep hidden radio mesh buffers valid (#698) |
| `4adf926d5df6` | `5d72808cc3dc` | 2026-10-05 | Add human seat ping controls and receipt feedback (#693) |
| `fcfaedd86fc5` | `b8b31d376934` | 2026-10-05 | Keep world labels on a consistent frame (#701) |
| `ef67c913d532` | `248c42964e5a` | 2026-10-05 | Share authored resource contacts and show observed processing results (#697) |
| `815f0205f013` | `444421d4a2a0` | 2026-10-05 | Fix paused browser capture shader noise (#702) |
| `4e7991f4de74` | `e4e93699b28d` | 2026-10-06 | Author close-view equipment from a shared offline recipe (#704) |
| `6ef98330f3a8` | `5d5a6ffc82e1` | 2026-10-06 | Keep scientist role equipment in authored space (#707) |
| `8b187e5e8cf3` | `80a97b95b5c8` | 2026-10-06 | Evaluate physical equipment surfaces offline (#708) |
| `f6d2ddd9bf46` | `5fc8b4764e82` | 2026-10-06 | Update gameplay visual inventory and capture guidance (#705) |
| `9a3632f6057f` | `88ab308f3dd2` | 2026-10-06 | Fail incomplete native screenshots without saving an image (#714) |
| `53e046d3e0b4` | `25f803a402cf` | 2026-10-06 | Add spatial growth surfaces to crystal dressing (#713) |
| `2867a982511e` | `957425c5d0a2` | 2026-10-06 | Check captured camera paths against static scene geometry (#715) |
| `32e6a6e19ddc` | `8d5c8b1f3d68` | 2026-10-06 | Isolate offline recovery tests from host process state (#716) |
| `52d6cf96e292` | `0e241730df33` | 2026-10-06 | Smooth scientist walking samples at the station (#718) |
| `658d9420bcc0` | `d9bf34ba6115` | 2026-10-06 | Scroll clipped crew cards during browser self-play (#719) |
| `d5d8720f12dd` | `2ada3fad1b51` | 2026-10-07 | Set a coherent scene and equipment production course (#723) |
| `00e79377d1c3` | `ad93f4bb515c` | 2026-10-07 | Bound CI package mirror stalls and reject incomplete indexes (#727) |
| `528788415dc6` | `8445a86715f4` | 2026-10-07 | Author a compatible sample vessel and matching station interface in the field-kit family (#726) |
| `11d4fecdeab6` | `bfa3fa855226` | 2026-10-07 | Resume recovered presentation work and provision browser capture tests (#732) |
| `df87c5952abd` | `13bc4f7d1269` | 2026-10-08 | Stage original material contact sounds for offline listening (#733) |
| `0d43c93a25d1` | `fcbc6778fb4c` | 2026-10-08 | Update restart tracking with reviewed source, failed captures and owned repairs (#738) |
| `be9770ca4250` | `3b910bf33882` | 2026-10-08 | Repair browser capture event traffic and actual recorder viewport (#740) |
| `ca52220c6ae0` | `89b790792f9e` | 2026-10-08 | Bind browser capture owners to the actual launcher entry module (#742) |
| `2fc3d1b6018e` | `73e40186c1b7` | 2026-10-08 | Keep recorded browser audio on a contiguous sample clock (#743) |
| `830706bf3ba4` | `16e7a656fc14` | 2026-10-08 | Capture candidate presentation packs through actual consumed inputs (#739) |
| `2a7711f9c657` | `68cbcc03218d` | 2026-10-08 | Keep replay identity after a refused model (#744) |
| `b611aef19b24` | `5c1835b5d538` | 2026-10-08 | Skip optional CI package recommendations (#745) |
| `7dbaf25707cf` | `5b93092ee096` | 2026-10-08 | Add optional station service panel consumer (#741) |
| `55f7c292e490` | `3863995093d2` | 2026-10-08 | Keep raw browser recording clocks alive through source absence (#747) |
| `b8d6b2d18d9f` | `e6d93e2ce409` | 2026-10-08 | Stage station service hardware for consumed input captures (#750) |
| `0d3a85a14217` | `af9b4b582d6f` | 2026-10-08 | Update recovery milestones and held presentation gates (#752) |
| `acc209bdc6d3` | `51fd540780f0` | 2026-10-08 | Check loaded rigid tool reach from the actual grip (#753) |
| `7ccca3b90dec` | `f1663324b17a` | 2026-10-08 | Observe expired browser audio buffer scheduling (#754) |
| `8883be4480c7` | `3f0c65c7bcd1` | 2026-10-08 | Record blocked rendering attempts and shared contact repair (#757) |
| `06c4b30ee9ab` | `ee48658361e6` | 2026-10-08 | Stage candidate structure states through capture inputs (#759) |
| `7808311e9e5a` | `9bf32fb2dcd6` | 2026-10-08 | Keep tested presentation checkpoints and remaining world work owned (#758) |
| `486c66c39663` | `f146a49f169e` | 2026-10-08 | Consume observed structure scenes and scope capture readiness (#760) |
| `adbe85edd867` | `a9d4ba263265` | 2026-10-08 | Exercise radio signals with an explicit creator config (#761) |
| `b07cec5ebb8f` | `2cba2e03583f` | 2026-10-08 | Honor browser replay starting ticks (#762) |
| `31e827ccec7b` | `9b656e678609` | 2026-10-08 | Author optional attached colony support parts (#764) |
| `608e02fc7e4a` | `f2828508b7fb` | 2026-10-08 | Author an optional adult colony within the existing budget (#766) |
| `e7c0084343ea` | `3b836535edbb` | 2026-10-08 | Connect actual scene readiness to live player input captures (#765) |
| `f874ccf7eea7` | `d7beac586be2` | 2026-10-08 | Reconcile merged presentation work and verified cleanup (#768) |
| `4ec9dc930124` | `592bc7dec5ec` | 2026-10-08 | Refresh presentation progress from renewed runtime evidence (#771) |
| `db9685b46da8` | `bf9ce8619134` | 2026-10-08 | Update presentation repairs and remaining runtime gates (#772) |
| `dd2b0eb77796` | `b91760f1a836` | 2026-10-09 | Record the inspection milestone and staged engine migration (#773) |
| `426fc065b0c2` | `f8465ec0e543` | 2026-10-09 | Compose the Bevy 0.19 presentation inspection reference (#774) |
| `3725ffa0deee` | `2e2cef234d70` | 2026-10-09 | Assemble an offline human inspection package with explicit pending material (#775) |
| `b68fea6a1b2e` | `68b87905e466` | 2026-10-09 | Check current frame readiness before queuing native screenshots (#776) |
| `f7443d4ad931` | `38acaa01afd4` | 2026-10-09 | Start confinement checks before supply travel in selfplay (#777) |
| `80c979bc9e47` | `60eec6e92123` | 2026-10-09 | Record the inspection reference and presentation follow-ups (#778) |
| `7589edbb7a8a` | `74be938f44b5` | 2026-10-09 | Apply owner review to presentation production priorities (#781) |
| `dbdcd7fd0d6d` | `a6e36435ec1f` | 2026-10-09 | Author a spacious camp and three optional world prototypes (#782) |
| `02f6b3007163` | `84feeb3f56c0` | 2026-10-10 | Add optional physical machinery and leviathan sound candidate (#783) |
| `a6b506dd0c47` | `60ea445a6daf` | 2026-10-10 | Author distinct routes for spacious world prototypes (#785) |
| `ad577e19034a` | `ca24026058f9` | 2026-10-10 | Exercise explicit creator worlds through existing real-input schedules (#787) |
| `07aaba156bbb` | `db5f293b52aa` | 2026-10-10 | Validate actual exported colony supports before placement (#789) |
| `3446406cb194` | `f1040450e713` | 2026-10-10 | Diagnose loaded whole scientist and mounted tool poses (#788) |
| `1b879d266e32` | `5aed45fb9b11` | 2026-10-10 | Author distinct spacious station compositions and rear service approaches (#790) |
| `33e7ab84d2f4` | `cb063a2043b6` | 2026-10-10 | Add optional station construction surfaces (#791) |
| `52286c2d21ac` | `27cc8f3e137f` | 2026-10-10 | Author optional closed scientist garment surfaces (#792) |
| `77c4321e9741` | `ee8d2d1acfe1` | 2026-10-10 | Diagnose suit skin folds at explicit loaded poses (#793) |
| `76176c1bee1d` | `470d22135e23` | 2026-10-10 | Load optional spacious station with measured crew work bays (#784) |
| `84b6f10a7add` | `3ad1ec8c5573` | 2026-10-10 | Support optional station pads on installed primary terrain (#795) |
| `28f7dc4f4931` | `f86a0c07f409` | 2026-10-10 | Finish construction surfaces on optional station consoles (#796) |
| `e8e299a32ef5` | `129d976dcc24` | 2026-10-10 | Refresh presentation milestones and remaining owned work (#798) |
| `2bc7d7ce9891` | `adcf210b9f46` | 2026-10-10 | Verify supply completion when public refresh skips depositing (#799) |
| `39e17b586460` | `8e1a3653a468` | 2026-10-10 | Check preserved optional bodies and actual recorded work phases (#797) |
| `bcbfd5a4a9e2` | `afabcd115c91` | 2026-10-10 | Offer an optional whole-crew field demonstration (#802) |
| `b3f226d9d0bd` | `7935b04aca25` | 2026-10-11 | Add optional stable station approach aprons (#804) |
| `2124d51123f4` | `0651cf763670` | 2026-10-11 | Author optional raised consoles with connected textured supports (#805) |
| `f95d1ba4b2f2` | `4e241756dc7a` | 2026-10-11 | Finish optional habitat paint and opaque station doors (#806) |
| `c5c59cb4587f` | `e4fc6ace7fc7` | 2026-10-11 | Author optional formed habitat panels and service equipment (#807) |
| `57cfad8fee10` | `afbf9e2760a9` | 2026-10-11 | Refine optional station field hardware coatings (#808) |
| `a4d6be7e7454` | `5a3b6d87fcda` | 2026-10-11 | Stage an optional grazer tissue color and roughness finish (#809) |
| `eae7c193aac4` | `de2360e0decc` | 2026-10-13 | Port the headless simulator to Bevy 0.20 (#780) |
| `7da77631b0e3` | `6ad78e0e0761` | 2026-10-31 | Document runs behind the arXiv evaluation (#824) |
| `de9fba785248` | `9a7819829706` | 2026-10-31 | Repair arXiv reproduction and prioritize headless validation (#825) |
| `4661437e7867` | `594566989016` | 2026-10-31 | Validate headless clocks and scripted reference gates (#826) |
| `b57bfb9b3699` | `a0dae9a0e0dd` | 2026-10-31 | Bound latency-source requests and gate each cell before continuing (#828) |
| `b7dcabda2965` | `404b789e7cdd` | 2026-10-31 | Record approved latency-source pilot and its measured results (#829) |
| `5917b3d712eb` | `64de2569fefc` | 2026-10-31 | Reconcile verified source usage and preserve SDK receipts (#830) |
| `b1b034cd30b0` | `89e83c78ef49` | 2026-10-31 | Repair source reasoning replay and audit command-budget calibration (#831) |
| `1c83c3e112d4` | `e98ebb2c8c9f` | 2026-10-31 | Calibrate resource changes and close failed reference gates (#832) |
| `4e8c7dd268bb` | `b13670cafa28` | 2026-10-31 | Replay terminal scores independently of unreferenced seat observations (#834) |
| `ae096245cdc8` | `227ceef7b5ea` | 2026-10-31 | Add a free reference check at observed latency operating points (#835) |
| `62d115b55f76` | `0d6efd0e27bf` | 2026-11-01 | Record audited timing sources, exact costs and verified archives (#837) |
| `aecde1c73dae` | `a12504d28aa4` | 2026-11-01 | Record terminal acknowledgements without phantom world commands (#836) |
| `d1f8fd48cbfc` | `9269965587f2` | 2026-11-01 | Record the independently audited observed-delay diagnostic (#838) |
| `75cf491b7ea2` | `7fce3af72a79` | 2026-11-01 | Establish observation-only baseline holding and close the failed feedback screen (#839) |
| `509a52d56652` | `e8935f442a67` | 2026-11-01 | Expose visible world details to model experiments on request (#840) |
| `0986ef395342` | `74a633f97c6e` | 2026-11-01 | Correct scientist scope and movement instructions before model confirmation (#842) |
| `c182231827ed` | `e1f85fcb0abd` | 2026-11-01 | Expose construction and repair controls to model-only experiments (#843) |
| `5c07aef33a7d` | `9593e087dbab` | 2026-11-02 | Keep research proofs local and scope CI to changed components (#845) |
| `439cd3ec0ac5` | `9f1165c68b1e` | 2026-11-02 | Report both validated route-weather reference rounds in the arXiv draft (#841) |
| `b73f03481025` | `700f6ee4e86c` | 2026-11-02 | Keep remaining mission and research completion proofs local (#847) |
| `ccbe078057c8` | `0e12f3fe1b11` | 2026-11-02 | Expose shared storage and processing recipes to model experiments explicitly (#848) |
| `e5978129c556` | `174d980a5521` | 2026-11-02 | Show committed research and discovered effects in model world observations (#849) |
| `7e4bcb482888` | `c1939fcdecfa` | 2026-11-02 | Make the processing recipe example playable from its normal start (#850) |
| `f6026652c7c7` | `3f24f4ffadde` | 2026-11-02 | Make custom-content experiments recordable and repair requirements discoverable (#851) |
| `a1ae761a6f86` | `b703a6770971` | 2026-11-02 | Recheck route weather using current controller inputs (#852) |
| `111420d3d1c1` | `3386607fbce5` | 2026-11-02 | Make research experiments observable and replayable (#853) |
| `2260e035eea9` | `09faa37a3a0c` | 2026-11-02 | Calibrate public irreversible research choices (#854) |
| `e6ed4e5bfc6f` | `f9a88c0ec016` | 2026-11-02 | Allow bounded browser log bursts (#857) |
| `57e4130fe1f8` | `4edec1c3d94a` | 2026-11-02 | Add public commander reference and verified weather results (#856) |
| `82183cf61d10` | `e47778bcb166` | 2026-11-03 | Test spoilage identification with sparse observations (#859) |
| `de78f11af2bf` | `85118a3e11cc` | 2026-11-03 | Add shared public task briefs for model runs (#861) |
| `b476dbf1078e` | `47519628f74b` | 2026-11-03 | Add timed shared-cache handoff calibration (#860) |
| `895167475ed4` | `fe90b0fdbd6c` | 2026-11-03 | Validate public inference of the storage rule (#862) |
| `c32d75fe35bf` | `f2ea84e88bc6` | 2026-11-03 | Keep adapter full episodes out of CI (#864) |
| `17c6e5e3f42e` | `3ce2b8192783` | 2026-11-03 | Validate observed source reports under fog (#863) |
| `27fa4d58606a` | `ec4d7b9aefaa` | 2026-11-03 | Validate scripted weather in both control architectures (#858) |
| `bf3732ecd098` | `f420b4a46232` | 2026-11-03 | Describe zero subsystem drain accurately in prompts (#867) |
| `f07899c5c8c7` | `c78ada96b305` | 2026-11-03 | Add a three-scientist repel coordination candidate (#866) |
| `b6cf0f5386c7` | `67fc3bd6a2f7` | 2026-11-03 | Calibrate visible pollution cleanup and fix starting integrity (#865) |
| `4e4ad6bac749` | `82281d5f4e95` | 2026-11-03 | Fix repeated build and repair commands (#868) |
| `895427f8a6af` | `200ee1f600c5` | 2026-11-03 | Clarify repeating repel orders and record quake results (#870) |
| `f4d33cb3352e` | `d885aae4f14d` | 2026-11-03 | Record archived calibration evidence (#871) |
| `c4b69719fd1f` | `d45a820b88bd` | 2026-11-03 | Avoid attributing ambiguous quarantine evidence (#872) |
| `e642c208cb52` | `9d005c73a296` | 2026-11-03 | Record sampled quarantine diagnostic (#873) |
| `ecc5d5f15da7` | `66023fecdc1f` | 2026-11-03 | Use displayed teammate locations for quarantine seats (#875) |
| `6e5b44c235cc` | `ecc012f1ab0c` | 2026-11-03 | Add observation-only quarantine reference teams (#876) |
| `d6a5c1719b05` | `0ae0ef6ba343` | 2026-11-03 | Add matched quarantine reference screen (#877) |
| `7bc060bdb580` | `b73c5ce304d2` | 2026-11-03 | Record failed quarantine reserve development (#879) |
| `1e9520d49ac2` | `fd64b38505e7` | 2026-11-03 | Record quarantine screen and role timing limits (#880) |
| `76539ae72950` | `1499ed4f1f5c` | 2026-11-03 | Trim dev debug info and document worktree build hygiene (#878) |
| `c16b12bae679` | `36ce17cab178` | 2026-11-03 | Add role-aware handoff reference screen (#881) |
| `605c3168153c` | `359eb1b9d239` | 2026-11-03 | Expose visible seasonal resource details to models (#882) |
| `6ba4d47a4911` | `78b5d605d8cf` | 2026-11-03 | Record role and seasonal reference results (#883) |
| `ca6131e65080` | `0904d9c79afd` | 2026-11-03 | Add opt-in visible world geometry for models (#884) |
| `52d18e2431bc` | `17553024dc4b` | 2026-11-03 | Correct resource estimate noise guidance (#885) |
| `d52b3573d5d6` | `eedbc6282f52` | 2026-11-03 | Validate custom and Lua missions through model tools (#886) |
| `d031dc23dcef` | `4e2ddd7cb851` | 2026-11-03 | Report custom goods accurately to model controllers (#887) |
| `33bdef226290` | `9e5573ab37b4` | 2026-11-03 | Record generated research training samples (#888) |
| `a8bca3542581` | `8cf499f50aad` | 2026-11-03 | Verify ecology observations for model controllers (#889) |
| `f4636bae5583` | `7d0640159bfe` | 2026-11-03 | Make generated research choices selectable (#890) |
| `d73bd7981b68` | `025e5037cc27` | 2026-11-04 | Keep the fauna determinism check bounded in CI (#891) |
| `9ba4d8078051` | `868b770cf63a` | 2026-11-04 | Validate deeper research choices and current repair references (#892) |
| `cd5e34cdf67e` | `e6f4d9e70196` | 2026-11-04 | Record pollution and fog references under current instructions (#893) |
| `d3fdcf2192c3` | `e0accb362cf4` | 2026-11-04 | Record coordinated repel under current instructions (#894) |
| `cdb705b22365` | `da2cceaaaee8` | 2026-11-04 | Add a consequential seed carrier supply mission (#895) |
| `307280ed554b` | `2d7b57d7d5f1` | 2026-11-04 | Calibrate a forager supply window (#896) |
| `a9e68b6fc769` | `02897615b553` | 2026-11-04 | Calibrate source selection around a flooded route (#897) |
| `a7b4e3da6f03` | `54f286b4942b` | 2026-11-04 | Validate flood recovery and its campaign launch path (#898) |
| `2c868b438925` | `6121fd6c385e` | 2026-11-04 | Check recovery references on pilot seeds (#899) |
| `6e6fd16731ef` | `0197c0710a76` | 2026-11-04 | Verify recovery controls on the release simulator (#901) |
| `1e0c113f1110` | `a26fac72f157` | 2026-11-04 | Explain quarantine screen supply failures (#902) |
| `c52ec9bb861e` | `6d453a32bdbc` | 2026-11-04 | Analyze recovery missions without treating nonwins as deaths (#900) |
| `2b755188fc04` | `3bb02beb02da` | 2026-11-04 | Calibrate quarantine survival and detection together (#903) |
| `3548e0954413` | `3968577f387e` | 2026-11-04 | Correct generated research validation tier (#904) |
| `06b6c49a7c3d` | `1533de5321d3` | 2026-11-04 | Record fresh quarantine reference screen (#905) |
| `553395865675` | `ce1fe6ed364e` | 2026-11-04 | Test direct exploration in the fog source task (#906) |
| `606e72135731` | `08688e7eebd7` | 2026-11-04 | Correct historical experiment and mechanic interpretations (#907) |
| `ac31a0b1929e` | `719f5cc5c265` | 2026-11-04 | Expand generated research checks and archive fog traces (#908) |
| `75a6dd873a33` | `b77088b1fd5a` | 2026-11-04 | Archive quarantine screen and development probes (#909) |
| `90e835bab427` | `cc53150022ec` | 2026-11-04 | Record seasonal supply development probes (#910) |
| `3ecafc358b0b` | `ffacdacd9923` | 2026-11-05 | Correct controller guidance for dynamic resource recovery (#911) |
| `d6afcb45e5e5` | `028a707f9fde` | 2026-11-05 | Evaluate stronger seasonal source controls (#912) |
| `4309ddf744df` | `066ccd36bd8d` | 2026-11-10 | Finish scenario missions: end on success and honest event goals (#917) |
| `8f9d1883d794` | `79955f95444a` | 2026-11-10 | Per-episode rules, give and publish-route tools, and episodes for unused mechanics (#918) |
| `afb56a25672a` | `48dc320d3b75` | 2026-11-10 | Move the viewer to Bevy 0.20 (#915) |
| `d02814ffdaf1` | `559f4bd54887` | 2026-11-10 | Viewer look sprint, sim state on screen, and human seat action parity (#919) |
| `3cc7e903db55` | `7a7ff8a67507` | 2026-11-10 | Add the 2026-11-10 viewer sprint handoff and point the old handoff at it (#920) |
| `240fa7bdd954` | `248eba3f8ade` | 2026-11-10 | Complete seat mission labels and tighten observed world feedback (#921) |
| `2f1e6628fb3b` | `27b540df5225` | 2026-11-10 | Improve viewer snow, equipment clearance and first-person surfaces (#922) |
| `9a433672db45` | `ac592c9eb14f` | 2026-11-12 | Fix first-person work contact and viewer loading (#923) |
| `7216e3e6d8b3` | `b3d130bb9b5e` | 2026-11-15 | Sync the ICLR discussion-period delay results into the arXiv draft (#924) |
| `d26bd465a4e1` | `d827dd9c997c` | 2026-11-27 | Report matched comparisons and completed Thaw task studies (#926) |
| `0ed5c5707c3e` | `f12aca960668` | 2026-11-30 | ci: run hosted CI once per merge-ready head (#927) |
| `72e0a4ad1ac9` | `53bf02d1b824` | 2026-12-12 | ci: prepare heavy jobs for a self-hosted runner and shared sccache (#928) |
| `b7b3048e6cac` | `dd2df89ff9d1` | 2026-12-12 | Fix the needless_range_loop lint that Rust 1.100 clippy reports (#930) |
| `36c10b3e65e0` | `0bc86cb38a2a` | 2026-12-12 | ci: port the CI helper scripts to Python; run every job on the runner switch (#931) |
| `00a6593a3d97` | `4bbd7a64c461` | 2026-12-12 | viewer tools: port the shot lists, gates and render checks to Python (#933) |
| `b223773c9976` | `020cca6cec2d` | 2026-12-12 | tools: port the local shell tools to Python; drop thin wrappers (#932) |
| `f5c06596cfe0` | `f77c3d013bb6` | 2026-12-12 | viewer tools: port determinism_check, gallery_still_check and ego_review to Python (#934) |
| `6d45f4a1e867` | `ac0a1421a2c2` | 2026-12-13 | Pin the Rust toolchain; release-sim installs cross prebuilt and can be dispatched (#935) |
| `afc1c32f3797` | `c7711289f96f` | 2026-12-13 | Port the commit-msg hook to Python; fix the quickstart reference (#936) |
| `510c980b4607` | `5a5c3a982788` | 2026-12-13 | viewer tools: port shotset and ab_merge to Python (#937) |
| `9bedf2f2ca68` | `a31895460338` | 2026-12-13 | viewer tools: port record_art_fixtures to Python (#938) |
| `2c50020937bb` | `4f1d3e03cbeb` | 2026-12-13 | scripts: port the human-seat launcher to Python (#940) |
| `97dfd320ccd0` | `16e97d0857ab` | 2026-12-13 | scripts: look a bare PYTHON up on PATH in the human-seat launcher (#942) |
| `b26200b1f72b` | `255269087be8` | 2026-12-14 | Play Thaw offline with a local crew and a rebuilt station, field kit and wildlife (#946) |
| `e31ec99517a8` | `94e88d1c68bc` | 2026-12-14 | Guide the first shift, add six offline cases and show fieldwork in the basin (#947) |
| `ce95f1cbed86` | `06dc789442dd` | 2026-12-14 | Follow a four-scientist team from Nansen to the far shore (#948) |
| `890723ec6632` | `22710e5f3a37` | 2026-12-15 | Refine expedition fieldwork, crew radio and the return to Nansen (#949) |
| `316d59c30ad4` | `6819b01db74b` | 2026-12-15 | Smooth Linux playback, simplify mission selection and show both signals at the lake (#950) |
| `37d3973ffb33` | `fdb4cdec9b4d` | 2026-12-15 | Connect the eight missions through the crew’s field log and final survey (#951) |
| `897ced24ca40` | `cf7b1afc05ab` | 2026-12-15 | Keep terrain builders byte-identical on Apple silicon and test audio pipes on macOS (#952) |
| `b559b1eeb9da` | `7de224554bf0` | 2026-12-16 | Store viewer art in Git LFS and reproduce the lake trailer mix from external recordings (#953) |
| `3a947d0becfa` | `14412f176c67` | 2026-12-17 | Remove Lua world-rule mods (#959) |
| `fa5ff49ba926` | `c2880ac11987` | 2026-12-17 | Remove the WebAssembly mod hook (#962) |
| `14b5c273025a` | `04336d150045` | 2026-12-17 | Remove orphaned scripts, fix SDK shadowing and register untested files (#961) |
| `f5bf2607d573` | `d709eca88397` | 2026-12-17 | Remove the detect_corruption scenario goal (#964) |
| `799aa4f26cb4` | `8da3c35b14ee` | 2026-12-17 | Fingerprint the snapshot config from its canonical JSON form (#967) |
| `c14fab5710c4` | `b4d071b504cd` | 2026-12-17 | Spawn flat-art fauna and zone discs only in the flat views (#969) |
| `1bdae2f4b62d` | `b333546b6359` | 2026-12-17 | Call the game the human-playable game in the book and drop the after-training framing (#960) |
| `c80d6b57ac2c` | `b9bae37dd412` | 2026-12-17 | Trim unused viewer assets and fix the pack parameter panic (#968) |
| `f043f97f7947` | `95366352513e` | 2026-12-17 | Remove unused mechanic-platform scaffolding (#963) |
| `97a7bc953ef9` | `c244d2018a18` | 2026-12-17 | Reject unknown episode keys and drop duplicate demand configs (#966) |
| `a6c58e4d9d1e` | `26146d7d3804` | 2026-12-17 | Capture paper figures with the December viewer art (#957) |
| `7d89542111dc` | `ce70ba5c9a4b` | 2026-12-17 | Final arXiv version: ICLR acceptance, authors, final delay ledger, Python packager (#955) |
| `ddbe736773b7` | `77b5094754f0` | 2026-12-17 | Fix dependency advisories and add third-party notices (#965) |
