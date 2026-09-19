## H. HEADER
t=0-15309 unit_id=econ-screen-v1/heuristic_E133B50_k28/s13_a1 controller=heuristic condition=heuristic_E133B50_k28 config=econ_m133_b50_1x arm=k28 K=28 jitter_cv=0.5 seed=13
t=0-15309 outcome=loss survival=15309/18000 realized_gap=37.39 cv=0.97 dispatches=410 log_steps=356 deposits(bin)=106
t=0-15309 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-15309 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-15309 digest_version=1.1 est_tokens=6435 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=18 B=15 (OBS t=2000) I=100.0
t=3600 20% T=16 P=20 B=16 (OBS t=3517) I=100.0
t=5400 30% T=15 P=4 B=23 (OBS t=5520) I=100.0
t=7200 40% T=14 P=16 B=20 (OBS t=7001) I=100.0
t=9000 50% T=11 P=16 B=15 (OBS t=9017) I=100.0
t=10800 60% T=12 P=7 B=11 (OBS t=11015) I=100.0
t=12600 70% T=4 P=7 B=7 (OBS t=12535) I=100.0
t=14400 80% T=3 P=5 B=3 (OBS t=14521) I=51.6
t=1503 power first <= 25% (controller critical= readout)
t=3266 biofilter first <= 25% (controller critical= readout)
t=4343 thermal first <= 25% (controller critical= readout)
t=5474 power first <= 10% (controller critical= readout)
t=12402 thermal first <= 10% (controller critical= readout)
t=13395 power first <= 0% (controller critical= readout)
t=14039 biofilter first <= 10% (controller critical= readout)
t=15283 thermal first <= 0% (controller critical= readout)
t=13415 integrity first < 100 (99.90)
t=15309 integrity floor 0.00
t=15309 DEATH killing lane (last critical readout): thermal (0% at t=15293)

