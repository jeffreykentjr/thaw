# Resource discovery without removing the world

Public node discoveries previously exited the viewer's Ready state. That
removed the terrain, decoration and controls before rebuilding them. Two
private native prefixes reproduced a black world with a continuously visible
HUD for 3.10 and 2.95 seconds. Keeping old ground handles did not help: the
primary terrain entity was absent during Waiting, even though its current
ground key was already cached. Actual mesh height and the public sampler
agreed within 0.00000494 world units when the surface was present.

The frozen diagnosis, commands, source bindings, original videos and failed
instrumentation are recorded once in
`~/Documents/scratch/thaw-human-ping-input/.cache/black-probe/round3/README.md`.
Those intentionally aborted prefixes establish a lifecycle defect, not mission
or rendering acceptance.

## Connected correction in review

Same-session node growth keeps Ready, the static scene and its controls.
Replay generation still advances so derived caches invalidate. Node chips,
resource sites, weather and biome-dependent decoration refresh idempotently,
one zone group per frame. Chip fans replace only their resource children because
their spacing depends on the total ordered node count. Station and zone roots
remain installed. New sessions, explicit resets and rejected capacity retain
the existing scene cleanup.

The dependent inputs are public resource records and ordered public regions.
Biome changes can affect neighboring placement heights and the research
transect, so decoration refresh uses that full region context. Current fog,
quantities and time continue normally. Required pending layers block geometry
readiness; never-seen optional layers do not delay the restricted view.

Targeted production tests verify that real seat ingestion does not schedule
a Ready exit on discovery, that chip refresh preserves static zone entities,
reflows the fan to the direct final-map result, and leaves no duplicate chips.
Additional tests cover required-fog readiness and cancellation of old work.
These checks do not establish complete scene equivalence or actual-play quality.

## Replacement visibility repair in review

Independent lifecycle review found that completed resource and decoration
replacements could remain hidden after fog stopped changing. Newly added
dressing, colonies and geothermal sites now initialize visibility from the
current public fog. Remembered regions keep their decoration; a geothermal
resource still requires current node visibility. Biological resource roots
continue to follow the public stock at the displayed tick, including refill
and rewind.

`cargo test queued_layers` in `thaw-viewer/` runs the production world and
layer builders with visibility updates before and after deferred construction.
The checks cover existing and newly required layers, unknown fog, remembered
resources, refill, idempotence and reset while work is queued. Restoring the
old fog-only update guards makes those regressions fail. Independent review of the repaired visibility source passes. Integrated
renderer checks remain required.

## Remaining work

Discovering geothermal resources in public zones 1 and 2 can change the
analytic base height, coastal uniforms and horizon. This first correction
stage marks that replacement pending and keeps capture readiness false.
The general path must prepare the replacement and its metadata before swapping
the installed surface.

The next source stage publishes a renderer-only installed terrain snapshot
only when its actual primary drawable and nonempty mesh are present. Its
inputs come from the primary entity's constructor stamp; pending layout or
unapplied region metadata cannot relabel an existing old drawable. Applied
regions are stamped only after actual mesh height edits succeed. Ground
sampling uses that map and its applied region shapes, intersected with the
caller's current fog permission. It does not read newer pending biome shapes.
Live records, quantities, visibility and ticks continue to update. The eye
history's cache key includes the installed revision; resets and removed primary
meshes invalidate the snapshot. This stage does not yet finish thermal
replacement, and its pending readiness remains false.

An isolated production-camera regression first reproduces premature current-map
sampling over an old mesh, then verifies 16.500015 world units of actual triangle
clearance after publication, against the unchanged 16.5 target. Missing,
mismatched and empty primary meshes cannot publish. The existing-drawable
negative preserved the premature metadata height change from -2.6971247 to
19.45723 before constructor binding; it now retains the old sampler and rejects
unapplied known-region metadata without advancing the installed revision. Other negatives cover
newer pending region inputs, restricted permissions and reset. The new fixture
runs the current test executable with an exact test selection in a child process
because production palette settings are global. The original concurrent-suite
failure is retained at
`~/Documents/scratch/thaw-seat-thermal-refresh/.cache/thermal-refresh/check-foundation-1.log`;
existing private-view equality tests remain unchanged.

