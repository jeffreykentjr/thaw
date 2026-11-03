# Coordinated repel reference screen

The completed reference screen is summarized in [RESULTS.md](RESULTS.md).

This free screen tests whether three separately scheduled scientists can use a
visible repel offer in time to meet an explicit mission objective. It does not
test navigation, communication, general wildlife difficulty or model ability.
The matched worlds differ only in the number of distinct contributors needed
within the action window: one or three. The coordinated reference has all
three scientists respond to their own offer; the solo reference has only
scientist 0 respond. The scheduled creature's location is observed through the
offer, rather than read by the policy from the episode configuration.

Before the screen, freeze seeds 6301 through 6330, each of the two historical
per-agent timing pools, both policies and both contributor thresholds. Run all
four combinations on every seed with 1,000 ticks and the same team command
budget. The primary outcome is mission success. The paired interaction is
(coordinated success minus solo success at threshold three) minus the same
difference at threshold one. Require at least 90% success in the coordinated
three, coordinated one and solo one arms; a paired interaction of at least 0.5;
and a positive lower bound for a 95% paired-seed bootstrap interval. The
minimum effect is a mean interaction of one half on the binary success scale.
A point interval from identical seed outcomes does
not measure uncertainty on unseen seeds.

Every scored episode must complete without censoring, pass replay and sampled
clock checks for all three seats, and retain a fauna event log. A claimed
threshold-three repel must name three distinct scientists whose completed repel
actions fall within the configured window and match actual offered commands.
The solo threshold-three reference must not be credited with other scientists'
contributions. The first observation and prompt for each seat must match
between policies within each threshold and seed. Missing or invalid episodes make the
screen incomplete; failure of the minimum-effect or holding gate closes this
candidate to model confirmation. The scripted references and their synthetic
token counts incur no model spend. The Sol timing pool comes from an
allowance-censored prefix, not a full-episode latency distribution.
