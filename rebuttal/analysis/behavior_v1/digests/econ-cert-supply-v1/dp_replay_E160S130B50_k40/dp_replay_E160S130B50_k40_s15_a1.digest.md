## H. HEADER
t=0-10858 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k40/s15_a1 controller=dp_replay condition=dp_replay_E160S130B50_k40 config=econ_m160_s130_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=15
t=0-10858 outcome=loss survival=10858/18000 realized_gap=49.01 cv=0.71 dispatches=220 log_steps=0 deposits(bin)=61
t=0-10858 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-10858 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10858 digest_version=1.1 est_tokens=992 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2005) I=100.0
t=3600 20% T=15 P=11 B=18 (OBS t=3527) I=100.0
t=5400 30% T=27 P=7 B=13 (OBS t=5530) I=100.0
t=7200 40% T=18 P=4 B=17 (OBS t=7020) I=100.0
t=9000 50% T=6 P=8 B=19 (OBS t=9022) I=100.0
t=10800 60% T=21 P=0 B=15 (OBS t=10503) I=5.7
t=9858 integrity first < 100 (99.90)
t=10858 integrity floor 0.00
t=10858 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1308 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 442t in 4 spans
t=1308-2778 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 402t in 4 spans
t=2778-3907 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 402t in 4 spans
t=3907-5434 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 445t in 4 spans
t=5434-6866 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 480t in 4 spans
t=6866-8234 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 489t in 4 spans
t=8234-9680 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 495t in 4 spans
t=9680-10868 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | idle 62t in 1 spans
t=0-10858 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 4, 'B/T': 20, 'P': 8} mean_cycle=1356t idle=3217t (29.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=64-1310 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 392t in 4 spans
t=1310-2559 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 414t in 4 spans
t=2559-3759 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 360t in 4 spans
t=3759-5122 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 412t in 4 spans
t=5122-6244 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 298t in 4 spans
t=6244-7580 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 330t in 4 spans
t=7580-8964 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 296t in 4 spans
t=8964-10491 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 216t in 4 spans
t=10491-10868 A1.C9 Z0>Z3>Z4 150t | ABORTED no gather
t=0-10858 A1 SUMMARY cycles=9 gathers/trip={0: 1, 4: 8} zone_lanes={'P': 16, 'T': 4, 'B/T': 12} mean_cycle=1200t idle=2762t (25.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=9858-10858 E.1 integrity 100.0->0.0 (declining)
t=10868 E.2 end of metrics log outcome=loss
t=10858 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=25 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=27 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=22 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-10858 no critical-lane priority flips
t=0-10858 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
