## H. HEADER
t=0-8968 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k64/s2_a1 controller=heuristic condition=heuristic_L0_k64 config=level0_1x arm=k64 K=64 jitter_cv=0.5 seed=2
t=0-8968 outcome=loss survival=8968/18000 realized_gap=67.54 cv=0.58 dispatches=133 log_steps=115 deposits(bin)=32
t=0-8968 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-8968 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-8968 digest_version=1.1 est_tokens=2669 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2006) I=100.0
t=3600 20% T=21 P=24 B=14 (OBS t=3544) I=100.0
t=5400 30% T=13 P=15 B=20 (OBS t=5607) I=100.0
t=7200 40% T=8 P=6 B=24 (OBS t=7018) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=1126 biofilter first <= 25% (controller critical= readout)
t=1197 power first <= 25% (controller critical= readout)
t=2424 power first <= 10% (controller critical= readout)
t=8011 power first <= 0% (controller critical= readout)
t=7968 integrity first < 100 (99.90)
t=8968 integrity floor 0.00
t=8968 DEATH killing lane (last critical readout): power (0% at t=8916)

## T. TRIP/CYCLE TABLE
t=21-1867 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 914t in 5 spans
t=1867-3649 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 765t in 4 spans (long: t=3379-3630)
t=3649-5734 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1048t in 5 spans (long: t=4828-5093,t=5123-5400,t=5430-5715)
t=5734-7998 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1006t in 5 spans (long: t=7453-7790)
t=7998-8968 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-8968 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1789t idle=3733t (41.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16}
t=160-1868 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 869t in 5 spans
t=1868-3786 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 833t in 5 spans
t=3786-6224 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1340t in 5 spans (long: t=4877-5188,t=5218-5480,t=5510-5809,t=5839-6205)
t=6224-8351 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 889t in 5 spans (long: t=7568-7859)
t=8351-8968 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-8968 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1762t idle=4071t (45.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=7968-8968 E.2 integrity 100.0->0.0 (declining, until end)
t=8011 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z3 move, A1 Z0 noop
t=8968 E.4 end of metrics log outcome=loss
t=7789-8968 TERMINAL SEGMENT (last 15 logged steps):
t=7789 A0 process critical=power(1%) energy=100
t=7858 A1 process critical=power(1%) energy=100
t=7870 A0 deposit critical=power(1%) energy=100
t=8011 A1 deposit critical=power(0%) energy=100
t=8107 A1 process critical=power(0%) energy=100
t=8174 A0 gather critical=power(0%) energy=100
t=8242 A1 deposit critical=power(0%) energy=100
t=8291 A0 gather critical=power(0%) energy=100
t=8423 A0 gather critical=power(0%) energy=99
t=8508 A0 gather critical=power(0%) energy=99
t=8584 A1 gather critical=power(0%) energy=100
t=8672 A1 gather critical=power(0%) energy=100
t=8720 A1 gather critical=power(0%) energy=99
t=8766 A1 gather critical=power(0%) energy=99
t=8916 A0 noop critical=power(0%) energy=98

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:14 A1:14
t=1800-3600 log_steps=25 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 7} bin_action_starts=20 | per-agent A0:13 A1:12
t=3600-5400 log_steps=22 {'deposit': 6, 'gather': 8, 'noop': 2, 'process': 6} bin_action_starts=17 | per-agent A0:12 A1:10
t=5400-7200 log_steps=17 {'process': 4, 'deposit': 4, 'gather': 8, 'noop': 1} bin_action_starts=16 | per-agent A0:9 A1:8
t=7200-9000 log_steps=23 {'noop': 2, 'deposit': 7, 'process': 6, 'gather': 8} bin_action_starts=18 | per-agent A0:10 A1:13
t=0-8968 critical-lane priority flips per 1000 ticks: 1000:2 3000:3 4000:1 6000:1
t=0-8968 gathers in a zone not serving the critical lane at dispatch: 6/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=140 A1 move_to critical=thermal(19%) energy=100
t=183 A0 gather critical=thermal(19%) energy=100
t=260 A0 gather critical=thermal(19%) energy=99
t=329 A1 gather critical=thermal(19%) energy=100
t=420 A0 gather critical=thermal(18%) energy=98
t=439 A1 gather critical=thermal(18%) energy=99
t=490 A0 gather critical=thermal(18%) energy=97
t=530 A1 gather critical=thermal(18%) energy=98
t=597 A1 gather critical=thermal(18%) energy=97
t=813 A0 noop critical=thermal(17%) energy=99
t=859 A1 noop critical=thermal(17%) energy=93
t=860 A0 process critical=thermal(17%) energy=100
t=962 A1 process critical=thermal(16%) energy=100
t=1013 A0 deposit critical=thermal(16%) energy=100
t=1053 A1 deposit critical=thermal(18%) energy=100
t=1126 A0 process critical=biofilter(18%) energy=100
t=1197 A1 process critical=power(18%) energy=100
t=1263 A0 deposit critical=power(17%) energy=100
t=1300 A1 deposit critical=power(17%) energy=100
t=1370 A0 process critical=power(17%) energy=100
t=1385 A1 process critical=power(16%) energy=100
t=1495 A0 deposit critical=power(16%) energy=100
t=1519 A1 deposit critical=power(16%) energy=100
t=1576 A0 process critical=power(15%) energy=100
t=1641 A1 process critical=power(15%) energy=100
t=1712 A0 deposit critical=power(14%) energy=100
t=1768 A1 deposit critical=power(14%) energy=100
t=2115 A0 gather critical=power(12%) energy=100
t=2144 A1 gather critical=power(12%) energy=100
t=2201 A0 gather critical=power(11%) energy=100
t=2202 A1 gather critical=power(11%) energy=100
t=2271 A0 gather critical=power(11%) energy=99
t=2279 A1 gather critical=power(11%) energy=99
t=2288 A0 gather critical=power(11%) energy=99
t=2424 A1 gather critical=power(10%) energy=99
t=2743 A0 noop critical=power(8%) energy=92
t=2744 A0 process critical=power(8%) energy=92
t=2813 A1 noop critical=power(8%) energy=93
t=2817 A0 deposit critical=power(8%) energy=100
t=2881 A1 process critical=power(10%) energy=100
t=2905 A0 process critical=power(10%) energy=100
t=3022 A1 deposit critical=power(9%) energy=100
t=3115 A0 deposit critical=power(12%) energy=100
t=3158 A1 process critical=biofilter(15%) energy=100
t=3159 A0 process critical=biofilter(15%) energy=100
t=3193 A1 deposit critical=power(14%) energy=100
t=3251 A0 deposit critical=biofilter(14%) energy=100
t=3279 A1 process critical=biofilter(14%) energy=100
t=3348 A0 process critical=biofilter(14%) energy=100
t=3440 A1 deposit critical=biofilter(14%) energy=100
t=3498 A0 deposit critical=biofilter(14%) energy=100
t=3544 A1 process critical=biofilter(14%) energy=100
t=3679 A1 deposit critical=biofilter(14%) energy=100
t=3927 A0 gather critical=biofilter(13%) energy=100
t=3978 A0 gather critical=biofilter(13%) energy=99
t=4003 A0 gather critical=biofilter(13%) energy=99
t=4066 A1 gather critical=biofilter(13%) energy=100
t=4105 A0 gather critical=biofilter(13%) energy=98
t=4134 A1 gather critical=biofilter(13%) energy=99
t=4274 A1 gather critical=biofilter(13%) energy=99
t=4333 A1 gather critical=biofilter(13%) energy=98
t=4546 A0 noop critical=biofilter(12%) energy=91
t=4627 A0 process critical=biofilter(12%) energy=100
t=4680 A0 deposit critical=biofilter(12%) energy=100
t=4744 A1 noop critical=biofilter(14%) energy=91
t=4797 A0 process critical=biofilter(14%) energy=100
t=4846 A1 process critical=biofilter(14%) energy=100
t=4889 A0 deposit critical=biofilter(14%) energy=100
t=4963 A1 deposit critical=thermal(15%) energy=100
t=5092 A0 process critical=thermal(15%) energy=100
t=5187 A1 process critical=thermal(15%) energy=100
t=5275 A0 deposit critical=thermal(14%) energy=100
t=5354 A1 deposit critical=thermal(14%) energy=100
t=5399 A0 process critical=thermal(14%) energy=100
t=5479 A1 process critical=thermal(13%) energy=100
t=5607 A0 deposit critical=thermal(13%) energy=100
t=5626 A1 deposit critical=thermal(13%) energy=100
t=5808 A1 process critical=thermal(12%) energy=100
t=5878 A0 gather critical=thermal(12%) energy=100
t=5965 A1 deposit critical=thermal(12%) energy=100
t=6071 A0 gather critical=thermal(11%) energy=99
t=6308 A0 gather critical=power(10%) energy=98
t=6423 A1 gather critical=power(10%) energy=100
t=6495 A0 gather critical=power(9%) energy=97
t=6583 A1 gather critical=power(9%) energy=99
t=6721 A1 gather critical=power(8%) energy=98
t=6768 A1 gather critical=power(7%) energy=97
t=6852 A0 noop critical=power(7%) energy=91
t=7018 A0 process critical=power(6%) energy=100
t=7088 A0 deposit critical=power(5%) energy=100
t=7170 A0 process critical=power(5%) energy=100
t=7233 A1 noop critical=power(5%) energy=100
t=7326 A0 deposit critical=power(4%) energy=100
t=7397 A1 process critical=power(4%) energy=100
t=7422 A0 process critical=power(3%) energy=100
t=7451 A1 deposit critical=power(3%) energy=100
t=7537 A1 process critical=power(3%) energy=100
t=7620 A0 deposit critical=power(2%) energy=100
t=7718 A1 deposit critical=power(2%) energy=100
t=7789 A0 process critical=power(1%) energy=100
t=7858 A1 process critical=power(1%) energy=100
t=7870 A0 deposit critical=power(1%) energy=100
t=8011 A1 deposit critical=power(0%) energy=100
t=8107 A1 process critical=power(0%) energy=100
t=8174 A0 gather critical=power(0%) energy=100
t=8242 A1 deposit critical=power(0%) energy=100
t=8291 A0 gather critical=power(0%) energy=100
t=8423 A0 gather critical=power(0%) energy=99
t=8508 A0 gather critical=power(0%) energy=99
t=8584 A1 gather critical=power(0%) energy=100
t=8672 A1 gather critical=power(0%) energy=100
t=8720 A1 gather critical=power(0%) energy=99
t=8766 A1 gather critical=power(0%) energy=99
t=8916 A0 noop critical=power(0%) energy=98