Readiness also checks the actual required public layer root visibility and
primary drawable/upload. A finished queue cannot make a hidden known root or a
visible forbidden root complete.

Independent installed-height review then reproduced four further failures: a
hidden primary was accepted, a required hidden eye layer was accepted, forbidden
eye detail was accepted, and removing the primary mesh while fog knowledge
changed retained stale height inputs. The rejected source and four executable
failures are preserved in
`~/Documents/scratch/thaw-seat-thermal-refresh/.cache/thermal-refresh/foundation-review-85/`.
The repair validates actual primary presence even when a fog patch cannot
complete. Eye layers use the production fog and thaw visibility policy; correct
frost or meltwater hiding stays valid, while concealed required slot parents
are incomplete. Changing the required upload set still resets readiness before
its existing three settled frames. Fresh independent review of the repaired installed-height foundation passes.
That review is a source gate, not atomic replacement or live display acceptance.

Background preparation builds the primary mesh and horizon in a
single cancelable worker slot. Native construction and final mesh assembly run
off the main thread. The browser advances bounded vertex or cell slices within
a four millisecond preparation budget. Its final assembly moves completed
attribute arrays; duplicate slope normals are produced during bounded steps,
not by a whole-mesh copy at completion. The horizon samples its constructor's
public map directly, so an old installed replay snapshot cannot steer a future
ring.

`cargo test art::surface_prepare` compares complete vertex, index and attribute
bytes with the independent original primary and horizon builders, with and
without reference thermal inputs. A production-system test starts preparation
from a changed public map, cancels it through reset, drains the obsolete job,
and completes the new target without changing the installed Mesh handle or its
contents. A detached horizon asset may be allocated for reuse. Additional
controls reject complete results with stale layout keys or scene epochs. These
checks validate preparation only: staged GPU upload, compatible metadata and
atomic installation are still pending. Thermal capture readiness remains false;
CPU completion does not establish thermal motion or live renderer acceptance.

The repaired installed-height foundation passed a new independent source
review after the earlier reviewer-capacity block cleared. Immediate production
readiness checks reject hidden required drawables and visible forbidden eye
layers; normal visibility systems can then heal them. The original four literal
probes and their mixed settled results are retained. The report is
`/tmp/thaw-installed-terrain-repair-review.md`. This approval does not cover the
background preparation successor, GPU upload, thermal replacement or play quality.

The preparation worker now applies the same current public regions and observed
terrain fields as the installed constructor. Baked samples, height normals,
colors and layer weights advance in source ranges of at most 64 vertices. Two
bounded heaps select the original upper median for each zone floor. The ordered
worker key includes region position, radius and biome, permitted region fields,
and public vent contact inputs, so a changed fog view or vent record rejects an
obsolete result. A production comparison matches every vertex attribute byte
against the actual installed constructor in full and restricted views. The source gate
passes 618 native tests with four existing ignores, strict native lint and both
browser feature checks. Detached primary and horizon handles now stage in Mesh assets while the old
scene stays installed. The shared renderer report records actual prepared
mesh, material and image IDs and the unchanged pipeline-idle predicate. A
replacement requires three distinct renderer reports; repeated main-thread
polls cannot advance it, and current missing CPU mesh assets invalidate it.
The stage now uses separate replacement primary and frozen materials and a
bounded route-distance texture. Its key also includes current permitted vent
mouth visibility. The original texture builder remains the byte oracle;
production staging checks the replacement's coastal availability and keeps
the old material uniforms and texture handle unchanged. Required active bank
meshes join the upload requirements; hidden bank geometry stays optional.
The strict source gate passes 625 native tests, four existing ignores and both
browser feature checks. The renderer now also compares actual prepared
replacement and old mesh layout, topology and index format, and material
specialization keys, shaders, layouts, phase and pass flags. The retained
owner's actual base pipeline must exist and all its cached base, prepass and
shadow pipelines must be compiled. A changed specialization remains pending;
detached asset upload cannot substitute for this proof. Camera mode changes
reset the same consecutive report counter. The strict source gate passes 627
native tests and both browser feature checks. Actual native/browser verification
and the atomic scene switch remain open. Detached CPU or GPU completion never
clears scene pending.

