# Status

Last updated: 2026-12-17.

Thaw is a research benchmark first. The simulator, the Python harness, the
viewer and the episode library are usable today; the player-facing game is
under development.

## What works

- The simulator, its ZMQ protocol (`docs/api.md`) and the local Python API
  with Gymnasium and PettingZoo adapters (`openreward/PYTHON_API.md`).
- Deterministic replay: every committed witness reference in
  `docs/reboot/witness/` replays to the same trace (`docs/reboot/engine.md`).
- Snapshot and restore, so an experiment can branch from a saved state.
- The episode library and its mechanics: fog, thaw, floods, depletion, fauna,
  corruption, weather, pollution, research, construction and repair
  (`episodes/README.md`).
- The native and browser viewer, the human seat, and the offline desktop
  expedition (`thaw-viewer/README.md`).
- Desktop releases for Linux and macOS: a `viewer-X.Y.Z` tag publishes the
  GitHub release and updates the Homebrew cask (`docs/release/desktop.md`).
  No release has been tagged yet.

## Priorities

1. **Headless correctness and reproduction.** Clock accounting, exact recorded
   replay, information boundaries and team costs on current main.
2. **Experimental calibration.** Matched competent and naive scripted teams
   for every implemented mechanic family, with minimum-effect gates before any
   model confirmation run.
3. **Desktop playtest.** Check whether first-time players can finish a shift
   without outside help.
4. **Later.** Hosted play and further visual production follow the
   [play roadmap](../play/README.md).

## Known gaps

- A full human Training episode by a new player has not been completed.
- The viewer's comparison mode and sidecar are native only.
- Windows is not supported yet.
- Older paid runs used simulator binaries from before later fixes; each run's
  README records the build it used.

The direction and its history are in [MANIFESTO.md](MANIFESTO.md), and the
working rules are in [CONTRIBUTING.md](../../CONTRIBUTING.md).
