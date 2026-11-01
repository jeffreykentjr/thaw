Decision: APPROVE remains unchanged. This identity addendum supplements REVIEW.md (SHA-256 32b55ce5d745accfed04840844e163f7b5f24d6cbb003002b16040c293cc1da4); it does not replace or broaden that review.

The revised RESULTS.md is identical in the integration checkout and raw batch, with SHA-256 be0517e9ceed4f8e4fa07b891d9dd195f1c0d30e3fa189c5ebb3e0c4175ac253. Removing only its new witness-projection paragraph exactly reproduces the reviewed prior hash. The addition correctly states that metric hashes omit wall_time_ms and decision_latency_us, score hashes omit action_staleness_mean and the three decision_latency percentiles, and neither terminal full-snapshot equality nor equality of omitted fields is asserted. All descriptive values and remaining wording are unchanged.

The revised run_notes.md is identical in both locations, with SHA-256 07a3db08ea103a471e5906986ec7efc2ca9cdc20d2cfdfc13f1418aff6bfe2eb. Its three annotated archive tags exist locally and on origin with matching tag object IDs. Their peeled commits are:

- archive/observed-delay-original-20261031: 9c1910c187a5f1ea7700f0ff68813a0fa16ffdec.
- archive/observed-delay-repair-review-20261101: 4b596b86ddc186ce086000423d59a2586539c2a7; the excluded repeat runner 5df700cfb011a281947aac6fafb3ec5057245444 is an ancestor.
- archive/observed-delay-final-20261101: 5f84f1469d38a324a7c7d896d1b4fe57710e0249.

Read-only SHA-256 checks reconfirmed all 1102 previously bound local raw inputs and pinned executable, both comparison code/output copies, the pinned producer/replayer code and configuration. None changed. Commands were git show-ref --tags, git ls-remote --tags origin, git rev-parse on peeled tags, git merge-base --is-ancestor, and repository-venv Python SHA-256 comparisons with bytecode disabled. No replay rerun was needed. Only this addendum was written under the assigned /tmp review directory. The original model-confirmation and remote-byte-validation limits remain in force.
