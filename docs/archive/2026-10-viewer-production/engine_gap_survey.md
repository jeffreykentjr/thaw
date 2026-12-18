# Engine gap survey: what Bevy lacks, what plugs in, and what to do next

Written 2026-10-04 from `main` at 07eee2598. This is a survey, not a plan of
record. It compares the viewer with what full engines (Godot, Unity, Unreal)
give a game team, lists the open-source pieces that close the gap, and ranks
the opportunities. It assumes the following owner framing:

- Thaw is a tool for measuring agent performance across scenarios. The scope
  of the arXiv paper is largely the product.
- Polish and human and agent co-play are worth doing because co-play needs
  humans who will actually join.
- Thaw stays on Bevy. No other engine is adopted for any part.
- Agents build the game tech, so the survey favors what an agent can write,
  test and check headlessly: code, data assets, scripted Blender and openly
  licensed libraries. It does not favor tools for human asset editors.
- Isometric is the main view. First person is an alternate playback and view
  mode, used for replay first and then for human play and watching an agent
  play. It is worth making good, but it is not the game.

Crate versions and licenses were checked on the web on 2026-10-04 unless
marked "verify". Check each one again before adding it as a dependency.

## 1. Where the platform stands

Recent work:
- `main` has 52 commits since 2026-09-20.
- Until October 2 they were mostly simulator and creator mechanics.
- Since October 3 they cover:
  - the human seat;
  - first-person equipment and animation;
  - self-play that drives the real keyboard and mouse (see
    [selfplay.md](../../play/selfplay.md)).
- No commit touched physics.

What the viewer is:
- About 65,000 lines of Rust in `thaw-viewer/src`, with 340 tests. About 40%
  of it is UI, HUD and analysis overlays.
- It draws a replay of a 2D, tick-based simulation:
  - Every motion is a position interpolated between ticks, plus procedural
    action "beats" (`fx/beats.rs`, `fx/bones.rs`).
  - Nothing moves, collides or touches anything on the viewer side.

Rendering:
- Bevy PBR plus a custom seven-layer terrain shader
  (`art/iso_thermal_material.wgsl`).
- Cascaded shadows: two cascades native, one on WebGL2.
- Distance fog, a procedural environment cubemap, bloom and color grading, all
  tuned in `assets/look.ron`.
- Off or absent: SSAO, TAA, a real atmosphere, global illumination and mesh
  LOD.

Assets:
- 25 GLB models, built by about 43 Blender scripts under `tools/viewer/`.
- Materials come from an offline PBR bake
  ([MATERIALS.md](../../../tools/viewer/MATERIALS.md)).
- Textures are mostly 512 px.
- Scientists, stalker and leviathan are TRELLIS.2 reconstructions on
  Quaternius CC0 rigs; the grazer and the station are procedural Blender
  builds.

Animation ([animation.md](../../play/animation.md)):
- Clips play through Bevy's `AnimationGraph`, with no state machine, blend
  space or crossfade.
- Actions without a clip are faked with bone offsets.
- No IK and no run clip.
- Creatures walk through scientists, because nothing does avoidance.

First person ([first_person_camera.md](../../reboot/first_person_camera.md)):
- What works:
  - It shows only what the seat knows.
  - It has no voids at eye level.
  - It gives HUD-free dataset frames that are identical on every run.
- What the owner rejected on October 4 ([first_person_equipment.md](../../play/first_person_equipment.md)):
  - The arm, the instrument and the untextured surfaces.
- What else is wrong:
  - Fingers are rigid.
  - Contact, handoff and construction have no visible motion.
  - Scale reads wrong at eye level: crystals tower, and the ground is flat
    and empty near the camera.
  - The camera clips into creatures.

Strengths that matter more for a benchmark than any engine feature:
- deterministic replay that is honest to each seat;
- self-play through the real input path on native, WebGPU and WebGL2;
- generated worlds of 3 to 128 zones;
- pixel dataset export;
- the capture and judging tools.

