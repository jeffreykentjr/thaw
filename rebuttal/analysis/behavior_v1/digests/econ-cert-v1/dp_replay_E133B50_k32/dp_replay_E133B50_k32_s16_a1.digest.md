## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k32/s16_a1 controller=dp_replay condition=dp_replay_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=47.09 cv=0.98 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1320 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2008) I=100.0
t=3600 20% T=19 P=20 B=22 (OBS t=3520) I=100.0
t=5400 30% T=18 P=16 B=27 (OBS t=5504) I=100.0
t=7200 40% T=23 P=16 B=24 (OBS t=7002) I=100.0
t=9000 50% T=37 P=15 B=19 (OBS t=9001) I=100.0
t=10800 60% T=30 P=11 B=21 (OBS t=11007) I=100.0
t=12600 70% T=22 P=17 B=21 (OBS t=12507) I=100.0
t=14400 80% T=20 P=18 B=21 (OBS t=14502) I=100.0
t=16200 90% T=22 P=13 B=19 (OBS t=16040) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18001) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1208 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 425t in 4 spans
t=1208-2526 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 378t in 4 spans
t=2526-3697 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 358t in 4 spans
t=3697-5070 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 434t in 4 spans
t=5070-6248 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 396t in 4 spans
t=6248-7661 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 4 spans
t=7661-8944 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 369t in 4 spans
t=8944-10013 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 215t in 4 spans
t=10013-11376 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 276t in 4 spans
t=11376-12723 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 445t in 4 spans
t=12723-13743 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 320t in 4 spans
t=13743-15073 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 357t in 4 spans
t=15073-18001 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 152t in 2 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=4591t (25.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=41-1245 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 403t in 4 spans
t=1245-2544 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 362t in 3 spans
t=2544-3758 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 381t in 4 spans
t=3758-5121 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 425t in 4 spans
t=5121-6417 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 422t in 4 spans
t=6417-7592 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 427t in 4 spans
t=7592-9119 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 322t in 4 spans
t=9119-10340 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 169t in 4 spans
t=10340-11711 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 254t in 4 spans
t=11711-12857 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 400t in 4 spans
t=12857-14331 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 304t in 4 spans
t=14331-15874 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 355t in 4 spans
t=15874-16969 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 210t in 4 spans
t=16969-18001 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 158t in 3 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1283t idle=4592t (25.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=29 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=29 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=29 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=23 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=20 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
