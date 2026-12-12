# Actual-scene crowd measurement

The opt-in harness measures an unmerged presentation candidate. The recovered
terrain, observed work poses and crowd caches still require production and art
acceptance. Current main's station service, captured-input bindings, replay
identity, loaded tool diagnostics and audio observation are preserved.

The first real matrix attempted both fixtures, all three cameras and all three
renderers. All eighteen cells failed before valid pacing. Six additional native
display retries also failed. The unchanged guard printed no exact shader error
identity, so those 24 attempts remain invalid measurements. Their faithful
negative record passed fresh review; the readiness and summary implementation
did not. The coordinator retains the sealed record under
`thaw-restart-evidence/quiet-candidate-crowd-measurement/` and its independent
review under `crowd-readiness-negative-fresh-review/`.

This repair waits for actual retryable Bevy shader availability and rejects
incoherent summary totals. Fresh source review and exact-head green CI are
required before a new frozen build and a new GPU reservation. No performance
result, dependency acceptance, renderer acceptance or retrospective FPS claim
follows from these source checks. Historical crowd means of about 48 to 89 ms
were measured at 1280 by 577 and are not a matched baseline.

## Readiness and actual clocks

All cached pipeline states are inspected, including retryable errors absent
from Bevy's waiting-ID iterator. Queued, Creating, ShaderNotLoaded and
ShaderImportNotYetAvailable keep readiness false. An actual completed pipeline
may become ready. Terminal shader errors abort with the real descriptor and
error details; a pending shader cannot hide a later terminal failure. Only the
existing exact unsupported WebGL2 sparse compute placeholder is excluded.
Real shader handles, layouts, other descriptors and other renderers still wait.
Assets must load, readiness loss after warmup aborts, and an exhausted recording
cannot print successful partial totals. No GPU object is fabricated in CPU
controls; actual successful readiness remains a subsequent rendering gate.

Statistics preparation first draws the cargo scenes already mounted on the
scientists so their real material and shadow variants can compile. After two
seconds of readiness it restores observed cargo visibility and waits another
two seconds before sampling. Seats keep observed cargo throughout, and ordinary
play has no preparation override. The playback tick stays paused during both
intervals. A later readiness loss still aborts the measurement. Use the same
preparation for baseline and candidate measurements; earlier measurements did
not use this step and do not establish a speedup.

Two seconds of ready observed visibility precede the requested twelve-second sample. Frame
intervals use Instant during Update, including rendering. Means use f64 sums;
p50, p95 and p99 use exact integer nearest ranks, ceil(count * percent / 100).
Reported intervals and clocks have six decimals. The consumer uses exact
fraction intervals of half a printed unit for rounding, checks possible sorted
sample bounds from every quantile and the slow count, and binds count * mean
to actual elapsed sample time. Completion must cross the requested duration
within one final frame interval. The request is normalized to the viewer's f32
argument representation before its reported value is compared.

Playback advances at sixty ticks per engine second. Bevy's virtual clock
clamps each real delta, normally at 0.25 seconds, so a long frame can advance
fewer ticks than its wall duration implies. The harness records accumulated
real and virtual deltas, maximum real delta, the unchanged clamp and the
sample's two offsets from the First-stage real clock. The consumer checks that
these clocks can describe the same sample and binds tick span to actual virtual
time. A conservative one-f32-ULP-per-update allowance covers playhead additions
and multiplication; it is not a wall-time allowance. Changing clock speed,
pausing it or changing its clamp during sampling aborts. These fields protect
against partial or fabricated duration totals; they are generated run evidence,
not a new persistent registry or source-fingerprint CI gate.

Fresh source review exposed another necessary clock constraint: the reported
maximum real delta represents at least one actual frame. Its excess above the
clamp must be lost from virtual time. A sample with one one-second stall and
eleven seconds of shorter frames has twelve real seconds but at most 11.25
virtual seconds. The consumer now subtracts that mandatory loss, allowing only
the recorded fields' rounding intervals. Matched controls accept actual clamped
playback and reject an invented full-speed tick span.

