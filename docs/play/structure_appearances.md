# Observed structure appearance states

## Development state

The optional viewer extension lets a presentation pack map an observed structure
to normal, damaged and inactive GLB scenes. It does not change simulation state,
the protocol, the default pack or bundled assets. It addresses the creator
workflow for representing repair and operational state; finished player visuals
remain open.

The [creator guide](../../tools/worlds/README.md#observed-structure-appearance-states)
specifies paths, selection precedence, shared origin and scale, and the required
full-view review. Health and operation come from the currently projected frame.
Existing fog rules hide the entire site. Each state uses a retained child world
instance, so switching and rewinding do not repeatedly load or replace the site.

CPU selection requires the real world-instantiation event, loaded dependencies,
the current source scene's complete mesh/material multiset and actual nonempty
mesh and material assets. A surviving primitive cannot conceal a removed sibling.
The previous scene stays selected while the requested state is incomplete.

## Checks and remaining gates

From `thaw-viewer`, `cargo test structure_states -- --nocapture` checks parser
rejections, observed selection, missing assets/components and the actual Bevy
world instance spawner. The lifecycle check removes a requested state's mesh,
verifies that normal remains drawn, restores it, hides and reveals the owner,
then switches and rewinds without increasing the entity count. No loader marker
is manually inserted in that lifecycle check.

These are CPU/source checks. They do not establish GPU upload or pipeline
readiness or accepted art.
Required next work is renderer preparation,
actual GLB normal/damaged/inactive and repair captures on native, WebGPU and
WebGL2, unchanged camera/action regressions, and independent review. The default
pack still uses one scene per structure.

Native capture settling waits for complete requested states of visible owners.
Retained unrequested scene roots and material textures on hidden meshes do not
block capture. Ordinary loading scene roots, visible material textures and
incomplete requested visible states still reset the consecutive-frame wait. The additional headless GLB test loads the
actual bundled pylon through the glTF loader and world instance spawner, without
a renderer or manually inserted instantiation marker.

## Recovered evidence and current integration

The historical viewer checkpoint supplied the selection, actual glTF loading
and retained-instance tests. This continuation composes those changes with
current main rather than replacing its presentation module: optional station
hardware, resource contacts, world diagnostics and screenshot deadline refusal
remain present. An additional compatibility control parses structure states,
station hardware and resource contacts in the same pack.

The historical red relay was a material-only selection control. Its helmet
views did not face the relay; neither it nor the headless bundled-pylon check
accepts damage geometry or repair animation. The recovery evidence index is
`~/Documents/scratch/thaw-restart-evidence/remaining-world-action-continuations/HANDOVER.md`.
Original failed captures and source histories remain preserved.

The merged capture-input repair stages every offered scene and dependency
for native and browser captures. It does not by itself accept this viewer.
The optional viewer consumer merged after fresh independent source and
current-main composition review and exact-head green CI. Renderer preparation
and whole-view native/WebGPU/WebGL2 damage and repair captures remain open. Keep the ordinary default pack until its replacement art
passes those checks.

Current-main recovery checks pass 603 native viewer tests, seven existing ignored,
strict native clippy, both strict WASM clippy paths and workspace formatting,
clippy and tests. The matching simulator build passes seven smoke checks and
the protocol validation suite. The composed capture-input suite passes 118 tests after its reviewed staging
tool merged. The earlier 82-test check remains scoped to the old stager.
An initial follow-on Python visibility command named a nonexistent test file;
that failure is retained. The actual Rust `no_spectator_reads` test passes in
the viewer suite. No build or behavior failure is hidden by that correction.

The composed-source check registers the actual native named pack reader before
AssetPlugin. Three separate files containing the bundled pylon fixture load as
normal, damaged and inactive through the glTF loader and real world spawner.
Observed health/operation switch the selected child and rewind to prior states
without changing instance identities or entity count. Fixture geometry is
identical across states; this proves loading/selection rather than damage art.

Fresh runtime review reproduced two gaps in the first composed checkpoint:
unrequested and hidden scene loading still blocked native settling, and the
privacy inventory omitted both presentation consumers. This repair excludes
retained variant roots from the general loading scan, checks textures through
drawn mesh material handles, and adds both consumers to `no_spectator_reads`.
A registered controlled-reader test holds real WorldAsset and Image loads
pending, preserves ordinary loading and visible-texture refusal, and verifies
hidden-texture and retained-root deferral plus resumed loading. It complements
the existing actual-GLB geometry and observed-state controls.

The repair passes 604 native tests with seven existing ignored, strict native
clippy and both strict WASM paths. An initial browser check rejected an unused
native-only export; that failed log is preserved, the export is now scoped to
native, and both browser checks pass. The repaired settling and privacy tests
also pass on that final configuration. Fresh focused review and exact-head
CI passed before the optional consumer merged. These checks do not accept
rendered damage art, actual-input repair sequences or GPU preparation.

## Observed repair targets

The held camera continuation preserves the scientist's executed repair target
from its own seat observation. While repairing, the heading faces that exact
currently observed structure from the eye's eased historical position, using
the same sampled clearance as the rendered camera. A missing or
hidden structure supplies no aim target; the camera keeps its existing held
heading. Direct queries retain only the active historical window. A changed
current fog snapshot invalidates cached clearance and look, including a change
at the same tick and focus. Submitted commands do not substitute for executed
actions. This checkpoint does not finish construction framing, vertical composition, tool
contact or body positioning. Actual chronology and independent source/visual
review remain required before merge.
