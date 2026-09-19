## H. HEADER
t=0-8968 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k96/s30_a1 controller=heuristic condition=heuristic_L0_k96 config=level0_1x arm=k96 K=96 jitter_cv=0.5 seed=30
t=0-8968 outcome=loss survival=8968/18000 realized_gap=105.58 cv=0.59 dispatches=85 log_steps=75 deposits(bin)=21
t=0-8968 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-8968 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-8968 digest_version=1.1 est_tokens=2130 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=16 B=17 (OBS t=1508) I=100.0
t=3600 20% T=21 P=3 B=14 (OBS t=3557) I=100.0
t=5400 30% T=13 P=4 B=10 (OBS t=5589) I=28.1
t=7200 40% T=8 P=10 B=8 (OBS t=7001) I=28.1
t=1 thermal first <= 25% (controller critical= readout)
t=2149 power first <= 25% (controller critical= readout)
t=2403 power first <= 10% (controller critical= readout)
t=4103 power first <= 0% (controller critical= readout)
t=6074 biofilter first <= 25% (controller critical= readout)
t=6074 biofilter first <= 10% (controller critical= readout)
t=7001 thermal first <= 10% (controller critical= readout)
t=4066 integrity first < 100 (99.90)
t=8968 integrity floor 0.00
t=8968 DEATH killing lane (last critical readout): power (0% at t=8870)

