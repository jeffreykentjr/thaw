## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k16/s1_a1 controller=dp_replay condition=dp_replay_E160S130B50_k16 config=econ_m160_s130_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.89 cv=1.43 dispatches=462 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1509 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2010) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3504) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5510) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7002) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9018) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11013) I=100.0
t=12600 70% T=27 P=26 B=17 (OBS t=12521) I=100.0
t=14400 80% T=26 P=20 B=22 (OBS t=14511) I=100.0
t=16200 90% T=26 P=28 B=20 (OBS t=16003) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18008) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-769 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 4 spans
t=769-1700 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 76t in 2 spans
t=1700-2462 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 135t in 4 spans
t=2462-3669 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 408t in 3 spans (long: t=3306-3650)
t=3669-5070 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 516t in 3 spans (long: t=4614-5051)
t=5070-5906 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 145t in 3 spans
t=5906-6891 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 193t in 4 spans
t=6891-7881 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 82t in 2 spans
t=7881-8594 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 123t in 4 spans
t=8594-9797 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 179t in 4 spans
t=9797-10703 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 76t in 2 spans
t=10703-11857 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 177t in 3 spans
t=11857-12658 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 138t in 2 spans
t=12658-13633 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 4 spans
t=13633-14794 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 174t in 4 spans
t=14794-15951 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 355t in 3 spans (long: t=15650-15932)
t=15951-18004 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 35t in 1 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3128t (17.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=47-867 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 158t in 4 spans
t=867-1578 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 110t in 1 spans
t=1578-2305 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 107t in 3 spans
t=2305-3640 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 548t in 3 spans (long: t=3143-3621)
t=3640-5055 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 713t in 3 spans (long: t=4394-5036)
t=5055-5893 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=5893-6843 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 154t in 4 spans
t=6843-8178 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 528t in 4 spans (long: t=7744-8159)
t=8178-9351 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 142t in 2 spans
t=9351-10564 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 143t in 1 spans
t=10564-11744 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 207t in 3 spans
t=11744-12750 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 134t in 3 spans
t=12750-13543 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 102t in 2 spans
t=13543-14747 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 203t in 3 spans
t=14747-15970 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 213t in 4 spans
t=15970-18004 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 3 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1122t idle=3754t (20.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18004 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=45 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=35 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=35 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=32 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=33 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
