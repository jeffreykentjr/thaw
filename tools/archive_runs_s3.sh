#!/usr/bin/env bash
# Archive the run files git does not hold (model traces, logs, metrics) from a
# checkout's rebuttal/runs to the project's S3 bucket, and print what landed.
#
#   tools/archive_runs_s3.sh CHECKOUT_DIR LABEL [--dry-run]
#
# Objects go to s3://$THAW_RUNS_BUCKET/<LABEL>/rebuttal/runs/<batch>/...
# LABEL names the machine and checkout, e.g. mac1-thaw-alt. Files git tracks
# are skipped (they are already in the repository). Metrics logs of scripted
# cells (condition directories starting with heuristic or dp_) are skipped:
# they are about 3 MB each and regenerate exactly from the committed code.
# docs/reboot/run_archive.md records what is where; update it after a run.
#
# Needs AWS credentials that can write the bucket (the admin SSO profile:
# AWS_PROFILE=AdminAccess-ACCOUNT_ID).
set -euo pipefail

BUCKET="${THAW_RUNS_BUCKET:-thaw-reboot-runs-ACCOUNT_ID}"
SRC="$(cd "$1" && pwd)"
LABEL="$2"
DRY="${3:-}"

cd "$SRC"
list="$(mktemp)"
git ls-files -o --exclude-standard -z rebuttal/runs > "$list.a" || true
git ls-files -o -i --exclude-standard -z rebuttal/runs > "$list.b" || true
cat "$list.a" "$list.b" | tr '\0' '\n' \
    | grep -Ev '/(heuristic|dp_)[^/]*/metrics/[^/]*\.bin$' \
    | grep -v '^$' | sort -u > "$list"
count=$(wc -l < "$list" | tr -d ' ')
echo "files to archive from $SRC: $count"
[[ "$count" == "0" ]] && exit 0
if [[ "$DRY" == "--dry-run" ]]; then
    head -20 "$list"
    exit 0
fi
# Stage the listed files as hard links (no copy) and sync the stage once.
stage="$(mktemp -d)"
python3 - "$SRC" "$stage" "$list" <<'PY'
import os, shutil, sys
src, stage, listing = sys.argv[1:4]
for rel in open(listing).read().splitlines():
    dst = os.path.join(stage, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        os.link(os.path.join(src, rel), dst)
    except OSError:
        shutil.copy2(os.path.join(src, rel), dst)
PY
aws s3 sync "$stage/rebuttal/runs" "s3://$BUCKET/$LABEL/rebuttal/runs" --only-show-errors
rm -rf "$stage"
aws s3 ls "s3://$BUCKET/$LABEL/" --recursive --summarize | tail -2
rm -f "$list" "$list.a" "$list.b"
