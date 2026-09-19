## H. HEADER
t=0-3500 unit_id=behavior-heuristic-ref-v1/dp_replay_LATSTRESS_k1/s1_a1 controller=dp_replay condition=dp_replay_LATSTRESS_k1 config=latstress_1x arm=k1 K=None jitter_cv=0.0 seed=1
t=0-3500 outcome=win survival=3500/3500 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=121
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-3500 digest_version=1.1 est_tokens=1475 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=20 P=29 B=27 (OBS t=500) I=100.0
t=700 20% T=20 P=29 B=27 (OBS t=500) I=100.0
t=1050 30% T=26 P=28 B=22 (OBS t=1000) I=100.0
t=1400 40% T=30 P=26 B=20 (OBS t=1500) I=100.0
t=1750 50% T=30 P=26 B=20 (OBS t=1500) I=100.0
t=2100 60% T=25 P=22 B=23 (OBS t=2000) I=100.0
t=2450 70% T=28 P=22 B=21 (OBS t=2500) I=100.0
t=2800 80% T=19 P=25 B=28 (OBS t=3000) I=100.0
t=3150 90% T=19 P=25 B=28 (OBS t=3000) I=100.0
t=3500 100% T=18 P=17 B=28 (OBS t=3500) I=100.0
t=1 integrity floor 100.00
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=3-100 A0.C1 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 23t in 1 spans
t=100-176 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 10t in 1 spans
t=176-398 A0.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 148t in 1 spans (long: t=249-397)
t=398-773 A0.C4 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 309t in 1 spans (long: t=463-772)
t=773-996 A0.C5 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=846-995)
t=996-1420 A0.C6 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 338t in 1 spans (long: t=1081-1419)
t=1420-1643 A0.C7 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=1493-1642)
t=1643-1809 A0.C8 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 92t in 1 spans (long: t=1716-1808)
t=1809-2059 A0.C9 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 164t in 1 spans (long: t=1894-2058)
t=2059-2233 A0.C10 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 108t in 1 spans (long: t=2124-2232)
t=2233-2456 A0.C11 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 137t in 1 spans (long: t=2318-2455)
t=2456-2706 A0.C12 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 164t in 1 spans (long: t=2541-2705)
t=2706-2929 A0.C13 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=2779-2928)
t=2929-3095 A0.C14 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 92t in 1 spans (long: t=3002-3094)
t=3095-3500 A0.C15 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4
t=0-3500 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'B/T': 28, 'P': 32} mean_cycle=233t idle=2032t (58.1%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={}
t=4-101 A1.C1 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 25t in 2 spans
t=101-474 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 309t in 2 spans (long: t=167-473)
t=474-697 A1.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=547-696)
t=697-871 A1.C4 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 108t in 1 spans (long: t=762-870)
t=871-1121 A1.C5 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 164t in 1 spans (long: t=956-1120)
t=1121-1344 A1.C6 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=1194-1343)
t=1344-1518 A1.C7 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | idle 108t in 1 spans (long: t=1409-1517)
t=1518-1740 A1.C8 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 136t in 1 spans (long: t=1603-1739)
t=1740-2135 A1.C9 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | idle 333t in 1 spans (long: t=1801-2134)
t=2135-2358 A1.C10 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=2208-2357)
t=2358-2581 A1.C11 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 149t in 1 spans (long: t=2431-2580)
t=2581-2804 A1.C12 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 137t in 1 spans (long: t=2666-2803)
t=2804-3026 A1.C13 Z0>Z3>Z4>Z3 8t | gather x4 Z4(P)x4 | >Z0 8t | process x4 | idle 136t in 1 spans (long: t=2889-3025)
t=3026-3096 A1.C14 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | idle 8t in 1 spans
t=3096-3443 A1.C15 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | idle 273t in 1 spans (long: t=3169-3442)
t=3443-3500 A1.C16 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x2
t=0-3500 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'B/T': 28, 'P': 28, 'T': 8} mean_cycle=218t idle=2333t (66.7%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={}

## E. EVENT LOG
t=3500 E.1 end of metrics log outcome=win
t=3500 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-350 log_steps=0 {} bin_action_starts=50 | per-agent 
t=350-700 log_steps=0 {} bin_action_starts=21 | per-agent 
t=700-1050 log_steps=0 {} bin_action_starts=35 | per-agent 
t=1050-1400 log_steps=0 {} bin_action_starts=23 | per-agent 
t=1400-1750 log_steps=0 {} bin_action_starts=33 | per-agent 
t=1750-2100 log_steps=0 {} bin_action_starts=25 | per-agent 
t=2100-2450 log_steps=0 {} bin_action_starts=33 | per-agent 
t=2450-2800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=2800-3150 log_steps=0 {} bin_action_starts=46 | per-agent 
t=3150-3500 log_steps=0 {} bin_action_starts=11 | per-agent 
t=0-3500 no critical-lane priority flips
t=0-3500 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
