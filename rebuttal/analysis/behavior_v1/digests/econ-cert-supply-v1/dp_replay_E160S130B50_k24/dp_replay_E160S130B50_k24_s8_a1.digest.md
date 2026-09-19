## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k24/s8_a1 controller=dp_replay condition=dp_replay_E160S130B50_k24 config=econ_m160_s130_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=8
t=0-18000 outcome=win survival=18000/18000 realized_gap=39.11 cv=1.15 dispatches=461 log_steps=0 deposits(bin)=131
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1485 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=18 (OBS t=2008) I=100.0
t=3600 20% T=15 P=27 B=18 (OBS t=3500) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5508) I=100.0
t=7200 40% T=21 P=28 B=19 (OBS t=7017) I=100.0
t=9000 50% T=30 P=11 B=27 (OBS t=9006) I=100.0
t=10800 60% T=18 P=25 B=22 (OBS t=11000) I=100.0
t=12600 70% T=21 P=20 B=17 (OBS t=12524) I=100.0
t=14400 80% T=23 P=18 B=22 (OBS t=14500) I=100.0
t=16200 90% T=17 P=20 B=18 (OBS t=16001) I=100.0
t=18000 100% T=23 P=14 B=16 (OBS t=18027) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-930 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 277t in 4 spans
t=930-2133 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 207t in 3 spans
t=2133-2976 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 228t in 4 spans
t=2976-4041 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 237t in 3 spans
t=4041-5078 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 253t in 4 spans
t=5078-6074 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 266t in 4 spans
t=6074-7300 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 276t in 4 spans
t=7300-8447 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 299t in 4 spans
t=8447-9221 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 139t in 4 spans
t=9221-10367 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 150t in 3 spans
t=10367-11420 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 162t in 3 spans
t=11420-12744 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 191t in 3 spans
t=12744-13489 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 95t in 2 spans
t=13489-14601 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 208t in 4 spans
t=14601-15870 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 238t in 4 spans
t=15870-16872 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 151t in 3 spans
t=16872-18002 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 101t in 2 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3478t (19.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=49-1073 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 307t in 4 spans
t=1073-1963 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 190t in 3 spans
t=1963-2790 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 153t in 2 spans
t=2790-3842 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 206t in 3 spans
t=3842-5055 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 467t in 4 spans (long: t=4685-5036)
t=5055-6059 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 287t in 4 spans
t=6059-7249 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 249t in 4 spans
t=7249-8405 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 295t in 4 spans
t=8405-9578 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 130t in 3 spans
t=9578-10887 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 231t in 4 spans
t=10887-12136 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 172t in 3 spans
t=12136-13230 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 163t in 4 spans
t=13230-14116 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 217t in 4 spans
t=14116-15378 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 167t in 3 spans
t=15378-16626 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 136t in 3 spans
t=16626-18002 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 162t in 3 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1122t idle=3561t (19.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=36 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=34 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=31 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=38 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=31 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
