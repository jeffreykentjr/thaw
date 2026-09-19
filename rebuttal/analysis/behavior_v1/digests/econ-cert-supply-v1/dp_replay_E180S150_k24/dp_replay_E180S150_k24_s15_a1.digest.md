## H. HEADER
t=0-15905 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k24/s15_a1 controller=dp_replay condition=dp_replay_E180S150_k24 config=econ_m180_s150_1x arm=k24 K=24 jitter_cv=0.5 seed=15
t=0-15905 outcome=loss survival=15905/18000 realized_gap=39.20 cv=1.09 dispatches=404 log_steps=0 deposits(bin)=112
t=0-15905 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-15905 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-15905 digest_version=1.1 est_tokens=1389 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2005) I=100.0
t=3600 20% T=13 P=10 B=27 (OBS t=3522) I=100.0
t=5400 30% T=20 P=12 B=21 (OBS t=5510) I=100.0
t=7200 40% T=10 P=19 B=24 (OBS t=7010) I=100.0
t=9000 50% T=20 P=9 B=26 (OBS t=9009) I=100.0
t=10800 60% T=27 P=4 B=20 (OBS t=11000) I=53.3
t=12600 70% T=16 P=3 B=15 (OBS t=12533) I=53.3
t=14400 80% T=15 P=0 B=17 (OBS t=14528) I=42.0
t=9847 integrity first < 100 (99.90)
t=15905 integrity floor 0.00
t=15905 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-917 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 212t in 4 spans
t=917-2025 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 302t in 4 spans
t=2025-3186 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 266t in 4 spans
t=3186-4269 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 327t in 3 spans
t=4269-5346 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 4 spans
t=5346-6306 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 199t in 3 spans
t=6306-7470 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 286t in 4 spans
t=7470-8640 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 312t in 4 spans
t=8640-9574 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 210t in 4 spans
t=9574-10572 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 137t in 3 spans
t=10572-11792 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 231t in 4 spans
t=11792-13052 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 276t in 3 spans
t=13052-14173 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 240t in 4 spans
t=14173-15330 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 272t in 4 spans
t=15330-15906 A0.C15 Z0>Z3>Z4 150t | gather x4 Z4(P)x4
t=0-15905 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 8, 'B/T': 28, 'P': 24} mean_cycle=1059t idle=3443t (21.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=47-1048 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 243t in 3 spans
t=1048-2043 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 283t in 4 spans
t=2043-3196 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 255t in 4 spans
t=3196-4192 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 344t in 4 spans
t=4192-5015 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 173t in 3 spans
t=5015-5931 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 232t in 4 spans
t=5931-6908 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 109t in 3 spans
t=6908-8051 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 162t in 3 spans
t=8051-9047 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 262t in 4 spans
t=9047-10402 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 296t in 4 spans
t=10402-11658 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 230t in 4 spans
t=11658-13011 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 338t in 4 spans
t=13011-14065 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 213t in 4 spans
t=14065-15042 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 246t in 4 spans
t=15042-15906 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t
t=0-15905 A1 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'P': 36, 'B/T': 20, 'T': 4} mean_cycle=1057t idle=3413t (21.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=9847-10313 E.1 integrity 100.0->53.3 (declining)
t=14288-14704 E.2 integrity 53.3->11.6 (declining)
t=15789-15905 E.3 integrity 11.6->0.0 (declining)
t=15906 E.4 end of metrics log outcome=loss
t=15905 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=36 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=33 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=34 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=29 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=34 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=25 | per-agent 
t=0-15905 no critical-lane priority flips
t=0-15905 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
