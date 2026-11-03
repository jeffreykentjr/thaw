# Construction and repair in model-only experiments

`llm_agent.py --infrastructure-tools --world-details` offers Build, Repair and
Maintain to model controllers, plus the Process option `building_material`.
The matrix equivalents are `--llm-infrastructure-tools --llm-world-details`.
Previously the runner offered these operations only when a human seat was
present. The new option uses the same existing typed commands and current-seat
offer checks; it changes no simulator mechanic or episode setting.

Both flags must be declared before a task is calibrated. The action option
requires the world-detail observations that contain build positions, material
requirements, repair targets and scenario progress. Missing the observation
option fails before the provider or simulator starts. Both control setups
support the option. Separate controllers retain implicit scientist selection;
centralized calls select the acting scientist explicitly.

For BuildingMaterial, Process accepts a raw slot and `building_material=true`.
This is not limited to GeothermalOre; the checked construction episodes use
CryoCrystal. Build takes the offered structure type and the offered position's
`x` and `y`. Repair takes the offered `structure_id` as its `target`. Maintain
uses a lowercase offered subsystem name, such as `thermal`. Maintenance offers
also require the episode's existing `outpost.maintenance_enabled` setting.
The option exposes controls; it does not enable world mechanics or make an
unaffordable, hidden or locked action legal.

Enabled traces and matrix manifests record `infrastructure_tools: true`. Plan
output shows the option, the historical registration records its divergence,
and fork/resume rejects changing it. Default parsed/header shapes keep the
option absent. The existing human-seat controls remain available. The new
material and maintenance tool descriptions state their actual argument meaning.

Scenario instructions also identify the listed scenario criteria as the
winning condition. They previously described survival to the horizon as the
win, even for a construction mission. Endurance instructions keep their
survival objective. This is an intentional input change for scenario tasks,
not a revision to historical results.

## Free execution witnesses

`tools/baselines/test_model_infrastructure_tools.py` runs four complete
model-only examples: the unmodified construction and quake-repair episodes,
each with centralized and separate control, on development seed 9001. There
is no human seat. A test controller reads only the actual latest model-tool
JSON and offered tool schema. It gathers, processes BuildingMaterial, follows
the visible structure goal, builds at the current offered position, and repairs
an offered target after visible damage. Compaction leaves it with no factual
observation, so its next decision is Observe.

The fixture uses a declared synthetic constant 250-millisecond sampled delay
and eight charged ticks per sampled second. The fake provider itself has no
sleep delay. These values exercise clock accounting without a hosted inference
request; they are not measured model latency. Every chosen function is present
in the actual request's tool schema. All four examples win using legal calls,
and fresh command, score and metric replays pass.

A separate short endurance fixture enables maintenance and begins with an empty
thermal buffer. The controller obtains its material through ordinary Gather
and Process, then completes maintenance from the observed offer. Its decision
cap remains a stopped, censored fixture; the final world snapshot and metrics
replay. It is not a completed survival study. No inventory injection or teleport
is used in either kind of witness.

The four full construction and repair playthroughs run locally; they are not in
CI. Short interface and maintenance checks remain in the fast CI tier.
Matrix/fork tests cover explicit
arguments, metadata, plan visibility and continuation rejection. Current
historical-condition prompt tests check the unaffected default input surface.
All tests use the repository Python environment and `THAW_SIM_BINARY`.

These are interface and example-playthrough checks, not difficulty calibration,
model performance, an architecture comparison or new model admission. New task
cards still need matched competent/naive teams, identifying observations,
minimum effects, holding and their finite failure exit. Required offers and
goals must survive the character budget in the actual chosen task. The
[custom-material examples](custom_materials.md) also complete construction and
quake repair through model-facing calls in both controller setups. These local
playthroughs use the offered custom recipes and observed repair materials.
Held-out research and broader task calibration remain experimental work.
There are zero hosted model requests and zero new model dollars.

The [independent interface review](model_infrastructure_tools_review.md)
accepted the exact producer, independently replayed all five free sessions,
checked actual adversarial requests in both control modes and continued an
enabled checkpoint. Required publication and task-calibration gates remain
separate.