`cargo test art::surface_prepare` exercises real Mesh allocation, preservation
of the installed handle and reset cancellation. The upload predicate rejects
an unreported new handle despite an old uploaded handle, missing materials or
images, and pending pipelines. These CPU/source checks pass 620 native tests
with four existing ignores and both browser feature checks. They do not
establish an actual GPU transfer or shader specialization for a hidden scene;
those need the unchanged actual renderer gates.

The attribute builder now reads an immutable shared neutral baseline. Metadata,
base positions, normals and indices copy in bounded ranges rather than a whole
Mesh clone. Repeated full and restricted attribute passes leave the cached
baseline bytes intact, and the restricted result matches the original neutral
mesh. This prerequisite passes 623 native tests and both browser feature checks;
the cached baseline now survives live field and fog changes with the same
constructor layout. Those changes reject stale attribute results without
canceling expensive neutral geometry. The matching horizon handle is reused.
A production-system test changes the public view while a real worker runs,
then checks restricted and full results, unchanged baseline bytes and horizon
identity. Reset clears the cache; a different layout cancels the old worker.
This cache checkpoint passes 624 native tests and both browser feature checks.
No cache hit publishes height inputs or installs a replacement.

The worker also retains its actual base positions and normals, applied slope
normals, patch samples, zone floors and public vent contacts. These values move
with the result rather than being reconstructed from a newer observation at
installation. Full and restricted production-constructor comparisons check
them against the installed resource, including every active patch's sampled
delta, slope and layer weights. The strict source gate remains 624 native tests
with four existing ignores and both browser feature checks. The earlier return
type compile failure is retained in the local check log. Atomic publication is
still unwired.

The exposed bank's remapping, triangle classification, vertex copying and
known-region index split now advance in ranges of at most 64 vertices or
triangles. The production comparison checks complete primary indices without
normalization, all bank mapping arrays and every rock Mesh byte against the
independent original scene constructor. It explicitly covers the known bank
being drawn and the baked field hiding it. A bank without vertices produces no
Mesh. The strict source gate passes 624 native tests, four existing ignores and
both browser feature checks; the first private-field compile failure remains
in `check-bank-1.log`. Detached bank upload and atomic installation remain open.

First-person detail installation now retains the actual previous slot entities
while their primary layout is pending. A production test queues a changed-layout
worker and verifies that the old Mesh3d components and entity identities remain
installed. Removing only this guard reproduces an empty drawable list, with
one intended failure and no skipped tests. The source, executable bindings,
original harness failure and old-behavior control are retained at
`~/Documents/scratch/thaw-seat-thermal-atomic/.cache/thermal-atomic/detail-retention-control/`.
A separate production check leaves the old primary available to its installed
height sampler but rejects current-layout readiness until replacement. This
checkpoint passes 622 native tests, strict lint and both browser feature checks.
It does not install the staged surface or complete thermal acceptance.

Full native and browser source gates, scene equivalence, live node discovery
video, both trust missions in all renderers, and independent lifecycle review
remain required. Original legal wins and black-frame failures are retained.
No camera formulas, resolutions, Look settings, waits or capture allowances
change in this stage. The inherited role-equipment and colony-placement defects
are separate work and remain outside this record's acceptance claim.

## Atomic publication connected, live validation pending

The replacement now has a production publication consumer. The worker prepares
vertex lookup tiles in bounded ranges, and the live terrain resource takes its
completed arrays and public metadata without reconstructing the heightfield.
The independent original constructor remains the byte, tile and attribute
oracle.

