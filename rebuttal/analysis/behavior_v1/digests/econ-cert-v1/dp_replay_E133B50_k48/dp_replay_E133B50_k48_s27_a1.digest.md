## H. HEADER
t=0-11365 unit_id=econ-cert-v1/dp_replay_E133B50_k48/s27_a1 controller=dp_replay condition=dp_replay_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=27
t=0-11365 outcome=loss survival=11365/18000 realized_gap=60.73 cv=0.62 dispatches=188 log_steps=0 deposits(bin)=51
t=0-11365 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-11365 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-11365 digest_version=1.1 est_tokens=961 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2005) I=100.0
t=3600 20% T=19 P=8 B=20 (OBS t=3505) I=100.0
t=5400 30% T=9 P=16 B=17 (OBS t=5564) I=92.4
t=7200 40% T=11 P=4 B=20 (OBS t=7007) I=92.4
t=9000 50% T=13 P=3 B=19 (OBS t=9005) I=55.0
t=10800 60% T=15 P=1 B=15 (OBS t=11017) I=24.5
t=4513 integrity first < 100 (99.90)
t=11365 integrity floor 0.00
t=11365 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1786 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 722t in 4 spans
t=1786-3525 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 644t in 4 spans
t=3525-5255 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 646t in 4 spans
t=5255-7056 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 701t in 4 spans (long: t=6543-6820)
t=7056-8392 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 384t in 3 spans
t=8392-10118 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 568t in 4 spans
t=10118-11366 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 218t in 3 spans
t=0-11365 A0 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 4, 'B/T': 16, 'P': 8} mean_cycle=1621t idle=3883t (34.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=47-1872 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 749t in 4 spans
t=1872-3600 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 651t in 4 spans
t=3600-5388 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 665t in 4 spans
t=5388-7180 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 714t in 4 spans (long: t=6357-6607)
t=7180-8638 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 404t in 4 spans
t=8638-10324 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 606t in 4 spans
t=10324-11366 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x1
t=0-11365 A1 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'P': 16, 'B/T': 12} mean_cycle=1617t idle=3816t (33.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4513-4588 E.1 integrity 100.0->92.4 (declining)
t=7515-7888 E.2 integrity 92.4->55.0 (declining)
t=9352-9656 E.3 integrity 55.0->24.5 (declining)
t=11120-11365 E.4 integrity 24.5->0.0 (declining)
t=11366 E.5 end of metrics log outcome=loss
t=11365 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=21 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=21 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=20 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=20 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=21 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=7 | per-agent 
t=0-11365 no critical-lane priority flips
t=0-11365 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