## T. TRIP/CYCLE TABLE
t=21-3080 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1317t in 5 spans (long: t=1624-1943,t=1973-2234,t=2264-2695)
t=3080-6183 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1454t in 5 spans (long: t=4743-5024,t=5054-5590,t=5620-5870,t=5900-6164)
t=6183-8968 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x3 | idle 1012t in 3 spans (long: t=7696-8100,t=8130-8585)
t=0-8968 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2982t idle=3783t (42.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 11, 'deposit': 11}
t=79-3275 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1367t in 5 spans (long: t=1982-2312,t=2342-2753,t=2952-3256)
t=3275-6242 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1319t in 5 spans (long: t=4903-5443,t=5473-5775,t=5805-6103)
t=6242-8968 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x2 | idle 1065t in 3 spans (long: t=8002-8490,t=8520-8871)
t=0-8968 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2963t idle=3810t (42.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 11, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4066-4784 E.2 integrity 100.0->28.1 (declining)
t=4103 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=8687-8968 E.4 integrity 28.1->0.0 (declining, until end)
t=8968 E.5 end of metrics log outcome=loss
t=7001-8968 TERMINAL SEGMENT (last 15 logged steps):
t=7001 A0 gather critical=thermal(8%) energy=98
t=7064 A1 gather critical=thermal(8%) energy=98
t=7512 A0 noop critical=thermal(6%) energy=95
t=7665 A0 process critical=thermal(5%) energy=100
t=7745 A1 noop critical=thermal(5%) energy=100
t=7809 A0 deposit critical=thermal(5%) energy=100
t=7971 A1 process critical=power(4%) energy=100
t=8099 A0 process critical=power(4%) energy=100
t=8225 A1 deposit critical=power(3%) energy=100
t=8381 A0 deposit critical=power(2%) energy=100
t=8489 A1 process critical=power(1%) energy=100
t=8584 A0 process critical=power(1%) energy=100
t=8728 A1 deposit critical=power(0%) energy=100
t=8840 A0 deposit critical=power(0%) energy=100
t=8870 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=12 {'move_to': 2, 'gather': 8, 'noop': 2} bin_action_starts=12 | per-agent A0:6 A1:6
t=1800-3600 log_steps=18 {'process': 8, 'deposit': 8, 'gather': 2} bin_action_starts=12 | per-agent A0:9 A1:9
t=3600-5400 log_steps=14 {'gather': 6, 'noop': 2, 'process': 3, 'deposit': 3} bin_action_starts=11 | per-agent A0:8 A1:6
t=5400-7200 log_steps=18 {'process': 5, 'deposit': 5, 'gather': 8} bin_action_starts=16 | per-agent A0:8 A1:10
t=7200-9000 log_steps=13 {'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=7 | per-agent A0:7 A1:6
t=0-8968 critical-lane priority flips per 1000 ticks: 2000:1 6000:1 7000:2
t=0-8968 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=59 A1 move_to critical=thermal(20%) energy=100
t=310 A0 gather critical=thermal(19%) energy=100
t=419 A1 gather critical=thermal(18%) energy=100
t=524 A0 gather critical=thermal(18%) energy=99
t=656 A1 gather critical=thermal(18%) energy=99
t=697 A0 gather critical=thermal(17%) energy=98
t=834 A1 gather critical=thermal(17%) energy=98
t=983 A0 gather critical=thermal(16%) energy=97
t=1075 A1 gather critical=thermal(16%) energy=97
t=1623 A0 noop critical=thermal(14%) energy=100
t=1768 A1 noop critical=thermal(13%) energy=100
t=1942 A0 process critical=thermal(13%) energy=100
t=1951 A1 process critical=thermal(13%) energy=100
t=1984 A0 deposit critical=thermal(13%) energy=100
t=2149 A1 deposit critical=power(12%) energy=100
t=2233 A0 process critical=power(11%) energy=100
t=2311 A1 process critical=power(11%) energy=100
t=2403 A0 deposit critical=power(10%) energy=100
t=2585 A1 deposit critical=power(9%) energy=100
t=2694 A0 process critical=power(8%) energy=100
t=2752 A1 process critical=power(8%) energy=100
t=2776 A0 deposit critical=power(8%) energy=100
t=2806 A0 process critical=power(8%) energy=100
t=2873 A1 deposit critical=power(7%) energy=100
t=2903 A0 deposit critical=power(7%) energy=100
t=2921 A1 process critical=power(7%) energy=100
t=3192 A1 deposit critical=power(5%) energy=100
t=3435 A0 gather critical=power(4%) energy=100
t=3557 A1 gather critical=power(3%) energy=100
t=3627 A0 gather critical=power(3%) energy=100
t=3754 A1 gather critical=power(2%) energy=100
t=3867 A0 gather critical=power(1%) energy=99
t=3931 A1 gather critical=power(1%) energy=99
t=4103 A0 gather critical=power(0%) energy=99
t=4132 A1 gather critical=power(0%) energy=99
t=4500 A0 noop critical=power(0%) energy=91
t=4623 A0 process critical=power(0%) energy=100
t=4783 A1 noop critical=power(0%) energy=100
t=4784 A0 deposit critical=power(0%) energy=100
t=4872 A1 process critical=power(2%) energy=100
t=5023 A0 process critical=power(2%) energy=100
t=5100 A1 deposit critical=power(1%) energy=100
t=5299 A0 deposit critical=power(3%) energy=100
t=5442 A1 process critical=power(5%) energy=100
t=5589 A0 process critical=power(4%) energy=100
t=5667 A1 deposit critical=power(4%) energy=100
t=5668 A0 deposit critical=power(7%) energy=100
t=5774 A1 process critical=power(9%) energy=100
t=5869 A0 process critical=power(8%) energy=100
t=6002 A1 deposit critical=power(8%) energy=100
t=6074 A0 deposit critical=biofilter(10%) energy=100
t=6102 A1 process critical=biofilter(9%) energy=100
t=6176 A1 deposit critical=biofilter(9%) energy=100
t=6544 A0 gather critical=biofilter(9%) energy=100
t=6605 A1 gather critical=biofilter(9%) energy=100
t=6738 A0 gather critical=biofilter(8%) energy=99
t=6830 A1 gather critical=biofilter(8%) energy=99
t=6859 A0 gather critical=biofilter(8%) energy=99
t=6908 A1 gather critical=biofilter(8%) energy=99
t=7001 A0 gather critical=thermal(8%) energy=98
t=7064 A1 gather critical=thermal(8%) energy=98
t=7512 A0 noop critical=thermal(6%) energy=95
t=7665 A0 process critical=thermal(5%) energy=100
t=7745 A1 noop critical=thermal(5%) energy=100
t=7809 A0 deposit critical=thermal(5%) energy=100
t=7971 A1 process critical=power(4%) energy=100
t=8099 A0 process critical=power(4%) energy=100
t=8225 A1 deposit critical=power(3%) energy=100
t=8381 A0 deposit critical=power(2%) energy=100
t=8489 A1 process critical=power(1%) energy=100
t=8584 A0 process critical=power(1%) energy=100
t=8728 A1 deposit critical=power(0%) energy=100
t=8840 A0 deposit critical=power(0%) energy=100
t=8870 A1 process critical=power(0%) energy=100