The existing selected-zone scenery, dressing, colony and resource-site authors
also prepare a replacement group under a hidden parent. Their construction
context contains the target public map and the terrain constructor's applied
known regions. It does not copy the live timeline or mutate live fog, stock or
ticks. Current visible roots and installed height inputs remain available until
publication. Cancelled staging groups and unused bank entities are removed.

Publication requires actual required world-asset descendants, nonempty meshes,
prepared mesh/material/image IDs, matching compiled retained-owner
specializations and the current required first-person detail cache. Three
separate renderer reports must confirm those facts. The exclusive handoff
replaces the primary, horizon, materials, bank, constructor stamps and completed
scene groups before the ordinary actor and camera height consumers run. Unknown
optional groups do not authorize knowledge or delay required geometry.

Strict native lint and 629 viewer tests pass, with four existing ignores, along
with the WebGL2 and pure WebGPU compile checks. New regressions execute the
production authoring queue with unchanged fog, keep the previous roots intact,
and reject missing, empty or hidden required descendants. Source logs are in
`~/Documents/scratch/thaw-seat-thermal-atomic/.cache/thermal-atomic/`:
`check-publication-gates-4.log` is the passing record; the earlier type-path and
lint failures remain beside it.

This is source validation only. Native and browser publication, full transition
video, zero renderer errors and independent source review remain open. A new
specialization without an actually compiled matching owner stays pending; any
such live case needs an explicit preparation path before it can pass. The old
scene remains usable while waiting. No waits, capture tolerances, camera math or
render quality settings changed.

## Required subtree and future placement repair

Fresh independent review rejected the connected replacement at
`c4c191b920b19742f1cdd36a8fb3500981ea23f4`. Four executed production probes
showed hidden non-mesh ancestors, unloaded nested world assets, absent CPU
meshes and staged scree anchored to the legacy heightfield. The report and
original failing patch/log remain under `.cache/thermal-atomic/review-c4/`.

The collector now checks required ancestors and nested loader completion
before skipping non-mesh nodes. Only the intentional staging parent is
excluded from the visibility test. Missing or empty current CPU meshes reject
both collection and upload readiness, even when a previous GPU report still
names the same handle. Positive restoration cases retain the valid workflow.

Staged dressing, scree, moss-rock roots, transect props and lights, track marks
and conduit vertices now use the future constructor's applied public inputs.
The independent original primary/horizon byte comparisons remain unchanged.
The production queue reproduces the original 24.99707 world-unit scree error
and checks zero error after the repair. A separate public-corridor fixture
checks actual transect roots, lamps and strip vertices. Two earlier fixture
failures are retained: the bundled sample has no station-to-Moss corridor, so
its production transect builder correctly emitted nothing. The new fixture
adds that public corridor and asserts eligibility before checking placements.
Required small procedural strip and grove meshes retain CPU attributes after
upload so current presence checks cannot deadlock on intentional GPU-only
extraction.

The initial reference dressing kit retains its accepted legacy authoring
policy when no replacement is being constructed. The initial-only station
root and station light also retain their anchoring, and publication retains
that group. Detached construction overrides reference dressing's ground
closure and uses future terrain. These are explicit authoring exceptions,
not camera or height-readiness exemptions. No camera formulas or offsets,
Look settings, resolutions, waits or capture tolerances change.

A private native prefix against unchanged `fog_r60_1x`, seed 42, used actual
V/M/1/Enter and wait keys through the normal seat bridge. The rejected source
published two Ego terrain replacements before public arrival at tick 334.
Its complete owned-window video, receipts, exact composite source and binary
bindings remain in the input worktree's `.cache/publication-diagnostic/reference-1/`.
The run was deliberately aborted after arrival. It is a historical positive
from rejected source, not mission admission or acceptance of this repair.
Paired actual render/receipt timings, scene contacts, complete visual
chronology, native and browser trust routes and fresh repaired-source review
remain required. A new unmatched specialization still needs an explicit
preparation path if encountered.

