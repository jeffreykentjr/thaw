## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k8/s16_a1 controller=dp_replay condition=dp_replay_E133_k8 config=econ_m133_1x arm=k8 K=8 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.48 cv=2.65 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1403 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2004) I=100.0
t=3600 20% T=20 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=31 P=28 B=27 (OBS t=5500) I=100.0
t=7200 40% T=44 P=28 B=34 (OBS t=7000) I=100.0
t=9000 50% T=34 P=35 B=29 (OBS t=9001) I=100.0
t=10800 60% T=32 P=35 B=33 (OBS t=11005) I=100.0
t=12600 70% T=36 P=34 B=29 (OBS t=12502) I=100.0
t=14400 80% T=32 P=34 B=35 (OBS t=14507) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16001) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18006) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-679 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 79t in 1 spans
t=679-1580 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 1 spans
t=1580-3236 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1027t in 2 spans (long: t=2218-3217)
t=3236-4146 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 113t in 1 spans
t=4146-5046 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 118t in 1 spans
t=5046-5957 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 103t in 1 spans
t=5957-6844 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 270t in 2 spans
t=6844-8045 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 231t in 3 spans
t=8045-9236 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 199t in 2 spans
t=9236-10438 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 403t in 1 spans (long: t=10016-10419)
t=10438-11518 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 511t in 1 spans (long: t=10988-11499)
t=11518-12421 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 94t in 1 spans
t=12421-13323 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 151t in 1 spans
t=13323-16009 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1672t in 1 spans (long: t=14318-15990)
t=16009-18006 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=5085t (28.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=26-696 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 26t in 1 spans
t=696-1588 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 99t in 1 spans
t=1588-3242 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1019t in 2 spans (long: t=2237-3223)
t=3242-4156 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 111t in 1 spans
t=4156-5044 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 252t in 1 spans (long: t=4773-5025)
t=5044-5947 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 1 spans
t=5947-6849 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 115t in 1 spans
t=6849-8053 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 232t in 3 spans
t=8053-9244 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 169t in 1 spans
t=9244-11512 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1262t in 1 spans (long: t=10231-11493)
t=11512-12415 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 277t in 1 spans (long: t=12119-12396)
t=12415-13334 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 99t in 1 spans
t=13334-16676 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2303t in 1 spans (long: t=14354-16657)
t=16676-18006 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=6074t (33.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18006 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=46 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=41 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=31 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=35 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=28 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=36 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=2 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
