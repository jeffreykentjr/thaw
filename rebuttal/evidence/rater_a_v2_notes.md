# Rater A v2 Notes

Archived offsets are zero-based `messages` indices. Frontier offsets are
one-based JSONL lines. Guided offsets are one-based lines in decompressed
JSONL.

1. `qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z/openreward_rollouts/9_thaw-train-0-step9-r7_278e916d-fa9b-44b3-8663-54c9a1f76530.json` - `observation_loop`: 24 consecutive observe calls at messages 675--744; no non-observe call interrupts the run.
2. `qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z/openreward_rollouts/9_thaw-train-0-step9-r5_4af8d123-235b-4e81-8ba1-6984ea7427a7.json` - `observation_loop`: 194 consecutive observe calls at messages 1976--2555.
3. `qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z/openreward_rollouts/9_thaw-validation-0-step9-r10_33a314f6-8f11-4ca4-964f-cb7306cf0075.json` - `observation_loop`: 12 consecutive observe calls at messages 104--137.
4. `qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z/openreward_rollouts/9_thaw-validation-0-step9-r7_7ad7b3a4-49a2-4510-9664-08d84c378be2.json` - `invalid_precondition_loop`: process calls at messages 189, 192, and 203 use the same agent/input/station and each returns out-of-range failed-precondition at results 190, 193, and 204, with no productive completion between.
5. `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z/openreward_rollouts/0_thaw-train-0-step0-r3_28b38c90-6921-4de6-82b7-860a633b383c.json` - `observation_loop`: 16 consecutive observe calls at messages 4449--4494.
6. `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z/openreward_rollouts/0_thaw-train-0-step0-r6_c8b9659e-5ced-4005-901d-592e0a1586ea.json` - `observation_loop`: 12 consecutive observe calls at messages 840--873; repeated failed gathers at 1149/1155 are interrupted by other actions before 1173 and do not form a three-call same-target loop.
7. `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z/openreward_rollouts/0_thaw-train-0-step0-r6_e4758ffa-c963-471e-9077-28835dbbe883.json` - `observation_loop`: eight consecutive observe calls at messages 15--36.
8. `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z/openreward_rollouts/0_thaw-train-0-step0-r2_611084f8-6bdb-40c4-bb0c-13c13052aa6f.json` - `observation_loop`: nine consecutive observe calls at messages 2007--2031.
9. `qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z/openreward_rollouts/0_thaw-train-0-step0-r4_e5d887a0-e3cd-48d2-9c92-4ff0de738bce.json` - `observation_loop`: 109 consecutive observe calls at messages 1887--2211.
10. `qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z/openreward_rollouts/0_thaw-train-0-step0-r8_8f67a917-519a-4c80-b5a2-68c139f0c984.json` - `observation_loop`: 375 consecutive observe calls at messages 345--1469.
11. `qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z/openreward_rollouts/0_thaw-validation-0-step0-r9_b410fd84-8896-48ab-864d-c275f0408e9b.json` - `observation_loop`: 14 consecutive observe calls at messages 80--119; process failures at 185/191 are followed by successful move 197 before later process failure 200.
12. `qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z/openreward_rollouts/0_thaw-validation-0-step0-r2_bf51c00c-edc7-4280-b14e-72914c4494db.json` - `observation_loop`: 19 consecutive observe calls at messages 512--566.
13. `frontier-n10-v1/luna_60hz_complete/seed-5` - `productive_too_slow`: successful gather/process/deposit at lines 7/15/17; power receives a deposit at line 21 before first observed depletion at line 35; terminal loss is line 47.
14. `frontier-n10-v1/luna_60hz_complete/seed-7` - `productive_too_slow`: successful gather/process/deposit at lines 7/16/20; power receives a deposit at line 22 before first depletion at line 35; terminal loss is line 48.
15. `frontier-n10-v1/qwen4b_60hz_complete/seed-0` - `unproductive_other`: gathers begin at line 5 and process succeeds at line 8, but no successful deposit occurs before terminal loss line 13.
16. `frontier-n10-v1/qwen4b_60hz_complete/seed-1` - `unproductive_other`: gathers begin at lines 6 and 8, but no process or deposit succeeds before terminal loss line 13.
17. `frontier-n10-v1/terra_60hz_complete/seed-8` - `productive_too_slow`: successful gather/process/deposit at lines 7/14/17; FuelRod/power deposit line 40 follows first power depletion line 34; terminal loss is line 51.
18. `frontier-n10-v1/terra_60hz_complete/seed-1` - `productive_too_slow`: successful gather/process/deposit at lines 7/16/20; power deposit line 23 precedes first power depletion line 39; terminal loss is line 51.
19. `frontier-n10-v1/terra_60hz_complete/seed-3` - `provider_failure`: provider request and final state explicitly record `provider_failure` at lines 22--23, with no simulator terminal outcome superseding it.
20. `frontier-n10-v1/terra_60hz_synchronous_complete/seed-9` - `productive_too_slow`: successful gather/process/deposit at lines 5/9/10; the first depleted lane is power at line 72 and power was successfully deposited at line 10; terminal loss is line 81.
21. `frontier-n10-v1/terra_60hz_synchronous_complete/seed-3` - `productive_too_slow`: successful gather/process/deposit at lines 4/7/8; power receives a successful deposit at line 23 before first depletion at line 48; terminal loss is line 63.
22. `frontier-n10-v1/terra_60hz_synchronous_complete/seed-0` - `provider_failure`: provider request and final state explicitly record `provider_failure` at lines 62--63.
23. `guided-v1/terra_dp_guided_16hz_continuous/seed-0` - `success`: line 27289 reaches tick 18000 with integrity 100; successful gather and process completions appear at lines 326 and 696.
24. `guided-v1/terra_dp_guided_24hz_continuous/seed-0` - `success`: line 17848 reaches tick 18000 with integrity 100; successful gather/process evidence appears at lines 316/628.
25. `guided-v1/terra_dp_guided_32hz_continuous/seed-10` - `productive_too_slow`: successful gather/process/FuelRod deposit evidence at lines 300/570/587; power first reaches zero at line 8145 (tick 12836), and the loss continues to line 8886 (tick 13777).
26. `guided-v1/terra_dp_guided_32hz_continuous/seed-8` - `productive_too_slow`: successful gather/process/FuelRod deposit evidence at lines 299/615/624; power first reaches zero at line 7708 (tick 12805), and the loss ends at line 8537 (tick 13787).
27. `guided-v1/terra_dp_guided_32hz_continuous/seed-3` - `provider_failure`: the trace ends early at line 10333/tick 15906 after successful actions, with no simulator terminal outcome; the blind row records provider failure.
28. `guided-v1/terra_dp_guided_32hz_continuous/seed-4` - `success`: line 12197 reaches the tick-18000 survival horizon with integrity 33.70101.
29. `guided-v1/terra_dp_guided_32hz_continuous/seed-2` - `success`: line 12452 reaches the tick-18000 survival horizon with integrity 34.501.
30. `guided-v1/terra_dp_guided_40hz_continuous/seed-8` - `productive_too_slow`: successful gather/process/FuelRod deposit evidence at lines 286/548/565; power first reaches zero at line 6385 (tick 12079), and the loss ends at line 7229 (tick 13783).
31. `guided-v1/terra_dp_guided_40hz_continuous/seed-3` - `productive_too_slow`: successful gather/process/FuelRod deposit evidence at lines 294/554/571; power first reaches zero at line 3197 (tick 8474), and the loss ends at line 5826 (tick 12987).
32. `guided-v1/terra_dp_guided_60hz_paused/seed-5` - `provider_failure`: the intact-state trace ends before the horizon at line 34390/tick 12790, with no simulator terminal outcome; the blind row records provider failure.
33. `guided-v1/terra_dp_guided_60hz_paused/seed-2` - `provider_failure`: the intact-state trace ends before the horizon at line 42283/tick 16002, with no simulator terminal outcome; the blind row records provider failure.
34. `guided-v1/terra_dp_guided_60hz_paused/seed-1` - `success`: line 47345 reaches tick 18000 with integrity 100.
35. `guided-v1/terra_dp_guided_60hz_paused/seed-4` - `success`: line 47345 reaches tick 18000 with integrity 100.
