# P1 B2: Terra gate at matched cadence

Per `docs/reboot/p1_design.md` section 9 (Terra's sequential rule) as amended
(Amendment 1): Terra, per-agent with messaging on and wake on message, on the
paused clock with an assigned latency of 16 ticks per command. Fogged FOGR60 seeds
1 to 5, then the interim look, then seeds 6 to 9 unless the look stops the batch.
Then the full-vision control, FOGOPEN seeds 1 to 3. Each seed runs in its own
out-dir so seeds run in parallel.

Authorization: the owner authorized AWS runs for the reboot work on 2026-09-23,
within the P1 envelope. B2's cap is 240 USD on the shared ledger
`rebuttal/runs/reboot_p1_spend.jsonl`, applied ledger-wide as the spend so far
plus 240.
