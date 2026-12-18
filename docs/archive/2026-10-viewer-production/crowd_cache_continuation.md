# Crowd presentation caches

This draft remembers pure ground heights, scientist body paths, animation clip
states and shared position samples. It keeps the existing computations and uses
replay time. Sample eviction preserves the shared avoidance values within a
crowded frame. New frames invalidate both focused and spectator body windows at
the episode's tick rate; resends, rewind and model replacement forget changed
history.

Ground samples use the actual installed map while terrain replacement is
pending. Applied regions are intersected with current public permission before
caching. Exact map inputs, installed revision and complete region geometry
prevent equal-count replacements or changed permissions from borrowing an older
surface. Replay clones begin with empty pure caches and retain their own
installed-surface snapshot.

The source combines the separately reviewed replay identity repair and the
combined terrain/observed-work draft with current main. Accepted capture tools
and requirements stay on current main's versions. Those dependency approvals
are not approval of this cache combination. The coordinator holds this draft
until its source dependencies are accepted on green main and a new independent
integration review passes.

Focused production checks cover position-sample churn, shared focused/spectator
windows at high episode rates, frame resends and rewind, replacement generation,
installed/pending ground, public permission, independent clones, and observed
pending work with delayed receipts. Run them from the repository root:

```
cargo test --manifest-path thaw-viewer/Cargo.toml sampled_position
cargo test --manifest-path thaw-viewer/Cargo.toml remembered_
cargo test --manifest-path thaw-viewer/Cargo.toml causal_lookup_invalidates_ahead_samples_at_the_episode_tick_rate
```

This continuation adds no benchmark mode or stress episode. It has no new GPU,
renderer, pixel, motion, art, audio or performance acceptance. Historical crowd
timings do not establish a benefit on this source. Actual integrated measurement
and unchanged rendering/motion checks remain later gates.
