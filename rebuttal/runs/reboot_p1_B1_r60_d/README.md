# P1 B1: Luna gate at matched cadence

Per `docs/reboot/p1_design.md` section 9 as amended (Amendment 1): Luna, per-agent
with messaging on and wake on message, on the paused clock with an assigned latency
of 16 ticks per command. Fogged arm FOGR60, seeds 1 to 20. Full-vision control
FOGOPEN, seeds 1 to 10. Each seed block runs in its own out-dir so the blocks run in
parallel; the analysis pools them by condition.

Authorization: the owner authorized AWS runs for the reboot work on 2026-09-23,
within the P1 envelope. B1's cap is 70 USD, split across the blocks by
`--max-spend-usd`, on `rebuttal/runs/reboot_p1_spend.jsonl`.
