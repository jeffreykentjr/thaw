## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k16/s1_a1 controller=dp_replay condition=dp_replay_E180S150_k16 config=econ_m180_s150_1x arm=k16 K=16 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=34.25 cv=1.31 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1570 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2010) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3504) I=100.0
t=5400 30% T=20 P=36 B=21 (OBS t=5510) I=100.0
t=7200 40% T=34 P=19 B=26 (OBS t=7002) I=100.0
t=9000 50% T=40 P=21 B=26 (OBS t=9018) I=100.0
t=10800 60% T=27 P=31 B=20 (OBS t=11013) I=100.0
t=12600 70% T=28 P=17 B=23 (OBS t=12521) I=100.0
t=14400 80% T=24 P=20 B=19 (OBS t=14511) I=100.0
t=16200 90% T=20 P=20 B=22 (OBS t=16003) I=100.0
t=18000 100% T=20 P=18 B=16 (OBS t=18008) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-769 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 4 spans
t=769-1700 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 124t in 3 spans
t=1700-2657 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 2 spans
t=2657-3422 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 92t in 3 spans
t=3422-4432 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 159t in 3 spans
t=4432-5311 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 139t in 3 spans
t=5311-6272 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 119t in 3 spans
t=6272-7220 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 134t in 3 spans
t=7220-7906 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 64t in 2 spans
t=7906-8648 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 116t in 3 spans
t=8648-9797 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 161t in 3 spans
t=9797-10969 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 146t in 3 spans
t=10969-11941 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 4 spans
t=11941-12894 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 177t in 4 spans
t=12894-14033 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 144t in 3 spans
t=14033-15197 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 156t in 3 spans
t=15197-16208 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 143t in 1 spans
t=16208-18007 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 99t in 3 spans
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2410t (13.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=47-867 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 158t in 4 spans
t=867-1586 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 61t in 2 spans
t=1586-2512 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 140t in 3 spans
t=2512-3171 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 57t in 2 spans
t=3171-4036 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 175t in 3 spans
t=4036-4910 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 60t in 1 spans
t=4910-5871 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 146t in 4 spans
t=5871-6843 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 154t in 4 spans
t=6843-7656 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 133t in 3 spans
t=7656-8547 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 72t in 2 spans
t=8547-9718 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 205t in 4 spans
t=9718-10898 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 135t in 2 spans
t=10898-11913 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 199t in 4 spans
t=11913-12707 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 139t in 4 spans
t=12707-13854 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=13854-15019 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=15019-15901 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 56t in 2 spans
t=15901-16645 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 64t in 2 spans
t=16645-18007 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 63t in 2 spans
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=945t idle=2364t (13.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18007 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=45 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=40 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=39 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=41 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=37 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=38 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=24 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
