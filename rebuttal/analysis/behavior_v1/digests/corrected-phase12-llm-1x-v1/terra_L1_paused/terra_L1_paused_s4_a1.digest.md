## H. HEADER
t=0-12757 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s4_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=4
t=0-12757 outcome=loss survival=12757/18000 realized_gap=50.47 cv=1.37 turns: decision=851 dispatch=248 dispatch_all=250 observe=402 clock=199 get_rules=0 no_tool=22 fail=2
t=0-12757 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=12.995 censored=None infra_excluded=False
t=0-12757 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12757 digest_version=1.1 est_tokens=11492 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1778 10% T=17.3/100 P=16.8/100 B=20.9/100 I=100.0
t=3591 20% T=18.5/100 P=11.3/100 B=19.8/100 I=100.0
t=5203 30% T=20.5/100 P=10.4/100 B=17.0/100 I=100.0
t=7172 40% T=18.1/100 P=6.7/100 B=15.6/100 I=100.0
t=8975 50% T=17.3/100 P=4.2/100 B=14.5/100 I=100.0
t=10667 60% T=18.0/100 P=2.5/100 B=11.6/100 I=65.1
t=12570 70% T=11.9/100 P=1.3/100 B=10.3/100 I=2.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=4184 power first < 10% of max (9.55/100)
t=1 biofilter first < 25% of max (20.00/100)
t=11658 biofilter first < 10% of max (9.89/100)
t=9911-10040 power OFFLINE 129t | at onset: 
t=10457-10606 power OFFLINE 149t | at onset: 
t=11074-11194 power OFFLINE 120t | at onset: 
t=11592-11712 power OFFLINE 120t | at onset: 
t=12242-12362 power OFFLINE 120t | at onset: 
t=12757 power OFFLINE until death/horizon | at onset: 
t=9911 integrity first < 100 (97.00)
t=12757 integrity floor 0.00
t=12757 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-371 A0.C1 Z0>Z2 ?t | gather x1 node9 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=372-754 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 173t in 1 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=755-1809 A0.C3 Z0>Z1>Z2 ?t | gather x2 GeothermalOrex2 ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.2->19.2] | idle 559t in 4 spans (long: t=1138-1409) | turns: 7 dispatch, 18 observe, 5 clock, 1 fail
t=1810-2238 A0.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.1->16.1] | idle 190t in 1 spans | turns: 5 dispatch, 11 observe, 5 clock, 0 fail
t=2239-2825 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 269t in 1 spans (long: t=2524-2793) | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=2826-3413 A0.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.1->20.1] | idle 269t in 1 spans (long: t=3112-3381) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=3414-3783 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->19.8] | idle 160t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=3784-4503 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.1->20.1] | idle 400t in 2 spans (long: t=4201-4470) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=4504-5089 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 268t in 1 spans (long: t=4789-5057) | turns: 5 dispatch, 9 observe, 8 clock, 0 fail
t=5090-5626 A0.C10 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 423t in 1 spans (long: t=5203-5626) | turns: 2 dispatch, 7 observe, 3 clock, 0 fail
t=5627-6215 A0.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.7->19.7] | idle 269t in 1 spans (long: t=5914-6183) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=6216-6601 A0.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->20.2] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=6602-7032 A0.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.8->7.8] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=7033-7462 A0.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.3->7.3] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=7463-7892 A0.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.9->6.9] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=7893-8262 A0.C16 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->18.0] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=8263-8943 A0.C17 Z0>Z1>Z2 ?t | RETARGET t=8472>Z2 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.5->17.5] | idle 261t in 2 spans | turns: 6 dispatch, 5 observe, 4 clock, 0 fail
t=8944-9532 A0.C18 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.3->18.3] | idle 269t in 1 spans (long: t=9231-9500) | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=9533-9921 A0.C19 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.8->18.8] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=9922-10296 A0.C20 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.4->18.4] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=10297-10666 A0.C21 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->18.0] | idle 160t in 1 spans | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=10667-11194 A0.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 4 observe, 9 clock, 0 fail
t=11195-11713 A0.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=11714-12082 A0.C24 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.7->13.7] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=12083-12757 A0.C25 Z0>Z1 ?t | gather x1 GeothermalOre ore | turns: 2 dispatch, 21 observe, 4 clock, 1 fail
t=0-12757 A0 SUMMARY cycles=25 slots/trip={0: 1, 1: 23, 2: 1} lane_mix={'?': 1, 'thermal': 17, 'power': 6, 'biofilter': 1} mean_cycle=509t idle=5696t (44.6% of survival; threshold 25t of loop 500t) turns={'move_to': 53, 'wait_for': 77, 'gather': 25, 'process': 23, 'deposit': 23, 'observe': 210, 'advance_ticks': 37}
t=3-723 A1.C1 Z0>Z1 ?t | gather x2 node8 XenofloraSample ?/xeno | >Z0 ?t | process x2 | deposit x2 biofilter [B 18.8->22.8] | idle 337t in 2 spans (long: t=389-658) | turns: 8 dispatch, 7 observe, 4 clock, 0 fail
t=724-1153 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.8->18.8] | idle 190t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=1154-1647 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.8->17.8] | idle 254t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=1648-2235 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->20.6] | idle 269t in 1 spans (long: t=1934-2203) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=2236-2747 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.0->15.0] | idle 272t in 2 spans | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=2748-3262 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.9->13.9] | idle 275t in 2 spans | turns: 5 dispatch, 11 observe, 5 clock, 0 fail
t=3263-3692 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.5->13.5] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=3693-4771 A1.C8 Z0>Z1>Z3>Z3 ?t | RETARGET t=3694>Z3,t=4186>Z3 | gather x2 CryoCrystalx2 cryo | >Z0 ?t | process x2 | deposit x2 power [P 5.2->10.9] | idle 576t in 3 spans (long: t=3884-4185) | turns: 10 dispatch, 10 observe, 3 clock, 0 fail
t=4772-5201 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.4->10.4] | idle 190t in 1 spans | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=5202-5790 A1.C10 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x2 | deposit x2 power [P 6.0->11.7] | idle 301t in 2 spans | turns: 8 dispatch, 5 observe, 4 clock, 0 fail
t=5791-6407 A1.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.8->9.8] | idle 377t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=6408-6994 A1.C12 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.9->15.9] | idle 269t in 1 spans (long: t=6693-6962) | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=6995-7364 A1.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.4->19.4] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=7365-7956 A1.C14 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.3->16.3] | idle 269t in 1 spans (long: t=7655-7924) | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=7957-8470 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.3->5.3] | idle 274t in 2 spans | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=8471-8974 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.3->4.3] | idle 264t in 2 spans | turns: 5 dispatch, 4 observe, 1 clock, 0 fail
t=8975-9436 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.6->3.6] | idle 222t in 2 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=9437-10040 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 334t in 3 spans | turns: 5 dispatch, 12 observe, 5 clock, 0 fail
t=10041-10606 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 281t in 3 spans | turns: 5 dispatch, 12 observe, 3 clock, 0 fail
t=10607-10609 A1.C20 Z0>Z1>Z3 ?t | RETARGET t=10608>Z3 | ABORTED no gather | >Z0 ?t | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=10610-11744 A1.C21 Z0>Z3>Z3>Z3>Z1 ?t | RETARGET t=10611>Z3,t=10613>Z3,t=10885>Z1 | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 9.7->11.7] | idle 622t in 3 spans (long: t=11154-11414,t=11431-11712) | turns: 9 dispatch, 23 observe, 4 clock, 0 fail
t=11745-12363 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 348t in 3 spans | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=12364-12757 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | turns: 3 dispatch, 11 observe, 3 clock, 0 fail
t=0-12757 A1 SUMMARY cycles=23 slots/trip={0: 1, 1: 19, 2: 3} lane_mix={'?': 2, 'biofilter': 4, 'power': 17, 'thermal': 2} mean_cycle=554t idle=6274t (49.2% of survival; threshold 25t of loop 500t) turns={'observe': 192, 'move_to': 53, 'gather': 25, 'wait_for': 66, 'process': 24, 'deposit': 24, 'advance_ticks': 19}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 232/250 dispatch turns (basis action already ended: 147; arrival bets while basis showed en route: 85; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=2 E.2 conversation_reset (not tied to a compaction row)
t=162 E.3 conversation_reset (not tied to a compaction row)
t=178 E.4 conversation_reset (not tied to a compaction row)
t=339 E.5 conversation_reset (not tied to a compaction row)
t=340 E.6 conversation_reset (not tied to a compaction row)
t=370 E.7 conversation_reset (not tied to a compaction row)
t=371 E.8 conversation_reset (not tied to a compaction row)
t=372 E.9 conversation_reset (not tied to a compaction row)
t=373 E.10 conversation_reset (not tied to a compaction row)
t=389 E.11 conversation_reset (not tied to a compaction row)
t=533 E.12 conversation_reset (not tied to a compaction row)
t=548 E.13 conversation_reset (not tied to a compaction row)
t=549 E.14 conversation_reset (not tied to a compaction row)
t=658 E.15 conversation_reset (not tied to a compaction row)
t=659 E.16 conversation_reset (not tied to a compaction row)
t=689 E.17 conversation_reset (not tied to a compaction row)
t=691 E.18 conversation_reset (not tied to a compaction row)
t=721 E.19 conversation_reset (not tied to a compaction row)
t=722 E.20 conversation_reset (not tied to a compaction row)
t=723 E.21 conversation_reset (not tied to a compaction row)
t=724 E.22 conversation_reset (not tied to a compaction row)
t=753 E.23 conversation_reset (not tied to a compaction row)
t=754 E.24 conversation_reset (not tied to a compaction row)
t=755 E.25 conversation_reset (not tied to a compaction row)
t=915 E.26 conversation_reset (not tied to a compaction row)
t=930 E.27 conversation_reset (not tied to a compaction row)
t=931 E.28 conversation_reset (not tied to a compaction row)
t=1121 E.29 conversation_reset (not tied to a compaction row)
t=1122 E.30 conversation_reset (not tied to a compaction row)
t=1123 E.31 conversation_reset (not tied to a compaction row)
t=1137 E.32 conversation_reset (not tied to a compaction row)
t=1137 E.33 A0 move_to(target_zone=0) -> interrupted | at ?; inv []; station 1/2
t=1138 E.34 conversation_reset (not tied to a compaction row)
t=1152 E.35 conversation_reset (not tied to a compaction row)
t=1153 E.36 no_tool_call x1 (model replied without a tool call; first step 67)
t=1153 E.37 conversation_reset (not tied to a compaction row)
t=1153 E.38 conversation_reset (not tied to a compaction row)
t=1153 E.39 no_tool_call x1 (model replied without a tool call; first step 71)
t=1153 E.40 conversation_reset (not tied to a compaction row)
t=1153 E.41 conversation_reset (not tied to a compaction row)
t=1153 E.42 no_tool_call x1 (model replied without a tool call; first step 75)
t=1153 E.43 conversation_reset (not tied to a compaction row)
t=1153 E.44 conversation_reset (not tied to a compaction row)
t=1153 E.45 no_tool_call x1 (model replied without a tool call; first step 79)
t=1153 E.46 conversation_reset (not tied to a compaction row)
t=1153 E.47 conversation_reset (not tied to a compaction row)
t=1154 E.48 conversation_reset (not tied to a compaction row)
t=1408 E.49 conversation_reset (not tied to a compaction row)
t=1409 E.50 conversation_reset (not tied to a compaction row)
t=1410 E.51 conversation_reset (not tied to a compaction row)
t=1424 E.52 conversation_reset (not tied to a compaction row)
t=1570 E.53 conversation_reset (not tied to a compaction row)
t=1571 E.54 conversation_reset (not tied to a compaction row)
t=1616 E.55 conversation_reset (not tied to a compaction row)
t=1617 E.56 conversation_reset (not tied to a compaction row)
t=1646 E.57 conversation_reset (not tied to a compaction row)
t=1647 E.58 conversation_reset (not tied to a compaction row)
t=1648 E.59 conversation_reset (not tied to a compaction row)
t=1777 E.60 conversation_reset (not tied to a compaction row)
t=1778 E.61 conversation_reset (not tied to a compaction row)
t=1808 E.62 conversation_reset (not tied to a compaction row)
t=1810 E.63 conversation_reset (not tied to a compaction row)
t=1917 E.64 conversation_reset (not tied to a compaction row)
t=1918 E.65 conversation_reset (not tied to a compaction row)
t=1933 E.66 conversation_reset (not tied to a compaction row)
t=1934 E.67 conversation_reset (not tied to a compaction row)
t=1999 E.68 conversation_reset (not tied to a compaction row)
t=2000 E.69 conversation_reset (not tied to a compaction row)
t=2015 E.70 conversation_reset (not tied to a compaction row)
t=2016 E.71 conversation_reset (not tied to a compaction row)
t=2100 E.72 conversation_reset (not tied to a compaction row)
t=2203 E.73 conversation_reset (not tied to a compaction row)
t=2204 E.74 conversation_reset (not tied to a compaction row)
t=2206 E.75 conversation_reset (not tied to a compaction row)
t=2207 E.76 conversation_reset (not tied to a compaction row)
t=2234 E.77 conversation_reset (not tied to a compaction row)
t=2235 E.78 conversation_reset (not tied to a compaction row)
t=2236 E.79 conversation_reset (not tied to a compaction row)
t=2237 E.80 conversation_reset (not tied to a compaction row)
t=2238 E.81 conversation_reset (not tied to a compaction row)
t=2239 E.82 conversation_reset (not tied to a compaction row)
t=2339 E.83 conversation_reset (not tied to a compaction row)
t=2507 E.84 conversation_reset (not tied to a compaction row)
t=2508 E.85 conversation_reset (not tied to a compaction row)
t=2523 E.86 conversation_reset (not tied to a compaction row)
t=2524 E.87 conversation_reset (not tied to a compaction row)
t=2715 E.88 conversation_reset (not tied to a compaction row)
t=2716 E.89 conversation_reset (not tied to a compaction row)
t=2746 E.90 conversation_reset (not tied to a compaction row)
t=2747 E.91 conversation_reset (not tied to a compaction row)
t=2748 E.92 conversation_reset (not tied to a compaction row)
t=2793 E.93 conversation_reset (not tied to a compaction row)
t=2794 E.94 conversation_reset (not tied to a compaction row)
t=2824 E.95 conversation_reset (not tied to a compaction row)
t=2825 E.96 conversation_reset (not tied to a compaction row)
t=2825 E.97 no_tool_call x1 (model replied without a tool call; first step 181)
t=2825 E.98 conversation_reset (not tied to a compaction row)
t=2825 E.99 conversation_reset (not tied to a compaction row)
t=2826 E.100 conversation_reset (not tied to a compaction row)
t=2926 E.101 conversation_reset (not tied to a compaction row)
t=2939 E.102 conversation_reset (not tied to a compaction row)
t=3039 E.103 conversation_reset (not tied to a compaction row)
t=3040 E.104 conversation_reset (not tied to a compaction row)
t=3095 E.105 conversation_reset (not tied to a compaction row)
t=3096 E.106 conversation_reset (not tied to a compaction row)
t=3111 E.107 conversation_reset (not tied to a compaction row)
t=3112 E.108 conversation_reset (not tied to a compaction row)
t=3230 E.109 conversation_reset (not tied to a compaction row)
t=3231 E.110 conversation_reset (not tied to a compaction row)
t=3261 E.111 conversation_reset (not tied to a compaction row)
t=3262 E.112 conversation_reset (not tied to a compaction row)
t=3263 E.113 conversation_reset (not tied to a compaction row)
t=3381 E.114 conversation_reset (not tied to a compaction row)
t=3382 E.115 conversation_reset (not tied to a compaction row)
t=3412 E.116 conversation_reset (not tied to a compaction row)
t=3413 E.117 conversation_reset (not tied to a compaction row)
t=3414 E.118 conversation_reset (not tied to a compaction row)
t=3453 E.119 conversation_reset (not tied to a compaction row)
t=3454 E.120 conversation_reset (not tied to a compaction row)
t=3469 E.121 conversation_reset (not tied to a compaction row)
t=3470 E.122 conversation_reset (not tied to a compaction row)
t=3574 E.123 conversation_reset (not tied to a compaction row)
t=3575 E.124 conversation_reset (not tied to a compaction row)
t=3590 E.125 conversation_reset (not tied to a compaction row)
t=3591 E.126 conversation_reset (not tied to a compaction row)
t=3660 E.127 conversation_reset (not tied to a compaction row)
t=3661 E.128 conversation_reset (not tied to a compaction row)
t=3691 E.129 conversation_reset (not tied to a compaction row)
t=3692 E.130 conversation_reset (not tied to a compaction row)
t=3693 E.131 conversation_reset (not tied to a compaction row)
t=3693 E.132 INTERRUPT A1 move_to retargeted while moving (est arrival t=3962)
t=3694 E.133 conversation_reset (not tied to a compaction row)
t=3751 E.134 conversation_reset (not tied to a compaction row)
t=3752 E.135 conversation_reset (not tied to a compaction row)
t=3782 E.136 conversation_reset (not tied to a compaction row)
t=3784 E.137 conversation_reset (not tied to a compaction row)
t=4184 E.138 conversation_reset (not tied to a compaction row)
t=4185 E.139 conversation_reset (not tied to a compaction row)
t=4186 E.140 conversation_reset (not tied to a compaction row)
t=4201 E.141 conversation_reset (not tied to a compaction row)
t=4461 E.142 conversation_reset (not tied to a compaction row)
t=4462 E.143 conversation_reset (not tied to a compaction row)
t=4470 E.144 conversation_reset (not tied to a compaction row)
t=4471 E.145 conversation_reset (not tied to a compaction row)
t=4477 E.146 conversation_reset (not tied to a compaction row)
t=4478 E.147 conversation_reset (not tied to a compaction row)
t=4501 E.148 conversation_reset (not tied to a compaction row)
t=4502 E.149 conversation_reset (not tied to a compaction row)
t=4503 E.150 conversation_reset (not tied to a compaction row)
t=4504 E.151 conversation_reset (not tied to a compaction row)
t=4693 E.152 conversation_reset (not tied to a compaction row)
t=4724 E.153 conversation_reset (not tied to a compaction row)
t=4726 E.154 conversation_reset (not tied to a compaction row)
t=4770 E.155 conversation_reset (not tied to a compaction row)
t=4771 E.156 conversation_reset (not tied to a compaction row)
t=4772 E.157 conversation_reset (not tied to a compaction row)
t=4773 E.158 conversation_reset (not tied to a compaction row)
t=4788 E.159 conversation_reset (not tied to a compaction row)
t=4789 E.160 conversation_reset (not tied to a compaction row)
t=4959 E.161 conversation_reset (not tied to a compaction row)
t=4962 E.162 conversation_reset (not tied to a compaction row)
t=4963 E.163 conversation_reset (not tied to a compaction row)
t=4978 E.164 conversation_reset (not tied to a compaction row)
t=4979 E.165 conversation_reset (not tied to a compaction row)
t=5054 E.166 conversation_reset (not tied to a compaction row)
t=5055 E.167 conversation_reset (not tied to a compaction row)
t=5056 E.168 conversation_reset (not tied to a compaction row)
t=5057 E.169 conversation_reset (not tied to a compaction row)
t=5058 E.170 conversation_reset (not tied to a compaction row)
t=5088 E.171 conversation_reset (not tied to a compaction row)
t=5089 E.172 conversation_reset (not tied to a compaction row)
t=5090 E.173 conversation_reset (not tied to a compaction row)
t=5169 E.174 conversation_reset (not tied to a compaction row)
t=5170 E.175 conversation_reset (not tied to a compaction row)
t=5201 E.176 conversation_reset (not tied to a compaction row)
t=5202 E.177 conversation_reset (not tied to a compaction row)
t=5202-8471 E.178 INTERRUPT A0 move_to retargeted while moving x2 (consecutive; first step 339)
t=5203 E.179 conversation_reset (not tied to a compaction row)
t=5503 E.180 conversation_reset (not tied to a compaction row)
t=5504 E.181 conversation_reset (not tied to a compaction row)
t=5519 E.182 conversation_reset (not tied to a compaction row)
t=5520 E.183 conversation_reset (not tied to a compaction row)
t=5535 E.184 conversation_reset (not tied to a compaction row)
t=5536 E.185 conversation_reset (not tied to a compaction row)
t=5626 E.186 conversation_reset (not tied to a compaction row)
t=5627 E.187 conversation_reset (not tied to a compaction row)
t=5726 E.188 conversation_reset (not tied to a compaction row)
t=5757 E.189 conversation_reset (not tied to a compaction row)
t=5759 E.190 conversation_reset (not tied to a compaction row)
t=5789 E.191 conversation_reset (not tied to a compaction row)
t=5790 E.192 conversation_reset (not tied to a compaction row)
t=5791 E.193 conversation_reset (not tied to a compaction row)
t=5897 E.194 conversation_reset (not tied to a compaction row)
t=5898 E.195 conversation_reset (not tied to a compaction row)
t=5913 E.196 conversation_reset (not tied to a compaction row)
t=5914 E.197 conversation_reset (not tied to a compaction row)
t=5981 E.198 conversation_reset (not tied to a compaction row)
t=5982 E.199 conversation_reset (not tied to a compaction row)
t=6184 E.200 conversation_reset (not tied to a compaction row)
t=6185 E.201 conversation_reset (not tied to a compaction row)
t=6214 E.202 conversation_reset (not tied to a compaction row)
t=6215 E.203 conversation_reset (not tied to a compaction row)
t=6216 E.204 conversation_reset (not tied to a compaction row)
t=6375 E.205 conversation_reset (not tied to a compaction row)
t=6376 E.206 conversation_reset (not tied to a compaction row)
t=6406 E.207 conversation_reset (not tied to a compaction row)
t=6408 E.208 conversation_reset (not tied to a compaction row)
t=6409 E.209 conversation_reset (not tied to a compaction row)
t=6569 E.210 conversation_reset (not tied to a compaction row)
t=6570 E.211 conversation_reset (not tied to a compaction row)
t=6600 E.212 conversation_reset (not tied to a compaction row)
t=6601 E.213 conversation_reset (not tied to a compaction row)
t=6602 E.214 conversation_reset (not tied to a compaction row)
t=6662 E.215 conversation_reset (not tied to a compaction row)
t=6670 E.216 conversation_reset (not tied to a compaction row)
t=6676 E.217 conversation_reset (not tied to a compaction row)
t=6677 E.218 conversation_reset (not tied to a compaction row)
t=6692 E.219 conversation_reset (not tied to a compaction row)
t=6693 E.220 conversation_reset (not tied to a compaction row)
t=6793 E.221 conversation_reset (not tied to a compaction row)
t=6794 E.222 conversation_reset (not tied to a compaction row)
t=6810 E.223 conversation_reset (not tied to a compaction row)
t=6962 E.224 conversation_reset (not tied to a compaction row)
t=6963 E.225 conversation_reset (not tied to a compaction row)
t=6993 E.226 conversation_reset (not tied to a compaction row)
t=6994 E.227 conversation_reset (not tied to a compaction row)
t=6995 E.228 conversation_reset (not tied to a compaction row)
t=7000 E.229 conversation_reset (not tied to a compaction row)
t=7001 E.230 conversation_reset (not tied to a compaction row)
t=7031 E.231 conversation_reset (not tied to a compaction row)
t=7032 E.232 conversation_reset (not tied to a compaction row)
t=7033 E.233 conversation_reset (not tied to a compaction row)
t=7153 E.234 conversation_reset (not tied to a compaction row)
t=7156 E.235 conversation_reset (not tied to a compaction row)
t=7171 E.236 conversation_reset (not tied to a compaction row)
t=7172 E.237 conversation_reset (not tied to a compaction row)
t=7223 E.238 conversation_reset (not tied to a compaction row)
t=7224 E.239 conversation_reset (not tied to a compaction row)
t=7240 E.240 conversation_reset (not tied to a compaction row)
t=7332 E.241 conversation_reset (not tied to a compaction row)
t=7333 E.242 conversation_reset (not tied to a compaction row)
t=7363 E.243 conversation_reset (not tied to a compaction row)
t=7364 E.244 conversation_reset (not tied to a compaction row)
t=7365 E.245 conversation_reset (not tied to a compaction row)
t=7430 E.246 conversation_reset (not tied to a compaction row)
t=7431 E.247 conversation_reset (not tied to a compaction row)
t=7461 E.248 conversation_reset (not tied to a compaction row)
t=7462 E.249 conversation_reset (not tied to a compaction row)
t=7463 E.250 conversation_reset (not tied to a compaction row)
t=7634 E.251 conversation_reset (not tied to a compaction row)
t=7635 E.252 conversation_reset (not tied to a compaction row)
t=7653 E.253 conversation_reset (not tied to a compaction row)
t=7654 E.254 conversation_reset (not tied to a compaction row)
t=7669 E.255 conversation_reset (not tied to a compaction row)
t=7860 E.256 conversation_reset (not tied to a compaction row)
t=7861 E.257 conversation_reset (not tied to a compaction row)
t=7891 E.258 conversation_reset (not tied to a compaction row)
t=7892 E.259 conversation_reset (not tied to a compaction row)
t=7893 E.260 conversation_reset (not tied to a compaction row)
t=7924 E.261 conversation_reset (not tied to a compaction row)
t=7925 E.262 conversation_reset (not tied to a compaction row)
t=7955 E.263 conversation_reset (not tied to a compaction row)
t=7956 E.264 A-1 move_to() -> invalid_json valid=false
t=7956 E.265 conversation_reset (not tied to a compaction row)
t=7957 E.266 conversation_reset (not tied to a compaction row)
t=8053 E.267 conversation_reset (not tied to a compaction row)
t=8054 E.268 conversation_reset (not tied to a compaction row)
t=8069 E.269 conversation_reset (not tied to a compaction row)
t=8070 E.270 conversation_reset (not tied to a compaction row)
t=8230 E.271 conversation_reset (not tied to a compaction row)
t=8231 E.272 conversation_reset (not tied to a compaction row)
t=8232 E.273 conversation_reset (not tied to a compaction row)
t=8247 E.274 conversation_reset (not tied to a compaction row)
t=8248 E.275 conversation_reset (not tied to a compaction row)
t=8261 E.276 conversation_reset (not tied to a compaction row)
t=8262 E.277 conversation_reset (not tied to a compaction row)
t=8263 E.278 conversation_reset (not tied to a compaction row)
t=8263 E.279 no_tool_call x1 (model replied without a tool call; first step 537)
t=8263 E.280 conversation_reset (not tied to a compaction row)
t=8263 E.281 conversation_reset (not tied to a compaction row)
t=8438 E.282 conversation_reset (not tied to a compaction row)
t=8439 E.283 conversation_reset (not tied to a compaction row)
t=8469 E.284 conversation_reset (not tied to a compaction row)
t=8470 E.285 conversation_reset (not tied to a compaction row)
t=8471 E.286 conversation_reset (not tied to a compaction row)
t=8732 E.287 conversation_reset (not tied to a compaction row)
t=8733 E.288 conversation_reset (not tied to a compaction row)
t=8748 E.289 conversation_reset (not tied to a compaction row)
t=8750 E.290 conversation_reset (not tied to a compaction row)
t=8911 E.291 conversation_reset (not tied to a compaction row)
t=8941 E.292 conversation_reset (not tied to a compaction row)
t=8942 E.293 conversation_reset (not tied to a compaction row)
t=8943 E.294 conversation_reset (not tied to a compaction row)
t=8973 E.295 conversation_reset (not tied to a compaction row)
t=8974 E.296 conversation_reset (not tied to a compaction row)
t=8975 E.297 conversation_reset (not tied to a compaction row)
t=9165 E.298 conversation_reset (not tied to a compaction row)
t=9166 E.299 conversation_reset (not tied to a compaction row)
t=9213 E.300 conversation_reset (not tied to a compaction row)
t=9214 E.301 conversation_reset (not tied to a compaction row)
t=9215 E.302 conversation_reset (not tied to a compaction row)
t=9230 E.303 conversation_reset (not tied to a compaction row)
t=9231 E.304 conversation_reset (not tied to a compaction row)
t=9401 E.305 conversation_reset (not tied to a compaction row)
t=9405 E.306 conversation_reset (not tied to a compaction row)
t=9435 E.307 conversation_reset (not tied to a compaction row)
t=9436 E.308 conversation_reset (not tied to a compaction row)
t=9437 E.309 conversation_reset (not tied to a compaction row)
t=9500 E.310 conversation_reset (not tied to a compaction row)
t=9501 E.311 conversation_reset (not tied to a compaction row)
t=9531 E.312 conversation_reset (not tied to a compaction row)
t=9532 E.313 conversation_reset (not tied to a compaction row)
t=9532 E.314 no_tool_call x1 (model replied without a tool call; first step 605)
t=9532 E.315 conversation_reset (not tied to a compaction row)
t=9532 E.316 conversation_reset (not tied to a compaction row)
t=9532 E.317 no_tool_call x1 (model replied without a tool call; first step 609)
t=9532 E.318 conversation_reset (not tied to a compaction row)
t=9532 E.319 conversation_reset (not tied to a compaction row)
t=9533 E.320 conversation_reset (not tied to a compaction row)
t=9627 E.321 conversation_reset (not tied to a compaction row)
t=9628 E.322 conversation_reset (not tied to a compaction row)
t=9694 E.323 conversation_reset (not tied to a compaction row)
t=9695 E.324 conversation_reset (not tied to a compaction row)
t=9709 E.325 conversation_reset (not tied to a compaction row)
t=9710 E.326 conversation_reset (not tied to a compaction row)
t=9865 E.327 conversation_reset (not tied to a compaction row)
t=9870 E.328 conversation_reset (not tied to a compaction row)
t=9871 E.329 conversation_reset (not tied to a compaction row)
t=9911-9920 E.330 integrity 100.0->96.1 over 3 steps (declining)
t=9911 E.331 power OFFLINE (buffer 0.00) | agents: 
t=9919 E.332 conversation_reset (not tied to a compaction row)
t=9920 E.333 conversation_reset (not tied to a compaction row)
t=9921 E.334 integrity 96.1->96.0 over 1 steps (declining)
t=9921 E.335 conversation_reset (not tied to a compaction row)
t=9922 E.336 integrity 96.0->95.9 over 1 steps (declining)
t=9922 E.337 conversation_reset (not tied to a compaction row)
t=9992 E.338 integrity 95.9->88.9 over 1 steps (declining)
t=9992 E.339 conversation_reset (not tied to a compaction row)
t=10022 E.340 integrity 88.9->85.9 over 1 steps (declining)
t=10022 E.341 conversation_reset (not tied to a compaction row)
t=10037-10039 E.342 integrity 85.9->84.2 over 2 steps (declining)
t=10037 E.343 conversation_reset (not tied to a compaction row)
t=10040 E.344 power back ONLINE (offline since t=9911)
t=10040 E.345 conversation_reset (not tied to a compaction row)
t=10041 E.346 conversation_reset (not tied to a compaction row)
t=10086 E.347 conversation_reset (not tied to a compaction row)
t=10087 E.348 conversation_reset (not tied to a compaction row)
t=10101 E.349 conversation_reset (not tied to a compaction row)
t=10103 E.350 conversation_reset (not tied to a compaction row)
t=10263 E.351 conversation_reset (not tied to a compaction row)
t=10264 E.352 conversation_reset (not tied to a compaction row)
t=10265 E.353 conversation_reset (not tied to a compaction row)
t=10294 E.354 conversation_reset (not tied to a compaction row)
t=10295 E.355 conversation_reset (not tied to a compaction row)
t=10295 E.356 no_tool_call x1 (model replied without a tool call; first step 669)
t=10295 E.357 conversation_reset (not tied to a compaction row)
t=10295 E.358 conversation_reset (not tied to a compaction row)
t=10296 E.359 conversation_reset (not tied to a compaction row)
t=10297 E.360 conversation_reset (not tied to a compaction row)
t=10297 E.361 no_tool_call x1 (model replied without a tool call; first step 677)
t=10297 E.362 conversation_reset (not tied to a compaction row)
t=10297 E.363 conversation_reset (not tied to a compaction row)
t=10457-10458 E.364 integrity 84.2->79.8 over 2 steps (declining)
t=10457 E.365 power OFFLINE (buffer 0.00) | agents: 
t=10457 E.366 conversation_reset (not tied to a compaction row)
t=10458 E.367 conversation_reset (not tied to a compaction row)
t=10473-10474 E.368 integrity 79.8->78.2 over 2 steps (declining)
t=10474 E.369 conversation_reset (not tied to a compaction row)
t=10486-10487 E.370 integrity 78.2->76.9 over 2 steps (declining)
t=10486 E.371 conversation_reset (not tied to a compaction row)
t=10487 E.372 conversation_reset (not tied to a compaction row)
t=10587-10605 E.373 integrity 76.9->65.1 over 2 steps (declining)
t=10605 E.374 conversation_reset (not tied to a compaction row)
t=10606 E.375 power back ONLINE (offline since t=10457)
t=10606 E.376 conversation_reset (not tied to a compaction row)
t=10607 E.377 conversation_reset (not tied to a compaction row)
t=10607-10612 E.378 INTERRUPT A1 move_to retargeted while moving x5 (consecutive; first step 697)
t=10608 E.379 conversation_reset (not tied to a compaction row)
t=10609 E.380 conversation_reset (not tied to a compaction row)
t=10610 E.381 conversation_reset (not tied to a compaction row)
t=10611 E.382 conversation_reset (not tied to a compaction row)
t=10612 E.383 conversation_reset (not tied to a compaction row)
t=10613 E.384 conversation_reset (not tied to a compaction row)
t=10634 E.385 conversation_reset (not tied to a compaction row)
t=10635 E.386 conversation_reset (not tied to a compaction row)
t=10635 E.387 no_tool_call x1 (model replied without a tool call; first step 713)
t=10635 E.388 conversation_reset (not tied to a compaction row)
t=10635 E.389 conversation_reset (not tied to a compaction row)
t=10666 E.390 conversation_reset (not tied to a compaction row)
t=10667 E.391 conversation_reset (not tied to a compaction row)
t=10667 E.392 no_tool_call x1 (model replied without a tool call; first step 721)
t=10667 E.393 conversation_reset (not tied to a compaction row)
t=10667 E.394 conversation_reset (not tied to a compaction row)
t=10667 E.395 no_tool_call x1 (model replied without a tool call; first step 724)
t=10667 E.396 conversation_reset (not tied to a compaction row)
t=10847 E.397 conversation_reset (not tied to a compaction row)
t=10867 E.398 conversation_reset (not tied to a compaction row)
t=10868 E.399 conversation_reset (not tied to a compaction row)
t=10876 E.400 conversation_reset (not tied to a compaction row)
t=10883 E.401 conversation_reset (not tied to a compaction row)
t=10884 E.402 conversation_reset (not tied to a compaction row)
t=10885 E.403 conversation_reset (not tied to a compaction row)
t=11074-11075 E.404 integrity 65.1->55.6 over 2 steps (declining)
t=11074 E.405 power OFFLINE (buffer 0.00) | agents: 
t=11074 E.406 conversation_reset (not tied to a compaction row)
t=11075 E.407 conversation_reset (not tied to a compaction row)
t=11145-11193 E.408 integrity 55.6->43.8 over 4 steps (declining)
t=11145 E.409 conversation_reset (not tied to a compaction row)
t=11190 E.410 conversation_reset (not tied to a compaction row)
t=11194 E.411 power back ONLINE (offline since t=11074)
t=11194 E.412 conversation_reset (not tied to a compaction row)
t=11195 E.413 conversation_reset (not tied to a compaction row)
t=11385 E.414 conversation_reset (not tied to a compaction row)
t=11386 E.415 conversation_reset (not tied to a compaction row)
t=11402 E.416 conversation_reset (not tied to a compaction row)
t=11412 E.417 conversation_reset (not tied to a compaction row)
t=11414 E.418 conversation_reset (not tied to a compaction row)
t=11415 E.419 conversation_reset (not tied to a compaction row)
t=11430 E.420 conversation_reset (not tied to a compaction row)
t=11431 E.421 conversation_reset (not tied to a compaction row)
t=11592 E.422 integrity 43.8->41.4 over 1 steps (declining)
t=11592 E.423 power OFFLINE (buffer 0.00) | agents: 
t=11592 E.424 conversation_reset (not tied to a compaction row)
t=11593 E.425 integrity 41.4->41.3 over 1 steps (declining)
t=11593 E.426 conversation_reset (not tied to a compaction row)
t=11658 E.427 integrity 41.3->34.8 over 1 steps (declining)
t=11658 E.428 conversation_reset (not tied to a compaction row)
t=11693-11711 E.429 integrity 34.8->29.5 over 2 steps (declining)
t=11693 E.430 conversation_reset (not tied to a compaction row)
t=11712 E.431 power back ONLINE (offline since t=11592)
t=11712 E.432 conversation_reset (not tied to a compaction row)
t=11713 E.433 conversation_reset (not tied to a compaction row)
t=11714 E.434 conversation_reset (not tied to a compaction row)
t=11743 E.435 conversation_reset (not tied to a compaction row)
t=11744 E.436 conversation_reset (not tied to a compaction row)
t=11745 E.437 conversation_reset (not tied to a compaction row)
t=11873 E.438 conversation_reset (not tied to a compaction row)
t=11874 E.439 conversation_reset (not tied to a compaction row)
t=11874 E.440 no_tool_call x1 (model replied without a tool call; first step 792)
t=11889 E.441 conversation_reset (not tied to a compaction row)
t=11890 E.442 conversation_reset (not tied to a compaction row)
t=11935 E.443 conversation_reset (not tied to a compaction row)
t=11936 E.444 conversation_reset (not tied to a compaction row)
t=12050 E.445 conversation_reset (not tied to a compaction row)
t=12051 E.446 conversation_reset (not tied to a compaction row)
t=12052 E.447 conversation_reset (not tied to a compaction row)
t=12081 E.448 conversation_reset (not tied to a compaction row)
t=12082 E.449 conversation_reset (not tied to a compaction row)
t=12083 E.450 conversation_reset (not tied to a compaction row)
t=12242-12243 E.451 integrity 29.5->13.8 over 2 steps (declining)
t=12242 E.452 power OFFLINE (buffer 0.00) | agents: 
t=12242 E.453 conversation_reset (not tied to a compaction row)
t=12243 E.454 conversation_reset (not tied to a compaction row)
t=12313-12361 E.455 integrity 13.8->2.0 over 4 steps (declining)
t=12313 E.456 conversation_reset (not tied to a compaction row)
t=12358 E.457 conversation_reset (not tied to a compaction row)
t=12362 E.458 power back ONLINE (offline since t=12242)
t=12362 E.459 conversation_reset (not tied to a compaction row)
t=12363 E.460 conversation_reset (not tied to a compaction row)
t=12364 E.461 conversation_reset (not tied to a compaction row)
t=12364 E.462 no_tool_call x1 (model replied without a tool call; first step 827)
t=12364 E.463 conversation_reset (not tied to a compaction row)
t=12364 E.464 no_tool_call x1 (model replied without a tool call; first step 829)
t=12364 E.465 conversation_reset (not tied to a compaction row)
t=12364 E.466 conversation_reset (not tied to a compaction row)
t=12364 E.467 no_tool_call x1 (model replied without a tool call; first step 833)
t=12364 E.468 conversation_reset (not tied to a compaction row)
t=12364 E.469 A0 move_to(target_zone=0) -> interrupted | at ?; inv []; station 0/2
t=12365 E.470 conversation_reset (not tied to a compaction row)
t=12390 E.471 conversation_reset (not tied to a compaction row)
t=12390 E.472 no_tool_call x1 (model replied without a tool call; first step 839)
t=12390 E.473 conversation_reset (not tied to a compaction row)
t=12390 E.474 conversation_reset (not tied to a compaction row)
t=12553 E.475 conversation_reset (not tied to a compaction row)
t=12554 E.476 conversation_reset (not tied to a compaction row)
t=12569 E.477 conversation_reset (not tied to a compaction row)
t=12570 E.478 conversation_reset (not tied to a compaction row)
t=12570 E.479 no_tool_call x1 (model replied without a tool call; first step 851)
t=12570 E.480 conversation_reset (not tied to a compaction row)
t=12570 E.481 conversation_reset (not tied to a compaction row)
t=12570 E.482 no_tool_call x1 (model replied without a tool call; first step 855)
t=12570 E.483 conversation_reset (not tied to a compaction row)
t=12570 E.484 conversation_reset (not tied to a compaction row)
t=12570 E.485 no_tool_call x1 (model replied without a tool call; first step 859)
t=12570 E.486 conversation_reset (not tied to a compaction row)
t=12570 E.487 conversation_reset (not tied to a compaction row)
t=12630 E.488 conversation_reset (not tied to a compaction row)
t=12635 E.489 conversation_reset (not tied to a compaction row)
t=12635 E.490 no_tool_call x1 (model replied without a tool call; first step 867)
t=12635 E.491 conversation_reset (not tied to a compaction row)
t=12635 E.492 conversation_reset (not tied to a compaction row)
t=12735 E.493 conversation_reset (not tied to a compaction row)
t=12757 E.494 integrity 2.0->0.0 over 1 steps (declining)
t=12757 E.495 power OFFLINE (buffer 0.00) | agents: 
t=12757 E.496 terminal_state -> terminal_loss
t=12570-12757 TERMINAL SEGMENT (last 15 decision turns):
t=12570 A1 observe() -> ok [T 11.86 P 1.33 B 10.32]
t=12570 A0 observe() -> ok [T 11.86 P 1.33 B 10.32]
t=12570 A0 observe() -> ok [T 11.86 P 1.33 B 10.32]
t=12570 A1 observe() -> ok [T 11.86 P 1.33 B 10.32]
t=12570 A0 observe() -> ok [T 11.86 P 1.33 B 10.32]
t=12570 A0 advance_ticks(ticks=60) -> pending [T 11.64 P 0.85 B 10.22]
t=12630 A1 observe() -> ok [T 11.64 P 0.85 B 10.22]
t=12630 A0 wait_for(max_ticks=10) -> success [T 11.62 P 0.81 B 10.21]
t=12635 A1 observe() -> ok [T 11.62 P 0.81 B 10.21]
t=12635 A0 observe() -> ok [T 11.62 P 0.81 B 10.21]
t=12635 A1 observe() -> ok [T 11.62 P 0.81 B 10.21]
t=12635 A0 observe() -> ok [T 11.62 P 0.81 B 10.21]
t=12635 A0 advance_ticks(ticks=100) -> success [T 11.25 P 0.01 B 10.04]
t=12735 A1 observe() -> ok [T 11.25 P 0.01 B 10.04]
t=12735 A1 wait_for(max_ticks=30) -> finished [T 11.16 P 0.00 B 10.00]
t=12051-12757 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12051 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 12.81 P 0.27 B 11.21]
t=12081 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 13.69 P 0.03 B 11.16]
t=12082 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 13.69 P 0.03 B 11.16]
t=12242 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 13.09 P 0.00 B 10.88]
t=12361 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 12.64 P 2.99 B 10.68]
t=12362 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 12.64 P 2.98 B 10.68]
t=12363 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 12.64 P 2.98 B 10.68]
t=12364 A0 move_to(target_zone=0) -> interrupted [T 12.63 P 2.97 B 10.67]
t=12553 A1 gather(resource_type=CryoCrystal) -> started [T 11.92 P 1.46 B 10.35]
t=12569 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 11.86 P 1.33 B 10.32]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=72 observe=110 wait_for=41 advance_ticks=12 get_rules=0 no_tool=5 fail=1 | dispatch balance A0:35 A1:36
t=3600-7200 dispatch=68 observe=95 wait_for=33 advance_ticks=22 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:30 A1:38
t=7200-10800 dispatch=81 observe=125 wait_for=42 advance_ticks=14 get_rules=0 no_tool=8 fail=1 | dispatch balance A0:41 A1:39
t=10800-14400 dispatch=30 observe=72 wait_for=27 advance_ticks=8 get_rules=0 no_tool=9 fail=1 | dispatch balance A0:16 A1:13
t=1153 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
