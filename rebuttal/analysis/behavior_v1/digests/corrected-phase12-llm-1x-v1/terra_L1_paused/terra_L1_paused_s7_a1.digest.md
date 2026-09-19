## H. HEADER
t=0-12381 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s7_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=7
t=0-12381 outcome=loss survival=12381/18000 realized_gap=49.83 cv=1.29 turns: decision=839 dispatch=242 dispatch_all=242 observe=378 clock=213 get_rules=0 no_tool=5 fail=28
t=0-12381 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=12.600 censored=None infra_excluded=False
t=0-12381 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12381 digest_version=1.1 est_tokens=11828 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1739 10% T=20.5/100 P=17.1/100 B=19.0/100 I=100.0
t=3510 20% T=18.8/100 P=14.9/100 B=19.9/100 I=100.0
t=5261 30% T=22.3/100 P=9.9/100 B=16.9/100 I=100.0
t=7191 40% T=24.0/100 P=3.5/100 B=15.6/100 I=100.0
t=8946 50% T=24.5/100 P=0.1/100 B=14.6/100 I=79.1
t=10790 60% T=22.5/100 P=0.0/100(OFF) B=11.4/100 I=46.5
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=4924 power first < 10% of max (9.63/100)
t=1 biofilter first < 25% of max (20.00/100)
t=8470-8590 power OFFLINE 120t | at onset: 
t=9003-9124 power OFFLINE 121t | at onset: 
t=10264-10266 power OFFLINE 2t | at onset: 
t=10689-10810 power OFFLINE 121t | at onset: 
t=11209-11330 power OFFLINE 121t | at onset: 
t=11735-11856 power OFFLINE 121t | at onset: 
t=12309-12381 power OFFLINE until death/horizon | at onset: 
t=8470 integrity first < 100 (91.00)
t=12381 integrity floor 0.00
t=12381 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-371 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=372-800 A0.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.6->21.6] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=801-1229 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.2->21.2] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=1230-1834 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.8->20.8] | idle 269t in 1 spans (long: t=1533-1802) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=1835-2221 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.7->20.7] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=2222-2651 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.8->15.8] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=2652-3080 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.4->15.4] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=3081-3509 A0.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.0->14.9] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=3510-3939 A0.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.5->14.5] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3940-4369 A0.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.1->14.1] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=4370-4956 A0.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->23.4] | idle 269t in 1 spans (long: t=4655-4924) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=4957-5593 A0.C12 Z0>Z1 ?t | gather x2 XenofloraSample GeothermalOre xeno/ore | >Z0 ?t | process x2 | deposit x1 biofilter [B 16.4->18.4] deposit x1 thermal [T 21.0->24.0] | idle 269t in 1 spans (long: t=5260-5529) | turns: 8 dispatch, 13 observe, 6 clock, 0 fail
t=5594-6203 A0.C13 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.7->24.7] | idle 269t in 1 spans (long: t=5901-6170) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=6204-6791 A0.C14 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->25.5] | idle 269t in 1 spans (long: t=6490-6759) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=6792-7382 A0.C15 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->26.3] | idle 269t in 1 spans (long: t=7077-7346) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=7383-7751 A0.C16 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.9->26.9] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=7752-8590 A0.C17 Z0>Z2>Z3 ?t | RETARGET t=7843>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 478t in 3 spans | turns: 6 dispatch, 19 observe, 8 clock, 0 fail
t=8591-9125 A0.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=9126-9857 A0.C19 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.0->24.0] | idle 413t in 2 spans (long: t=9556-9825) | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=9858-10228 A0.C20 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.7->24.7] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=10229-10842 A0.C21 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 11.3->13.3] | idle 294t in 1 spans (long: t=10516-10810) | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=10843-11545 A0.C22 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.8->22.8] | idle 367t in 2 spans (long: t=11227-11496) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=11546-12381 A0.C23 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | idle 212t in 2 spans | turns: 3 dispatch, 41 observe, 1 clock, 0 fail
t=0-12381 A0 SUMMARY cycles=23 slots/trip={1: 22, 2: 1} lane_mix={'thermal': 11, 'power': 9, 'biofilter': 4} mean_cycle=537t idle=5597t (45.2% of survival; threshold 25t of loop 500t) turns={'observe': 211, 'move_to': 47, 'wait_for': 73, 'gather': 24, 'process': 23, 'deposit': 23, 'advance_ticks': 20}
t=3-590 A1.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.8->22.8] | idle 269t in 1 spans (long: t=289-558) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=591-1177 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.0->20.0] | idle 269t in 1 spans (long: t=876-1145) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=1178-1547 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=1548-2029 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.8->17.8] | idle 241t in 2 spans | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=2030-2652 A1.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->22.2] | idle 304t in 2 spans (long: t=2316-2585) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=2653-3239 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.4->20.4] | idle 269t in 1 spans (long: t=2938-3207) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=3240-3671 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->20.2] | idle 202t in 2 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=3672-4258 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.0->21.0] | idle 269t in 1 spans (long: t=3957-4226) | turns: 5 dispatch, 12 observe, 3 clock, 0 fail
t=4259-4627 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.7->21.6] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=4628-5180 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.6->10.6] | idle 297t in 2 spans | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=5181-5501 A1.C11 Z0>Z2>Z3 ?t | RETARGET t=5243>Z3 | ABORTED no gather | >Z0 ?t | idle 240t in 1 spans | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=5502-5931 A1.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.6->7.6] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=5932-6425 A1.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.6->6.6] | idle 239t in 2 spans | turns: 5 dispatch, 3 observe, 2 clock, 0 fail
t=6426-6983 A1.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.2->5.2] | idle 318t in 2 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=6984-7413 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.7->4.7] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=7414-7843 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.3->4.3] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=7844-8212 A1.C17 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.2->27.2] | idle 160t in 1 spans | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=8213-8845 A1.C18 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 12.7->14.7] | idle 315t in 2 spans (long: t=8543-8813) | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=8846-9363 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.1->4.1] | idle 278t in 2 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=9364-9793 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.7->3.6] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=9794-10266 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 207t in 1 spans | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=10267-10811 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 274t in 3 spans | turns: 5 dispatch, 5 observe, 7 clock, 0 fail
t=10812-11330 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=11331-11856 A1.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=11857-12381 A1.C25 Z0>Z3>Z3 ?t | RETARGET t=12101>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 29 clock, 28 fail
t=0-12381 A1 SUMMARY cycles=25 slots/trip={0: 1, 1: 24} lane_mix={'thermal': 7, 'biofilter': 3, 'power': 14} mean_cycle=494t idle=5919t (47.8% of survival; threshold 25t of loop 500t) turns={'observe': 167, 'move_to': 54, 'wait_for': 78, 'gather': 30, 'advance_ticks': 42, 'process': 24, 'deposit': 23}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 227/248 dispatch turns (basis action already ended: 149; arrival bets while basis showed en route: 78; failed among stale: 5; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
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
t=371 E.14 no_tool_call x1 (model replied without a tool call; first step 25)
t=371 E.15 conversation_reset (not tied to a compaction row)
t=371 E.16 conversation_reset (not tied to a compaction row)
t=372 E.17 conversation_reset (not tied to a compaction row)
t=552 E.18 conversation_reset (not tied to a compaction row)
t=558 E.19 conversation_reset (not tied to a compaction row)
t=559 E.20 conversation_reset (not tied to a compaction row)
t=561 E.21 conversation_reset (not tied to a compaction row)
t=577 E.22 conversation_reset (not tied to a compaction row)
t=578 E.23 conversation_reset (not tied to a compaction row)
t=589 E.24 conversation_reset (not tied to a compaction row)
t=591 E.25 conversation_reset (not tied to a compaction row)
t=768 E.26 conversation_reset (not tied to a compaction row)
t=769 E.27 conversation_reset (not tied to a compaction row)
t=799 E.28 conversation_reset (not tied to a compaction row)
t=800 E.29 conversation_reset (not tied to a compaction row)
t=801 E.30 conversation_reset (not tied to a compaction row)
t=858 E.31 conversation_reset (not tied to a compaction row)
t=860 E.32 conversation_reset (not tied to a compaction row)
t=876 E.33 conversation_reset (not tied to a compaction row)
t=990 E.34 conversation_reset (not tied to a compaction row)
t=991 E.35 conversation_reset (not tied to a compaction row)
t=1006 E.36 conversation_reset (not tied to a compaction row)
t=1007 E.37 conversation_reset (not tied to a compaction row)
t=1145 E.38 conversation_reset (not tied to a compaction row)
t=1146 E.39 conversation_reset (not tied to a compaction row)
t=1176 E.40 conversation_reset (not tied to a compaction row)
t=1177 E.41 conversation_reset (not tied to a compaction row)
t=1178 E.42 conversation_reset (not tied to a compaction row)
t=1197 E.43 conversation_reset (not tied to a compaction row)
t=1198 E.44 conversation_reset (not tied to a compaction row)
t=1228 E.45 conversation_reset (not tied to a compaction row)
t=1229 E.46 conversation_reset (not tied to a compaction row)
t=1230 E.47 conversation_reset (not tied to a compaction row)
t=1338 E.48 conversation_reset (not tied to a compaction row)
t=1339 E.49 conversation_reset (not tied to a compaction row)
t=1354 E.50 conversation_reset (not tied to a compaction row)
t=1355 E.51 conversation_reset (not tied to a compaction row)
t=1515 E.52 conversation_reset (not tied to a compaction row)
t=1516 E.53 conversation_reset (not tied to a compaction row)
t=1517 E.54 conversation_reset (not tied to a compaction row)
t=1532 E.55 conversation_reset (not tied to a compaction row)
t=1533 E.56 conversation_reset (not tied to a compaction row)
t=1546 E.57 conversation_reset (not tied to a compaction row)
t=1548 E.58 conversation_reset (not tied to a compaction row)
t=1738 E.59 conversation_reset (not tied to a compaction row)
t=1739 E.60 conversation_reset (not tied to a compaction row)
t=1803 E.61 conversation_reset (not tied to a compaction row)
t=1804 E.62 conversation_reset (not tied to a compaction row)
t=1833 E.63 conversation_reset (not tied to a compaction row)
t=1835 E.64 conversation_reset (not tied to a compaction row)
t=1995 E.65 conversation_reset (not tied to a compaction row)
t=1996 E.66 conversation_reset (not tied to a compaction row)
t=2027 E.67 conversation_reset (not tied to a compaction row)
t=2028 E.68 conversation_reset (not tied to a compaction row)
t=2029 E.69 conversation_reset (not tied to a compaction row)
t=2030 E.70 conversation_reset (not tied to a compaction row)
t=2189 E.71 conversation_reset (not tied to a compaction row)
t=2190 E.72 conversation_reset (not tied to a compaction row)
t=2220 E.73 conversation_reset (not tied to a compaction row)
t=2221 E.74 conversation_reset (not tied to a compaction row)
t=2222 E.75 conversation_reset (not tied to a compaction row)
t=2299 E.76 conversation_reset (not tied to a compaction row)
t=2300 E.77 conversation_reset (not tied to a compaction row)
t=2315 E.78 conversation_reset (not tied to a compaction row)
t=2316 E.79 conversation_reset (not tied to a compaction row)
t=2413 E.80 conversation_reset (not tied to a compaction row)
t=2428 E.81 conversation_reset (not tied to a compaction row)
t=2429 E.82 conversation_reset (not tied to a compaction row)
t=2585 E.83 conversation_reset (not tied to a compaction row)
t=2586 E.84 conversation_reset (not tied to a compaction row)
t=2616 E.85 conversation_reset (not tied to a compaction row)
t=2617 E.86 conversation_reset (not tied to a compaction row)
t=2620 E.87 conversation_reset (not tied to a compaction row)
t=2620 E.88 no_tool_call x1 (model replied without a tool call; first step 171)
t=2620 E.89 conversation_reset (not tied to a compaction row)
t=2620 E.90 conversation_reset (not tied to a compaction row)
t=2651 E.91 conversation_reset (not tied to a compaction row)
t=2652 E.92 conversation_reset (not tied to a compaction row)
t=2653 E.93 conversation_reset (not tied to a compaction row)
t=2841 E.94 conversation_reset (not tied to a compaction row)
t=2842 E.95 conversation_reset (not tied to a compaction row)
t=2858 E.96 conversation_reset (not tied to a compaction row)
t=2921 E.97 conversation_reset (not tied to a compaction row)
t=2922 E.98 conversation_reset (not tied to a compaction row)
t=2937 E.99 conversation_reset (not tied to a compaction row)
t=2938 E.100 conversation_reset (not tied to a compaction row)
t=3048 E.101 conversation_reset (not tied to a compaction row)
t=3079 E.102 conversation_reset (not tied to a compaction row)
t=3080 E.103 conversation_reset (not tied to a compaction row)
t=3207 E.104 conversation_reset (not tied to a compaction row)
t=3208 E.105 conversation_reset (not tied to a compaction row)
t=3238 E.106 conversation_reset (not tied to a compaction row)
t=3240 E.107 conversation_reset (not tied to a compaction row)
t=3270 E.108 conversation_reset (not tied to a compaction row)
t=3285 E.109 conversation_reset (not tied to a compaction row)
t=3286 E.110 conversation_reset (not tied to a compaction row)
t=3287 E.111 conversation_reset (not tied to a compaction row)
t=3442 E.112 conversation_reset (not tied to a compaction row)
t=3443 E.113 conversation_reset (not tied to a compaction row)
t=3458 E.114 conversation_reset (not tied to a compaction row)
t=3477 E.115 conversation_reset (not tied to a compaction row)
t=3478 E.116 conversation_reset (not tied to a compaction row)
t=3508 E.117 conversation_reset (not tied to a compaction row)
t=3509 E.118 conversation_reset (not tied to a compaction row)
t=3510 E.119 conversation_reset (not tied to a compaction row)
t=3639 E.120 conversation_reset (not tied to a compaction row)
t=3640 E.121 conversation_reset (not tied to a compaction row)
t=3670 E.122 conversation_reset (not tied to a compaction row)
t=3671 E.123 conversation_reset (not tied to a compaction row)
t=3672 E.124 conversation_reset (not tied to a compaction row)
t=3700 E.125 conversation_reset (not tied to a compaction row)
t=3701 E.126 conversation_reset (not tied to a compaction row)
t=3716 E.127 conversation_reset (not tied to a compaction row)
t=3717 E.128 conversation_reset (not tied to a compaction row)
t=3907 E.129 conversation_reset (not tied to a compaction row)
t=3908 E.130 conversation_reset (not tied to a compaction row)
t=3938 E.131 conversation_reset (not tied to a compaction row)
t=3939 E.132 conversation_reset (not tied to a compaction row)
t=3940 E.133 conversation_reset (not tied to a compaction row)
t=3941 E.134 conversation_reset (not tied to a compaction row)
t=3956 E.135 conversation_reset (not tied to a compaction row)
t=4130 E.136 conversation_reset (not tied to a compaction row)
t=4131 E.137 conversation_reset (not tied to a compaction row)
t=4146 E.138 conversation_reset (not tied to a compaction row)
t=4147 E.139 conversation_reset (not tied to a compaction row)
t=4226 E.140 conversation_reset (not tied to a compaction row)
t=4227 E.141 conversation_reset (not tied to a compaction row)
t=4257 E.142 conversation_reset (not tied to a compaction row)
t=4258 E.143 conversation_reset (not tied to a compaction row)
t=4259 E.144 conversation_reset (not tied to a compaction row)
t=4337 E.145 conversation_reset (not tied to a compaction row)
t=4368 E.146 conversation_reset (not tied to a compaction row)
t=4369 E.147 conversation_reset (not tied to a compaction row)
t=4418 E.148 conversation_reset (not tied to a compaction row)
t=4419 E.149 conversation_reset (not tied to a compaction row)
t=4434 E.150 conversation_reset (not tied to a compaction row)
t=4435 E.151 conversation_reset (not tied to a compaction row)
t=4595 E.152 conversation_reset (not tied to a compaction row)
t=4596 E.153 conversation_reset (not tied to a compaction row)
t=4626 E.154 conversation_reset (not tied to a compaction row)
t=4627 E.155 conversation_reset (not tied to a compaction row)
t=4628 E.156 conversation_reset (not tied to a compaction row)
t=4638 E.157 conversation_reset (not tied to a compaction row)
t=4639 E.158 conversation_reset (not tied to a compaction row)
t=4654 E.159 conversation_reset (not tied to a compaction row)
t=4655 E.160 conversation_reset (not tied to a compaction row)
t=4655 E.161 A-1 advance_ticks() -> invalid_json valid=false
t=4655 E.162 conversation_reset (not tied to a compaction row)
t=4655 E.163 conversation_reset (not tied to a compaction row)
t=4924 E.164 conversation_reset (not tied to a compaction row)
t=4925 E.165 conversation_reset (not tied to a compaction row)
t=4926 E.166 conversation_reset (not tied to a compaction row)
t=4955 E.167 conversation_reset (not tied to a compaction row)
t=4957 E.168 conversation_reset (not tied to a compaction row)
t=4958 E.169 conversation_reset (not tied to a compaction row)
t=5146 E.170 conversation_reset (not tied to a compaction row)
t=5148 E.171 conversation_reset (not tied to a compaction row)
t=5149 E.172 conversation_reset (not tied to a compaction row)
t=5180 E.173 conversation_reset (not tied to a compaction row)
t=5181 E.174 conversation_reset (not tied to a compaction row)
t=5226 E.175 conversation_reset (not tied to a compaction row)
t=5227 E.176 conversation_reset (not tied to a compaction row)
t=5242 E.177 conversation_reset (not tied to a compaction row)
t=5242-5244 E.178 INTERRUPT A1 move_to retargeted while moving x2 (consecutive; first step 347)
t=5243 E.179 conversation_reset (not tied to a compaction row)
t=5244 E.180 conversation_reset (not tied to a compaction row)
t=5245 E.181 conversation_reset (not tied to a compaction row)
t=5246 E.182 conversation_reset (not tied to a compaction row)
t=5259 E.183 conversation_reset (not tied to a compaction row)
t=5260 E.184 conversation_reset (not tied to a compaction row)
t=5261 E.185 conversation_reset (not tied to a compaction row)
t=5461 E.186 conversation_reset (not tied to a compaction row)
t=5501 E.187 conversation_reset (not tied to a compaction row)
t=5502 E.188 conversation_reset (not tied to a compaction row)
t=5529 E.189 conversation_reset (not tied to a compaction row)
t=5560 E.190 conversation_reset (not tied to a compaction row)
t=5562 E.191 conversation_reset (not tied to a compaction row)
t=5592 E.192 conversation_reset (not tied to a compaction row)
t=5593 E.193 conversation_reset (not tied to a compaction row)
t=5594 E.194 conversation_reset (not tied to a compaction row)
t=5692 E.195 conversation_reset (not tied to a compaction row)
t=5693 E.196 conversation_reset (not tied to a compaction row)
t=5708 E.197 conversation_reset (not tied to a compaction row)
t=5709 E.198 conversation_reset (not tied to a compaction row)
t=5863 E.199 conversation_reset (not tied to a compaction row)
t=5864 E.200 conversation_reset (not tied to a compaction row)
t=5899 E.201 conversation_reset (not tied to a compaction row)
t=5900 E.202 conversation_reset (not tied to a compaction row)
t=5901 E.203 conversation_reset (not tied to a compaction row)
t=5930 E.204 conversation_reset (not tied to a compaction row)
t=5931 E.205 conversation_reset (not tied to a compaction row)
t=5932 E.206 conversation_reset (not tied to a compaction row)
t=6170 E.207 conversation_reset (not tied to a compaction row)
t=6171 E.208 conversation_reset (not tied to a compaction row)
t=6201 E.209 conversation_reset (not tied to a compaction row)
t=6202 E.210 conversation_reset (not tied to a compaction row)
t=6203 E.211 conversation_reset (not tied to a compaction row)
t=6204 E.212 conversation_reset (not tied to a compaction row)
t=6393 E.213 conversation_reset (not tied to a compaction row)
t=6424 E.214 conversation_reset (not tied to a compaction row)
t=6426 E.215 conversation_reset (not tied to a compaction row)
t=6474 E.216 conversation_reset (not tied to a compaction row)
t=6490 E.217 conversation_reset (not tied to a compaction row)
t=6616 E.218 conversation_reset (not tied to a compaction row)
t=6617 E.219 conversation_reset (not tied to a compaction row)
t=6760 E.220 conversation_reset (not tied to a compaction row)
t=6761 E.221 conversation_reset (not tied to a compaction row)
t=6790 E.222 conversation_reset (not tied to a compaction row)
t=6791 E.223 conversation_reset (not tied to a compaction row)
t=6792 E.224 conversation_reset (not tied to a compaction row)
t=6951 E.225 conversation_reset (not tied to a compaction row)
t=6952 E.226 conversation_reset (not tied to a compaction row)
t=6982 E.227 conversation_reset (not tied to a compaction row)
t=6983 E.228 conversation_reset (not tied to a compaction row)
t=6984 E.229 conversation_reset (not tied to a compaction row)
t=7060 E.230 conversation_reset (not tied to a compaction row)
t=7061 E.231 conversation_reset (not tied to a compaction row)
t=7076 E.232 conversation_reset (not tied to a compaction row)
t=7174 E.233 conversation_reset (not tied to a compaction row)
t=7175 E.234 conversation_reset (not tied to a compaction row)
t=7190 E.235 conversation_reset (not tied to a compaction row)
t=7191 E.236 conversation_reset (not tied to a compaction row)
t=7346 E.237 conversation_reset (not tied to a compaction row)
t=7347 E.238 conversation_reset (not tied to a compaction row)
t=7377 E.239 conversation_reset (not tied to a compaction row)
t=7378 E.240 conversation_reset (not tied to a compaction row)
t=7381 E.241 conversation_reset (not tied to a compaction row)
t=7382 E.242 conversation_reset (not tied to a compaction row)
t=7383 E.243 conversation_reset (not tied to a compaction row)
t=7412 E.244 conversation_reset (not tied to a compaction row)
t=7414 E.245 conversation_reset (not tied to a compaction row)
t=7534 E.246 conversation_reset (not tied to a compaction row)
t=7542 E.247 conversation_reset (not tied to a compaction row)
t=7543 E.248 conversation_reset (not tied to a compaction row)
t=7558 E.249 conversation_reset (not tied to a compaction row)
t=7559 E.250 conversation_reset (not tied to a compaction row)
t=7603 E.251 conversation_reset (not tied to a compaction row)
t=7604 E.252 conversation_reset (not tied to a compaction row)
t=7619 E.253 conversation_reset (not tied to a compaction row)
t=7620 E.254 conversation_reset (not tied to a compaction row)
t=7719 E.255 conversation_reset (not tied to a compaction row)
t=7720 E.256 conversation_reset (not tied to a compaction row)
t=7750 E.257 conversation_reset (not tied to a compaction row)
t=7751 E.258 conversation_reset (not tied to a compaction row)
t=7752 E.259 conversation_reset (not tied to a compaction row)
t=7810 E.260 conversation_reset (not tied to a compaction row)
t=7811 E.261 conversation_reset (not tied to a compaction row)
t=7842 E.262 conversation_reset (not tied to a compaction row)
t=7842 E.263 INTERRUPT A0 move_to retargeted while moving (est arrival t=7912)
t=7843 E.264 conversation_reset (not tied to a compaction row)
t=7843 E.265 no_tool_call x1 (model replied without a tool call; first step 517)
t=7843 E.266 conversation_reset (not tied to a compaction row)
t=7843 E.267 conversation_reset (not tied to a compaction row)
t=8003 E.268 conversation_reset (not tied to a compaction row)
t=8019 E.269 conversation_reset (not tied to a compaction row)
t=8019 E.270 A-1 move_to() -> invalid_json valid=false
t=8019 E.271 conversation_reset (not tied to a compaction row)
t=8019 E.272 conversation_reset (not tied to a compaction row)
t=8020 E.273 conversation_reset (not tied to a compaction row)
t=8080 E.274 conversation_reset (not tied to a compaction row)
t=8180 E.275 conversation_reset (not tied to a compaction row)
t=8181 E.276 conversation_reset (not tied to a compaction row)
t=8211 E.277 conversation_reset (not tied to a compaction row)
t=8212 E.278 conversation_reset (not tied to a compaction row)
t=8213 E.279 conversation_reset (not tied to a compaction row)
t=8263 E.280 conversation_reset (not tied to a compaction row)
t=8264 E.281 conversation_reset (not tied to a compaction row)
t=8279 E.282 conversation_reset (not tied to a compaction row)
t=8280 E.283 conversation_reset (not tied to a compaction row)
t=8470-8471 E.284 integrity 100.0->90.9 over 2 steps (declining)
t=8470 E.285 power OFFLINE (buffer 0.00) | agents: 
t=8470 E.286 conversation_reset (not tied to a compaction row)
t=8471 E.287 conversation_reset (not tied to a compaction row)
t=8481 E.288 integrity 90.9->89.9 over 1 steps (declining)
t=8481 E.289 conversation_reset (not tied to a compaction row)
t=8482 E.290 integrity 89.9->89.8 over 1 steps (declining)
t=8482 E.291 conversation_reset (not tied to a compaction row)
t=8542 E.292 integrity 89.8->83.8 over 1 steps (declining)
t=8542 E.293 conversation_reset (not tied to a compaction row)
t=8543 E.294 integrity 83.8->83.7 over 1 steps (declining)
t=8543 E.295 conversation_reset (not tied to a compaction row)
t=8573-8589 E.296 integrity 83.7->79.1 over 3 steps (declining)
t=8573 E.297 conversation_reset (not tied to a compaction row)
t=8589 E.298 conversation_reset (not tied to a compaction row)
t=8590 E.299 power back ONLINE (offline since t=8470)
t=8590 E.300 conversation_reset (not tied to a compaction row)
t=8591 E.301 conversation_reset (not tied to a compaction row)
t=8771 E.302 conversation_reset (not tied to a compaction row)
t=8781 E.303 conversation_reset (not tied to a compaction row)
t=8782 E.304 conversation_reset (not tied to a compaction row)
t=8812 E.305 conversation_reset (not tied to a compaction row)
t=8813 E.306 conversation_reset (not tied to a compaction row)
t=8814 E.307 conversation_reset (not tied to a compaction row)
t=8844 E.308 conversation_reset (not tied to a compaction row)
t=8845 E.309 conversation_reset (not tied to a compaction row)
t=8846 E.310 conversation_reset (not tied to a compaction row)
t=8946 E.311 conversation_reset (not tied to a compaction row)
t=9003-9004 E.312 integrity 79.1->75.1 over 2 steps (declining)
t=9003 E.313 power OFFLINE (buffer 0.00) | agents: 
t=9003 E.314 conversation_reset (not tied to a compaction row)
t=9004 E.315 conversation_reset (not tied to a compaction row)
t=9064-9123 E.316 integrity 75.1->63.2 over 2 steps (declining)
t=9064 E.317 conversation_reset (not tied to a compaction row)
t=9124 E.318 power back ONLINE (offline since t=9003)
t=9124 E.319 conversation_reset (not tied to a compaction row)
t=9125 E.320 conversation_reset (not tied to a compaction row)
t=9126 E.321 conversation_reset (not tied to a compaction row)
t=9140 E.322 conversation_reset (not tied to a compaction row)
t=9141 E.323 conversation_reset (not tied to a compaction row)
t=9331 E.324 conversation_reset (not tied to a compaction row)
t=9332 E.325 conversation_reset (not tied to a compaction row)
t=9362 E.326 conversation_reset (not tied to a compaction row)
t=9363 E.327 conversation_reset (not tied to a compaction row)
t=9364 E.328 conversation_reset (not tied to a compaction row)
t=9395 E.329 conversation_reset (not tied to a compaction row)
t=9396 E.330 conversation_reset (not tied to a compaction row)
t=9554 E.331 conversation_reset (not tied to a compaction row)
t=9555 E.332 conversation_reset (not tied to a compaction row)
t=9570 E.333 conversation_reset (not tied to a compaction row)
t=9571 E.334 conversation_reset (not tied to a compaction row)
t=9761 E.335 conversation_reset (not tied to a compaction row)
t=9762 E.336 conversation_reset (not tied to a compaction row)
t=9792 E.337 conversation_reset (not tied to a compaction row)
t=9793 E.338 conversation_reset (not tied to a compaction row)
t=9794 E.339 conversation_reset (not tied to a compaction row)
t=9825 E.340 conversation_reset (not tied to a compaction row)
t=9856 E.341 conversation_reset (not tied to a compaction row)
t=9857 E.342 conversation_reset (not tied to a compaction row)
t=9858 E.343 conversation_reset (not tied to a compaction row)
t=9984 E.344 conversation_reset (not tied to a compaction row)
t=9985 E.345 conversation_reset (not tied to a compaction row)
t=10018 E.346 conversation_reset (not tied to a compaction row)
t=10019 E.347 conversation_reset (not tied to a compaction row)
t=10034 E.348 conversation_reset (not tied to a compaction row)
t=10035 E.349 conversation_reset (not tied to a compaction row)
t=10195 E.350 conversation_reset (not tied to a compaction row)
t=10196 E.351 conversation_reset (not tied to a compaction row)
t=10226 E.352 conversation_reset (not tied to a compaction row)
t=10227 E.353 conversation_reset (not tied to a compaction row)
t=10228 E.354 conversation_reset (not tied to a compaction row)
t=10229 E.355 conversation_reset (not tied to a compaction row)
t=10264-10265 E.356 integrity 63.2->61.5 over 2 steps (declining)
t=10264 E.357 power OFFLINE (buffer 0.00) | agents: 
t=10264 E.358 conversation_reset (not tied to a compaction row)
t=10266 E.359 power back ONLINE (offline since t=10264)
t=10266 E.360 conversation_reset (not tied to a compaction row)
t=10267 E.361 conversation_reset (not tied to a compaction row)
t=10457 E.362 conversation_reset (not tied to a compaction row)
t=10458 E.363 conversation_reset (not tied to a compaction row)
t=10499 E.364 conversation_reset (not tied to a compaction row)
t=10500 E.365 conversation_reset (not tied to a compaction row)
t=10515 E.366 conversation_reset (not tied to a compaction row)
t=10516 E.367 conversation_reset (not tied to a compaction row)
t=10689-10690 E.368 integrity 61.5->56.5 over 2 steps (declining)
t=10689 E.369 power OFFLINE (buffer 0.00) | agents: 
t=10689 E.370 conversation_reset (not tied to a compaction row)
t=10690 E.371 conversation_reset (not tied to a compaction row)
t=10760-10809 E.372 integrity 56.5->44.6 over 5 steps (declining)
t=10760 E.373 conversation_reset (not tied to a compaction row)
t=10805 E.374 conversation_reset (not tied to a compaction row)
t=10809 E.375 conversation_reset (not tied to a compaction row)
t=10810 E.376 power back ONLINE (offline since t=10689)
t=10810 E.377 conversation_reset (not tied to a compaction row)
t=10811 E.378 conversation_reset (not tied to a compaction row)
t=10812 E.379 conversation_reset (not tied to a compaction row)
t=10841 E.380 conversation_reset (not tied to a compaction row)
t=10842 E.381 conversation_reset (not tied to a compaction row)
t=10842 E.382 no_tool_call x1 (model replied without a tool call; first step 709)
t=10842 E.383 conversation_reset (not tied to a compaction row)
t=10842 E.384 conversation_reset (not tied to a compaction row)
t=10843 E.385 conversation_reset (not tied to a compaction row)
t=11002 E.386 conversation_reset (not tied to a compaction row)
t=11003 E.387 conversation_reset (not tied to a compaction row)
t=11018 E.388 conversation_reset (not tied to a compaction row)
t=11019 E.389 conversation_reset (not tied to a compaction row)
t=11209-11210 E.390 integrity 44.6->42.0 over 2 steps (declining)
t=11209 E.391 power OFFLINE (buffer 0.00) | agents: 
t=11209 E.392 conversation_reset (not tied to a compaction row)
t=11210 E.393 conversation_reset (not tied to a compaction row)
t=11211-11329 E.394 integrity 42.0->30.1 over 5 steps (declining)
t=11226 E.395 conversation_reset (not tied to a compaction row)
t=11327 E.396 conversation_reset (not tied to a compaction row)
t=11330 E.397 power back ONLINE (offline since t=11209)
t=11330 E.398 conversation_reset (not tied to a compaction row)
t=11331 E.399 conversation_reset (not tied to a compaction row)
t=11496 E.400 conversation_reset (not tied to a compaction row)
t=11497 E.401 conversation_reset (not tied to a compaction row)
t=11527 E.402 conversation_reset (not tied to a compaction row)
t=11528 E.403 conversation_reset (not tied to a compaction row)
t=11529 E.404 conversation_reset (not tied to a compaction row)
t=11544 E.405 conversation_reset (not tied to a compaction row)
t=11545 E.406 conversation_reset (not tied to a compaction row)
t=11546 E.407 conversation_reset (not tied to a compaction row)
t=11735-11736 E.408 integrity 30.1->26.9 over 2 steps (declining)
t=11735 E.409 power OFFLINE (buffer 0.00) | agents: 
t=11735 E.410 conversation_reset (not tied to a compaction row)
t=11736 E.411 conversation_reset (not tied to a compaction row)
t=11836-11855 E.412 integrity 26.9->15.0 over 2 steps (declining)
t=11855 E.413 conversation_reset (not tied to a compaction row)
t=11856 E.414 power back ONLINE (offline since t=11735)
t=11856 E.415 conversation_reset (not tied to a compaction row)
t=11857 E.416 conversation_reset (not tied to a compaction row)
t=11858 E.417 conversation_reset (not tied to a compaction row)
t=11873 E.418 conversation_reset (not tied to a compaction row)
t=12043 E.419 conversation_reset (not tied to a compaction row)
t=12044 E.420 conversation_reset (not tied to a compaction row)
t=12044 E.421 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12045 E.422 conversation_reset (not tied to a compaction row)
t=12045 E.423 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12047 E.424 conversation_reset (not tied to a compaction row)
t=12047 E.425 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12050 E.426 conversation_reset (not tied to a compaction row)
t=12050 E.427 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12053 E.428 conversation_reset (not tied to a compaction row)
t=12053 E.429 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12055 E.430 conversation_reset (not tied to a compaction row)
t=12055 E.431 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12057 E.432 conversation_reset (not tied to a compaction row)
t=12057 E.433 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12059 E.434 conversation_reset (not tied to a compaction row)
t=12059 E.435 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12045
t=12060 E.436 conversation_reset (not tied to a compaction row)
t=12060 E.437 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12062 E.438 conversation_reset (not tied to a compaction row)
t=12062 E.439 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12065 E.440 conversation_reset (not tied to a compaction row)
t=12065 E.441 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12068 E.442 conversation_reset (not tied to a compaction row)
t=12068 E.443 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12070 E.444 conversation_reset (not tied to a compaction row)
t=12070 E.445 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12060
t=12071 E.446 conversation_reset (not tied to a compaction row)
t=12071 E.447 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12073 E.448 conversation_reset (not tied to a compaction row)
t=12073 E.449 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12076 E.450 conversation_reset (not tied to a compaction row)
t=12076 E.451 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12078 E.452 conversation_reset (not tied to a compaction row)
t=12078 E.453 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12080 E.454 conversation_reset (not tied to a compaction row)
t=12080 E.455 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12082 E.456 conversation_reset (not tied to a compaction row)
t=12082 E.457 A1 advance_ticks(ticks=3) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12085 E.458 conversation_reset (not tied to a compaction row)
t=12085 E.459 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12071
t=12086 E.460 conversation_reset (not tied to a compaction row)
t=12086 E.461 no_tool_call x1 (model replied without a tool call; first step 809)
t=12086 E.462 conversation_reset (not tied to a compaction row)
t=12086 E.463 conversation_reset (not tied to a compaction row)
t=12086 E.464 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12086
t=12087 E.465 conversation_reset (not tied to a compaction row)
t=12087 E.466 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12089 E.467 conversation_reset (not tied to a compaction row)
t=12089 E.468 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12091 E.469 conversation_reset (not tied to a compaction row)
t=12091 E.470 A1 gather(resource_node=10) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=12087
t=12092 E.471 conversation_reset (not tied to a compaction row)
t=12092 E.472 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12094 E.473 conversation_reset (not tied to a compaction row)
t=12094 E.474 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12096 E.475 conversation_reset (not tied to a compaction row)
t=12096 E.476 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12098 E.477 A1 advance_ticks(ticks=2) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=12098 E.478 conversation_reset (not tied to a compaction row)
t=12101 E.479 conversation_reset (not tied to a compaction row)
t=12102 E.480 conversation_reset (not tied to a compaction row)
t=12103 E.481 conversation_reset (not tied to a compaction row)
t=12118 E.482 conversation_reset (not tied to a compaction row)
t=12119 E.483 conversation_reset (not tied to a compaction row)
t=12309 E.484 integrity 15.0->7.1 over 1 steps (declining)
t=12309 E.485 power OFFLINE (buffer 0.00) | agents: 
t=12309 E.486 conversation_reset (not tied to a compaction row)
t=12310 E.487 integrity 7.1->7.0 over 1 steps (declining)
t=12310 E.488 conversation_reset (not tied to a compaction row)
t=12370 E.489 integrity 7.0->1.0 over 1 steps (declining)
t=12370 E.490 conversation_reset (not tied to a compaction row)
t=12380 E.491 integrity 1.0->0.0 over 1 steps (declining)
t=12380 E.492 conversation_reset (not tied to a compaction row)
t=12381 E.493 integrity 0.0->0.0 over 1 steps (declining)
t=12381 E.494 terminal_state -> terminal_loss
t=12102-12381 TERMINAL SEGMENT (last 15 decision turns):
t=12102 A1 gather(resource_type=CryoCrystal) -> started [T 20.62 P 1.02 B 11.13]
t=12103 A0 observe() -> ok [T 20.62 P 1.02 B 11.13]
t=12103 A1 wait_for(max_ticks=20) -> success [T 20.56 P 0.90 B 11.10]
t=12118 A0 observe() -> ok [T 20.56 P 0.90 B 11.10]
t=12118 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.56 P 0.89 B 11.10]
t=12119 A0 observe() -> ok [T 20.56 P 0.89 B 11.10]
t=12119 A1 wait_for(max_ticks=250) -> success [T 19.84 P 0.00 B 10.77]
t=12309 A0 observe() -> ok [T 19.84 P 0.00 B 10.77]
t=12309 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.84 P 0.00 B 10.77]
t=12310 A0 observe() -> ok [T 19.84 P 0.00 B 10.77]
t=12310 A1 wait_for(max_ticks=60) -> pending [T 19.61 P 0.00 B 10.67]
t=12370 A0 observe() -> ok [T 19.61 P 0.00 B 10.67]
t=12370 A1 advance_ticks(ticks=10) -> pending [T 19.58 P 0.00 B 10.65]
t=12380 A0 observe() -> ok [T 19.58 P 0.00 B 10.65]
t=12380 A1 wait_for(max_ticks=30) -> finished [T 19.57 P 0.00 B 10.65]
t=12044-12381 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12044 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false [T 20.83 P 1.48 B 11.23]
t=12059 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false STALE(ended,age=None) [T 20.78 P 1.36 B 11.20]
t=12070 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false STALE(ended,age=None) [T 20.74 P 1.27 B 11.18]
t=12085 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false STALE(ended,age=None) [T 20.68 P 1.15 B 11.16]
t=12086 A1 gather(resource_type=CryoCrystal) -> failed_precondition valid=false STALE(ended,age=None) [T 20.68 P 1.15 B 11.15]
t=12091 A1 gather(resource_node=10) -> failed_precondition valid=false STALE(ended,age=None) [T 20.66 P 1.11 B 11.15]
t=12100 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.62 P 1.03 B 11.13]
t=12102 A1 gather(resource_type=CryoCrystal) -> started [T 20.62 P 1.02 B 11.13]
t=12118 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.56 P 0.89 B 11.10]
t=12309 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.84 P 0.00 B 10.77]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=74 observe=99 wait_for=45 advance_ticks=14 get_rules=0 no_tool=2 fail=0 | dispatch balance A0:41 A1:33
t=3600-7200 dispatch=75 observe=102 wait_for=44 advance_ticks=9 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:35 A1:40
t=7200-10800 dispatch=68 observe=106 wait_for=45 advance_ticks=12 get_rules=0 no_tool=1 fail=1 | dispatch balance A0:31 A1:36
t=10800-14400 dispatch=32 observe=71 wait_for=17 advance_ticks=28 get_rules=0 no_tool=2 fail=28 | dispatch balance A0:10 A1:16
t=371 longest consecutive observe run: 3 turns, 0 ticks
t=12096-12098 longest same-args repeated-failure run: A1 advance_ticks(ticks=2) x2

## S. COMPACTION SUMMARIES
t=0 no compactions
