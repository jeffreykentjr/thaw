# Raw browser recording clock

The browser session recorder now owns a zero-offset `ConstantSourceNode`
connected only to its `MediaStreamAudioDestinationNode`. When mirrored game
sources fall silent or disconnect, this node keeps the raw recorder clock
running and records the absence as silence. It never connects to the audible
destination and does not alter the game mixer, native capture, source gain or
the existing [movie export clock repair](recorded_audio_timeline.md).

Recorder start offsets and source connection/disconnection mirroring retain
their existing behavior. Stop releases the clock node exactly once, including
inactive recorder, closed context and failed start/stop paths. Repeated stop
shares the same outcome. Recorder errors remain visible, and already pending
chunks finish before explicit stop reports an error. Page teardown requests
the same cleanup; the capture driver still flushes before reload.

Eleven portable JavaScript lifecycle checks in `tools/viewer/test_selfplay.py`
cover ownership, repeat stop, inactive and closed contexts, page teardown,
first-error retention and pending-chunk flushing. Bounded no-device Chromium checks execute
the actual production script across source disconnect, a main-thread stall,
reload and cleanup failures. The old script's control omits a roughly
650 ms disconnected interval from decoded samples; the new script retains
the raw sample clock through it. Stereo channel identity, 440/660 Hz tones
and recorder offsets are checked without rate or channel conversion.

Commands, exact source bindings, small raw clips and cleanup checks are at
`~/Documents/scratch/thaw-restart-evidence/browser-audio-clock-repair/`.
The prior diagnosis and all historical captures remain unchanged.

This is capture timeline robustness. Missing runtime sound stays missing.
The main-thread buffer scheduler can still starve, and its architecture
decision remains queued. Actual game-load continuity, sound/action alignment,
hardware listening and perceptual quality remain open. Fresh source review
and exact green CI are required before this repair is admitted.