Repaired source passes strict native formatting/clippy and 635 tests, with
four existing ignored tests, plus WebGL2 and pure WebGPU compile checks.
`check-review-repair-gates.log` preserves the commands and results; the launcher
permission abort and both missing-corridor fixture failures remain adjacent.
This source checkpoint still requires fresh independent review and new actual
renderer evidence. It does not transfer acceptance from the rejected prefix.

## Actual loader completion and procedural dressing

The next independent source review rejected `011433890`: a genuine Bevy
WorldInstance queue marker authorized publication before its asset spawned,
and a second procedural dressing branch still used legacy ground during
reference-map replacement. The previous four negative cases passed; those
results did not detect these two failures. No new renderer matrix was started
on that rejected source.

Required direct and nested world roots now need the actual spawner's
`instance_is_ready` result. The production regression checks queue-marker
rejection, real mesh-world completion, and rejection after instance removal
with stale descendants still present. Procedural moss placement executes the
actual selected-zone queue and checks every authored vertex at its future
constructor support height. Both paths retain the existing fog, asset,
visibility and GPU specialization requirements.

That all-vertex check also reproduced an inherited blade endpoint defect:
the fractional power of the slightly negative f32 sine of pi emitted NaNs.
Clamping only that power's base to zero makes the endpoint finite. Across 40
actual authored blades, 240 invalid POSITION values and 480 normals belonging
to invalid endpoint triangles are repaired. Every original finite POSITION,
every normal from a fully finite original triangle, and all colors remain
byte-identical. The independent original primary and horizon comparisons are
unchanged. This does not claim that decorative contact or camera clipping is
finished.

Strict native formatting/clippy, 638 viewer tests with four existing ignores,
WebGL2 and pure WebGPU compile checks pass. Restoring the old loader predicate,
formation-ground branch or blade endpoint formula makes each selected
production regression fail with one executed assertion failure and no skip.
Original failure logs, the independent old-blade comparison, causal
old-predicate runs and strict successor gates are retained
under `~/Documents/scratch/thaw-seat-thermal-completion-repair/.cache/thermal-atomic/`.
`check-successor-gates-1.log` is the passing full source record. The causal
wrapper's postcheck/cleanup error is documented beside its actual negative
logs; source was restored and verified before the full passing gates ran.
Fresh independent review and new native/browser publication, responsiveness,
contact and trust evidence remain required.

## Retained scenery during terrain preparation

The loader and placement repair passed a fresh scoped source review at
`8be302ce6` and its full CI run. Paired actual-key native prefixes then exposed
blue ice slabs over newly observed geothermal terrain while the next surface
was pending. The prefixes reach public zone 1 at tick 334 and deliberately
abort; neither is a mission win. The original before/during/after videos and
command receipts remain under
`~/Documents/scratch/thaw-human-ping-input/.cache/publication-diagnostic/`.
`PAIRED_NATIVE_README.md` records submitted frame gaps, primary-triangle contact
checks and the inherited initial camera blackout separately from this defect.

A private all-mesh trace resolves the owner. Retained DressingZone 1 is hidden
at public ticks 212 and 213, then inherited-visible and eligible for extraction
from observed tick 215 onward. At three slab pixels it is the nearest visible
static triangle, with the exact authored ice palette, ahead of primary terrain
and horizon. All 398 mesh owners, camera layers and parent visibility chains
were inspected; no visible static candidate lacked CPU data. One later skinned
candidate was not ray traced. The expensive trace skips public ticks and is not
a timing benchmark. Full source/binary/command bindings, the initial hidden-only
hypothesis and failed private collector launches are retained in
`ATTRIBUTION_README.md`; `attribution-repaired-5/visible-chronology.json` and whole
frames 033 through 036 show the resolved transition. Production source was
unchanged throughout attribution.

The successor visibility policy retains an installed kit only when its zone
has matching applied membership and the same public center, radius and biome.
It reads the actual installed constructor snapshot while replacement is pending,
not pending metadata. Future kits use their matching construction inputs under
the hidden stage parent. Current fog and node stock still control visibility;
observations, simulation time and commands continue normally. A preparation
ordering fence applies the policy before the first public reveal frame. Stable
visibility checks retain their existing fog/Added behavior and also observe
pending, generation, installed-revision and construction transitions. No
serialized fields, expected-root registry or capture tolerance is added.

