## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k48/s30_a1 controller=heuristic condition=heuristic_L0_k48 config=level0_1x arm=k48 K=48 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=55.17 cv=0.70 dispatches=327 log_steps=283 deposits(bin)=85
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=5295 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=12 B=16 (OBS t=2055) I=100.0
t=3600 20% T=21 P=27 B=14 (OBS t=3506) I=100.0
t=5400 30% T=13 P=15 B=26 (OBS t=5566) I=100.0
t=7200 40% T=17 P=6 B=24 (OBS t=7013) I=100.0
t=9000 50% T=9 P=17 B=20 (OBS t=9042) I=100.0
t=10800 60% T=11 P=5 B=17 (OBS t=11016) I=100.0
t=12600 70% T=6 P=16 B=14 (OBS t=12522) I=100.0
t=14400 80% T=9 P=3 B=11 (OBS t=14561) I=100.0
t=16200 90% T=6 P=5 B=8 (OBS t=16016) I=98.1
t=18000 100% T=3 P=1 B=5 (OBS t=18044) I=98.1
t=1 thermal first <= 25% (controller critical= readout)
t=1204 power first <= 25% (controller critical= readout)
t=2394 power first <= 10% (controller critical= readout)
t=3005 biofilter first <= 25% (controller critical= readout)
t=8681 thermal first <= 10% (controller critical= readout)
t=15043 power first <= 0% (controller critical= readout)
t=15123 integrity first < 100 (99.90)
t=15141 integrity floor 98.10
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1740 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 605t in 4 spans
t=1740-3327 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 633t in 5 spans
t=3327-5286 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 850t in 5 spans (long: t=4790-5060)
t=5286-6728 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 646t in 4 spans
t=6728-8518 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 774t in 5 spans (long: t=8036-8306)
t=8518-10049 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 742t in 5 spans
t=10049-11622 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 617t in 5 spans
t=11622-13331 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 807t in 5 spans (long: t=12710-13009)
t=13331-14815 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 552t in 5 spans
t=14815-16397 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 419t in 4 spans
t=16397-18000 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 609t in 4 spans
t=0-18000 A0 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'T': 24, 'P': 16, 'B/T': 4} mean_cycle=1634t idle=7254t (40.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 11, 'process': 44, 'deposit': 44}
t=50-1801 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 683t in 5 spans
t=1801-3440 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 576t in 5 spans
t=3440-5423 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 859t in 5 spans
t=5423-6778 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 645t in 5 spans
t=6778-8584 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 809t in 5 spans
t=8584-10105 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 677t in 5 spans
t=10105-11758 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 721t in 5 spans
t=11758-12607 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 293t in 2 spans
t=12607-14144 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 551t in 5 spans
t=14144-15761 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 647t in 5 spans
t=15761-17270 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 544t in 5 spans
t=17270-18000 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 ?t
t=0-18000 A1 SUMMARY cycles=12 gathers/trip={1: 1, 4: 11} zone_lanes={'T': 21, 'P': 20, 'B/T': 4} mean_cycle=1496t idle=7035t (39.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 45, 'noop': 11, 'process': 41, 'deposit': 41}

