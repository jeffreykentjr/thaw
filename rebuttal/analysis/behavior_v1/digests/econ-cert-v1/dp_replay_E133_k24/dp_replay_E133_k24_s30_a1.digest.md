## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k24/s30_a1 controller=dp_replay condition=dp_replay_E133_k24 config=econ_m133_1x arm=k24 K=24 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.74 cv=1.49 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1380 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=21 P=20 B=21 (OBS t=2026) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3506) I=100.0
t=5400 30% T=30 P=28 B=27 (OBS t=5508) I=100.0
t=7200 40% T=35 P=15 B=32 (OBS t=7032) I=100.0
t=9000 50% T=34 P=27 B=29 (OBS t=9025) I=100.0
t=10800 60% T=24 P=27 B=33 (OBS t=11005) I=100.0
t=12600 70% T=24 P=34 B=29 (OBS t=12514) I=100.0
t=14400 80% T=32 P=20 B=35 (OBS t=14529) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16031) I=100.0
t=18000 100% T=22 P=16 B=29 (OBS t=18011) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1045 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 261t in 4 spans
t=1045-2238 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 287t in 4 spans
t=2238-3296 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 217t in 3 spans
t=3296-4457 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 257t in 4 spans
t=4457-5471 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 3 spans
t=5471-6601 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 357t in 4 spans
t=6601-7446 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 189t in 4 spans
t=7446-8713 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 223t in 4 spans
t=8713-9929 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=9929-10913 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 140t in 4 spans
t=10913-11790 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 191t in 4 spans
t=11790-12907 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 181t in 4 spans
t=12907-13905 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 131t in 3 spans
t=13905-16015 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1103t in 4 spans (long: t=15048-15996)
t=16015-18007 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 146t in 3 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=3966t (22.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=35-1087 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 253t in 3 spans
t=1087-2275 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 316t in 4 spans
t=2275-3338 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 259t in 4 spans
t=3338-4495 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 255t in 4 spans
t=4495-5380 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 151t in 3 spans
t=5380-6547 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 361t in 4 spans
t=6547-7644 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 222t in 4 spans
t=7644-8975 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 306t in 4 spans
t=8975-10208 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 208t in 4 spans
t=10208-11517 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 286t in 4 spans
t=11517-12488 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 223t in 4 spans
t=12488-13568 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 214t in 3 spans
t=13568-16682 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2079t in 3 spans (long: t=14693-16663)
t=16682-18007 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 3 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=5247t (29.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18007 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=31 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=37 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=34 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=33 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=33 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=10 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