Not yet done:
- No human has playtested ([playtest_handoff.md](playtest_handoff.md)).
- Hosted play has not started ([README.md](play_roadmap.md)).
- The [visual inventory](../../play/visual_gameplay.md) lists 18 player-action rows and
  16 world-change rows with visual gaps.

## 2. Diagnosis

### First person has a motion problem, not a polish problem

Shipped first-person and third-person games feel physical because the body
moves continuously:
- it anticipates;
- the hand reaches the object at the moment of contact;
- the motion follows through;
- the camera leads its turns.

Thaw has coarse positions and discrete action ticks, and each missing motion
has been patched as a separate beat. The visual inventory shows that this does
not converge: each accepted fix reveals the next gap.

What is missing is one deterministic layer that turns a recorded trajectory
and its action log into continuous motion. It covers:
- smoothed paths;
- approach and stop;
- a reach timed to land on the action tick;
- IK onto the node or structure;
- carried items parented to the hand;
- a smoothed head and camera.

Because it reads only the recording:
- Playback, agent spectating and pixel datasets stay deterministic.
- A live human seat runs the same layer, with a short look-ahead from the
  queued command.

### The work is optimized one change at a time

Each change is reviewed on its own and recorded as "accepted, X remains open".
Game teams avoid this with a production ladder:
1. A rough greybox pass for feel.
2. One vertical slice taken to a fixed, external quality bar.
3. Then scaling out.

Two things would make that ladder work for agents:
- A small set of reference frames and clips from shipped games, kept in the
  repo, so judges compare against a real bar rather than only the internal
  art bible.
- Motion-level tests alongside still-image judging:
  - hand-to-target distance at the action tick;
  - foot slide;
  - camera angular velocity and jerk;
  - creature and scientist overlap.

### For agent-built art, reuse and rules beat authoring

Agents are good at:
- code and data files;
- scripted Blender;
- bringing in openly licensed libraries.

They are weak at:
- hand-sculpting;
- hand-animating.

Hand-tuned bone offsets and bespoke rigs play to the weakness. The better
route is:
- Library animation clips on the rig the scientists already use, with IK
  for contact.
- Scatter and dressing generated by rules from the simulator's own masks.
- Generated meshes only for the hero creatures.

### Humans need more on top of the benchmark

The benchmark already has the material that makes cooperative games
interesting:
- each seat knows something the others do not;
- reports can conflict;
- the clock is an adversary;
- communication is constrained;
- creatures threaten the team.

What humans need on top of that:
- stakes they can see;
- agent intent they can read;
- a ping vocabulary that humans and LLMs share;
- feedback tied to observed events;
- an LLM crew that comes across as characters on the radio.

Each of these is also a scenario variable the benchmark can measure.

## 3. The Bevy gap and the crates that close it

What Bevy itself shipped from 0.17 to 0.19:
- contact shadows;
- physically based SSR;
- rectangular area lights;
- a raymarched atmosphere with configurable scattering;
- DLSS;
- the BSN scene macro;
- the Feathers UI widgets.

Limits of what shipped:
- The atmosphere needs compute shaders, so it runs on WebGPU and native but
  not WebGL2.
- Solari ray-traced GI exists but is experimental and needs hardware ray
  tracing.
- Bevy still has no built-in physics, animation state machine, IK,
  retargeting, terrain or scatter system.

Bevy 0.20 is at release candidate 2 (2026-09-28). Plan an upgrade window
after the crates below port, rather than chasing it now.

