## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k1/s30_a1 controller=dp_replay condition=dp_replay_E133_k1 config=econ_m133_1x arm=k1 K=None jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1427 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2000) I=100.0
t=3600 20% T=20 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=31 P=28 B=27 (OBS t=5500) I=100.0
t=7200 40% T=44 P=28 B=34 (OBS t=7000) I=100.0
t=9000 50% T=34 P=43 B=29 (OBS t=9000) I=100.0
t=10800 60% T=32 P=35 B=33 (OBS t=11000) I=100.0
t=12600 70% T=37 P=34 B=29 (OBS t=12500) I=100.0
t=14400 80% T=32 P=34 B=35 (OBS t=14500) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18002) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1578 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=1578-3235 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1085t in 1 spans (long: t=2131-3216)
t=3235-4136 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=4136-5040 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 174t in 1 spans
t=5040-5943 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=5943-6843 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 328t in 1 spans (long: t=6496-6824)
t=6843-8039 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=7756-8020)
t=8039-9235 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=8952-9216)
t=9235-10431 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 1 spans (long: t=9946-10412)
t=10431-11513 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 570t in 1 spans (long: t=10924-11494)
t=11513-12416 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=12416-13313 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 215t in 1 spans
t=13313-16009 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1764t in 1 spans (long: t=14226-15990)
t=16009-18002 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=5961t (33.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1579 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 1 spans
t=1579-3236 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1084t in 1 spans (long: t=2133-3217)
t=3236-4137 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 1 spans
t=4137-5039 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 330t in 1 spans (long: t=4690-5020)
t=5039-5942 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=5942-6844 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=6844-8040 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=7758-8021)
t=8040-9236 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=8954-9217)
t=9236-11512 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1344t in 1 spans (long: t=10149-11493)
t=11512-12415 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 331t in 1 spans (long: t=12065-12396)
t=12415-13314 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 169t in 1 spans
t=13314-16666 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2419t in 1 spans (long: t=14228-16647)
t=16666-18002 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=6972t (38.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=50 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=22 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=40 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=32 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=27 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=36 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=3 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=17 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
