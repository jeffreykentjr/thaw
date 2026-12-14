# Try a different decision

Start a two-scientist episode with limited sight. Save the first turn, let both scientists wait, then restore and repeat. Finally send a note from one scientist to the other at that same turn.

Run this from the project root after [building the simulator](install.md).

```sh
.venv/bin/python - <<'PY'
from openreward.python_api import ThawMultiSeat

with ThawMultiSeat() as team:
    turn = team.reset("fog_r60_1x", seed=7)
    saved = team.save_snapshot()
    wait = {0: "Noop", 1: "Noop"}
    control = team.step(wait)
    assert team.restore_snapshot(saved) == turn
    assert team.step(wait) == control

    team.restore_snapshot(saved)
    note = {"SendMessage": {
        "message": {"sender": 0, "tick": turn.tick,
                    "payload": {"Note": {"text": "Check the route"}}},
        "target": {"Agent": 1}}}
    branch = team.step({0: note, 1: "Noop"})
    assert branch.tick == control.tick
    assert "Check the route" in str(branch.observations[1]["messages"])
    assert "Check the route" not in str(branch.observations[0]["messages"])
    print(branch.observations[1]["messages"])

    restored = team.restore_snapshot(saved)
    assert restored == turn
    assert team.step(wait) == control
PY
```

Look for the note in scientist 1’s inbox. This checks delivery. To test whether a message changes behavior, let a controller read its own inbox and continue each branch. Compare subsequent actions.

A snapshot contains the simulator state and the filtered views at the saved tick. Save it before the episode ends. If you bring your own controller, restore its memory and random state separately. The runner for individual language model agents has its own checkpoint format that includes conversation context and pending decisions.

In the checkout, `openreward/PYTHON_API.md` covers the synchronous API, Gymnasium and PettingZoo. For the wire messages and action fields, see `docs/api.md`. The simulator validates actions against the current world.
