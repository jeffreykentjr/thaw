## H. HEADER
t=0-13383 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s6_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=6
t=0-13383 outcome=loss survival=13383/18000 realized_gap=46.54 cv=1.39 turns: decision=1035 dispatch=279 dispatch_all=280 observe=471 clock=278 get_rules=0 no_tool=4 fail=75
t=0-13383 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=15.460 censored=None infra_excluded=False
t=0-13383 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-13383 digest_version=1.1 est_tokens=15474 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1720 10% T=21.6/100 P=23.2/100 B=21.0/100 I=100.0
t=3526 20% T=25.8/100 P=17.8/100 B=21.9/100 I=100.0
t=5337 30% T=28.0/100 P=15.3/100 B=20.8/100 I=100.0
t=7200 40% T=27.0/100 P=9.4/100 B=21.6/100 I=100.0
t=8972 50% T=27.4/100 P=7.3/100 B=20.5/100 I=100.0
t=10722 60% T=23.8/100 P=2.3/100 B=21.5/100 I=100.0
t=12455 70% T=23.3/100 P=2.0/100 B=18.5/100 I=67.9
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=7167 power first < 10% of max (9.70/100)
t=1 biofilter first < 25% of max (20.00/100)
t=11784-11904 power OFFLINE 120t | at onset: 
t=12334-12454 power OFFLINE 120t | at onset: 
t=12705-13383 power OFFLINE until death/horizon | at onset: 
t=11784 integrity first < 100 (97.30)
t=13383 integrity floor 0.00
t=13383 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-696 A0.C1 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 17.5->20.5] deposit x1 biofilter [B 18.8->20.8] | idle 328t in 2 spans (long: t=363-632) | turns: 8 dispatch, 8 observe, 10 clock, 0 fail
t=697-1066 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->21.0] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=1067-1719 A0.C3 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 18.7->21.7] deposit x1 biofilter [B 19.0->21.0] | idle 269t in 1 spans (long: t=1386-1655) | turns: 8 dispatch, 22 observe, 6 clock, 0 fail
t=1720-2355 A0.C4 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 19.3->22.3] deposit x1 biofilter [B 19.9->21.9] | idle 269t in 1 spans (long: t=2021-2290) | turns: 8 dispatch, 10 observe, 9 clock, 0 fail
t=2356-2725 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->22.8] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=2726-3095 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.4->23.4] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3096-3522 A0.C7 Z0>Z2 ?t | gather x2 GeothermalOre node9 ore/? | >Z0 ?t | process x2 | deposit x2 thermal [T 21.9->25.8] | idle 160t in 1 spans | turns: 8 dispatch, 5 observe, 6 clock, 0 fail
t=3523-4111 A0.C8 Z0>Z1>Z2>Z2 ?t | RETARGET t=3524>Z2,t=3525>Z2 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.6->26.6] | idle 376t in 2 spans (long: t=3809-4078) | turns: 8 dispatch, 10 observe, 5 clock, 0 fail
t=4112-4698 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.4->27.4] | idle 269t in 1 spans (long: t=4397-4666) | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=4699-5336 A0.C10 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 25.1->28.1] deposit x1 biofilter [B 18.8->20.8] | idle 270t in 1 spans (long: t=5002-5272) | turns: 8 dispatch, 9 observe, 6 clock, 0 fail
t=5337-5767 A0.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.9->14.9] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=5768-6416 A0.C12 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 27.1->30.1] deposit x1 biofilter [B 18.9->20.9] | idle 269t in 1 spans (long: t=6083-6352) | turns: 8 dispatch, 11 observe, 5 clock, 0 fail
t=6417-7006 A0.C13 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.9->21.9] | idle 269t in 1 spans (long: t=6705-6974) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=7007-7392 A0.C14 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.3->28.3] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=7393-7980 A0.C15 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.1->29.1] | idle 269t in 1 spans (long: t=7679-7948) | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=7981-8568 A0.C16 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.2->21.2] | idle 269t in 1 spans (long: t=8267-8536) | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=8569-8956 A0.C17 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.4->27.4] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=8957-9544 A0.C18 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.5->21.5] | idle 269t in 1 spans (long: t=9243-9512) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=9545-10132 A0.C19 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.0->26.0] | idle 269t in 1 spans (long: t=9831-10100) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=10133-10721 A0.C20 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.5->21.5] | idle 269t in 1 spans (long: t=10419-10688) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=10722-11309 A0.C21 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.6->24.6] | idle 269t in 1 spans (long: t=11008-11277) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=11310-11937 A0.C22 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->25.2] | idle 309t in 1 spans (long: t=11595-11904) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=11938-12649 A0.C23 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.2->20.2] | idle 381t in 2 spans (long: t=12336-12605) | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=12650-13110 A0.C24 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->22.8] | idle 218t in 2 spans | turns: 5 dispatch, 67 observe, 6 clock, 0 fail
t=13111-13383 A0.C25 Z0>Z3>Z1>Z1 ?t | RETARGET t=13112>Z1,t=13113>Z1 | ABORTED no gather | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-13383 A0 SUMMARY cycles=25 slots/trip={0: 1, 1: 18, 2: 6} lane_mix={'thermal': 18, 'biofilter': 10, '?': 1, 'power': 1} mean_cycle=534t idle=5991t (44.8% of survival; threshold 25t of loop 500t) turns={'observe': 263, 'move_to': 54, 'advance_ticks': 44, 'gather': 30, 'wait_for': 74, 'process': 30, 'deposit': 30}
t=3-432 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.6->24.5] | idle 190t in 1 spans | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=433-890 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.9->23.9] | idle 192t in 1 spans | turns: 5 dispatch, 10 observe, 1 clock, 0 fail
t=891-1370 A1.C3 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x2 | deposit x2 power [P 20.3->26.1] | idle 190t in 1 spans | turns: 8 dispatch, 7 observe, 5 clock, 0 fail
t=1371-2118 A1.C4 Z0>Z2>Z3>Z3>Z3 ?t | RETARGET t=1387>Z3,t=1388>Z3,t=1389>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.1->23.1] | idle 490t in 2 spans (long: t=1579-1880) | turns: 8 dispatch, 21 observe, 7 clock, 0 fail
t=2119-2641 A1.C5 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x2 | deposit x2 power [P 19.1->24.9] | idle 235t in 2 spans | turns: 8 dispatch, 6 observe, 5 clock, 0 fail
t=2642-3228 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 20.4->22.4] | idle 269t in 1 spans (long: t=2927-3196) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=3229-3744 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.1->19.1] | idle 276t in 3 spans | turns: 5 dispatch, 13 observe, 2 clock, 0 fail
t=3745-4333 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.4->17.4] | idle 334t in 2 spans | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=4334-4763 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.9->16.9] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=4764-5273 A1.C10 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | process x1 | deposit x1 power [P 12.9->15.8] | idle 239t in 2 spans | turns: 5 dispatch, 6 observe, 2 clock, 1 fail
t=5274-5861 A1.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.0->29.0] | idle 269t in 1 spans (long: t=5560-5829) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=5862-6295 A1.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.7->13.7] | idle 195t in 1 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=6296-6725 A1.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.2->13.2] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 5 clock, 0 fail
t=6726-7230 A1.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.2->12.2] | idle 249t in 2 spans | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=7231-7663 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.8->11.8] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=7664-8092 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.3->11.3] | idle 189t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=8093-8761 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.0->9.0] | idle 429t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=8762-9194 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.5->8.5] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=9195-9736 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.2->7.2] | idle 302t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=9737-10324 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.5->5.5] | idle 349t in 2 spans | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=10325-10943 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.5->3.5] | idle 364t in 2 spans | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=10944-11372 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.1->3.1] | idle 189t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=11373-11936 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 280t in 3 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=11937-12454 A1.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->2.0] | idle 248t in 2 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=12455-13383 A1.C25 Z0>Z3>Z3>Z3 ?t | RETARGET t=12649>Z3,t=13004>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 538t in 6 spans | turns: 6 dispatch, 18 observe, 72 clock, 74 fail
t=0-13383 A1 SUMMARY cycles=25 slots/trip={1: 22, 2: 3} lane_mix={'power': 23, '?': 3, 'biofilter': 1, 'thermal': 1} mean_cycle=534t idle=6776t (50.6% of survival; threshold 25t of loop 500t) turns={'observe': 208, 'move_to': 55, 'advance_ticks': 86, 'gather': 34, 'wait_for': 74, 'process': 27, 'deposit': 26}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 265/286 dispatch turns (basis action already ended: 176; arrival bets while basis showed en route: 89; failed among stale: 4; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=193 E.4 conversation_reset (not tied to a compaction row)
t=209 E.5 conversation_reset (not tied to a compaction row)
t=210 E.6 conversation_reset (not tied to a compaction row)
t=331 E.7 conversation_reset (not tied to a compaction row)
t=347 E.8 conversation_reset (not tied to a compaction row)
t=361 E.9 conversation_reset (not tied to a compaction row)
t=363 E.10 conversation_reset (not tied to a compaction row)
t=400 E.11 conversation_reset (not tied to a compaction row)
t=401 E.12 conversation_reset (not tied to a compaction row)
t=431 E.13 conversation_reset (not tied to a compaction row)
t=432 E.14 conversation_reset (not tied to a compaction row)
t=433 E.15 conversation_reset (not tied to a compaction row)
t=533 E.16 conversation_reset (not tied to a compaction row)
t=623 E.17 conversation_reset (not tied to a compaction row)
t=633 E.18 conversation_reset (not tied to a compaction row)
t=634 E.19 conversation_reset (not tied to a compaction row)
t=649 E.20 conversation_reset (not tied to a compaction row)
t=664 E.21 conversation_reset (not tied to a compaction row)
t=665 E.22 conversation_reset (not tied to a compaction row)
t=666 E.23 conversation_reset (not tied to a compaction row)
t=695 E.24 conversation_reset (not tied to a compaction row)
t=696 E.25 conversation_reset (not tied to a compaction row)
t=697 E.26 conversation_reset (not tied to a compaction row)
t=857 E.27 conversation_reset (not tied to a compaction row)
t=858 E.28 conversation_reset (not tied to a compaction row)
t=859 E.29 conversation_reset (not tied to a compaction row)
t=874 E.30 conversation_reset (not tied to a compaction row)
t=889 E.31 conversation_reset (not tied to a compaction row)
t=890 E.32 conversation_reset (not tied to a compaction row)
t=891 E.33 conversation_reset (not tied to a compaction row)
t=1031 E.34 conversation_reset (not tied to a compaction row)
t=1034 E.35 conversation_reset (not tied to a compaction row)
t=1035 E.36 conversation_reset (not tied to a compaction row)
t=1065 E.37 conversation_reset (not tied to a compaction row)
t=1066 E.38 conversation_reset (not tied to a compaction row)
t=1067 E.39 conversation_reset (not tied to a compaction row)
t=1081 E.40 conversation_reset (not tied to a compaction row)
t=1097 E.41 conversation_reset (not tied to a compaction row)
t=1098 E.42 conversation_reset (not tied to a compaction row)
t=1113 E.43 conversation_reset (not tied to a compaction row)
t=1114 E.44 conversation_reset (not tied to a compaction row)
t=1304 E.45 conversation_reset (not tied to a compaction row)
t=1305 E.46 conversation_reset (not tied to a compaction row)
t=1335 E.47 conversation_reset (not tied to a compaction row)
t=1336 E.48 conversation_reset (not tied to a compaction row)
t=1337 E.49 conversation_reset (not tied to a compaction row)
t=1338 E.50 conversation_reset (not tied to a compaction row)
t=1368 E.51 conversation_reset (not tied to a compaction row)
t=1369 E.52 conversation_reset (not tied to a compaction row)
t=1370 E.53 conversation_reset (not tied to a compaction row)
t=1385 E.54 conversation_reset (not tied to a compaction row)
t=1386 E.55 conversation_reset (not tied to a compaction row)
t=1386-1388 E.56 INTERRUPT A1 move_to retargeted while moving x3 (consecutive; first step 109)
t=1387 E.57 conversation_reset (not tied to a compaction row)
t=1388 E.58 conversation_reset (not tied to a compaction row)
t=1389 E.59 conversation_reset (not tied to a compaction row)
t=1389 E.60 no_tool_call x1 (model replied without a tool call; first step 115)
t=1389 E.61 conversation_reset (not tied to a compaction row)
t=1389 E.62 conversation_reset (not tied to a compaction row)
t=1389 E.63 A-1 wait_for() -> invalid_json valid=false
t=1389 E.64 conversation_reset (not tied to a compaction row)
t=1389 E.65 conversation_reset (not tied to a compaction row)
t=1549 E.66 conversation_reset (not tied to a compaction row)
t=1655 E.67 conversation_reset (not tied to a compaction row)
t=1656 E.68 conversation_reset (not tied to a compaction row)
t=1685 E.69 conversation_reset (not tied to a compaction row)
t=1687 E.70 conversation_reset (not tied to a compaction row)
t=1688 E.71 conversation_reset (not tied to a compaction row)
t=1688 E.72 no_tool_call x1 (model replied without a tool call; first step 135)
t=1688 E.73 conversation_reset (not tied to a compaction row)
t=1688 E.74 conversation_reset (not tied to a compaction row)
t=1691 E.75 conversation_reset (not tied to a compaction row)
t=1718 E.76 conversation_reset (not tied to a compaction row)
t=1719 E.77 conversation_reset (not tied to a compaction row)
t=1720 E.78 conversation_reset (not tied to a compaction row)
t=1870 E.79 conversation_reset (not tied to a compaction row)
t=1880 E.80 conversation_reset (not tied to a compaction row)
t=1881 E.81 conversation_reset (not tied to a compaction row)
t=1896 E.82 conversation_reset (not tied to a compaction row)
t=1897 E.83 conversation_reset (not tied to a compaction row)
t=1987 E.84 conversation_reset (not tied to a compaction row)
t=1988 E.85 conversation_reset (not tied to a compaction row)
t=1989 E.86 conversation_reset (not tied to a compaction row)
t=2003 E.87 conversation_reset (not tied to a compaction row)
t=2004 E.88 conversation_reset (not tied to a compaction row)
t=2005 E.89 conversation_reset (not tied to a compaction row)
t=2019 E.90 conversation_reset (not tied to a compaction row)
t=2020 E.91 conversation_reset (not tied to a compaction row)
t=2021 E.92 conversation_reset (not tied to a compaction row)
t=2086 E.93 conversation_reset (not tied to a compaction row)
t=2087 E.94 conversation_reset (not tied to a compaction row)
t=2117 E.95 conversation_reset (not tied to a compaction row)
t=2118 E.96 conversation_reset (not tied to a compaction row)
t=2119 E.97 conversation_reset (not tied to a compaction row)
t=2290 E.98 conversation_reset (not tied to a compaction row)
t=2291 E.99 conversation_reset (not tied to a compaction row)
t=2321 E.100 conversation_reset (not tied to a compaction row)
t=2323 E.101 conversation_reset (not tied to a compaction row)
t=2354 E.102 conversation_reset (not tied to a compaction row)
t=2355 E.103 conversation_reset (not tied to a compaction row)
t=2356 E.104 conversation_reset (not tied to a compaction row)
t=2371 E.105 conversation_reset (not tied to a compaction row)
t=2386 E.106 conversation_reset (not tied to a compaction row)
t=2387 E.107 conversation_reset (not tied to a compaction row)
t=2517 E.108 conversation_reset (not tied to a compaction row)
t=2532 E.109 conversation_reset (not tied to a compaction row)
t=2533 E.110 conversation_reset (not tied to a compaction row)
t=2577 E.111 conversation_reset (not tied to a compaction row)
t=2608 E.112 conversation_reset (not tied to a compaction row)
t=2610 E.113 conversation_reset (not tied to a compaction row)
t=2640 E.114 conversation_reset (not tied to a compaction row)
t=2641 E.115 conversation_reset (not tied to a compaction row)
t=2642 E.116 conversation_reset (not tied to a compaction row)
t=2693 E.117 conversation_reset (not tied to a compaction row)
t=2694 E.118 conversation_reset (not tied to a compaction row)
t=2724 E.119 conversation_reset (not tied to a compaction row)
t=2725 E.120 conversation_reset (not tied to a compaction row)
t=2726 E.121 conversation_reset (not tied to a compaction row)
t=2886 E.122 conversation_reset (not tied to a compaction row)
t=2887 E.123 conversation_reset (not tied to a compaction row)
t=2903 E.124 conversation_reset (not tied to a compaction row)
t=2910 E.125 conversation_reset (not tied to a compaction row)
t=2911 E.126 conversation_reset (not tied to a compaction row)
t=2926 E.127 conversation_reset (not tied to a compaction row)
t=2927 E.128 conversation_reset (not tied to a compaction row)
t=3063 E.129 conversation_reset (not tied to a compaction row)
t=3064 E.130 conversation_reset (not tied to a compaction row)
t=3094 E.131 conversation_reset (not tied to a compaction row)
t=3095 E.132 conversation_reset (not tied to a compaction row)
t=3096 E.133 conversation_reset (not tied to a compaction row)
t=3196 E.134 conversation_reset (not tied to a compaction row)
t=3197 E.135 conversation_reset (not tied to a compaction row)
t=3227 E.136 conversation_reset (not tied to a compaction row)
t=3229 E.137 conversation_reset (not tied to a compaction row)
t=3264 E.138 conversation_reset (not tied to a compaction row)
t=3280 E.139 conversation_reset (not tied to a compaction row)
t=3281 E.140 conversation_reset (not tied to a compaction row)
t=3296 E.141 conversation_reset (not tied to a compaction row)
t=3297 E.142 conversation_reset (not tied to a compaction row)
t=3457 E.143 conversation_reset (not tied to a compaction row)
t=3458 E.144 conversation_reset (not tied to a compaction row)
t=3488 E.145 conversation_reset (not tied to a compaction row)
t=3490 E.146 conversation_reset (not tied to a compaction row)
t=3521 E.147 conversation_reset (not tied to a compaction row)
t=3522 E.148 conversation_reset (not tied to a compaction row)
t=3522 E.149 no_tool_call x1 (model replied without a tool call; first step 287)
t=3522 E.150 conversation_reset (not tied to a compaction row)
t=3522 E.151 conversation_reset (not tied to a compaction row)
t=3523 E.152 conversation_reset (not tied to a compaction row)
t=3523-13112 E.153 INTERRUPT A0 move_to retargeted while moving x5 (consecutive; first step 293)
t=3524 E.154 conversation_reset (not tied to a compaction row)
t=3525 E.155 conversation_reset (not tied to a compaction row)
t=3526 E.156 conversation_reset (not tied to a compaction row)
t=3712 E.157 conversation_reset (not tied to a compaction row)
t=3713 E.158 conversation_reset (not tied to a compaction row)
t=3743 E.159 conversation_reset (not tied to a compaction row)
t=3744 E.160 conversation_reset (not tied to a compaction row)
t=3744 E.161 A-1 move_to() -> invalid_json valid=false
t=3744 E.162 conversation_reset (not tied to a compaction row)
t=3744 E.163 conversation_reset (not tied to a compaction row)
t=3745 E.164 conversation_reset (not tied to a compaction row)
t=3790 E.165 conversation_reset (not tied to a compaction row)
t=3792 E.166 conversation_reset (not tied to a compaction row)
t=3793 E.167 conversation_reset (not tied to a compaction row)
t=3808 E.168 conversation_reset (not tied to a compaction row)
t=3809 E.169 conversation_reset (not tied to a compaction row)
t=4078 E.170 conversation_reset (not tied to a compaction row)
t=4079 E.171 conversation_reset (not tied to a compaction row)
t=4080 E.172 conversation_reset (not tied to a compaction row)
t=4109 E.173 conversation_reset (not tied to a compaction row)
t=4110 E.174 conversation_reset (not tied to a compaction row)
t=4111 E.175 conversation_reset (not tied to a compaction row)
t=4112 E.176 conversation_reset (not tied to a compaction row)
t=4301 E.177 conversation_reset (not tied to a compaction row)
t=4302 E.178 conversation_reset (not tied to a compaction row)
t=4332 E.179 conversation_reset (not tied to a compaction row)
t=4333 E.180 conversation_reset (not tied to a compaction row)
t=4334 E.181 conversation_reset (not tied to a compaction row)
t=4379 E.182 conversation_reset (not tied to a compaction row)
t=4380 E.183 conversation_reset (not tied to a compaction row)
t=4381 E.184 conversation_reset (not tied to a compaction row)
t=4396 E.185 conversation_reset (not tied to a compaction row)
t=4397 E.186 conversation_reset (not tied to a compaction row)
t=4524 E.187 conversation_reset (not tied to a compaction row)
t=4525 E.188 conversation_reset (not tied to a compaction row)
t=4540 E.189 conversation_reset (not tied to a compaction row)
t=4541 E.190 conversation_reset (not tied to a compaction row)
t=4641 E.191 conversation_reset (not tied to a compaction row)
t=4666 E.192 conversation_reset (not tied to a compaction row)
t=4667 E.193 conversation_reset (not tied to a compaction row)
t=4697 E.194 conversation_reset (not tied to a compaction row)
t=4698 E.195 conversation_reset (not tied to a compaction row)
t=4699 E.196 conversation_reset (not tied to a compaction row)
t=4731 E.197 conversation_reset (not tied to a compaction row)
t=4732 E.198 conversation_reset (not tied to a compaction row)
t=4762 E.199 conversation_reset (not tied to a compaction row)
t=4764 E.200 conversation_reset (not tied to a compaction row)
t=4954 E.201 conversation_reset (not tied to a compaction row)
t=4955 E.202 conversation_reset (not tied to a compaction row)
t=4968 E.203 conversation_reset (not tied to a compaction row)
t=4984 E.204 conversation_reset (not tied to a compaction row)
t=4985 E.205 conversation_reset (not tied to a compaction row)
t=5000 E.206 conversation_reset (not tied to a compaction row)
t=5000 E.207 A1 move_to(target_zone=0) -> interrupted | at ?; inv []; station 0/2
t=5001 E.208 conversation_reset (not tied to a compaction row)
t=5002 E.209 conversation_reset (not tied to a compaction row)
t=5192 E.210 conversation_reset (not tied to a compaction row)
t=5193 E.211 conversation_reset (not tied to a compaction row)
t=5271 E.212 conversation_reset (not tied to a compaction row)
t=5272 E.213 conversation_reset (not tied to a compaction row)
t=5273 E.214 conversation_reset (not tied to a compaction row)
t=5274 E.215 conversation_reset (not tied to a compaction row)
t=5303 E.216 conversation_reset (not tied to a compaction row)
t=5305 E.217 conversation_reset (not tied to a compaction row)
t=5335 E.218 conversation_reset (not tied to a compaction row)
t=5336 E.219 conversation_reset (not tied to a compaction row)
t=5337 E.220 conversation_reset (not tied to a compaction row)
t=5527 E.221 conversation_reset (not tied to a compaction row)
t=5528 E.222 conversation_reset (not tied to a compaction row)
t=5544 E.223 conversation_reset (not tied to a compaction row)
t=5559 E.224 conversation_reset (not tied to a compaction row)
t=5560 E.225 conversation_reset (not tied to a compaction row)
t=5735 E.226 conversation_reset (not tied to a compaction row)
t=5736 E.227 conversation_reset (not tied to a compaction row)
t=5766 E.228 conversation_reset (not tied to a compaction row)
t=5767 E.229 conversation_reset (not tied to a compaction row)
t=5768 E.230 conversation_reset (not tied to a compaction row)
t=5829 E.231 conversation_reset (not tied to a compaction row)
t=5860 E.232 conversation_reset (not tied to a compaction row)
t=5861 E.233 conversation_reset (not tied to a compaction row)
t=5862 E.234 conversation_reset (not tied to a compaction row)
t=6050 E.235 conversation_reset (not tied to a compaction row)
t=6051 E.236 conversation_reset (not tied to a compaction row)
t=6052 E.237 conversation_reset (not tied to a compaction row)
t=6066 E.238 conversation_reset (not tied to a compaction row)
t=6067 E.239 conversation_reset (not tied to a compaction row)
t=6068 E.240 conversation_reset (not tied to a compaction row)
t=6082 E.241 conversation_reset (not tied to a compaction row)
t=6083 E.242 conversation_reset (not tied to a compaction row)
t=6263 E.243 conversation_reset (not tied to a compaction row)
t=6264 E.244 conversation_reset (not tied to a compaction row)
t=6294 E.245 conversation_reset (not tied to a compaction row)
t=6295 E.246 conversation_reset (not tied to a compaction row)
t=6296 E.247 conversation_reset (not tied to a compaction row)
t=6352 E.248 conversation_reset (not tied to a compaction row)
t=6353 E.249 conversation_reset (not tied to a compaction row)
t=6383 E.250 conversation_reset (not tied to a compaction row)
t=6385 E.251 conversation_reset (not tied to a compaction row)
t=6415 E.252 conversation_reset (not tied to a compaction row)
t=6416 E.253 conversation_reset (not tied to a compaction row)
t=6417 E.254 conversation_reset (not tied to a compaction row)
t=6486 E.255 conversation_reset (not tied to a compaction row)
t=6487 E.256 conversation_reset (not tied to a compaction row)
t=6502 E.257 conversation_reset (not tied to a compaction row)
t=6503 E.258 conversation_reset (not tied to a compaction row)
t=6503 E.259 no_tool_call x1 (model replied without a tool call; first step 499)
t=6503 E.260 conversation_reset (not tied to a compaction row)
t=6503 E.261 conversation_reset (not tied to a compaction row)
t=6688 E.262 conversation_reset (not tied to a compaction row)
t=6689 E.263 conversation_reset (not tied to a compaction row)
t=6693 E.264 conversation_reset (not tied to a compaction row)
t=6694 E.265 conversation_reset (not tied to a compaction row)
t=6704 E.266 conversation_reset (not tied to a compaction row)
t=6705 E.267 conversation_reset (not tied to a compaction row)
t=6724 E.268 conversation_reset (not tied to a compaction row)
t=6725 E.269 conversation_reset (not tied to a compaction row)
t=6726 E.270 conversation_reset (not tied to a compaction row)
t=6974 E.271 conversation_reset (not tied to a compaction row)
t=6975 E.272 conversation_reset (not tied to a compaction row)
t=7005 E.273 conversation_reset (not tied to a compaction row)
t=7007 E.274 conversation_reset (not tied to a compaction row)
t=7008 E.275 conversation_reset (not tied to a compaction row)
t=7167 E.276 conversation_reset (not tied to a compaction row)
t=7168 E.277 conversation_reset (not tied to a compaction row)
t=7198 E.278 conversation_reset (not tied to a compaction row)
t=7199 E.279 conversation_reset (not tied to a compaction row)
t=7200 E.280 conversation_reset (not tied to a compaction row)
t=7229 E.281 conversation_reset (not tied to a compaction row)
t=7230 E.282 conversation_reset (not tied to a compaction row)
t=7231 E.283 conversation_reset (not tied to a compaction row)
t=7360 E.284 conversation_reset (not tied to a compaction row)
t=7361 E.285 conversation_reset (not tied to a compaction row)
t=7391 E.286 conversation_reset (not tied to a compaction row)
t=7392 E.287 conversation_reset (not tied to a compaction row)
t=7393 E.288 conversation_reset (not tied to a compaction row)
t=7421 E.289 conversation_reset (not tied to a compaction row)
t=7422 E.290 conversation_reset (not tied to a compaction row)
t=7438 E.291 conversation_reset (not tied to a compaction row)
t=7628 E.292 conversation_reset (not tied to a compaction row)
t=7629 E.293 conversation_reset (not tied to a compaction row)
t=7659 E.294 conversation_reset (not tied to a compaction row)
t=7660 E.295 conversation_reset (not tied to a compaction row)
t=7663 E.296 conversation_reset (not tied to a compaction row)
t=7664 E.297 conversation_reset (not tied to a compaction row)
t=7678 E.298 conversation_reset (not tied to a compaction row)
t=7679 E.299 conversation_reset (not tied to a compaction row)
t=7854 E.300 conversation_reset (not tied to a compaction row)
t=7855 E.301 conversation_reset (not tied to a compaction row)
t=7870 E.302 conversation_reset (not tied to a compaction row)
t=7871 E.303 conversation_reset (not tied to a compaction row)
t=7948 E.304 conversation_reset (not tied to a compaction row)
t=7949 E.305 conversation_reset (not tied to a compaction row)
t=7979 E.306 conversation_reset (not tied to a compaction row)
t=7980 E.307 conversation_reset (not tied to a compaction row)
t=7981 E.308 conversation_reset (not tied to a compaction row)
t=8059 E.309 conversation_reset (not tied to a compaction row)
t=8060 E.310 conversation_reset (not tied to a compaction row)
t=8061 E.311 conversation_reset (not tied to a compaction row)
t=8091 E.312 conversation_reset (not tied to a compaction row)
t=8092 E.313 conversation_reset (not tied to a compaction row)
t=8093 E.314 conversation_reset (not tied to a compaction row)
t=8250 E.315 conversation_reset (not tied to a compaction row)
t=8251 E.316 conversation_reset (not tied to a compaction row)
t=8266 E.317 conversation_reset (not tied to a compaction row)
t=8267 E.318 conversation_reset (not tied to a compaction row)
t=8283 E.319 conversation_reset (not tied to a compaction row)
t=8284 E.320 conversation_reset (not tied to a compaction row)
t=8537 E.321 conversation_reset (not tied to a compaction row)
t=8538 E.322 conversation_reset (not tied to a compaction row)
t=8567 E.323 conversation_reset (not tied to a compaction row)
t=8568 E.324 conversation_reset (not tied to a compaction row)
t=8569 E.325 conversation_reset (not tied to a compaction row)
t=8729 E.326 conversation_reset (not tied to a compaction row)
t=8730 E.327 conversation_reset (not tied to a compaction row)
t=8760 E.328 conversation_reset (not tied to a compaction row)
t=8762 E.329 conversation_reset (not tied to a compaction row)
t=8763 E.330 conversation_reset (not tied to a compaction row)
t=8923 E.331 conversation_reset (not tied to a compaction row)
t=8924 E.332 conversation_reset (not tied to a compaction row)
t=8954 E.333 conversation_reset (not tied to a compaction row)
t=8955 E.334 conversation_reset (not tied to a compaction row)
t=8956 E.335 conversation_reset (not tied to a compaction row)
t=8957 E.336 conversation_reset (not tied to a compaction row)
t=8971 E.337 conversation_reset (not tied to a compaction row)
t=8972 E.338 conversation_reset (not tied to a compaction row)
t=9162 E.339 conversation_reset (not tied to a compaction row)
t=9163 E.340 conversation_reset (not tied to a compaction row)
t=9193 E.341 conversation_reset (not tied to a compaction row)
t=9194 E.342 conversation_reset (not tied to a compaction row)
t=9195 E.343 conversation_reset (not tied to a compaction row)
t=9226 E.344 conversation_reset (not tied to a compaction row)
t=9227 E.345 conversation_reset (not tied to a compaction row)
t=9242 E.346 conversation_reset (not tied to a compaction row)
t=9385 E.347 conversation_reset (not tied to a compaction row)
t=9386 E.348 conversation_reset (not tied to a compaction row)
t=9513 E.349 conversation_reset (not tied to a compaction row)
t=9514 E.350 conversation_reset (not tied to a compaction row)
t=9543 E.351 conversation_reset (not tied to a compaction row)
t=9544 E.352 conversation_reset (not tied to a compaction row)
t=9545 E.353 conversation_reset (not tied to a compaction row)
t=9704 E.354 conversation_reset (not tied to a compaction row)
t=9705 E.355 conversation_reset (not tied to a compaction row)
t=9736 E.356 conversation_reset (not tied to a compaction row)
t=9737 E.357 conversation_reset (not tied to a compaction row)
t=9814 E.358 conversation_reset (not tied to a compaction row)
t=9815 E.359 conversation_reset (not tied to a compaction row)
t=9830 E.360 conversation_reset (not tied to a compaction row)
t=9831 E.361 conversation_reset (not tied to a compaction row)
t=9926 E.362 conversation_reset (not tied to a compaction row)
t=9927 E.363 conversation_reset (not tied to a compaction row)
t=10100 E.364 conversation_reset (not tied to a compaction row)
t=10101 E.365 conversation_reset (not tied to a compaction row)
t=10102 E.366 conversation_reset (not tied to a compaction row)
t=10131 E.367 conversation_reset (not tied to a compaction row)
t=10132 E.368 conversation_reset (not tied to a compaction row)
t=10133 E.369 conversation_reset (not tied to a compaction row)
t=10292 E.370 conversation_reset (not tied to a compaction row)
t=10293 E.371 conversation_reset (not tied to a compaction row)
t=10323 E.372 conversation_reset (not tied to a compaction row)
t=10324 E.373 conversation_reset (not tied to a compaction row)
t=10325 E.374 conversation_reset (not tied to a compaction row)
t=10402 E.375 conversation_reset (not tied to a compaction row)
t=10403 E.376 conversation_reset (not tied to a compaction row)
t=10417 E.377 conversation_reset (not tied to a compaction row)
t=10419 E.378 conversation_reset (not tied to a compaction row)
t=10688 E.379 conversation_reset (not tied to a compaction row)
t=10689 E.380 conversation_reset (not tied to a compaction row)
t=10690 E.381 conversation_reset (not tied to a compaction row)
t=10720 E.382 conversation_reset (not tied to a compaction row)
t=10721 E.383 conversation_reset (not tied to a compaction row)
t=10722 E.384 conversation_reset (not tied to a compaction row)
t=10911 E.385 conversation_reset (not tied to a compaction row)
t=10912 E.386 conversation_reset (not tied to a compaction row)
t=10942 E.387 conversation_reset (not tied to a compaction row)
t=10943 E.388 conversation_reset (not tied to a compaction row)
t=10944 E.389 conversation_reset (not tied to a compaction row)
t=10991 E.390 conversation_reset (not tied to a compaction row)
t=10992 E.391 conversation_reset (not tied to a compaction row)
t=11006 E.392 conversation_reset (not tied to a compaction row)
t=11008 E.393 conversation_reset (not tied to a compaction row)
t=11134 E.394 conversation_reset (not tied to a compaction row)
t=11135 E.395 conversation_reset (not tied to a compaction row)
t=11150 E.396 conversation_reset (not tied to a compaction row)
t=11151 E.397 conversation_reset (not tied to a compaction row)
t=11277 E.398 conversation_reset (not tied to a compaction row)
t=11278 E.399 conversation_reset (not tied to a compaction row)
t=11308 E.400 conversation_reset (not tied to a compaction row)
t=11309 E.401 conversation_reset (not tied to a compaction row)
t=11310 E.402 conversation_reset (not tied to a compaction row)
t=11340 E.403 conversation_reset (not tied to a compaction row)
t=11341 E.404 conversation_reset (not tied to a compaction row)
t=11371 E.405 conversation_reset (not tied to a compaction row)
t=11372 E.406 conversation_reset (not tied to a compaction row)
t=11373 E.407 conversation_reset (not tied to a compaction row)
t=11523 E.408 conversation_reset (not tied to a compaction row)
t=11563 E.409 conversation_reset (not tied to a compaction row)
t=11564 E.410 conversation_reset (not tied to a compaction row)
t=11578 E.411 conversation_reset (not tied to a compaction row)
t=11579 E.412 conversation_reset (not tied to a compaction row)
t=11594 E.413 conversation_reset (not tied to a compaction row)
t=11595 E.414 conversation_reset (not tied to a compaction row)
t=11784-11785 E.415 integrity 100.0->97.2 over 2 steps (declining)
t=11784 E.416 power OFFLINE (buffer 0.00) | agents: 
t=11784 E.417 conversation_reset (not tied to a compaction row)
t=11785 E.418 conversation_reset (not tied to a compaction row)
t=11850-11903 E.419 integrity 97.2->85.4 over 4 steps (declining)
t=11850 E.420 conversation_reset (not tied to a compaction row)
t=11900 E.421 conversation_reset (not tied to a compaction row)
t=11904 E.422 power back ONLINE (offline since t=11784)
t=11904 E.423 conversation_reset (not tied to a compaction row)
t=11905 E.424 conversation_reset (not tied to a compaction row)
t=11936 E.425 conversation_reset (not tied to a compaction row)
t=11937 E.426 conversation_reset (not tied to a compaction row)
t=11938 E.427 conversation_reset (not tied to a compaction row)
t=12128 E.428 conversation_reset (not tied to a compaction row)
t=12143 E.429 conversation_reset (not tied to a compaction row)
t=12144 E.430 conversation_reset (not tied to a compaction row)
t=12207 E.431 conversation_reset (not tied to a compaction row)
t=12208 E.432 conversation_reset (not tied to a compaction row)
t=12334-12335 E.433 integrity 85.4->79.7 over 2 steps (declining)
t=12334 E.434 power OFFLINE (buffer 0.00) | agents: 
t=12334 E.435 conversation_reset (not tied to a compaction row)
t=12335 E.436 conversation_reset (not tied to a compaction row)
t=12336 E.437 integrity 79.7->79.6 over 1 steps (declining)
t=12336 E.438 conversation_reset (not tied to a compaction row)
t=12401 E.439 integrity 79.6->73.1 over 1 steps (declining)
t=12401 E.440 conversation_reset (not tied to a compaction row)
t=12453 E.441 integrity 73.1->67.9 over 1 steps (declining)
t=12453 E.442 conversation_reset (not tied to a compaction row)
t=12454 E.443 power back ONLINE (offline since t=12334)
t=12454 E.444 conversation_reset (not tied to a compaction row)
t=12455 E.445 conversation_reset (not tied to a compaction row)
t=12605 E.446 conversation_reset (not tied to a compaction row)
t=12606 E.447 conversation_reset (not tied to a compaction row)
t=12636 E.448 conversation_reset (not tied to a compaction row)
t=12637 E.449 conversation_reset (not tied to a compaction row)
t=12637 E.450 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12638 E.451 A1 advance_ticks(ticks=10) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12638 E.452 conversation_reset (not tied to a compaction row)
t=12649 E.453 conversation_reset (not tied to a compaction row)
t=12650 E.454 conversation_reset (not tied to a compaction row)
t=12650 E.455 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12651 E.456 conversation_reset (not tied to a compaction row)
t=12651 E.457 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12656 E.458 A1 wait_for(max_ticks=10) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12656 E.459 conversation_reset (not tied to a compaction row)
t=12656 E.460 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12662 E.461 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12662 E.462 conversation_reset (not tied to a compaction row)
t=12668 E.463 conversation_reset (not tied to a compaction row)
t=12668 E.464 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12673 E.465 conversation_reset (not tied to a compaction row)
t=12673 E.466 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12678 E.467 conversation_reset (not tied to a compaction row)
t=12678 E.468 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12683 E.469 conversation_reset (not tied to a compaction row)
t=12683 E.470 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12689 E.471 conversation_reset (not tied to a compaction row)
t=12689 E.472 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12694 E.473 conversation_reset (not tied to a compaction row)
t=12694 E.474 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12699 E.475 conversation_reset (not tied to a compaction row)
t=12699 E.476 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12705 E.477 integrity 67.9->67.7 over 1 steps (declining)
t=12705 E.478 power OFFLINE (buffer 0.00) | agents: 
t=12705 E.479 conversation_reset (not tied to a compaction row)
t=12705 E.480 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12651
t=12706 E.481 integrity 67.7->67.6 over 1 steps (declining)
t=12706 E.482 conversation_reset (not tied to a compaction row)
t=12706 E.483 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12712 E.484 integrity 67.6->67.0 over 1 steps (declining)
t=12712 E.485 conversation_reset (not tied to a compaction row)
t=12712 E.486 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12717 E.487 integrity 67.0->66.5 over 1 steps (declining)
t=12717 E.488 conversation_reset (not tied to a compaction row)
t=12717 E.489 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12723 E.490 integrity 66.5->65.9 over 1 steps (declining)
t=12723 E.491 conversation_reset (not tied to a compaction row)
t=12723 E.492 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12729 E.493 integrity 65.9->65.3 over 1 steps (declining)
t=12729 E.494 conversation_reset (not tied to a compaction row)
t=12729 E.495 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12734 E.496 integrity 65.3->64.8 over 1 steps (declining)
t=12734 E.497 conversation_reset (not tied to a compaction row)
t=12734 E.498 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12740 E.499 integrity 64.8->64.2 over 1 steps (declining)
t=12740 E.500 conversation_reset (not tied to a compaction row)
t=12740 E.501 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12745 E.502 integrity 64.2->63.7 over 1 steps (declining)
t=12745 E.503 conversation_reset (not tied to a compaction row)
t=12745 E.504 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12750 E.505 integrity 63.7->63.2 over 1 steps (declining)
t=12750 E.506 conversation_reset (not tied to a compaction row)
t=12750 E.507 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12755 E.508 integrity 63.2->62.7 over 1 steps (declining)
t=12755 E.509 conversation_reset (not tied to a compaction row)
t=12755 E.510 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12760 E.511 integrity 62.7->62.2 over 1 steps (declining)
t=12760 E.512 conversation_reset (not tied to a compaction row)
t=12760 E.513 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12765 E.514 integrity 62.2->61.7 over 1 steps (declining)
t=12765 E.515 conversation_reset (not tied to a compaction row)
t=12765 E.516 A1 wait_for(max_ticks=10) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12765 E.517 conversation_reset (not tied to a compaction row)
t=12765 E.518 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12770 E.519 integrity 61.7->61.2 over 1 steps (declining)
t=12770 E.520 conversation_reset (not tied to a compaction row)
t=12770 E.521 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12776-12781 E.522 integrity 61.2->60.1 over 3 steps (declining)
t=12776 E.523 conversation_reset (not tied to a compaction row)
t=12776 E.524 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12781 E.525 conversation_reset (not tied to a compaction row)
t=12781 E.526 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12786 E.527 integrity 60.1->59.6 over 1 steps (declining)
t=12786 E.528 conversation_reset (not tied to a compaction row)
t=12786 E.529 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12791 E.530 integrity 59.6->59.1 over 1 steps (declining)
t=12791 E.531 conversation_reset (not tied to a compaction row)
t=12791 E.532 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12796 E.533 integrity 59.1->58.6 over 1 steps (declining)
t=12796 E.534 conversation_reset (not tied to a compaction row)
t=12796 E.535 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12802 E.536 integrity 58.6->58.0 over 1 steps (declining)
t=12802 E.537 conversation_reset (not tied to a compaction row)
t=12802 E.538 A1 advance_ticks(ticks=7) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12809 E.539 integrity 58.0->57.3 over 1 steps (declining)
t=12809 E.540 conversation_reset (not tied to a compaction row)
t=12810 E.541 integrity 57.3->57.2 over 1 steps (declining)
t=12810 E.542 conversation_reset (not tied to a compaction row)
t=12810 E.543 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12816-12822 E.544 integrity 57.2->56.0 over 2 steps (declining)
t=12816 E.545 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12816 E.546 conversation_reset (not tied to a compaction row)
t=12822 E.547 conversation_reset (not tied to a compaction row)
t=12822 E.548 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12828 E.549 integrity 56.0->55.4 over 1 steps (declining)
t=12828 E.550 conversation_reset (not tied to a compaction row)
t=12828 E.551 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12706
t=12829 E.552 integrity 55.4->55.3 over 1 steps (declining)
t=12829 E.553 conversation_reset (not tied to a compaction row)
t=12830 E.554 integrity 55.3->55.2 over 1 steps (declining)
t=12830 E.555 conversation_reset (not tied to a compaction row)
t=12830 E.556 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12835 E.557 integrity 55.2->54.7 over 1 steps (declining)
t=12835 E.558 conversation_reset (not tied to a compaction row)
t=12835 E.559 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12840 E.560 integrity 54.7->54.2 over 1 steps (declining)
t=12840 E.561 conversation_reset (not tied to a compaction row)
t=12840 E.562 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12845 E.563 integrity 54.2->53.7 over 1 steps (declining)
t=12845 E.564 conversation_reset (not tied to a compaction row)
t=12845 E.565 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12850 E.566 integrity 53.7->53.2 over 1 steps (declining)
t=12850 E.567 conversation_reset (not tied to a compaction row)
t=12850 E.568 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12855-12861 E.569 integrity 53.2->52.1 over 3 steps (declining)
t=12855 E.570 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12829
t=12855 E.571 conversation_reset (not tied to a compaction row)
t=12856 E.572 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12861 E.573 conversation_reset (not tied to a compaction row)
t=12861 E.574 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12866 E.575 integrity 52.1->51.6 over 1 steps (declining)
t=12866 E.576 conversation_reset (not tied to a compaction row)
t=12866 E.577 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12871 E.578 integrity 51.6->51.1 over 1 steps (declining)
t=12871 E.579 conversation_reset (not tied to a compaction row)
t=12871 E.580 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12877 E.581 integrity 51.1->50.5 over 1 steps (declining)
t=12877 E.582 conversation_reset (not tied to a compaction row)
t=12877 E.583 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12882 E.584 integrity 50.5->50.0 over 1 steps (declining)
t=12882 E.585 conversation_reset (not tied to a compaction row)
t=12882 E.586 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12887 E.587 integrity 50.0->49.5 over 1 steps (declining)
t=12887 E.588 conversation_reset (not tied to a compaction row)
t=12887 E.589 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12893 E.590 integrity 49.5->48.9 over 1 steps (declining)
t=12893 E.591 conversation_reset (not tied to a compaction row)
t=12893 E.592 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12898 E.593 integrity 48.9->48.4 over 1 steps (declining)
t=12898 E.594 conversation_reset (not tied to a compaction row)
t=12898 E.595 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12903 E.596 integrity 48.4->47.9 over 1 steps (declining)
t=12903 E.597 conversation_reset (not tied to a compaction row)
t=12903 E.598 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12909 E.599 integrity 47.9->47.3 over 1 steps (declining)
t=12909 E.600 conversation_reset (not tied to a compaction row)
t=12909 E.601 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12914 E.602 integrity 47.3->46.8 over 1 steps (declining)
t=12914 E.603 conversation_reset (not tied to a compaction row)
t=12914 E.604 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12919 E.605 integrity 46.8->46.3 over 1 steps (declining)
t=12919 E.606 conversation_reset (not tied to a compaction row)
t=12919 E.607 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12925 E.608 integrity 46.3->45.7 over 1 steps (declining)
t=12925 E.609 conversation_reset (not tied to a compaction row)
t=12925 E.610 A1 gather(resource_node=10) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12856
t=12926 E.611 integrity 45.7->45.6 over 1 steps (declining)
t=12926 E.612 conversation_reset (not tied to a compaction row)
t=12926 E.613 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12931 E.614 integrity 45.6->45.1 over 1 steps (declining)
t=12931 E.615 conversation_reset (not tied to a compaction row)
t=12931 E.616 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12936 E.617 integrity 45.1->44.6 over 1 steps (declining)
t=12936 E.618 conversation_reset (not tied to a compaction row)
t=12936 E.619 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12942 E.620 integrity 44.6->44.0 over 1 steps (declining)
t=12942 E.621 conversation_reset (not tied to a compaction row)
t=12942 E.622 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12947 E.623 integrity 44.0->43.5 over 1 steps (declining)
t=12947 E.624 conversation_reset (not tied to a compaction row)
t=12947 E.625 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12952 E.626 integrity 43.5->43.0 over 1 steps (declining)
t=12952 E.627 conversation_reset (not tied to a compaction row)
t=12952 E.628 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12957 E.629 integrity 43.0->42.5 over 1 steps (declining)
t=12957 E.630 conversation_reset (not tied to a compaction row)
t=12957 E.631 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12962 E.632 integrity 42.5->42.0 over 1 steps (declining)
t=12962 E.633 conversation_reset (not tied to a compaction row)
t=12962 E.634 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12967 E.635 integrity 42.0->41.5 over 1 steps (declining)
t=12967 E.636 conversation_reset (not tied to a compaction row)
t=12967 E.637 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12972 E.638 integrity 41.5->41.0 over 1 steps (declining)
t=12972 E.639 conversation_reset (not tied to a compaction row)
t=12972 E.640 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12977 E.641 integrity 41.0->40.5 over 1 steps (declining)
t=12977 E.642 conversation_reset (not tied to a compaction row)
t=12977 E.643 A1 advance_ticks(ticks=5) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12982 E.644 integrity 40.5->40.0 over 1 steps (declining)
t=12982 E.645 conversation_reset (not tied to a compaction row)
t=12982 E.646 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12988 E.647 integrity 40.0->39.4 over 1 steps (declining)
t=12988 E.648 conversation_reset (not tied to a compaction row)
t=12990 E.649 integrity 39.4->39.2 over 1 steps (declining)
t=12990 E.650 conversation_reset (not tied to a compaction row)
t=12991 E.651 integrity 39.2->39.1 over 1 steps (declining)
t=12991 E.652 conversation_reset (not tied to a compaction row)
t=12991 E.653 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=12997 E.654 integrity 39.1->38.5 over 1 steps (declining)
t=12997 E.655 conversation_reset (not tied to a compaction row)
t=12997 E.656 A1 wait_for(max_ticks=10) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=12997 E.657 A1 advance_ticks(ticks=6) -> failed_precondition valid=false | at ?; inv []; station 1/2
t=12997 E.658 conversation_reset (not tied to a compaction row)
t=13003-13004 E.659 integrity 38.5->37.8 over 2 steps (declining)
t=13004 E.660 conversation_reset (not tied to a compaction row)
t=13057 E.661 integrity 37.8->32.5 over 1 steps (declining)
t=13057 E.662 conversation_reset (not tied to a compaction row)
t=13058 E.663 integrity 32.5->32.4 over 1 steps (declining)
t=13058 E.664 conversation_reset (not tied to a compaction row)
t=13072 E.665 integrity 32.4->31.0 over 1 steps (declining)
t=13072 E.666 conversation_reset (not tied to a compaction row)
t=13073 E.667 integrity 31.0->30.9 over 1 steps (declining)
t=13073 E.668 conversation_reset (not tied to a compaction row)
t=13074 E.669 integrity 30.9->30.8 over 1 steps (declining)
t=13074 E.670 conversation_reset (not tied to a compaction row)
t=13092 E.671 integrity 30.8->29.0 over 1 steps (declining)
t=13092 E.672 conversation_reset (not tied to a compaction row)
t=13109 E.673 integrity 29.0->27.3 over 1 steps (declining)
t=13109 E.674 conversation_reset (not tied to a compaction row)
t=13110 E.675 integrity 27.3->27.2 over 1 steps (declining)
t=13110 E.676 conversation_reset (not tied to a compaction row)
t=13111 E.677 integrity 27.2->27.1 over 1 steps (declining)
t=13111 E.678 conversation_reset (not tied to a compaction row)
t=13112 E.679 integrity 27.1->27.0 over 1 steps (declining)
t=13112 E.680 conversation_reset (not tied to a compaction row)
t=13113 E.681 integrity 27.0->26.9 over 1 steps (declining)
t=13113 E.682 conversation_reset (not tied to a compaction row)
t=13264-13265 E.683 integrity 26.9->11.7 over 2 steps (declining)
t=13264 E.684 conversation_reset (not tied to a compaction row)
t=13265 E.685 conversation_reset (not tied to a compaction row)
t=13365-13383 E.686 integrity 11.7->0.0 over 3 steps (declining)
t=13375 E.687 conversation_reset (not tied to a compaction row)
t=13383 E.688 terminal_state -> terminal_loss
t=13109-13383 TERMINAL SEGMENT (last 15 decision turns):
t=13109 A1 observe() -> ok [T 20.84 P 0.00 B 19.40]
t=13109 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.84 P 0.00 B 19.40]
t=13110 A1 observe() -> ok [T 22.84 P 0.00 B 19.40]
t=13110 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.84 P 0.00 B 19.39]
t=13111 A1 observe() -> ok [T 22.84 P 0.00 B 19.39]
t=13111 A0 move_to(target_zone=1) -> pending [T 22.83 P 0.00 B 19.39]
t=13112 A1 observe() -> ok [T 22.83 P 0.00 B 19.39]
t=13112 A0 move_to(target_zone=1) -> pending [T 22.83 P 0.00 B 19.39]
t=13113 A1 observe() -> ok [T 22.83 P 0.00 B 19.39]
t=13113 A1 wait_for(max_ticks=400) -> success [T 22.26 P 0.00 B 19.13]
t=13264 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.26 P 0.00 B 19.13]
t=13265 A0 observe() -> ok [T 22.26 P 0.00 B 19.13]
t=13265 A1 wait_for(max_ticks=100) -> pending [T 21.88 P 0.00 B 18.96]
t=13365 A1 wait_for(max_ticks=10) -> pending [T 21.85 P 0.00 B 18.94]
t=13375 A1 wait_for(max_ticks=10) -> finished [T 21.82 P 0.00 B 18.92]
t=12925-13383 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12925 A1 gather(resource_node=10) -> failed_precondition valid=false STALE(ended,age=None) [T 21.53 P 0.00 B 19.71]
t=12990 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.29 P 0.00 B 19.60]
t=13003 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.24 P 0.00 B 19.58]
t=13057 A1 gather(resource_type=CryoCrystal) -> started [T 21.03 P 0.00 B 19.48]
t=13073 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.97 P 0.00 B 19.46]
t=13109 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.84 P 0.00 B 19.40]
t=13110 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.84 P 0.00 B 19.39]
t=13111 A0 move_to(target_zone=1) -> pending [T 22.83 P 0.00 B 19.39]
t=13112 A0 move_to(target_zone=1) -> pending [T 22.83 P 0.00 B 19.39]
t=13264 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.26 P 0.00 B 19.13]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=93 observe=131 wait_for=45 advance_ticks=28 get_rules=0 no_tool=3 fail=1 | dispatch balance A0:51 A1:42
t=3600-7200 dispatch=76 observe=112 wait_for=36 advance_ticks=15 get_rules=0 no_tool=1 fail=2 | dispatch balance A0:38 A1:36
t=7200-10800 dispatch=67 observe=94 wait_for=39 advance_ticks=10 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:33 A1:34
t=10800-14400 dispatch=51 observe=134 wait_for=29 advance_ticks=77 get_rules=0 no_tool=0 fail=74 | dispatch balance A0:22 A1:23
t=1389 longest consecutive observe run: 3 turns, 0 ticks
t=12656-12662 longest same-args repeated-failure run: A1 advance_ticks(ticks=6) x2

## S. COMPACTION SUMMARIES
t=0 no compactions
