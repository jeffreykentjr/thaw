# Record episodes as datasets

The pixel export tools are an experimental path from a recorded Thaw episode to
seat-filtered images and a local LeRobot dataset. They can replay supported
source runs, render what each scientist was allowed to see, and align those
images with actions, messages, and simulator ticks. They do not evaluate an
agent that acts from pixels, upload data, or guarantee that every old run can
be replayed. Historical runs require a compatible simulator and viewer; see the
[internal pixel replay and export status](../../docs/reboot/STATUS.md) for the
current limits.

## Try the complete free example

The [complete free episode example](#complete-modern-free-episode) below runs a
small episode with a scripted policy, exports its sampled views to LeRobot, and
checks the result with the official loader. Build the simulator and native
viewer first:

```sh
cargo build --release --bin thaw-sim
(cd thaw-viewer && cargo build --release)
```

Install the export dependencies in a separate environment. On Linux, install a
compatible CPU PyTorch build first if you do not want a GPU build:

```sh
python3 -m venv .venv-pixel
.venv-pixel/bin/pip install -r requirements-dev.txt
.venv-pixel/bin/pip install -r requirements-pixel.txt
```

To check the LeRobot writer and loader without running a simulator episode:

```sh
.venv-pixel/bin/python -m pytest -q tools/pixel/test_lerobot_schema.py
```

An exported dataset contains one row per sampled tick, one image stream per
scientist, and aligned action and message events. The video is H.264 encoded,
so decoded video pixels can differ slightly from the source PNG. Exports are
written locally; this repository does not upload them.

## Advanced export workflows

The examples below cover complete episodes, counterfactual pairs, and
trajectory conversions. Most require a built simulator and viewer as well as
the dependencies above. For source-level replay checks, historical artifact
availability, and detailed validation results, use the linked internal status
record rather than treating these implementation notes as a general archive
replay guarantee.

## Complete modern free episode

`export_replay_episode.py` publishes every sampled post-tick frame from a
finished episode, including its terminal tick. It requires an authoritative
terminal result, an integer source tick rate, and an FPS that lands on both
tick 1 and the terminal tick. It runs two source replays, derives each seat's
filtered view, renders every seat at every capture tick, and verifies the
published dataset with the official LeRobot loader. The writer streams frames
through its disk staging area for the complete episode. Nothing is uploaded.

`episodes/pixel_generated_full_24.toml` is a free generated two-scientist
fixture with a 24-tick horizon. Run it with the fake provider, then pass its
trace and result log to the exporter:

```sh
THAW_SIM_BINARY=/path/to/current/thaw-sim .venv/bin/python \
  tools/baselines/llm_agent.py --provider fake --model openai.gpt-5.6-fake \
  --config pixel_generated_full_24 --seed 6055849967912820470 \
  --synchronous --no-realtime --sync-tool-mode nonblocking \
  --architecture per-agent --fake-policy heuristic-mem --max-steps 0 \
  --step-log /tmp/pixel-full-trace.jsonl --run-id pixel-free/complete-24 \
  --per-agent-serial --messaging off --assigned-latency-ticks 1 \
  --final-snapshot on > /tmp/pixel-full-result.log

.venv-pixel/bin/python -m tools.pixel.export_replay_episode \
  --trace /tmp/pixel-full-trace.jsonl --result /tmp/pixel-full-result.log \
  --sim-binary /path/to/current/thaw-sim \
  --source-sim-sha256 "$(sha256sum /path/to/current/thaw-sim | cut -d' ' -f1)" \
  --source-runner-commit "$(git rev-parse HEAD)" \
  --viewer-binary /path/to/current/thaw-viewer --fps 2 \
  --out-dir /tmp/pixel-full-export
```

Build the viewer from the current source before capture. Current simulator
snapshots keep terminal score redelivery outside world state, so strict replay
matched in repeated modern free runs. For sources recorded before that fix,
this exporter accepts only a zero versus one resend-counter difference after
comparing the complete decoded terminal worlds. Larger differences block
export. Earlier ticks, outcome, score, seat views and frames still have exact
checks. The bounded-window command retains its stricter default replay check.

### First-person (Ego) export

Every exporter takes `--camera follow` (the default, the isometric camera
following each scientist) or `--camera ego`, which renders each scientist's
own eye: a perspective view 16.5 units above the ground with a 75 degree
horizontal field of view, looking where the scientist walks or works. Ego
frames are world only (no HUD), the scientist's own body is hidden, and only
what that seat knows is drawn, as in the follow camera. For the 24-tick free
episode above:

```sh
.venv-pixel/bin/python -m tools.pixel.export_replay_episode \
  --trace /tmp/pixel-full-trace.jsonl --result /tmp/pixel-full-result.log \
  --sim-binary /path/to/current/thaw-sim \
  --source-sim-sha256 "$(sha256sum /path/to/current/thaw-sim | cut -d' ' -f1)" \
  --source-runner-commit "$(git rev-parse HEAD)" \
  --viewer-binary /path/to/current/thaw-viewer --fps 2 --camera ego \
  --out-dir /tmp/pixel-ego-export

.venv-pixel/bin/python -m tools.pixel.verify_lerobot /tmp/pixel-ego-export/dataset
```

The verifier prints `"camera": "scientist_ego"` and the projection. The
Hugging Face and RLDS conversions below work unchanged and carry a `camera`
column (HF) or episode field (RLDS). `export_replay_window.py`,
`export_counterfactual_pair.py`, `tools/seat/null_frame_gate.py` and
`tools/seat/offline_capture.py` take the same flag.

One dataset holds one camera. The capture reports name the camera
(`scientist_follow_snap` or `scientist_ego`) with its projection, and the
assembler refuses an unknown camera, a projection that differs from the
allowlist in `lerobot_schema.CAMERAS`, or frames from more than one camera
across seats and ticks. Each seat keeps the key
`observation.images.seat_{k}`. The manifest schema is `thaw-p6-v2`, which adds
`camera`, `projection` and `world_only`; the verifier still reads
`thaw-p6-v1` manifests, which are follow captures.

A counterfactual pair renders all three branches with the one camera and
checks that every frame names it. In first person the seat's own work shows
at eye level: the gloved hand and tool rise into the lower frame, the eye
turns and looks toward the node, and the sparks fly there. The Move and Gather
pairs both publish in first person, with the first pixel difference at or
after the first view difference (tick 3 for the Gather pair, the view-change
tick, where the tool first shows).

### Hugging Face trajectory view

`export_hf_trajectory.py` turns a verified local LeRobot episode and its
filtered seat-view files into a local Hugging Face `datasets` directory. Each
row is one seat at one capture tick, with its filtered JSON observation, decoded
seat image, source action and message events, command mask, condition, seed,
source run, and branch. The prior capture tick identifies the interval covered
by that row's events. An action recorded at landing tick T affects the world
from tick T+1. `is_last_capture` marks the last available row; it does not
claim the episode terminated. Canonical world snapshots are excluded from the
trajectory dataset. The exporter requires the filtered views to match the
LeRobot input links and reopens the output with the official `datasets` loader.
For the complete free episode above:

```sh
.venv-pixel/bin/python -m tools.pixel.export_hf_trajectory \
  --dataset /tmp/pixel-full-export/dataset \
  --views-dir /tmp/pixel-full-export/views \
  --out-dir /tmp/pixel-full-hf

.venv-pixel/bin/python -c 'from datasets import load_from_disk; d = load_from_disk("/tmp/pixel-full-hf"); print(len(d), d[0]["sim_tick"], d[0]["seat"])'
```

The 24-tick, two-seat free episode yields 48 rows. This adapter uses the
decoded LeRobot video, which is H.264 and therefore lossy against the source
PNG. It does not upload to the Hub or infer terminal rewards from the last
captured frame.

### Longer free source with action intervals

`episodes/pixel_generated_full_241.toml` keeps the same public train map but
runs to tick 241, with a terrain disaster at tick 120. The fake heuristic
scientists gather and then move. Record the source at an explicit 60-tick
clock so 6 FPS selects ticks 1, 11, ..., 241, including the terminal tick:

```sh
THAW_SIM_BINARY=/path/to/current/thaw-sim .venv/bin/python \
  tools/baselines/llm_agent.py --provider fake --model openai.gpt-5.6-fake \
  --config pixel_generated_full_241 --seed 6055849967912820470 \
  --tick-rate 60 --synchronous --no-realtime --sync-tool-mode nonblocking \
  --architecture per-agent --fake-policy heuristic-mem --max-steps 0 \
  --step-log /tmp/pixel-long-trace.jsonl --run-id pixel-free/sample-241 \
  --per-agent-serial --messaging off --assigned-latency-ticks 1 \
  --final-snapshot on > /tmp/pixel-long-result.log

.venv-pixel/bin/python -m tools.pixel.export_replay_episode \
  --trace /tmp/pixel-long-trace.jsonl --result /tmp/pixel-long-result.log \
  --sim-binary /path/to/current/thaw-sim \
  --source-sim-sha256 "$(sha256sum /path/to/current/thaw-sim | cut -d' ' -f1)" \
  --source-runner-commit "$(git rev-parse HEAD)" \
  --viewer-binary /path/to/current/thaw-viewer --fps 6 \
  --out-dir /tmp/pixel-long-export
```

The source run is 241 ticks, while the exported dataset contains 25 sampled
post-tick rows with two filtered seat videos, or 50 images. Source commands
landing between captures remain on the next row with their original ticks.
This is sampled visual coverage across the completed source, not a frame for
every simulation tick. The native end-to-end test is opt-in with
`THAW_SIM_BINARY` and `THAW_VIEWER_BINARY`; the ordinary pixel tests continue
to check the official writer and loader without requiring a GPU in CI.
On the current Linux build, the fake source recorded eight Gather and two Move
commands. The 25-row export placed them at their original landing ticks in
five capture intervals, and the official loader verified both seat videos.
The local export took 121 seconds, peaked at 1.86 GB resident memory while
running the native viewer, and used 18 MB of disk including intermediate PNGs
and replay files. This is a bounded free fixture, not historical replay or a
claim of full-rate video coverage.

The exporter can render two independent capture ticks at a time per seat with
`--capture-workers 2`. The default is one worker, preserving the serial memory
profile; values above two are rejected because they have not been measured.
Each tick still gets a fresh viewer, the same 120-frame warmup, its own
filtered-seat prefix and snapshot check, and an individual capture report.
The source checks run before rendering, and the report keeps capture tick order.
On the same 241-tick trace and debug sim/viewer binaries, the earlier serial
run (equivalent to `--capture-workers 1`) took 121.39 seconds and peaked at
1,858,800 KiB;
with `--capture-workers 2` it took 67.53 seconds and peaked at 3,629,348 KiB
(`--fps 6`, 25 ticks, two seats, measured with
`/usr/bin/time -f 'wall_seconds=%e max_rss_kib=%M'`). This is about 1.8 times
as fast at about twice the peak memory. The source replay and
filtered-view checks passed, all 50 images were rendered, and the official
LeRobot loader verified the resulting dataset. Compared with the serial
export, every frame's tick, seat, filtered-view prefix, world hash and viewer
binary hash matched. Forty-eight raw RGB hashes matched; two frames differed
by one pixel each. A separate serial rerender reproduced one of those two
parallel outputs, so exact GPU byte identity is not a reliable throughput
check on this machine. No capture was accepted through a relaxed image check.

For a verified control/intervention pixel pair, pass its published directory
instead of `--dataset` and `--views-dir`:

```sh
.venv-pixel/bin/python -m tools.pixel.export_hf_trajectory \
  --pair-dir /tmp/pixel-pair-export \
  --out-dir /tmp/pixel-pair-hf
```

This writes one local dataset with control rows followed by intervention rows,
each ordered by capture tick and observed seat. The exporter checks both
LeRobot videos, the pair report, branch labels, ticks, filtered seat views,
and the reported first view and recorded source-frame differences. The pair exporter
currently records one observed seat, so this yields two rows per capture tick.
The seat column keeps that scientist's original ID even though each branch
video stores it as `seat_0`. No world snapshot is copied into the HF rows.
The pair directory may be moved after export; the adapter reads the verified
branch datasets from that directory.

### RLDS trajectory view

`export_rlds.py` converts the local seat-safe Hugging Face trajectory above to
RLDS episodes in TFDS. It makes one episode per source, branch, and scientist.
Each step carries the filtered observation and decoded seat image. Actions are
assigned to the step interval containing their recorded landing tick, even if
the source attached the event to a later capture row. Commands before the first
capture and at or after the final capture remain in episode prefix and suffix
fields. Message events keep their source capture row because a delivery or
inbox observation is not an action. `is_last` marks the end of the captured
window and `is_terminal` is false; the export invents no reward or terminal
outcome. The image is the decoded H.264 frame from the LeRobot source.

TensorFlow and the pinned LeRobot environment have conflicting dependencies,
so install the TFDS adapter in a separate Python 3.12 virtual environment:

```sh
python3.12 -m venv .venv-rlds
.venv-rlds/bin/pip install -r requirements-rlds.txt
NO_GCE_CHECK=true .venv-rlds/bin/python -m tools.pixel.export_rlds \
  --trajectory /tmp/pixel-pair-hf --out-dir /tmp/pixel-pair-rlds
NO_GCE_CHECK=true .venv-rlds/bin/python -c 'import tensorflow_datasets as tfds; d = tfds.builder_from_directory("/tmp/pixel-pair-rlds").as_dataset(split="train"); print(sum(1 for _ in d))'
```

The exporter reopens and checks the written dataset with the official TFDS
loader. It writes locally and does not upload a dataset.

### Free restored Move pair

The generated 24-tick run can also produce a compact control versus Move
pair. Fork its replay snapshot at tick 20, after the last recorded command.
`counterfactual_pair.run_pair` first restores twice with the same empty
schedule and checks raw state equality. It then sends one Move after tick 21.
The control continues the source state through tick 23, while scientist 0's
filtered view and rendered frame first change at tick 22. Movement may draw
from the perception random stream; the other named streams must remain equal.

Use the `replay/report.json` and `views/` created by the complete episode
export above. This free Python call writes local branch snapshots and a pair
report:

```python
from pathlib import Path
import json
from tools.seat import counterfactual_pair as pair

root = Path("/tmp/pixel-full-export")
source_path = root / "replay/report.json"
source = json.loads(source_path.read_text())
result = pair.run_pair(
    config="pixel_generated_full_24", seed=6055849967912820470,
    tick_rate=2, snapshot=(root / "replay/snapshots/tick_00000020.msgpack").read_bytes(),
    schedule=[], end_tick=23, sim_binary=Path("/path/to/current/thaw-sim"),
    source=source["source"], controller_version="fixed-wire-v1",
    pair_id="pixel-free-move-20", source_replay_report=source_path,
    intervention=pair.Intervention(
        pair.Dispatch(21, 0, {"Move": {"target": {"x": 0.0, "y": -90.0}}}),
        "move_to_zone_5", ("fauna", "corruption", "disasters", "telemetry")),
    snapshot_dir=Path("/tmp/pixel-pair-snapshots"),
    capture_ticks={20, 21, 22, 23}, compare_seat=0)
assert result["passed"]
Path("/tmp/pixel-pair.json").write_text(json.dumps(result) + "\n")
```

The paired exporter renders only scientist 0's filtered seat and publishes
four rows per branch through the official LeRobot loader. The null repeat is
checked in state, view and pixels, but only control and intervention are
published. The dataset rows retain canonical world state for research; the
renderer receives only the filtered seat messages:

```sh
.venv-pixel/bin/python -m tools.pixel.export_counterfactual_pair \
  --pair-report /tmp/pixel-pair.json \
  --source-report /tmp/pixel-full-export/replay/report.json \
  --view-report /tmp/pixel-full-export/views/report.json \
  --trace /tmp/pixel-full-trace.jsonl \
  --source-seat-file /tmp/pixel-full-export/views/seat_0.jsonl \
  --viewer-binary /path/to/current/thaw-viewer \
  --out-dir /tmp/pixel-pair-export
```

The same modern free fork can send one directed Note from scientist 0 at tick
21 or withhold it. Scientist 1's exact-tick inbox is projected into its seat
result; the delivered Note and native recipient pixels first differ at tick
22. Each branch publishes four official LeRobot rows for scientist 1, and the
local paired Hugging Face export loads eight seat-safe rows. Run
`test_modern_counterfactual_note_reaches_recipient_pixels_and_loader` with
`THAW_SIM_BINARY` and `THAW_VIEWER_BINARY` set to reproduce the native pair.

The own-seat pair also accepts an offered Gather action. The free source seat
at tick 1 offers a cryo node. An idle scripted source lets a Gather sent at
tick 2 change the filtered view and the follow seat pixels at tick 3; the
exported action row carries that node's wire payload.
The Move and Gather cases share the native pair test above.

Both free forks start after a no-command source tail. They reproject current
seat observations without restoring the runner's fog memory or commanded
target hint. They do not rerun a controller or replay historical episodes.
The pixel CI fixture checks the seat, tick, snapshot path, and exported RGB
comparison without native binaries. The full native capture and official loader
path is verified locally with `THAW_SIM_BINARY` and `THAW_VIEWER_BINARY` set.

## Historical recordings

Short windows from an older run can be exported only when its source artifacts
can be replayed with a compatible simulator. Not every archived run has those
inputs. Historical replay results and current source availability are tracked
in the [internal pixel replay and export status](../../docs/reboot/STATUS.md).
