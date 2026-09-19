## H. HEADER
t=0-7200 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k48/s14_a1 controller=dp_replay condition=dp_replay_E160S130B50_k48 config=econ_m160_s130_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=14
t=0-7200 outcome=loss survival=7200/18000 realized_gap=58.11 cv=0.76 dispatches=124 log_steps=0 deposits(bin)=32
t=0-7200 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-7200 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-7200 digest_version=1.1 est_tokens=762 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2015) I=100.0
t=3600 20% T=15 P=2 B=18 (OBS t=3570) I=100.0
t=5400 30% T=3 P=8 B=13 (OBS t=5537) I=83.6
t=7200 40% T=18 P=0 B=9 (OBS t=7014) I=0.0
t=3761 integrity first < 100 (99.90)
t=7200 integrity floor 0.00
t=7200 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1435 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 634t in 4 spans
t=1435-2956 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 524t in 4 spans
t=2956-4717 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 711t in 4 spans
t=4717-6539 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 694t in 4 spans
t=6539-7203 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4
t=0-7200 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 4, 'B/T': 12, 'P': 4} mean_cycle=1436t idle=2563t (35.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=98-1626 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 679t in 4 spans
t=1626-2995 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 526t in 4 spans
t=2995-4770 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 729t in 4 spans
t=4770-6680 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 719t in 4 spans
t=6680-7203 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-7200 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'P': 12, 'T': 4, 'B/T': 4} mean_cycle=1421t idle=2731t (37.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=3761-3924 E.1 integrity 100.0->83.6 (declining)
t=6364-7200 E.2 integrity 83.6->0.0 (declining)
t=7203 E.3 end of metrics log outcome=loss
t=7200 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=21 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=20 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-7200 no critical-lane priority flips
t=0-7200 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
