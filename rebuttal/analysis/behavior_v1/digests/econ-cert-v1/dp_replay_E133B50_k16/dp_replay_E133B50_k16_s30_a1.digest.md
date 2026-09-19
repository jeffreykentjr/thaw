## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k16/s30_a1 controller=dp_replay condition=dp_replay_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=46.85 cv=2.08 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1359 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2000) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3506) I=100.0
t=5400 30% T=24 P=28 B=27 (OBS t=5513) I=100.0
t=7200 40% T=47 P=28 B=24 (OBS t=7000) I=100.0
t=9000 50% T=40 P=33 B=25 (OBS t=9017) I=100.0
t=10800 60% T=30 P=25 B=29 (OBS t=11002) I=100.0
t=12600 70% T=30 P=26 B=25 (OBS t=12515) I=100.0
t=14400 80% T=29 P=34 B=23 (OBS t=14516) I=100.0
t=16200 90% T=22 P=22 B=23 (OBS t=16011) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18001) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-791 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 164t in 4 spans
t=791-1795 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 181t in 3 spans
t=1795-3253 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 793t in 3 spans (long: t=2537-3234)
t=3253-4164 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 4 spans
t=4164-4892 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 73t in 2 spans
t=4892-5875 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 153t in 4 spans
t=5875-6805 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 80t in 2 spans
t=6805-7818 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 210t in 3 spans
t=7818-9998 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1164t in 4 spans (long: t=8995-9979)
t=9998-11206 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 395t in 1 spans (long: t=10792-11187)
t=11206-11949 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 107t in 3 spans
t=11949-13058 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 284t in 3 spans
t=13058-18001 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 69t in 2 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3817t (21.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=31-872 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 83t in 2 spans
t=872-1833 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 190t in 4 spans
t=1833-3273 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 754t in 3 spans (long: t=2618-3254)
t=3273-4794 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 694t in 4 spans (long: t=4227-4775)
t=4794-5707 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 90t in 1 spans
t=5707-6601 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 263t in 3 spans
t=6601-7832 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 167t in 3 spans
t=7832-10016 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1160t in 4 spans (long: t=9018-9997)
t=10016-11240 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 230t in 2 spans
t=11240-12046 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 145t in 4 spans
t=12046-13210 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 128t in 2 spans
t=13210-15245 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 986t in 3 spans (long: t=14294-15226)
t=15245-16932 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 898t in 3 spans (long: t=16082-16913)
t=16932-18001 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 101t in 3 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1284t idle=5889t (32.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=41 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=33 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=16 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=10 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
