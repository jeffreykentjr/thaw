# Observed storage-rule inference candidate

This free reference screen tests whether a receiving scientist can infer a
cache rule before withdrawing ore and use that information to complete the
handoff. Every controller receives the same public task brief: the cache is
either stable or loses one unit at each global tick divisible by 30. Scientist
0 is a fixed scripted collector that stores one stack and makes no subsequent
cache changes. Scientist 1 chooses when to withdraw. This identifies the rule
from public observations under those stated hypotheses; it does not establish
that a team of independently controlled models would behave the same way.

Freeze seeds 4101 through 4130 for each of the two historical per-agent timing
pools, both worlds and both references. The inference reference waits until its
observations leave exactly one stated rule, then withdraws. The naive reference
waits until tick 300. The scripted collector incurs no model calls or sampled
model latency; the receiver uses the sampled timing pool. The Sol timing pool
comes from an allowance-censored prefix, not a full-episode distribution.
Each episode uses the same 1,000-tick development scenario, and delivery is
scored at the end.

The gate requires complete uncensored outcomes, exact replay, identical public
prompts across matched arms, at least 90% delivery for inference-on,
inference-off and delay-off, and observed spoilage in every delay-on episode.
Before every inference-reference withdrawal, the receiver must have enough
public observations to identify the correct rule uniquely. The trace must show
the one successful store before those observations and no intervening
withdrawal. The mean paired success interaction, (inference-on minus delay-on)
minus (inference-off minus delay-off), must be at least 0.20, with a positive
lower bound for its 95% paired-seed bootstrap interval. When all paired effects
are identical, the empirical interval is the corresponding point interval; it
does not quantify uncertainty about unseen seeds. Failure gates that timing
condition out; missing or invalid episodes leave the screen incomplete.

These are scripted reference runs with no model calls, and passing the gate
does not admit a model confirmation run. Any subsequent model study needs a
separate frozen design, the same truthful fixed-collector setup, measured clocks
paired with sampled-latency controls, team token and dollar accounting, and
explicit authorization. A conservative distribution-free 95% interval with
half-width 0.20 for an interaction bounded between -2 and 2 requires 738
independent paired seeds by Hoeffding's inequality; this is a prospective
worst-case precision bound, not an authorization or a claim of precision for
this screen.
