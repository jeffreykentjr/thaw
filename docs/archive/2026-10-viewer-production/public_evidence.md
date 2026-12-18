# Checking public station evidence

In the conflicting reports missions, press J or click Station evidence to
open the public receipt drawer. It starts closed. Older and Newer let you
compare older deliveries with the latest receipt. Opening, paging and closing
the drawer do not issue a world command.

The drawer shows the observation tick, the delivering scientist, item and
quantity, and the station buffer before and after a delivery when those facts
were provided. Compare a radio claim with a matching receipt and what you
observed in the field. A missing receipt or a conflicting claim does not tell
you which scientist is responsible. The drawer cannot identify hidden causes
or predict future events.

Actions offers quarantine by crew name when the current observation permits
it. Filing takes the selected scientist's time. Choose Confinement in the
drawer to see each public confinement deadline and whether it has expired.
In these two missions, confinement does not stop the confined scientist from working. Its deadline
does not establish whether a report was truthful.

The drawer closes while an action picker, radio draft, message log or menu has
focus, and disappears at the debrief. After reconnecting, reopen it to inspect
the latest public facts. It is absent in missions that do not provide public
station receipts or confinement deadlines.

## Development verification, October 5

This record protects the claim that a player can read public receipt and
confinement facts through actual input, with no world commands from drawer
controls. Complete acceptance is pending. None of the seven bounded attempts
below passed the full input route. The null mission has not yet been exercised
through actual input. No paid calls were made.

The producer is viewer source `e3d252a786e694772972fec41329fe7918d6fc26`, stacked
on the human ping controls source `a15e3623aeba6ebf49cd21214933cc96c6c74294`.
Its artifacts are under
`~/Documents/scratch/thaw-public-evidence/.cache/public-evidence/`:

| Artifact | SHA-256 |
| --- | --- |
| `viewer-evidence` (copy of `thaw-viewer-evidence`) | `0596c5864af8a51a93fe7c933e221a5a9e212b058de59d21324524ba83ff4e40` |
| `web/thaw-viewer_bg.wasm` | `8bbf8520a884cc04638ea0ace047f2c802cb12ae68d038da30dffab6d0db43ed` |
| `web/webgpu/thaw-viewer_bg.wasm` | `3254f3868f868e01009be85dc6356db8d1cfc5188ff1cac3ecafb5ad82a6a992` |

