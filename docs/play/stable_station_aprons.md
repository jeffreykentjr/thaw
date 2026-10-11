# Optional stable station aprons

The wider ice crew's loaded standing snapshot placed every exterior work
approach outside the station's authored foundation undersides. Primary terrain
therefore supplied the stance height, including a steep slope under the fourth
scientist. This snapshot occurred at simulation tick 105 with idle actions;
it does not measure processing contact.

The explicit `stable-apron-pack.json` derivative adds four closed 12-by-13-unit
slabs at the existing owned approaches. Their bottoms are at the scene datum
and their tops are 0.02 units above it. The original 259 rich-station mesh
owners, their transforms and binary geometry, materials and textures remain
unchanged. The four original contact and approach locators remain unchanged.
The original station and default staging selection remain available.

The authoring command refuses existing outputs:

```
.venv/bin/python tools/viewer/spacious_station/aprons.py --source ORIGINAL_RICH_STATION.glb --out NEW_STATION.glb
```

The retained development source is `station-ice-six-console.glb` from the
optional richer-console transfer, SHA-256
`295e3bb67a06559674bf562bb8942b0e60dc1e6e08ae8eb1ec338a027c0fd2bb`.
The new committed candidate is `station-ice-six-console-aprons.glb`, SHA-256
`9d139d3796276987ec92df04aab285ee5d55762d0e101674fff4b5f91d276ff0`.
These identify the authoring inputs, not a runtime or art approval.

The existing foundation code consumes the new real downward-facing bottoms.
The only production geometry-policy change distinguishes genuinely flush
horizontal floors from route obstacles using their vertices and the station
datum. No owner, material or node name exempts a raised deck. Loaded-scene
controls cover approach support and clearance, raised or sloping floor
refusal, installed primary grading, missing-bottom behavior and public-camp
permission revocation.

All 181 presentation-input Python cases pass, including thirteen authoring and
staging cases for this derivative. They check original-array and
binary-prefix preservation, closed indexed faces, winding, normals, UVs,
explicit pack selection and incompatible-input refusal. Local development
evidence retains the initial temporary-alias refusal, an incorrect negative
fixture's texture assumption and an output-cap failure caused by retained
passed fixtures. The complete-file check passes with pytest removing passed
temporary fixtures. Native validation passes formatting, strict lint, all 831
tests with 12 ignored, the normal release build and both WASM checks. Fresh
independent review approves the optional engineering change after actual GLB
and authoring checks plus seven retained-native controls. The compiled artifacts
retain their pre-commit source snapshot; this final milestone text was updated
after validation. Rendered inspection and default adoption remain unapproved.

This change does not adjust simulation positions, body scale, rig, gait or
console height. Current foot geometry remains below the actor origin. A later
inspection must capture the actual Process pose and measure installed soles,
shoulders, palms and tool against real support and connected console faces.
Hand contact, planted soles, first-person framing and art acceptance remain
open.
