## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k24/s1_a1 controller=dp_replay condition=dp_replay_E133B50_k24 config=econ_m133_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=46.98 cv=1.53 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1354 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=20 B=23 (OBS t=2025) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3508) I=100.0
t=5400 30% T=18 P=28 B=27 (OBS t=5520) I=100.0
t=7200 40% T=35 P=28 B=24 (OBS t=7003) I=100.0
t=9000 50% T=40 P=19 B=25 (OBS t=9008) I=100.0
t=10800 60% T=30 P=21 B=25 (OBS t=11035) I=100.0
t=12600 70% T=30 P=26 B=25 (OBS t=12507) I=100.0
t=14400 80% T=29 P=30 B=23 (OBS t=14508) I=100.0
t=16200 90% T=22 P=22 B=21 (OBS t=16002) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18004) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-906 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 283t in 4 spans
t=906-1956 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 193t in 3 spans
t=1956-3259 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 637t in 4 spans (long: t=2810-3240)
t=3259-4457 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 295t in 4 spans
t=4457-5335 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 238t in 4 spans
t=5335-6448 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 210t in 4 spans
t=6448-7633 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 236t in 4 spans
t=7633-8618 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 184t in 4 spans
t=8618-10064 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 460t in 4 spans (long: t=9692-10045)
t=10064-11192 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 257t in 4 spans
t=11192-12044 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 176t in 3 spans
t=12044-13049 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 206t in 4 spans
t=13049-18003 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 103t in 2 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3478t (19.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=60-998 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 275t in 4 spans
t=998-2062 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 234t in 4 spans
t=2062-3291 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 587t in 4 spans (long: t=2874-3272)
t=3291-4802 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 628t in 4 spans (long: t=4432-4783)
t=4802-5927 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 236t in 4 spans
t=5927-6972 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 299t in 4 spans
t=6972-8291 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 177t in 4 spans
t=8291-10018 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 693t in 4 spans (long: t=9452-9999)
t=10018-11319 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 253t in 4 spans
t=11319-12255 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 252t in 4 spans
t=12255-13446 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=13446-15247 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 825t in 4 spans (long: t=14570-15228)
t=15247-16936 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 895t in 4 spans (long: t=16110-16917)
t=16936-18003 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 87t in 2 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1282t idle=5636t (31.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18003 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=37 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=29 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=31 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=31 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=34 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=31 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=12 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
