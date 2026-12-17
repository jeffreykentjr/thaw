# Scripts

- `quickstart.py`: builds the simulator, runs a scripted team, saves a
  recording and prints the commands for watching it. `--smoke` runs a short
  episode without the recording or the viewer bridge. See the root `README.md`.
- `play.py`: the human-seat launcher (`tools/seat/play.py`); see
  `thaw-viewer/README.md`. `test_play_port.py` checks it against the behavior
  recorded in `play_pins.json`.

The April 2026 sweep scripts that drove the retired RL training runs are not
part of this repository.
