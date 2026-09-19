## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k8/s15_a1 controller=dp_replay condition=dp_replay_E160S130B50_k8 config=econ_m160_s130_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.71 cv=1.96 dispatches=462 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1495 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2000) I=100.0
t=3600 20% T=39 P=26 B=18 (OBS t=3511) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5503) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7004) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9005) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11003) I=100.0
t=12600 70% T=29 P=26 B=23 (OBS t=12509) I=100.0
t=14400 80% T=26 P=30 B=22 (OBS t=14500) I=100.0
t=16200 90% T=26 P=28 B=20 (OBS t=16005) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18003) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-680 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 95t in 1 spans
t=680-1591 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 2 spans
t=1591-2265 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=2265-3643 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 573t in 1 spans (long: t=3051-3624)
t=3643-5053 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 611t in 1 spans (long: t=4423-5034)
t=5053-5707 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=5707-6601 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 79t in 1 spans
t=6601-7505 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 137t in 2 spans
t=7505-8162 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 45t in 1 spans
t=8162-9361 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 195t in 1 spans
t=9361-10552 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 385t in 1 spans (long: t=10148-10533)
t=10552-11749 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 188t in 2 spans
t=11749-12642 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 325t in 1 spans (long: t=12298-12623)
t=12642-13559 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 133t in 2 spans
t=13559-14749 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 200t in 1 spans
t=14749-15934 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 373t in 1 spans (long: t=15542-15915)
t=15934-18001 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3483t (19.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=30-691 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 31t in 1 spans
t=691-1588 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 339t in 1 spans (long: t=1230-1569)
t=1588-2243 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=2243-3639 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 603t in 1 spans (long: t=3017-3620)
t=3639-5045 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 782t in 2 spans (long: t=4269-5026)
t=5045-5700 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 29t in 1 spans
t=5700-6597 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 90t in 1 spans
t=6597-8155 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 775t in 1 spans (long: t=7361-8136)
t=8155-9354 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 201t in 1 spans
t=9354-10553 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 186t in 1 spans
t=10553-11755 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 211t in 3 spans
t=11755-12649 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 118t in 1 spans
t=12649-13551 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 249t in 1 spans
t=13551-14737 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 211t in 1 spans
t=14737-15942 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 216t in 1 spans
t=15942-18001 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1123t idle=4041t (22.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=47 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=33 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=32 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=28 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=34 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=17 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
