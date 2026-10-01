# Scientist form trial, 2026-09-27

Decision: reject all three candidate GLB sets. The accepted scientist assets and
viewer code remain unchanged. These images are review evidence, not new
simulation or model results.

The baseline is the integrated native viewer at `c617a803`, binary SHA-256
`dc1606458fc73aea397def318bf04a5ee938d9b46af8c7626c47b7f5e5dae994`.
All captures used the same committed `scientist_ground_stage.json`, SHA-256
`6972493471052794db7175107f9e1cfdca9f70a88d633bf83426ee4276e8b91d`,
tick 105, Scientist 1 follow camera, 1920 by 1080, and a paused replay. The
close capture used zoom 4; the play capture used zoom 2.3. The only candidate
inputs were the three embedded scientist GLBs. JPEGs below are review copies
of the full native PNGs.

| View | Baseline | Trial |
| --- | --- | --- |
| Close camera | [baseline](baseline_close.jpg) | [first oversized gear](rejected_fins_close.jpg), [stronger suit massing](rejected_massing_close.jpg) |
| Play camera | [baseline](baseline_play.jpg) | [stronger suit massing](rejected_massing_play.jpg) |

Exact command, from `thaw-viewer/`, replacing `VIEWER`, `ZOOM`, and `OUT`:

```sh
VIEWER --replay tests/art_fixtures/scientist_ground_stage.json \
  --at-tick 105 --camera follow --follow 1 --zoom ZOOM --paused \
  --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
```

Native PNG SHA-256, before JPEG conversion:

| Image | SHA-256 |
| --- | --- |
| Baseline close | `a89b9c07a2beea7f549dd33a1fa1ff61c3304d2e0dc6bf8064d907335f95163d` |
| First trial close | `5c9adb2aaf68409e4d15bad28b681fb9ccfcb656c1a954153562464e788ac51a` |
| Strongest trial close | `59ed7e081fe50cc3e8811dbe7769baf9eaee7ee8a7cc9aeb2d6741856e846bd2` |
| Baseline play | `96ab7195174b7085a97b772267fc85d5748cf3433ab7f417a7bfb4613ce8` |
| Strongest trial play | `6984f915ef002e1c31655bcff1869334a64ee7a13172b8e787656bfc9fc25bd1` |

The first trial changed the role packs to elliptical vessels and swept fins.
It kept all five glTF clips but put flat wings on the surveyor and prominent
cans on the other roles. The second trial reduced the gear and widened the
skinned suit meshes modestly. Its visual change barely registered at play
scale. The final trial widened the torso, boots, and helmet 17 to 28 percent,
with separate role proportions and smaller muted equipment. It still reads as
the same thin, segmented base character, especially beside the station. The
final trial binary SHA-256 was
`c227e681d505b3dc36c8facf8d4f2335649947b933f147b05ab308e73fe13f89`.
The changed pixels in the final close capture were confined to the actors;
the diff bounding box was `(512, 368, 986, 801)` in the 1920 by 1080 frame.
No browser or frame-time profile was run after the visual rejection.

## What the trial teaches

