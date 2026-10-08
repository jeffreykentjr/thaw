# Browser capture repair

A diagnostic of the unchanged First supply companion run showed that the viewer
emitted settled debrief counters promptly while the input driver consumed a
stale CDP event queue. The original 15-second gate failed. The diagnostic's
substantial profiling overhead limits its measured latency; an early odd-height
JPEG also stopped its recorder, so it provides no full movie or audio evidence.
The external diagnosis is retained under
`thaw-restart-evidence/terrain-debrief-diagnosis/HANDOVER.md`.

This source candidate continuously drains the input driver's CDP connection,
keeps its latest public UI state, matches command responses by request ID, and
bounds the whole command including send-lock wait and response wait. Nested
browser calls respect the original predicate deadline. The displayed-debrief
timeout remains 15 seconds. A separate bounded queue preserves public log rows;
writer failure or overload rejects the capture instead of accepting missing logs.
Socket, reader, logger and driver cleanup retain their first failure and attempt
independent owners.

Before the recorder starts or the game navigates, readiness probes establish the
actual compositor JPEG dimensions. Probe images precede the movie and contain no
game loading. Every recorded JPEG must then match the exact requested viewport;
a mismatch retains the offending JPEG and fails. Recorded frames are never
resized or skipped to satisfy the check. Native capture remains separate.

The new CDP helper joins the existing actually loaded helper binding. Cached
source, retained aliases and altered effective owner methods are rejected.
Real WebSocket controls exercise idle high-rate events, delayed and absent acks,
continuous events across a deadline, blocked sends/logs and socket/reader teardown.
All earlier selfplay, pixel, source-binding and cleanup controls remain required.
The first tools-only review rejected recorder teardown on an actual held
WebSocket send lock: its descriptor, receiver and bounded workers remained live.
The repair cancels waits on the same underlying send lock, releases the transport
before protocol close, retries failed partial closes, and joins its owned audio
flush thread while retaining the original failure. The replacement control uses
the source constructor, a real RFC 6455 peer and ffmpeg; it keeps the injected
lock held until descriptor, reader, worker and encoder cleanup are verified.
Active send-lock methods, cancellation owner and socket alias are also bound.
The actual encoder controls exposed a missing fast-tier CI dependency: that
runner now installs ffmpeg through the same bounded package helper before
running the tests. The failed dependency run remains preserved.
The sealed rejection and separate repair handover remain under
`thaw-restart-evidence/browser-capture-tools-review/` and
`thaw-restart-evidence/browser-capture-tools-repair/`.
An actual CPU Chrome control reproduces the original ordering failure: an
actual 1280x577 JPEG has 1280x720 metadata. With readiness before recording,
the same control produces the requested dimensions and the actual browser
constructor encodes nine 1280x720 frames that fully decode. This is a software
browser control, with no game or audio admission. The earlier failed constructor
attempt remains preserved in `thaw-restart-evidence/browser-capture-repair/`.

This tools-only continuation preserves the nine Python capture/helper files
from the combined repair checkpoint without carrying its candidate renderer.
It starts from current main. Parent source reviews do not approve this repair
or any runtime. Viewer Rust, bundled assets, simulator, protocol and episode
settings are unchanged. Browser audio clock gaps remain unclassified. Fresh
independent source review, exact green CI, new producer-bound native/WebGPU/WebGL2
actual-input runs, full movie decoding, whole-scene readability and listening
remain required before acceptance. No new game or GPU campaign is admitted here.
