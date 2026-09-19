## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k16/s8_a1 controller=dp_replay condition=dp_replay_E160S130B50_k16 config=econ_m160_s130_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=8
t=0-18000 outcome=win survival=18000/18000 realized_gap=37.01 cv=1.57 dispatches=462 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1503 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2019) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3505) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5510) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7001) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9009) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11010) I=100.0
t=12600 70% T=29 P=26 B=21 (OBS t=12507) I=100.0
t=14400 80% T=26 P=20 B=22 (OBS t=14506) I=100.0
t=16200 90% T=26 P=28 B=20 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18010) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-736 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 99t in 3 spans
t=736-1673 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 115t in 3 spans
t=1673-2382 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 87t in 3 spans
t=2382-3649 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 443t in 4 spans (long: t=3319-3630)
t=3649-5049 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 563t in 2 spans (long: t=4510-5030)
t=5049-5888 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 156t in 4 spans
t=5888-6843 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 143t in 3 spans
t=6843-7839 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 186t in 4 spans
t=7839-8513 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=8513-9645 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 122t in 3 spans
t=9645-10572 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 175t in 4 spans
t=10572-11774 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 144t in 2 spans
t=11774-12664 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 290t in 2 spans (long: t=12381-12645)
t=12664-13638 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 161t in 4 spans
t=13638-14814 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 169t in 3 spans
t=14814-15937 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 304t in 3 spans
t=15937-18003 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 117t in 3 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3274t (18.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=40-841 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 132t in 3 spans
t=841-1589 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 131t in 3 spans
t=1589-2306 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 72t in 2 spans
t=2306-3640 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 527t in 4 spans (long: t=3225-3621)
t=3640-5035 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 739t in 3 spans (long: t=4340-5016)
t=5035-5854 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 164t in 4 spans
t=5854-6819 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 136t in 3 spans
t=6819-8154 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 493t in 3 spans (long: t=7750-8135)
t=8154-9365 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 191t in 2 spans
t=9365-10548 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 189t in 3 spans
t=10548-11742 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 125t in 2 spans
t=11742-12688 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 148t in 3 spans
t=12688-13550 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 139t in 1 spans
t=13550-14753 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 189t in 4 spans
t=14753-15938 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=15938-18003 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 113t in 3 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1123t idle=3643t (20.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18003 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=44 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=35 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=37 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=33 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
