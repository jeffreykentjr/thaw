# Release-build recovery control repeat

A fresh release simulator repeated the [pilot-seed controls](RESULTS.md) on
the same five seeds and reference policies. All 60 sampled-clock and 60
synthetic measured-clock episodes completed and replayed their scores. Both
model labels under both timing modes kept the same control contrast: recovery
won 5/5 in both worlds, the fixed policy won 5/5 without flood and 0/5 with
flood, and the passive policy won 0/5 in either world. This is a compatibility
repeat, not a new held-out sample or a model result. No hosted calls were made.

The release simulator also replayed all 120 original debug-build action
schedules and scores. For all 60 fresh sampled-clock episodes, the model-tool
prompt and schema, action schedules, charged sampled timing, public tool
responses and terminal outcomes matched the debug runs exactly across 2,895
decision rows. Measured-clock timings naturally varied; their independent raw
audit checked 17,690 billed windows, 230 actions, 20 blocked waypoint
attempts and 10 recovery commands, plus matching pre-flood task state. All
120 release episodes also passed a relocated score replay.

The release binary SHA-256 is
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
It was built with `cargo build --release -p thaw-sim` using Rust and Cargo
1.99.0 from the simulator source at `archive/recovery-pilot-controls-20261104`;
the simulator and Cargo source files are unchanged from that tag. Both
committed baseline and Bevy determinism witnesses passed their two-condition
checks without re-recording.

Raw release traces, simulator, source, audits and replay reports are archived
under `recovery-pilot-controls-release-20261104`. The 451-object archive's
`SHA256SUMS` SHA-256 is
`167b65e40487e050fc2464671e3739d02e938c20ef5e3c28e68b734f65cf7585`.
The downloaded manifest and 83 sampled files matched; all 24 seed-7401
episodes replayed from the restored archive.
The debug archive and release archive are separate, so the sampled comparison
can be repeated against both:

```sh
chmod +x /path/to/release/thaw-sim
.venv/bin/python /path/to/release/source/audit_sampled.py \
    --out-dir /path/to/release/sampled --sources /path/to/release/sources
.venv/bin/python /path/to/release/source/audit_measured.py \
    --out-dir /path/to/release/measured --sampled-dir /path/to/release/sampled
.venv/bin/python /path/to/release/source/compare_release_sampled.py \
    --debug /path/to/debug/sampled --release /path/to/release/sampled
.venv/bin/python /path/to/release/source/replay_restored.py \
    --data /path/to/release --sim-binary /path/to/release/thaw-sim --workers 6
```

Run from the repository root at the producer tag after verifying both archive
manifests. The relocation replay verifies each recorded configuration hash;
the original traces contain absolute episode paths.
