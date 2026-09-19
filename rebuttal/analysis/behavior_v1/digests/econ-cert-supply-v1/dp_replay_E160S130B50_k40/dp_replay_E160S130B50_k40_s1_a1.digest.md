## H. HEADER
t=0-10858 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k40/s1_a1 controller=dp_replay condition=dp_replay_E160S130B50_k40 config=econ_m160_s130_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=1
t=0-10858 outcome=loss survival=10858/18000 realized_gap=51.49 cv=0.72 dispatches=211 log_steps=0 deposits(bin)=57
t=0-10858 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-10858 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10858 digest_version=1.1 est_tokens=989 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2018) I=100.0
t=3600 20% T=15 P=2 B=18 (OBS t=3524) I=100.0
t=5400 30% T=15 P=7 B=13 (OBS t=5503) I=100.0
t=7200 40% T=18 P=7 B=11 (OBS t=7053) I=67.4
t=9000 50% T=6 P=11 B=11 (OBS t=9024) I=66.6
t=10800 60% T=9 P=0 B=15 (OBS t=10528) I=5.7
t=6200 integrity first < 100 (99.90)
t=10858 integrity floor 0.00
t=10858 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1246 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 575t in 4 spans
t=1246-2774 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 485t in 4 spans
t=2774-4154 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 425t in 4 spans
t=4154-5864 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 631t in 4 spans
t=5864-7412 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 550t in 4 spans
t=7412-8754 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 454t in 4 spans
t=8754-10241 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 451t in 4 spans
t=10241-10865 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4
t=0-10858 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 4, 'B/T': 20, 'P': 8} mean_cycle=1356t idle=3571t (32.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=87-1391 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 525t in 4 spans
t=1391-2714 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 470t in 4 spans
t=2714-4103 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 506t in 4 spans
t=4103-5745 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 599t in 4 spans
t=5745-7105 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 541t in 4 spans
t=7105-8298 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 438t in 4 spans
t=8298-9590 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 303t in 4 spans
t=9590-10865 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | idle 105t in 1 spans
t=0-10858 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'P': 16, 'T': 4, 'B/T': 12} mean_cycle=1347t idle=3554t (32.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=6200-6525 E.1 integrity 100.0->67.4 (declining)
t=7745-7752 E.2 integrity 67.4->66.6 (declining)
t=10192-10858 E.3 integrity 66.6->0.0 (declining)
t=10865 E.4 end of metrics log outcome=loss
t=10858 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=29 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=22 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=24 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=1 | per-agent 
t=0-10858 no critical-lane priority flips
t=0-10858 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
