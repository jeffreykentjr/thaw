# Rebase integration addendum

Decision: the existing bounded approval applies to pushed revision `5f84f1469d38a324a7c7d896d1b4fe57710e0249`, subject to repository CI and merge requirements. The checkout is clean and the remote `research/terminal-dispatch-trace` branch resolves to that exact revision.

Independently verified on 2026-11-01:

- `git range-diff 227ceef7b..4b596b86ddc186ce086000423d59a2586539c2a7 0d6efd0e2..5f84f1469d38a324a7c7d896d1b4fe57710e0249` marks all three repair commits equal.
- The three production files, three changed test files, and terminal-trace acceptance spec are byte-identical between the previously approved and rebased revisions and the current working tree. SHA-256 bindings are in `rebase-identity.json`.
- The merged timing-source record revision `0d6efd0e27bfeb1e52772cee65836134cecba6eb` is an ancestor of the new head. All differences between the old and new head are inherited under `docs/` or `rebuttal/`, including source records and the spend ledger. The status-board differences replace preliminary timing-source text with the merged audit/cost/limits record. These inherited records are not newly re-audited by this addendum.
- Relative to the merged base, the repair still changes only the original eight files: the three production files, three test files, status board, and terminal-trace spec.

The previous `REPORT.md` evidence and its limits therefore transfer without rerunning behavior tests: 100 replay tests and 42 independent projection probes passed; exact pending-terminal projection passes and error/wrong-tick controls fail; original five repair controls and world-reference tamper controls passed their required positive/negative expectations. No production, test, or acceptance-contract change requires a new behavioral run.

Approval remains limited to repeating the complete unchanged free 72-cell design in a new directory. Both earlier 72-cell attempts remain excluded, immutable and unaggregated. The forthcoming corpus still needs its own independent full artifact/replay audit. No paid call, task redesign, selective replacement, pooled duplicate seeds, or model admission is approved. This identity check does not substitute for CI on the new head.