## E. EVENT LOG
t=0 E.1 warn: 5 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=15043 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z0 noop
t=15123-15141 E.3 integrity 100.0->98.1 (declining)
t=18000 E.4 end of metrics log outcome=win
t=17452-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17452 A0 process critical=thermal(3%) energy=100
t=17553 A1 gather critical=thermal(2%) energy=100
t=17591 A0 deposit critical=thermal(2%) energy=100
t=17646 A1 gather critical=thermal(3%) energy=99
t=17715 A0 process critical=thermal(3%) energy=100
t=17771 A1 gather critical=thermal(2%) energy=98
t=17833 A0 deposit critical=thermal(2%) energy=100
t=17905 A1 gather critical=power(2%) energy=97
t=17918 A0 process critical=power(2%) energy=100
t=17986 A0 deposit critical=power(2%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:14 A1:14
t=1800-3600 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=19 | per-agent A0:13 A1:13
t=5400-7200 log_steps=31 {'gather': 13, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=26 | per-agent A0:16 A1:15
t=7200-9000 log_steps=29 {'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=24 | per-agent A0:14 A1:15
t=9000-10800 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=21 | per-agent A0:13 A1:13
t=10800-12600 log_steps=29 {'noop': 4, 'process': 10, 'deposit': 10, 'gather': 5} bin_action_starts=20 | per-agent A0:16 A1:13
t=12600-14400 log_steps=30 {'process': 9, 'gather': 10, 'deposit': 9, 'noop': 2} bin_action_starts=23 | per-agent A0:15 A1:15
t=14400-16200 log_steps=27 {'process': 8, 'gather': 9, 'deposit': 8, 'noop': 2} bin_action_starts=21 | per-agent A0:13 A1:14
t=16200-18000 log_steps=31 {'process': 10, 'gather': 9, 'deposit': 10, 'noop': 2} bin_action_starts=24 | per-agent A0:17 A1:14
t=0-18000 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1 6000:1 8000:1 9000:1 11000:3 13000:1 16000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 3/89

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=30 A1 move_to critical=thermal(20%) energy=100
t=210 A0 gather critical=thermal(19%) energy=100
t=263 A1 gather critical=thermal(19%) energy=100
t=329 A0 gather critical=thermal(19%) energy=99
t=350 A1 gather critical=thermal(19%) energy=99
t=419 A0 gather critical=thermal(18%) energy=98
t=494 A1 gather critical=thermal(18%) energy=98
t=540 A0 gather critical=thermal(18%) energy=97
t=663 A1 gather critical=thermal(18%) energy=97
t=973 A0 noop critical=thermal(16%) energy=100
t=978 A1 noop critical=thermal(16%) energy=94
t=995 A0 process critical=thermal(16%) energy=100
t=1077 A1 process critical=thermal(16%) energy=100
t=1119 A0 deposit critical=thermal(16%) energy=100
t=1158 A1 deposit critical=thermal(18%) energy=100
t=1204 A0 process critical=power(18%) energy=100
t=1295 A1 process critical=power(17%) energy=100
t=1349 A0 deposit critical=power(17%) energy=100
t=1378 A1 deposit critical=power(17%) energy=100
t=1390 A0 process critical=power(16%) energy=100
t=1405 A1 process critical=power(16%) energy=100
t=1439 A0 deposit critical=power(16%) energy=100
t=1454 A1 deposit critical=power(16%) energy=100
t=1463 A0 process critical=power(16%) energy=100
t=1532 A1 process critical=power(16%) energy=100
t=1598 A0 deposit critical=power(15%) energy=100
t=1630 A1 deposit critical=power(15%) energy=100
t=1937 A0 gather critical=power(13%) energy=100
t=1969 A0 gather critical=power(13%) energy=100
t=2055 A1 gather critical=power(12%) energy=100
t=2069 A0 gather critical=power(12%) energy=99
t=2138 A1 gather critical=power(12%) energy=100
t=2177 A0 gather critical=power(12%) energy=99
t=2253 A1 gather critical=power(11%) energy=99
t=2394 A1 gather critical=power(10%) energy=99
t=2554 A0 noop critical=power(9%) energy=92
t=2653 A0 process critical=power(9%) energy=100
t=2724 A1 noop critical=power(8%) energy=99
t=2798 A0 deposit critical=power(8%) energy=100
t=2837 A1 process critical=power(11%) energy=100
t=2838 A0 process critical=power(11%) energy=100
t=2891 A1 deposit critical=power(10%) energy=100
t=2939 A0 deposit critical=power(13%) energy=100
t=3005 A1 process critical=biofilter(15%) energy=100
t=3041 A0 process critical=biofilter(15%) energy=100
t=3055 A1 deposit critical=biofilter(15%) energy=100
t=3085 A1 process critical=biofilter(15%) energy=100
t=3092 A0 deposit critical=biofilter(15%) energy=100
t=3115 A0 process critical=biofilter(15%) energy=100
t=3161 A1 deposit critical=biofilter(15%) energy=100
t=3212 A0 deposit critical=biofilter(14%) energy=100
t=3276 A1 process critical=biofilter(14%) energy=100
t=3374 A1 deposit critical=biofilter(14%) energy=100
t=3626 A0 gather critical=biofilter(14%) energy=100
t=3681 A0 gather critical=biofilter(14%) energy=99
t=3707 A1 gather critical=biofilter(14%) energy=100
t=3717 A0 gather critical=biofilter(14%) energy=99
t=3761 A1 gather critical=biofilter(14%) energy=99
t=3837 A0 gather critical=biofilter(13%) energy=98
t=3877 A1 gather critical=biofilter(13%) energy=99
t=3990 A1 gather critical=biofilter(13%) energy=98
t=4296 A0 noop critical=biofilter(13%) energy=96
t=4368 A0 process critical=biofilter(12%) energy=100
t=4424 A1 noop critical=biofilter(12%) energy=93
t=4439 A0 deposit critical=biofilter(12%) energy=100
t=4512 A1 process critical=biofilter(14%) energy=100
t=4566 A0 process critical=biofilter(14%) energy=100
t=4659 A1 deposit critical=biofilter(14%) energy=100
t=4709 A0 deposit critical=biofilter(16%) energy=100
t=4710 A1 process critical=thermal(16%) energy=100
t=4759 A0 process critical=thermal(16%) energy=100
t=4803 A1 deposit critical=thermal(16%) energy=100
t=4895 A0 deposit critical=thermal(16%) energy=100
t=4974 A1 process critical=thermal(15%) energy=100
t=5059 A0 process critical=thermal(15%) energy=100
t=5100 A1 deposit critical=thermal(15%) energy=100
t=5154 A0 deposit critical=thermal(15%) energy=100
t=5241 A1 process critical=thermal(14%) energy=100
t=5325 A1 deposit critical=thermal(14%) energy=100
t=5438 A0 gather critical=thermal(14%) energy=100
t=5488 A0 gather critical=thermal(13%) energy=99
t=5566 A1 gather critical=thermal(13%) energy=100
t=5584 A0 gather critical=thermal(13%) energy=98
t=5660 A1 gather critical=thermal(13%) energy=99
t=5711 A0 gather critical=thermal(13%) energy=97
t=5718 A1 gather critical=thermal(13%) energy=98
t=5741 A1 gather critical=thermal(12%) energy=97
t=5935 A0 noop critical=thermal(12%) energy=92
t=5942 A0 process critical=thermal(12%) energy=93
t=5993 A1 noop critical=thermal(12%) energy=94
t=6028 A0 deposit critical=thermal(11%) energy=100
t=6069 A1 process critical=power(12%) energy=100
t=6118 A0 process critical=power(11%) energy=100
t=6194 A1 deposit critical=power(11%) energy=100
t=6255 A0 deposit critical=power(11%) energy=100
t=6313 A1 process critical=power(10%) energy=100
t=6360 A0 process critical=power(10%) energy=100
t=6397 A1 deposit critical=power(10%) energy=100
t=6456 A0 deposit critical=power(9%) energy=100
t=6513 A1 process critical=power(9%) energy=100
t=6556 A0 process critical=power(9%) energy=100
t=6603 A1 deposit critical=power(8%) energy=100
t=6639 A0 deposit critical=power(8%) energy=100
t=6658 A1 process critical=power(8%) energy=100
t=6715 A1 deposit critical=power(8%) energy=100
t=6951 A0 gather critical=power(6%) energy=100
t=7013 A1 gather critical=power(6%) energy=100
t=7051 A0 gather critical=power(6%) energy=100
t=7068 A1 gather critical=power(6%) energy=100
t=7133 A0 gather critical=power(5%) energy=99
t=7201 A1 gather critical=power(5%) energy=99
t=7235 A0 gather critical=power(5%) energy=99
t=7273 A1 gather critical=power(4%) energy=99
t=7604 A0 noop critical=power(2%) energy=100
t=7635 A1 noop critical=power(2%) energy=99
t=7693 A0 process critical=power(2%) energy=100
t=7760 A1 process critical=power(1%) energy=100
t=7767 A0 deposit critical=power(1%) energy=100
t=7817 A0 process critical=power(4%) energy=100
t=7853 A1 deposit critical=power(4%) energy=100
t=7899 A0 deposit critical=power(6%) energy=100
t=7958 A1 process critical=power(9%) energy=100
t=8005 A0 process critical=power(9%) energy=100
t=8026 A1 deposit critical=power(9%) energy=100
t=8121 A1 process critical=power(11%) energy=100
t=8200 A0 deposit critical=power(11%) energy=100
t=8254 A1 deposit critical=thermal(12%) energy=100
t=8305 A0 process critical=thermal(12%) energy=100
t=8374 A1 process critical=thermal(12%) energy=100
t=8407 A0 deposit critical=thermal(11%) energy=100
t=8475 A1 deposit critical=thermal(11%) energy=100
t=8681 A0 gather critical=thermal(10%) energy=100
t=8724 A0 gather critical=thermal(10%) energy=99
t=8776 A1 gather critical=thermal(10%) energy=100
t=8802 A0 gather critical=thermal(10%) energy=98
t=8829 A1 gather critical=thermal(10%) energy=99
t=8875 A0 gather critical=thermal(10%) energy=97
t=8930 A1 gather critical=thermal(10%) energy=98
t=8991 A1 gather critical=thermal(9%) energy=97
t=9167 A0 noop critical=thermal(9%) energy=93
t=9214 A0 process critical=thermal(8%) energy=100
t=9288 A1 noop critical=thermal(8%) energy=98
t=9357 A0 deposit critical=thermal(8%) energy=100
t=9398 A1 process critical=thermal(10%) energy=100
t=9478 A0 process critical=thermal(9%) energy=100
t=9518 A1 deposit critical=thermal(9%) energy=100
t=9545 A0 deposit critical=thermal(10%) energy=100
t=9570 A1 process critical=thermal(11%) energy=100
t=9613 A0 process critical=thermal(11%) energy=100
t=9706 A1 deposit critical=thermal(11%) energy=100
t=9767 A0 deposit critical=thermal(11%) energy=100
t=9768 A1 process critical=thermal(12%) energy=100
t=9807 A0 process critical=thermal(12%) energy=100
t=9833 A1 deposit critical=thermal(12%) energy=100
t=9855 A1 process critical=power(12%) energy=100
t=9929 A0 deposit critical=power(12%) energy=100
t=9999 A1 deposit critical=power(12%) energy=100
t=10282 A0 gather critical=power(10%) energy=100
t=10345 A1 gather critical=power(9%) energy=100
t=10382 A0 gather critical=power(9%) energy=100
t=10436 A1 gather critical=power(9%) energy=100
t=10439 A0 gather critical=power(9%) energy=99
t=10467 A1 gather critical=power(9%) energy=99
t=10524 A0 gather critical=power(8%) energy=99
t=10568 A1 gather critical=power(8%) energy=99
t=10865 A0 noop critical=power(6%) energy=97
t=10897 A1 noop critical=power(6%) energy=98
t=10901 A0 process critical=power(6%) energy=100
t=10972 A1 process critical=power(6%) energy=100
t=11016 A0 deposit critical=power(5%) energy=100
t=11066 A1 deposit critical=power(8%) energy=100
t=11132 A0 process critical=thermal(10%) energy=100
t=11215 A1 process critical=thermal(10%) energy=100
t=11268 A0 deposit critical=power(10%) energy=100
t=11333 A1 deposit critical=thermal(10%) energy=100
t=11403 A0 process critical=thermal(9%) energy=100
t=11476 A1 process critical=thermal(9%) energy=100
t=11496 A0 deposit critical=thermal(9%) energy=100
t=11516 A0 process critical=thermal(9%) energy=100
t=11534 A1 deposit critical=thermal(9%) energy=100
t=11547 A1 process critical=thermal(9%) energy=100
t=11567 A0 deposit critical=thermal(9%) energy=100
t=11639 A1 deposit critical=thermal(8%) energy=100
t=11810 A0 gather critical=thermal(8%) energy=100
t=11880 A0 gather critical=thermal(7%) energy=99
t=11947 A1 gather critical=thermal(7%) energy=100
t=12028 A0 gather critical=thermal(7%) energy=98
t=12092 A0 gather critical=thermal(7%) energy=97
t=12264 A1 noop critical=thermal(6%) energy=96
t=12326 A1 process critical=thermal(6%) energy=100
t=12384 A0 noop critical=thermal(6%) energy=98
t=12431 A1 deposit critical=thermal(5%) energy=100
t=12522 A0 process critical=thermal(6%) energy=100
t=12595 A0 deposit critical=thermal(6%) energy=100
t=12679 A0 process critical=thermal(7%) energy=100
t=12777 A1 gather critical=thermal(7%) energy=100
t=12902 A0 deposit critical=thermal(7%) energy=100
t=12929 A1 gather critical=thermal(8%) energy=99
t=13008 A0 process critical=thermal(7%) energy=100
t=13060 A1 gather critical=thermal(7%) energy=98
t=13091 A0 deposit critical=thermal(7%) energy=100
t=13168 A1 gather critical=thermal(8%) energy=97
t=13199 A0 process critical=thermal(8%) energy=100
t=13265 A0 deposit critical=thermal(7%) energy=100
t=13453 A1 noop critical=thermal(8%) energy=93
t=13522 A1 process critical=thermal(7%) energy=100
t=13547 A0 gather critical=thermal(7%) energy=100
t=13587 A1 deposit critical=thermal(7%) energy=100
t=13631 A0 gather critical=thermal(8%) energy=99
t=13663 A1 process critical=thermal(8%) energy=100
t=13713 A0 gather critical=thermal(8%) energy=98
t=13754 A1 deposit critical=thermal(7%) energy=100
t=13825 A0 gather critical=power(8%) energy=97
t=13852 A1 process critical=power(8%) energy=100
t=13945 A1 deposit critical=power(7%) energy=100
t=13981 A1 process critical=power(7%) energy=100
t=14066 A1 deposit critical=power(6%) energy=100
t=14123 A0 noop critical=power(6%) energy=94
t=14183 A0 process critical=power(6%) energy=100
t=14235 A0 deposit critical=power(5%) energy=100
t=14273 A0 process critical=power(5%) energy=100
t=14316 A1 gather critical=power(5%) energy=100
t=14347 A0 deposit critical=power(5%) energy=100
t=14376 A1 gather critical=power(5%) energy=100
t=14434 A0 process critical=power(4%) energy=100
t=14493 A1 gather critical=power(4%) energy=99
t=14561 A0 deposit critical=power(3%) energy=100
t=14609 A1 gather critical=power(3%) energy=99
t=14634 A0 process critical=power(3%) energy=100
t=14754 A0 deposit critical=power(2%) energy=100
t=14974 A1 noop critical=power(1%) energy=97
t=15043 A1 process critical=power(0%) energy=100
t=15093 A0 gather critical=power(0%) energy=100
t=15141 A1 deposit critical=power(0%) energy=100
t=15203 A0 gather critical=power(3%) energy=100
t=15242 A1 process critical=power(2%) energy=100
t=15295 A0 gather critical=power(2%) energy=99
t=15353 A1 deposit critical=power(2%) energy=100
t=15417 A0 gather critical=power(4%) energy=99
t=15457 A1 process critical=power(4%) energy=100
t=15555 A1 deposit critical=power(3%) energy=100
t=15630 A1 process critical=power(6%) energy=100
t=15670 A1 deposit critical=power(6%) energy=100
t=15832 A0 noop critical=power(6%) energy=100
t=15924 A0 process critical=power(5%) energy=100
t=15978 A1 gather critical=power(5%) energy=100
t=16016 A0 deposit critical=power(5%) energy=100
t=16072 A1 gather critical=power(5%) energy=100
t=16087 A0 process critical=power(5%) energy=100
t=16169 A1 gather critical=power(5%) energy=99
t=16176 A0 deposit critical=power(5%) energy=100
t=16237 A0 process critical=thermal(5%) energy=100
t=16245 A1 gather critical=thermal(5%) energy=99
t=16270 A0 deposit critical=thermal(5%) energy=100
t=16341 A0 process critical=thermal(5%) energy=100
t=16376 A0 deposit critical=thermal(5%) energy=100
t=16586 A1 noop critical=thermal(4%) energy=95
t=16606 A0 gather critical=thermal(4%) energy=100
t=16635 A1 process critical=thermal(4%) energy=100
t=16694 A0 gather critical=thermal(3%) energy=99
t=16740 A1 deposit critical=thermal(3%) energy=100
t=16771 A0 gather critical=thermal(3%) energy=98
t=16821 A1 process critical=thermal(3%) energy=100
t=16848 A0 gather critical=thermal(3%) energy=97
t=16904 A1 deposit critical=thermal(3%) energy=100
t=16980 A1 process critical=thermal(2%) energy=100
t=17051 A1 deposit critical=thermal(2%) energy=100
t=17101 A1 process critical=thermal(2%) energy=100
t=17146 A1 deposit critical=thermal(2%) energy=100
t=17219 A0 noop critical=thermal(1%) energy=100
t=17321 A0 process critical=thermal(1%) energy=100
t=17380 A0 deposit critical=thermal(1%) energy=100
t=17452 A0 process critical=thermal(3%) energy=100
t=17553 A1 gather critical=thermal(2%) energy=100
t=17591 A0 deposit critical=thermal(2%) energy=100
t=17646 A1 gather critical=thermal(3%) energy=99
t=17715 A0 process critical=thermal(3%) energy=100
t=17771 A1 gather critical=thermal(2%) energy=98
t=17833 A0 deposit critical=thermal(2%) energy=100
t=17905 A1 gather critical=power(2%) energy=97
t=17918 A0 process critical=power(2%) energy=100
t=17986 A0 deposit critical=power(2%) energy=100