The result retains mean, p50, p95, p99, worst interval and the count above
1000 / 60 ms, plus actual viewport, camera, renderer, source and inputs. These
are viewer update intervals, not direct GPU timestamps. Native render
diagnostics remain in the raw log. Each real run must confirm the scene viewport;
a requested size or a browser's initial readiness JPEG is insufficient.

The browser benchmark route requires `at_tick` and passes it to the actual
playback initializer. The consumer compares the first measured tick with the
requested start normalized to f32, allowing only the printed six-decimal
rounding interval. Choose a start inside the recording: an out-of-range request
clamped by playback is refused as a different interval. A coherent timing
summary from the beginning of a recording is insufficient when a later start
was requested.

The bounded matrix after the clock repair exposed this missing browser start
binding: all twelve browser summaries started at tick 1 despite requesting
1200. They remain invalid. All three ordinary native cameras lost readiness
after warmup; only the three crowded native cameras produced valid requested
samples. This source change adds the requested-start binding and bounded
readiness diagnostics. It does not establish that native readiness loss is
fixed. On loss, the unchanged fatal guard reports the actual playhead and first
pending world-root/material dependency or last extracted pipeline cache state.
The pending asset states come from the same load-state snapshot as the gate.
Reasons keep only the first pending entry and at most 4096 characters plus a truncation
marker. Actual successful readiness requires a new reviewed exact-build run.

## Bounded build and quiet measurement commands

Run from this worktree after review and exact green CI. Use two different
private targets if native and WASM builds run concurrently, at most eight Cargo
jobs each. Seed only after the parent targets' known writers and locks are
quiet. Use owned systemd services with memory/task/runtime bounds, retained
actual live properties and control-group cleanup, as the recovery runbook does.
Never build into an immutable old bundle or edit a sealed source head.

```bash
set -euo pipefail
cd ~/Documents/scratch/thaw-restart-work/crowd-readiness-repair
export PYTHON=~/Documents/scratch/thaw/.venv/bin/python
export CARGO_BUILD_JOBS=8 CARGO_NET_OFFLINE=true
export PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig
export TRUNK_OFFLINE=true TRUNK_BUILD_FROZEN=true TRUNK_SKIP_VERSION_CHECK=true
unset THAW_WEBGPU_BUILD
source_pin=$(git rev-parse HEAD)
work=$(mktemp -d ~/Documents/scratch/thaw-restart-evidence/crowd-measurement-quiet.XXXXXX)
printf '%s\n' "$source_pin" > "$work/source.txt"
native_target=~/Documents/scratch/thaw-restart-builds/crowd-measurement-native-next
wasm_target=~/Documents/scratch/thaw-restart-builds/crowd-measurement-wasm-next
CARGO_TARGET_DIR="$native_target" cargo build --offline --frozen --release \
    --manifest-path thaw-viewer/Cargo.toml > "$work/native-build.log" 2>&1
(cd thaw-viewer && CARGO_TARGET_DIR="$wasm_target" env -u NO_COLOR \
    trunk build --release --offline --frozen --dist "$work/dist") \
    > "$work/browser-build.log" 2>&1
cp "$native_target/release/thaw-viewer" "$work/thaw-viewer"
```

The actual hook builds the default bundle and nested WebGPU page. Inherited
TRUNK_BUILD_FROZEN keeps the nested Cargo lock frozen, and offline settings
forbid dependency downloads. The shell stops before copying artifacts or
creating build records if either build fails. Retain actual commands, logs,
completion/source-end markers and artifact bytes; a zero shell marker after an
operator stop is insufficient, as the preserved aborted first attempt shows.

For native runs, the supervisor must create and own a private X11 compositor,
its DBus/runtime directory and authority file. A monitor larger than the client
lets a genuine 1280 by 720 window fit without later resizing. The supervisor
supplies the DISPLAY, XAUTHORITY, XDG_RUNTIME_DIR and DBUS_SESSION_BUS_ADDRESS
below from that owned display. Never substitute the desktop's values. Remove
Wayland at the real service boundary because the user manager can reintroduce
it despite a calling shell's unset. The retained native retry records show the
actual production environment fix without changing a global desktop variable.

