# Route weather and observation-only supply

Declared November 1 before evaluation. This free screen asks whether responding
to a currently visible route slowdown helps a two-scientist supply team. It
uses existing weather, movement and supply mechanics. No hosted model call or
model dollar is authorized by this record. The earlier resource, coupled-thaw
and feedback cards remain closed.

## Matched worlds and policies

Start from `econ_m133_b50_1x`, with two scientists, full vision, no messaging and
no enabled wildlife. Add one direct traversable route, ID 7, from the outpost
zone 0 to the existing crystal site in zone 4, in both worlds. The weather-on
world alone adds a route-3 speed multiplier of 0.03, active from tick 1 through
tick 11999. The event ends at tick 12000. All other settings remain identical.
This is a new matched baseline with an alternate path, not a weather-only
comparison against an older geography.

The strong slowdown is chosen from the travel budget, before runs: the direct
trip to zone 3 becomes longer than the initial power runway, while the normal
alternate path remains available. Calibration must still demonstrate actual
effect, holding and completion; this geometric argument is not a result.

`surface-weather` and `surface-static` use the same public-input supply policy,
roles, feedback buffer priorities, batching, energy guards and offered tools.
Both choose and dispatch explicit next hops in the public route graph. The
weather policy weights route lengths by currently observed speed multipliers;
the static policy ignores those multipliers. Neither predicts a future event or
reads a schedule. An active multiplier is a current-cost heuristic, not a claim
that it will persist through a trip. Both policies ignore their turn/summary
counters and use only the latest model-tool JSON and actual public instructions.
They retain no factual JSON memory across compaction.

For the two new variants, resource destinations are selected by outpost-to-site
round-trip cost per expected processed yield. Recompute that same public-frame
choice before gathering with an empty inventory at an intermediate site, and
dispatch its next hop from the scientist's current zone. An existing raw batch
keeps the common batching rules. This avoids changing the chosen destination
merely because an intermediate site offers the same resource. The original
feedback/rotation variants keep their earlier direct-routing behavior.

Both use the explicit world-details model interface, the same 6000-character
rendering budget and the full actual per-scientist prompts. Required visible
routes must survive rendering before a route decision. Missing route inputs,
invalid tool/schema arguments or incomplete prompt/schema binding are instrument failures.
The pre-run observation witness must show the active public slowdown before
the weather-sensitive route choice, with an inactive and a hidden-state decoy
control. It must use actual model-tool JSON, not the simulator observation feed.

## Frozen screen and exit

Use the separately audited Luna and Sol per-scientist latency pools, retaining
their original source seeds 8003 and 8004. The initial screen is two pools by
two policies by two worlds by thirty fresh world seeds 1001 through 1030:
240 distinct episodes. Sampler seeds are world seed plus 4000, with independent
per-scientist streams. Charge eight ticks per sampled second. Keep the existing
20000-decision team cap, 300-second subprocess cap, 120000-token context,
4000-token summary cap, 1024-token output cap, medium effort, stateless Responses,
explicit cache simulation and by-ID reasoning replay. The provider is fake;
token counts are synthetic. All summary and undelivered response windows remain
billed and retained. This is no architecture comparison.

The primary outcome is the paired policy-by-weather survival interaction:

    (weather-aware on - static on) - (weather-aware off - static off).

Compute it per seed, separately for each pool. The minimum effect is 1800 ticks,
or 0.10 survival fraction of the 18000-tick horizon. Compare the mean integer-tick
contrast to 1800 before fraction conversion, avoiding floating-point rejection
at the exact boundary. Require a positive lower nominal paired 95% percentile
bootstrap bound, with 2000 resamples and seed 10301. Constant contrasts print no
interval. Require competent median survival at least 0.9 and a completing legal
trace in the weather-on world, and the same holding/completion requirements for
both policies in the weather-off world. Every cell must be uncensored and valid.
Both source groups must pass for the overall reference gate to pass.

Report the baseline and weather-on holding requirements separately from the
interaction. Thirty seed blocks are a bounded screen, not model-confirmation
power. A future confirmation targets nominal 95% interval halfwidth no larger
than 0.10 survival fraction and requires a separate precision/sample-size plan.
Even a passed reference screen admits no model campaign by itself.

