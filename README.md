<p align="center">
  <img src="docs/promo/thaw-cover.jpg" alt="Thaw: a leviathan passes over two scientists at the edge of a meltwater lake">
</p>

Thaw is a continuous-time agent swarm simulation and benchmark where the world
keeps moving while agents think. A team of scientists keeps a research base
alive on a thawing planet: they gather materials, process them into supplies
and bring them back while reserves run down and creatures arrive. Each
scientist can be a language model, a trained policy, a script or a person.

Most agent benchmarks pause the world while a model decides. Thaw runs the
same scenario with the clock paused or running, so you can measure what
thinking time costs a team. In our experiments, models that finished every
paused episode fell short once the clock ran while they thought, and models
that tied on a paused clock came apart when given identical delays.

The simulator is deterministic. Runs record the tick each command lands on,
replay exactly, and branch from a saved state so you can change one decision
and compare.

## Play

Thaw is also a human-playable game for Linux and macOS. The simulation runs
inside the game, with no server, account or model API. It is from
[Botty Shop Games](https://botty.games/).

On a Mac, install it with [Homebrew](https://brew.sh):

```sh
brew install --cask jeffreykentjr/thaw/thaw
```

Or download the [latest release](https://github.com/jeffreykentjr/thaw/releases/latest):
a tarball or AppImage for Linux, a zip for Apple silicon Macs or an
experimental zip for Windows on x86_64. The
[install notes](docs/release/desktop.md#installing) cover opening the Mac app
the first time and what Linux needs.

Choose First supply at the expedition menu. The
[First supply guide](https://jeffreykent.dev/docs/thaw/first-supply.html)
walks through your first shift, and [missions](https://jeffreykent.dev/docs/thaw/missions.html)
covers the rest.

To build the game from source instead, install the
[native dependencies](thaw-viewer/README.md#play-an-offline-expedition) and
run:

```sh
git lfs install --local
git lfs pull --include="thaw-viewer/assets/**,thaw-viewer/src/expedition/scenes/**" --exclude=""
cargo run --release --manifest-path thaw-viewer/Cargo.toml --features expedition
```

## Run an episode

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/quickstart.py
```

This builds the simulator, runs a scripted team, saves a recording and prints
the commands to watch it. Add `--smoke` for a short run without the recording.

## Evaluate an agent

Agents connect over ZMQ or through the local Python environments, which
include Gymnasium, PettingZoo, Inspect and verifiers adapters.

```sh
.venv/bin/python tools/baselines/heuristic_agent.py \
    --config latstress_1x --seed 42 --synchronous --no-realtime
```

`tools/baselines/llm_agent.py` runs model controllers, one per scientist or
one for the team. [Check the clock](https://jeffreykent.dev/docs/thaw/experiments.html#check-the-clock)
before you calibrate an experiment.

- [Python environments and adapters](openreward/PYTHON_API.md)
- [Protocol reference](docs/api.md)
- [Game rules](docs/rulebook.md)
- [Episode configs](episodes/README.md)

## Build a world

Episodes are TOML files. They set the map, team, resources, station demands,
goals and time limit, and turn on fog, floods, weather, pollution, wildlife,
research and hidden corruption. Events can react to play, such as a relay that
starts a resource boom or a thaw that opens a route. Start with the
[episode guide](episodes/README.md) and the
[authoring guide](docs/gameplay_authoring.md). New mechanics are compiled
code; see [adding a mechanic](docs/reboot/engine.md#9-adding-a-compiled-mechanic).

## Documentation

The [Thaw book](https://jeffreykent.dev/docs/thaw/) covers installing and
playing the game, running the simulator, measuring a team, branching a
decision and building worlds. Its sources are in `book/`. The
[docs index](docs/README.md) links the rest, and
[CONTRIBUTING.md](CONTRIBUTING.md) covers the layout, checks, determinism and
releases.

## Build and test

Requirements are the Rust toolchain pinned in `rust-toolchain.toml`, CMake and
Python 3.11 or later.

```sh
cargo build --release
cargo test --workspace
.venv/bin/python tools/smoke_test.py
```

## Citing Thaw

The paper, *Thaw: A Continuous-Time World for Cooperative AI Research*, is
coming soon to arXiv. The inference-delay experiments also appear in
*Thaw: Benchmarking LLM Controllers Under Inference Delay* at ICLR 2027. Until
the arXiv version is posted, cite the software:

```bibtex
@software{kent2026thaw,
  author  = {Kent, Jeffrey and Ronan, Robert and Lampouras, Gerasimos},
  title   = {Thaw: A Continuous-Time World for Cooperative AI Research},
  year    = {2026},
  url     = {https://github.com/jeffreykentjr/thaw},
  license = {MIT}
}
```

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).
