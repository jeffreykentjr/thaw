## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/dp_replay_E160S130B50_k1/s1_a1 controller=dp_replay condition=dp_replay_E160S130B50_k1 config=econ_m160_s130_b50_1x arm=k1 K=None jitter_cv=0.0 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1560 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2000) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3500) I=100.0
t=5400 30% T=27 P=25 B=21 (OBS t=5500) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7000) I=100.0
t=9000 50% T=30 P=24 B=27 (OBS t=9000) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11000) I=100.0
t=12600 70% T=29 P=26 B=26 (OBS t=12500) I=100.0
t=14400 80% T=26 P=34 B=22 (OBS t=14500) I=100.0
t=16200 90% T=26 P=28 B=20 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18010) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1576 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 169t in 1 spans
t=1576-2233 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=2233-3636 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 672t in 1 spans (long: t=2945-3617)
t=3636-5034 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 668t in 1 spans (long: t=4347-5015)
t=5034-5691 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=5691-6594 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=6594-7496 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=7496-8154 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=8154-9350 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=9068-9331)
t=9350-10545 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 465t in 1 spans (long: t=10061-10526)
t=10545-11741 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=11458-11722)
t=11741-12639 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 386t in 1 spans (long: t=12234-12620)
t=12639-13541 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=13541-14737 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=14455-14718)
t=14737-15932 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 465t in 1 spans (long: t=15448-15913)
t=15932-18003 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=4528t (25.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1575 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 385t in 1 spans (long: t=1171-1556)
t=1575-2232 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 85t in 1 spans
t=2232-3635 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 673t in 1 spans (long: t=2943-3616)
t=3635-5033 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 826t in 1 spans (long: t=4188-5014)
t=5033-5690 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 85t in 1 spans
t=5690-6593 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=6593-8153 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 830t in 1 spans (long: t=7304-8134)
t=8153-9349 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=9066-9330)
t=9349-10546 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 265t in 1 spans (long: t=10262-10527)
t=10546-11742 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=11460-11723)
t=11742-12640 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 168t in 1 spans
t=12640-13540 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 328t in 1 spans (long: t=13193-13521)
t=13540-14736 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=14453-14717)
t=14736-15933 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 265t in 1 spans (long: t=15649-15914)
t=15933-18003 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1124t idle=4958t (27.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18003 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=50 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=42 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=32 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=38 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=25 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=16 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
