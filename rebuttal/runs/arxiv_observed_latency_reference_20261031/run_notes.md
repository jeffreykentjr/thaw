# Execution and retained attempts

The frozen design is in README.md; RESULTS.md contains the full audit command.
The initial runner is 9c1910c187a5f1ea7700f0ff68813a0fa16ffdec. It retained all
72 cells, with five replay errors. The repeat at 5df700cfb011a281947aac6fafb3ec5057245444
also retained 72 cells, with one terminal-reply mismatch. Their original reports
remain incomplete, with no aggregates. Their 734 original files are unchanged.

The final repeat uses clean pushed 5f84f1469d38a324a7c7d896d1b4fe57710e0249,
the same design, and the release executable whose SHA-256 is
cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657.
It completed all 72 cells with zero errors and no paid calls. The complete
source/draw/readout/replay --check subsequently returned the unchanged complete
report. The raw final attempt and the two excluded attempts were not rewritten.
The separate comparison checks all 734 excluded-file hashes and reproduces
all scored world/command comparisons; terminal delivery counters are retained
as differences, not equality claims.

The standard run archiver uploaded only the 1080 cell payloads and pinned
executable. Each object was downloaded at its returned S3 VersionId and checked
against the pre-upload byte count and SHA-256. archive_verification.json records
every object. Twenty-one small per-attempt metadata files are in Git, giving
1102 total recovery files including the executable. The archive is private and
recorded commands bind absolute paths; this is not a portable public release.

The independent corpus review is separate from the earlier code/instrument
reviews. Neither source pools nor free reference episodes admit model work.


The exact original source is retained at Git tag
`archive/observed-delay-original-20261031`. The pre-rebase repair history,
including the second attempt's source and its final review revision, is retained
at `archive/observed-delay-repair-review-20261101`. The final runner is retained
at `archive/observed-delay-final-20261101`. These archive tags keep the recorded
run and review commits reachable after branch cleanup; they are not releases.