After all owned builders close and the coordinator grants one quiet GPU slot,
run each renderer/camera case sequentially under its own finite service. The
native service invocation includes:

```bash
systemd-run --user --unit=thaw-crowd-native-next --working-directory="$PWD" \
    -p 'UnsetEnvironment=WAYLAND_DISPLAY WAYLAND_SOCKET' \
    --setenv=XDG_SESSION_TYPE=x11 --setenv=WINIT_UNIX_BACKEND=x11 \
    --setenv="DISPLAY=$DISPLAY" --setenv="XAUTHORITY=$XAUTHORITY" \
    --setenv="XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR" \
    --setenv="DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS" \
    -p RuntimeMaxSec=120 -p TimeoutStopSec=15 -p KillMode=control-group \
    -p SendSIGKILL=yes -p MemoryMax=4G -p CPUQuota=400% -p TasksMax=256 \
    -p LimitNOFILE=65536 "$PYTHON" tools/viewer/crowd_web_bench.py \
    "$work/dist" "$recording" "$outdir" --native-binary "$work/thaw-viewer" \
    --build-record "$native_build_record" --cameras full --seconds 12 --wait 90
```

Set recording, outdir and native_build_record for the exact cell first. Make
its mandatory source/build-log/artifact binding with the real CLI:

```bash
"$PYTHON" tools/viewer/crowd_build_record.py "$native_build_record" \
    --source "$source_pin" --fixture "$recording" --viewer "$work/thaw-viewer" \
    --build-log "$work/native-build.log"
"$PYTHON" tools/viewer/crowd_build_record.py "$browser_build_record" \
    --source "$source_pin" --fixture "$recording" --dist "$work/dist" \
    --build-log "$work/browser-build.log"
"$PYTHON" tools/viewer/crowd_web_bench.py "$work/dist" "$recording" "$browser_outdir" \
    --build-record "$browser_build_record" --renderers webgpu --cameras full \
    --seconds 12 --wait 90
```

A native cell without the service bounds, as the former `crowd_bench.sh BIN
RECORDING LABEL OUTDIR BUILD_RECORD` ran it:

```bash
"$PYTHON" tools/viewer/crowd_web_bench.py thaw-viewer "$recording" "$outdir/$label" \
    --native-binary "$bin" --build-record "$native_build_record"
```

Repeat full, follow and ego for native, WebGPU and WebGL2 on each fixture, using
unique service names and output directories. The browser caller also needs its
own finite service bounds. Retain every failed attempt in the denominator and
stop owned displays, browsers, profiles, sockets and groups afterward. Remove
only private duplicate bundle copies after their actual served maps, fixture
bytes and added harness are preserved and verified. Bound retained artifacts
and compressed logs. This path uses no screenshots or full-session exports
beyond the browser helper's small initial viewport-readiness proof.

The ordinary recording is `thaw-viewer/tests/art_fixtures/art_fauna.thawrec`,
SHA-256 `28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`.
The historical crowd recording is
`~/Documents/scratch/thaw-crowd-scale-work/crowd48_e4.thawrec`,
SHA-256 `8b7399b69a25e5f56b7fa144b3f96ea5ab59d8ebdabb78fa314c7a50be20e640`.
It is historical input, not a newly completed simulation. A later free fixture
regeneration uses a matching explicit SIM
(`.venv/bin/python tools/viewer/record_stress.py OUTPUT --sim "$SIM"`);
it gets a separate source/config/controller/input binding and denominator.

After valid source-bound pacing, run the existing motion, void, toggle and
determinism comparisons on the same source and artifacts without changing
allowances. A fresh reviewer must audit the complete results before choosing
LOD or seeded GPU-effects trials. The draft stays held while dependencies,
physical art, rendering and these measurements remain unaccepted.
