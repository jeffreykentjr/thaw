# Scientist-specific controller instructions

The optional resource-regrowth rule now describes `regen_rate` as the current
continuous rate, which can change, and says recovery pulses can add stock
separately. Previously it incorrectly said a node showing zero could never
recover. The rule still appears automatically for plague configs or when
`--node-regrowth-rule on` is selected. Use the explicit setting for both a
treatment and its matched control. This corrects the inputs for those runs;
historical results retain their original prompts and source, and new model
comparisons need calibration on the corrected inputs.

Resource-estimate instructions now distinguish sight range from the separate
noise range configured by an episode. The simulator uses actual distance to
the resource, scales the noise range by 0.75 when power is offline, and clamps
the resulting estimates. For example, the fog reference episodes use a sight
range of 60 and a noise range of 10,000; the former text incorrectly described
the edge-of-sight error as if both ranges were 60. Being in the same zone does
not by itself mean that the scientist and node occupy the same position.

The corrected mechanics text is present in both the system reference and the
per-turn JSON, and the observation instrument changed to `reboot-5`. It changes
model prompts and can change when conversations are summarized. Existing
screens and model traces retain their recorded producer and input contract;
they do not establish confirmation under the corrected text. A free live
fake-provider check exercises both the ordinary and fog-specific instructions.

Registry episodes now use custom-content guidance instead of assuming every
processed good refills one buffer point. A scientist's JSON reports the buffer
and amount for custom processed goods that scientist carries, including goods
with no buffer effect. It does not enumerate unseen registry items. The game
summary, strategy, tool descriptions and generated rulebook distinguish
configured recipes and delivery effects from built-in defaults. The observation
instrument is `reboot-6`; ordinary episodes keep the same model-facing text
and observations as `reboot-5`. Registry runs have changed inputs and require
their own calibration.

Separate controllers now receive consistent scientist-specific initial
instructions in both full vision and fog. The runner calls `get_prompt` with
the controlled scientist ID, so scientist 1 starts from scientist 1's own
observation, movement speed and action durations. The body says that the
controller acts for that scientist only. Centralized control still receives
the team command scope. Full vision retains its public node directory; fog
continues to omit it and to filter teammate state.

When an episode explicitly sets any subsystem's base drain to zero, the game
summary says buffers can drain depending on the configured rates and world
conditions. For example, pollution can still add biofilter drain when its base
rate is zero. Existing positive-drain prompts retain their wording. This
changes the prompt for zero-drain configurations; reproduce older traces with
their original producer.

When leviathans are enabled, the action summary, fauna description and Repel
tool state that a Repel order repeats after completing while it can continue.
Observe and messages do not replace the order. This corrects the model-facing
description of existing simulator behavior; prior runs retain their original
prompts and source.

The former full-vision runner gave every scientist the initial observation of
scientist 0. Both vision modes could combine a one-scientist architecture
preamble with a body saying it controlled all scientists. This repair changes
the complete input contract. Current strategy identifiers are `p3-scoped` and,
with the division hint disabled, `p3-scoped-nodivhint`. Historical `p1` and
`p2-nodivhint` records are unchanged and require their original producer.

Movement instructions now give the implemented energy formula:

```
base_move_cost * distance actually traveled this tick
               * route base_traversal_cost * terrain multiplier
```

The initial map's cost unit is energy per distance unit. Move tool descriptions,
the generated episode rulebook and its static text fallback agree. A live free
check uses two scientist speeds, a route base cost of two and an active 0.5
weather speed multiplier. Travel distances are one and two units in the same
tick, and energy losses are respectively one and two, as the formula predicts.
This checks movement energy, not other weather damage or regeneration effects.

The game summary, strategy and generated rulebook refer to observed carrying
capacity instead of asserting that every scientist has four slots. A full-vision
fixture with one-slot and three-slot scientists checks the matching initial
inventories and speeds. The existing limited-sight fixture checks the fog
boundary. Actual stateless fake-provider requests independently check both
scientists' control statements and initial observations in full vision and fog.
The legibility probe's four context builders use the same scientist selection.

The first independent review [rejected the initial repair](controller_instructions_review_initial.md):
the constant system-mechanics appendix still said four slots despite correct
one-slot/three-slot initial inventories. Its original source and evidence remain
recorded. The repaired appendix and per-turn JSON now use one numeric renderer
with the acting scientist's observed overrides. Actual full-vision and fog
requests verify capacity, movement speed, Gather time, normal Process time and
power-offline Process time. The strategy and tool descriptions use those same
observed skill durations; the shared SOP rulebook labels its base timing example.
No controller obtains another scientist's private role data through this repair.

