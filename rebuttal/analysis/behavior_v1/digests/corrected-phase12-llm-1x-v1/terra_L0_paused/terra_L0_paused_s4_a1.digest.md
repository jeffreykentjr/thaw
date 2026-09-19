## H. HEADER
t=0-18000 unit_id=corrected-phase12-llm-1x-v1/terra_L0_paused/s4_a1 model=openai.gpt-5.6-terra condition=terra_L0_paused config=level0_1x arm=paused effort=? seed=4
t=0-18000 outcome=win survival=18000/18000 realized_gap=49.22 cv=1.35 turns: decision=1245 dispatch=362 dispatch_all=363 observe=566 clock=314 get_rules=0 no_tool=9 fail=40
t=0-18000 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=18.614 censored=None infra_excluded=False
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 digest_version=1.1 est_tokens=16006 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1745 10% T=17.5/100 P=23.3/100 B=21.0/100 I=100.0
t=3493 20% T=21.9/100 P=18.5/100 B=20.0/100 I=100.0
t=5357 30% T=19.9/100 P=13.1/100 B=18.8/100 I=100.0
t=7136 40% T=19.2/100 P=11.1/100 B=19.7/100 I=100.0
t=8903 50% T=16.6/100 P=6.2/100 B=20.6/100 I=100.0
t=10682 60% T=15.9/100 P=10.3/100 B=17.6/100 I=100.0
t=12470 70% T=18.2/100 P=8.3/100 B=14.5/100 I=100.0
t=14304 80% T=19.4/100 P=9.0/100 B=15.3/100 I=100.0
t=16121 90% T=17.5/100 P=6.9/100 B=14.2/100 I=100.0
t=18000 100% T=16.5/100 P=0.0/100(OFF) B=11.0/100 I=88.6
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=5880 power first < 10% of max (9.84/100)
t=1 biofilter first < 25% of max (20.00/100)
t=17914-18000 power OFFLINE until death/horizon | at onset: 
t=17914 integrity first < 100 (97.20)
t=18000 integrity floor 88.60
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=2-371 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=372-802 A0.C2 Z0>Z3>Z3 ?t | RETARGET t=563>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.1->23.1] | idle 189t in 1 spans | turns: 6 dispatch, 7 observe, 5 clock, 2 fail
t=803-1249 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.3->23.3] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=1250-1679 A0.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.7->23.7] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=1680-2267 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.5->20.5] | idle 269t in 1 spans (long: t=1966-2235) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=2268-2856 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->21.3] | idle 271t in 1 spans (long: t=2553-2824) | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=2857-3492 A0.C7 Z0>Z1 ?t | gather x2 XenofloraSample GeothermalOre xeno/ore | >Z0 ?t | process x2 | deposit x1 biofilter [B 18.0->20.0] deposit x1 thermal [T 18.9->21.9] | idle 269t in 1 spans (long: t=3159-3428) | turns: 8 dispatch, 9 observe, 6 clock, 0 fail
t=3493-4145 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->22.5] | idle 320t in 2 spans (long: t=3844-4113) | turns: 5 dispatch, 20 observe, 3 clock, 0 fail
t=4146-4763 A0.C9 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.8->19.8] | idle 299t in 2 spans (long: t=4432-4700) | turns: 5 dispatch, 20 observe, 3 clock, 0 fail
t=4764-5132 A0.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.8->20.8] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=5133-5720 A0.C11 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.1->20.1] | idle 269t in 1 spans (long: t=5419-5688) | turns: 5 dispatch, 10 observe, 6 clock, 0 fail
t=5721-6143 A0.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->21.0] | idle 214t in 2 spans | turns: 5 dispatch, 8 observe, 6 clock, 0 fail
t=6144-6513 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.6] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=6514-6958 A0.C14 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x1 | deposit x1 power [P 9.2->12.2] | idle 190t in 1 spans | turns: 6 dispatch, 4 observe, 6 clock, 1 fail
t=6959-7329 A0.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->20.5] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=7330-7923 A0.C16 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.3->20.3] | idle 273t in 1 spans (long: t=7616-7889) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=7924-8356 A0.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.6->9.6] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=8357-9324 A0.C18 Z0>Z1>Z3>Z3>Z3 ?t | RETARGET t=8566>Z3,t=8567>Z3,t=8627>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.7->6.7] | idle 457t in 2 spans (long: t=8817-9084) | turns: 8 dispatch, 16 observe, 6 clock, 0 fail
t=9325-9912 A0.C19 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.8->15.8] | idle 269t in 1 spans (long: t=9611-9880) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=9913-10501 A0.C20 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.6->16.6] | idle 269t in 1 spans (long: t=10200-10469) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=10502-10874 A0.C21 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.2->17.2] | idle 160t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=10875-11244 A0.C22 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.8->16.8] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=11245-11674 A0.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.2->10.2] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=11675-12262 A0.C24 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->19.0] | idle 269t in 1 spans (long: t=11961-12230) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=12263-12692 A0.C25 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.0->9.9] | idle 190t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=12693-13327 A0.C26 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 18.1->21.1] deposit x1 biofilter [B 13.0->15.0] | idle 269t in 1 spans (long: t=12994-13263) | turns: 8 dispatch, 10 observe, 8 clock, 0 fail
t=13328-13695 A0.C27 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.6] | idle 159t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=13696-14125 A0.C28 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.1->10.1] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=14126-14497 A0.C29 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->19.6] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=14498-14887 A0.C30 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->19.2] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=14888-15482 A0.C31 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->19.9] | idle 275t in 1 spans (long: t=15175-15450) | turns: 5 dispatch, 11 observe, 5 clock, 0 fail
t=15483-15912 A0.C32 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.1->8.1] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=15913-16342 A0.C33 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.5->6.5] | idle 190t in 1 spans | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=16343-16772 A0.C34 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.9->4.9] | idle 190t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=16773-17359 A0.C35 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.9->18.9] | idle 269t in 1 spans (long: t=17058-17327) | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=17360-18000 A0.C36 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | idle 266t in 1 spans (long: t=17648-17914) | turns: 5 dispatch, 17 observe, 5 clock, 0 fail
t=0-18000 A0 SUMMARY cycles=36 slots/trip={1: 33, 2: 3} lane_mix={'thermal': 20, 'power': 12, 'biofilter': 6, '?': 1} mean_cycle=499t idle=8055t (44.8% of survival; threshold 25t of loop 500t) turns={'observe': 288, 'move_to': 78, 'wait_for': 101, 'gather': 40, 'process': 38, 'advance_ticks': 61, 'deposit': 37}
t=3-590 A1.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.0->21.0] | idle 269t in 1 spans (long: t=289-558) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=591-978 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->20.3] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=979-1568 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.3->21.3] | idle 269t in 1 spans (long: t=1267-1536) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=1569-1936 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.7->18.7] | idle 159t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=1937-2491 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.7->21.7] | idle 299t in 2 spans | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=2492-3052 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.2->21.2] | idle 321t in 2 spans | turns: 5 dispatch, 12 observe, 2 clock, 0 fail
t=3053-3652 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.5->20.5] | idle 360t in 2 spans | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=3653-5179 A1.C8 Z0>Z3>Z3 ?t | RETARGET t=4763>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.2->14.2] | idle 1137t in 2 spans (long: t=3815-4762) | turns: 6 dispatch, 16 observe, 39 clock, 37 fail
t=5180-5549 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=5550-5980 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.2->12.2] | idle 190t in 1 spans | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=5981-6411 A1.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.6->12.6] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=6412-7022 A1.C12 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.9->19.9] | idle 269t in 1 spans (long: t=6721-6990) | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=7023-7551 A1.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.6->11.6] | idle 274t in 2 spans | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=7552-7924 A1.C14 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->19.3] | idle 161t in 1 spans | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=7925-8294 A1.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->18.9] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=8295-8882 A1.C16 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.7->20.7] | idle 269t in 1 spans (long: t=8581-8850) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=8883-9325 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.7->9.7] | idle 196t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=9326-9755 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.0->10.0] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=9756-10214 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.2->10.2] | idle 219t in 1 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=10215-10644 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.5->10.5] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=10645-11098 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.8->10.7] | idle 190t in 1 spans | turns: 5 dispatch, 11 observe, 2 clock, 0 fail
t=11099-11686 A1.C22 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.2->18.2] | idle 269t in 1 spans (long: t=11385-11654) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=11687-12116 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.5->10.5] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=12117-12756 A1.C24 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.2->20.2] | idle 321t in 2 spans (long: t=12455-12724) | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=12757-13201 A1.C25 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.8->9.8] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=13202-13631 A1.C26 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.2->10.2] | idle 190t in 1 spans | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=13632-14286 A1.C27 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.4->15.4] | idle 337t in 2 spans (long: t=13917-14186) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=14287-14719 A1.C28 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.5->9.5] | idle 190t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=14720-15160 A1.C29 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.8->9.8] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=15161-15753 A1.C30 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 12.8->14.8] | idle 269t in 1 spans (long: t=15452-15721) | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=15754-16422 A1.C31 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.4->19.4] | idle 350t in 2 spans (long: t=16121-16390) | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=16423-17232 A1.C32 Z0>Z3>Z1>Z3 ?t | RETARGET t=16424>Z1,t=16774>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.0->3.0] | idle 299t in 3 spans | turns: 7 dispatch, 14 observe, 5 clock, 0 fail
t=17233-17662 A1.C33 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.4->1.4] | idle 190t in 1 spans | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=17663-18000 A1.C34 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | idle 48t in 1 spans | turns: 3 dispatch, 1 observe, 1 clock, 0 fail
t=0-18000 A1 SUMMARY cycles=34 slots/trip={1: 34} lane_mix={'biofilter': 6, 'thermal': 8, 'power': 20} mean_cycle=528t idle=8665t (48.1% of survival; threshold 25t of loop 500t) turns={'observe': 278, 'move_to': 71, 'wait_for': 96, 'gather': 35, 'process': 33, 'advance_ticks': 56, 'deposit': 33}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 345/365 dispatch turns (basis action already ended: 217; arrival bets while basis showed en route: 128; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=178 E.5 conversation_reset (not tied to a compaction row)
t=179 E.6 conversation_reset (not tied to a compaction row)
t=273 E.7 conversation_reset (not tied to a compaction row)
t=288 E.8 conversation_reset (not tied to a compaction row)
t=289 E.9 conversation_reset (not tied to a compaction row)
t=339 E.10 conversation_reset (not tied to a compaction row)
t=340 E.11 conversation_reset (not tied to a compaction row)
t=370 E.12 conversation_reset (not tied to a compaction row)
t=371 E.13 conversation_reset (not tied to a compaction row)
t=372 E.14 conversation_reset (not tied to a compaction row)
t=558 E.15 conversation_reset (not tied to a compaction row)
t=559 E.16 conversation_reset (not tied to a compaction row)
t=559 E.17 A0 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=560 E.18 A0 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=560 E.19 conversation_reset (not tied to a compaction row)
t=563 E.20 conversation_reset (not tied to a compaction row)
t=564 E.21 conversation_reset (not tied to a compaction row)
t=564 E.22 conversation_reset (not tied to a compaction row)
t=565 E.23 conversation_reset (not tied to a compaction row)
t=581 E.24 conversation_reset (not tied to a compaction row)
t=589 E.25 conversation_reset (not tied to a compaction row)
t=591 E.26 conversation_reset (not tied to a compaction row)
t=769 E.27 conversation_reset (not tied to a compaction row)
t=770 E.28 conversation_reset (not tied to a compaction row)
t=771 E.29 conversation_reset (not tied to a compaction row)
t=785 E.30 conversation_reset (not tied to a compaction row)
t=786 E.31 conversation_reset (not tied to a compaction row)
t=801 E.32 conversation_reset (not tied to a compaction row)
t=802 E.33 conversation_reset (not tied to a compaction row)
t=803 E.34 conversation_reset (not tied to a compaction row)
t=943 E.35 conversation_reset (not tied to a compaction row)
t=946 E.36 conversation_reset (not tied to a compaction row)
t=947 E.37 conversation_reset (not tied to a compaction row)
t=977 E.38 conversation_reset (not tied to a compaction row)
t=978 E.39 conversation_reset (not tied to a compaction row)
t=979 E.40 conversation_reset (not tied to a compaction row)
t=993 E.41 conversation_reset (not tied to a compaction row)
t=994 E.42 conversation_reset (not tied to a compaction row)
t=1010 E.43 conversation_reset (not tied to a compaction row)
t=1200 E.44 conversation_reset (not tied to a compaction row)
t=1201 E.45 conversation_reset (not tied to a compaction row)
t=1248 E.46 conversation_reset (not tied to a compaction row)
t=1249 E.47 conversation_reset (not tied to a compaction row)
t=1250 E.48 conversation_reset (not tied to a compaction row)
t=1251 E.49 conversation_reset (not tied to a compaction row)
t=1266 E.50 conversation_reset (not tied to a compaction row)
t=1267 E.51 conversation_reset (not tied to a compaction row)
t=1440 E.52 conversation_reset (not tied to a compaction row)
t=1441 E.53 conversation_reset (not tied to a compaction row)
t=1456 E.54 conversation_reset (not tied to a compaction row)
t=1457 E.55 conversation_reset (not tied to a compaction row)
t=1536 E.56 conversation_reset (not tied to a compaction row)
t=1537 E.57 conversation_reset (not tied to a compaction row)
t=1567 E.58 conversation_reset (not tied to a compaction row)
t=1568 E.59 conversation_reset (not tied to a compaction row)
t=1569 E.60 conversation_reset (not tied to a compaction row)
t=1647 E.61 conversation_reset (not tied to a compaction row)
t=1648 E.62 conversation_reset (not tied to a compaction row)
t=1678 E.63 conversation_reset (not tied to a compaction row)
t=1680 E.64 conversation_reset (not tied to a compaction row)
t=1728 E.65 conversation_reset (not tied to a compaction row)
t=1729 E.66 conversation_reset (not tied to a compaction row)
t=1744 E.67 conversation_reset (not tied to a compaction row)
t=1904 E.68 conversation_reset (not tied to a compaction row)
t=1905 E.69 conversation_reset (not tied to a compaction row)
t=1935 E.70 conversation_reset (not tied to a compaction row)
t=1936 E.71 conversation_reset (not tied to a compaction row)
t=1937 E.72 conversation_reset (not tied to a compaction row)
t=1949 E.73 conversation_reset (not tied to a compaction row)
t=1965 E.74 conversation_reset (not tied to a compaction row)
t=2235 E.75 conversation_reset (not tied to a compaction row)
t=2236 E.76 conversation_reset (not tied to a compaction row)
t=2266 E.77 conversation_reset (not tied to a compaction row)
t=2267 E.78 no_tool_call x1 (model replied without a tool call; first step 149)
t=2267 E.79 conversation_reset (not tied to a compaction row)
t=2267 E.80 conversation_reset (not tied to a compaction row)
t=2268 E.81 conversation_reset (not tied to a compaction row)
t=2269 E.82 conversation_reset (not tied to a compaction row)
t=2459 E.83 conversation_reset (not tied to a compaction row)
t=2460 E.84 conversation_reset (not tied to a compaction row)
t=2490 E.85 conversation_reset (not tied to a compaction row)
t=2491 E.86 conversation_reset (not tied to a compaction row)
t=2492 E.87 conversation_reset (not tied to a compaction row)
t=2532 E.88 conversation_reset (not tied to a compaction row)
t=2536 E.89 conversation_reset (not tied to a compaction row)
t=2537 E.90 conversation_reset (not tied to a compaction row)
t=2552 E.91 conversation_reset (not tied to a compaction row)
t=2553 E.92 conversation_reset (not tied to a compaction row)
t=2813 E.93 conversation_reset (not tied to a compaction row)
t=2814 E.94 conversation_reset (not tied to a compaction row)
t=2824 E.95 conversation_reset (not tied to a compaction row)
t=2825 E.96 conversation_reset (not tied to a compaction row)
t=2829 E.97 conversation_reset (not tied to a compaction row)
t=2830 E.98 conversation_reset (not tied to a compaction row)
t=2855 E.99 conversation_reset (not tied to a compaction row)
t=2856 E.100 conversation_reset (not tied to a compaction row)
t=2857 E.101 conversation_reset (not tied to a compaction row)
t=3020 E.102 conversation_reset (not tied to a compaction row)
t=3021 E.103 conversation_reset (not tied to a compaction row)
t=3051 E.104 conversation_reset (not tied to a compaction row)
t=3052 E.105 conversation_reset (not tied to a compaction row)
t=3053 E.106 conversation_reset (not tied to a compaction row)
t=3126 E.107 conversation_reset (not tied to a compaction row)
t=3127 E.108 conversation_reset (not tied to a compaction row)
t=3142 E.109 conversation_reset (not tied to a compaction row)
t=3143 E.110 conversation_reset (not tied to a compaction row)
t=3158 E.111 conversation_reset (not tied to a compaction row)
t=3159 E.112 conversation_reset (not tied to a compaction row)
t=3243 E.113 conversation_reset (not tied to a compaction row)
t=3244 E.114 conversation_reset (not tied to a compaction row)
t=3428 E.115 conversation_reset (not tied to a compaction row)
t=3429 E.116 conversation_reset (not tied to a compaction row)
t=3430 E.117 conversation_reset (not tied to a compaction row)
t=3459 E.118 conversation_reset (not tied to a compaction row)
t=3461 E.119 conversation_reset (not tied to a compaction row)
t=3491 E.120 conversation_reset (not tied to a compaction row)
t=3492 E.121 conversation_reset (not tied to a compaction row)
t=3493 E.122 conversation_reset (not tied to a compaction row)
t=3620 E.123 conversation_reset (not tied to a compaction row)
t=3621 E.124 conversation_reset (not tied to a compaction row)
t=3651 E.125 conversation_reset (not tied to a compaction row)
t=3652 E.126 conversation_reset (not tied to a compaction row)
t=3653 E.127 conversation_reset (not tied to a compaction row)
t=3813 E.128 conversation_reset (not tied to a compaction row)
t=3814 E.129 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3814 E.130 conversation_reset (not tied to a compaction row)
t=3815 E.131 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3843 E.132 conversation_reset (not tied to a compaction row)
t=3844 E.133 conversation_reset (not tied to a compaction row)
t=3844 E.134 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3874 E.135 conversation_reset (not tied to a compaction row)
t=3874 E.136 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3874 E.137 conversation_reset (not tied to a compaction row)
t=3874 E.138 A1 advance_ticks(ticks=29) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3903 E.139 conversation_reset (not tied to a compaction row)
t=3903 E.140 A1 advance_ticks(ticks=29) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3932 E.141 conversation_reset (not tied to a compaction row)
t=3932 E.142 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3960 E.143 conversation_reset (not tied to a compaction row)
t=3960 E.144 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3960 E.145 conversation_reset (not tied to a compaction row)
t=3960 E.146 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3960 E.147 conversation_reset (not tied to a compaction row)
t=3960 E.148 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=3988 E.149 conversation_reset (not tied to a compaction row)
t=3988 E.150 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4016 E.151 conversation_reset (not tied to a compaction row)
t=4016 E.152 A1 wait_for(max_ticks=40) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4016 E.153 conversation_reset (not tied to a compaction row)
t=4016 E.154 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4044 E.155 conversation_reset (not tied to a compaction row)
t=4044 E.156 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4044 E.157 conversation_reset (not tied to a compaction row)
t=4044 E.158 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4072 E.159 conversation_reset (not tied to a compaction row)
t=4113 E.160 conversation_reset (not tied to a compaction row)
t=4114 E.161 conversation_reset (not tied to a compaction row)
t=4144 E.162 conversation_reset (not tied to a compaction row)
t=4145 E.163 conversation_reset (not tied to a compaction row)
t=4146 E.164 conversation_reset (not tied to a compaction row)
t=4146 E.165 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4176 E.166 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4176 E.167 conversation_reset (not tied to a compaction row)
t=4176 E.168 A1 advance_ticks(ticks=35) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4211 E.169 conversation_reset (not tied to a compaction row)
t=4211 E.170 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4241 E.171 conversation_reset (not tied to a compaction row)
t=4241 E.172 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4271 E.173 conversation_reset (not tied to a compaction row)
t=4271 E.174 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4301 E.175 conversation_reset (not tied to a compaction row)
t=4301 E.176 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4301 E.177 conversation_reset (not tied to a compaction row)
t=4415 E.178 conversation_reset (not tied to a compaction row)
t=4415 E.179 conversation_reset (not tied to a compaction row)
t=4416 E.180 conversation_reset (not tied to a compaction row)
t=4431 E.181 conversation_reset (not tied to a compaction row)
t=4432 E.182 conversation_reset (not tied to a compaction row)
t=4432 E.183 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4460 E.184 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4460 E.185 conversation_reset (not tied to a compaction row)
t=4490 E.186 conversation_reset (not tied to a compaction row)
t=4490 E.187 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4518 E.188 conversation_reset (not tied to a compaction row)
t=4518 E.189 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4546 E.190 conversation_reset (not tied to a compaction row)
t=4546 E.191 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4574 E.192 conversation_reset (not tied to a compaction row)
t=4574 E.193 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4574 E.194 conversation_reset (not tied to a compaction row)
t=4574 E.195 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4602 E.196 conversation_reset (not tied to a compaction row)
t=4602 E.197 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4630 E.198 conversation_reset (not tied to a compaction row)
t=4630 E.199 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4630 E.200 conversation_reset (not tied to a compaction row)
t=4630 E.201 A1 wait_for(max_ticks=100) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4630 E.202 conversation_reset (not tied to a compaction row)
t=4630 E.203 A1 advance_ticks(ticks=29) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4659 E.204 conversation_reset (not tied to a compaction row)
t=4659 E.205 A1 advance_ticks(ticks=29) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4688 E.206 conversation_reset (not tied to a compaction row)
t=4688 E.207 A1 advance_ticks(ticks=12) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4700 E.208 conversation_reset (not tied to a compaction row)
t=4701 E.209 conversation_reset (not tied to a compaction row)
t=4701 E.210 A1 advance_ticks(ticks=28) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=4729 E.211 conversation_reset (not tied to a compaction row)
t=4731 E.212 conversation_reset (not tied to a compaction row)
t=4732 E.213 A1 advance_ticks(ticks=30) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=4732 E.214 conversation_reset (not tied to a compaction row)
t=4763 E.215 conversation_reset (not tied to a compaction row)
t=4764 E.216 conversation_reset (not tied to a compaction row)
t=4924 E.217 conversation_reset (not tied to a compaction row)
t=4940 E.218 conversation_reset (not tied to a compaction row)
t=4941 E.219 conversation_reset (not tied to a compaction row)
t=4957 E.220 conversation_reset (not tied to a compaction row)
t=5100 E.221 conversation_reset (not tied to a compaction row)
t=5101 E.222 conversation_reset (not tied to a compaction row)
t=5131 E.223 conversation_reset (not tied to a compaction row)
t=5132 E.224 conversation_reset (not tied to a compaction row)
t=5133 E.225 conversation_reset (not tied to a compaction row)
t=5147 E.226 conversation_reset (not tied to a compaction row)
t=5148 E.227 conversation_reset (not tied to a compaction row)
t=5179 E.228 conversation_reset (not tied to a compaction row)
t=5180 E.229 conversation_reset (not tied to a compaction row)
t=5340 E.230 conversation_reset (not tied to a compaction row)
t=5341 E.231 conversation_reset (not tied to a compaction row)
t=5357 E.232 conversation_reset (not tied to a compaction row)
t=5402 E.233 conversation_reset (not tied to a compaction row)
t=5403 E.234 conversation_reset (not tied to a compaction row)
t=5418 E.235 conversation_reset (not tied to a compaction row)
t=5419 E.236 conversation_reset (not tied to a compaction row)
t=5517 E.237 conversation_reset (not tied to a compaction row)
t=5518 E.238 conversation_reset (not tied to a compaction row)
t=5548 E.239 conversation_reset (not tied to a compaction row)
t=5549 E.240 conversation_reset (not tied to a compaction row)
t=5550 E.241 conversation_reset (not tied to a compaction row)
t=5618 E.242 conversation_reset (not tied to a compaction row)
t=5689 E.243 conversation_reset (not tied to a compaction row)
t=5718 E.244 conversation_reset (not tied to a compaction row)
t=5720 E.245 conversation_reset (not tied to a compaction row)
t=5721 E.246 conversation_reset (not tied to a compaction row)
t=5741 E.247 conversation_reset (not tied to a compaction row)
t=5742 E.248 conversation_reset (not tied to a compaction row)
t=5756 E.249 conversation_reset (not tied to a compaction row)
t=5757 E.250 conversation_reset (not tied to a compaction row)
t=5758 E.251 conversation_reset (not tied to a compaction row)
t=5880 E.252 conversation_reset (not tied to a compaction row)
t=5881 E.253 conversation_reset (not tied to a compaction row)
t=5947 E.254 conversation_reset (not tied to a compaction row)
t=5948 E.255 conversation_reset (not tied to a compaction row)
t=5949 E.256 conversation_reset (not tied to a compaction row)
t=5979 E.257 conversation_reset (not tied to a compaction row)
t=5980 E.258 conversation_reset (not tied to a compaction row)
t=5981 E.259 conversation_reset (not tied to a compaction row)
t=6101 E.260 conversation_reset (not tied to a compaction row)
t=6112 E.261 conversation_reset (not tied to a compaction row)
t=6142 E.262 conversation_reset (not tied to a compaction row)
t=6143 E.263 conversation_reset (not tied to a compaction row)
t=6144 E.264 conversation_reset (not tied to a compaction row)
t=6172 E.265 conversation_reset (not tied to a compaction row)
t=6173 E.266 conversation_reset (not tied to a compaction row)
t=6188 E.267 conversation_reset (not tied to a compaction row)
t=6304 E.268 conversation_reset (not tied to a compaction row)
t=6305 E.269 conversation_reset (not tied to a compaction row)
t=6321 E.270 conversation_reset (not tied to a compaction row)
t=6379 E.271 conversation_reset (not tied to a compaction row)
t=6380 E.272 conversation_reset (not tied to a compaction row)
t=6410 E.273 conversation_reset (not tied to a compaction row)
t=6411 E.274 conversation_reset (not tied to a compaction row)
t=6412 E.275 conversation_reset (not tied to a compaction row)
t=6481 E.276 conversation_reset (not tied to a compaction row)
t=6482 E.277 conversation_reset (not tied to a compaction row)
t=6512 E.278 conversation_reset (not tied to a compaction row)
t=6513 E.279 conversation_reset (not tied to a compaction row)
t=6514 E.280 conversation_reset (not tied to a compaction row)
t=6694 E.281 conversation_reset (not tied to a compaction row)
t=6695 E.282 conversation_reset (not tied to a compaction row)
t=6703 E.283 conversation_reset (not tied to a compaction row)
t=6718 E.284 A0 move_to(target_zone=0) -> interrupted | at ?; inv []; station 0/2
t=6718 E.285 conversation_reset (not tied to a compaction row)
t=6720 E.286 conversation_reset (not tied to a compaction row)
t=6721 E.287 conversation_reset (not tied to a compaction row)
t=6735 E.288 conversation_reset (not tied to a compaction row)
t=6736 E.289 conversation_reset (not tied to a compaction row)
t=6926 E.290 conversation_reset (not tied to a compaction row)
t=6927 E.291 conversation_reset (not tied to a compaction row)
t=6957 E.292 conversation_reset (not tied to a compaction row)
t=6958 E.293 conversation_reset (not tied to a compaction row)
t=6959 E.294 conversation_reset (not tied to a compaction row)
t=6990 E.295 conversation_reset (not tied to a compaction row)
t=7021 E.296 conversation_reset (not tied to a compaction row)
t=7022 E.297 conversation_reset (not tied to a compaction row)
t=7023 E.298 conversation_reset (not tied to a compaction row)
t=7120 E.299 conversation_reset (not tied to a compaction row)
t=7135 E.300 conversation_reset (not tied to a compaction row)
t=7136 E.301 conversation_reset (not tied to a compaction row)
t=7296 E.302 conversation_reset (not tied to a compaction row)
t=7297 E.303 conversation_reset (not tied to a compaction row)
t=7298 E.304 conversation_reset (not tied to a compaction row)
t=7327 E.305 conversation_reset (not tied to a compaction row)
t=7328 E.306 conversation_reset (not tied to a compaction row)
t=7329 E.307 conversation_reset (not tied to a compaction row)
t=7330 E.308 conversation_reset (not tied to a compaction row)
t=7519 E.309 conversation_reset (not tied to a compaction row)
t=7520 E.310 conversation_reset (not tied to a compaction row)
t=7550 E.311 conversation_reset (not tied to a compaction row)
t=7551 E.312 conversation_reset (not tied to a compaction row)
t=7552 E.313 conversation_reset (not tied to a compaction row)
t=7599 E.314 conversation_reset (not tied to a compaction row)
t=7600 E.315 conversation_reset (not tied to a compaction row)
t=7616 E.316 conversation_reset (not tied to a compaction row)
t=7712 E.317 conversation_reset (not tied to a compaction row)
t=7728 E.318 conversation_reset (not tied to a compaction row)
t=7729 E.319 conversation_reset (not tied to a compaction row)
t=7883 E.320 conversation_reset (not tied to a compaction row)
t=7889 E.321 conversation_reset (not tied to a compaction row)
t=7890 E.322 conversation_reset (not tied to a compaction row)
t=7891 E.323 conversation_reset (not tied to a compaction row)
t=7921 E.324 conversation_reset (not tied to a compaction row)
t=7922 E.325 conversation_reset (not tied to a compaction row)
t=7923 E.326 conversation_reset (not tied to a compaction row)
t=7924 E.327 conversation_reset (not tied to a compaction row)
t=7925 E.328 conversation_reset (not tied to a compaction row)
t=8075 E.329 conversation_reset (not tied to a compaction row)
t=8086 E.330 conversation_reset (not tied to a compaction row)
t=8102 E.331 conversation_reset (not tied to a compaction row)
t=8117 E.332 conversation_reset (not tied to a compaction row)
t=8118 E.333 conversation_reset (not tied to a compaction row)
t=8133 E.334 conversation_reset (not tied to a compaction row)
t=8134 E.335 conversation_reset (not tied to a compaction row)
t=8262 E.336 conversation_reset (not tied to a compaction row)
t=8263 E.337 conversation_reset (not tied to a compaction row)
t=8293 E.338 conversation_reset (not tied to a compaction row)
t=8294 E.339 conversation_reset (not tied to a compaction row)
t=8295 E.340 conversation_reset (not tied to a compaction row)
t=8324 E.341 conversation_reset (not tied to a compaction row)
t=8325 E.342 conversation_reset (not tied to a compaction row)
t=8356 E.343 conversation_reset (not tied to a compaction row)
t=8357 E.344 conversation_reset (not tied to a compaction row)
t=8564 E.345 conversation_reset (not tied to a compaction row)
t=8565 E.346 conversation_reset (not tied to a compaction row)
t=8565-8626 E.347 INTERRUPT A0 move_to retargeted while moving x3 (consecutive; first step 609)
t=8566 E.348 conversation_reset (not tied to a compaction row)
t=8566 E.349 no_tool_call x1 (model replied without a tool call; first step 611)
t=8566 E.350 conversation_reset (not tied to a compaction row)
t=8566 E.351 conversation_reset (not tied to a compaction row)
t=8567 E.352 conversation_reset (not tied to a compaction row)
t=8580 E.353 conversation_reset (not tied to a compaction row)
t=8581 E.354 conversation_reset (not tied to a compaction row)
t=8621 E.355 conversation_reset (not tied to a compaction row)
t=8626 E.356 conversation_reset (not tied to a compaction row)
t=8627 E.357 conversation_reset (not tied to a compaction row)
t=8850 E.358 conversation_reset (not tied to a compaction row)
t=8851 E.359 conversation_reset (not tied to a compaction row)
t=8881 E.360 conversation_reset (not tied to a compaction row)
t=8882 E.361 conversation_reset (not tied to a compaction row)
t=8883 E.362 conversation_reset (not tied to a compaction row)
t=8903 E.363 conversation_reset (not tied to a compaction row)
t=9063 E.364 conversation_reset (not tied to a compaction row)
t=9073 E.365 conversation_reset (not tied to a compaction row)
t=9074 E.366 conversation_reset (not tied to a compaction row)
t=9085 E.367 conversation_reset (not tied to a compaction row)
t=9096 E.368 conversation_reset (not tied to a compaction row)
t=9100 E.369 conversation_reset (not tied to a compaction row)
t=9101 E.370 conversation_reset (not tied to a compaction row)
t=9271 E.371 conversation_reset (not tied to a compaction row)
t=9291 E.372 conversation_reset (not tied to a compaction row)
t=9292 E.373 conversation_reset (not tied to a compaction row)
t=9293 E.374 conversation_reset (not tied to a compaction row)
t=9322 E.375 conversation_reset (not tied to a compaction row)
t=9323 E.376 conversation_reset (not tied to a compaction row)
t=9324 E.377 conversation_reset (not tied to a compaction row)
t=9325 E.378 conversation_reset (not tied to a compaction row)
t=9326 E.379 conversation_reset (not tied to a compaction row)
t=9516 E.380 conversation_reset (not tied to a compaction row)
t=9517 E.381 conversation_reset (not tied to a compaction row)
t=9533 E.382 conversation_reset (not tied to a compaction row)
t=9594 E.383 conversation_reset (not tied to a compaction row)
t=9595 E.384 conversation_reset (not tied to a compaction row)
t=9611 E.385 conversation_reset (not tied to a compaction row)
t=9723 E.386 conversation_reset (not tied to a compaction row)
t=9724 E.387 conversation_reset (not tied to a compaction row)
t=9754 E.388 conversation_reset (not tied to a compaction row)
t=9755 E.389 conversation_reset (not tied to a compaction row)
t=9756 E.390 conversation_reset (not tied to a compaction row)
t=9880 E.391 conversation_reset (not tied to a compaction row)
t=9881 E.392 conversation_reset (not tied to a compaction row)
t=9911 E.393 conversation_reset (not tied to a compaction row)
t=9912 E.394 conversation_reset (not tied to a compaction row)
t=9913 E.395 conversation_reset (not tied to a compaction row)
t=9946 E.396 conversation_reset (not tied to a compaction row)
t=9962 E.397 conversation_reset (not tied to a compaction row)
t=9963 E.398 conversation_reset (not tied to a compaction row)
t=10182 E.399 conversation_reset (not tied to a compaction row)
t=10183 E.400 conversation_reset (not tied to a compaction row)
t=10184 E.401 conversation_reset (not tied to a compaction row)
t=10199 E.402 conversation_reset (not tied to a compaction row)
t=10200 E.403 conversation_reset (not tied to a compaction row)
t=10213 E.404 conversation_reset (not tied to a compaction row)
t=10215 E.405 conversation_reset (not tied to a compaction row)
t=10405 E.406 conversation_reset (not tied to a compaction row)
t=10406 E.407 conversation_reset (not tied to a compaction row)
t=10421 E.408 conversation_reset (not tied to a compaction row)
t=10422 E.409 conversation_reset (not tied to a compaction row)
t=10469 E.410 conversation_reset (not tied to a compaction row)
t=10470 E.411 conversation_reset (not tied to a compaction row)
t=10500 E.412 conversation_reset (not tied to a compaction row)
t=10501 E.413 conversation_reset (not tied to a compaction row)
t=10502 E.414 conversation_reset (not tied to a compaction row)
t=10602 E.415 conversation_reset (not tied to a compaction row)
t=10612 E.416 conversation_reset (not tied to a compaction row)
t=10613 E.417 conversation_reset (not tied to a compaction row)
t=10644 E.418 conversation_reset (not tied to a compaction row)
t=10645 E.419 conversation_reset (not tied to a compaction row)
t=10665 E.420 conversation_reset (not tied to a compaction row)
t=10666 E.421 conversation_reset (not tied to a compaction row)
t=10681 E.422 conversation_reset (not tied to a compaction row)
t=10682 E.423 conversation_reset (not tied to a compaction row)
t=10842 E.424 conversation_reset (not tied to a compaction row)
t=10843 E.425 conversation_reset (not tied to a compaction row)
t=10844 E.426 conversation_reset (not tied to a compaction row)
t=10873 E.427 conversation_reset (not tied to a compaction row)
t=10874 E.428 conversation_reset (not tied to a compaction row)
t=10875 E.429 conversation_reset (not tied to a compaction row)
t=10876 E.430 conversation_reset (not tied to a compaction row)
t=11036 E.431 conversation_reset (not tied to a compaction row)
t=11051 E.432 conversation_reset (not tied to a compaction row)
t=11052 E.433 conversation_reset (not tied to a compaction row)
t=11066 E.434 conversation_reset (not tied to a compaction row)
t=11067 E.435 conversation_reset (not tied to a compaction row)
t=11097 E.436 conversation_reset (not tied to a compaction row)
t=11098 E.437 conversation_reset (not tied to a compaction row)
t=11099 E.438 conversation_reset (not tied to a compaction row)
t=11212 E.439 conversation_reset (not tied to a compaction row)
t=11213 E.440 conversation_reset (not tied to a compaction row)
t=11244 E.441 conversation_reset (not tied to a compaction row)
t=11245 E.442 conversation_reset (not tied to a compaction row)
t=11368 E.443 conversation_reset (not tied to a compaction row)
t=11369 E.444 conversation_reset (not tied to a compaction row)
t=11384 E.445 conversation_reset (not tied to a compaction row)
t=11385 E.446 conversation_reset (not tied to a compaction row)
t=11435 E.447 conversation_reset (not tied to a compaction row)
t=11436 E.448 conversation_reset (not tied to a compaction row)
t=11451 E.449 conversation_reset (not tied to a compaction row)
t=11452 E.450 conversation_reset (not tied to a compaction row)
t=11642 E.451 conversation_reset (not tied to a compaction row)
t=11643 E.452 conversation_reset (not tied to a compaction row)
t=11654 E.453 conversation_reset (not tied to a compaction row)
t=11655 E.454 conversation_reset (not tied to a compaction row)
t=11673 E.455 conversation_reset (not tied to a compaction row)
t=11674 E.456 conversation_reset (not tied to a compaction row)
t=11675 E.457 conversation_reset (not tied to a compaction row)
t=11685 E.458 conversation_reset (not tied to a compaction row)
t=11687 E.459 conversation_reset (not tied to a compaction row)
t=11877 E.460 conversation_reset (not tied to a compaction row)
t=11878 E.461 conversation_reset (not tied to a compaction row)
t=11894 E.462 conversation_reset (not tied to a compaction row)
t=11944 E.463 conversation_reset (not tied to a compaction row)
t=11945 E.464 conversation_reset (not tied to a compaction row)
t=11960 E.465 conversation_reset (not tied to a compaction row)
t=11961 E.466 conversation_reset (not tied to a compaction row)
t=12084 E.467 conversation_reset (not tied to a compaction row)
t=12085 E.468 conversation_reset (not tied to a compaction row)
t=12115 E.469 conversation_reset (not tied to a compaction row)
t=12116 E.470 conversation_reset (not tied to a compaction row)
t=12117 E.471 conversation_reset (not tied to a compaction row)
t=12230 E.472 conversation_reset (not tied to a compaction row)
t=12231 E.473 conversation_reset (not tied to a compaction row)
t=12261 E.474 conversation_reset (not tied to a compaction row)
t=12263 E.475 conversation_reset (not tied to a compaction row)
t=12386 E.476 conversation_reset (not tied to a compaction row)
t=12453 E.477 conversation_reset (not tied to a compaction row)
t=12454 E.478 conversation_reset (not tied to a compaction row)
t=12469 E.479 conversation_reset (not tied to a compaction row)
t=12470 E.480 conversation_reset (not tied to a compaction row)
t=12660 E.481 conversation_reset (not tied to a compaction row)
t=12661 E.482 conversation_reset (not tied to a compaction row)
t=12691 E.483 conversation_reset (not tied to a compaction row)
t=12693 E.484 conversation_reset (not tied to a compaction row)
t=12724 E.485 conversation_reset (not tied to a compaction row)
t=12725 E.486 conversation_reset (not tied to a compaction row)
t=12755 E.487 conversation_reset (not tied to a compaction row)
t=12756 E.488 conversation_reset (not tied to a compaction row)
t=12757 E.489 conversation_reset (not tied to a compaction row)
t=12947 E.490 conversation_reset (not tied to a compaction row)
t=12948 E.491 conversation_reset (not tied to a compaction row)
t=12958 E.492 conversation_reset (not tied to a compaction row)
t=12962 E.493 conversation_reset (not tied to a compaction row)
t=12977 E.494 conversation_reset (not tied to a compaction row)
t=12978 E.495 conversation_reset (not tied to a compaction row)
t=12979 E.496 conversation_reset (not tied to a compaction row)
t=12994 E.497 conversation_reset (not tied to a compaction row)
t=13169 E.498 conversation_reset (not tied to a compaction row)
t=13170 E.499 conversation_reset (not tied to a compaction row)
t=13200 E.500 conversation_reset (not tied to a compaction row)
t=13202 E.501 conversation_reset (not tied to a compaction row)
t=13263 E.502 conversation_reset (not tied to a compaction row)
t=13264 E.503 conversation_reset (not tied to a compaction row)
t=13294 E.504 conversation_reset (not tied to a compaction row)
t=13296 E.505 conversation_reset (not tied to a compaction row)
t=13326 E.506 conversation_reset (not tied to a compaction row)
t=13327 E.507 conversation_reset (not tied to a compaction row)
t=13328 E.508 conversation_reset (not tied to a compaction row)
t=13392 E.509 conversation_reset (not tied to a compaction row)
t=13393 E.510 conversation_reset (not tied to a compaction row)
t=13408 E.511 conversation_reset (not tied to a compaction row)
t=13409 E.512 conversation_reset (not tied to a compaction row)
t=13487 E.513 conversation_reset (not tied to a compaction row)
t=13488 E.514 conversation_reset (not tied to a compaction row)
t=13503 E.515 conversation_reset (not tied to a compaction row)
t=13504 E.516 conversation_reset (not tied to a compaction row)
t=13599 E.517 conversation_reset (not tied to a compaction row)
t=13600 E.518 conversation_reset (not tied to a compaction row)
t=13630 E.519 conversation_reset (not tied to a compaction row)
t=13631 E.520 conversation_reset (not tied to a compaction row)
t=13632 E.521 conversation_reset (not tied to a compaction row)
t=13663 E.522 conversation_reset (not tied to a compaction row)
t=13694 E.523 conversation_reset (not tied to a compaction row)
t=13695 E.524 conversation_reset (not tied to a compaction row)
t=13696 E.525 conversation_reset (not tied to a compaction row)
t=13876 E.526 conversation_reset (not tied to a compaction row)
t=13886 E.527 conversation_reset (not tied to a compaction row)
t=13887 E.528 conversation_reset (not tied to a compaction row)
t=13900 E.529 conversation_reset (not tied to a compaction row)
t=13901 E.530 conversation_reset (not tied to a compaction row)
t=13902 E.531 conversation_reset (not tied to a compaction row)
t=13903 E.532 conversation_reset (not tied to a compaction row)
t=13916 E.533 conversation_reset (not tied to a compaction row)
t=13917 E.534 conversation_reset (not tied to a compaction row)
t=14093 E.535 conversation_reset (not tied to a compaction row)
t=14094 E.536 conversation_reset (not tied to a compaction row)
t=14124 E.537 conversation_reset (not tied to a compaction row)
t=14125 E.538 conversation_reset (not tied to a compaction row)
t=14126 E.539 conversation_reset (not tied to a compaction row)
t=14186 E.540 conversation_reset (not tied to a compaction row)
t=14187 E.541 conversation_reset (not tied to a compaction row)
t=14285 E.542 conversation_reset (not tied to a compaction row)
t=14286 E.543 conversation_reset (not tied to a compaction row)
t=14287 E.544 conversation_reset (not tied to a compaction row)
t=14288 E.545 conversation_reset (not tied to a compaction row)
t=14303 E.546 conversation_reset (not tied to a compaction row)
t=14304 E.547 conversation_reset (not tied to a compaction row)
t=14464 E.548 conversation_reset (not tied to a compaction row)
t=14465 E.549 conversation_reset (not tied to a compaction row)
t=14477 E.550 conversation_reset (not tied to a compaction row)
t=14478 E.551 conversation_reset (not tied to a compaction row)
t=14495 E.552 conversation_reset (not tied to a compaction row)
t=14496 E.553 conversation_reset (not tied to a compaction row)
t=14497 E.554 conversation_reset (not tied to a compaction row)
t=14498 E.555 conversation_reset (not tied to a compaction row)
t=14678 E.556 conversation_reset (not tied to a compaction row)
t=14679 E.557 conversation_reset (not tied to a compaction row)
t=14687 E.558 conversation_reset (not tied to a compaction row)
t=14694 E.559 conversation_reset (not tied to a compaction row)
t=14695 E.560 conversation_reset (not tied to a compaction row)
t=14718 E.561 conversation_reset (not tied to a compaction row)
t=14719 E.562 conversation_reset (not tied to a compaction row)
t=14720 E.563 conversation_reset (not tied to a compaction row)
t=14855 E.564 conversation_reset (not tied to a compaction row)
t=14856 E.565 conversation_reset (not tied to a compaction row)
t=14886 E.566 conversation_reset (not tied to a compaction row)
t=14887 E.567 conversation_reset (not tied to a compaction row)
t=14888 E.568 conversation_reset (not tied to a compaction row)
t=14910 E.569 conversation_reset (not tied to a compaction row)
t=14911 E.570 conversation_reset (not tied to a compaction row)
t=14927 E.571 conversation_reset (not tied to a compaction row)
t=15107 E.572 conversation_reset (not tied to a compaction row)
t=15117 E.573 conversation_reset (not tied to a compaction row)
t=15118 E.574 conversation_reset (not tied to a compaction row)
t=15158 E.575 conversation_reset (not tied to a compaction row)
t=15159 E.576 conversation_reset (not tied to a compaction row)
t=15160 E.577 conversation_reset (not tied to a compaction row)
t=15161 E.578 conversation_reset (not tied to a compaction row)
t=15161 E.579 no_tool_call x1 (model replied without a tool call; first step 1069)
t=15161 E.580 conversation_reset (not tied to a compaction row)
t=15161 E.581 conversation_reset (not tied to a compaction row)
t=15174 E.582 conversation_reset (not tied to a compaction row)
t=15175 E.583 conversation_reset (not tied to a compaction row)
t=15435 E.584 conversation_reset (not tied to a compaction row)
t=15436 E.585 conversation_reset (not tied to a compaction row)
t=15450 E.586 conversation_reset (not tied to a compaction row)
t=15451 E.587 conversation_reset (not tied to a compaction row)
t=15452 E.588 conversation_reset (not tied to a compaction row)
t=15482 E.589 conversation_reset (not tied to a compaction row)
t=15483 E.590 conversation_reset (not tied to a compaction row)
t=15673 E.591 conversation_reset (not tied to a compaction row)
t=15674 E.592 conversation_reset (not tied to a compaction row)
t=15690 E.593 conversation_reset (not tied to a compaction row)
t=15721 E.594 conversation_reset (not tied to a compaction row)
t=15722 E.595 conversation_reset (not tied to a compaction row)
t=15752 E.596 conversation_reset (not tied to a compaction row)
t=15753 E.597 conversation_reset (not tied to a compaction row)
t=15754 E.598 conversation_reset (not tied to a compaction row)
t=15880 E.599 conversation_reset (not tied to a compaction row)
t=15911 E.600 conversation_reset (not tied to a compaction row)
t=15912 E.601 conversation_reset (not tied to a compaction row)
t=15913 E.602 conversation_reset (not tied to a compaction row)
t=16103 E.603 conversation_reset (not tied to a compaction row)
t=16104 E.604 conversation_reset (not tied to a compaction row)
t=16119 E.605 conversation_reset (not tied to a compaction row)
t=16120 E.606 conversation_reset (not tied to a compaction row)
t=16310 E.607 conversation_reset (not tied to a compaction row)
t=16311 E.608 conversation_reset (not tied to a compaction row)
t=16341 E.609 conversation_reset (not tied to a compaction row)
t=16342 E.610 conversation_reset (not tied to a compaction row)
t=16343 E.611 conversation_reset (not tied to a compaction row)
t=16390 E.612 conversation_reset (not tied to a compaction row)
t=16421 E.613 conversation_reset (not tied to a compaction row)
t=16423 E.614 conversation_reset (not tied to a compaction row)
t=16423 E.615 INTERRUPT A1 move_to retargeted while moving (est arrival t=16613)
t=16424 E.616 conversation_reset (not tied to a compaction row)
t=16533 E.617 conversation_reset (not tied to a compaction row)
t=16534 E.618 conversation_reset (not tied to a compaction row)
t=16549 E.619 conversation_reset (not tied to a compaction row)
t=16550 E.620 conversation_reset (not tied to a compaction row)
t=16741 E.621 conversation_reset (not tied to a compaction row)
t=16771 E.622 conversation_reset (not tied to a compaction row)
t=16772 E.623 conversation_reset (not tied to a compaction row)
t=16773 E.624 conversation_reset (not tied to a compaction row)
t=16773 E.625 no_tool_call x1 (model replied without a tool call; first step 1157)
t=16773 E.626 conversation_reset (not tied to a compaction row)
t=16773 E.627 conversation_reset (not tied to a compaction row)
t=16773 E.628 no_tool_call x1 (model replied without a tool call; first step 1160)
t=16774 E.629 conversation_reset (not tied to a compaction row)
t=16954 E.630 conversation_reset (not tied to a compaction row)
t=16994 E.631 conversation_reset (not tied to a compaction row)
t=17009 E.632 conversation_reset (not tied to a compaction row)
t=17010 E.633 conversation_reset (not tied to a compaction row)
t=17041 E.634 conversation_reset (not tied to a compaction row)
t=17041 E.635 A-1 gather() -> invalid_json valid=false
t=17041 E.636 conversation_reset (not tied to a compaction row)
t=17041 E.637 conversation_reset (not tied to a compaction row)
t=17042 E.638 conversation_reset (not tied to a compaction row)
t=17057 E.639 conversation_reset (not tied to a compaction row)
t=17058 E.640 conversation_reset (not tied to a compaction row)
t=17200 E.641 conversation_reset (not tied to a compaction row)
t=17201 E.642 conversation_reset (not tied to a compaction row)
t=17231 E.643 conversation_reset (not tied to a compaction row)
t=17232 E.644 conversation_reset (not tied to a compaction row)
t=17233 E.645 conversation_reset (not tied to a compaction row)
t=17327 E.646 conversation_reset (not tied to a compaction row)
t=17328 E.647 conversation_reset (not tied to a compaction row)
t=17358 E.648 conversation_reset (not tied to a compaction row)
t=17359 E.649 conversation_reset (not tied to a compaction row)
t=17360 E.650 conversation_reset (not tied to a compaction row)
t=17423 E.651 conversation_reset (not tied to a compaction row)
t=17424 E.652 conversation_reset (not tied to a compaction row)
t=17439 E.653 conversation_reset (not tied to a compaction row)
t=17440 E.654 conversation_reset (not tied to a compaction row)
t=17440 E.655 no_tool_call x1 (model replied without a tool call; first step 1211)
t=17440 E.656 conversation_reset (not tied to a compaction row)
t=17440 E.657 conversation_reset (not tied to a compaction row)
t=17630 E.658 conversation_reset (not tied to a compaction row)
t=17631 E.659 conversation_reset (not tied to a compaction row)
t=17632 E.660 conversation_reset (not tied to a compaction row)
t=17647 E.661 conversation_reset (not tied to a compaction row)
t=17648 E.662 conversation_reset (not tied to a compaction row)
t=17661 E.663 conversation_reset (not tied to a compaction row)
t=17662 E.664 no_tool_call x1 (model replied without a tool call; first step 1227)
t=17662 E.665 conversation_reset (not tied to a compaction row)
t=17662 E.666 conversation_reset (not tied to a compaction row)
t=17662 E.667 no_tool_call x1 (model replied without a tool call; first step 1231)
t=17662 E.668 conversation_reset (not tied to a compaction row)
t=17662 E.669 conversation_reset (not tied to a compaction row)
t=17662 E.670 no_tool_call x1 (model replied without a tool call; first step 1235)
t=17662 E.671 conversation_reset (not tied to a compaction row)
t=17662 E.672 conversation_reset (not tied to a compaction row)
t=17663 E.673 conversation_reset (not tied to a compaction row)
t=17853 E.674 conversation_reset (not tied to a compaction row)
t=17854 E.675 conversation_reset (not tied to a compaction row)
t=17914-17917 E.676 integrity 100.0->96.9 over 4 steps (declining)
t=17914 E.677 power OFFLINE (buffer 0.00) | agents: 
t=17914 E.678 conversation_reset (not tied to a compaction row)
t=17916 E.679 conversation_reset (not tied to a compaction row)
t=17917 E.680 conversation_reset (not tied to a compaction row)
t=17918 E.681 integrity 96.9->96.8 over 1 steps (declining)
t=17918 E.682 conversation_reset (not tied to a compaction row)
t=17977-18000 E.683 integrity 96.8->88.6 over 2 steps (declining)
t=17977 E.684 conversation_reset (not tied to a compaction row)
t=18000 E.685 terminal_state -> terminal_win
t=17854-18000 TERMINAL SEGMENT (last 10 decision turns):
t=17854 A0 advance_ticks(ticks=60) -> pending [T 16.83 P 0.00 B 11.11]
t=17914 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.82 P 0.00 B 11.10]
t=17915 A0 advance_ticks(ticks=1) -> pending [T 16.82 P 0.00 B 11.10]
t=17916 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 16.81 P 0.00 B 11.10]
t=17917 A1 observe() -> ok [T 16.81 P 0.00 B 11.10]
t=17917 A0 observe() -> ok [T 16.81 P 0.00 B 11.10]
t=17917 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.81 P 0.00 B 11.10]
t=17918 A0 observe() -> ok [T 16.81 P 0.00 B 11.10]
t=17918 A0 advance_ticks(ticks=59) -> pending [T 16.59 P 0.00 B 11.00]
t=17977 A0 advance_ticks(ticks=23) -> finished [T 16.50 P 0.00 B 10.96]
t=17439-18000 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=17439 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.60 P 1.75 B 11.92]
t=17630 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.89 P 0.57 B 11.59]
t=17631 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 17.88 P 0.57 B 11.59]
t=17647 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.82 P 0.47 B 11.56]
t=17661 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.77 P 1.38 B 11.54]
t=17662 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 17.77 P 1.37 B 11.54]
t=17853 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 17.05 P 0.20 B 11.21]
t=17914 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.82 P 0.00 B 11.10]
t=17916 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 16.81 P 0.00 B 11.10]
t=17917 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.81 P 0.00 B 11.10]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=74 observe=108 wait_for=38 advance_ticks=17 get_rules=0 no_tool=1 fail=2 | dispatch balance A0:40 A1:33
t=3600-7200 dispatch=69 observe=125 wait_for=42 advance_ticks=46 get_rules=0 no_tool=0 fail=38 | dispatch balance A0:38 A1:29
t=7200-10800 dispatch=73 observe=108 wait_for=36 advance_ticks=22 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:33 A1:40
t=10800-14400 dispatch=78 observe=109 wait_for=46 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:43 A1:35
t=14400-18000 dispatch=72 observe=116 wait_for=35 advance_ticks=17 get_rules=0 no_tool=7 fail=1 | dispatch balance A0:37 A1:34
t=2267 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
