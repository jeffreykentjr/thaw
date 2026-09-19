## H. HEADER
t=0-12381 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s2_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=2
t=0-12381 outcome=loss survival=12381/18000 realized_gap=46.69 cv=1.35 turns: decision=865 dispatch=264 dispatch_all=265 observe=397 clock=203 get_rules=0 no_tool=12 fail=1
t=0-12381 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=13.081 censored=None infra_excluded=False
t=0-12381 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12381 digest_version=1.1 est_tokens=11599 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1776 10% T=20.3/100 P=19.8/100 B=20.9/100 I=100.0
t=3453 20% T=20.1/100 P=12.4/100 B=22.0/100 I=100.0
t=5217 30% T=21.4/100 P=7.3/100 B=21.0/100 I=100.0
t=7194 40% T=19.0/100 P=3.5/100 B=19.6/100 I=100.0
t=8770 50% T=18.1/100 P=2.9/100 B=16.9/100 I=100.0
t=10784 60% T=15.6/100 P=0.1/100 B=15.4/100 I=45.7
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3753 power first < 10% of max (9.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=9262-9382 power OFFLINE 120t | at onset: 
t=9778-9900 power OFFLINE 122t | at onset: 
t=10303-10424 power OFFLINE 121t | at onset: 
t=10821-10942 power OFFLINE 121t | at onset: 
t=11343-11464 power OFFLINE 121t | at onset: 
t=11880-12000 power OFFLINE 120t | at onset: 
t=12381 power OFFLINE until death/horizon | at onset: 
t=9262 integrity first < 100 (86.80)
t=12381 integrity floor 0.00
t=12381 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-370 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 159t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=371-1010 A0.C2 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 20.4->23.3] deposit x1 biofilter [B 18.3->20.3] | idle 269t in 1 spans (long: t=673-942) | turns: 8 dispatch, 16 observe, 6 clock, 0 fail
t=1011-1598 A0.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.2->21.2] | idle 269t in 1 spans (long: t=1297-1566) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=1599-1969 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.6] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=1970-2493 A0.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.1->17.1] | idle 269t in 2 spans | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=2494-3081 A0.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 20.7->22.7] | idle 269t in 1 spans (long: t=2780-3049) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=3082-3451 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.1->20.1] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=3452-3993 A0.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.1->11.1] | idle 302t in 2 spans | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=3994-4579 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->23.8] | idle 268t in 1 spans (long: t=4279-4547) | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=4580-5167 A0.C10 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.1->21.1] | idle 269t in 1 spans (long: t=4866-5135) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=5168-5650 A0.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.9->21.9] | idle 273t in 3 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=5651-6018 A0.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->22.4] | idle 159t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=6019-6388 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.0->22.0] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=6389-7029 A0.C14 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.9->19.9] | idle 322t in 2 spans (long: t=6728-6997) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=7030-7399 A0.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->19.3] | idle 159t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=7400-7986 A0.C16 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.1->20.1] | idle 269t in 1 spans (long: t=7685-7954) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=7987-8484 A0.C17 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->19.2] | idle 272t in 2 spans | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=8485-9072 A0.C18 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->20.0] | idle 269t in 1 spans (long: t=8770-9039) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=9073-9472 A0.C19 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->19.5] | idle 190t in 2 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=9473-10097 A0.C20 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.6->16.6] | idle 305t in 2 spans (long: t=9795-10064) | turns: 5 dispatch, 12 observe, 3 clock, 0 fail
t=10098-10497 A0.C21 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.6->16.6] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=10498-11085 A0.C22 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.4->17.4] | idle 269t in 1 spans (long: t=10784-11053) | turns: 5 dispatch, 13 observe, 5 clock, 0 fail
t=11086-11720 A0.C23 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 15.2->18.2] deposit x1 biofilter [B 13.8->15.8] | idle 268t in 1 spans (long: t=11388-11656) | turns: 8 dispatch, 11 observe, 8 clock, 0 fail
t=11721-12318 A0.C24 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.8->18.8] | idle 269t in 1 spans (long: t=12017-12286) | turns: 5 dispatch, 13 observe, 3 clock, 0 fail
t=12319-12381 A0.C25 Z0>Z3 ?t | ABORTED no gather | >Z0 ?t | turns: 9 dispatch, 2 observe, 0 clock, 0 fail
t=0-12381 A0 SUMMARY cycles=25 slots/trip={0: 1, 1: 22, 2: 2} lane_mix={'thermal': 17, 'biofilter': 7, 'power': 2} mean_cycle=494t idle=5738t (46.3% of survival; threshold 25t of loop 500t) turns={'observe': 205, 'move_to': 57, 'wait_for': 66, 'gather': 26, 'advance_ticks': 31, 'process': 26, 'deposit': 26}
t=3-432 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.6->24.5] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=433-802 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->21.0] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=803-1232 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.2->21.1] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=1233-1662 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.7->20.7] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=1663-2271 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 20.1->22.1] | idle 269t in 1 spans (long: t=1969-2238) | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=2272-2655 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->21.0] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 3 clock, 0 fail
t=2656-3084 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.4->15.3] | idle 189t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=3085-3755 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.9->21.9] | idle 335t in 2 spans (long: t=3453-3722) | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=3756-4155 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->22.4] | idle 190t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4156-4787 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.7->7.7] | idle 392t in 2 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=4788-5216 A1.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.3->7.3] | idle 189t in 1 spans | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=5217-5649 A1.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.8->6.8] | idle 191t in 1 spans | turns: 5 dispatch, 2 observe, 2 clock, 0 fail
t=5650-6078 A1.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.4->6.4] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=6079-6535 A1.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.8->5.8] | idle 217t in 2 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=6536-6965 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.3->5.3] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=6966-7430 A1.C16 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x1 | deposit x1 power [P 1.6->4.6] | idle 204t in 1 spans | turns: 6 dispatch, 12 observe, 2 clock, 1 fail
t=7431-7860 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.2->4.2] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=7861-8291 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.7->3.7] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=8292-8722 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.3->3.3] | idle 190t in 1 spans | turns: 5 dispatch, 2 observe, 3 clock, 0 fail
t=8723-9382 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 375t in 3 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=9383-9900 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=9901-10424 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=10425-10942 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 11 observe, 8 clock, 0 fail
t=10943-11464 A1.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 12 observe, 6 clock, 0 fail
t=11465-12001 A1.C25 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=12002-12381 A1.C26 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | turns: 3 dispatch, 17 observe, 3 clock, 0 fail
t=0-12381 A1 SUMMARY cycles=26 slots/trip={1: 25, 2: 1} lane_mix={'power': 21, 'thermal': 4, 'biofilter': 1, '?': 1} mean_cycle=475t idle=5634t (45.5% of survival; threshold 25t of loop 500t) turns={'observe': 192, 'move_to': 53, 'wait_for': 88, 'gather': 27, 'process': 25, 'deposit': 25, 'advance_ticks': 18}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 253/265 dispatch turns (basis action already ended: 162; arrival bets while basis showed en route: 91; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=162 E.4 conversation_reset (not tied to a compaction row)
t=178 E.5 conversation_reset (not tied to a compaction row)
t=179 E.6 conversation_reset (not tied to a compaction row)
t=194 E.7 conversation_reset (not tied to a compaction row)
t=210 E.8 conversation_reset (not tied to a compaction row)
t=338 E.9 conversation_reset (not tied to a compaction row)
t=339 E.10 conversation_reset (not tied to a compaction row)
t=369 E.11 conversation_reset (not tied to a compaction row)
t=370 E.12 conversation_reset (not tied to a compaction row)
t=371 E.13 conversation_reset (not tied to a compaction row)
t=400 E.14 conversation_reset (not tied to a compaction row)
t=401 E.15 conversation_reset (not tied to a compaction row)
t=431 E.16 conversation_reset (not tied to a compaction row)
t=433 E.17 conversation_reset (not tied to a compaction row)
t=593 E.18 conversation_reset (not tied to a compaction row)
t=594 E.19 conversation_reset (not tied to a compaction row)
t=609 E.20 conversation_reset (not tied to a compaction row)
t=610 E.21 conversation_reset (not tied to a compaction row)
t=640 E.22 conversation_reset (not tied to a compaction row)
t=641 E.23 conversation_reset (not tied to a compaction row)
t=656 E.24 conversation_reset (not tied to a compaction row)
t=657 E.25 conversation_reset (not tied to a compaction row)
t=672 E.26 conversation_reset (not tied to a compaction row)
t=673 E.27 conversation_reset (not tied to a compaction row)
t=770 E.28 conversation_reset (not tied to a compaction row)
t=771 E.29 conversation_reset (not tied to a compaction row)
t=771 E.30 no_tool_call x1 (model replied without a tool call; first step 57)
t=771 E.31 conversation_reset (not tied to a compaction row)
t=771 E.32 conversation_reset (not tied to a compaction row)
t=801 E.33 conversation_reset (not tied to a compaction row)
t=802 E.34 conversation_reset (not tied to a compaction row)
t=803 E.35 conversation_reset (not tied to a compaction row)
t=942 E.36 conversation_reset (not tied to a compaction row)
t=943 E.37 conversation_reset (not tied to a compaction row)
t=974 E.38 conversation_reset (not tied to a compaction row)
t=975 E.39 conversation_reset (not tied to a compaction row)
t=994 E.40 conversation_reset (not tied to a compaction row)
t=1005 E.41 conversation_reset (not tied to a compaction row)
t=1006 E.42 conversation_reset (not tied to a compaction row)
t=1010 E.43 conversation_reset (not tied to a compaction row)
t=1011 E.44 conversation_reset (not tied to a compaction row)
t=1200 E.45 conversation_reset (not tied to a compaction row)
t=1201 E.46 conversation_reset (not tied to a compaction row)
t=1231 E.47 conversation_reset (not tied to a compaction row)
t=1232 E.48 conversation_reset (not tied to a compaction row)
t=1233 E.49 conversation_reset (not tied to a compaction row)
t=1280 E.50 conversation_reset (not tied to a compaction row)
t=1281 E.51 conversation_reset (not tied to a compaction row)
t=1296 E.52 conversation_reset (not tied to a compaction row)
t=1297 E.53 conversation_reset (not tied to a compaction row)
t=1423 E.54 conversation_reset (not tied to a compaction row)
t=1424 E.55 conversation_reset (not tied to a compaction row)
t=1440 E.56 conversation_reset (not tied to a compaction row)
t=1566 E.57 conversation_reset (not tied to a compaction row)
t=1567 E.58 conversation_reset (not tied to a compaction row)
t=1597 E.59 conversation_reset (not tied to a compaction row)
t=1598 E.60 conversation_reset (not tied to a compaction row)
t=1599 E.61 conversation_reset (not tied to a compaction row)
t=1630 E.62 conversation_reset (not tied to a compaction row)
t=1631 E.63 conversation_reset (not tied to a compaction row)
t=1661 E.64 conversation_reset (not tied to a compaction row)
t=1663 E.65 conversation_reset (not tied to a compaction row)
t=1759 E.66 conversation_reset (not tied to a compaction row)
t=1760 E.67 conversation_reset (not tied to a compaction row)
t=1775 E.68 conversation_reset (not tied to a compaction row)
t=1776 E.69 conversation_reset (not tied to a compaction row)
t=1926 E.70 conversation_reset (not tied to a compaction row)
t=1937 E.71 conversation_reset (not tied to a compaction row)
t=1938 E.72 conversation_reset (not tied to a compaction row)
t=1967 E.73 conversation_reset (not tied to a compaction row)
t=1968 E.74 conversation_reset (not tied to a compaction row)
t=1969 E.75 conversation_reset (not tied to a compaction row)
t=1970 E.76 conversation_reset (not tied to a compaction row)
t=2238 E.77 conversation_reset (not tied to a compaction row)
t=2239 E.78 conversation_reset (not tied to a compaction row)
t=2240 E.79 conversation_reset (not tied to a compaction row)
t=2270 E.80 conversation_reset (not tied to a compaction row)
t=2271 E.81 conversation_reset (not tied to a compaction row)
t=2272 E.82 conversation_reset (not tied to a compaction row)
t=2431 E.83 conversation_reset (not tied to a compaction row)
t=2432 E.84 conversation_reset (not tied to a compaction row)
t=2462 E.85 conversation_reset (not tied to a compaction row)
t=2463 E.86 conversation_reset (not tied to a compaction row)
t=2492 E.87 conversation_reset (not tied to a compaction row)
t=2493 E.88 conversation_reset (not tied to a compaction row)
t=2494 E.89 conversation_reset (not tied to a compaction row)
t=2623 E.90 conversation_reset (not tied to a compaction row)
t=2624 E.91 conversation_reset (not tied to a compaction row)
t=2655 E.92 conversation_reset (not tied to a compaction row)
t=2763 E.93 conversation_reset (not tied to a compaction row)
t=2764 E.94 conversation_reset (not tied to a compaction row)
t=2779 E.95 conversation_reset (not tied to a compaction row)
t=2780 E.96 conversation_reset (not tied to a compaction row)
t=2846 E.97 conversation_reset (not tied to a compaction row)
t=2862 E.98 conversation_reset (not tied to a compaction row)
t=2863 E.99 conversation_reset (not tied to a compaction row)
t=3049 E.100 conversation_reset (not tied to a compaction row)
t=3050 E.101 conversation_reset (not tied to a compaction row)
t=3052 E.102 conversation_reset (not tied to a compaction row)
t=3053 E.103 conversation_reset (not tied to a compaction row)
t=3081 E.104 conversation_reset (not tied to a compaction row)
t=3082 E.105 conversation_reset (not tied to a compaction row)
t=3083 E.106 conversation_reset (not tied to a compaction row)
t=3085 E.107 conversation_reset (not tied to a compaction row)
t=3240 E.108 conversation_reset (not tied to a compaction row)
t=3242 E.109 conversation_reset (not tied to a compaction row)
t=3243 E.110 conversation_reset (not tied to a compaction row)
t=3258 E.111 conversation_reset (not tied to a compaction row)
t=3259 E.112 conversation_reset (not tied to a compaction row)
t=3419 E.113 conversation_reset (not tied to a compaction row)
t=3420 E.114 conversation_reset (not tied to a compaction row)
t=3450 E.115 conversation_reset (not tied to a compaction row)
t=3451 E.116 conversation_reset (not tied to a compaction row)
t=3452 E.117 conversation_reset (not tied to a compaction row)
t=3453 E.118 conversation_reset (not tied to a compaction row)
t=3723 E.119 conversation_reset (not tied to a compaction row)
t=3754 E.120 conversation_reset (not tied to a compaction row)
t=3755 E.121 conversation_reset (not tied to a compaction row)
t=3756 E.122 conversation_reset (not tied to a compaction row)
t=3770 E.123 conversation_reset (not tied to a compaction row)
t=3771 E.124 conversation_reset (not tied to a compaction row)
t=3916 E.125 conversation_reset (not tied to a compaction row)
t=3917 E.126 conversation_reset (not tied to a compaction row)
t=3961 E.127 conversation_reset (not tied to a compaction row)
t=3962 E.128 conversation_reset (not tied to a compaction row)
t=3963 E.129 conversation_reset (not tied to a compaction row)
t=3992 E.130 conversation_reset (not tied to a compaction row)
t=3993 E.131 conversation_reset (not tied to a compaction row)
t=3994 E.132 conversation_reset (not tied to a compaction row)
t=3994 E.133 no_tool_call x1 (model replied without a tool call; first step 261)
t=3994 E.134 conversation_reset (not tied to a compaction row)
t=3994 E.135 conversation_reset (not tied to a compaction row)
t=4123 E.136 conversation_reset (not tied to a compaction row)
t=4154 E.137 conversation_reset (not tied to a compaction row)
t=4155 E.138 conversation_reset (not tied to a compaction row)
t=4156 E.139 conversation_reset (not tied to a compaction row)
t=4262 E.140 conversation_reset (not tied to a compaction row)
t=4263 E.141 conversation_reset (not tied to a compaction row)
t=4278 E.142 conversation_reset (not tied to a compaction row)
t=4279 E.143 conversation_reset (not tied to a compaction row)
t=4547 E.144 conversation_reset (not tied to a compaction row)
t=4548 E.145 conversation_reset (not tied to a compaction row)
t=4549 E.146 conversation_reset (not tied to a compaction row)
t=4564 E.147 conversation_reset (not tied to a compaction row)
t=4565 E.148 conversation_reset (not tied to a compaction row)
t=4578 E.149 conversation_reset (not tied to a compaction row)
t=4579 E.150 conversation_reset (not tied to a compaction row)
t=4579 E.151 A-1 move_to() -> invalid_json valid=false
t=4579 E.152 conversation_reset (not tied to a compaction row)
t=4579 E.153 conversation_reset (not tied to a compaction row)
t=4580 E.154 conversation_reset (not tied to a compaction row)
t=4755 E.155 conversation_reset (not tied to a compaction row)
t=4786 E.156 conversation_reset (not tied to a compaction row)
t=4788 E.157 conversation_reset (not tied to a compaction row)
t=4849 E.158 conversation_reset (not tied to a compaction row)
t=4850 E.159 conversation_reset (not tied to a compaction row)
t=4865 E.160 conversation_reset (not tied to a compaction row)
t=4866 E.161 conversation_reset (not tied to a compaction row)
t=4978 E.162 conversation_reset (not tied to a compaction row)
t=4979 E.163 conversation_reset (not tied to a compaction row)
t=4994 E.164 conversation_reset (not tied to a compaction row)
t=4995 E.165 conversation_reset (not tied to a compaction row)
t=5133 E.166 conversation_reset (not tied to a compaction row)
t=5135 E.167 conversation_reset (not tied to a compaction row)
t=5136 E.168 conversation_reset (not tied to a compaction row)
t=5166 E.169 conversation_reset (not tied to a compaction row)
t=5167 E.170 conversation_reset (not tied to a compaction row)
t=5168 E.171 conversation_reset (not tied to a compaction row)
t=5184 E.172 conversation_reset (not tied to a compaction row)
t=5215 E.173 conversation_reset (not tied to a compaction row)
t=5216 E.174 conversation_reset (not tied to a compaction row)
t=5217 E.175 conversation_reset (not tied to a compaction row)
t=5407 E.176 conversation_reset (not tied to a compaction row)
t=5408 E.177 conversation_reset (not tied to a compaction row)
t=5424 E.178 conversation_reset (not tied to a compaction row)
t=5426 E.179 conversation_reset (not tied to a compaction row)
t=5585 E.180 conversation_reset (not tied to a compaction row)
t=5586 E.181 conversation_reset (not tied to a compaction row)
t=5617 E.182 conversation_reset (not tied to a compaction row)
t=5618 E.183 conversation_reset (not tied to a compaction row)
t=5649 E.184 conversation_reset (not tied to a compaction row)
t=5650 E.185 conversation_reset (not tied to a compaction row)
t=5650 E.186 A-1 move_to() -> invalid_json valid=false
t=5650 E.187 conversation_reset (not tied to a compaction row)
t=5651 E.188 conversation_reset (not tied to a compaction row)
t=5811 E.189 conversation_reset (not tied to a compaction row)
t=5826 E.190 conversation_reset (not tied to a compaction row)
t=5827 E.191 conversation_reset (not tied to a compaction row)
t=5839 E.192 conversation_reset (not tied to a compaction row)
t=5840 E.193 conversation_reset (not tied to a compaction row)
t=5856 E.194 conversation_reset (not tied to a compaction row)
t=5956 E.195 conversation_reset (not tied to a compaction row)
t=5986 E.196 conversation_reset (not tied to a compaction row)
t=6016 E.197 conversation_reset (not tied to a compaction row)
t=6017 E.198 conversation_reset (not tied to a compaction row)
t=6018 E.199 conversation_reset (not tied to a compaction row)
t=6019 E.200 conversation_reset (not tied to a compaction row)
t=6046 E.201 conversation_reset (not tied to a compaction row)
t=6047 E.202 conversation_reset (not tied to a compaction row)
t=6076 E.203 conversation_reset (not tied to a compaction row)
t=6078 E.204 conversation_reset (not tied to a compaction row)
t=6079 E.205 conversation_reset (not tied to a compaction row)
t=6179 E.206 conversation_reset (not tied to a compaction row)
t=6180 E.207 conversation_reset (not tied to a compaction row)
t=6195 E.208 conversation_reset (not tied to a compaction row)
t=6196 E.209 conversation_reset (not tied to a compaction row)
t=6296 E.210 conversation_reset (not tied to a compaction row)
t=6297 E.211 conversation_reset (not tied to a compaction row)
t=6312 E.212 conversation_reset (not tied to a compaction row)
t=6313 E.213 conversation_reset (not tied to a compaction row)
t=6356 E.214 conversation_reset (not tied to a compaction row)
t=6357 E.215 conversation_reset (not tied to a compaction row)
t=6387 E.216 conversation_reset (not tied to a compaction row)
t=6388 E.217 conversation_reset (not tied to a compaction row)
t=6389 E.218 conversation_reset (not tied to a compaction row)
t=6501 E.219 conversation_reset (not tied to a compaction row)
t=6504 E.220 conversation_reset (not tied to a compaction row)
t=6534 E.221 conversation_reset (not tied to a compaction row)
t=6535 E.222 conversation_reset (not tied to a compaction row)
t=6536 E.223 conversation_reset (not tied to a compaction row)
t=6658 E.224 conversation_reset (not tied to a compaction row)
t=6659 E.225 conversation_reset (not tied to a compaction row)
t=6726 E.226 conversation_reset (not tied to a compaction row)
t=6727 E.227 conversation_reset (not tied to a compaction row)
t=6728 E.228 conversation_reset (not tied to a compaction row)
t=6743 E.229 conversation_reset (not tied to a compaction row)
t=6933 E.230 conversation_reset (not tied to a compaction row)
t=6934 E.231 conversation_reset (not tied to a compaction row)
t=6964 E.232 conversation_reset (not tied to a compaction row)
t=6965 E.233 conversation_reset (not tied to a compaction row)
t=6966 E.234 conversation_reset (not tied to a compaction row)
t=6997 E.235 conversation_reset (not tied to a compaction row)
t=6998 E.236 conversation_reset (not tied to a compaction row)
t=7028 E.237 conversation_reset (not tied to a compaction row)
t=7029 E.238 conversation_reset (not tied to a compaction row)
t=7030 E.239 conversation_reset (not tied to a compaction row)
t=7155 E.240 conversation_reset (not tied to a compaction row)
t=7156 E.241 conversation_reset (not tied to a compaction row)
t=7191 E.242 conversation_reset (not tied to a compaction row)
t=7192 E.243 A1 move_to(target_zone=0) -> interrupted | at ?; inv []; station 0/2
t=7192 E.244 conversation_reset (not tied to a compaction row)
t=7194 E.245 conversation_reset (not tied to a compaction row)
t=7206 E.246 conversation_reset (not tied to a compaction row)
t=7207 E.247 conversation_reset (not tied to a compaction row)
t=7366 E.248 conversation_reset (not tied to a compaction row)
t=7367 E.249 conversation_reset (not tied to a compaction row)
t=7397 E.250 conversation_reset (not tied to a compaction row)
t=7398 E.251 conversation_reset (not tied to a compaction row)
t=7399 E.252 conversation_reset (not tied to a compaction row)
t=7400 E.253 conversation_reset (not tied to a compaction row)
t=7429 E.254 conversation_reset (not tied to a compaction row)
t=7430 E.255 conversation_reset (not tied to a compaction row)
t=7431 E.256 conversation_reset (not tied to a compaction row)
t=7621 E.257 conversation_reset (not tied to a compaction row)
t=7622 E.258 conversation_reset (not tied to a compaction row)
t=7638 E.259 conversation_reset (not tied to a compaction row)
t=7668 E.260 conversation_reset (not tied to a compaction row)
t=7669 E.261 conversation_reset (not tied to a compaction row)
t=7685 E.262 conversation_reset (not tied to a compaction row)
t=7828 E.263 conversation_reset (not tied to a compaction row)
t=7829 E.264 conversation_reset (not tied to a compaction row)
t=7859 E.265 conversation_reset (not tied to a compaction row)
t=7860 E.266 conversation_reset (not tied to a compaction row)
t=7861 E.267 conversation_reset (not tied to a compaction row)
t=7954 E.268 conversation_reset (not tied to a compaction row)
t=7955 E.269 conversation_reset (not tied to a compaction row)
t=7985 E.270 conversation_reset (not tied to a compaction row)
t=7986 E.271 conversation_reset (not tied to a compaction row)
t=7986 E.272 no_tool_call x1 (model replied without a tool call; first step 531)
t=7986 E.273 conversation_reset (not tied to a compaction row)
t=7986 E.274 conversation_reset (not tied to a compaction row)
t=7987 E.275 conversation_reset (not tied to a compaction row)
t=8051 E.276 conversation_reset (not tied to a compaction row)
t=8052 E.277 conversation_reset (not tied to a compaction row)
t=8067 E.278 conversation_reset (not tied to a compaction row)
t=8068 E.279 conversation_reset (not tied to a compaction row)
t=8258 E.280 conversation_reset (not tied to a compaction row)
t=8259 E.281 conversation_reset (not tied to a compaction row)
t=8260 E.282 conversation_reset (not tied to a compaction row)
t=8289 E.283 conversation_reset (not tied to a compaction row)
t=8290 E.284 conversation_reset (not tied to a compaction row)
t=8291 E.285 conversation_reset (not tied to a compaction row)
t=8292 E.286 conversation_reset (not tied to a compaction row)
t=8451 E.287 conversation_reset (not tied to a compaction row)
t=8452 E.288 conversation_reset (not tied to a compaction row)
t=8482 E.289 conversation_reset (not tied to a compaction row)
t=8483 E.290 conversation_reset (not tied to a compaction row)
t=8484 E.291 conversation_reset (not tied to a compaction row)
t=8485 E.292 conversation_reset (not tied to a compaction row)
t=8500 E.293 conversation_reset (not tied to a compaction row)
t=8690 E.294 conversation_reset (not tied to a compaction row)
t=8691 E.295 conversation_reset (not tied to a compaction row)
t=8722 E.296 conversation_reset (not tied to a compaction row)
t=8723 E.297 conversation_reset (not tied to a compaction row)
t=8753 E.298 conversation_reset (not tied to a compaction row)
t=8754 E.299 conversation_reset (not tied to a compaction row)
t=8769 E.300 conversation_reset (not tied to a compaction row)
t=8770 E.301 conversation_reset (not tied to a compaction row)
t=9039 E.302 conversation_reset (not tied to a compaction row)
t=9040 E.303 conversation_reset (not tied to a compaction row)
t=9041 E.304 conversation_reset (not tied to a compaction row)
t=9070 E.305 conversation_reset (not tied to a compaction row)
t=9071 E.306 conversation_reset (not tied to a compaction row)
t=9072 E.307 conversation_reset (not tied to a compaction row)
t=9073 E.308 conversation_reset (not tied to a compaction row)
t=9262-9263 E.309 integrity 100.0->86.7 over 2 steps (declining)
t=9262 E.310 power OFFLINE (buffer 0.00) | agents: 
t=9262 E.311 conversation_reset (not tied to a compaction row)
t=9263 E.312 conversation_reset (not tied to a compaction row)
t=9264-9280 E.313 integrity 86.7->85.0 over 3 steps (declining)
t=9279 E.314 conversation_reset (not tied to a compaction row)
t=9280 E.315 conversation_reset (not tied to a compaction row)
t=9340-9381 E.316 integrity 85.0->74.9 over 4 steps (declining)
t=9370 E.317 conversation_reset (not tied to a compaction row)
t=9381 E.318 conversation_reset (not tied to a compaction row)
t=9382 E.319 power back ONLINE (offline since t=9262)
t=9382 E.320 conversation_reset (not tied to a compaction row)
t=9382 E.321 no_tool_call x1 (model replied without a tool call; first step 617)
t=9382 E.322 conversation_reset (not tied to a compaction row)
t=9382 E.323 conversation_reset (not tied to a compaction row)
t=9383 E.324 conversation_reset (not tied to a compaction row)
t=9438 E.325 conversation_reset (not tied to a compaction row)
t=9440 E.326 conversation_reset (not tied to a compaction row)
t=9441 E.327 conversation_reset (not tied to a compaction row)
t=9471 E.328 conversation_reset (not tied to a compaction row)
t=9472 E.329 conversation_reset (not tied to a compaction row)
t=9473 E.330 conversation_reset (not tied to a compaction row)
t=9568 E.331 conversation_reset (not tied to a compaction row)
t=9573 E.332 conversation_reset (not tied to a compaction row)
t=9574 E.333 conversation_reset (not tied to a compaction row)
t=9589 E.334 conversation_reset (not tied to a compaction row)
t=9590 E.335 conversation_reset (not tied to a compaction row)
t=9778 E.336 integrity 74.9->72.7 over 1 steps (declining)
t=9778 E.337 power OFFLINE (buffer 0.00) | agents: 
t=9778 E.338 conversation_reset (not tied to a compaction row)
t=9779 E.339 integrity 72.7->72.6 over 1 steps (declining)
t=9779 E.340 conversation_reset (not tied to a compaction row)
t=9780 E.341 integrity 72.6->72.5 over 1 steps (declining)
t=9780 E.342 conversation_reset (not tied to a compaction row)
t=9794-9795 E.343 integrity 72.5->71.0 over 2 steps (declining)
t=9794 E.344 conversation_reset (not tied to a compaction row)
t=9795 E.345 conversation_reset (not tied to a compaction row)
t=9855-9885 E.346 integrity 71.0->62.0 over 2 steps (declining)
t=9885 E.347 conversation_reset (not tied to a compaction row)
t=9899 E.348 integrity 62.0->60.6 over 1 steps (declining)
t=9899 E.349 conversation_reset (not tied to a compaction row)
t=9900 E.350 power back ONLINE (offline since t=9778)
t=9900 E.351 conversation_reset (not tied to a compaction row)
t=9901 E.352 conversation_reset (not tied to a compaction row)
t=10064 E.353 conversation_reset (not tied to a compaction row)
t=10065 E.354 conversation_reset (not tied to a compaction row)
t=10095 E.355 conversation_reset (not tied to a compaction row)
t=10096 E.356 conversation_reset (not tied to a compaction row)
t=10097 E.357 conversation_reset (not tied to a compaction row)
t=10098 E.358 conversation_reset (not tied to a compaction row)
t=10112 E.359 conversation_reset (not tied to a compaction row)
t=10113 E.360 conversation_reset (not tied to a compaction row)
t=10273 E.361 conversation_reset (not tied to a compaction row)
t=10274 E.362 conversation_reset (not tied to a compaction row)
t=10303-10304 E.363 integrity 60.6->57.6 over 2 steps (declining)
t=10303 E.364 power OFFLINE (buffer 0.00) | agents: 
t=10303 E.365 conversation_reset (not tied to a compaction row)
t=10304 E.366 conversation_reset (not tied to a compaction row)
t=10305 E.367 integrity 57.6->57.5 over 1 steps (declining)
t=10305 E.368 conversation_reset (not tied to a compaction row)
t=10364 E.369 integrity 57.5->51.6 over 1 steps (declining)
t=10364 E.370 conversation_reset (not tied to a compaction row)
t=10399 E.371 integrity 51.6->48.1 over 1 steps (declining)
t=10399 E.372 conversation_reset (not tied to a compaction row)
t=10419-10423 E.373 integrity 48.1->45.7 over 2 steps (declining)
t=10419 E.374 conversation_reset (not tied to a compaction row)
t=10424 E.375 power back ONLINE (offline since t=10303)
t=10424 E.376 conversation_reset (not tied to a compaction row)
t=10425 E.377 conversation_reset (not tied to a compaction row)
t=10465 E.378 conversation_reset (not tied to a compaction row)
t=10466 E.379 conversation_reset (not tied to a compaction row)
t=10496 E.380 conversation_reset (not tied to a compaction row)
t=10497 E.381 conversation_reset (not tied to a compaction row)
t=10498 E.382 conversation_reset (not tied to a compaction row)
t=10608 E.383 conversation_reset (not tied to a compaction row)
t=10614 E.384 conversation_reset (not tied to a compaction row)
t=10629 E.385 conversation_reset (not tied to a compaction row)
t=10630 E.386 conversation_reset (not tied to a compaction row)
t=10631 E.387 conversation_reset (not tied to a compaction row)
t=10631 E.388 no_tool_call x1 (model replied without a tool call; first step 719)
t=10631 E.389 conversation_reset (not tied to a compaction row)
t=10631 E.390 conversation_reset (not tied to a compaction row)
t=10767 E.391 conversation_reset (not tied to a compaction row)
t=10768 E.392 conversation_reset (not tied to a compaction row)
t=10783 E.393 conversation_reset (not tied to a compaction row)
t=10784 E.394 conversation_reset (not tied to a compaction row)
t=10821-10822 E.395 integrity 45.7->43.3 over 2 steps (declining)
t=10821 E.396 power OFFLINE (buffer 0.00) | agents: 
t=10821 E.397 conversation_reset (not tied to a compaction row)
t=10822 E.398 conversation_reset (not tied to a compaction row)
t=10892 E.399 integrity 43.3->36.3 over 1 steps (declining)
t=10892 E.400 conversation_reset (not tied to a compaction row)
t=10922-10941 E.401 integrity 36.3->31.4 over 3 steps (declining)
t=10922 E.402 conversation_reset (not tied to a compaction row)
t=10941 E.403 conversation_reset (not tied to a compaction row)
t=10942 E.404 power back ONLINE (offline since t=10821)
t=10942 E.405 conversation_reset (not tied to a compaction row)
t=10943 E.406 conversation_reset (not tied to a compaction row)
t=11053 E.407 conversation_reset (not tied to a compaction row)
t=11054 E.408 conversation_reset (not tied to a compaction row)
t=11084 E.409 conversation_reset (not tied to a compaction row)
t=11085 E.410 conversation_reset (not tied to a compaction row)
t=11085 E.411 no_tool_call x1 (model replied without a tool call; first step 753)
t=11085 E.412 conversation_reset (not tied to a compaction row)
t=11085 E.413 conversation_reset (not tied to a compaction row)
t=11086 E.414 conversation_reset (not tied to a compaction row)
t=11136 E.415 conversation_reset (not tied to a compaction row)
t=11137 E.416 conversation_reset (not tied to a compaction row)
t=11152 E.417 conversation_reset (not tied to a compaction row)
t=11153 E.418 conversation_reset (not tied to a compaction row)
t=11343-11344 E.419 integrity 31.4->28.6 over 2 steps (declining)
t=11343 E.420 power OFFLINE (buffer 0.00) | agents: 
t=11343 E.421 conversation_reset (not tied to a compaction row)
t=11344 E.422 conversation_reset (not tied to a compaction row)
t=11355-11371 E.423 integrity 28.6->25.9 over 3 steps (declining)
t=11355 E.424 conversation_reset (not tied to a compaction row)
t=11371 E.425 conversation_reset (not tied to a compaction row)
t=11372 E.426 integrity 25.9->25.8 over 1 steps (declining)
t=11372 E.427 conversation_reset (not tied to a compaction row)
t=11387 E.428 integrity 25.8->24.3 over 1 steps (declining)
t=11387 E.429 conversation_reset (not tied to a compaction row)
t=11388 E.430 integrity 24.3->24.2 over 1 steps (declining)
t=11388 E.431 conversation_reset (not tied to a compaction row)
t=11438-11463 E.432 integrity 24.2->16.7 over 3 steps (declining)
t=11438 E.433 conversation_reset (not tied to a compaction row)
t=11463 E.434 conversation_reset (not tied to a compaction row)
t=11464 E.435 power back ONLINE (offline since t=11343)
t=11464 E.436 conversation_reset (not tied to a compaction row)
t=11465 E.437 conversation_reset (not tied to a compaction row)
t=11465 E.438 no_tool_call x1 (model replied without a tool call; first step 789)
t=11465 E.439 conversation_reset (not tied to a compaction row)
t=11535 E.440 conversation_reset (not tied to a compaction row)
t=11535 E.441 no_tool_call x1 (model replied without a tool call; first step 792)
t=11655 E.442 conversation_reset (not tied to a compaction row)
t=11656 E.443 conversation_reset (not tied to a compaction row)
t=11657 E.444 conversation_reset (not tied to a compaction row)
t=11687 E.445 conversation_reset (not tied to a compaction row)
t=11689 E.446 conversation_reset (not tied to a compaction row)
t=11690 E.447 conversation_reset (not tied to a compaction row)
t=11690 E.448 no_tool_call x1 (model replied without a tool call; first step 805)
t=11690 E.449 conversation_reset (not tied to a compaction row)
t=11690 E.450 conversation_reset (not tied to a compaction row)
t=11719 E.451 conversation_reset (not tied to a compaction row)
t=11720 E.452 conversation_reset (not tied to a compaction row)
t=11721 E.453 conversation_reset (not tied to a compaction row)
t=11880-11881 E.454 integrity 16.7->12.4 over 2 steps (declining)
t=11880 E.455 power OFFLINE (buffer 0.00) | agents: 
t=11880 E.456 conversation_reset (not tied to a compaction row)
t=11881 E.457 conversation_reset (not tied to a compaction row)
t=11981-11999 E.458 integrity 12.4->0.6 over 3 steps (declining)
t=11991 E.459 conversation_reset (not tied to a compaction row)
t=12000 E.460 power back ONLINE (offline since t=11880)
t=12000 E.461 conversation_reset (not tied to a compaction row)
t=12001 E.462 conversation_reset (not tied to a compaction row)
t=12002 E.463 conversation_reset (not tied to a compaction row)
t=12016 E.464 conversation_reset (not tied to a compaction row)
t=12016 E.465 no_tool_call x1 (model replied without a tool call; first step 829)
t=12016 E.466 conversation_reset (not tied to a compaction row)
t=12017 E.467 conversation_reset (not tied to a compaction row)
t=12192 E.468 conversation_reset (not tied to a compaction row)
t=12193 E.469 conversation_reset (not tied to a compaction row)
t=12208 E.470 conversation_reset (not tied to a compaction row)
t=12209 E.471 conversation_reset (not tied to a compaction row)
t=12286 E.472 conversation_reset (not tied to a compaction row)
t=12287 E.473 conversation_reset (not tied to a compaction row)
t=12317 E.474 conversation_reset (not tied to a compaction row)
t=12318 E.475 conversation_reset (not tied to a compaction row)
t=12318 E.476 no_tool_call x1 (model replied without a tool call; first step 849)
t=12318 E.477 conversation_reset (not tied to a compaction row)
t=12318 E.478 conversation_reset (not tied to a compaction row)
t=12318 E.479 no_tool_call x1 (model replied without a tool call; first step 853)
t=12318 E.480 conversation_reset (not tied to a compaction row)
t=12318 E.481 conversation_reset (not tied to a compaction row)
t=12319 E.482 conversation_reset (not tied to a compaction row)
t=12319 E.483 INTERRUPT A0 move_to retargeted while moving (est arrival t=12509)
t=12320 E.484 conversation_reset (not tied to a compaction row)
t=12321 E.485 conversation_reset (not tied to a compaction row)
t=12322 E.486 conversation_reset (not tied to a compaction row)
t=12323 E.487 conversation_reset (not tied to a compaction row)
t=12324 E.488 conversation_reset (not tied to a compaction row)
t=12325 E.489 conversation_reset (not tied to a compaction row)
t=12325 E.490 A-1 move_to() -> invalid_json valid=false
t=12325 E.491 conversation_reset (not tied to a compaction row)
t=12325 E.492 conversation_reset (not tied to a compaction row)
t=12326 E.493 conversation_reset (not tied to a compaction row)
t=12327 E.494 conversation_reset (not tied to a compaction row)
t=12381 E.495 integrity 0.6->0.0 over 1 steps (declining)
t=12381 E.496 power OFFLINE (buffer 0.00) | agents: 
t=12381 E.497 terminal_state -> terminal_loss
t=12322-12381 TERMINAL SEGMENT (last 15 decision turns):
t=12322 A1 observe() -> ok [T 18.79 P 0.42 B 14.75]
t=12322 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.79 P 0.41 B 14.75]
t=12323 A1 observe() -> ok [T 18.79 P 0.41 B 14.75]
t=12323 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.79 P 0.40 B 14.75]
t=12324 A1 observe() -> ok [T 18.79 P 0.40 B 14.75]
t=12324 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.39 B 14.75]
t=12325 A1 observe() -> ok [T 18.78 P 0.39 B 14.75]
t=12325 A0 observe() -> ok [T 18.78 P 0.39 B 14.75]
t=12325 A1 observe() -> ok [T 18.78 P 0.39 B 14.75]
t=12325 A0 observe() -> ok [T 18.78 P 0.39 B 14.75]
t=12325 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.39 B 14.74]
t=12326 A1 observe() -> ok [T 18.78 P 0.39 B 14.74]
t=12326 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.38 B 14.74]
t=12327 A1 observe() -> ok [T 18.78 P 0.38 B 14.74]
t=12327 A1 wait_for(max_ticks=100) -> finished [T 18.57 P 0.00 B 14.65]
t=12317-12381 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12317 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.81 P 0.45 B 14.76]
t=12318 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.81 P 0.44 B 14.76]
t=12319 A0 move_to(target_zone=0) -> pending [T 18.80 P 0.43 B 14.75]
t=12320 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.80 P 0.43 B 14.75]
t=12321 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.79 P 0.42 B 14.75]
t=12322 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.79 P 0.41 B 14.75]
t=12323 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.79 P 0.40 B 14.75]
t=12324 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.39 B 14.75]
t=12325 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.39 B 14.74]
t=12326 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.78 P 0.38 B 14.74]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=77 observe=99 wait_for=46 advance_ticks=10 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:39 A1:38
t=3600-7200 dispatch=80 observe=108 wait_for=42 advance_ticks=16 get_rules=0 no_tool=1 fail=3 | dispatch balance A0:36 A1:41
t=7200-10800 dispatch=71 observe=119 wait_for=43 advance_ticks=16 get_rules=0 no_tool=3 fail=0 | dispatch balance A0:36 A1:35
t=10800-14400 dispatch=40 observe=71 wait_for=23 advance_ticks=7 get_rules=0 no_tool=7 fail=1 | dispatch balance A0:24 A1:15
t=771 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