Native formatting, check, clippy and the full viewer suite passed: 583 tests,
4 ignored. This includes eight evidence lifecycle/data tests and the named
quarantine picker test. Full CI passed on this viewer source
([run](https://github.com/jeffreykentjr/thaw/actions/runs/37353918954)).
The input runner is separately on the input branch and depends on this
producer. Its latest tested code is `8459898a7`, with 39 focused Python tests
passing. The scene, motion, art and equipment quality are not validated by
these checks. The world-only check is a UI lifecycle test, not a new capture.

Both unchanged seed-651 mission configs match their existing legal admission
records byte for byte. Each admission has a win at tick 2400, a passing repeat
and exact action replay, on simulator SHA-256
`32e5b7ee2b7755b108a47d334ae309ce8734671be9aac39b695182213faf14a7`.
Those records are under the input worktree's `.cache/curated-admission/`.
They establish legal admission, not completed human input acceptance.

All attempt artifacts and exact command/source contexts are retained under
`~/Documents/scratch/thaw-human-ping-input/.cache/trust-selfplay/`.
Each artifact directory contains the available screenshots, seat/action record
and native viewer log or browser console/UI log. Context JSON files also bind
the runner bytes, producer, backend, seed and command.

| Attempt directory | Runner / pace | Result and limit |
| --- | --- | --- |
| `native/native-conflicting_reports-b28ac168` | `2386d9643` / 30 | Receipt and confinement start rendered. Public deadline 2850 exceeds the 2400-tick mission; reconnect reached debrief before expiry proof. World outcome win, input check failed. |
| `native/native-conflicting_reports-de643e8a` | `2386d9643` / 15 | Only start submitted. One camera key took effect after a 15.539-second gap in UI probes; the 15-second observation check failed. |
| `native/native-conflicting_reports-b51812b6` | `f23c90ef4` / 15 | Receipt, confinement start and reconnect facts rendered. Deadline 2378 left 22 ticks before debrief; final drawer close raced debrief. World outcome win, input check failed. |
| `native/native-conflicting_reports-532b2b6a` | `382f1bdd9` / 10 | Start and travel submitted. Displayed tick stayed below required 493 and the observation check failed. Probe gaps of 16.687 and 18.061 seconds occurred around growing known-node observations. Failure image contains dark geometry and a large pale foreground shape. |
| `webgpu/webgpu-conflicting_reports-049115c0` | `382f1bdd9` / 10 | No command submitted. The inherited focus click at x900 was outside the 900-wide canvas; Enter did not start. |
| `webgpu/webgpu-conflicting_reports-6248396e` | `382f1bdd9` / 10, Start click | Exactly one start submitted. Camera key dispatch timed out in CDP; last scene probe tick 5. No renderer error logged. |
| `webgl2/webgl2-conflicting_reports-7cf277d8` | `8459898a7` / 10, Enter | Actual canvas 900 by 507. Focus click issued zero commands; one Enter gesture issued exactly one start. Camera input then timed out in CDP; only the start command was recorded. |

The last attempt validates the repaired Enter setup. Its exact command was:

```sh
cd ~/Documents/scratch/thaw-human-ping-input
THAW_SIM_BINARY=~/Documents/scratch/thaw-human-pings-backend-target/debug/thaw-sim \
.venv/bin/python tools/viewer/selfplay.py \
  --renderer webgl2 --mission conflicting_reports --pace 10 \
  --viewer-binary ~/Documents/scratch/thaw-public-evidence/.cache/public-evidence/viewer-evidence \
  --bridge-binary ~/Documents/scratch/thaw-human-pings-backend-target/debug/thaw-bridge \
  --verification .cache/curated-admission --out .cache/trust-selfplay/webgl2 \
  --web-dist ~/Documents/scratch/thaw-public-evidence/.cache/public-evidence/web \
  --browser-size 900x650
```

Native full-size receipt and confinement images were inspected; their drawer
text fits its panel. Unmodified full-route images, native 900-wide copies and
narrow browser receipt/deadline images remain required. The longer trust camera
wait is only an upper bound; it does not establish acceptable responsiveness.

A separate native timing diagnostic completed all seven actual-input checks
and an authoritative win with the unchanged runner `8459898a7` and mission at
pace 10. It used viewer source `e3d252a` with private discovery and constructor
timing prints, binary SHA-256
`58259d70dc71c11ae80dcf1a5b84db6b623c23d61e6e02f0df92c1c9c697075f`.
The command, exact runner snapshot, producer context, logs, result and timing
summary are retained under
`~/Documents/scratch/thaw-human-ping-input/.cache/discovery/`.
Run `run.sh` there from the input worktree to reproduce its command. The result
is `native-conflicting_reports-07496fd9/result.json`; its captured receipt,
confinement start, reconnect and expiry frames are respectively
`delivery-evidence-iso.png`, `confinement-start-iso.png`,
`confinement-reconnected-ego.png` and `confinement-expired-ego.png` in that
directory. The diagnostic result asserts displayed public facts and zero world
commands from drawer gestures. These new frames have not received an independent
visual review in this checkpoint.

The timing logs directly show whole-world reconstruction after new node
observations at ticks 184, 188 and 199. Each measured world construction takes
about 3.39 seconds, with dressing about 0.53 seconds; UI probe gaps at these
discoveries are 8.50 and 8.51 seconds. First-person transitions still pause
15.20 and 14.87 seconds. This instrumented success preserves all seven earlier
failures and does not establish acceptance for the unmodified producer or fix
the remaining stalls. Resume both missions on native, WebGPU and
WebGL2 after that work, including both cameras, displayed receipt and expiry
facts, read-only gestures, reconnect, debrief and authoritative wins. A fresh
independent review remains required.
