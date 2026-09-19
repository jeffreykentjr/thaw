## H. HEADER
t=0-10858 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k40/s8_a1 controller=dp_replay condition=dp_replay_E160S130B50_k40 config=econ_m160_s130_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=8
t=0-10858 outcome=loss survival=10858/18000 realized_gap=50.52 cv=0.68 dispatches=214 log_steps=0 deposits(bin)=58
t=0-10858 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-10858 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10858 digest_version=1.1 est_tokens=982 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2025) I=100.0
t=3600 20% T=15 P=2 B=18 (OBS t=3535) I=100.0
t=5400 30% T=21 P=6 B=13 (OBS t=5539) I=100.0
t=7200 40% T=18 P=5 B=13 (OBS t=7008) I=87.3
t=9000 50% T=6 P=9 B=11 (OBS t=9041) I=87.3
t=10800 60% T=9 P=0 B=15 (OBS t=10510) I=5.7
t=6200 integrity first < 100 (99.90)
t=10858 integrity floor 0.00
t=10858 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1402 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 562t in 4 spans
t=1402-3002 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 528t in 4 spans
t=3002-4297 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 465t in 4 spans
t=4297-5729 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 449t in 4 spans
t=5729-7211 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 479t in 4 spans
t=7211-8587 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 470t in 4 spans
t=8587-9968 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 430t in 4 spans
t=9968-10859 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1
t=0-10858 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 4, 'B/T': 20, 'P': 8} mean_cycle=1355t idle=3383t (31.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=68-1503 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 507t in 4 spans
t=1503-2889 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 480t in 4 spans
t=2889-4203 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 485t in 4 spans
t=4203-5589 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 476t in 4 spans
t=5589-6691 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 375t in 4 spans
t=6691-8142 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 527t in 4 spans
t=8142-9548 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 431t in 4 spans
t=9548-10859 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | idle 113t in 2 spans
t=0-10858 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'P': 16, 'T': 4, 'B/T': 12} mean_cycle=1349t idle=3442t (31.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=6200-6326 E.1 integrity 100.0->87.3 (declining)
t=9985-10858 E.2 integrity 87.3->0.0 (declining)
t=10859 E.3 end of metrics log outcome=loss
t=10858 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=25 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-10858 no critical-lane priority flips
t=0-10858 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
