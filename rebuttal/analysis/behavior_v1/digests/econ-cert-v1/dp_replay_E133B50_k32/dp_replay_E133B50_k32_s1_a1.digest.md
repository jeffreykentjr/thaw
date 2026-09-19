## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k32/s1_a1 controller=dp_replay condition=dp_replay_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=47.04 cv=1.11 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1325 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=17 (OBS t=2012) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3530) I=100.0
t=5400 30% T=18 P=22 B=27 (OBS t=5501) I=100.0
t=7200 40% T=35 P=22 B=24 (OBS t=7008) I=100.0
t=9000 50% T=37 P=19 B=21 (OBS t=9000) I=100.0
t=10800 60% T=30 P=21 B=21 (OBS t=11022) I=100.0
t=12600 70% T=22 P=26 B=25 (OBS t=12519) I=100.0
t=14400 80% T=29 P=18 B=23 (OBS t=14520) I=100.0
t=16200 90% T=22 P=22 B=19 (OBS t=16024) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18021) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1117 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 396t in 4 spans
t=1117-2330 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 266t in 4 spans
t=2330-3269 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 243t in 3 spans
t=3269-4603 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 454t in 4 spans
t=4603-5667 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 303t in 4 spans
t=5667-6969 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 343t in 4 spans
t=6969-8096 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 235t in 4 spans
t=8096-9435 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 404t in 4 spans
t=9435-10911 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 309t in 4 spans
t=10911-12224 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 340t in 4 spans
t=12224-13118 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 266t in 4 spans
t=13118-14266 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 191t in 4 spans
t=14266-18001 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3905t (21.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=74-1232 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 394t in 4 spans
t=1232-2510 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 358t in 4 spans
t=2510-3440 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 266t in 4 spans
t=3440-4805 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 475t in 4 spans
t=4805-6109 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=6109-7170 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 343t in 4 spans
t=7170-8468 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 275t in 4 spans
t=8468-10022 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 303t in 4 spans
t=10022-11435 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 337t in 4 spans
t=11435-12478 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 290t in 4 spans
t=12478-13891 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 252t in 3 spans
t=13891-15240 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 281t in 3 spans
t=15240-16949 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 811t in 3 spans (long: t=16209-16930)
t=16949-18001 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 102t in 3 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1280t idle=4838t (26.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=32 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=32 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=29 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=24 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
