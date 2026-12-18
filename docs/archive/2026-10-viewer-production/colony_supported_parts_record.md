# Provisional attached colony authoring check

This development check covers optional authoring, not installed terrain,
rendering or asset acceptance. It retains the existing decorative recipes,
palette, scale charts, triangle budget and ambient occlusion settings. The
adult remains above budget and is rejected rather than decimated.

The original baseline is the builder at `a9d4ba26326530c37dd4625b5c1e8cf4c4e37443`.
The real Blender authoring controls ran at `4142966b6028b6e9d9501e9397b0c555538b2995`;
the restyle ran at `2169c252b5c586a2cf89d733ac8a5cf109c7f44f`.
These input commits make the comparison reproducible.

```sh
git show a9d4ba26326530c37dd4625b5c1e8cf4c4e37443:tools/viewer/build_fungus_family.py > /tmp/baseline_fungus.py
BLENDER -b --factory-startup -t 8 --python-exit-code 1 \
  --python tools/viewer/check_colony_authoring.py -- \
  --baseline /tmp/baseline_fungus.py --out /tmp/colony-candidate/raw
.venv/bin/python tools/viewer/restyle_family.py tools/viewer/families/pbr.json \
  --supported-colony-source /tmp/colony-candidate/raw \
  --out /tmp/colony-candidate/restyled --jobs 1
```

All five bushes pass finished surface geometry, source UV and shade comparisons,
unchanged canopies, rest seams, actual socket overlap, core articulation, parent
scale, instance independence and real GLB round trips. All five baseline repeats
witness the inherited pod/pore face enumeration variation described in
[the guide](../../play/colony_supported_parts.md). The default gather bush also passes.

| Form | Bushes | Raw triangles | Restyle result |
| --- | ---: | ---: | --- |
| Adult | 3 | 34,738 | Rejects the unchanged 14,000 budget; no adult output |
| Juvenile | 1 | 10,914 | Same triangles, 0.43 scientist heights, 455,272 bytes |
| Spent | 1 | 10,914 | Same triangles, 0.32 scientist heights, 442,544 bytes |

The two outputs retain all 38 named nodes, exact local position/source-UV pairs,
parentage and authored extras. Their existing palette atlas uses UV set 1.
Cycles explicitly used CPU and 48 samples. The expected adult rejection makes
the three-form command return 1. Raw samples total 1,828,236 bytes; the two
restyled samples total 897,816 bytes. Each command used reserved CPUs 8-15 under
an 8 GiB memory limit. No installed bundle was written.

Four earlier authoring attempts rejected before export: ordered sphere faces,
reordered mound faces, differing inherited pore assignments, and an
ordering-sensitive finished-surface comparison. Their commands, logs and closed
unit records remain in the external `colony-supported-parts-recovery` evidence
peer. One-to-one finished-surface matching retains the fixed coordinate tolerance
and exact attributes; its negative controls reject real geometry, UV, shade,
material and duplicate-face changes. The registered source suite passes 41
controls; its optional Blender entry was executed through the same standalone
checker above. Existing material controls pass 138 tests.

The historical complete-bush leaning rejection remains preserved. This check
does not turn the adult into a juvenile or establish any terrain fit. The
production consumer and whole-frame native/browser review remain open.
