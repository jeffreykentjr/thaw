# Run records

Each directory is one batch: scripted references, calibration screens, probes
or paid model runs. A batch directory usually holds:

- `README.md`: what the batch tests, the command that ran it, its
  authorization and cap if it was paid, the result and its limits
- per-cell directories with `summary.json`, the episode manifests and a
  `SHA256SUMS` over the committed files
- the frozen inputs it used (schedules, pools, configs) and any analysis
  output

`reboot_spend.jsonl` is the shared ledger of paid model spend. Model traces,
runner logs and recordings that git does not hold are in the private run
archive; `docs/reboot/run_archive.md` lists the labels.

The records are path-scrubbed: home directories, local worktree names and
cloud account identifiers were rewritten when the repository was published,
and each recorded sha256 of a rewritten file was recomputed to match.
`SHA256SUMS` lines for logs appended after the sums were written did not
verify in the original records either.
