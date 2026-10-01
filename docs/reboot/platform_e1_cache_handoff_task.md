# Public shared-cache handoff task

This free development task asks two scientists to deliver at least two
HeatCells through the outpost raw cache by tick 12. Scientist 0 gathers
GeothermalOre and stores that stack. Scientist 1 takes the same cache stack,
processes it, and deposits the resulting HeatCells into the thermal buffer.
The short public fixture in
`tools/fixtures/shared_cache_handoff_public.json` fixes the episode overrides,
seed, deadline, and example action schedule. It uses the existing level-zero
episode with both scientists and the outpost at the nearby ore site.

`tools/e1_shared_cache_handoff.py` replays submitted wire actions through the
manual-clock simulator. It accepts only successful action outcomes on the
specified distinct seats, with the gathered stack moving from scientist 0's
inventory into cache slot 0 and then into scientist 1's inventory. Processing
must remove that raw stack and produce at least two HeatCells. A successful
deposit must consume them and raise the outpost thermal buffer. The verifier
does not score the submitted action names or the terminal survival win alone.

Run the public reference and its matched all-Noop control from the repository
root with a matching built simulator:

```sh
.venv/bin/python tools/e1_shared_cache_handoff.py \
  --sim-binary target/debug/thaw-sim
```

The free reference resolves gather, store, take, process, and deposit at ticks
4, 5, 6, 9, and 10. The passive control survives to the same tick-12 deadline
but delivers nothing and is rejected. The fixture is public and chosen for a
short reachable handoff. It does not measure a policy pass rate, certify harder
routes, or establish benchmark admission. The simulator has no unique ID for
each raw stack, so this verifier uses the single cache slot, matching type,
quantity and quality, and the restricted seat roles to identify the transfer.
The short transcript accepts one attempt per task action, so this is not a
retry-capable general evaluator.

`tools/e1_catalog_cache_policy.py` plays the same fixture through
`ThawCatalogParallelEnv`. Its two scientists choose Gather, StoreRaw, TakeRaw,
Process, and Deposit from their own masked numeric candidate rows. It waits
for new offers instead of using the fixture's example action ticks. Only the
chosen rows are translated into wire actions for the unchanged verifier; the
policy reads no wire JSON or bridge state. The focused live test submits that
transcript and an all-Noop control to the verifier. This policy is specific to
this nearby outpost fixture and does not handle failed actions or general
routes.
