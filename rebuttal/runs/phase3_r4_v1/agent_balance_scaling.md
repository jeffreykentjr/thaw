Agent utilization at 4 agents (over-provisioned L0). Robust metric = effective
number of agents (inverse-Simpson of productive-dispatch shares); min-share
agent_balance also shown (harsh, dramatizes concentration). Refs: round-robin &
uniform-random 4-agent dispatch both ~4.0 eff agents / 0.25 min-share.

| cell | n | eff_agents (of 4) | top-2 share | min-share |
|---|---:|---:|---:|---:|
| terra/SCALE4/paused | 10 | 2.66 | 0.84 | 0.023 |
| luna/SCALE4/paused  | 10 | 2.62 | 0.83 | 0.010 |
| terra/SCALE4/rt_f1  |  5 | 3.09 | 0.75 | 0.073 |
| luna/SCALE4/rt_f1   |  5 | 2.67 | 0.82 | 0.015 |
| terra/L1/paused (2ag ref, R1) | 10 | 1.99 (of 2) | -- | 0.474 |
| luna/L1/paused  (2ag ref, R1) | 10 | 1.97 (of 2) | -- | 0.442 |

Official behavioral_readouts.py agent_balance (terminal subset): terra/paused
0.069 (n=6), luna/paused 0.050 (n=10), luna/rt 0.043. (min-share above is my
all-episode ad hoc computation incl. move actions -- differs from the tool's
action set; eff_agents is the metric to trust.)

FINDING (suggestive, confounded): both models use ~2.6 of 4 agents paused (below
random ~4.0); 2-agent config uses both fully. Real under-utilization, BUT
confounded by (1) over-provisioning (parsimony vs inability), (2) realtime uses
MORE (terra 3.09), (3) 2-ag ref is L1 economy not L0. No terra/luna separation.
Not a clean orchestration-ceiling result; follow-up = 2/3/4 sweep at matched L0.
Survival right-censored (step cap 800 too low for 4 agents); descriptive only.