If either source fails a required holding condition, allow one preset repeat:
use `level0_1x` as the demand/buffer base, keeping the added route, weather event,
policies, pools, clock, caps and interface unchanged. Use fresh world seeds
1101 through 1130 and sampler seeds 5101 through 5130, for another 240 episodes.
This changes the existing demand/buffer bundle, not an isolated drain knob.
The complete failed initial report and exact source identities must be bound
before that repeat. An initial reference cap leaves holding unresolved and
cannot open the repeat; every initial evaluation group must be uncensored.
Historical timing-source prefix censoring is a separate input property.
If holding passes but the contrast fails, finish gated out
without redesign. A failed repeated gate ends this weather card's model work
for the sprint. No other severity, event window, route, policy, latency or seed
search is permitted by this screen.

## Evidence and invalid attempts

Retain each configuration, command, full rendered trace, actual sampled draw,
fractional clock carry, source identity, build, policy, score, metric witness and
fresh command replay. Caps remain right-censored lower bounds, never losses;
their final snapshot must replay. Original failed and aborted instrument
attempts are retained and excluded, not pooled or silently repaired in place.
An instrument repair repeats the entire unchanged design in a fresh directory.
Tool/schema/provider errors yield an incomplete instrument report with no
scientific groups. Terminal score/metric witness projections do not establish
whole-trace or terminal full-snapshot equality.

Secondary readouts count actual dispatched first hops, public observations on
the slowed route and successful FuelRod deposit commands. Observed-route counts are sampled
observation counts, not continuous exposure time. They support attribution of
the declared route response; they do not replace the survival interaction.
Report all-command and per-scientist cadence beside team costs of zero. The Sol
pools remain allowance-censored historical prefixes; marginal draws are not
chronological queue, context, correlation or full-episode latency models.

Before evaluation, run a short eight-cell instrument rehearsal on development
seed 9001 with a sixty-decision team cap. Development playthroughs/witnesses
must use development seeds only and remain outside the 240-cell denominator.
Require a fresh independent pre-run instrument review and a separate fresh
completed-corpus review. Freeze and push the producer before evaluation.
Archive closed raw corpora with the pinned simulator and verify versioned
downloads. The earlier hosted-source allocation remains 44.0127158735 USD.

The [development witness record](DEVELOPMENT_WITNESS.md) preserves a failed
four-world authoring test and the shared destination-consistency correction
before producer freeze. No initial or conditional evaluation seed was used.

The first independent instrument review rejected the conditional-repeat guard:
it allowed capped initial references to stand in for demonstrated holding
failure. The repaired guard requires uncensored initial groups before examining
holding, with censored/missing/malformed-flag regression cases. The eight-cell
rehearsal and runtime policy are unchanged; this tightens the declared failure
exit without changing a scientific cell or gate.

From a checkout with the archived timing-source inputs restored:

```sh
.venv/bin/python tools/experiments/run_weather_supply.py \
  --source-batch rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_weather_supply_20261101/initial \
  --sim-binary target/headless-research/release/thaw-sim --workers 4
```

`--plan-only` lists all cells without provider calls or output creation.
`--rehearsal` runs eight short cells into a different new directory.
`--check` binds raw inputs and freshly replays every source and declared cell.
The sole conditional repeat uses `--design easier --initial-dir <complete failed
initial directory>` and its own new output directory. It cannot replace sources
or bypass the holding-failure requirement. Raw paths are internal checkout paths,
not a released portable public dataset.

The [first initial attempt](INSTRUMENT_FAILURE.md) is incomplete because of a
terminal deposit reply race. Its 240 episodes and failed replay remain
unchanged and excluded. The unchanged initial design requires a new directory
after independent repair acceptance; this failure cannot open the preset.

The [first easier attempt](PROCESS_INSTRUMENT_FAILURE.md) is also incomplete
because a final processing reply was wrapped by episode termination. Its
240 episodes remain excluded and unchanged. Repairing that instrument requires
fresh independent acceptance and an unchanged full preset repeat in a new
directory; it permits no new tuning preset.

The [processing repair review](terminal_process_review.md) accepts the narrow
receipt check for a full unchanged preset repeat. The `easier_repaired/` directory has now passed its own full local and
independent corpus checks. The bounded preset reference gate passes; models
remain closed. Results and both verified archive indices are retained in the
[completed record](RESULTS.md).

Full-horizon authoring playthroughs are local execution scope. Run them with
`.venv/bin/python -m pytest -q -m local_validation tools/experiments/test_weather_supply_winnability.py`.
The automatic CI runner excludes this category; the full calibration and raw
corpus replay commands also remain local. Short routing, receipt and gate
regressions remain in CI.