| Area | Bevy 0.19 alone | Gap against full engines | Closed by |
|---|---|---|---|
| Rendering core | Strong for a stylized look | Small; portable GI is missing | Built-in SSAO, TAA, atmosphere and contact shadows, enabled per renderer tier |
| Animation | `AnimationGraph` blending only | Largest: no state machine, blend space, IK or retargeting | bevy_animation_graph, bevy_mod_inverse_kinematics |
| Physics | None | Missing | Avian, for presentation only |
| Effects | Our CPU particle system | Density and GPU effects | bevy_hanabi on WebGPU and native |
| Audio | kira, used directly | No HRTF or reverb | bevy_seedling |
| Terrain and scatter | Our own meshes and shader | No rule-based scatter system | Rules from simulator masks |
| Avoidance and paths | None | Creatures overlap scientists | landmass, rerecast |
| Many agents | Automatic batching | No LOD or crowd animation | `VisibilityRange` LOD, vertex animation textures |

## 4. Open-source pieces to plug in or follow

All are MIT or Apache-2.0 unless noted.

### Animation

- [bevy_animation_graph](https://github.com/mbrea-c/bevy_animation_graph)
  (Bevy 0.19; API not yet stable):
  - state machines, blend spaces, two-bone IK and look-at;
  - graphs are asset files an agent can write.
- [bevy_mod_inverse_kinematics](https://lib.rs/crates/bevy_mod_inverse_kinematics)
  0.12 (Bevy 0.19): feet on terrain, hands on tools and targets.
- [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html):
  - CC0, more than 120 clips, built for the same rig family as the
    scientists;
  - covers run, crouch, kneel, carry, push and interact.
- [100STYLE](https://github.com/orangeduck/100style-retarget) (CC-BY-4.0):
  styled walks such as tired, cold or injured.
- [Kimodo](https://github.com/nv-tlabs/kimodo):
  - NVIDIA text-and-constraint-to-motion, for verbs such as sampling and
    drilling;
  - code is Apache-2.0, and the weights use NVIDIA's open model license
    (verify their terms before use).
- Avoid AMASS and LAFAN1, which are licensed for non-commercial use only.

### Physics, effects and audio

- [Avian](https://github.com/avianphysics/avian) 0.7 (Bevy 0.19), for
  presentation only: held-object sway, debris, quake rubble and fauna
  recoil. The simulator stays authoritative.
- [bevy-tnua](https://github.com/idanarye/bevy-tnua) or
  [bevy_ahoy](https://github.com/janhohenheim/bevy_ahoy), only if live
  first-person movement later becomes continuous.
- [bevy_hanabi](https://github.com/djeedai/bevy_hanabi) 0.19, for steam,
  spray, blizzard and quake dust. It runs on WebGPU and native. Keep our CPU
  particles as the WebGL2 tier.
- [bevy_seedling](https://github.com/CorvusPrudens/bevy_seedling) 0.8,
  built on the Firewheel engine: positional radio and creature calls, with
  HRTF and a web backend.

### Readable agents and co-play

- [landmass](https://github.com/andriyDev/landmass) or
  [rerecast](https://github.com/janhohenheim/rerecast), for avoidance and
  local paths. rerecast has a deterministic `libm` mode.
- [bevy_mod_outline](https://github.com/komadori/bevy_mod_outline), to make
  interactables and crew stand out (the Bevy 0.19 version needs a check).
- [bevy_yarnspinner](https://lib.rs/crates/bevy_yarnspinner) 0.9, for
  scripted radio, briefings and a tutorial.
- [lightyear](https://github.com/cBournhonesque/lightyear) or
  [bevy_replicon](https://github.com/simgine/bevy_replicon), later, if
  hosted seats need client prediction.

### Assets

- Poly Haven, ambientCG, Kenney and KayKit (all CC0): higher-resolution
  surfaces, rocks and props for eye level.
- [TRELLIS.2](https://huggingface.co/microsoft/TRELLIS.2-4B) (MIT, already
  in use) for hero meshes.
- [UniRig](https://github.com/VAST-AI-Research/UniRig) (MIT) for
  automatic rigging. Verify that its skin-weight checkpoint is released.
- Material Maker (MIT), whose material graphs are files an agent can write.
- Avoid Hunyuan3D, whose license excludes several regions.

### References to study

Procedural generation:
- Tiny Glade, a shipped game built on Bevy. Its developers describe many
  small rule-based generators, each written for one element, rather than one
  general system
  ([interview](https://80.lv/articles/exclusive-tiny-glade-developers-discuss-bevy-proceduralism-publishers-cozy-games)).
- The Unreal 5.7 PCG framework, as a design for rule-based scatter graphs.
- Hydraulic erosion (Sebastian Lague).
- Domain-warped noise (No Man's Sky).
- Wave function collapse and irregular grids (Townscaper), for outposts.

Motion:
- The motion-matching write-ups by Daniel Holden (orangeduck), and Ubisoft's
  learned motion matching, for the trajectory-to-motion layer.

Agents playing alongside humans:
- [SIMA 2](https://siliconangle.com/2025/11/13/google-deepminds-sima-2-agent-learns-think-act-inside-virtual-worlds/):
  an agent that explains its plans and works with people.
- [Project Sid](https://arxiv.org/abs/2411.00114): fast and slow modules
  across a thousand agents.
- [Overcooked-AI](https://pypi.org/project/overcooked-ai/): agents trained
  only with other agents fail with humans, and human-partner data fixes it.
- Melting Pot, Craftax, and the 2026 cooperation benchmarks
  [CollabBench](https://arxiv.org/abs/2606.05793) and
  [EmCoop](https://arxiv.org/html/2603.00349v1).

## 5. Opportunities, ranked for the benchmark and co-play

### 1. Trajectory-to-motion layer, playback first

A deterministic system that turns the recorded path and action log into
continuous motion:
- smoothed paths;
- approach and stop;
- a reach and contact timed to the action tick, with IK onto the target;
- carried items in the hand;
- handoffs between scientists;
- a smoothed head and camera that frames creatures without clipping into
  them;
- avoidance.

One layer improves first person, isometric, agent spectating and the
datasets at once.

### 2. Animation from libraries

Quaternius clips on the existing rig, with bevy_animation_graph for states,
crossfades and IK. Retire the bone-offset beats as their clips arrive.

### 3. Motion tests and an external quality bar

- Motion metrics in the self-play and capture checks:
  - contact error;
  - foot slide;
  - camera jerk;
  - overlap.
- A small reference set from shipped games for the judges.
- One mission taken to that bar before content scales.

### 4. Eye-level layer for first person

- Near-camera scatter and decals generated from simulator masks, so they
  stay honest to the seat.
- CC0 high-resolution surfaces up close, and scale fixes.
- The Bevy atmosphere on WebGPU and native, with the current cubemap on
  WebGL2.
- GPU particles with the CPU fallback.
- A simpler, deliberate glove and tool design.

### 5. Readable agents

- Intent and plan bubbles.
- A ping vocabulary that humans and LLMs share.
- Radio personas and voices.
- Visible stakes: damage states, floods, and creature retreat with physics.

Each element is also a scenario variable. Channel richness, for example, is a
measurable communication condition.

### 6. Scale and speed

- LOD, instancing and vertex-animation crowds for many agents.
- Real-time pacing with humans and faster-than-real-time pacing for runs with
  agents only.
- Replay that skims long agent episodes.

### 7. Spatial radio audio

Positional radio and environment cues with bevy_seedling. This is a small
change that matters for co-play.

### 8. Early human playtests

Two or three people play the vertical slice. This is the real test of
whether humans will join, and it starts the human-partner data that the
Overcooked-AI results say agents need.

### 9. A Bevy 0.20 upgrade window

Upgrade once the crates above have ported.

## Checks for any follow-up

- `tools/viewer/check_viewer.py` passes.
- Self-play through real input wins on native, WebGPU and WebGL2.
- The seat-honesty and determinism tests for captures pass.
- The new motion metrics pass.
- Human playtesting remains a later acceptance activity. The owner deferred
  it on October 3; it does not block the engineering and actual-input checks.
  Use the [production course](production_course.md) for current delivery order.
