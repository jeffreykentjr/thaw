# Analyzing the recovery pilot

`tools/experiments/analyze_recovery_pilot.py` reports the proposed recovery
pilot as mission success, not survival. The older level-matrix analyzer now
refuses scenario rows: a `partial` mission outcome is not a death, even when
the scientist survived to the horizon.

The recovery analyzer expects the two regional controllers, flood and matched
control configs, measured and sampled clock arms, and the frozen prompt,
tool-schema, config and timing-pool identities. It defaults to pilot seeds
7401 through 7405. It reports wins and nonwins separately from censored,
invalid and missing cells. Success and paired flood-minus-control differences
have worst-case bounds when an outcome is unknown; the mean over terminal
pairs is explicitly labeled and is not a full-sample estimate. Multiple valid
attempts for one cell are refused instead of selecting a favorable outcome.

Team tokens and modeled cost are a separate output for every cell and model.
All attempts, including failed ones, contribute to the totals. Paid cost is
reported only when guarded-request accounting and seat usage reconcile;
otherwise it is unknown and the analysis is incomplete. Fake-provider token
counts and zero fake cost are not estimates for a hosted model. A fully
populated fake dataset is labeled `rehearsal_complete`, not a completed model
result, and fake and paid rows cannot be combined.

```sh
.venv/bin/python tools/experiments/analyze_recovery_pilot.py \
    --summary /path/to/luna/summary.jsonl --summary /path/to/sol/summary.jsonl
```

This summary does not certify the source simulator, provider receipts,
observations, sampled draws or action replay. Those artifacts and the matched
scripted controls must be checked separately before using any result in the
paper. The proposed five seeds are a feasibility pilot and cannot support a
model ranking. `--seeds 42` is useful for the existing free fake rehearsal;
it is not a pilot result.
