## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k8/s8_a1 controller=dp_replay condition=dp_replay_E160S130B50_k8 config=econ_m160_s130_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=8
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.70 cv=1.95 dispatches=462 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1489 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2006) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3501) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5503) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7002) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9006) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11001) I=100.0
t=12600 70% T=29 P=26 B=23 (OBS t=12502) I=100.0
t=14400 80% T=26 P=28 B=22 (OBS t=14505) I=100.0
t=16200 90% T=26 P=28 B=20 (OBS t=16003) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18006) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-681 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 76t in 1 spans
t=681-1585 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 102t in 1 spans
t=1585-2259 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=2259-3649 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 602t in 1 spans (long: t=3028-3630)
t=3649-5045 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 625t in 2 spans (long: t=4428-5026)
t=5045-5706 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=5706-6601 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 101t in 2 spans
t=6601-7499 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 86t in 1 spans
t=7499-8164 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 31t in 1 spans
t=8164-9352 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 191t in 2 spans
t=9352-10551 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 397t in 1 spans (long: t=10135-10532)
t=10551-11742 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 199t in 1 spans
t=11742-12643 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 328t in 2 spans (long: t=12324-12624)
t=12643-13550 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 111t in 1 spans
t=13550-14752 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 186t in 1 spans
t=14752-15938 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 387t in 1 spans (long: t=15532-15919)
t=15938-18002 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3422t (19.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=30-692 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=692-1582 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 339t in 1 spans (long: t=1224-1563)
t=1582-2238 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=2238-3639 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 620t in 1 spans (long: t=3000-3620)
t=3639-5033 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 757t in 1 spans (long: t=4257-5014)
t=5033-5693 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 29t in 1 spans
t=5693-6595 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 2 spans
t=6595-8153 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 756t in 1 spans (long: t=7378-8134)
t=8153-9349 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 184t in 1 spans
t=9349-10555 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 192t in 1 spans
t=10555-11748 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 181t in 1 spans
t=11748-12649 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 121t in 1 spans
t=12649-13547 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 230t in 1 spans
t=13547-14740 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 206t in 1 spans
t=14740-15945 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 204t in 1 spans
t=15945-18002 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1123t idle=3933t (21.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=46 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=34 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=32 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=28 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=34 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
