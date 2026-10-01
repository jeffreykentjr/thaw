# R8 public development partition slice

Status: provisional first R8 slice, 2026-09-27. This checks one published G2
gameplay sample against a separate public held-out development reservation. It
does not create private held-out seeds, certify generated difficulty, or admit
any benchmark result.

`generators/r8_public_partition_v1.json` pins the four released smoke examples
in `g2_gameplay_sample_2026_09_27.json` by a catalog SHA-256. That catalog
includes two train and two held-out-profile examples. All four are released
development examples, including the held-out-profile smoke cases, and are
ineligible for future private held-out evaluation. The policy reserves two
different public development seeds under the separate versioned
`g2_map_hazard_r8_dev_v1.toml` profile configuration. Both the seed names and
the parameters are public. The reservation is for development checks only.

From the repository root, run the free audit:

```sh
.venv/bin/python tools/check_r8_partition.py \
  --policy generators/r8_public_partition_v1.json \
  --out /tmp/thaw-r8-partition.json
```

The validator checks the policy schema, pinned catalog and generator manifest
bytes, then regenerates every released example and reservation. It checks each
released row's generator sources, effective config hash, simulator seed, TOML
hash, routes, hazard and structural result. It reports an overlap if a released
example and a reservation share a named seed, generator profile configuration,
effective episode config, or simulator seed. The profile configuration digest
uses the generator family, schema version, base episode hash and profile
parameters. It detects a copied manifest with unchanged parameters even if
the filename changes. It normalizes the validated route-length number, so
TOML `240` and `240.0` count as the same parameter. The report carries source
hashes and the compared rows.
An overlap exits with status 1; an invalid policy or drifted catalog exits 2.

This first audit covers the one declared, pinned G2 gameplay sample. It also
checks whether either reserved seed appears as an exact string literal in the
current public G2, G3 and R3 Python test sources, and reports their source
hashes.
Such a match fails with a `public_fixture_seed` overlap. Computed seeds, other
test sources, G1 rule graphs, model traces and external datasets remain outside
this check. Adding a released example requires updating the catalog and policy
hash. A parameter fingerprint detects exact reuse, not
semantic equivalence between different generator settings. Public development
seeds cannot support a contamination-resistant private evaluation claim.
Private seed custody, publication rules, broader released-data inventory,
calibration and admission remain open R8 work.
