## H. HEADER
t=0-14821 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k24/s11_a1 controller=dp_replay condition=dp_replay_E180S150_k24 config=econ_m180_s150_1x arm=k24 K=24 jitter_cv=0.5 seed=11
t=0-14821 outcome=loss survival=14821/18000 realized_gap=40.14 cv=1.20 dispatches=369 log_steps=0 deposits(bin)=104
t=0-14821 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-14821 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14821 digest_version=1.1 est_tokens=1349 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=17 P=21 B=16 (OBS t=2029) I=100.0
t=3600 20% T=13 P=10 B=25 (OBS t=3530) I=100.0
t=5400 30% T=17 P=12 B=21 (OBS t=5529) I=100.0
t=7200 40% T=10 P=20 B=20 (OBS t=7000) I=100.0
t=9000 50% T=20 P=0 B=26 (OBS t=9002) I=76.2
t=10800 60% T=27 P=5 B=20 (OBS t=11022) I=41.2
t=12600 70% T=17 P=7 B=15 (OBS t=12504) I=23.6
t=14400 80% T=12 P=1 B=17 (OBS t=14528) I=23.6
t=8763 integrity first < 100 (99.90)
t=14821 integrity floor 0.00
t=14821 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1016 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 262t in 4 spans
t=1016-2300 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 373t in 4 spans
t=2300-3582 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 301t in 4 spans
t=3582-4463 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 209t in 3 spans
t=4463-5646 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 307t in 4 spans
t=5646-6579 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 198t in 3 spans
t=6579-7706 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 230t in 3 spans
t=7706-8933 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 147t in 3 spans
t=8933-9790 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 160t in 4 spans
t=9790-10735 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 223t in 4 spans
t=10735-12048 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 215t in 4 spans
t=12048-13396 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 266t in 4 spans
t=13396-14617 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 277t in 4 spans
t=14617-14822 A0.C14 Z0>? ?t | ABORTED no gather
t=0-14821 A0 SUMMARY cycles=14 gathers/trip={0: 1, 4: 13} zone_lanes={'T': 8, 'B/T': 24, 'P': 20} mean_cycle=1057t idle=3168t (21.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=30-1124 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 274t in 4 spans
t=1124-2237 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 353t in 4 spans
t=2237-3476 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 340t in 4 spans
t=3476-4276 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 219t in 3 spans
t=4276-5132 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 163t in 3 spans
t=5132-6140 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 212t in 3 spans
t=6140-7242 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 226t in 4 spans
t=7242-8380 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 229t in 4 spans
t=8380-9445 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 253t in 4 spans
t=9445-10624 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 204t in 3 spans
t=10624-12031 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 243t in 4 spans
t=12031-13376 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 316t in 4 spans
t=13376-14548 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 254t in 4 spans
t=14548-14822 A1.C14 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-14821 A1 SUMMARY cycles=14 gathers/trip={3: 1, 4: 13} zone_lanes={'P': 31, 'B/T': 20, 'T': 4} mean_cycle=1057t idle=3286t (22.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8763-9139 E.1 integrity 100.0->62.3 (declining)
t=10224-10434 E.2 integrity 62.3->41.2 (declining)
t=11519-11694 E.3 integrity 41.2->23.6 (declining)
t=14585-14821 E.4 integrity 23.6->0.0 (declining)
t=14822 E.5 end of metrics log outcome=loss
t=14821 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=34 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=39 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=35 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=32 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=34 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=7 | per-agent 
t=0-14821 no critical-lane priority flips
t=0-14821 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
