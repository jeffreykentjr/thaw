## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k24/s15_a1 controller=dp_replay condition=dp_replay_E160S130B50_k24 config=econ_m160_s130_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=39.81 cv=1.20 dispatches=453 log_steps=0 deposits(bin)=128
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1473 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2005) I=100.0
t=3600 20% T=15 P=26 B=18 (OBS t=3522) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5510) I=100.0
t=7200 40% T=27 P=28 B=25 (OBS t=7010) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9009) I=100.0
t=10800 60% T=18 P=25 B=22 (OBS t=11000) I=100.0
t=12600 70% T=21 P=20 B=17 (OBS t=12533) I=100.0
t=14400 80% T=17 P=18 B=22 (OBS t=14528) I=100.0
t=16200 90% T=17 P=13 B=18 (OBS t=16014) I=100.0
t=18000 100% T=23 P=8 B=16 (OBS t=18021) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-917 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 212t in 4 spans
t=917-2025 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 211t in 3 spans
t=2025-2938 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 234t in 3 spans
t=2938-4087 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 258t in 3 spans
t=4087-5097 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 176t in 4 spans
t=5097-6041 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 252t in 3 spans
t=6041-7064 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 4 spans
t=7064-8122 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 188t in 4 spans
t=8122-8958 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 173t in 4 spans
t=8958-10164 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 171t in 3 spans
t=10164-11393 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 284t in 4 spans
t=11393-12760 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 243t in 4 spans
t=12760-13655 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 138t in 3 spans
t=13655-14869 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 326t in 4 spans
t=14869-16228 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 232t in 4 spans
t=16228-17357 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 266t in 4 spans
t=17357-18002 A0.C17 Z0>Z3>Z4 150t | gather x4 Z4(P)x4
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3534t (19.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=47-1048 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 243t in 3 spans
t=1048-1912 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 214t in 4 spans
t=1912-2835 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 237t in 4 spans
t=2835-3919 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 200t in 4 spans
t=3919-5053 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 448t in 3 spans (long: t=4699-5034)
t=5053-5958 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 239t in 3 spans
t=5958-6966 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 149t in 4 spans
t=6966-8156 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 320t in 4 spans
t=8156-9366 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 153t in 3 spans
t=9366-10741 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 230t in 4 spans
t=10741-12046 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 216t in 4 spans
t=12046-13123 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 182t in 3 spans
t=13123-14099 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 196t in 3 spans
t=14099-15540 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 234t in 4 spans
t=15540-16882 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 259t in 4 spans
t=16882-18002 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 202t in 3 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1122t idle=3749t (20.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=37 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=38 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=31 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=35 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=29 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