The current base is a 2022 CC0 Quaternius astronaut with four skinned suit
meshes and five retained clips. Recoloring, vertex widening, and root-attached
equipment cannot produce a convincing new pressure-suit anatomy at this
camera scale. More small boxes and tubes would spend draw calls without fixing
the silhouette. [Kiln's own limitation statement](https://github.com/matthew-kissinger/kiln#uses-and-limitations)
similarly says its named-part procedural workflow is less demonstrated for
detailed characters. [Procedura](https://arxiv.org/abs/2608.26238) and
[Nova3D](https://arxiv.org/abs/2607.22738) support editable, articulated
assemblies especially well for hard surfaces. Their reported results do not
establish that a code assembly makes an anatomically credible suit body.

The next character pass should begin with a better anatomical base and an
actual skinned outer pressure-suit shell. [MakeHuman says its core model
exports are CC0](https://static.makehumancommunity.org/makehuman/faq/can_i_sell_models_created_with_makehuman.html),
while separately downloaded community clothing needs individual rights review.
Use a generated body as an anatomy and weighting reference, author a fitted
helmet, torso, arms, legs, and boots around the body in Blender, and transfer
weights to the finished suit. Give the three roles distinct suit cuts and
equipment seated within shoulder and torso mass. Retarget or author the five
replay poses and inspect walk, work, and repel at matched ticks. Keep editable
Blender source, a GLB and license record, and a bounded triangle and material
budget. Accept only after the same close and play captures, a restricted seat
capture, a motion and clipping review, and WebGL2 timing on this AMD machine.

This recommendation is a source and workflow direction. No MakeHuman model or
other third-party asset was imported into Thaw in this trial.

## NASA Mark III rig trial, 2026-09-27

Decision: reject the NASA-derived v4 candidate. The three integrated scientist
GLBs were restored unchanged. The trial did not change viewer code, simulation
state, replays, or the restricted seat view. The source-controlled
[`build_rejected_nasa_suit.py`](build_rejected_nasa_suit.py) is a reproducible
research recipe, not part of the normal asset build.

The official [NASA Mark III Spacesuit resource](https://science.nasa.gov/3d-resources/mark-iii-spacesuit/)
provided the unrigged sculpt. The pinned source GLB has SHA-256
`885a4a83bd9d18f3886c8201845e384c0a9acb0cb487fb2897846d9f0438ab51`.
The recipe creates a rig in its rest pose, five semantic clips matching the
viewer, role materials, and role equipment. It does not ship the NASA source or
its textures. The candidate exported at about 5 MB per role, retaining the
source's roughly 69,000 polygons because a quick decimation tore the bellows.

NASA's [media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/)
cover 3D polygon and texture data and call for source acknowledgment. They
also prohibit NASA insignia and any suggestion of endorsement in commercial
use. The [NASA 3D Resources repository](https://github.com/nasa/NASA-3D-Resources)
says its materials are free to use; the Mark III page credits NASA and Michael
D. Carbajal. This is NASA media, not a CC0 model. The trial stripped source
materials and carried no NASA logo or insignia in its candidate export. A
future use would still need a per-asset rights check and NASA source credit.

The fixed comparison used the integrated `416c9c9d` viewer baseline, binary
SHA-256 `6e330cc2b78fd1c2f15f5ef161010caca86bd75bce1d14f7a9726704505713d2`,
and candidate binary SHA-256
`0ebf6218bcac73d040d7ba7a12e1cb0488fac3b886d4862a812af0458e24a0fb`.
The same committed `scientist_ground_stage.json` replay ran at tick 105 with
Scientist 1 follow, zoom 4 close and zoom 2.3 play, paused at 1920 by 1080.
Walk samples used ticks 100 and 109. The seat capture used
`session_fog_r60.jsonl` at sequence 3244. Images here are full-frame JPEG
review copies; native PNG hashes are below.

| View | Integrated baseline | NASA v4 candidate |
| --- | --- | --- |
| Close | [baseline](baseline_416_close.jpg) | [candidate](nasa_v4_close.jpg) |
| Play | [baseline](baseline_416_play.jpg) | [candidate](nasa_v4_play.jpg) |
| Restricted seat | Same seat fixture, integrated viewer | [candidate](nasa_v4_seat.jpg) |
| Walk phases | Fixed replay ticks | [tick 100](nasa_v4_walk_100.jpg), [tick 109](nasa_v4_walk_109.jpg) |

| Native PNG | SHA-256 |
| --- | --- |
| Baseline close | `a89b9c07a2beea7f549dd33a1fa1ff61c3304d2e0dc6bf8064d907335f95163d` |
| Baseline play | `74ba0e1def53e9808be223599d25e699463b10d250c8545084702a3bd7f33701` |
| Candidate close | `045185dcdb86f8e4dae34776ffcdbe80c6ad09c20514382aabc9dae3d3da1646` |
| Candidate play | `ea754bfd81cbc2da070a6582d0268dc6717631276b21a75478278464bb08efe2` |
| Candidate seat | `70f5400d01a3044a8184f5792beab975d49b498ba46e14c9e92ae695756a486a` |
| Candidate walk tick 100 | `3aa5a46307bb1dccab58742bc76a594f242e5d5f4f6422d25c575906cfafe810` |
| Candidate walk tick 109 | `ba16f33a3b1c89abbac5ff29bfbc0411b486c6a5dcb7b7401f2bade2e85eea91` |

The new sculpt gives the boots, bellows, visor, and torso a coherent pressure
suit form, and darker bellows improved the v4 value pattern. At play zoom,
however, the three broad cuts are nearly identical. The pale arms dominate
their role colors, and the original slimmer rigs have sharper panel and action
readability. The source's separate glove and open sleeve also leave a visible
wrist seam in the close and moving poses. A rigid cuff and a glove offset were
tried in Blender; both looked worse and were removed. Native/WebGL2 frame-cost
profiling was not run after this visual rejection.

The next attempt needs a slimmer base with a real humanoid rig, distinct role
cuts, and fitted hard and soft pressure-garment parts. [Quaternius Universal
Base Characters](https://quaternius.com/packs/universalbasecharacters.html)
is a possible CC0 anatomy and rig foundation, subject to a fresh source check.
The acceptance gate remains the same fixed close, play, restricted seat, and
motion captures, followed by native and WebGL2 frame-cost checks.

## Slimmer-source and fitted-shell follow-up, 2026-09-27

Decision: reject all three follow-up constructions and retain the integrated
Quaternius astronaut GLBs. Neither a new anatomy source nor a front-plate
overlay cleared the fixed game-camera comparison. No candidate geometry or
material is part of the shipped viewer. Because the visual gate failed, these
trials did not proceed to WebGL2 or frame-cost profiling.

The [Quaternius Universal Base Characters standard pack](https://quaternius.com/packs/universalbasecharacters.html)
is CC0; the downloaded ZIP SHA-256 was
`fdbf1804c90dfc1ea03e992bff7da2dfd1a79318e13270a660180f9308455f40`.
Its humanoid rig and slender proportions looked useful, but a first Blender
cut-shell experiment left exposed body contours, ragged plate boundaries and
oversized toes. [The stage preview](universal_base_cut_shell_preview.jpg)
records that early rejection. The underlying unclothed body was never
exported to Thaw.

The [Quaternius Modular Character Outfits Fantasy standard pack](https://quaternius.com/packs/modularcharacteroutfitsfantasy.html)
is also CC0; the downloaded ZIP SHA-256 was
`c3468b18871cc8c8f05ab14df7712baf22cb9f389cbd870babf130e595187f70`.
Its male and female ranger outfits gave us narrow animated bodies with real
cloth folds and boots. The trial recolored their atlases, added compact role
gear and exported the five expected clip names. At 1080p the silhouettes were
more human, but the hood, buckles, tunic and leather boots read as fantasy
rangers carrying instruments, not polar field scientists. The candidate
viewer binary SHA-256 was
`9ac7129bf36d73b95099dc3601edd550e8ba492af518d01dcc4feb83083bf4c1`.

The final trial kept the accepted Quaternius astronaut rig and clips. It
transferred source skeleton weights to curved chest, sternum and waist plates
over the existing suit, then exported three role colors and the original role
equipment. The native candidate binary SHA-256 was
`946cbea426e9de94681d54663c3afeeb4ac247a23b7287362bfe09e43d989aec`.
In the actual play shot the plates flatten the suit front and hide the source
panel structure. They barely alter the role silhouettes. The accepted rig is
stronger than this overlay.

The same-scene integrated baseline viewer binary was built from `e84f0ee7`,
SHA-256
`e167735b8aff0ee812e5f151ac3e871757ec1d7a96e824ac849fa70bdb686b96`.
The unchanged scientist assets and the integrated corridor scene match the
`b6a1b56d` candidate branch. All follow and play shots use the same replay,
tick 105, Scientist 1 follow, 1920 by 1080, and zoom 4 or 2.3 respectively.
The restricted seat shots use `session_fog_r60.jsonl` at sequence 3244. JPEGs
are full-frame review copies of native PNG captures.

| Camera | Integrated scientist | Ranger outfit | Fitted shell |
| --- | --- | --- | --- |
| Close | [baseline](integrated_corridor_close.jpg) | [trial](ranger_outfit_v1_close.jpg) | [trial](fitted_shell_v1_close.jpg) |
| Play | [baseline](integrated_corridor_play.jpg) | [trial](ranger_outfit_v1_play.jpg) | [trial](fitted_shell_v1_play.jpg) |
| Restricted seat | [baseline](integrated_corridor_seat.jpg) | [trial](ranger_outfit_v1_seat.jpg) | [trial](fitted_shell_v1_seat.jpg) |

| Native PNG | Baseline SHA-256 | Ranger SHA-256 | Fitted shell SHA-256 |
| --- | --- | --- | --- |
| Close | `57c7543169a583ea3744589c566bebdb0c16aceffa0ec5bd6ac5b2f4ddb2ff83` | `0077be3cae2569e954b5ef063351db8b9f71c090cd3d04cf5eb70ccdfb58036b` | `633c282088ad5c4846e1e4be5ef4a5104373b2336ea746ff680c7db9d26fc3d5` |
| Play | `a5123cb6b4a9e05505c3583eb18a1276f8ba7db4e64b35ea0ae101e9a92579b5` | `c21b9efb4147d47456f857bf39a0aee5315813955da6f296db8cda15a37cdb3c` | `7008a3d468dcad9d5e23df18a9dff94112fcdb0142a98470c6ad6f52ffe6a432` |
| Restricted seat | `d6d46e9985fcbcd0da75244300562d6090a7a91ddf8937b7a34a2ab0aeb84ed8` | `cbb7b50654cb198b97e2e40d9ca2a1ddfcb525ece8de1dd3df798355f156a23d` | `363bdd60457297fb851cf3610ce8609419d3df5327118868db23667c68b3ad30` |

This completes the bounded replacement-source trial. A later character
program would need a purpose-built pressure garment with rigged seam
continuity, not another recolor, overlay, or fantasy outfit conversion. It
should be budgeted and judged against the current production rig at the
30-to-80-pixel play scale before replacing it.

## Retained-rig role outline and motion, 2026-09-27

Decision: reject this final bounded character pass. The trial attached a
lidar wand, weld driver, and sample probe to the existing rig's lower-arm
bones and adjusted the Walk and Interact arm quaternion curves by role. It
kept the same action names, timing, source meshes, and role packs. The native
release binary SHA-256 was
`04a50c0f37adf3ba1790073630c038bce7e76f9475ffec6343b1183001ccce8c`.
The [close](role_outline_v1_close.jpg), [play](role_outline_v1_play.jpg), and
[walk tick 109](role_outline_v1_walk109.jpg) captures used the same fixed
stage and camera as the integrated baseline above. Their native PNG SHA-256
values were `b5feeef97786951874894660aeeb0dde80a62d3f0105df8f1c125a49939e0270`,
`723c43a8edfe2357d7e74add61f553b7986b8c6476be421623dfc3c1d2de49b9`,
and `113cf48479cb903854c9c3b7bb98871d81ca5dee60869440e0fb3963fd35ce59`.
At play scale the new tools are only a few pixels wide. The original square
packs still dominate the outlines, and the survey rod projects horizontally
from the hand in the stage pose. The gait changes are too small to identify
the roles at normal scale. The candidate was removed without a browser or
frame-cost run. The integrated GLBs remain the better production choice.
