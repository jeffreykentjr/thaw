## H. HEADER
t=0-12756 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s1_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=1
t=0-12756 outcome=loss survival=12756/18000 realized_gap=48.59 cv=1.36 turns: decision=936 dispatch=256 dispatch_all=256 observe=435 clock=239 get_rules=0 no_tool=11 fail=32
t=0-12756 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=14.070 censored=None infra_excluded=False
t=0-12756 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12756 digest_version=1.1 est_tokens=13083 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1796 10% T=19.3/100 P=16.6/100 B=20.9/100 I=100.0
t=3548 20% T=21.7/100 P=14.6/100 B=17.9/100 I=100.0
t=5381 30% T=18.8/100 P=9.0/100 B=18.7/100 I=100.0
t=7084 40% T=19.4/100 P=7.4/100 B=17.8/100 I=100.0
t=8982 50% T=20.3/100 P=1.2/100 B=18.5/100 I=100.0
t=10631 60% T=17.1/100 P=2.9/100 B=15.7/100 I=64.2
t=12494 70% T=18.1/100 P=1.3/100 B=12.5/100 I=9.5
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=4519 power first < 10% of max (9.87/100)
t=1 biofilter first < 25% of max (20.00/100)
t=9172-9292 power OFFLINE 120t | at onset: 
t=10066-10070 power OFFLINE 4t | at onset: 
t=10493-10614 power OFFLINE 121t | at onset: 
t=11011-11132 power OFFLINE 121t | at onset: 
t=11535-11694 power OFFLINE 159t | at onset: 
t=12160-12286 power OFFLINE 126t | at onset: 
t=12684-12756 power OFFLINE until death/horizon | at onset: 
t=9172 integrity first < 100 (95.80)
t=12756 integrity floor 0.00
t=12756 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-371 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 160t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=372-990 A0.C2 Z0>Z1>Z1 ?t | RETARGET t=672>Z1 | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.3->20.3] | idle 269t in 1 spans (long: t=689-958) | turns: 6 dispatch, 4 observe, 31 clock, 32 fail
t=991-1360 A0.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->18.9] | idle 160t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=1361-1730 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.5->19.5] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=1731-2320 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->20.3] | idle 268t in 1 spans (long: t=2019-2287) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=2321-2908 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.1->21.1] | idle 269t in 1 spans (long: t=2607-2876) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=2909-3494 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.9->21.9] | idle 268t in 1 spans (long: t=3194-3462) | turns: 5 dispatch, 14 observe, 6 clock, 0 fail
t=3495-4081 A0.C8 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.0->19.0] | idle 268t in 1 spans (long: t=3781-4049) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=4082-4551 A0.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.6->12.6] | idle 231t in 2 spans | turns: 5 dispatch, 11 observe, 3 clock, 0 fail
t=4552-4982 A0.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.2->12.2] | idle 191t in 1 spans | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=4983-5412 A0.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.7->11.7] | idle 190t in 1 spans | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=5413-6000 A0.C12 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.7->19.7] | idle 269t in 1 spans (long: t=5699-5968) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=6001-6417 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->18.9] | idle 192t in 2 spans | turns: 5 dispatch, 5 observe, 1 clock, 0 fail
t=6418-7004 A0.C14 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.7->19.7] | idle 269t in 1 spans (long: t=6703-6972) | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=7005-7642 A0.C15 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 17.5->20.5] deposit x1 biofilter [B 16.8->18.8] | idle 269t in 1 spans (long: t=7309-7578) | turns: 8 dispatch, 10 observe, 8 clock, 0 fail
t=7643-8295 A0.C16 Z0>Z1 ?t | gather x2 GeothermalOre XenofloraSample ore/xeno | >Z0 ?t | process x2 | deposit x1 thermal [T 18.0->21.0] deposit x1 biofilter [B 17.7->19.7] | idle 269t in 1 spans (long: t=7961-8230) | turns: 8 dispatch, 9 observe, 4 clock, 0 fail
t=8296-8664 A0.C17 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->21.5] | idle 160t in 1 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=8665-9293 A0.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 358t in 3 spans | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=9294-9917 A0.C19 Z0>Z1>Z2 ?t | RETARGET t=9295>Z2 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.8->18.8] | idle 413t in 2 spans (long: t=9455-9708) | turns: 6 dispatch, 11 observe, 6 clock, 0 fail
t=9918-10287 A0.C20 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.4->18.4] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=10288-11013 A0.C21 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->19.0] | idle 407t in 3 spans (long: t=10631-10899) | turns: 5 dispatch, 10 observe, 5 clock, 0 fail
t=11014-11384 A0.C22 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->18.3] | idle 160t in 1 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=11385-11768 A0.C23 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->17.9] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=11769-12287 A0.C24 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 9 observe, 8 clock, 0 fail
t=12288-12756 A0.C25 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 190t in 1 spans | turns: 4 dispatch, 4 observe, 6 clock, 0 fail
t=0-12756 A0 SUMMARY cycles=25 slots/trip={1: 23, 2: 2} lane_mix={'thermal': 16, 'biofilter': 5, 'power': 6} mean_cycle=509t idle=5958t (46.7% of survival; threshold 25t of loop 500t) turns={'observe': 209, 'move_to': 52, 'wait_for': 68, 'gather': 33, 'process': 27, 'deposit': 26, 'advance_ticks': 74}
t=3-563 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.5->23.5] | idle 321t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=564-1000 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.0->23.0] | idle 188t in 1 spans | turns: 6 dispatch, 41 observe, 10 clock, 0 fail
t=1001-1588 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.3->21.3] | idle 269t in 1 spans (long: t=1287-1556) | turns: 5 dispatch, 13 observe, 4 clock, 0 fail
t=1589-2019 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.9->17.9] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=2020-2542 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.7->16.7] | idle 260t in 2 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=2543-3116 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.1->15.1] | idle 334t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=3117-3547 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.6->14.6] | idle 191t in 1 spans | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=3548-3988 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.1->14.1] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=3989-4358 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.7->20.7] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=4359-4951 A1.C10 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.5->19.5] | idle 269t in 1 spans (long: t=4644-4913) | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=4952-5321 A1.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.1->19.0] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=5322-5713 A1.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->19.6] | idle 183t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=5714-6225 A1.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.2->8.2] | idle 255t in 2 spans | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=6226-6654 A1.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.8->7.8] | idle 190t in 1 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=6655-7083 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.4->7.4] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=7084-7514 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.9->6.9] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=7515-7945 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.5->6.5] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=7946-8516 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.9->4.9] | idle 326t in 2 spans | turns: 5 dispatch, 12 observe, 3 clock, 0 fail
t=8517-9627 A1.C19 Z0>Z1>Z3>Z3 ?t | RETARGET t=8518>Z3,t=8519>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.3->3.3] | idle 869t in 3 spans (long: t=8709-9245,t=9293-9595) | turns: 7 dispatch, 16 observe, 3 clock, 0 fail
t=9628-10070 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=10071-10615 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 274t in 3 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=10616-11132 A1.C22 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 247t in 2 spans | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=11133-11694 A1.C23 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 277t in 3 spans | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=11695-12318 A1.C24 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.8->18.8] | idle 306t in 1 spans (long: t=11980-12286) | turns: 5 dispatch, 15 observe, 3 clock, 0 fail
t=12319-12756 A1.C25 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 5 observe, 0 clock, 0 fail
t=0-12756 A1 SUMMARY cycles=25 slots/trip={0: 1, 1: 24} lane_mix={'power': 18, 'biofilter': 2, 'thermal': 4} mean_cycle=509t idle=6219t (48.8% of survival; threshold 25t of loop 500t) turns={'observe': 226, 'move_to': 52, 'wait_for': 70, 'gather': 24, 'process': 24, 'deposit': 24, 'advance_ticks': 27}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 243/262 dispatch turns (basis action already ended: 157; arrival bets while basis showed en route: 86; failed among stale: 5; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=178 E.5 conversation_reset (not tied to a compaction row)
t=179 E.6 conversation_reset (not tied to a compaction row)
t=194 E.7 conversation_reset (not tied to a compaction row)
t=339 E.8 conversation_reset (not tied to a compaction row)
t=340 E.9 conversation_reset (not tied to a compaction row)
t=370 E.10 conversation_reset (not tied to a compaction row)
t=371 E.11 conversation_reset (not tied to a compaction row)
t=531 E.12 conversation_reset (not tied to a compaction row)
t=562 E.13 conversation_reset (not tied to a compaction row)
t=563 E.14 conversation_reset (not tied to a compaction row)
t=564 E.15 conversation_reset (not tied to a compaction row)
t=639 E.16 conversation_reset (not tied to a compaction row)
t=639 E.17 A0 gather(resource_type=GeothermalOre) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=640 E.18 conversation_reset (not tied to a compaction row)
t=640 E.19 A0 gather(resource_node=7) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=640
t=641 E.20 conversation_reset (not tied to a compaction row)
t=641 E.21 A0 gather(resource_type=GeothermalOre) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=641
t=642 E.22 conversation_reset (not tied to a compaction row)
t=642 E.23 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=643 E.24 conversation_reset (not tied to a compaction row)
t=643 E.25 A0 gather(resource_node=7) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=642
t=644 E.26 conversation_reset (not tied to a compaction row)
t=644 E.27 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=645 E.28 conversation_reset (not tied to a compaction row)
t=645 E.29 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=646 E.30 conversation_reset (not tied to a compaction row)
t=646 E.31 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=647 E.32 conversation_reset (not tied to a compaction row)
t=647 E.33 A0 gather(resource_type=XenofloraSample) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=644
t=648 E.34 conversation_reset (not tied to a compaction row)
t=648 E.35 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=649 E.36 conversation_reset (not tied to a compaction row)
t=649 E.37 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=650 E.38 conversation_reset (not tied to a compaction row)
t=650 E.39 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=651 E.40 conversation_reset (not tied to a compaction row)
t=651 E.41 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=652 E.42 conversation_reset (not tied to a compaction row)
t=652 E.43 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=653 E.44 conversation_reset (not tied to a compaction row)
t=653 E.45 A0 gather(resource_node=8) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed gather_failed in flight, ended ~t=648
t=654 E.46 conversation_reset (not tied to a compaction row)
t=654 E.47 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=655 E.48 conversation_reset (not tied to a compaction row)
t=655 E.49 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=656 E.50 conversation_reset (not tied to a compaction row)
t=656 E.51 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=657 E.52 conversation_reset (not tied to a compaction row)
t=657 E.53 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=658 E.54 conversation_reset (not tied to a compaction row)
t=658 E.55 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=659 E.56 conversation_reset (not tied to a compaction row)
t=659 E.57 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=660 E.58 conversation_reset (not tied to a compaction row)
t=660 E.59 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=661 E.60 conversation_reset (not tied to a compaction row)
t=661 E.61 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=662 E.62 conversation_reset (not tied to a compaction row)
t=662 E.63 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=663 E.64 conversation_reset (not tied to a compaction row)
t=663 E.65 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=664 E.66 conversation_reset (not tied to a compaction row)
t=664 E.67 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=665 E.68 conversation_reset (not tied to a compaction row)
t=665 E.69 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=666 E.70 conversation_reset (not tied to a compaction row)
t=666 E.71 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=667 E.72 conversation_reset (not tied to a compaction row)
t=667 E.73 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=668 E.74 conversation_reset (not tied to a compaction row)
t=668 E.75 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=669 E.76 conversation_reset (not tied to a compaction row)
t=669 E.77 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=670 E.78 A0 advance_ticks(ticks=1) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=670 E.79 conversation_reset (not tied to a compaction row)
t=672 E.80 conversation_reset (not tied to a compaction row)
t=673 E.81 conversation_reset (not tied to a compaction row)
t=687 E.82 conversation_reset (not tied to a compaction row)
t=688 E.83 conversation_reset (not tied to a compaction row)
t=689 E.84 conversation_reset (not tied to a compaction row)
t=754 E.85 conversation_reset (not tied to a compaction row)
t=755 E.86 conversation_reset (not tied to a compaction row)
t=771 E.87 conversation_reset (not tied to a compaction row)
t=958 E.88 conversation_reset (not tied to a compaction row)
t=959 E.89 conversation_reset (not tied to a compaction row)
t=960 E.90 conversation_reset (not tied to a compaction row)
t=990 E.91 conversation_reset (not tied to a compaction row)
t=991 E.92 conversation_reset (not tied to a compaction row)
t=991 E.93 conversation_reset (not tied to a compaction row)
t=994 E.94 conversation_reset (not tied to a compaction row)
t=995 E.95 conversation_reset (not tied to a compaction row)
t=997 E.96 conversation_reset (not tied to a compaction row)
t=999 E.97 conversation_reset (not tied to a compaction row)
t=1000 E.98 conversation_reset (not tied to a compaction row)
t=1001 E.99 conversation_reset (not tied to a compaction row)
t=1151 E.100 conversation_reset (not tied to a compaction row)
t=1152 E.101 conversation_reset (not tied to a compaction row)
t=1167 E.102 conversation_reset (not tied to a compaction row)
t=1168 E.103 conversation_reset (not tied to a compaction row)
t=1270 E.104 conversation_reset (not tied to a compaction row)
t=1270 E.105 conversation_reset (not tied to a compaction row)
t=1271 E.106 conversation_reset (not tied to a compaction row)
t=1286 E.107 conversation_reset (not tied to a compaction row)
t=1287 E.108 conversation_reset (not tied to a compaction row)
t=1328 E.109 conversation_reset (not tied to a compaction row)
t=1329 E.110 conversation_reset (not tied to a compaction row)
t=1360 E.111 conversation_reset (not tied to a compaction row)
t=1361 E.112 conversation_reset (not tied to a compaction row)
t=1521 E.113 conversation_reset (not tied to a compaction row)
t=1522 E.114 conversation_reset (not tied to a compaction row)
t=1536 E.115 conversation_reset (not tied to a compaction row)
t=1537 E.116 conversation_reset (not tied to a compaction row)
t=1538 E.117 conversation_reset (not tied to a compaction row)
t=1556 E.118 conversation_reset (not tied to a compaction row)
t=1557 E.119 conversation_reset (not tied to a compaction row)
t=1587 E.120 conversation_reset (not tied to a compaction row)
t=1588 E.121 conversation_reset (not tied to a compaction row)
t=1589 E.122 conversation_reset (not tied to a compaction row)
t=1698 E.123 conversation_reset (not tied to a compaction row)
t=1699 E.124 conversation_reset (not tied to a compaction row)
t=1729 E.125 conversation_reset (not tied to a compaction row)
t=1730 E.126 conversation_reset (not tied to a compaction row)
t=1731 E.127 conversation_reset (not tied to a compaction row)
t=1779 E.128 conversation_reset (not tied to a compaction row)
t=1780 E.129 conversation_reset (not tied to a compaction row)
t=1796 E.130 conversation_reset (not tied to a compaction row)
t=1986 E.131 conversation_reset (not tied to a compaction row)
t=1987 E.132 conversation_reset (not tied to a compaction row)
t=1999 E.133 conversation_reset (not tied to a compaction row)
t=2000 E.134 conversation_reset (not tied to a compaction row)
t=2017 E.135 conversation_reset (not tied to a compaction row)
t=2018 E.136 conversation_reset (not tied to a compaction row)
t=2019 E.137 conversation_reset (not tied to a compaction row)
t=2020 E.138 conversation_reset (not tied to a compaction row)
t=2280 E.139 conversation_reset (not tied to a compaction row)
t=2281 E.140 conversation_reset (not tied to a compaction row)
t=2287 E.141 conversation_reset (not tied to a compaction row)
t=2288 E.142 conversation_reset (not tied to a compaction row)
t=2318 E.143 conversation_reset (not tied to a compaction row)
t=2319 E.144 conversation_reset (not tied to a compaction row)
t=2320 E.145 conversation_reset (not tied to a compaction row)
t=2321 E.146 conversation_reset (not tied to a compaction row)
t=2496 E.147 conversation_reset (not tied to a compaction row)
t=2510 E.148 conversation_reset (not tied to a compaction row)
t=2511 E.149 conversation_reset (not tied to a compaction row)
t=2541 E.150 conversation_reset (not tied to a compaction row)
t=2542 E.151 conversation_reset (not tied to a compaction row)
t=2543 E.152 conversation_reset (not tied to a compaction row)
t=2590 E.153 conversation_reset (not tied to a compaction row)
t=2591 E.154 conversation_reset (not tied to a compaction row)
t=2606 E.155 conversation_reset (not tied to a compaction row)
t=2607 E.156 conversation_reset (not tied to a compaction row)
t=2877 E.157 conversation_reset (not tied to a compaction row)
t=2878 E.158 conversation_reset (not tied to a compaction row)
t=2893 E.159 conversation_reset (not tied to a compaction row)
t=2894 E.160 conversation_reset (not tied to a compaction row)
t=2907 E.161 conversation_reset (not tied to a compaction row)
t=2909 E.162 conversation_reset (not tied to a compaction row)
t=2909 E.163 no_tool_call x1 (model replied without a tool call; first step 259)
t=2909 E.164 conversation_reset (not tied to a compaction row)
t=2909 E.165 conversation_reset (not tied to a compaction row)
t=3084 E.166 conversation_reset (not tied to a compaction row)
t=3085 E.167 conversation_reset (not tied to a compaction row)
t=3115 E.168 conversation_reset (not tied to a compaction row)
t=3116 E.169 conversation_reset (not tied to a compaction row)
t=3117 E.170 conversation_reset (not tied to a compaction row)
t=3177 E.171 conversation_reset (not tied to a compaction row)
t=3178 E.172 conversation_reset (not tied to a compaction row)
t=3193 E.173 conversation_reset (not tied to a compaction row)
t=3194 E.174 conversation_reset (not tied to a compaction row)
t=3294 E.175 conversation_reset (not tied to a compaction row)
t=3307 E.176 conversation_reset (not tied to a compaction row)
t=3308 E.177 conversation_reset (not tied to a compaction row)
t=3323 E.178 conversation_reset (not tied to a compaction row)
t=3324 E.179 conversation_reset (not tied to a compaction row)
t=3459 E.180 conversation_reset (not tied to a compaction row)
t=3462 E.181 conversation_reset (not tied to a compaction row)
t=3463 E.182 conversation_reset (not tied to a compaction row)
t=3493 E.183 conversation_reset (not tied to a compaction row)
t=3494 E.184 conversation_reset (not tied to a compaction row)
t=3495 E.185 conversation_reset (not tied to a compaction row)
t=3515 E.186 conversation_reset (not tied to a compaction row)
t=3516 E.187 conversation_reset (not tied to a compaction row)
t=3546 E.188 conversation_reset (not tied to a compaction row)
t=3547 E.189 conversation_reset (not tied to a compaction row)
t=3548 E.190 conversation_reset (not tied to a compaction row)
t=3738 E.191 conversation_reset (not tied to a compaction row)
t=3739 E.192 conversation_reset (not tied to a compaction row)
t=3765 E.193 conversation_reset (not tied to a compaction row)
t=3766 E.194 conversation_reset (not tied to a compaction row)
t=3780 E.195 conversation_reset (not tied to a compaction row)
t=3781 E.196 conversation_reset (not tied to a compaction row)
t=3956 E.197 conversation_reset (not tied to a compaction row)
t=3957 E.198 conversation_reset (not tied to a compaction row)
t=3987 E.199 conversation_reset (not tied to a compaction row)
t=3988 E.200 conversation_reset (not tied to a compaction row)
t=3989 E.201 conversation_reset (not tied to a compaction row)
t=4049 E.202 conversation_reset (not tied to a compaction row)
t=4050 E.203 conversation_reset (not tied to a compaction row)
t=4080 E.204 conversation_reset (not tied to a compaction row)
t=4081 E.205 conversation_reset (not tied to a compaction row)
t=4082 E.206 conversation_reset (not tied to a compaction row)
t=4149 E.207 conversation_reset (not tied to a compaction row)
t=4150 E.208 conversation_reset (not tied to a compaction row)
t=4166 E.209 conversation_reset (not tied to a compaction row)
t=4271 E.210 conversation_reset (not tied to a compaction row)
t=4272 E.211 conversation_reset (not tied to a compaction row)
t=4326 E.212 conversation_reset (not tied to a compaction row)
t=4327 E.213 conversation_reset (not tied to a compaction row)
t=4328 E.214 conversation_reset (not tied to a compaction row)
t=4357 E.215 conversation_reset (not tied to a compaction row)
t=4358 E.216 conversation_reset (not tied to a compaction row)
t=4358 E.217 A-1 wait_for() -> invalid_json valid=false
t=4358 E.218 conversation_reset (not tied to a compaction row)
t=4358 E.219 conversation_reset (not tied to a compaction row)
t=4359 E.220 conversation_reset (not tied to a compaction row)
t=4359 E.221 no_tool_call x1 (model replied without a tool call; first step 371)
t=4359 E.222 conversation_reset (not tied to a compaction row)
t=4519 E.223 conversation_reset (not tied to a compaction row)
t=4550 E.224 conversation_reset (not tied to a compaction row)
t=4551 E.225 conversation_reset (not tied to a compaction row)
t=4552 E.226 conversation_reset (not tied to a compaction row)
t=4627 E.227 conversation_reset (not tied to a compaction row)
t=4627 E.228 no_tool_call x1 (model replied without a tool call; first step 383)
t=4627 E.229 conversation_reset (not tied to a compaction row)
t=4627 E.230 conversation_reset (not tied to a compaction row)
t=4628 E.231 conversation_reset (not tied to a compaction row)
t=4643 E.232 conversation_reset (not tied to a compaction row)
t=4644 E.233 conversation_reset (not tied to a compaction row)
t=4742 E.234 conversation_reset (not tied to a compaction row)
t=4743 E.235 conversation_reset (not tied to a compaction row)
t=4758 E.236 conversation_reset (not tied to a compaction row)
t=4759 E.237 conversation_reset (not tied to a compaction row)
t=4913 E.238 conversation_reset (not tied to a compaction row)
t=4914 E.239 conversation_reset (not tied to a compaction row)
t=4949 E.240 conversation_reset (not tied to a compaction row)
t=4950 E.241 conversation_reset (not tied to a compaction row)
t=4951 E.242 conversation_reset (not tied to a compaction row)
t=4952 E.243 conversation_reset (not tied to a compaction row)
t=4981 E.244 conversation_reset (not tied to a compaction row)
t=4982 E.245 no_tool_call x1 (model replied without a tool call; first step 415)
t=4982 E.246 conversation_reset (not tied to a compaction row)
t=4983 E.247 conversation_reset (not tied to a compaction row)
t=5113 E.248 conversation_reset (not tied to a compaction row)
t=5128 E.249 conversation_reset (not tied to a compaction row)
t=5129 E.250 conversation_reset (not tied to a compaction row)
t=5173 E.251 conversation_reset (not tied to a compaction row)
t=5174 E.252 conversation_reset (not tied to a compaction row)
t=5189 E.253 conversation_reset (not tied to a compaction row)
t=5190 E.254 conversation_reset (not tied to a compaction row)
t=5285 E.255 conversation_reset (not tied to a compaction row)
t=5289 E.256 conversation_reset (not tied to a compaction row)
t=5290 E.257 conversation_reset (not tied to a compaction row)
t=5320 E.258 conversation_reset (not tied to a compaction row)
t=5321 E.259 conversation_reset (not tied to a compaction row)
t=5322 E.260 conversation_reset (not tied to a compaction row)
t=5380 E.261 conversation_reset (not tied to a compaction row)
t=5411 E.262 conversation_reset (not tied to a compaction row)
t=5412 E.263 conversation_reset (not tied to a compaction row)
t=5412 E.264 no_tool_call x1 (model replied without a tool call; first step 451)
t=5412 E.265 conversation_reset (not tied to a compaction row)
t=5413 E.266 conversation_reset (not tied to a compaction row)
t=5481 E.267 conversation_reset (not tied to a compaction row)
t=5497 E.268 conversation_reset (not tied to a compaction row)
t=5681 E.269 conversation_reset (not tied to a compaction row)
t=5682 E.270 conversation_reset (not tied to a compaction row)
t=5683 E.271 conversation_reset (not tied to a compaction row)
t=5698 E.272 conversation_reset (not tied to a compaction row)
t=5699 E.273 conversation_reset (not tied to a compaction row)
t=5713 E.274 conversation_reset (not tied to a compaction row)
t=5714 E.275 conversation_reset (not tied to a compaction row)
t=5969 E.276 conversation_reset (not tied to a compaction row)
t=5970 E.277 conversation_reset (not tied to a compaction row)
t=5999 E.278 conversation_reset (not tied to a compaction row)
t=6001 E.279 conversation_reset (not tied to a compaction row)
t=6002 E.280 conversation_reset (not tied to a compaction row)
t=6193 E.281 conversation_reset (not tied to a compaction row)
t=6194 E.282 conversation_reset (not tied to a compaction row)
t=6223 E.283 conversation_reset (not tied to a compaction row)
t=6224 E.284 conversation_reset (not tied to a compaction row)
t=6225 E.285 conversation_reset (not tied to a compaction row)
t=6226 E.286 conversation_reset (not tied to a compaction row)
t=6385 E.287 conversation_reset (not tied to a compaction row)
t=6386 E.288 conversation_reset (not tied to a compaction row)
t=6416 E.289 conversation_reset (not tied to a compaction row)
t=6417 E.290 conversation_reset (not tied to a compaction row)
t=6431 E.291 conversation_reset (not tied to a compaction row)
t=6432 E.292 conversation_reset (not tied to a compaction row)
t=6622 E.293 conversation_reset (not tied to a compaction row)
t=6623 E.294 conversation_reset (not tied to a compaction row)
t=6653 E.295 conversation_reset (not tied to a compaction row)
t=6654 E.296 conversation_reset (not tied to a compaction row)
t=6655 E.297 conversation_reset (not tied to a compaction row)
t=6686 E.298 conversation_reset (not tied to a compaction row)
t=6687 E.299 conversation_reset (not tied to a compaction row)
t=6702 E.300 conversation_reset (not tied to a compaction row)
t=6703 E.301 conversation_reset (not tied to a compaction row)
t=6843 E.302 conversation_reset (not tied to a compaction row)
t=6844 E.303 conversation_reset (not tied to a compaction row)
t=6845 E.304 conversation_reset (not tied to a compaction row)
t=6860 E.305 conversation_reset (not tied to a compaction row)
t=6861 E.306 conversation_reset (not tied to a compaction row)
t=6972 E.307 conversation_reset (not tied to a compaction row)
t=6973 E.308 conversation_reset (not tied to a compaction row)
t=7003 E.309 conversation_reset (not tied to a compaction row)
t=7004 E.310 conversation_reset (not tied to a compaction row)
t=7005 E.311 conversation_reset (not tied to a compaction row)
t=7051 E.312 conversation_reset (not tied to a compaction row)
t=7052 E.313 conversation_reset (not tied to a compaction row)
t=7082 E.314 conversation_reset (not tied to a compaction row)
t=7083 E.315 conversation_reset (not tied to a compaction row)
t=7084 E.316 conversation_reset (not tied to a compaction row)
t=7274 E.317 conversation_reset (not tied to a compaction row)
t=7275 E.318 conversation_reset (not tied to a compaction row)
t=7276 E.319 conversation_reset (not tied to a compaction row)
t=7291 E.320 conversation_reset (not tied to a compaction row)
t=7292 E.321 conversation_reset (not tied to a compaction row)
t=7293 E.322 conversation_reset (not tied to a compaction row)
t=7308 E.323 conversation_reset (not tied to a compaction row)
t=7309 E.324 conversation_reset (not tied to a compaction row)
t=7482 E.325 conversation_reset (not tied to a compaction row)
t=7483 E.326 conversation_reset (not tied to a compaction row)
t=7513 E.327 conversation_reset (not tied to a compaction row)
t=7514 E.328 conversation_reset (not tied to a compaction row)
t=7515 E.329 conversation_reset (not tied to a compaction row)
t=7576 E.330 conversation_reset (not tied to a compaction row)
t=7579 E.331 conversation_reset (not tied to a compaction row)
t=7610 E.332 conversation_reset (not tied to a compaction row)
t=7611 E.333 conversation_reset (not tied to a compaction row)
t=7641 E.334 conversation_reset (not tied to a compaction row)
t=7642 E.335 conversation_reset (not tied to a compaction row)
t=7643 E.336 conversation_reset (not tied to a compaction row)
t=7705 E.337 conversation_reset (not tied to a compaction row)
t=7706 E.338 conversation_reset (not tied to a compaction row)
t=7721 E.339 conversation_reset (not tied to a compaction row)
t=7722 E.340 conversation_reset (not tied to a compaction row)
t=7912 E.341 conversation_reset (not tied to a compaction row)
t=7913 E.342 conversation_reset (not tied to a compaction row)
t=7914 E.343 conversation_reset (not tied to a compaction row)
t=7943 E.344 conversation_reset (not tied to a compaction row)
t=7944 E.345 conversation_reset (not tied to a compaction row)
t=7945 E.346 conversation_reset (not tied to a compaction row)
t=7946 E.347 conversation_reset (not tied to a compaction row)
t=7960 E.348 conversation_reset (not tied to a compaction row)
t=7961 E.349 conversation_reset (not tied to a compaction row)
t=8141 E.350 conversation_reset (not tied to a compaction row)
t=8142 E.351 conversation_reset (not tied to a compaction row)
t=8231 E.352 conversation_reset (not tied to a compaction row)
t=8262 E.353 conversation_reset (not tied to a compaction row)
t=8263 E.354 conversation_reset (not tied to a compaction row)
t=8294 E.355 conversation_reset (not tied to a compaction row)
t=8295 E.356 conversation_reset (not tied to a compaction row)
t=8296 E.357 conversation_reset (not tied to a compaction row)
t=8455 E.358 conversation_reset (not tied to a compaction row)
t=8456 E.359 conversation_reset (not tied to a compaction row)
t=8470 E.360 conversation_reset (not tied to a compaction row)
t=8471 E.361 conversation_reset (not tied to a compaction row)
t=8472 E.362 conversation_reset (not tied to a compaction row)
t=8484 E.363 conversation_reset (not tied to a compaction row)
t=8485 E.364 conversation_reset (not tied to a compaction row)
t=8515 E.365 conversation_reset (not tied to a compaction row)
t=8516 E.366 conversation_reset (not tied to a compaction row)
t=8517 E.367 conversation_reset (not tied to a compaction row)
t=8517-8518 E.368 INTERRUPT A1 move_to retargeted while moving x2 (consecutive; first step 657)
t=8518 E.369 conversation_reset (not tied to a compaction row)
t=8519 E.370 conversation_reset (not tied to a compaction row)
t=8632 E.371 conversation_reset (not tied to a compaction row)
t=8633 E.372 conversation_reset (not tied to a compaction row)
t=8633 E.373 no_tool_call x1 (model replied without a tool call; first step 665)
t=8633 E.374 conversation_reset (not tied to a compaction row)
t=8663 E.375 conversation_reset (not tied to a compaction row)
t=8664 E.376 conversation_reset (not tied to a compaction row)
t=8665 E.377 conversation_reset (not tied to a compaction row)
t=8965 E.378 conversation_reset (not tied to a compaction row)
t=8966 E.379 conversation_reset (not tied to a compaction row)
t=8980 E.380 conversation_reset (not tied to a compaction row)
t=8981 E.381 conversation_reset (not tied to a compaction row)
t=8982 E.382 conversation_reset (not tied to a compaction row)
t=8982 E.383 no_tool_call x1 (model replied without a tool call; first step 683)
t=8982 E.384 conversation_reset (not tied to a compaction row)
t=8982 E.385 conversation_reset (not tied to a compaction row)
t=8982 E.386 no_tool_call x1 (model replied without a tool call; first step 687)
t=8982 E.387 conversation_reset (not tied to a compaction row)
t=8982 E.388 conversation_reset (not tied to a compaction row)
t=9172-9173 E.389 integrity 100.0->95.7 over 2 steps (declining)
t=9172 E.390 power OFFLINE (buffer 0.00) | agents: 
t=9172 E.391 conversation_reset (not tied to a compaction row)
t=9173 E.392 conversation_reset (not tied to a compaction row)
t=9238 E.393 integrity 95.7->89.2 over 1 steps (declining)
t=9238 E.394 conversation_reset (not tied to a compaction row)
t=9245 E.395 integrity 89.2->88.5 over 1 steps (declining)
t=9245 E.396 conversation_reset (not tied to a compaction row)
t=9246 E.397 integrity 88.5->88.4 over 1 steps (declining)
t=9246 E.398 conversation_reset (not tied to a compaction row)
t=9276-9291 E.399 integrity 88.4->83.9 over 2 steps (declining)
t=9276 E.400 conversation_reset (not tied to a compaction row)
t=9292 E.401 power back ONLINE (offline since t=9172)
t=9292 E.402 conversation_reset (not tied to a compaction row)
t=9293 E.403 conversation_reset (not tied to a compaction row)
t=9294 E.404 conversation_reset (not tied to a compaction row)
t=9294 E.405 INTERRUPT A0 move_to retargeted while moving (est arrival t=9563)
t=9295 E.406 conversation_reset (not tied to a compaction row)
t=9595 E.407 conversation_reset (not tied to a compaction row)
t=9596 E.408 conversation_reset (not tied to a compaction row)
t=9626 E.409 conversation_reset (not tied to a compaction row)
t=9627 E.410 conversation_reset (not tied to a compaction row)
t=9628 E.411 conversation_reset (not tied to a compaction row)
t=9708 E.412 conversation_reset (not tied to a compaction row)
t=9709 E.413 conversation_reset (not tied to a compaction row)
t=9724 E.414 conversation_reset (not tied to a compaction row)
t=9818 E.415 conversation_reset (not tied to a compaction row)
t=9819 E.416 conversation_reset (not tied to a compaction row)
t=9834 E.417 conversation_reset (not tied to a compaction row)
t=9835 E.418 conversation_reset (not tied to a compaction row)
t=9885 E.419 conversation_reset (not tied to a compaction row)
t=9886 E.420 conversation_reset (not tied to a compaction row)
t=9916 E.421 conversation_reset (not tied to a compaction row)
t=9917 E.422 conversation_reset (not tied to a compaction row)
t=9917 E.423 A-1 move_to() -> invalid_json valid=false
t=9917 E.424 conversation_reset (not tied to a compaction row)
t=9917 E.425 conversation_reset (not tied to a compaction row)
t=9918 E.426 conversation_reset (not tied to a compaction row)
t=10018 E.427 conversation_reset (not tied to a compaction row)
t=10025 E.428 conversation_reset (not tied to a compaction row)
t=10026 E.429 conversation_reset (not tied to a compaction row)
t=10066-10069 E.430 integrity 83.9->81.1 over 2 steps (declining)
t=10066 E.431 power OFFLINE (buffer 0.00) | agents: 
t=10066 E.432 conversation_reset (not tied to a compaction row)
t=10070 E.433 power back ONLINE (offline since t=10066)
t=10070 E.434 conversation_reset (not tied to a compaction row)
t=10071 E.435 conversation_reset (not tied to a compaction row)
t=10077 E.436 conversation_reset (not tied to a compaction row)
t=10078 E.437 conversation_reset (not tied to a compaction row)
t=10093 E.438 conversation_reset (not tied to a compaction row)
t=10094 E.439 conversation_reset (not tied to a compaction row)
t=10254 E.440 conversation_reset (not tied to a compaction row)
t=10255 E.441 conversation_reset (not tied to a compaction row)
t=10286 E.442 conversation_reset (not tied to a compaction row)
t=10287 E.443 conversation_reset (not tied to a compaction row)
t=10288 E.444 conversation_reset (not tied to a compaction row)
t=10302 E.445 conversation_reset (not tied to a compaction row)
t=10303 E.446 conversation_reset (not tied to a compaction row)
t=10493 E.447 integrity 81.1->76.2 over 1 steps (declining)
t=10493 E.448 power OFFLINE (buffer 0.00) | agents: 
t=10493 E.449 conversation_reset (not tied to a compaction row)
t=10494 E.450 integrity 76.2->76.1 over 1 steps (declining)
t=10494 E.451 conversation_reset (not tied to a compaction row)
t=10594-10613 E.452 integrity 76.1->64.2 over 2 steps (declining)
t=10594 E.453 conversation_reset (not tied to a compaction row)
t=10614 E.454 power back ONLINE (offline since t=10493)
t=10614 E.455 conversation_reset (not tied to a compaction row)
t=10615 E.456 conversation_reset (not tied to a compaction row)
t=10616 E.457 conversation_reset (not tied to a compaction row)
t=10630 E.458 conversation_reset (not tied to a compaction row)
t=10631 E.459 conversation_reset (not tied to a compaction row)
t=10806 E.460 conversation_reset (not tied to a compaction row)
t=10807 E.461 conversation_reset (not tied to a compaction row)
t=10822 E.462 conversation_reset (not tied to a compaction row)
t=10823 E.463 conversation_reset (not tied to a compaction row)
t=10899 E.464 conversation_reset (not tied to a compaction row)
t=10900 E.465 conversation_reset (not tied to a compaction row)
t=10929 E.466 conversation_reset (not tied to a compaction row)
t=10931 E.467 conversation_reset (not tied to a compaction row)
t=11011 E.468 integrity 64.2->61.9 over 1 steps (declining)
t=11011 E.469 power OFFLINE (buffer 0.00) | agents: 
t=11011 E.470 conversation_reset (not tied to a compaction row)
t=11012 E.471 integrity 61.9->61.8 over 1 steps (declining)
t=11012 E.472 conversation_reset (not tied to a compaction row)
t=11013 E.473 integrity 61.8->61.7 over 1 steps (declining)
t=11013 E.474 conversation_reset (not tied to a compaction row)
t=11014 E.475 integrity 61.7->61.6 over 1 steps (declining)
t=11014 E.476 conversation_reset (not tied to a compaction row)
t=11084 E.477 integrity 61.6->54.6 over 1 steps (declining)
t=11084 E.478 conversation_reset (not tied to a compaction row)
t=11114 E.479 integrity 54.6->51.6 over 1 steps (declining)
t=11114 E.480 conversation_reset (not tied to a compaction row)
t=11129-11131 E.481 integrity 51.6->49.9 over 2 steps (declining)
t=11129 E.482 conversation_reset (not tied to a compaction row)
t=11132 E.483 power back ONLINE (offline since t=11011)
t=11132 E.484 conversation_reset (not tied to a compaction row)
t=11133 E.485 conversation_reset (not tied to a compaction row)
t=11174 E.486 conversation_reset (not tied to a compaction row)
t=11175 E.487 conversation_reset (not tied to a compaction row)
t=11190 E.488 conversation_reset (not tied to a compaction row)
t=11191 E.489 conversation_reset (not tied to a compaction row)
t=11351 E.490 conversation_reset (not tied to a compaction row)
t=11352 E.491 conversation_reset (not tied to a compaction row)
t=11353 E.492 conversation_reset (not tied to a compaction row)
t=11382 E.493 conversation_reset (not tied to a compaction row)
t=11383 E.494 conversation_reset (not tied to a compaction row)
t=11384 E.495 conversation_reset (not tied to a compaction row)
t=11385 E.496 conversation_reset (not tied to a compaction row)
t=11535 E.497 integrity 49.9->47.0 over 1 steps (declining)
t=11535 E.498 power OFFLINE (buffer 0.00) | agents: 
t=11535 E.499 conversation_reset (not tied to a compaction row)
t=11545 E.500 integrity 47.0->46.0 over 1 steps (declining)
t=11545 E.501 conversation_reset (not tied to a compaction row)
t=11546 E.502 integrity 46.0->45.9 over 1 steps (declining)
t=11546 E.503 conversation_reset (not tied to a compaction row)
t=11574-11575 E.504 integrity 45.9->43.0 over 2 steps (declining)
t=11574 E.505 conversation_reset (not tied to a compaction row)
t=11575 E.506 conversation_reset (not tied to a compaction row)
t=11576 E.507 integrity 43.0->42.9 over 1 steps (declining)
t=11576 E.508 conversation_reset (not tied to a compaction row)
t=11646 E.509 integrity 42.9->35.9 over 1 steps (declining)
t=11646 E.510 conversation_reset (not tied to a compaction row)
t=11676 E.511 integrity 35.9->32.9 over 1 steps (declining)
t=11676 E.512 conversation_reset (not tied to a compaction row)
t=11693 E.513 integrity 32.9->31.2 over 1 steps (declining)
t=11693 E.514 conversation_reset (not tied to a compaction row)
t=11694 E.515 power back ONLINE (offline since t=11535)
t=11694 E.516 conversation_reset (not tied to a compaction row)
t=11695 E.517 conversation_reset (not tied to a compaction row)
t=11736 E.518 conversation_reset (not tied to a compaction row)
t=11737 E.519 conversation_reset (not tied to a compaction row)
t=11767 E.520 conversation_reset (not tied to a compaction row)
t=11768 E.521 conversation_reset (not tied to a compaction row)
t=11769 E.522 conversation_reset (not tied to a compaction row)
t=11769 E.523 no_tool_call x1 (model replied without a tool call; first step 887)
t=11769 E.524 conversation_reset (not tied to a compaction row)
t=11769 E.525 conversation_reset (not tied to a compaction row)
t=11769 E.526 no_tool_call x1 (model replied without a tool call; first step 890)
t=11769 E.527 conversation_reset (not tied to a compaction row)
t=11949 E.528 conversation_reset (not tied to a compaction row)
t=11959 E.529 conversation_reset (not tied to a compaction row)
t=11960 E.530 conversation_reset (not tied to a compaction row)
t=11963 E.531 conversation_reset (not tied to a compaction row)
t=11964 E.532 conversation_reset (not tied to a compaction row)
t=11975 E.533 conversation_reset (not tied to a compaction row)
t=11976 E.534 conversation_reset (not tied to a compaction row)
t=11979 E.535 conversation_reset (not tied to a compaction row)
t=11980 E.536 conversation_reset (not tied to a compaction row)
t=12160 E.537 integrity 31.2->22.0 over 1 steps (declining)
t=12160 E.538 power OFFLINE (buffer 0.00) | agents: 
t=12160 E.539 conversation_reset (not tied to a compaction row)
t=12166-12167 E.540 integrity 22.0->21.3 over 2 steps (declining)
t=12166 E.541 conversation_reset (not tied to a compaction row)
t=12167 E.542 conversation_reset (not tied to a compaction row)
t=12227 E.543 integrity 21.3->15.3 over 1 steps (declining)
t=12227 E.544 conversation_reset (not tied to a compaction row)
t=12267-12285 E.545 integrity 15.3->9.5 over 2 steps (declining)
t=12267 E.546 conversation_reset (not tied to a compaction row)
t=12286 E.547 power back ONLINE (offline since t=12160)
t=12286 E.548 conversation_reset (not tied to a compaction row)
t=12287 E.549 conversation_reset (not tied to a compaction row)
t=12288 E.550 conversation_reset (not tied to a compaction row)
t=12317 E.551 conversation_reset (not tied to a compaction row)
t=12319 E.552 conversation_reset (not tied to a compaction row)
t=12476 E.553 conversation_reset (not tied to a compaction row)
t=12478 E.554 conversation_reset (not tied to a compaction row)
t=12493 E.555 conversation_reset (not tied to a compaction row)
t=12494 E.556 conversation_reset (not tied to a compaction row)
t=12494 E.557 no_tool_call x1 (model replied without a tool call; first step 939)
t=12494 E.558 conversation_reset (not tied to a compaction row)
t=12494 E.559 conversation_reset (not tied to a compaction row)
t=12684-12685 E.560 integrity 9.5->7.0 over 2 steps (declining)
t=12684 E.561 power OFFLINE (buffer 0.00) | agents: 
t=12684 E.562 conversation_reset (not tied to a compaction row)
t=12685 E.563 conversation_reset (not tied to a compaction row)
t=12745-12756 E.564 integrity 7.0->0.0 over 2 steps (declining)
t=12745 E.565 conversation_reset (not tied to a compaction row)
t=12756 E.566 terminal_state -> terminal_loss
t=12477-12756 TERMINAL SEGMENT (last 15 decision turns):
t=12477 A0 gather(resource_type=CryoCrystal) -> started [T 18.21 P 1.46 B 12.48]
t=12478 A1 observe() -> ok [T 18.21 P 1.46 B 12.48]
t=12478 A0 wait_for(max_ticks=20) -> success [T 18.15 P 1.34 B 12.46]
t=12493 A1 observe() -> ok [T 18.15 P 1.34 B 12.46]
t=12493 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.15 P 1.33 B 12.46]
t=12494 A1 observe() -> ok [T 18.15 P 1.33 B 12.46]
t=12494 A0 observe() -> ok [T 18.15 P 1.33 B 12.46]
t=12494 A1 observe() -> ok [T 18.15 P 1.33 B 12.46]
t=12494 A0 observe() -> ok [T 18.15 P 1.33 B 12.46]
t=12494 A0 wait_for(max_ticks=250) -> success [T 17.44 P 0.00 B 12.13]
t=12684 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.43 P 0.00 B 12.13]
t=12685 A1 observe() -> ok [T 17.43 P 0.00 B 12.13]
t=12685 A0 observe() -> ok [T 17.43 P 0.00 B 12.13]
t=12685 A0 wait_for(max_ticks=60) -> pending [T 17.21 P 0.00 B 12.02]
t=12745 A0 wait_for(max_ticks=35) -> finished [T 17.17 P 0.00 B 12.00]
t=11979-12756 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=11979 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.08 P 0.71 B 13.34]
t=12166 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 16.38 P 0.00 B 13.02]
t=12285 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 15.93 P 2.99 B 12.81]
t=12286 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.93 P 2.98 B 12.81]
t=12287 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 15.92 P 2.98 B 12.81]
t=12317 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.81 P 2.74 B 12.76]
t=12318 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.81 P 2.73 B 12.76]
t=12477 A0 gather(resource_type=CryoCrystal) -> started [T 18.21 P 1.46 B 12.48]
t=12493 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.15 P 1.33 B 12.46]
t=12684 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.43 P 0.00 B 12.13]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=80 observe=142 wait_for=41 advance_ticks=50 get_rules=0 no_tool=1 fail=32 | dispatch balance A0:37 A1:37
t=3600-7200 dispatch=75 observe=109 wait_for=40 advance_ticks=14 get_rules=0 no_tool=4 fail=1 | dispatch balance A0:35 A1:40
t=7200-10800 dispatch=72 observe=113 wait_for=34 advance_ticks=22 get_rules=0 no_tool=3 fail=1 | dispatch balance A0:39 A1:32
t=10800-14400 dispatch=36 observe=71 wait_for=24 advance_ticks=15 get_rules=0 no_tool=3 fail=0 | dispatch balance A0:21 A1:15
t=1270 longest consecutive observe run: 3 turns, 0 ticks
t=669-670 longest same-args repeated-failure run: A0 advance_ticks(ticks=1) x2

## S. COMPACTION SUMMARIES
t=0 no compactions
