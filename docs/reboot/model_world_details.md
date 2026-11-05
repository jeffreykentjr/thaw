# Visible world details for model tools

New free mechanic experiments can pass `--world-details` to `llm_agent.py`, or
`--llm-world-details` to `run_level_matrix.py`. This is an opt-in observation
surface. Declare it before calibration and keep it fixed across matched teams
and model conditions. Construction, repair and maintenance actions are enabled
separately with `--infrastructure-tools`; see the [model-control guide](model_infrastructure_tools.md).
Historical runs and the observation-only supply screen use the default surface.

With research enabled, the model's initial instructions include the scientist
registration's public research graph: prerequisites, deposit triggers, choice
groups and visible effects. Effects marked hidden remain absent until the
team commits and receives the existing discovery observation.

The model runner ordinarily renders the legacy JSON surface. That omits fields
which the human interface already uses: visible structures, build and repair
offers, delivery and structure-goal progress, local weather and pollution.
Successful UI use therefore does not show that a model experiment received the
same information. The option uses the existing acting-seat world-detail
renderer, with visible route speed effects added to that surface.

When present in the acting scientist's filtered wire observation, tool results
can include:

- Own position, visible structures, affordable/unlocked construction choices
  and repair targets with their required materials.
- Visible delivery, structure and structure-health goal progress.
- Committed research nodes and effects the team has actually revealed after
  commitment. Uncommitted hidden effects stay hidden.
- Local terrain, pollution, active weather and weather energy drain.
- A visible route's movement-speed multiplier and active slowdown's exclusive
  end tick. These come from the observation, not a future schedule.
- Visible resource recovery pulses, local seasonal periods and multipliers,
  full longer cycles and the current named season when supplied by the wire.
  The existing `regen_rate` remains the current effective continuous rate. A
  zero rate is not proof that future continuous growth or a pulse is absent;
  the observation does not expose the underlying base rate during dormancy.

Recovery and season fields are forwarded only from the acting scientist's
visible resource rows. They appear only with `--world-details`; the default
surface and nodes without those fields keep their existing shape. This changes
the detailed input contract for episodes that expose these fields. Reproduce
earlier traces with their recorded producer and calibrate new comparisons on
the inputs they will actually use.

For experiments that need finer navigation or wildlife geometry, add
`--world-geometry` alongside `--world-details`, or use the corresponding
`--llm-world-geometry` matrix option. It forwards visible resource and fauna
positions and each visible route's endpoints and current thaw level. The flag
is recorded in traces and manifests, treated as a historical-registration
divergence and fixed across fork continuation. Without it, the detailed surface
retains its prior geometry shape. These are acting-seat wire observations,
not spectator truth or another scientist's view.

The option does not combine another scientist's view or read unseen zones from
the episode configuration. The same character budget and structural truncation
apply; traces retain the sections that were dropped. A task still needs a
witness that its required observations actually reach the controller before the
relevant decision. Enabling the option does not establish mechanic difficulty,
information sufficiency or a completing reference policy.

An enabled trace header records `world_details: true`; an enabled batch records
it in `llm_instrument`. The historical paper registration treats the option as
an instrument divergence. Fork/resume compares the option as part of the
saved arguments and rejects changing it across a continuation. Default argument
and header shapes stay unchanged.

The live fake-provider check in `tools/baselines/test_llm_agent_fake_loop.py`
advances the existing cold-snap episode into active weather and verifies the
actual rendered response with the option off and on. The same suite runs the
hidden research example through ordinary movement,
gathering, processing and deposit calls. Its outcome reaches the model after
commitment, with no effect revealed beforehand. Acting-view checks in
`openreward/test_observation_action_offers.py` cover pollution, construction and
hidden-teammate decoys. These are free interface checks, not task calibration
or model results. Weather, pollution, construction and repair retain their
experimental admission gaps in [the research program](headless_validation.md).
The fake-provider suite also checks a named season transition and a generated
recovery pulse through actual tool results, with the option both off and on.
Short live checks cover route and resource geometry and stalker position with
the geometry option off and on, alongside a hidden-teammate decoy in the
renderer test.

An eight-episode role-handoff rehearsal, repeated with the geometry flag off,
retained identical prompts, views, action schedules, tool outputs and outcomes
under both timing pools. Its traces and comparison are in the private
[run archive](run_archive.md) under `geometry-compat-20261103`. This is a
focused compatibility check, not a new role calibration.
