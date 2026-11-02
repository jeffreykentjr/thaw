#!/usr/bin/env bash
# Run each test file in its own pytest process, several at a time.
#
#   tools/ci/run_pytest_files.sh FILE...
#
# PYTEST_JOBS sets how many files run at once (default: the core count, two
# on this private repository's GitHub-hosted runners) and PYTHON the
# interpreter (default python). More files than cores starves the sims.
# One process per file keeps the isolation the suites need (several mutate
# sys.path or reuse top-level module names). Each file's output is captured
# and printed as one group after all files finish, so concurrent output never
# interleaves; a one-line result per file is printed as it completes. List the
# slowest files first so they start first. Exits 1 when any file exits
# nonzero, including pytest's 5 for a file that collected no tests.
# Full-horizon playthroughs and research proofs carry local_validation. They
# cannot execute here, even if a local-only file is accidentally listed; a file
# with no remaining tests fails rather than silently satisfying the CI job.
set -uo pipefail

if [ "$#" -eq 0 ]; then
  echo "usage: $0 FILE..." >&2
  exit 2
fi

logdir="$(mktemp -d)"
trap 'rm -rf "$logdir"' EXIT
export RUN_PYTEST_LOGDIR="$logdir"
export RUN_PYTEST_PYTHON="${PYTHON:-python}"

run_one() {
  local f="$1"
  local key
  key="$(printf '%s' "$f" | tr '/' '_')"
  local start end rc
  start="$(date +%s)"
  "$RUN_PYTEST_PYTHON" -m pytest "$f" -q -m "not local_validation" > "$RUN_PYTEST_LOGDIR/$key.log" 2>&1
  rc=$?
  end="$(date +%s)"
  printf '%s %s\n' "$rc" "$((end - start))" > "$RUN_PYTEST_LOGDIR/$key.status"
  printf 'done %4ss exit %s  %s\n' "$((end - start))" "$rc" "$f"
}
export -f run_one

cores="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 2)"
printf '%s\n' "$@" | xargs -P "${PYTEST_JOBS:-$cores}" -I{} bash -c 'run_one "$1"' _ {}

failed=()
for f in "$@"; do
  key="$(printf '%s' "$f" | tr '/' '_')"
  if [ -f "$logdir/$key.status" ]; then
    read -r rc secs < "$logdir/$key.status"
  else
    rc=1
    secs="?"
  fi
  echo "::group::pytest $f (${secs}s, exit $rc)"
  cat "$logdir/$key.log" 2>/dev/null || echo "(no output)"
  echo "::endgroup::"
  if [ "$rc" != "0" ]; then
    failed+=("$f")
  fi
done

if [ "${#failed[@]}" -ne 0 ]; then
  for f in "${failed[@]}"; do
    echo "::error::pytest failed: $f"
  done
  exit 1
fi
echo "All ${#} files passed."