Five focused CPU fixtures execute the production updaters and queued builders:
compatible known scenery stays visible, newly revealed obsolete kits stay hidden,
previously visible changed descriptors are suppressed with stable fog, applied
membership and remembered visibility remain distinct, and future roots remain
hidden by their parent until the handoff detach interface. The handoff fixture
uses Bevy visibility propagation; it does not emulate GPU completion or authorize
publication. The local source checks and old-visibility controls are in
`~/Documents/scratch/thaw-seat-thermal-atomic/.cache/thermal-atomic/`.
Strict native formatting/clippy and 643 tests pass with four existing ignores;
WebGL2 and pure WebGPU compile checks pass. `check-scenery-gates-2.log` records
the full gate. Restoring the previous fog-only policy makes each of the four
retained-root regressions fail with one executed assertion failure and no skip.
The first wrapper stopped after its genuine negative because its service PATH
lacked `rg`; its trap restored the candidate source. The corrected wrapper uses
the absolute executable, preserves that first failure and runs the other three
negative cases before restoring source and running the full passing gates.
`scenery-mutants-1/` and `scenery-mutants-2/` preserve both commands, mutants,
failure logs and restoration bindings.
Fresh independent retained-scenery source review approves the exact
`1ae9350fd32c52f6406398c03912bffca0cf9600` checkpoint, whose required CI
checks passed. The new paired native prefix removes the attributed central
ice slabs in all 48 inspected whole transition frames. It remains a bounded
diagnostic, not a legal mission win or complete renderer acceptance. Both
browser renderers and full trust routes remain required. Initial camera darkness, colony contact,
station collision and full trust mission acceptance are still open.


## Browser asset loading before terrain readiness

The first retained-scenery WebGPU prefix failed before an initial public frame
or any key gesture. Its readiness reporter ran in `ViewState::Waiting`, read
raw baked terrain patches before the downloads finished, and initialized the
process-wide patch cache with missing data. The existing web loading lifecycle
already holds `Ready` until fetches finish; geometry preparation and installation
also require `Ready`. The reporter lacked that guard.

Readiness now returns before terrain queries while waiting, clears completion
and required asset handles, and rejects the view. It then evaluates actual
geometry normally after `Ready`. No raw fetch errors are suppressed and patch
parsing, geometry bytes, input waits and capture allowances are unchanged. A
cold-process production fixture proves that waiting leaves the patch cache
uninitialized, ready initializes it, and another waiting transition clears
stale completion. The child test must execute exactly one named case with no
skip; old behavior must fail the same cache assertion.

The failed browser command, source and binary bindings, console and public
bridge records are preserved in
`~/Documents/scratch/thaw-human-ping-input/.cache/publication-diagnostic/browser-scenery-webgpu-1/`.
`BROWSER_LOADING_FAILURE_README.md` and `browser-loading-failure-sha256.txt`
bind that failure before any subsequent run. The isolated repair worktree
`~/Documents/scratch/thaw-thermal-loading-repair/.cache/loading-readiness/`
holds the cold fixture, old-behavior control and strict checks. Browser rerenders
and fresh scoped source review remain required.

The first full repair gate preserved one existing lifecycle assertion failure:
that fixture supplied three synthetic pipeline reports immediately after
waiting, before the restored required handle set was collected. Clearing that
set correctly invalidates the first stale report. The fixture now asserts
incomplete readiness after the first ready collection update, then retains
the same three fresh reports. Production completion thresholds are unchanged.
`check-gates-1.log` retains that failure; `check-gates-2.log` records the
successor gate.

The successor passes strict native formatting/clippy and all 644 viewer tests
with four existing ignores, plus default WebGL2 and pure WebGPU checks. The old
guard executes and fails the cold-cache assertion; its executable, source patch
and log are retained separately. This is source evidence only. A rebuilt
WebGPU/WebGL2 transition and a fresh scoped review still gate acceptance.
