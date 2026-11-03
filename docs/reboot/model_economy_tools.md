# Shared storage and recipe choices for model controllers

`llm_agent.py --economy-tools` offers `store_raw`, `take_raw` and the optional
`recipe_id` argument on Process. The matrix equivalent is
`--llm-economy-tools`. These use existing typed simulator commands; the option
does not enable storage, spoilage or recipes in an episode.

Models already receive shared raw-cache contents and their own current storage,
withdrawal and processing offers. Use `can_store_raw` inventory slots,
`can_take_raw` cache slots, and exact IDs from `can_process.recipes`. Omitting
`recipe_id` retains default processing. Recipe offers specify alternative
outputs, yields and additional inputs. Ingredients must be carried and are
consumed when processing completes. Changing an in-flight recipe interrupts it.
Stored quantities can spoil, so a controller must inspect current quantities
before withdrawing. The offered operations do not establish that stock will
still be available when a delayed command lands.

Separate controllers select their own scientist implicitly; centralized calls
name the scientist. The runner uses the same command accounting and structured
tool results for storage as for its other world actions. Recorded command
replay includes these operations. The enabled trace header and matrix manifest
record `economy_tools: true`; the launch plan prints it, historical registration
rejects it, and fork/resume refuses changes. Without the option, parsed flags,
headers and model tool schemas retain their previous shapes.

The matrix's valid-dispatch turn count and trace command gaps include storage
only when the trace declares this option. Construction controls similarly add
their own actions when declared. Historical traces retain their published
five-action definition. Cadence counts real simulator-rejected commands as
issued opportunities, but excludes preflight refusals; valid-dispatch turn
counts exclude failed actions. The observed-delay reference reader uses the
same declared action selection. Keep the trace header when analyzing a run.

This option is independent of construction controls. `--world-details` remains
useful when the task needs its scenario goals and advanced world observations;
raw-cache and recipe offers already appear in the ordinary JSON observation.
Future calibration must declare all selected options, observation budgets,
prompts and clock settings before running matched references.

## Short free checks

`tools/baselines/test_model_economy_tools.py` exercises actual fake-provider
requests in both controller setups. A tiny development episode relocates the
outpost to its resource zone and enables one raw-cache slot and the existing
GeothermalOre-to-FuelRod alternative. It uses legal Gather, StoreRaw, TakeRaw,
Process and Deposit calls, with no injected inventory or teleportation.
Separate controllers perform a public handoff; the centralized fixture uses
one scientist. These are different interface paths, not an architecture effect.

Each fixture uses synthetic constant 250-millisecond sampled delays charged at
eight ticks per sampled second. Every command is billed two ticks. A shared
decision cap stops the fixture; its recorded commands, metrics and explicitly
captured final snapshot replay exactly. The tests require both references.
There is no terminal score comparison for these capped fixtures. This is not a completed
survival study, measured inference or a full-horizon scientific validation.
Four additional short checks use a custom recipe and retain its registry and
optional Lua source. Replay succeeds after both original files are removed,
overrides different files in the caller's environment, and rejects changed
recipe yields. Two further bounded checks complete the unmodified
`custom_material_research_dev` mission through fake-provider tool requests,
once with a commander and once with separate scientists. The scripted policy
uses visible Gather, Process and Deposit offers to make and deliver Ceramic,
then makes and delivers Glass after its research unlock. Glass is not offered
before the unlock. Both terminal scores and metrics replay exactly. These
use a paused clock with zero assigned latency and demonstrate interface and
mission behavior, not a model or timing comparison. The same controller setups
also complete the unmodified single-scientist Lua custom-material mission: a
visible control creates a resource, which is gathered, processed and delivered. Its terminal
score and metrics replay with the recorded registry and Lua source. No hosted
requests or model spending occurs.

The [initial independent review](model_economy_tools_review_initial.md) rejected
incorrect recording of preflight actor errors and missing snapshot evidence.
Invalid-scientist refusals now retain error diagnostics and are invalid actions.
Preflight refusals carry no fabricated dispatch ticks. An invalid scientist receives an error envelope;
a valid scientist retains its real observation and refusal details. Simulator rejections
retain their real dispatch, charge and replay. Actual four-decision regressions
cover both storage actor errors and an empty-cache simulator rejection. All
three require matching metrics and captured final snapshots. The stopped
fixtures make no terminal-score claim.

The [independent repair review](model_economy_tools_review_repair.md) accepted
the refusal and snapshot fixes. The [accounting follow-up](https://github.com/jeffreykentjr/thaw/pull/848)
accepted the current readers, actual command counts and unchanged historical
outputs. The full arXiv/paper test suite and arXiv source reproduction also pass.

The checks cover storage, alternate processing and a custom material chain.
Consequential spoilage, multi-ingredient planning, hidden-rule inference and
held-out research tasks still need their matched calibration and
identifying-observation requirements.
