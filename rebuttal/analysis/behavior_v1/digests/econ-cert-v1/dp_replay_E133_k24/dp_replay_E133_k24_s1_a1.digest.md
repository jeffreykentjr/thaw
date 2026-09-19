## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k24/s1_a1 controller=dp_replay condition=dp_replay_E133_k24 config=econ_m133_1x arm=k24 K=24 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.85 cv=1.38 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1389 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=20 B=23 (OBS t=2025) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3508) I=100.0
t=5400 30% T=27 P=28 B=27 (OBS t=5520) I=100.0
t=7200 40% T=35 P=16 B=32 (OBS t=7003) I=100.0
t=9000 50% T=34 P=17 B=29 (OBS t=9008) I=100.0
t=10800 60% T=24 P=27 B=25 (OBS t=11035) I=100.0
t=12600 70% T=24 P=25 B=29 (OBS t=12507) I=100.0
t=14400 80% T=32 P=18 B=35 (OBS t=14508) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16002) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18004) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-906 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 283t in 4 spans
t=906-1956 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 193t in 3 spans
t=1956-3259 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 637t in 4 spans (long: t=2810-3240)
t=3259-4457 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 295t in 4 spans
t=4457-5624 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 217t in 3 spans
t=5624-6840 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 342t in 4 spans
t=6840-7870 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 277t in 3 spans
t=7870-9205 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 221t in 4 spans
t=9205-10564 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 281t in 4 spans
t=10564-11728 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 191t in 3 spans
t=11728-12527 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 3 spans
t=12527-13541 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 120t in 2 spans
t=13541-14485 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 214t in 3 spans
t=14485-16022 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 470t in 4 spans (long: t=15643-16003)
t=16022-18004 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 93t in 2 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=3978t (22.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=60-998 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 275t in 4 spans
t=998-2062 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 234t in 4 spans
t=2062-3291 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 587t in 4 spans (long: t=2874-3272)
t=3291-4509 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 335t in 4 spans
t=4509-5540 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 274t in 4 spans
t=5540-6690 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 280t in 4 spans
t=6690-7846 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 293t in 4 spans
t=7846-9174 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 219t in 4 spans
t=9174-10516 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 237t in 3 spans
t=10516-11905 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 234t in 4 spans
t=11905-12723 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 192t in 4 spans
t=12723-13727 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 200t in 4 spans
t=13727-16673 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1826t in 4 spans (long: t=14955-16654)
t=16673-18004 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 2 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1282t idle=5336t (29.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18004 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=37 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=29 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=33 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=34 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=15 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
