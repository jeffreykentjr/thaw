# Human play and hosting

For the implemented local commander and single-scientist modes, start with
[Direct the expedition](../../play/continuous_play.md). The
[world authoring guide](../../../tools/worlds/README.md) covers generated levels,
custom resources, species, and presentation packs.
[Offline surface materials](../../../tools/viewer/MATERIALS.md) covers asset authoring.
[Scientist motion](../../play/animation.md) describes recorded gait and its remaining limits.
[Motion reference bar](../../play/reference_bar.md) gives the measured motion baseline and its targets.
[Gameplay visuals](../../play/visual_gameplay.md) inventories action and world-change
feedback, including the unfinished first-person arm, tool, and materials.
[The production course](production_course.md) sequences complete scene,
equipment and gameplay improvements across distinct worlds.
[Presentation physics](../../play/presentation_physics.md) covers quake rubble, cargo
sway and repel recoil.
[Positional sound](../../play/audio.md) covers the first-person listener, distance
filtering, the station reverb and where radio voices come from.
The [delivery record](../../play/richer_worlds.md) records engineering checks and the
human and visual release gates.

As of October 1, 2026, Thaw has a playable single-scientist browser seat and a
substantial simulation, but it has not yet demonstrated a complete game that a
new human can learn and enjoy. The next product is a public demo with commander
play, followed by public and private games for humans, scripted players, and
external agents. Optional site-funded LLM teammates come after that foundation.

This directory records the intended work, not a shipped hosting service. The
research interfaces remain available for people who download and run Thaw.
The public site will expose player capabilities, not research administration.

## Read by responsibility

| Document | What it covers |
| --- | --- |
| [Thaw gameplay and client](thaw.md) | Continuous realtime sessions, commander knowledge, standing orders, controls, difficulty, tutorials, and gameplay interfaces |
| [Controller grants in a local team session](../../play/controller-grants.md) | A shared-tick session wrapper that validates which scientists each controller may command and observe |
| [Byplay 2.0 game server](byplay2.md) | Accounts, rooms, browser and agent flows, worker supervision, Rust versus Phoenix, and reuse from Byplay and C-note |
| [Hosting cost reference](hosting_costs.md) | Portable deployment, AWS options, infrastructure and traffic sensitivity, and capacity measurements still needed |
| [LLM-player cost reference](llm_costs.md) | Historical Bedrock player usage, failed-attempt costs, small-to-frontier repricing, and limits of the estimates |

## Product decisions

- Public demo first. A human study is a separate, later activity.
- Commander is the default: one player can direct several scientists. A
  single-scientist role remains available for cooperative play.
- Commander sees combined team knowledge, including its visibility limits and
  memory. It does not receive omniscient spectator state.
- Public games run continuously. Pace is fixed before launch; players cannot
  pause or change speed. Easy, Medium, and Hard combine pace and world pressure.
- Guests can play immediately. Accounts add durable identity, progress, and
  history. Both public rooms and private invitation rooms are supported.
- Scripted teammates are the inexpensive default. External bots have the same
  player interface as humans. Site-funded LLM teammates are an optional later
  feature with explicit quotas and spending limits.
- OpenClaw and other agents can discover, create, join, ready, play, reconnect,
  and read results through the player API. The site is not a modding or
  researcher-control platform.

## Ownership boundary

| Thaw owns | Byplay 2.0 owns |
| --- | --- |
| Game clock, action landing, and reusable session execution | Worker allocation, supervision, lifetime, and resource limits |
| Commander projection, scientist control grants, orders, and messages | Identity-to-controller binding, room membership, and reconnect credentials |
| Preset gameplay data and tutorial objectives | Room preset selection and tutorial entry or saved progress |
| Viewer, game help, action explanations, and debrief presentation | Website shell, account and lobby UI, and durable results |
| Built-in player policies and reusable LLM controllers | Provider credentials, allowed models, admission, and spending caps |

Thaw must provide its gameplay features without Byplay. The server supplies
authorized controller assignments and launch settings, then invokes Thaw's
session interface. It must not implement a second game clock or macro engine.

## What is ready and what is missing

The [viewer](../../../thaw-viewer/README.md) already supports native and browser
rendering, restricted seat observations, direct action gestures, a short queue,
reconnect, and replay. The [Python environments](../../../openreward/PYTHON_API.md)
provide separate scientist observations and existing macro support. The
simulator itself already has realtime execution.

The legacy human-seat runner retains its research clocks. The new local
launcher uses one continuous session clock, commander grants, cancellable
standing orders, construction and repair, and the same restricted views in
both cameras. Its curated missions have scripted initial-state wins and exact
replay checks. See [the local player guide](../../play/continuous_play.md).
Hosted multiplayer, accounts, and room supervision remain planned. A title
screen or a scripted win is not evidence of a successful novice tutorial. The
[viewer sprint handoff](../../reboot/VIEWER_HANDOFF_2026_11_10.md) records the visual work;
human Training playtesting is deferred to a later milestone at the owner's
request on October 3 and does not block the local engineering delivery.

## Delivery sequence

Estimates are engineering days for one developer familiar with the repository.
They include focused tests and integration, not art production, recruiting
players, or waiting for feedback. Work can overlap, but the gates cannot.

| Outcome | Owner | Estimate | Release gate |
| --- | --- | --- | --- |
| Local continuous commander game with standing orders | Thaw | 7 to 12 days | Human and scripted clients share the clock; legal commands replay at recorded landing ticks; unseen state stays hidden |
| A learnable game with tutorial and difficulty presets | Thaw | 7 to 12 days | At least four of five fresh players complete the introduction without coaching and can explain the next objective |
| Guest demo, private rooms, and complete player API | Byplay 2.0 | 10 to 15 days | A browser player and API player complete a mixed game, including reconnect and results |
| Public rooms, optional accounts, and operational hardening | Byplay 2.0 | 8 to 12 days | Abuse limits, capacity admission, backup restore, worker failure, and deployment drain are exercised |
| Optional capped LLM teammate | Both | 5 to 8 days | Real-clock latency and cost measured; failed calls and caps cannot stall the world or leave uncontrolled spend |

Allow roughly four to six calendar weeks for a focused guest demo and eight
to twelve engineering weeks for the fuller public offering, including the
integration allowance beyond the individual work estimates. These are planning
estimates, not completion promises. Avoid adding paid inference to basic
playability testing: scripted players can exercise every player flow.

## Launch decision

The recommended baseline is a Rust/Axum Byplay 2.0 server, the existing Bevy
viewer, and a reusable Thaw session worker. Start with a portable single-host
deployment and measured room limits. The infrastructure planning range is
roughly $70 to $130 per month before inference; sustained demand may justify
larger hosts or a worker pool. The two cost references explain the assumptions
and the much wider range introduced by LLM players.

The older [client plan](../../reboot/client.md) and
[human-seat implementation record](../../reboot/human_seat_design.md) remain useful
for what was built. This directory is the current source for the human and
hosted-play direction.
