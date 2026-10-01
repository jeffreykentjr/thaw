# P1 B0: legibility probe

Run 2026-09-23 on `fog_r60_1x`, seed 1, scientist 0, the gate arm's prompts and
one fogged observation with an inbox. Models `openai.gpt-5.6-luna` and
`openai.gpt-5.6-terra` through Mantle, reasoning effort low. Each model answered
the 8 questions of `p1_design.md` section 9 twice. The questions were graded by
`tools/experiments/legibility_probe.py`.

Result: both models pass, 8 of 8 in each repetition
(`legibility_luna.json`, `legibility_terra.json`).

Authorization: the owner authorized AWS runs for the reboot work on 2026-09-23
("go ahead and run any aws stuff you need to, when it becomes logical"), within
the P1 envelope (`docs/reboot/STATUS.md`).

Cost: not metered, because the probe does not log token usage. It was 32 short
calls, 16 per model. At the measured per-turn costs (Luna about 0.0019 USD, Terra
about 0.0187 USD) that comes to about 0.35 USD. The B0 cap is 15 USD.
