## H. HEADER
t=0-13508 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s5_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=5
t=0-13508 outcome=loss survival=13508/18000 realized_gap=47.50 cv=1.28 turns: decision=990 dispatch=281 dispatch_all=281 observe=464 clock=241 get_rules=0 no_tool=15 fail=13
t=0-13508 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=14.940 censored=None infra_excluded=False
t=0-13508 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-13508 digest_version=1.1 est_tokens=13243 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1793 10% T=18.3/100 P=19.7/100 B=18.9/100 I=100.0
t=3494 20% T=19.9/100 P=18.1/100 B=20.0/100 I=100.0
t=5355 30% T=19.9/100 P=15.2/100 B=18.8/100 I=100.0
t=7066 40% T=20.5/100 P=10.5/100 B=17.8/100 I=100.0
t=8866 50% T=20.8/100 P=8.1/100 B=16.7/100 I=100.0
t=10693 60% T=19.9/100 P=8.5/100 B=15.6/100 I=100.0
t=12577 70% T=17.8/100 P=1.0/100 B=14.3/100 I=68.2
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=6825 power first < 10% of max (9.43/100)
t=1 biofilter first < 25% of max (20.00/100)
t=12266-12576 power OFFLINE 310t | at onset: 
t=12743-13094 power OFFLINE 351t | at onset: 
t=13285-13508 power OFFLINE until death/horizon | at onset: 
t=12266 integrity first < 100 (99.10)
t=13508 integrity floor 0.00
t=13508 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-372 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=373-805 A0.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.6->21.6] | idle 193t in 1 spans | turns: 5 dispatch, 6 observe, 8 clock, 0 fail
t=806-1236 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.1->21.1] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=1237-1824 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->21.2] | idle 269t in 1 spans (long: t=1523-1792) | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=1825-2254 A0.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.0->19.0] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=2255-2683 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.6->18.5] | idle 189t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=2684-3053 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.6] | idle 160t in 1 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=3054-3481 A0.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.2->18.2] | idle 189t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=3482-3850 A0.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=3851-4224 A0.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=4225-4654 A0.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.8->17.8] | idle 190t in 1 spans | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=4655-5084 A0.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.4->17.4] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=5085-5454 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.5] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=5455-6043 A0.C14 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.3->22.3] | idle 269t in 1 spans (long: t=5741-6010) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=6044-6427 A0.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->22.9] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=6428-6858 A0.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.2->12.2] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=6859-7288 A0.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.7->11.7] | idle 190t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=7289-7718 A0.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.3->11.3] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=7719-8148 A0.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.9->10.9] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 5 clock, 0 fail
t=8149-8736 A0.C20 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->21.2] | idle 269t in 1 spans (long: t=8435-8704) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=8737-9324 A0.C21 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->22.0] | idle 269t in 1 spans (long: t=9023-9292) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=9325-9753 A0.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.0->7.0] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=9754-10210 A0.C23 Z0>Z3>Z3 ?t | RETARGET t=9971>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.4->6.4] | idle 190t in 1 spans | turns: 6 dispatch, 5 observe, 14 clock, 13 fail
t=10211-10640 A0.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.9->5.9] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=10641-11227 A0.C25 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 269t in 1 spans (long: t=10926-11195) | turns: 5 dispatch, 12 observe, 7 clock, 0 fail
t=11228-11598 A0.C26 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->21.5] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=11599-12186 A0.C27 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.0->15.0] | idle 269t in 1 spans (long: t=11885-12154) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=12187-12864 A0.C28 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.8->19.8] | idle 328t in 2 spans (long: t=12474-12743) | turns: 5 dispatch, 13 observe, 5 clock, 0 fail
t=12865-13508 A0.C29 Z0>Z1>Z2 ?t | RETARGET t=12866>Z2 | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | idle 376t in 2 spans (long: t=13150-13419) | turns: 5 dispatch, 30 observe, 5 clock, 0 fail
t=0-13508 A0 SUMMARY cycles=29 slots/trip={1: 29} lane_mix={'thermal': 13, 'power': 14, 'biofilter': 2} mean_cycle=465t idle=6099t (45.2% of survival; threshold 25t of loop 500t) turns={'observe': 235, 'move_to': 60, 'wait_for': 89, 'gather': 33, 'process': 29, 'deposit': 28, 'advance_ticks': 54}
t=3-672 A1.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.8->20.8] | idle 336t in 2 spans (long: t=372-640) | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=673-1299 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.1->20.1] | idle 309t in 2 spans (long: t=999-1267) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=1300-1745 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.1->20.0] | idle 189t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=1746-2382 A1.C4 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 19.2->22.2] deposit x1 biofilter [B 17.9->19.9] | idle 269t in 1 spans (long: t=2049-2318) | turns: 8 dispatch, 14 observe, 4 clock, 0 fail
t=2383-2906 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.8->19.8] | idle 263t in 2 spans | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=2907-3493 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.0->20.0] | idle 268t in 1 spans (long: t=3193-3461) | turns: 5 dispatch, 11 observe, 5 clock, 0 fail
t=3494-3969 A1.C7 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x2 | deposit x2 power [P 14.5->20.3] | idle 189t in 1 spans | turns: 8 dispatch, 6 observe, 6 clock, 0 fail
t=3970-4557 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.9->22.9] | idle 269t in 1 spans (long: t=4256-4525) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=4558-5164 A1.C9 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.1->19.1] | idle 269t in 1 spans (long: t=4863-5132) | turns: 5 dispatch, 14 observe, 2 clock, 0 fail
t=5165-5647 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.9->15.8] | idle 244t in 2 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=5648-6265 A1.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.9->13.9] | idle 363t in 2 spans | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=6266-6859 A1.C12 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.2->18.2] | idle 274t in 1 spans (long: t=6552-6826) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=6860-7243 A1.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.8->21.8] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=7244-7829 A1.C14 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.5->18.5] | idle 268t in 1 spans (long: t=7529-7797) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=7830-8199 A1.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->20.3] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=8200-8658 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.8->9.8] | idle 217t in 2 spans | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=8659-9087 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.4->9.3] | idle 189t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=9088-9674 A1.C18 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.7->23.7] | idle 269t in 1 spans (long: t=9373-9642) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=9675-10261 A1.C19 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.3->16.3] | idle 269t in 1 spans (long: t=9960-10229) | turns: 5 dispatch, 23 observe, 2 clock, 0 fail
t=10262-10692 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.5->8.5] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=10693-11142 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.9->6.9] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=11143-11629 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.0->4.0] | idle 247t in 2 spans | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=11630-12059 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.6->1.6] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=12060-12576 A1.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->1.0] | idle 247t in 2 spans | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=12577-13094 A1.C25 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->1.0] | idle 249t in 2 spans | turns: 5 dispatch, 7 observe, 7 clock, 0 fail
t=13095-13508 A1.C26 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 189t in 1 spans | turns: 4 dispatch, 12 observe, 4 clock, 0 fail
t=0-13508 A1 SUMMARY cycles=26 slots/trip={1: 24, 2: 2} lane_mix={'biofilter': 7, 'thermal': 6, 'power': 14, '?': 1} mean_cycle=518t idle=6276t (46.5% of survival; threshold 25t of loop 500t) turns={'observe': 229, 'move_to': 52, 'gather': 28, 'advance_ticks': 34, 'process': 28, 'wait_for': 64, 'deposit': 27}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 269/285 dispatch turns (basis action already ended: 171; arrival bets while basis showed en route: 98; failed among stale: 3; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=178 E.5 conversation_reset (not tied to a compaction row)
t=179 E.6 conversation_reset (not tied to a compaction row)
t=340 E.7 conversation_reset (not tied to a compaction row)
t=341 E.8 conversation_reset (not tied to a compaction row)
t=371 E.9 conversation_reset (not tied to a compaction row)
t=372 E.10 conversation_reset (not tied to a compaction row)
t=373 E.11 conversation_reset (not tied to a compaction row)
t=553 E.12 conversation_reset (not tied to a compaction row)
t=563 E.13 conversation_reset (not tied to a compaction row)
t=564 E.14 conversation_reset (not tied to a compaction row)
t=578 E.15 conversation_reset (not tied to a compaction row)
t=579 E.16 conversation_reset (not tied to a compaction row)
t=580 E.17 conversation_reset (not tied to a compaction row)
t=638 E.18 conversation_reset (not tied to a compaction row)
t=639 E.19 conversation_reset (not tied to a compaction row)
t=640 E.20 conversation_reset (not tied to a compaction row)
t=641 E.21 conversation_reset (not tied to a compaction row)
t=671 E.22 conversation_reset (not tied to a compaction row)
t=672 E.23 conversation_reset (not tied to a compaction row)
t=673 E.24 conversation_reset (not tied to a compaction row)
t=763 E.25 conversation_reset (not tied to a compaction row)
t=774 E.26 conversation_reset (not tied to a compaction row)
t=804 E.27 conversation_reset (not tied to a compaction row)
t=805 E.28 conversation_reset (not tied to a compaction row)
t=806 E.29 conversation_reset (not tied to a compaction row)
t=936 E.30 conversation_reset (not tied to a compaction row)
t=941 E.31 conversation_reset (not tied to a compaction row)
t=997 E.32 conversation_reset (not tied to a compaction row)
t=998 E.33 conversation_reset (not tied to a compaction row)
t=999 E.34 conversation_reset (not tied to a compaction row)
t=1013 E.35 conversation_reset (not tied to a compaction row)
t=1014 E.36 conversation_reset (not tied to a compaction row)
t=1204 E.37 conversation_reset (not tied to a compaction row)
t=1205 E.38 conversation_reset (not tied to a compaction row)
t=1235 E.39 conversation_reset (not tied to a compaction row)
t=1236 E.40 conversation_reset (not tied to a compaction row)
t=1237 E.41 conversation_reset (not tied to a compaction row)
t=1267 E.42 conversation_reset (not tied to a compaction row)
t=1298 E.43 conversation_reset (not tied to a compaction row)
t=1299 E.44 conversation_reset (not tied to a compaction row)
t=1300 E.45 conversation_reset (not tied to a compaction row)
t=1300 E.46 A-1 advance_ticks() -> invalid_json valid=false
t=1300 E.47 conversation_reset (not tied to a compaction row)
t=1506 E.48 conversation_reset (not tied to a compaction row)
t=1507 E.49 conversation_reset (not tied to a compaction row)
t=1508 E.50 conversation_reset (not tied to a compaction row)
t=1522 E.51 conversation_reset (not tied to a compaction row)
t=1523 E.52 conversation_reset (not tied to a compaction row)
t=1524 E.53 conversation_reset (not tied to a compaction row)
t=1709 E.54 conversation_reset (not tied to a compaction row)
t=1713 E.55 conversation_reset (not tied to a compaction row)
t=1714 E.56 conversation_reset (not tied to a compaction row)
t=1744 E.57 conversation_reset (not tied to a compaction row)
t=1745 E.58 conversation_reset (not tied to a compaction row)
t=1746 E.59 conversation_reset (not tied to a compaction row)
t=1792 E.60 conversation_reset (not tied to a compaction row)
t=1793 E.61 conversation_reset (not tied to a compaction row)
t=1823 E.62 conversation_reset (not tied to a compaction row)
t=1824 E.63 conversation_reset (not tied to a compaction row)
t=1825 E.64 conversation_reset (not tied to a compaction row)
t=2005 E.65 conversation_reset (not tied to a compaction row)
t=2015 E.66 conversation_reset (not tied to a compaction row)
t=2016 E.67 conversation_reset (not tied to a compaction row)
t=2017 E.68 conversation_reset (not tied to a compaction row)
t=2031 E.69 conversation_reset (not tied to a compaction row)
t=2032 E.70 conversation_reset (not tied to a compaction row)
t=2033 E.71 conversation_reset (not tied to a compaction row)
t=2048 E.72 conversation_reset (not tied to a compaction row)
t=2049 E.73 conversation_reset (not tied to a compaction row)
t=2049 E.74 no_tool_call x1 (model replied without a tool call; first step 143)
t=2049 E.75 conversation_reset (not tied to a compaction row)
t=2049 E.76 conversation_reset (not tied to a compaction row)
t=2222 E.77 conversation_reset (not tied to a compaction row)
t=2223 E.78 conversation_reset (not tied to a compaction row)
t=2253 E.79 conversation_reset (not tied to a compaction row)
t=2254 E.80 conversation_reset (not tied to a compaction row)
t=2255 E.81 conversation_reset (not tied to a compaction row)
t=2318 E.82 conversation_reset (not tied to a compaction row)
t=2319 E.83 conversation_reset (not tied to a compaction row)
t=2349 E.84 conversation_reset (not tied to a compaction row)
t=2351 E.85 conversation_reset (not tied to a compaction row)
t=2381 E.86 conversation_reset (not tied to a compaction row)
t=2382 E.87 conversation_reset (not tied to a compaction row)
t=2383 E.88 conversation_reset (not tied to a compaction row)
t=2445 E.89 conversation_reset (not tied to a compaction row)
t=2446 E.90 conversation_reset (not tied to a compaction row)
t=2462 E.91 conversation_reset (not tied to a compaction row)
t=2462 E.92 no_tool_call x1 (model replied without a tool call; first step 177)
t=2462 E.93 conversation_reset (not tied to a compaction row)
t=2462 E.94 conversation_reset (not tied to a compaction row)
t=2647 E.95 conversation_reset (not tied to a compaction row)
t=2648 E.96 conversation_reset (not tied to a compaction row)
t=2651 E.97 conversation_reset (not tied to a compaction row)
t=2652 E.98 conversation_reset (not tied to a compaction row)
t=2682 E.99 conversation_reset (not tied to a compaction row)
t=2684 E.100 conversation_reset (not tied to a compaction row)
t=2685 E.101 conversation_reset (not tied to a compaction row)
t=2844 E.102 conversation_reset (not tied to a compaction row)
t=2845 E.103 conversation_reset (not tied to a compaction row)
t=2861 E.104 conversation_reset (not tied to a compaction row)
t=2874 E.105 conversation_reset (not tied to a compaction row)
t=2875 E.106 conversation_reset (not tied to a compaction row)
t=2905 E.107 conversation_reset (not tied to a compaction row)
t=2906 E.108 conversation_reset (not tied to a compaction row)
t=2907 E.109 conversation_reset (not tied to a compaction row)
t=3007 E.110 conversation_reset (not tied to a compaction row)
t=3021 E.111 conversation_reset (not tied to a compaction row)
t=3022 E.112 conversation_reset (not tied to a compaction row)
t=3022 E.113 A-1 wait_for() -> invalid_json valid=false
t=3022 E.114 conversation_reset (not tied to a compaction row)
t=3022 E.115 conversation_reset (not tied to a compaction row)
t=3052 E.116 conversation_reset (not tied to a compaction row)
t=3053 E.117 conversation_reset (not tied to a compaction row)
t=3054 E.118 conversation_reset (not tied to a compaction row)
t=3176 E.119 conversation_reset (not tied to a compaction row)
t=3177 E.120 conversation_reset (not tied to a compaction row)
t=3193 E.121 conversation_reset (not tied to a compaction row)
t=3243 E.122 conversation_reset (not tied to a compaction row)
t=3244 E.123 conversation_reset (not tied to a compaction row)
t=3259 E.124 conversation_reset (not tied to a compaction row)
t=3260 E.125 conversation_reset (not tied to a compaction row)
t=3449 E.126 conversation_reset (not tied to a compaction row)
t=3450 E.127 conversation_reset (not tied to a compaction row)
t=3451 E.128 conversation_reset (not tied to a compaction row)
t=3461 E.129 conversation_reset (not tied to a compaction row)
t=3462 E.130 conversation_reset (not tied to a compaction row)
t=3480 E.131 conversation_reset (not tied to a compaction row)
t=3481 E.132 conversation_reset (not tied to a compaction row)
t=3482 E.133 conversation_reset (not tied to a compaction row)
t=3492 E.134 conversation_reset (not tied to a compaction row)
t=3494 E.135 conversation_reset (not tied to a compaction row)
t=3639 E.136 conversation_reset (not tied to a compaction row)
t=3642 E.137 conversation_reset (not tied to a compaction row)
t=3658 E.138 conversation_reset (not tied to a compaction row)
t=3683 E.139 conversation_reset (not tied to a compaction row)
t=3684 E.140 conversation_reset (not tied to a compaction row)
t=3700 E.141 conversation_reset (not tied to a compaction row)
t=3715 E.142 conversation_reset (not tied to a compaction row)
t=3716 E.143 conversation_reset (not tied to a compaction row)
t=3818 E.144 conversation_reset (not tied to a compaction row)
t=3819 E.145 conversation_reset (not tied to a compaction row)
t=3849 E.146 conversation_reset (not tied to a compaction row)
t=3850 E.147 conversation_reset (not tied to a compaction row)
t=3851 E.148 conversation_reset (not tied to a compaction row)
t=3905 E.149 conversation_reset (not tied to a compaction row)
t=3906 E.150 conversation_reset (not tied to a compaction row)
t=3936 E.151 conversation_reset (not tied to a compaction row)
t=3938 E.152 conversation_reset (not tied to a compaction row)
t=3968 E.153 conversation_reset (not tied to a compaction row)
t=3969 E.154 conversation_reset (not tied to a compaction row)
t=3970 E.155 conversation_reset (not tied to a compaction row)
t=3970 E.156 no_tool_call x1 (model replied without a tool call; first step 301)
t=3970 E.157 conversation_reset (not tied to a compaction row)
t=3970 E.158 conversation_reset (not tied to a compaction row)
t=4015 E.159 conversation_reset (not tied to a compaction row)
t=4030 E.160 conversation_reset (not tied to a compaction row)
t=4032 E.161 conversation_reset (not tied to a compaction row)
t=4192 E.162 conversation_reset (not tied to a compaction row)
t=4193 E.163 conversation_reset (not tied to a compaction row)
t=4224 E.164 conversation_reset (not tied to a compaction row)
t=4225 E.165 conversation_reset (not tied to a compaction row)
t=4239 E.166 conversation_reset (not tied to a compaction row)
t=4255 E.167 conversation_reset (not tied to a compaction row)
t=4256 E.168 conversation_reset (not tied to a compaction row)
t=4415 E.169 conversation_reset (not tied to a compaction row)
t=4416 E.170 conversation_reset (not tied to a compaction row)
t=4431 E.171 conversation_reset (not tied to a compaction row)
t=4432 E.172 conversation_reset (not tied to a compaction row)
t=4525 E.173 conversation_reset (not tied to a compaction row)
t=4526 E.174 conversation_reset (not tied to a compaction row)
t=4556 E.175 conversation_reset (not tied to a compaction row)
t=4557 E.176 conversation_reset (not tied to a compaction row)
t=4558 E.177 conversation_reset (not tied to a compaction row)
t=4558 E.178 A-1 wait_for() -> tool_error valid=false
t=4558 E.179 conversation_reset (not tied to a compaction row)
t=4558 E.180 conversation_reset (not tied to a compaction row)
t=4622 E.181 conversation_reset (not tied to a compaction row)
t=4623 E.182 conversation_reset (not tied to a compaction row)
t=4653 E.183 conversation_reset (not tied to a compaction row)
t=4654 E.184 conversation_reset (not tied to a compaction row)
t=4655 E.185 conversation_reset (not tied to a compaction row)
t=4655 E.186 no_tool_call x1 (model replied without a tool call; first step 357)
t=4655 E.187 conversation_reset (not tied to a compaction row)
t=4655 E.188 conversation_reset (not tied to a compaction row)
t=4845 E.189 conversation_reset (not tied to a compaction row)
t=4846 E.190 conversation_reset (not tied to a compaction row)
t=4861 E.191 conversation_reset (not tied to a compaction row)
t=4862 E.192 conversation_reset (not tied to a compaction row)
t=4863 E.193 conversation_reset (not tied to a compaction row)
t=5043 E.194 conversation_reset (not tied to a compaction row)
t=5052 E.195 conversation_reset (not tied to a compaction row)
t=5053 E.196 conversation_reset (not tied to a compaction row)
t=5083 E.197 conversation_reset (not tied to a compaction row)
t=5084 E.198 conversation_reset (not tied to a compaction row)
t=5085 E.199 conversation_reset (not tied to a compaction row)
t=5132 E.200 conversation_reset (not tied to a compaction row)
t=5133 E.201 conversation_reset (not tied to a compaction row)
t=5163 E.202 conversation_reset (not tied to a compaction row)
t=5164 E.203 conversation_reset (not tied to a compaction row)
t=5165 E.204 conversation_reset (not tied to a compaction row)
t=5245 E.205 conversation_reset (not tied to a compaction row)
t=5246 E.206 conversation_reset (not tied to a compaction row)
t=5261 E.207 conversation_reset (not tied to a compaction row)
t=5354 E.208 conversation_reset (not tied to a compaction row)
t=5422 E.209 conversation_reset (not tied to a compaction row)
t=5423 E.210 conversation_reset (not tied to a compaction row)
t=5424 E.211 conversation_reset (not tied to a compaction row)
t=5453 E.212 conversation_reset (not tied to a compaction row)
t=5454 E.213 conversation_reset (not tied to a compaction row)
t=5455 E.214 conversation_reset (not tied to a compaction row)
t=5615 E.215 conversation_reset (not tied to a compaction row)
t=5616 E.216 conversation_reset (not tied to a compaction row)
t=5646 E.217 conversation_reset (not tied to a compaction row)
t=5647 E.218 conversation_reset (not tied to a compaction row)
t=5648 E.219 conversation_reset (not tied to a compaction row)
t=5724 E.220 conversation_reset (not tied to a compaction row)
t=5725 E.221 conversation_reset (not tied to a compaction row)
t=5740 E.222 conversation_reset (not tied to a compaction row)
t=6010 E.223 conversation_reset (not tied to a compaction row)
t=6011 E.224 conversation_reset (not tied to a compaction row)
t=6012 E.225 conversation_reset (not tied to a compaction row)
t=6041 E.226 conversation_reset (not tied to a compaction row)
t=6042 E.227 conversation_reset (not tied to a compaction row)
t=6043 E.228 conversation_reset (not tied to a compaction row)
t=6044 E.229 conversation_reset (not tied to a compaction row)
t=6204 E.230 conversation_reset (not tied to a compaction row)
t=6205 E.231 conversation_reset (not tied to a compaction row)
t=6233 E.232 conversation_reset (not tied to a compaction row)
t=6234 E.233 conversation_reset (not tied to a compaction row)
t=6235 E.234 conversation_reset (not tied to a compaction row)
t=6264 E.235 conversation_reset (not tied to a compaction row)
t=6265 E.236 conversation_reset (not tied to a compaction row)
t=6266 E.237 conversation_reset (not tied to a compaction row)
t=6395 E.238 conversation_reset (not tied to a compaction row)
t=6396 E.239 conversation_reset (not tied to a compaction row)
t=6426 E.240 conversation_reset (not tied to a compaction row)
t=6428 E.241 conversation_reset (not tied to a compaction row)
t=6535 E.242 conversation_reset (not tied to a compaction row)
t=6536 E.243 conversation_reset (not tied to a compaction row)
t=6550 E.244 conversation_reset (not tied to a compaction row)
t=6552 E.245 conversation_reset (not tied to a compaction row)
t=6618 E.246 conversation_reset (not tied to a compaction row)
t=6633 E.247 conversation_reset (not tied to a compaction row)
t=6635 E.248 conversation_reset (not tied to a compaction row)
t=6825 E.249 conversation_reset (not tied to a compaction row)
t=6826 E.250 conversation_reset (not tied to a compaction row)
t=6827 E.251 conversation_reset (not tied to a compaction row)
t=6856 E.252 conversation_reset (not tied to a compaction row)
t=6857 E.253 conversation_reset (not tied to a compaction row)
t=6858 E.254 conversation_reset (not tied to a compaction row)
t=6859 E.255 conversation_reset (not tied to a compaction row)
t=6860 E.256 conversation_reset (not tied to a compaction row)
t=7020 E.257 conversation_reset (not tied to a compaction row)
t=7021 E.258 conversation_reset (not tied to a compaction row)
t=7050 E.259 conversation_reset (not tied to a compaction row)
t=7051 E.260 conversation_reset (not tied to a compaction row)
t=7065 E.261 conversation_reset (not tied to a compaction row)
t=7066 E.262 conversation_reset (not tied to a compaction row)
t=7211 E.263 conversation_reset (not tied to a compaction row)
t=7212 E.264 conversation_reset (not tied to a compaction row)
t=7242 E.265 conversation_reset (not tied to a compaction row)
t=7243 E.266 conversation_reset (not tied to a compaction row)
t=7244 E.267 conversation_reset (not tied to a compaction row)
t=7256 E.268 conversation_reset (not tied to a compaction row)
t=7257 E.269 conversation_reset (not tied to a compaction row)
t=7287 E.270 conversation_reset (not tied to a compaction row)
t=7288 E.271 conversation_reset (not tied to a compaction row)
t=7289 E.272 conversation_reset (not tied to a compaction row)
t=7479 E.273 conversation_reset (not tied to a compaction row)
t=7480 E.274 conversation_reset (not tied to a compaction row)
t=7496 E.275 conversation_reset (not tied to a compaction row)
t=7512 E.276 conversation_reset (not tied to a compaction row)
t=7513 E.277 conversation_reset (not tied to a compaction row)
t=7528 E.278 conversation_reset (not tied to a compaction row)
t=7529 E.279 conversation_reset (not tied to a compaction row)
t=7686 E.280 conversation_reset (not tied to a compaction row)
t=7687 E.281 conversation_reset (not tied to a compaction row)
t=7717 E.282 conversation_reset (not tied to a compaction row)
t=7718 E.283 conversation_reset (not tied to a compaction row)
t=7719 E.284 conversation_reset (not tied to a compaction row)
t=7794 E.285 conversation_reset (not tied to a compaction row)
t=7797 E.286 conversation_reset (not tied to a compaction row)
t=7798 E.287 conversation_reset (not tied to a compaction row)
t=7828 E.288 conversation_reset (not tied to a compaction row)
t=7829 E.289 conversation_reset (not tied to a compaction row)
t=7830 E.290 conversation_reset (not tied to a compaction row)
t=7909 E.291 conversation_reset (not tied to a compaction row)
t=7910 E.292 conversation_reset (not tied to a compaction row)
t=7926 E.293 conversation_reset (not tied to a compaction row)
t=7990 E.294 conversation_reset (not tied to a compaction row)
t=7991 E.295 conversation_reset (not tied to a compaction row)
t=8006 E.296 conversation_reset (not tied to a compaction row)
t=8007 E.297 conversation_reset (not tied to a compaction row)
t=8116 E.298 conversation_reset (not tied to a compaction row)
t=8117 E.299 conversation_reset (not tied to a compaction row)
t=8147 E.300 conversation_reset (not tied to a compaction row)
t=8148 E.301 conversation_reset (not tied to a compaction row)
t=8149 E.302 conversation_reset (not tied to a compaction row)
t=8167 E.303 conversation_reset (not tied to a compaction row)
t=8198 E.304 conversation_reset (not tied to a compaction row)
t=8200 E.305 conversation_reset (not tied to a compaction row)
t=8350 E.306 conversation_reset (not tied to a compaction row)
t=8417 E.307 conversation_reset (not tied to a compaction row)
t=8418 E.308 conversation_reset (not tied to a compaction row)
t=8419 E.309 conversation_reset (not tied to a compaction row)
t=8433 E.310 conversation_reset (not tied to a compaction row)
t=8435 E.311 conversation_reset (not tied to a compaction row)
t=8436 E.312 conversation_reset (not tied to a compaction row)
t=8627 E.313 conversation_reset (not tied to a compaction row)
t=8657 E.314 conversation_reset (not tied to a compaction row)
t=8658 E.315 conversation_reset (not tied to a compaction row)
t=8659 E.316 conversation_reset (not tied to a compaction row)
t=8704 E.317 conversation_reset (not tied to a compaction row)
t=8705 E.318 conversation_reset (not tied to a compaction row)
t=8735 E.319 conversation_reset (not tied to a compaction row)
t=8737 E.320 conversation_reset (not tied to a compaction row)
t=8849 E.321 conversation_reset (not tied to a compaction row)
t=8850 E.322 conversation_reset (not tied to a compaction row)
t=8866 E.323 conversation_reset (not tied to a compaction row)
t=9006 E.324 conversation_reset (not tied to a compaction row)
t=9007 E.325 conversation_reset (not tied to a compaction row)
t=9023 E.326 conversation_reset (not tied to a compaction row)
t=9055 E.327 conversation_reset (not tied to a compaction row)
t=9056 E.328 conversation_reset (not tied to a compaction row)
t=9086 E.329 conversation_reset (not tied to a compaction row)
t=9087 E.330 conversation_reset (not tied to a compaction row)
t=9088 E.331 conversation_reset (not tied to a compaction row)
t=9292 E.332 conversation_reset (not tied to a compaction row)
t=9293 E.333 conversation_reset (not tied to a compaction row)
t=9323 E.334 conversation_reset (not tied to a compaction row)
t=9324 E.335 conversation_reset (not tied to a compaction row)
t=9325 E.336 conversation_reset (not tied to a compaction row)
t=9356 E.337 conversation_reset (not tied to a compaction row)
t=9357 E.338 conversation_reset (not tied to a compaction row)
t=9372 E.339 conversation_reset (not tied to a compaction row)
t=9514 E.340 conversation_reset (not tied to a compaction row)
t=9515 E.341 conversation_reset (not tied to a compaction row)
t=9531 E.342 conversation_reset (not tied to a compaction row)
t=9642 E.343 conversation_reset (not tied to a compaction row)
t=9643 E.344 conversation_reset (not tied to a compaction row)
t=9673 E.345 conversation_reset (not tied to a compaction row)
t=9674 E.346 conversation_reset (not tied to a compaction row)
t=9675 E.347 conversation_reset (not tied to a compaction row)
t=9721 E.348 conversation_reset (not tied to a compaction row)
t=9722 E.349 conversation_reset (not tied to a compaction row)
t=9752 E.350 conversation_reset (not tied to a compaction row)
t=9753 E.351 conversation_reset (not tied to a compaction row)
t=9754 E.352 conversation_reset (not tied to a compaction row)
t=9939 E.353 conversation_reset (not tied to a compaction row)
t=9942 E.354 conversation_reset (not tied to a compaction row)
t=9942 E.355 A0 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9943 E.356 conversation_reset (not tied to a compaction row)
t=9944 E.357 A0 advance_ticks(ticks=14) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9944 E.358 conversation_reset (not tied to a compaction row)
t=9958 E.359 conversation_reset (not tied to a compaction row)
t=9958 E.360 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9959 E.361 conversation_reset (not tied to a compaction row)
t=9960 E.362 conversation_reset (not tied to a compaction row)
t=9960 E.363 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9961 E.364 conversation_reset (not tied to a compaction row)
t=9961 E.365 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9962 E.366 conversation_reset (not tied to a compaction row)
t=9962 E.367 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9963 E.368 conversation_reset (not tied to a compaction row)
t=9963 E.369 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9964 E.370 conversation_reset (not tied to a compaction row)
t=9964 E.371 A0 gather(resource_node=10) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=9943
t=9965 E.372 conversation_reset (not tied to a compaction row)
t=9965 E.373 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9966 E.374 conversation_reset (not tied to a compaction row)
t=9966 E.375 A0 gather(resource_node=10) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=9965
t=9967 E.376 conversation_reset (not tied to a compaction row)
t=9967 E.377 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9968 E.378 conversation_reset (not tied to a compaction row)
t=9968 E.379 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=9969 E.380 A0 gather(resource_type=CryoCrystal) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=9967
t=9969 E.381 conversation_reset (not tied to a compaction row)
t=9971 E.382 conversation_reset (not tied to a compaction row)
t=9972 E.383 conversation_reset (not tied to a compaction row)
t=9987 E.384 conversation_reset (not tied to a compaction row)
t=9988 E.385 conversation_reset (not tied to a compaction row)
t=10178 E.386 conversation_reset (not tied to a compaction row)
t=10179 E.387 conversation_reset (not tied to a compaction row)
t=10209 E.388 conversation_reset (not tied to a compaction row)
t=10210 E.389 conversation_reset (not tied to a compaction row)
t=10211 E.390 conversation_reset (not tied to a compaction row)
t=10229 E.391 conversation_reset (not tied to a compaction row)
t=10230 E.392 conversation_reset (not tied to a compaction row)
t=10261 E.393 conversation_reset (not tied to a compaction row)
t=10401 E.394 conversation_reset (not tied to a compaction row)
t=10402 E.395 conversation_reset (not tied to a compaction row)
t=10417 E.396 conversation_reset (not tied to a compaction row)
t=10418 E.397 conversation_reset (not tied to a compaction row)
t=10453 E.398 conversation_reset (not tied to a compaction row)
t=10454 E.399 conversation_reset (not tied to a compaction row)
t=10469 E.400 conversation_reset (not tied to a compaction row)
t=10470 E.401 conversation_reset (not tied to a compaction row)
t=10608 E.402 conversation_reset (not tied to a compaction row)
t=10609 E.403 conversation_reset (not tied to a compaction row)
t=10639 E.404 conversation_reset (not tied to a compaction row)
t=10640 E.405 conversation_reset (not tied to a compaction row)
t=10641 E.406 conversation_reset (not tied to a compaction row)
t=10660 E.407 conversation_reset (not tied to a compaction row)
t=10661 E.408 conversation_reset (not tied to a compaction row)
t=10691 E.409 conversation_reset (not tied to a compaction row)
t=10692 E.410 conversation_reset (not tied to a compaction row)
t=10693 E.411 conversation_reset (not tied to a compaction row)
t=10873 E.412 conversation_reset (not tied to a compaction row)
t=10903 E.413 conversation_reset (not tied to a compaction row)
t=10904 E.414 conversation_reset (not tied to a compaction row)
t=10905 E.415 conversation_reset (not tied to a compaction row)
t=10908 E.416 conversation_reset (not tied to a compaction row)
t=10909 E.417 conversation_reset (not tied to a compaction row)
t=10910 E.418 conversation_reset (not tied to a compaction row)
t=10919 E.419 conversation_reset (not tied to a compaction row)
t=10920 E.420 conversation_reset (not tied to a compaction row)
t=10926 E.421 conversation_reset (not tied to a compaction row)
t=11106 E.422 conversation_reset (not tied to a compaction row)
t=11110 E.423 conversation_reset (not tied to a compaction row)
t=11111 E.424 conversation_reset (not tied to a compaction row)
t=11141 E.425 conversation_reset (not tied to a compaction row)
t=11142 E.426 conversation_reset (not tied to a compaction row)
t=11143 E.427 conversation_reset (not tied to a compaction row)
t=11195 E.428 conversation_reset (not tied to a compaction row)
t=11196 E.429 conversation_reset (not tied to a compaction row)
t=11226 E.430 conversation_reset (not tied to a compaction row)
t=11228 E.431 conversation_reset (not tied to a compaction row)
t=11333 E.432 conversation_reset (not tied to a compaction row)
t=11334 E.433 conversation_reset (not tied to a compaction row)
t=11388 E.434 conversation_reset (not tied to a compaction row)
t=11389 E.435 conversation_reset (not tied to a compaction row)
t=11404 E.436 conversation_reset (not tied to a compaction row)
t=11405 E.437 conversation_reset (not tied to a compaction row)
t=11565 E.438 conversation_reset (not tied to a compaction row)
t=11566 E.439 conversation_reset (not tied to a compaction row)
t=11596 E.440 conversation_reset (not tied to a compaction row)
t=11597 E.441 conversation_reset (not tied to a compaction row)
t=11598 E.442 conversation_reset (not tied to a compaction row)
t=11599 E.443 conversation_reset (not tied to a compaction row)
t=11628 E.444 conversation_reset (not tied to a compaction row)
t=11630 E.445 conversation_reset (not tied to a compaction row)
t=11820 E.446 conversation_reset (not tied to a compaction row)
t=11821 E.447 conversation_reset (not tied to a compaction row)
t=11837 E.448 conversation_reset (not tied to a compaction row)
t=11868 E.449 conversation_reset (not tied to a compaction row)
t=11869 E.450 conversation_reset (not tied to a compaction row)
t=11884 E.451 conversation_reset (not tied to a compaction row)
t=11885 E.452 conversation_reset (not tied to a compaction row)
t=12027 E.453 conversation_reset (not tied to a compaction row)
t=12028 E.454 conversation_reset (not tied to a compaction row)
t=12058 E.455 conversation_reset (not tied to a compaction row)
t=12059 E.456 conversation_reset (not tied to a compaction row)
t=12060 E.457 conversation_reset (not tied to a compaction row)
t=12154 E.458 conversation_reset (not tied to a compaction row)
t=12155 E.459 conversation_reset (not tied to a compaction row)
t=12155 E.460 no_tool_call x1 (model replied without a tool call; first step 876)
t=12185 E.461 conversation_reset (not tied to a compaction row)
t=12186 E.462 conversation_reset (not tied to a compaction row)
t=12187 E.463 conversation_reset (not tied to a compaction row)
t=12250 E.464 conversation_reset (not tied to a compaction row)
t=12251 E.465 conversation_reset (not tied to a compaction row)
t=12266-12267 E.466 integrity 100.0->99.0 over 2 steps (declining)
t=12266 E.467 power OFFLINE (buffer 0.00) | agents: 
t=12267 E.468 conversation_reset (not tied to a compaction row)
t=12456 E.469 integrity 99.0->80.1 over 1 steps (declining)
t=12456 E.470 conversation_reset (not tied to a compaction row)
t=12457 E.471 integrity 80.1->80.0 over 1 steps (declining)
t=12457 E.472 conversation_reset (not tied to a compaction row)
t=12458 E.473 integrity 80.0->79.9 over 1 steps (declining)
t=12458 E.474 conversation_reset (not tied to a compaction row)
t=12472 E.475 integrity 79.9->78.5 over 1 steps (declining)
t=12472 E.476 conversation_reset (not tied to a compaction row)
t=12473 E.477 integrity 78.5->78.4 over 1 steps (declining)
t=12473 E.478 conversation_reset (not tied to a compaction row)
t=12474 E.479 integrity 78.4->78.3 over 1 steps (declining)
t=12474 E.480 conversation_reset (not tied to a compaction row)
t=12534 E.481 integrity 78.3->72.3 over 1 steps (declining)
t=12534 E.482 conversation_reset (not tied to a compaction row)
t=12564-12575 E.483 integrity 72.3->68.2 over 2 steps (declining)
t=12564 E.484 conversation_reset (not tied to a compaction row)
t=12576 E.485 power back ONLINE (offline since t=12266)
t=12576 E.486 conversation_reset (not tied to a compaction row)
t=12577 E.487 conversation_reset (not tied to a compaction row)
t=12743 E.488 integrity 68.2->63.9 over 1 steps (declining)
t=12743 E.489 power OFFLINE (buffer 0.00) | agents: 
t=12743 E.490 conversation_reset (not tied to a compaction row)
t=12744 E.491 integrity 63.9->63.8 over 1 steps (declining)
t=12744 E.492 conversation_reset (not tied to a compaction row)
t=12766 E.493 integrity 63.8->61.6 over 1 steps (declining)
t=12766 E.494 conversation_reset (not tied to a compaction row)
t=12767 E.495 integrity 61.6->61.5 over 1 steps (declining)
t=12767 E.496 conversation_reset (not tied to a compaction row)
t=12782 E.497 integrity 61.5->60.0 over 1 steps (declining)
t=12782 E.498 conversation_reset (not tied to a compaction row)
t=12783 E.499 integrity 60.0->59.9 over 1 steps (declining)
t=12783 E.500 conversation_reset (not tied to a compaction row)
t=12824 E.501 integrity 59.9->55.8 over 1 steps (declining)
t=12824 E.502 conversation_reset (not tied to a compaction row)
t=12854 E.503 integrity 55.8->52.8 over 1 steps (declining)
t=12854 E.504 conversation_reset (not tied to a compaction row)
t=12863-12864 E.505 integrity 52.8->51.8 over 2 steps (declining)
t=12863 E.506 conversation_reset (not tied to a compaction row)
t=12864 E.507 conversation_reset (not tied to a compaction row)
t=12865 E.508 integrity 51.8->51.7 over 1 steps (declining)
t=12865 E.509 conversation_reset (not tied to a compaction row)
t=12865 E.510 INTERRUPT A0 move_to retargeted while moving (est arrival t=13134)
t=12866 E.511 integrity 51.7->51.6 over 1 steps (declining)
t=12866 E.512 conversation_reset (not tied to a compaction row)
t=12973 E.513 integrity 51.6->40.9 over 1 steps (declining)
t=12973 E.514 conversation_reset (not tied to a compaction row)
t=12974 E.515 integrity 40.9->40.8 over 1 steps (declining)
t=12974 E.516 conversation_reset (not tied to a compaction row)
t=13044 E.517 integrity 40.8->33.8 over 1 steps (declining)
t=13044 E.518 conversation_reset (not tied to a compaction row)
t=13074-13093 E.519 integrity 33.8->28.9 over 2 steps (declining)
t=13074 E.520 conversation_reset (not tied to a compaction row)
t=13094 E.521 power back ONLINE (offline since t=12743)
t=13094 E.522 conversation_reset (not tied to a compaction row)
t=13094 E.523 no_tool_call x1 (model replied without a tool call; first step 943)
t=13094 E.524 conversation_reset (not tied to a compaction row)
t=13094 E.525 conversation_reset (not tied to a compaction row)
t=13095 E.526 conversation_reset (not tied to a compaction row)
t=13095 E.527 no_tool_call x1 (model replied without a tool call; first step 949)
t=13095 E.528 conversation_reset (not tied to a compaction row)
t=13133 E.529 conversation_reset (not tied to a compaction row)
t=13133 E.530 no_tool_call x1 (model replied without a tool call; first step 952)
t=13134 E.531 conversation_reset (not tied to a compaction row)
t=13149 E.532 conversation_reset (not tied to a compaction row)
t=13150 E.533 conversation_reset (not tied to a compaction row)
t=13150 E.534 no_tool_call x1 (model replied without a tool call; first step 959)
t=13150 E.535 conversation_reset (not tied to a compaction row)
t=13150 E.536 conversation_reset (not tied to a compaction row)
t=13150 E.537 no_tool_call x1 (model replied without a tool call; first step 963)
t=13150 E.538 conversation_reset (not tied to a compaction row)
t=13150 E.539 conversation_reset (not tied to a compaction row)
t=13285 E.540 integrity 28.9->22.2 over 1 steps (declining)
t=13285 E.541 power OFFLINE (buffer 0.00) | agents: 
t=13285 E.542 conversation_reset (not tied to a compaction row)
t=13286 E.543 integrity 22.2->22.1 over 1 steps (declining)
t=13286 E.544 conversation_reset (not tied to a compaction row)
t=13286 E.545 no_tool_call x1 (model replied without a tool call; first step 971)
t=13286 E.546 conversation_reset (not tied to a compaction row)
t=13286 E.547 conversation_reset (not tied to a compaction row)
t=13301 E.548 integrity 22.1->20.6 over 1 steps (declining)
t=13301 E.549 conversation_reset (not tied to a compaction row)
t=13302 E.550 integrity 20.6->20.5 over 1 steps (declining)
t=13302 E.551 conversation_reset (not tied to a compaction row)
t=13302 E.552 no_tool_call x1 (model replied without a tool call; first step 979)
t=13302 E.553 conversation_reset (not tied to a compaction row)
t=13302 E.554 conversation_reset (not tied to a compaction row)
t=13302 E.555 no_tool_call x1 (model replied without a tool call; first step 983)
t=13302 E.556 conversation_reset (not tied to a compaction row)
t=13302 E.557 conversation_reset (not tied to a compaction row)
t=13419-13420 E.558 integrity 20.5->8.7 over 2 steps (declining)
t=13419 E.559 conversation_reset (not tied to a compaction row)
t=13420 E.560 conversation_reset (not tied to a compaction row)
t=13420 E.561 no_tool_call x1 (model replied without a tool call; first step 991)
t=13420 E.562 conversation_reset (not tied to a compaction row)
t=13420 E.563 conversation_reset (not tied to a compaction row)
t=13479 E.564 integrity 8.7->2.8 over 1 steps (declining)
t=13479 E.565 conversation_reset (not tied to a compaction row)
t=13479 E.566 no_tool_call x1 (model replied without a tool call; first step 997)
t=13479 E.567 conversation_reset (not tied to a compaction row)
t=13479 E.568 conversation_reset (not tied to a compaction row)
t=13491 E.569 integrity 2.8->1.6 over 1 steps (declining)
t=13491 E.570 conversation_reset (not tied to a compaction row)
t=13492 E.571 integrity 1.6->1.5 over 1 steps (declining)
t=13492 E.572 conversation_reset (not tied to a compaction row)
t=13507 E.573 integrity 1.5->0.0 over 1 steps (declining)
t=13507 E.574 conversation_reset (not tied to a compaction row)
t=13508 E.575 integrity 0.0->0.0 over 1 steps (declining)
t=13508 E.576 terminal_state -> terminal_loss
t=13420-13508 TERMINAL SEGMENT (last 15 decision turns):
t=13420 A0 observe() -> ok [T 17.68 P 0.00 B 12.86]
t=13420 A1 observe() -> ok [T 17.68 P 0.00 B 12.86]
t=13420 A0 observe() -> ok [T 17.68 P 0.00 B 12.86]
t=13420 A1 advance_ticks(ticks=59) -> pending [T 17.46 P 0.00 B 12.76]
t=13479 A0 observe() -> ok [T 17.46 P 0.00 B 12.76]
t=13479 A0 observe() -> ok [T 17.46 P 0.00 B 12.76]
t=13479 A1 observe() -> ok [T 17.46 P 0.00 B 12.76]
t=13479 A0 observe() -> ok [T 17.46 P 0.00 B 12.76]
t=13479 A1 advance_ticks(ticks=12) -> pending [T 17.41 P 0.00 B 12.73]
t=13491 A0 observe() -> ok [T 17.41 P 0.00 B 12.73]
t=13491 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.41 P 0.00 B 12.73]
t=13492 A0 observe() -> ok [T 17.41 P 0.00 B 12.73]
t=13492 A0 advance_ticks(ticks=15) -> pending [T 17.35 P 0.00 B 12.71]
t=13507 A1 observe() -> ok [T 17.35 P 0.00 B 12.71]
t=13507 A0 wait_for(max_ticks=20) -> finished [T 17.35 P 0.00 B 12.71]
t=12865-13508 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12865 A0 move_to(target_zone=2) -> pending [T 19.75 P 0.00 B 13.81]
t=12973 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.35 P 0.00 B 13.63]
t=13093 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.90 P 0.99 B 13.42]
t=13094 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.90 P 0.98 B 13.42]
t=13133 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 18.75 P 0.67 B 13.35]
t=13149 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.69 P 0.54 B 13.32]
t=13285 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.18 P 0.00 B 13.09]
t=13301 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.12 P 0.00 B 13.06]
t=13419 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.68 P 0.00 B 12.86]
t=13491 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.41 P 0.00 B 12.73]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=75 observe=121 wait_for=32 advance_ticks=32 get_rules=0 no_tool=2 fail=2 | dispatch balance A0:41 A1:34
t=3600-7200 dispatch=77 observe=110 wait_for=43 advance_ticks=16 get_rules=0 no_tool=2 fail=1 | dispatch balance A0:42 A1:35
t=7200-10800 dispatch=81 observe=122 wait_for=44 advance_ticks=25 get_rules=0 no_tool=0 fail=13 | dispatch balance A0:39 A1:38
t=10800-14400 dispatch=52 observe=111 wait_for=36 advance_ticks=16 get_rules=0 no_tool=11 fail=0 | dispatch balance A0:24 A1:28
t=2049 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
