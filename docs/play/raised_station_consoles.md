# Optional higher station consoles

The recorded engineer and biologist Process samples now have active arm poses,
but their right arms remain too short for the existing low console faces.
Their propagated shoulder-to-face distances are 5.746 and 6.311 units against
4.264-unit arm chains. The corresponding wrist-to-face gaps are 1.615 and
2.159 units. These are actual prepared geometry measurements at recorded ticks
2959 and 3253, retained in the local `recorded-processing-contact04` review.
They establish the remaining geometry problem, not hand or tool contact.

The explicit `raised-console-pack.json` candidate starts from the committed
[stable apron station](stable_station_aprons.md). It raises each owned console's
six connected parts by 5.05 scene units: face, two mounts, two rails and shell.
The four contact markers rise from scene Y 7.5 to 12.55. At the installed
station datum of -1.3, the face contact is therefore Y 11.25, within the actual
face's Y 10.625 to 11.875 extent. The marker remains behind the face by 0.35
units; existing loaded-triangle selection chooses the owned physical face.

Two closed steel uprights per bay start at the actual apron top, scene Y 0.02.
Their centers reach five centimeters into the shell's measured indexed
underside. For this source, the center underside becomes scene Y 11.65, rather
than the higher face-bottom estimate in the preliminary proposal. Edge bevels
reduce overlap at the upright footprint corners to 4.73 to 5.0 centimeters;
every corner remains connected. A closed header and two
closed diagonal braces overlap the uprights. All twenty new support meshes
stay behind the face and within their owned apron footprint. They reuse the
existing textured dark steel material, with separate face normals and metric
UV charts at a two-unit repeat. No material, texture or image is replaced.

The original binary geometry and mesh/accessor/buffer-view entries remain
unchanged. Only twenty-four original part translations and four contact-marker
heights change. The original modules, other mesh-owner transforms, all idle
approaches and the four apron slabs remain unchanged. The source pack, original
station and staging defaults remain available.

Generate a new asset from the tracked apron input; existing outputs are refused:

```
.venv/bin/python tools/viewer/spacious_station/console_height.py --source tools/viewer/spacious_station/candidate/assets/mesh/station-ice-six-console-aprons.glb --out NEW_STATION.glb
```

Select the committed derivative explicitly:

```
.venv/bin/python tools/viewer/spacious_station/stage.py --raised-consoles --out-dir /tmp/raised-console-pack
```

Pass the resulting `pack.json` to the existing presentation-pack input. This
uses the existing native and browser staging contract and cannot be combined
with either `--rear-service-pads` or `--stable-aprons`. The standalone candidate
pack contains no sounds; the existing composition command retains its usual
physical-sound composition. No new sound authoring or listening is part of this
change.

Authoring and staging tests cover preservation of the source geometry and
materials, closed indexed support faces, winding, normals, metric UVs, actual
shell support and brace connections, nearest outward-facing owned contact,
explicit native/browser selection and refusal of incompatible inputs. All 203
registered authoring and staging tests pass. Fresh independent review approves
the engineering scope after 285 checks and 25 malformed-input refusals, including
reversed face winding, collapsed triangles and a nearer shell in all four bays.
The local review is `thaw-restart-evidence/fresh-raised-console-repair-review01/REVIEW.md`.

Four silent captures reconstruct the same recorded engineer and biologist
Process observations with the composed station. In follow view, the right wrists
reach the indexed faces within 0.000006 units. Full-map view enlarges the bodies
with the camera and leaves wrist gaps of 3.726 and 3.816 units at the same ticks
and world targets. Lowest Foot-weighted indexed vertices penetrate the actual
aprons by 0.448 to 0.923 units. The close engineer body is cropped below the
viewport. These are diagnostic measurements, not accepted palm patches or
planted soles; changing camera mode changes the physical body dimensions.
Inspect `thaw-restart-evidence/recorded-processing-contact05/review.html` and
its measured geometry record. Camera-independent body placement and sole
support are the next runtime repairs.

The actual repaired lean moves the shoulders about two units toward the face.
Moving the root forward by another two units without re-solving that pose would
put both shoulders beyond the face plane. This candidate keeps the original
stance. Conditional translated-pose calculations suggest that the higher face
can fall within the arm chain at that stance, but they do not predict the final
animation. No body scale, actor lift, arm length, rig, simulation or protocol is
changed. The next actual loaded-apron Process capture must repeat both camera modes,
measure the complete propagated body and inspect palms and tools against the
raised assembly and soles against real support. Full-body clearance, planted soles, contact, first-person framing
and art acceptance remain open; this optional asset is not a default adoption.