## T. TRIP/CYCLE TABLE
t=21-1095 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 323t in 4 spans
t=1095-2315 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 452t in 5 spans
t=2315-3783 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 377t in 5 spans
t=3783-4857 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 374t in 5 spans
t=4857-5883 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 244t in 3 spans
t=5883-6941 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 335t in 5 spans
t=6941-8011 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 356t in 5 spans
t=8011-9095 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 245t in 5 spans
t=9095-10105 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 334t in 4 spans
t=10105-11068 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 319t in 5 spans
t=11068-12089 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 203t in 4 spans
t=12089-12983 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 279t in 5 spans
t=12983-14202 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 246t in 4 spans
t=14202-15311 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | deposit x1 | idle 99t in 2 spans
t=0-15309 A0 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'T': 24, 'P': 24, 'B/T': 8} mean_cycle=1092t idle=4186t (27.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 56, 'noop': 14, 'process': 54, 'deposit': 53}
t=48-1149 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 364t in 5 spans
t=1149-2367 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 421t in 5 spans
t=2367-3859 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 406t in 5 spans
t=3859-4980 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 386t in 5 spans
t=4980-6143 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 406t in 5 spans
t=6143-7244 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 417t in 5 spans
t=7244-8396 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 382t in 5 spans
t=8396-9288 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 255t in 5 spans
t=9288-10289 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 284t in 4 spans
t=10289-11347 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 323t in 5 spans
t=11347-12261 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 213t in 4 spans
t=12261-13059 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 201t in 4 spans
t=13059-14252 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 305t in 5 spans
t=14252-15311 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | deposit x1 | idle 121t in 2 spans
t=0-15309 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'T': 24, 'P': 24, 'B/T': 8} mean_cycle=1090t idle=4512t (29.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 56, 'noop': 14, 'process': 54, 'deposit': 53}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=13395 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=13415-13898 E.3 integrity 100.0->51.6 (declining)
t=15118-15309 E.4 integrity 51.6->0.0 (declining)
t=15283 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 process, A1 Z0 noop
t=15311 E.6 end of metrics log outcome=loss
t=14521-15309 TERMINAL SEGMENT (last 15 logged steps):
t=14521 A1 gather critical=biofilter(5%) energy=100
t=14543 A0 gather critical=biofilter(5%) energy=99
t=14564 A1 gather critical=biofilter(5%) energy=99
t=14599 A0 gather critical=biofilter(5%) energy=99
t=14635 A1 gather critical=biofilter(5%) energy=99
t=14639 A0 gather critical=biofilter(5%) energy=98
t=14663 A1 gather critical=biofilter(5%) energy=98
t=15049 A0 noop critical=power(1%) energy=92
t=15054 A1 noop critical=power(1%) energy=92
t=15080 A0 process critical=power(1%) energy=97
t=15130 A1 process critical=power(0%) energy=100
t=15148 A0 deposit critical=power(0%) energy=100
t=15178 A0 process critical=power(0%) energy=100
t=15283 A1 deposit critical=thermal(0%) energy=100
t=15293 A1 process critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=38 {'move_to': 2, 'gather': 16, 'noop': 3, 'process': 9, 'deposit': 8} bin_action_starts=33 | per-agent A0:20 A1:18
t=1800-3600 log_steps=36 {'noop': 3, 'deposit': 12, 'process': 13, 'gather': 8} bin_action_starts=25 | per-agent A0:17 A1:19
t=3600-5400 log_steps=40 {'deposit': 12, 'process': 10, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:20 A1:20
t=5400-7200 log_steps=46 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 10} bin_action_starts=31 | per-agent A0:24 A1:22
t=7200-9000 log_steps=43 {'gather': 14, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=34 | per-agent A0:23 A1:20
t=9000-10800 log_steps=45 {'process': 13, 'deposit': 13, 'gather': 16, 'noop': 3} bin_action_starts=37 | per-agent A0:22 A1:23
t=10800-12600 log_steps=49 {'deposit': 15, 'process': 14, 'noop': 4, 'gather': 16} bin_action_starts=38 | per-agent A0:23 A1:26
t=12600-14400 log_steps=43 {'process': 16, 'deposit': 16, 'noop': 3, 'gather': 8} bin_action_starts=30 | per-agent A0:21 A1:22
t=14400-16200 log_steps=16 {'gather': 8, 'noop': 2, 'process': 4, 'deposit': 2} bin_action_starts=14 | per-agent A0:8 A1:8
t=0-15309 critical-lane priority flips per 1000 ticks: 0:2 1000:1 3000:1 4000:1 5000:1 7000:1 8000:1 9000:1 11000:1 12000:1 14000:1 15000:2
t=0-15309 gathers in a zone not serving the critical lane at dispatch: 7/112

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=28 A1 move_to critical=thermal(40%) energy=100
t=166 A0 gather critical=thermal(38%) energy=100
t=200 A1 gather critical=thermal(38%) energy=100
t=236 A0 gather critical=thermal(38%) energy=99
t=263 A1 gather critical=thermal(37%) energy=99
t=284 A0 gather critical=thermal(37%) energy=98
t=302 A1 gather critical=thermal(37%) energy=98
t=328 A0 gather critical=thermal(37%) energy=97
t=352 A1 gather critical=thermal(36%) energy=97
t=608 A0 noop critical=thermal(34%) energy=93
t=645 A1 noop critical=thermal(34%) energy=93
t=649 A0 process critical=thermal(34%) energy=99
t=688 A1 process critical=thermal(33%) energy=99
t=695 A0 deposit critical=thermal(33%) energy=100
t=747 A0 process critical=thermal(37%) energy=100
t=767 A1 deposit critical=thermal(36%) energy=100
t=794 A1 process critical=biofilter(36%) energy=100
t=849 A0 deposit critical=power(36%) energy=100
t=854 A1 deposit critical=power(36%) energy=100
t=884 A0 process critical=power(36%) energy=100
t=898 A1 process critical=power(35%) energy=100
t=920 A0 deposit critical=power(35%) energy=100
t=938 A0 process critical=power(35%) energy=100
t=977 A1 deposit critical=power(34%) energy=100
t=1002 A0 deposit critical=power(34%) energy=100
t=1036 A1 process critical=power(33%) energy=100
t=1080 A1 deposit critical=power(32%) energy=100
t=1267 A0 gather critical=power(29%) energy=100
t=1287 A0 gather critical=power(29%) energy=100
t=1318 A0 gather critical=power(28%) energy=99
t=1351 A1 gather critical=power(28%) energy=100
t=1395 A0 gather critical=power(27%) energy=99
t=1423 A1 gather critical=power(27%) energy=100
t=1484 A1 gather critical=power(26%) energy=99
t=1503 A1 gather critical=power(25%) energy=99
t=1723 A0 noop critical=power(22%) energy=95
t=1769 A0 process critical=power(21%) energy=100
t=1806 A1 noop critical=power(20%) energy=96
t=1847 A0 deposit critical=power(20%) energy=100
t=1871 A1 process critical=power(25%) energy=100
t=1893 A0 process critical=power(25%) energy=100
t=1929 A1 deposit critical=power(24%) energy=100
t=1959 A0 deposit critical=power(30%) energy=100
t=1996 A1 process critical=biofilter(31%) energy=100
t=1999 A0 process critical=biofilter(31%) energy=100
t=2044 A1 deposit critical=biofilter(31%) energy=100
t=2048 A0 deposit critical=biofilter(31%) energy=100
t=2091 A1 process critical=biofilter(30%) energy=100
t=2138 A0 process critical=biofilter(30%) energy=100
t=2149 A1 deposit critical=biofilter(30%) energy=100
t=2185 A1 process critical=biofilter(30%) energy=100
t=2239 A0 deposit critical=biofilter(30%) energy=100
t=2251 A1 deposit critical=biofilter(30%) energy=100
t=2597 A0 gather critical=biofilter(28%) energy=100
t=2619 A1 gather critical=biofilter(28%) energy=100
t=2657 A0 gather critical=biofilter(28%) energy=99
t=2696 A1 gather critical=biofilter(28%) energy=99
t=2742 A0 gather critical=biofilter(27%) energy=99
t=2778 A1 gather critical=biofilter(27%) energy=99
t=2812 A0 gather critical=biofilter(27%) energy=98
t=2858 A1 gather critical=biofilter(27%) energy=98
t=3266 A0 noop critical=biofilter(25%) energy=94
t=3313 A1 noop critical=biofilter(25%) energy=99
t=3355 A0 process critical=biofilter(25%) energy=100
t=3390 A1 process critical=biofilter(24%) energy=100
t=3400 A0 deposit critical=biofilter(24%) energy=100
t=3448 A0 process critical=biofilter(28%) energy=100
t=3489 A1 deposit critical=biofilter(28%) energy=100
t=3517 A0 deposit critical=biofilter(32%) energy=100
t=3518 A1 process critical=thermal(33%) energy=100
t=3547 A0 process critical=thermal(33%) energy=100
t=3559 A1 deposit critical=thermal(32%) energy=100
t=3585 A1 process critical=thermal(32%) energy=100
t=3607 A0 deposit critical=thermal(32%) energy=100
t=3625 A0 process critical=thermal(32%) energy=100
t=3669 A1 deposit critical=thermal(31%) energy=100
t=3700 A0 deposit critical=thermal(31%) energy=100
t=3747 A1 process critical=thermal(31%) energy=100
t=3790 A1 deposit critical=thermal(30%) energy=100
t=3930 A0 gather critical=thermal(29%) energy=100
t=3958 A0 gather critical=thermal(28%) energy=99
t=3998 A0 gather critical=thermal(28%) energy=98
t=4030 A1 gather critical=thermal(28%) energy=100
t=4070 A0 gather critical=thermal(27%) energy=97
t=4112 A1 gather critical=thermal(27%) energy=99
t=4191 A1 gather critical=thermal(26%) energy=98
t=4231 A1 gather critical=thermal(26%) energy=97
t=4343 A0 noop critical=thermal(25%) energy=91
t=4373 A0 process critical=thermal(24%) energy=95
t=4433 A0 deposit critical=thermal(24%) energy=100
t=4454 A1 noop critical=power(25%) energy=90
t=4485 A0 process critical=power(24%) energy=100
t=4517 A1 process critical=power(24%) energy=100
t=4540 A0 deposit critical=power(24%) energy=100
t=4572 A0 process critical=power(23%) energy=100
t=4591 A1 deposit critical=power(23%) energy=100
t=4614 A1 process critical=power(22%) energy=100
t=4655 A0 deposit critical=power(22%) energy=100
t=4690 A1 deposit critical=power(21%) energy=100
t=4720 A0 process critical=power(21%) energy=100
t=4738 A1 process critical=power(20%) energy=100
t=4778 A0 deposit critical=power(20%) energy=100
t=4836 A1 deposit critical=power(19%) energy=100
t=4882 A1 process critical=power(18%) energy=100
t=4915 A1 deposit critical=power(17%) energy=100
t=5076 A0 gather critical=power(15%) energy=100
t=5097 A0 gather critical=power(14%) energy=100
t=5123 A0 gather critical=power(14%) energy=99
t=5162 A1 gather critical=power(13%) energy=100
t=5190 A0 gather critical=power(13%) energy=99
t=5223 A1 gather critical=power(12%) energy=100
t=5260 A1 gather critical=power(12%) energy=99
t=5290 A1 gather critical=power(11%) energy=99
t=5474 A0 noop critical=power(8%) energy=91
t=5485 A0 process critical=power(8%) energy=92
t=5520 A0 deposit critical=power(7%) energy=97
t=5529 A0 process critical=power(13%) energy=98
t=5573 A0 deposit critical=power(13%) energy=100
t=5597 A1 noop critical=power(18%) energy=93
t=5636 A0 process critical=power(18%) energy=100
t=5677 A1 process critical=power(17%) energy=100
t=5712 A0 deposit critical=power(16%) energy=100
t=5724 A1 deposit critical=power(22%) energy=100
t=5741 A0 process critical=power(28%) energy=100
t=5803 A1 process critical=power(27%) energy=100
t=5829 A0 deposit critical=power(26%) energy=100
t=5894 A1 deposit critical=thermal(27%) energy=100
t=5923 A1 process critical=thermal(27%) energy=100
t=5971 A1 deposit critical=thermal(26%) energy=100
t=5993 A1 process critical=thermal(26%) energy=100
t=6047 A0 gather critical=thermal(26%) energy=100
t=6075 A1 deposit critical=thermal(25%) energy=100
t=6086 A0 gather critical=thermal(25%) energy=99
t=6162 A0 gather critical=thermal(24%) energy=98
t=6193 A0 gather critical=thermal(24%) energy=97
t=6317 A1 gather critical=thermal(23%) energy=100
t=6361 A1 gather critical=thermal(22%) energy=99
t=6389 A1 gather critical=thermal(22%) energy=98
t=6414 A1 gather critical=thermal(22%) energy=97
t=6466 A0 noop critical=thermal(21%) energy=94
t=6521 A0 process critical=thermal(21%) energy=100
t=6560 A0 deposit critical=thermal(20%) energy=100
t=6590 A0 process critical=thermal(22%) energy=100
t=6659 A0 deposit critical=thermal(21%) energy=100
t=6687 A1 noop critical=thermal(23%) energy=90
t=6742 A0 process critical=thermal(23%) energy=100
t=6779 A1 process critical=thermal(22%) energy=100
t=6795 A0 deposit critical=thermal(22%) energy=100
t=6847 A0 process critical=thermal(24%) energy=100
t=6874 A1 deposit critical=thermal(23%) energy=100
t=6891 A1 process critical=thermal(25%) energy=100
t=6920 A0 deposit critical=thermal(25%) energy=100
t=6956 A1 deposit critical=thermal(26%) energy=100
t=6975 A1 process critical=thermal(28%) energy=100
t=7018 A1 deposit critical=thermal(28%) energy=100
t=7057 A1 process critical=thermal(29%) energy=100
t=7092 A0 gather critical=thermal(29%) energy=100
t=7137 A1 deposit critical=thermal(29%) energy=100
t=7190 A0 gather critical=power(28%) energy=99
t=7255 A0 gather critical=power(27%) energy=98
t=7289 A0 gather critical=power(26%) energy=97
t=7445 A1 gather critical=power(24%) energy=100
t=7496 A1 gather critical=power(23%) energy=100
t=7515 A0 noop critical=power(23%) energy=92
t=7531 A1 gather critical=power(22%) energy=99
t=7562 A0 process critical=power(22%) energy=99
t=7589 A1 gather critical=power(22%) energy=99
t=7622 A0 deposit critical=power(21%) energy=100
t=7676 A0 process critical=power(20%) energy=100
t=7741 A0 deposit critical=power(19%) energy=100
t=7774 A0 process critical=power(19%) energy=100
t=7812 A0 deposit critical=power(18%) energy=100
t=7835 A0 process critical=power(18%) energy=100
t=7874 A1 noop critical=power(17%) energy=91
t=7903 A0 deposit critical=power(16%) energy=100
t=7948 A1 process critical=power(16%) energy=100
t=8020 A1 deposit critical=power(14%) energy=100
t=8049 A1 process critical=power(20%) energy=100
t=8093 A1 deposit critical=power(19%) energy=100
t=8125 A1 process critical=power(25%) energy=100
t=8162 A1 deposit critical=power(24%) energy=100
t=8210 A1 process critical=thermal(28%) energy=100
t=8226 A0 gather critical=thermal(28%) energy=100
t=8279 A1 deposit critical=thermal(27%) energy=100
t=8325 A0 gather critical=thermal(27%) energy=100
t=8393 A0 gather critical=thermal(26%) energy=99
t=8431 A0 gather critical=thermal(26%) energy=99
t=8557 A1 gather critical=thermal(24%) energy=100
t=8602 A1 gather critical=thermal(24%) energy=99
t=8626 A1 gather critical=thermal(24%) energy=98
t=8651 A1 gather critical=thermal(23%) energy=97
t=8710 A0 noop critical=thermal(23%) energy=93
t=8748 A0 process critical=thermal(23%) energy=99
t=8801 A0 deposit critical=thermal(22%) energy=100
t=8814 A0 process critical=thermal(22%) energy=100
t=8851 A0 deposit critical=thermal(21%) energy=100
t=8893 A1 noop critical=thermal(21%) energy=95
t=8915 A0 process critical=thermal(21%) energy=100
t=8955 A1 process critical=thermal(20%) energy=100
t=8979 A0 deposit critical=thermal(20%) energy=100
t=8993 A0 process critical=thermal(20%) energy=100
t=8994 A1 deposit critical=thermal(20%) energy=100
t=9017 A1 process critical=thermal(22%) energy=100
t=9033 A0 deposit critical=thermal(22%) energy=100
t=9110 A1 deposit critical=thermal(21%) energy=100
t=9116 A1 process critical=thermal(23%) energy=100
t=9157 A1 deposit critical=thermal(22%) energy=100
t=9194 A1 process critical=thermal(24%) energy=100
t=9242 A0 gather critical=thermal(24%) energy=100
t=9249 A1 deposit critical=thermal(24%) energy=100
t=9305 A0 gather critical=thermal(25%) energy=99
t=9338 A0 gather critical=thermal(25%) energy=98
t=9374 A0 gather critical=thermal(24%) energy=97
t=9429 A1 gather critical=thermal(24%) energy=100
t=9492 A1 gather critical=thermal(23%) energy=99
t=9529 A1 gather critical=thermal(23%) energy=98
t=9588 A1 gather critical=thermal(22%) energy=97
t=9613 A0 noop critical=thermal(22%) energy=91
t=9684 A0 process critical=thermal(21%) energy=100
t=9745 A0 deposit critical=thermal(21%) energy=100
t=9778 A0 process critical=power(22%) energy=100
t=9819 A0 deposit critical=power(21%) energy=100
t=9853 A1 noop critical=power(20%) energy=91
t=9883 A0 process critical=power(20%) energy=100
t=9919 A1 process critical=power(19%) energy=100
t=9969 A0 deposit critical=power(19%) energy=100
t=9999 A1 deposit critical=power(18%) energy=100
t=10037 A0 process critical=power(17%) energy=100
t=10068 A1 process critical=power(17%) energy=100
t=10069 A0 deposit critical=power(17%) energy=100
t=10101 A1 deposit critical=power(16%) energy=100
t=10110 A1 process critical=power(16%) energy=100
t=10167 A1 deposit critical=power(15%) energy=100
t=10189 A1 process critical=power(15%) energy=100
t=10235 A1 deposit critical=power(14%) energy=100
t=10280 A0 gather critical=power(13%) energy=100
t=10306 A0 gather critical=power(13%) energy=100
t=10336 A0 gather critical=power(12%) energy=99
t=10356 A0 gather critical=power(12%) energy=99
t=10470 A1 gather critical=power(10%) energy=100
t=10516 A1 gather critical=power(10%) energy=100
t=10535 A1 gather critical=power(9%) energy=99
t=10559 A1 gather critical=power(9%) energy=99
t=10609 A0 noop critical=power(8%) energy=91
t=10694 A0 process critical=power(7%) energy=100
t=10737 A0 deposit critical=power(6%) energy=100
t=10788 A0 process critical=power(11%) energy=100
t=10826 A0 deposit critical=power(10%) energy=100
t=10852 A0 process critical=power(12%) energy=100
t=10884 A1 noop critical=power(12%) energy=91
t=10903 A0 deposit critical=power(11%) energy=100
t=10929 A1 process critical=power(13%) energy=97
t=10963 A0 process critical=power(12%) energy=100
t=10985 A1 deposit critical=power(12%) energy=100
t=11015 A1 process critical=power(13%) energy=100
t=11038 A0 deposit critical=power(13%) energy=100
t=11057 A1 deposit critical=power(15%) energy=100
t=11096 A1 process critical=power(16%) energy=100
t=11166 A1 deposit critical=power(15%) energy=100
t=11193 A1 process critical=power(16%) energy=100
t=11255 A1 deposit critical=power(15%) energy=100
t=11279 A0 gather critical=power(17%) energy=100
t=11370 A0 gather critical=power(16%) energy=100
t=11404 A0 gather critical=power(15%) energy=99
t=11439 A0 gather critical=power(14%) energy=99
t=11544 A1 gather critical=power(13%) energy=100
t=11572 A1 gather critical=power(12%) energy=100
t=11608 A1 gather critical=power(12%) energy=99
t=11638 A1 gather critical=power(11%) energy=99
t=11723 A0 noop critical=power(10%) energy=94
t=11751 A0 process critical=power(9%) energy=98
t=11799 A0 deposit critical=power(9%) energy=100
t=11809 A0 process critical=power(12%) energy=100
t=11852 A0 deposit critical=power(12%) energy=100
t=11862 A0 process critical=power(13%) energy=100
t=11892 A1 noop critical=power(13%) energy=91
t=11904 A0 deposit critical=power(13%) energy=100
t=11908 A1 process critical=power(15%) energy=93
t=11928 A0 process critical=power(14%) energy=100
t=11946 A1 deposit critical=power(14%) energy=98
t=11965 A1 process critical=thermal(14%) energy=100
t=12018 A0 deposit critical=thermal(14%) energy=100
t=12049 A1 deposit critical=thermal(14%) energy=100
t=12110 A1 process critical=thermal(13%) energy=100
t=12179 A1 deposit critical=thermal(12%) energy=100
t=12185 A1 process critical=thermal(12%) energy=100
t=12228 A1 deposit critical=thermal(12%) energy=100
t=12259 A0 gather critical=thermal(11%) energy=100
t=12290 A0 gather critical=thermal(11%) energy=99
t=12308 A0 gather critical=thermal(11%) energy=98
t=12331 A0 gather critical=thermal(11%) energy=97
t=12402 A1 gather critical=thermal(10%) energy=100
t=12419 A1 gather critical=thermal(10%) energy=99
t=12438 A1 gather critical=thermal(10%) energy=98
t=12463 A1 gather critical=thermal(9%) energy=97
t=12564 A0 noop critical=thermal(8%) energy=92
t=12605 A0 process critical=thermal(8%) energy=98
t=12636 A0 deposit critical=thermal(8%) energy=100
t=12663 A0 process critical=thermal(11%) energy=100
t=12709 A1 noop critical=thermal(11%) energy=93
t=12730 A0 deposit critical=thermal(11%) energy=100
t=12760 A1 process critical=power(11%) energy=100
t=12773 A0 process critical=power(11%) energy=100
t=12797 A1 deposit critical=power(10%) energy=100
t=12823 A1 process critical=power(10%) energy=100
t=12830 A0 deposit critical=power(10%) energy=100
t=12872 A0 process critical=power(9%) energy=100
t=12898 A1 deposit critical=power(8%) energy=100
t=12908 A1 process critical=power(8%) energy=100
t=12933 A0 deposit critical=power(8%) energy=100
t=12986 A1 deposit critical=power(7%) energy=100
t=13000 A1 process critical=power(7%) energy=100
t=13034 A1 deposit critical=power(6%) energy=100
t=13189 A0 gather critical=power(4%) energy=100
t=13249 A1 gather critical=power(3%) energy=100
t=13296 A0 gather critical=power(2%) energy=100
t=13311 A1 gather critical=power(2%) energy=100
t=13331 A0 gather critical=power(1%) energy=99
t=13374 A1 gather critical=power(1%) energy=99
t=13395 A0 gather critical=power(0%) energy=99
t=13418 A1 gather critical=power(0%) energy=99
t=13707 A0 noop critical=power(0%) energy=95
t=13741 A1 noop critical=power(0%) energy=95
t=13776 A0 process critical=power(0%) energy=100
t=13826 A1 process critical=power(0%) energy=100
t=13898 A0 deposit critical=power(0%) energy=100
t=13946 A1 deposit critical=power(5%) energy=100
t=13974 A0 process critical=power(7%) energy=100
t=13999 A1 process critical=power(6%) energy=100
t=14016 A0 deposit critical=power(6%) energy=100
t=14039 A0 process critical=biofilter(7%) energy=100
t=14055 A1 deposit critical=biofilter(7%) energy=100
t=14056 A1 process critical=biofilter(7%) energy=100
t=14076 A0 deposit critical=biofilter(7%) energy=100
t=14090 A0 process critical=biofilter(7%) energy=100
t=14110 A1 deposit critical=biofilter(7%) energy=100
t=14132 A1 process critical=biofilter(7%) energy=100
t=14153 A0 deposit critical=biofilter(7%) energy=100
t=14209 A1 deposit critical=biofilter(7%) energy=100
t=14478 A0 gather critical=biofilter(5%) energy=100
t=14521 A1 gather critical=biofilter(5%) energy=100
t=14543 A0 gather critical=biofilter(5%) energy=99
t=14564 A1 gather critical=biofilter(5%) energy=99
t=14599 A0 gather critical=biofilter(5%) energy=99
t=14635 A1 gather critical=biofilter(5%) energy=99
t=14639 A0 gather critical=biofilter(5%) energy=98
t=14663 A1 gather critical=biofilter(5%) energy=98
t=15049 A0 noop critical=power(1%) energy=92
t=15054 A1 noop critical=power(1%) energy=92
t=15080 A0 process critical=power(1%) energy=97
t=15130 A1 process critical=power(0%) energy=100
t=15148 A0 deposit critical=power(0%) energy=100
t=15178 A0 process critical=power(0%) energy=100
t=15283 A1 deposit critical=thermal(0%) energy=100
t=15293 A1 process critical=thermal(0%) energy=100
