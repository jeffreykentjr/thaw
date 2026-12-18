# Recorded browser audio timeline

Browser-session movies now fill recorded timestamp holes with silence before
adding each segment's recorder offset and mixing the segments. Later sounds
keep their recorded timing instead of inheriting a sample clock that omitted
the holes. The raw WebM files remain unchanged. Native recording and the
viewer, generic clips and existing radio cast keep their existing paths.

The browser-only ffmpeg filter uses `aresample=async=1:min_comp=0.01:`
`min_hard_comp=0:max_soft_comp=0`. Compensation adds or removes whole samples;
it never stretches audio or changes pitch. Packet-clock differences below
10 ms are treated as jitter, so ordinary rounded timestamps do not repeatedly
splice audible samples. This is a timing tolerance, not evidence that small
capture gaps never occur. The segment's existing start offset and the first
decoded timestamp remain in force, without forcing a new zero timestamp.

The small synthetic reproduction uses two-second Opus segments with tones,
impulses and deliberate timestamp holes of 0.229, 0.846 and 0.133 seconds,
plus a second segment anchored after a reload interval. The old production mux
retains all three AAC timestamp holes and omits more than one second of decoded
samples. The corrected production mux has a sample-contiguous decoded clock,
silent holes and reload absence, and the expected later tone and impulse
positions. Tone duration and frequency remain unchanged within codec precision.
Separate controls preserve ordinary no-gap mux sample counts and positions,
all decoded samples under small packet jitter, the native mux path and mux
failure reporting. Run them with the repository virtual environment:

```sh
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q \
  tools/viewer/test_selfplay.py -k \
  'browser_mux_fills or contiguous_recorded_audio or recorded_audio_mux_failure or browser_packet_jitter'
```

The bounded CPU reproduction and its original failed attempts are retained at
`~/Documents/scratch/thaw-restart-evidence/recorded-audio-timeline/`.
Its audit script, commands, measured clocks and small generated media explain
the mux defect. The earlier failed companion capture stays failed and read-only
under `thaw-restart-evidence/failed-companion-record-audit/`; its original raw
segments already contain timestamp holes. Its measured 5.712-second interval
without a segment and 6.967-second detected silence are different quantities.

Silence filling cannot recover missing browser samples or establish the cause
of the tap/capture gaps. No new browser output, hardware playback, game capture
or listening assessment ran here. Fresh source review, exact green CI and new
producer-bound captures with listening remain acceptance gates.
