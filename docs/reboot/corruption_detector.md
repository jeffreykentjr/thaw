# Public-evidence quarantine detector

The scripted detector uses station observations to decide whether a teammate
should be quarantined. A missing buffer increase or unusual drain can be useful
evidence, but does not always identify a particular scientist.

The quiet-deposit detector now leaves a deficit unattributed when more than one
scientist deposited into the same subsystem between the observations bracketing
the deposits. A pending quarantine does not remove a scientist from consideration
when more than one unquarantined scientist has been at the station during excess
drain, including a scientist who arrived or departed during the window. The
drain cue also leaves that case unattributed. For a nearly full
buffer, the quiet-deposit cue uses the space available at the earlier observation
as its conservative bound; later drain does not prove a deposit fit before it
was capped. These changes avoid accusing a specific teammate on those ambiguous
observations. They can delay or prevent a detection.

The remaining cues are scripted heuristics, not a proof that a hidden state is
identifiable. In particular, the drain cue depends on its configured drain and
thaw assumptions and on the positions visible to the policy. New calibrated
tasks need observation-only witnesses and ambiguous controls at the actual
controller observation cadence. The earlier fixed-cadence detector screen and
its historical source are unchanged; its result does not validate this revised
policy or admit model confirmation.

The focused tests in `tools/baselines/test_corruption_policy.py` cover ambiguous
depositors, a capped clean deposit, multiple station occupants and a pending
quarantine, alongside the unambiguous detection cases. Full simulator tests for
the quiet member and assimilation are local-only.