CI found a separate historical prompt-reference suite that still expected the
old instructions. All twenty-nine historical cases reproduce from the old
source; the current suite retains those references beside separate scoped
references. Every first-observation hash and tool parameter schema matches the
old cases. Pairing actual requests by scientist shows that only Move tool
descriptions change in those historical configurations. The [failed CI run](https://github.com/jeffreykentjr/thaw/actions/runs/41347232742)
remains recorded; its other jobs passed.

The numerical historical registration does not encode the complete instruction
text. The matrix launcher therefore records this instruction revision as a
registration divergence and rejects a default historical paid launch before
credential preflight or simulator setup. The existing explicit probe and
divergence mechanisms remain available; they cannot turn old task admission
into confirmation under corrected inputs. Scripted-only cells are unaffected.

## Historical reproduction and calibration boundary

The previous complete source is available at main commit
`e8935f442a677b093d03f641d35c955264f04551`; paid and free batch records retain
their more specific producer revisions and archived artifacts. The historical
prompt and context hashes remain beside separate current-input pins in the
existing tests. The new pins intentionally differ; they do not revise any
paid trace, ledger, paper result or simulator determinism reference.

A before/after free full-vision fixture independently reproduces both historical
surface references from that old source. Current ordinary command schedules
and delivered payloads match in the centralized fixture after aligning away
summary rows, but its summary boundaries shift with the changed instruction
length. Whole-trace or context/cost equivalence is not claimed. The separate
controller fixture also has its own intentionally changed prompt/request pins.

The route-weather screen continues in its isolated frozen producer checkout.
These instruction changes cannot be substituted into that screen or any older
calibration. Future model confirmation requires free interface/legibility
validation and matched task calibration under the corrected instructions,
including their realized context/summary schedule. No model confirmation or
additional paid call is admitted by this interface repair.

This bounded repair covers initial control scope, movement-energy wording and
carrying capacity. It does not certify every advanced mechanic's complete
model instructions or establish that weather, heterogeneous skills, recipes,
construction or other task families pass their separate calibration gates.

## Verification

With the pinned simulator in `THAW_SIM_BINARY`, repository Python passes:

- 69 controller tests, including actual separate-controller request checks;
- 101 environment/observation tests;
- five seat-sensing and live movement-energy tests;
- 60 integrity tests plus six subtests;
- 61 legibility-probe tests;
- 32 historical/current prompt-reference tests;
- 279 matrix tests, with three existing skips, including actual early paid-launch rejection.

The original full-vision hashes and historical paid legibility context first
failed as expected when their input text changed. Separate current-input pins
and the unchanged historical references now record that intentional boundary.
The [independent repair review](controller_instructions_review_accepted.md)
accepts producer `1e4a3dcf013ac3142e7aa5bb8fa10605197f9805`. It reruns the
original rejected capacity probe on actual model requests, tests private-state
controls and compares complete old/new observation JSON. No Rust simulation
behavior or frozen ICLR file changes.

The [CI follow-up review](controller_instructions_ci_review.md) accepts
`abcc3aa9a950b3498dfacd7d727c13dce5a2d1fb`, including the current/historical
reference split and early registration rejection. It independently executes all
old and new prompt cases and the matrix's actual stop/probe paths. That exact
producer passed every applicable CI job. The final-record tag
`archive/controller-instructions-final-20261101` preserves the reviewed source,
the original rejected source and all three review records across squash merge.

## Shared task briefs

A new experiment can give every controller the same explicit public task
instructions with `--task-brief TEXT` on `llm_agent.py`, or
`--llm-task-brief TEXT` on the matrix runner. The text is included verbatim in
each controller's system instructions. It is also recorded in the matrix
manifest and in the rendered system prompt in the trace. Without the option,
the existing prompts are unchanged. The plan-only output shows the exact
brief. The matrix marks it as a divergence from historical registration;
Mantle paper launches enforce that check unless an explicit divergence override
is used, while calibration providers follow their existing divergence rules.
A resumed checkpoint must retain the same task brief as its source.

For the timed cache-handoff candidate, the [shared brief](storage_handoff_task_brief.txt)
states the two possible spoilage rules without selecting one and describes a
scripted collector that does not change the cache after storing the stack.
Use this brief only when the experiment actually fixes that teammate behavior.
The receiver still has to observe the cache to distinguish the rules. This is an input contract for a
future calibration, not evidence that either models or the task have passed.

## Matching flood instructions

By default, the matrix runner chooses the flood hint separately from each
config. That preserves historical inputs but makes a flood and no-flood pair
carry different system instructions. For a matched comparison, pass
`--llm-flood-rules off` for both worlds to match the recent scripted flood
screens, or `--llm-flood-rules on` for both when a shared flood explanation is
part of the experiment. Also set `--llm-condition-header off` when the
condition names reveal the intervention. Explicit flood-hint settings appear
in condition IDs and the manifest; they do not reuse the automatic setting's
run identity. Both hint settings have been checked through actual fake-provider
model requests on the matched recovery configs. A new model task still needs
its own calibration and authorization.
