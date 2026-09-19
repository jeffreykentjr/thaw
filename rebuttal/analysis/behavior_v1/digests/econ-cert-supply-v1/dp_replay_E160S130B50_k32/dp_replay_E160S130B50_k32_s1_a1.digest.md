## H. HEADER
t=0-10858 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k32/s1_a1 controller=dp_replay condition=dp_replay_E160S130B50_k32 config=econ_m160_s130_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=1
t=0-10858 outcome=loss survival=10858/18000 realized_gap=45.56 cv=0.94 dispatches=237 log_steps=0 deposits(bin)=64
t=0-10858 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-10858 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10858 digest_version=1.1 est_tokens=1012 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=17 B=14 (OBS t=2012) I=100.0
t=3600 20% T=15 P=26 B=18 (OBS t=3530) I=100.0
t=5400 30% T=27 P=7 B=13 (OBS t=5501) I=100.0
t=7200 40% T=18 P=16 B=17 (OBS t=7008) I=100.0
t=9000 50% T=18 P=8 B=19 (OBS t=9000) I=100.0
t=10800 60% T=21 P=0 B=23 (OBS t=10509) I=5.7
t=9858 integrity first < 100 (99.90)
t=10858 integrity floor 0.00
t=10858 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1117 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 396t in 4 spans
t=1117-2418 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 282t in 4 spans
t=2418-3386 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 243t in 3 spans
t=3386-4814 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 441t in 4 spans
t=4814-6198 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 411t in 4 spans
t=6198-7242 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 351t in 4 spans
t=7242-8555 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 401t in 4 spans
t=8555-10103 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 362t in 4 spans
t=10103-10859 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-10858 A0 SUMMARY cycles=9 gathers/trip={4: 9} zone_lanes={'T': 4, 'B/T': 20, 'P': 12} mean_cycle=1204t idle=2887t (26.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=74-1232 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 394t in 4 spans
t=1232-2272 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 252t in 4 spans
t=2272-3318 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 303t in 4 spans
t=3318-4774 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 444t in 4 spans
t=4774-6036 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 395t in 4 spans
t=6036-7154 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 405t in 4 spans
t=7154-8495 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 387t in 4 spans
t=8495-9900 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 395t in 4 spans
t=9900-10859 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 ?t
t=0-10858 A1 SUMMARY cycles=9 gathers/trip={4: 9} zone_lanes={'P': 20, 'T': 4, 'B/T': 12} mean_cycle=1198t idle=3029t (27.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=9858-10858 E.1 integrity 100.0->0.0 (declining)
t=10859 E.2 end of metrics log outcome=loss
t=10858 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-10858 no critical-lane priority flips
t=0-10858 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
