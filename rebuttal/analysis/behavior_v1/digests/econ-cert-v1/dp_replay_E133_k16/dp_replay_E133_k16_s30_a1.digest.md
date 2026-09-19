## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k16/s30_a1 controller=dp_replay condition=dp_replay_E133_k16 config=econ_m133_1x arm=k16 K=16 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.50 cv=2.20 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1399 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2000) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3506) I=100.0
t=5400 30% T=30 P=28 B=27 (OBS t=5513) I=100.0
t=7200 40% T=44 P=28 B=34 (OBS t=7000) I=100.0
t=9000 50% T=34 P=31 B=29 (OBS t=9017) I=100.0
t=10800 60% T=30 P=35 B=33 (OBS t=11002) I=100.0
t=12600 70% T=36 P=34 B=29 (OBS t=12515) I=100.0
t=14400 80% T=32 P=30 B=35 (OBS t=14516) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16011) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18001) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-791 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 164t in 4 spans
t=791-1795 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 181t in 3 spans
t=1795-3253 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 793t in 3 spans (long: t=2537-3234)
t=3253-4164 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 4 spans
t=4164-5121 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 126t in 3 spans
t=5121-6084 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 146t in 3 spans
t=6084-6877 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 102t in 3 spans
t=6877-8043 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 166t in 2 spans
t=8043-9237 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 189t in 3 spans
t=9237-10433 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 369t in 2 spans (long: t=10074-10414)
t=10433-11548 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 538t in 2 spans (long: t=11018-11529)
t=11548-12485 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 134t in 3 spans
t=12485-13369 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 135t in 3 spans
t=13369-16031 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1608t in 4 spans (long: t=14517-16012)
t=16031-18001 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 2 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=4879t (27.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=31-872 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 83t in 2 spans
t=872-1833 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 190t in 4 spans
t=1833-3273 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 754t in 3 spans (long: t=2618-3254)
t=3273-4252 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 146t in 3 spans
t=4252-5053 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 149t in 3 spans
t=5053-5997 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 4 spans
t=5997-6977 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 128t in 4 spans
t=6977-8133 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 163t in 4 spans
t=8133-9295 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 168t in 4 spans
t=9295-11523 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1221t in 3 spans (long: t=10351-11504)
t=11523-12438 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 308t in 3 spans
t=12438-13391 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 148t in 3 spans
t=13391-16666 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2209t in 3 spans (long: t=14547-16647)
t=16666-18001 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=5837t (32.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=41 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=38 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=35 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=34 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=31 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=6 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
