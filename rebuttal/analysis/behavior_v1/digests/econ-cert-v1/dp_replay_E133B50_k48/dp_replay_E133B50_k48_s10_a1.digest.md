## H. HEADER
t=0-16731 unit_id=econ-cert-v1/dp_replay_E133B50_k48/s10_a1 controller=dp_replay condition=dp_replay_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=10
t=0-16731 outcome=loss survival=16731/18000 realized_gap=54.47 cv=0.69 dispatches=307 log_steps=0 deposits(bin)=84
t=0-16731 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-16731 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16731 digest_version=1.1 est_tokens=1267 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=20 B=15 (OBS t=2017) I=100.0
t=3600 20% T=19 P=8 B=22 (OBS t=3526) I=100.0
t=5400 30% T=18 P=16 B=21 (OBS t=5527) I=100.0
t=7200 40% T=17 P=16 B=24 (OBS t=7004) I=100.0
t=9000 50% T=25 P=11 B=19 (OBS t=9015) I=100.0
t=10800 60% T=27 P=3 B=19 (OBS t=11002) I=100.0
t=12600 70% T=22 P=0 B=17 (OBS t=12525) I=71.6
t=14400 80% T=12 P=1 B=17 (OBS t=14506) I=61.4
t=16200 90% T=11 P=3 B=17 (OBS t=16031) I=28.6
t=11342 integrity first < 100 (99.90)
t=16731 integrity floor 0.00
t=16731 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1499 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 557t in 4 spans
t=1499-2922 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 486t in 4 spans
t=2922-4256 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 590t in 4 spans
t=4256-5489 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 186t in 3 spans
t=5489-6695 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 388t in 4 spans
t=6695-8205 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 484t in 4 spans
t=8205-9730 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 537t in 4 spans
t=9730-11262 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 477t in 4 spans
t=11262-13161 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 407t in 4 spans
t=13161-14914 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 511t in 4 spans
t=14914-16157 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 389t in 4 spans
t=16157-16744 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 ?t
t=0-16731 A0 SUMMARY cycles=12 gathers/trip={4: 12} zone_lanes={'T': 8, 'B/T': 28, 'P': 12} mean_cycle=1394t idle=5012t (30.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=46-1676 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 640t in 4 spans (long: t=927-1218)
t=1676-3235 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 594t in 4 spans
t=3235-4507 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 247t in 4 spans
t=4507-5860 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 379t in 4 spans
t=5860-7349 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 476t in 4 spans
t=7349-8650 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 298t in 4 spans
t=8650-10276 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 364t in 4 spans
t=10276-12082 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 490t in 4 spans (long: t=11686-11963)
t=12082-13966 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 608t in 4 spans
t=13966-15557 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 527t in 4 spans
t=15557-16744 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x1
t=0-16731 A1 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'P': 32, 'B/T': 12} mean_cycle=1518t idle=4649t (27.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=11342-11509 E.1 integrity 100.0->83.2 (declining)
t=12485-12702 E.2 integrity 83.2->61.4 (declining)
t=14654-14981 E.3 integrity 61.4->28.6 (declining)
t=16445-16731 E.4 integrity 28.6->0.0 (declining)
t=16744 E.5 end of metrics log outcome=loss
t=16731 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=23 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=22 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=18 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=21 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=25 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=8 | per-agent 
t=0-16731 no critical-lane priority flips
t=0-16731 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
