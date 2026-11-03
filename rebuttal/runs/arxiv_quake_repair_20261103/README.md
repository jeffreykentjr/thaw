# Quake repair reference screen

The completed reference screen is summarized in [RESULTS.md](RESULTS.md).

Two scientists share a mission to build a relay and keep it above 80% health
through tick 800. Scientist 0 builds from the initial resources; scientist 1
observes. In one world a quake at tick 570 damages the relay by 35%; its
matched control has no quake. The repair-aware reference reacts to visible
damage and an offered repair, while the naive reference leaves damage alone.
The corrected simulator requires a new command for each completed repair.

Before the screen, freeze seeds 6401 through 6430 for both historical per-agent
timing pools, both worlds and both references. The primary outcome is mission
success. The paired interaction is (repair success minus naive success with
quake) minus the same difference without quake. Require at least 90% wins for
repair with quake, repair without quake and naive without quake; a mean paired
interaction of at least 0.5; and a positive lower bound on its 95% paired-seed
bootstrap interval. Identical paired effects yield a point interval and do not
measure unseen-seed uncertainty.

All episodes must be terminal, uncensored and independently replayable, with
matched prompts and first seat observations within every four-arm seed. The
quake-repair traces must show an observed damaged relay, a valid offered repair
and a later observation that its health meets the objective. Both references
must build from the initial resources; the naive reference must not repair.
Invalid or missing cells make the screen incomplete. A failed holding or effect
gate ends model work for this candidate. This is a free scripted reference
screen; no model calls or model confirmation are authorized. The Sol timing
pool is an allowance-censored prefix, not a full-episode latency distribution.
