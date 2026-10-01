# Local Python environments

`openreward/` contains the local Python harness used to run Thaw episodes and
connect research code to the simulator. It does not require a hosted OpenReward
account and does not make model calls by itself.

The synchronous API starts a local `thaw-sim` process, advances it one step at
a time, and returns each scientist's filtered observation. It supports saved
snapshots and branching comparisons. Higher-level adapters expose team or
single-scientist control through Gymnasium and PettingZoo, with additional
Inspect and verifiers task interfaces.

From the repository root, build the simulator and install the development
dependencies:

```sh
cargo build --bin thaw-sim
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

Start with the [Python environment guide](PYTHON_API.md) for runnable examples
and adapter details. For the complete platform overview, see the [repository
README](../README.md); for the raw socket interface, see the [ZMQ API
reference](../docs/api.md).
