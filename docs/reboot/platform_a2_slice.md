# A2 contributor registry, first slice

Status: development path, 2026-09-27. This adds a reviewable scenario
submission path using the K1 certification card and K4 scenario resolver.
It does not admit a new benchmark condition or complete A2 for mechanics and
generators.

## Submit a scenario

1. Add a version 1 manifest under `scenarios/`. Start from
   `scenarios/p2_b1a.toml`; `platform_k4_slice.md` lists the supported fields.
   A manifest may inherit another manifest, but the root must name an existing
   episode and its certification card. The current resolver supports the
   built-in plague slice and bounded overrides, not an arbitrary new mechanic.
2. Run `tools/scenario_manifest.py` with `--allow-unadmitted-dev` and an
   output path outside the repository. This checks content references and
   resolves inheritance, overrides and ordered modifiers. Record the returned
   scenario hash in any run report.
3. Add a K1 card or reference an existing matching card. The current K1
   adapter checks the P2 B1a plague card only. A changed effective config
   cannot inherit that card's admission status. See `platform_k1_slice.md`.
4. Add a record to `community_registry_v1.json` with a unique ID, manifest
   and card paths, their SHA-256 digests, a GitHub review owner and
   `status: development`. Run:

   ```
   .venv/bin/python tools/community_registry.py
   .venv/bin/python -m pytest -q tools/test_community_registry.py
   ```

   The validator checks the pinned files and uses the K1/K4 admission edge.
   It rejects a benchmark label when the card has not passed admission.
   Hashes deliberately change when a submission changes; update them in the
   same review.
5. Open a PR with the resolved scenario hash, a free oracle or scripted
   attempt, its negative or null control, replay evidence and a plain account
   of any failed gate. The owner reviews registry, scenario and card changes
   through `.github/CODEOWNERS`. CI runs the registry tests. CODEOWNERS
   requests review; repository branch protection must separately require it.

Mechanic contributors should start with the K2 plugin declaration and K3
content registry described in `platform_k2_slice.md` and
`platform_k3_slice.md`. Generator contributors should publish their versioned
parameters, train and held-out split, seed policy and solvability witness.
The community registry currently accepts scenarios only. Mechanic and
generator submission schemas, a general certification adapter, a full
witness run in CI and an independent contributor trial remain A2 work.
