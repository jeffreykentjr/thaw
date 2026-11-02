#!/usr/bin/env bash
# Decide which CI jobs a push needs. Used by the `changes` job in
# .github/workflows/ci.yml; runs locally too:
#
#   tools/ci/changes.sh <base-sha> <head-sha>
#
# Prints code, sim, pixel, rust and viewer booleans, and appends the
# same lines to $GITHUB_OUTPUT when that is set.
#
#   code  a changed file needs the fast Python tier. Paper code and artifacts
#         use the always-on paper job. Rust and viewer builds have their own
#         input gates below.
#   sim   some changed file is sim, runner or controller code. Gates the sim
#         Python tier (the heavy sim-backed suites, the validation suite and
#         the determinism witness).
#   pixel the optional official LeRobot writer/loader check is needed.
#
# An empty base means there is nothing trustworthy to compare against, so
# every output is true. The workflow picks the base (see find_base below).
set -euo pipefail

# Documentation: Markdown anywhere, docs/, run records under rebuttal/runs/.
# Files under docs/ that tests or the witness read are not documentation.
is_docs() {
  case "$1" in
    docs/reboot/community_registry_v1.json | docs/reboot/certification/*) return 1 ;;
    docs/reboot/witness/*) return 1 ;;  # witness references
    docs/rulebook.md) return 1 ;;       # tools/test_processing_yield_docs.py
    docs/api.md) return 1 ;;            # tools/test_message_cost_mirror.py
    *.md | docs/* | rebuttal/runs/* | paper/* | tools/paper/* | output/pdf/*) return 0 ;;
    *) return 1 ;;
  esac
}

# Code the heavy sim-backed suites exercise, plus the build and CI inputs
# every tier depends on.
is_sim() {
  case "$1" in
    thaw-sim/* | thaw-protocol/* | thaw-bridge/*) return 0 ;;
    .cargo/* | rust-toolchain* | pytest.ini | docs/reboot/witness/*) return 0 ;;
    tools/baselines/* | tools/seat/* | tools/worlds/* | tools/engine/* | openreward/*) return 0 ;;
    tools/g3_verify_supply.py | tools/g3_sample_supply.py | tools/test_g3_sample_supply.py) return 0 ;;
    tools/g3_full_supply_episode.py | tools/test_g3_full_supply_episode.py) return 0 ;;
    tools/experiments/run_level_matrix.py | episodes/* | thaw-rules.json) return 0 ;;
    tools/generate_tech_graph.py | tools/test_generate_tech_graph.py | \
    tools/generated_research_policy.py | tools/test_generated_research_policy.py | \
    tools/verify_generated_research.py | tools/test_verify_generated_research.py) return 0 ;;
    tools/validation_suite.py | tools/smoke_test.py) return 0 ;;
    requirements-pixel.txt | requirements-rlds.txt) return 1 ;;  # offline exporters only
    Cargo.toml | Cargo.lock | requirements*.txt) return 0 ;;
    .github/workflows/ci.yml | tools/ci/*) return 0 ;;
    *) return 1 ;;
  esac
}

# Compile only the Rust component whose inputs changed. Workflow edits are
# checked through the selected behavioral suites, without rebuilding unrelated
# native rendering dependencies.
is_rust() {
  case "$1" in
    thaw-sim/* | thaw-protocol/* | thaw-bridge/* | episodes/* | thaw-rules.json) return 0 ;;
    Cargo.toml | Cargo.lock | .cargo/* | rust-toolchain*) return 0 ;;
    *) return 1 ;;
  esac
}

is_viewer() {
  case "$1" in
    thaw-viewer/* | thaw-protocol/* | tools/viewer/*) return 0 ;;
    Cargo.toml | Cargo.lock | .cargo/* | rust-toolchain*) return 0 ;;
    *) return 1 ;;
  esac
}

is_pixel() {
  case "$1" in
    tools/pixel/* | requirements-pixel.txt | requirements-rlds.txt) return 0 ;;
    tools/seat/offline_capture.py | tools/seat/null_frame_gate.py) return 0 ;;
    .github/workflows/ci.yml | tools/ci/*) return 0 ;;
    *) return 1 ;;
  esac
}

emit() {
  echo "code=$1"
  echo "sim=$2"
  echo "pixel=$3"
  echo "rust=$4"
  echo "viewer=$5"
  if [ -n "${GITHUB_OUTPUT:-}" ]; then
    { echo "code=$1"; echo "sim=$2"; echo "pixel=$3"; echo "rust=$4"; echo "viewer=$5"; } >> "$GITHUB_OUTPUT"
  fi
}

base="${1:-}"
head="${2:-HEAD}"

if [ -z "$base" ] || ! git cat-file -e "$base^{commit}" 2>/dev/null; then
  echo "No usable base commit; running everything."
  emit true true true true true
  exit 0
fi

code=false
sim=false
pixel=false
rust=false
viewer=false
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if is_docs "$f"; then
    continue
  fi
  code=true
  if is_rust "$f"; then rust=true; fi
  if is_viewer "$f"; then viewer=true; fi
  if is_pixel "$f"; then
    pixel=true
  fi
  if is_sim "$f"; then
    sim=true
    echo "sim: $f"
  else
    echo "code: $f"
  fi
done < <(git diff --name-only --no-renames "$base" "$head")  # a move lists both paths

emit "$code" "$sim" "$pixel" "$rust" "$viewer"
