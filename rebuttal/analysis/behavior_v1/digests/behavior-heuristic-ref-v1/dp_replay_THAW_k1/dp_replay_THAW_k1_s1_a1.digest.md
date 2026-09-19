## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/dp_replay_THAW_k1/s1_a1 controller=dp_replay condition=dp_replay_THAW_k1 config=thaw_econ133_1x arm=k1 K=None jitter_cv=0.0 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=136
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1599 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2000) I=100.0
t=3600 20% T=43 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=33 P=27 B=29 (OBS t=5500) I=100.0
t=7200 40% T=25 P=25 B=29 (OBS t=7000) I=100.0
t=9000 50% T=33 P=23 B=24 (OBS t=9000) I=100.0
t=10800 60% T=30 P=27 B=20 (OBS t=11000) I=100.0
t=12600 70% T=21 P=32 B=28 (OBS t=12500) I=100.0
t=14400 80% T=35 P=33 B=34 (OBS t=14500) I=100.0
t=16200 90% T=41 P=24 B=29 (OBS t=16000) I=100.0
t=18000 100% T=26 P=24 B=42 (OBS t=18009) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1578 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=1578-2735 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 585t in 1 spans (long: t=2131-2716)
t=2735-4138 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 673t in 1 spans (long: t=3446-4119)
t=4138-4796 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=4796-5693 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 166t in 1 spans
t=5693-6351 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=6351-7547 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=7265-7528)
t=7547-8449 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 390t in 1 spans (long: t=8040-8430)
t=8449-9645 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=9362-9626)
t=9645-11343 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 765t in 1 spans (long: t=10558-11323)
t=11343-11975 A0.C12 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | idle 79t in 1 spans
t=11975-12876 A0.C13 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | idle 350t in 1 spans (long: t=12507-12857)
t=12876-13534 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=13534-14731 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=14447-14711)
t=14731-16553 A0.C16 Z0>Z5>Z6>Z5 139t | gather x4 Z6(T)x4 | >Z0 139t | process x4 | idle 924t in 1 spans (long: t=15610-16534)
t=16553-18003 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 12, 'B/T': 12, 'P': 36, 'B/P': 8} mean_cycle=1058t idle=5296t (29.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1579 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 1 spans
t=1579-2736 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 584t in 1 spans (long: t=2133-2717)
t=2736-4795 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 1328t in 1 spans (long: t=3448-4776)
t=4795-6350 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 825t in 1 spans (long: t=5506-6331)
t=6350-7546 A1.C6 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=7263-7527)
t=7546-8450 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 174t in 1 spans
t=8450-9646 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=9364-9627)
t=9646-11342 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 965t in 1 spans (long: t=10357-11322)
t=11342-11973 A1.C10 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | idle 80t in 1 spans
t=11973-12878 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 174t in 1 spans
t=12878-13534 A1.C12 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | idle 104t in 1 spans
t=13534-14729 A1.C13 Z0>Z5>Z6>Z5 139t | gather x4 Z6(T)x4 | >Z0 139t | process x4 | idle 298t in 1 spans (long: t=14412-14710)
t=14729-15926 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 262t in 1 spans (long: t=15644-15906)
t=15926-16554 A1.C15 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | idle 77t in 1 spans
t=16554-17452 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 167t in 1 spans
t=17452-18003 A1.C17 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4
t=0-18000 A1 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'P': 20, 'B/T': 28, 'B/P': 16, 'T': 4} mean_cycle=1058t idle=5819t (32.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=11113 E.1 accessible_resource_nodes 5->7
t=13005 E.2 accessible_resource_nodes 7->8
t=18003 E.3 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=50 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=24 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=32 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=28 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=41 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=27 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=34 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
