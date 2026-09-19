## H. HEADER
t=0-9903 unit_id=econ-cert-v1/dp_replay_E133_k48/s20_a1 controller=dp_replay condition=dp_replay_E133_k48 config=econ_m133_1x arm=k48 K=48 jitter_cv=0.5 seed=20
t=0-9903 outcome=loss survival=9903/18000 realized_gap=56.63 cv=0.57 dispatches=175 log_steps=0 deposits(bin)=48
t=0-9903 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-9903 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9903 digest_version=1.1 est_tokens=880 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2010) I=100.0
t=3600 20% T=19 P=8 B=22 (OBS t=3502) I=100.0
t=5400 30% T=12 P=16 B=19 (OBS t=5526) I=100.0
t=7200 40% T=14 P=3 B=24 (OBS t=7038) I=100.0
t=9000 50% T=16 P=0 B=23 (OBS t=9037) I=90.2
t=8903 integrity first < 100 (99.90)
t=9903 integrity floor 0.00
t=9903 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1515 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 572t in 4 spans
t=1515-3134 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 609t in 4 spans
t=3134-4401 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 528t in 4 spans
t=4401-5911 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 506t in 4 spans
t=5911-7656 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 756t in 4 spans (long: t=6791-7097)
t=7656-9436 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 508t in 4 spans (long: t=8629-8887)
t=9436-9904 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-9903 A0 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 4, 'B/T': 16, 'P': 8} mean_cycle=1412t idle=3479t (35.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=99-1775 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 645t in 4 spans
t=1775-3321 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 619t in 4 spans (long: t=2593-2869)
t=3321-4634 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 443t in 4 spans
t=4634-6157 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 481t in 4 spans
t=6157-7703 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 700t in 4 spans
t=7703-9655 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 579t in 4 spans
t=9655-9904 A1.C7 Z0>Z1 229t | ABORTED no gather
t=0-9903 A1 SUMMARY cycles=7 gathers/trip={0: 1, 4: 6} zone_lanes={'P': 12, 'B/T': 12} mean_cycle=1401t idle=3546t (35.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8903-9903 E.1 integrity 100.0->0.0 (declining)
t=9904 E.2 end of metrics log outcome=loss
t=9903 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=22 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=24 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=22 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=20 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=11 | per-agent 
t=0-9903 no critical-lane priority flips
t=0-9903 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
