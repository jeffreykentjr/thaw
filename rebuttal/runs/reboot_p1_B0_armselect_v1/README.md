# P1 B0: gate-arm selection

Per `docs/reboot/p1_design.md` Amendment 1, step 2. Luna runs the full-vision
control, `fog_open_1x` per-agent with messaging on, on the paused clock with an
assigned latency of N = 16 ticks per command. Seeds 1 to 3.

- If the mean survival is at least 0.95, the gate arm is `assigned16`.
- Otherwise run N = 8 the same way.
- If neither passes, stop before any fogged paid run.

Authorization: the owner authorized AWS runs for the reboot work on 2026-09-23,
within the P1 envelope (`docs/reboot/STATUS.md`). The batch cap is 12 USD, inside
B0's 15 USD phase cap, on the ledger `rebuttal/runs/reboot_p1_spend.jsonl`.

## Result (2026-09-24)

Luna reached the horizon on all 3 seeds (survival 1.0). Realized per-scientist
gaps were 43.3, 40.7 and 37.6 ticks, at 1.29, 1.34 and 1.44 USD per episode.
The batch cost 4.07 USD. The gate arm is `assigned16`.
