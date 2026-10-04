# Browser playback scheduling patch

`cpal/` contains the source of CPAL 0.18.2 from the crates.io release under its
upstream Apache 2.0 license in `cpal/LICENSE`. The normalized Cargo manifest,
original manifest, build script, source and examples are retained. Native
backends are unchanged. The viewer's Cargo patch selects this local source.

The only source change is in `src/host/webaudio/mod.rs`. When a playback callback
is overdue, its cursor now recovers ahead of the current audio clock rather
than starting multiple overdue buffers immediately. A second deadline check
after mixing/copying covers work that exceeds the original deadline. The shared
cursor advances from the actual scheduled start.

This protects browser sound during slow rendering or main-thread stalls.
The October 4 emergency actual-input run exposed 327 late buffers, a maximum
lateness of 4.715 seconds and estimated overlap of four buffers, with sampled
mixed peak 1.012 despite the mixer limiter. A separate run sampled 1.033.
The selfplay output probe records buffer timing and the final channel signal;
it does not repair the scheduling or lower samples itself.

Replace this patch with an upstream release once it includes equivalent
deadline recovery and passes the same live browser checks. Do not update the
entire dependency to conceal a failing playback check. Reproduce the actual
emergency loop with the commands in `docs/play/selfplay.md` from the repository
root; retain failed runs alongside successful replacements.
