# Repaired generated choices: local playthrough check

Check training seeds 201 through 210, using the repaired two-choice profile.
For each seed, generate the same episode for a passive control and for each
of two separate scripted runs, each targeting one public final research goal.
Each scripted run must complete its selected branch and win by the 3,000-tick
horizon, with the goal observed by tick 2,000. The passive control must remain
partial with no research progress. The reports must identify the same episode
and graph for the three runs and exactly one matching exclusive choice per
scripted run. Record failures rather than dropping seeds.

These are local engineering checks of the two-way generated training profile,
not a calibrated task, held-out evaluation or model run. A separate bounded
set of local simulator tests covers all three options of a three-way profile.
The ten seeds repeat the earlier failed generator sample and are not a fresh
generalization test.
