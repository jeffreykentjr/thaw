## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k32/s15_a1 controller=dp_replay condition=dp_replay_E160S130B50_k32 config=econ_m160_s130_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=44.43 cv=0.85 dispatches=404 log_steps=0 deposits(bin)=112
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1444 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=22 P=17 B=16 (OBS t=2030) I=100.0
t=3600 20% T=15 P=27 B=18 (OBS t=3506) I=100.0
t=5400 30% T=27 P=16 B=15 (OBS t=5517) I=100.0
t=7200 40% T=18 P=28 B=17 (OBS t=7001) I=100.0
t=9000 50% T=27 P=8 B=23 (OBS t=9000) I=100.0
t=10800 60% T=18 P=10 B=22 (OBS t=11026) I=80.6
t=12600 70% T=9 P=12 B=17 (OBS t=12510) I=80.6
t=14400 80% T=9 P=6 B=16 (OBS t=14516) I=80.6
t=16200 90% T=8 P=6 B=16 (OBS t=16023) I=75.3
t=18000 100% T=5 P=0 B=12 (OBS t=18002) I=17.3
t=9858 integrity first < 100 (99.90)
t=18002 integrity floor 17.10
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1050 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 288t in 4 spans
t=1050-2275 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 288t in 3 spans
t=2275-3384 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 319t in 4 spans
t=3384-4659 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 414t in 4 spans
t=4659-5841 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 309t in 4 spans
t=5841-6732 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 113t in 2 spans
t=6732-8038 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 448t in 4 spans
t=8038-9197 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 249t in 4 spans
t=9197-10526 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 402t in 4 spans
t=10526-12045 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 387t in 4 spans
t=12045-13126 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 236t in 3 spans
t=13126-14630 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 364t in 4 spans
t=14630-15703 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 344t in 4 spans
t=15703-17052 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 342t in 4 spans
t=17052-18002 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 8, 'B/T': 28, 'P': 24} mean_cycle=1199t idle=4503t (25.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=55-1125 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 278t in 3 spans
t=1125-2172 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 323t in 4 spans
t=2172-3203 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 220t in 3 spans
t=3203-4535 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 400t in 4 spans
t=4535-5631 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 412t in 4 spans
t=5631-6581 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 238t in 4 spans
t=6581-7889 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 415t in 4 spans
t=7889-9094 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 266t in 4 spans
t=9094-10618 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 372t in 4 spans
t=10618-12169 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 377t in 4 spans
t=12169-13534 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 228t in 4 spans
t=13534-14689 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 358t in 4 spans
t=14689-15876 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 402t in 4 spans
t=15876-17390 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 224t in 4 spans
t=17390-18002 A1.C15 Z0>Z3>Z4 150t | gather x4 Z4(P)x4
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'P': 40, 'T': 4, 'B/T': 16} mean_cycle=1196t idle=4548t (25.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=9858-10051 E.1 integrity 100.0->80.6 (declining)
t=15336-15388 E.2 integrity 80.6->75.3 (declining)
t=16608-17076 E.3 integrity 75.3->28.4 (declining)
t=17890-18002 E.4 integrity 28.4->17.1 (declining, until end)
t=18002 E.5 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=34 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=36 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
