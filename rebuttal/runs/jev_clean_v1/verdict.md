# Jev clean-read verdict

The corrected Jev controller has an above-passive, statistically flat band from R=32 through R=128 (n=10 paired seeds). All three pairwise TOST comparisons are equivalent within ±0.05: **True**. The preregistered comparison that used R=16 as the reference does not pass; R=16 is lower than the band.

The band is above passive by paired bootstrap intervals: **True**. Jev shows a detectable lift over the matched first-offered-action adapter control at any band point: **True**. The first-action policy scores 0.372 at R=32 and R=64, then falls to 0.281 at R=128. Jev averages 0.360, 0.379, and 0.365. Jev does not beat menu order at R=32 or R=64; at R=128 its paired lift is +0.083 [0.071, 0.096].

Jev also beats seeded uniform legal choice: +0.048 [0.041, 0.051] stopped and +0.074 [0.059, 0.087] under assigned R=8 latency. Its lack of separation from the stronger first-action control at R=32 and R=64 is not a claim that Jev behaves randomly.

The exact served model was `jev-1.13.0`. Across 130 accepted API episodes, the adapter audits passed and recorded 17 responses where Jev's explicit choice was not the argmax of its probability map. Included API runs cost $0.859.
