## H. HEADER
t=0-11256 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s3_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=3
t=0-11256 outcome=loss survival=11256/18000 realized_gap=51.71 cv=1.28 turns: decision=739 dispatch=218 dispatch_all=218 observe=345 clock=176 get_rules=0 no_tool=9 fail=0
t=0-11256 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=11.145 censored=None infra_excluded=False
t=0-11256 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-11256 digest_version=1.1 est_tokens=9983 compressed=X step list moved to sidecar; C bins 10% -> 20% warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1758 10% T=20.4/100 P=13.9/100 B=23.0/100 I=100.0
t=3500 20% T=18.9/100 P=9.0/100 B=22.0/100 I=100.0
t=5244 30% T=20.3/100 P=4.1/100 B=21.0/100 I=100.0
t=7156 40% T=15.2/100 P=3.8/100 B=21.7/100 I=100.0
t=8997 50% T=17.3/100 P=0.0/100(OFF) B=18.5/100 I=75.8
t=10783 60% T=18.6/100 P=3.0/100 B=15.4/100 I=9.9
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3003 power first < 10% of max (9.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=8384-8504 power OFFLINE 120t | at onset: 
t=8931-9052 power OFFLINE 121t | at onset: 
t=9545-9666 power OFFLINE 121t | at onset: 
t=10143-10264 power OFFLINE 121t | at onset: 
t=10653-10782 power OFFLINE 129t | at onset: 
t=11223-11256 power OFFLINE until death/horizon | at onset: 
t=8384 integrity first < 100 (99.60)
t=11256 integrity floor 0.00
t=11256 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-456 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->20.3] | idle 245t in 2 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=457-826 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.9->20.9] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=827-1455 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 295t in 2 spans (long: t=1154-1423) | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=1456-1885 A0.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.9->15.9] | idle 190t in 1 spans | turns: 5 dispatch, 14 observe, 5 clock, 0 fail
t=1886-2476 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.7->22.7] | idle 272t in 1 spans (long: t=2172-2444) | turns: 5 dispatch, 12 observe, 5 clock, 0 fail
t=2477-3228 A0.C6 Z0>Z2>Z3 ?t | RETARGET t=2603>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.2->11.2] | idle 385t in 2 spans | turns: 6 dispatch, 13 observe, 5 clock, 0 fail
t=3229-3657 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.8->10.8] | idle 189t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3658-4067 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.8->18.7] | idle 200t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4068-4655 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.5->19.5] | idle 269t in 1 spans (long: t=4354-4623) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=4656-5243 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->20.3] | idle 269t in 1 spans (long: t=4942-5211) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=5244-5690 A0.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.5->6.5] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=5691-6119 A0.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.1->6.1] | idle 189t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=6120-6549 A0.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.6->5.6] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=6550-6979 A0.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.2->5.2] | idle 190t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=6980-7348 A0.C15 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.4->16.4] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=7349-7987 A0.C16 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.2->17.2] | idle 320t in 2 spans (long: t=7635-7904) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=7988-8385 A0.C17 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.7->17.7] | idle 188t in 2 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=8386-8755 A0.C18 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.2->18.2] | idle 160t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=8756-9355 A0.C19 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.9->18.9] | idle 269t in 1 spans (long: t=9053-9322) | turns: 5 dispatch, 9 observe, 2 clock, 0 fail
t=9356-10144 A0.C20 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.6->19.6] | idle 470t in 3 spans (long: t=9683-9951) | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=10145-10663 A0.C21 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->19.0] | idle 295t in 2 spans | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=10664-11256 A0.C22 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->18.6] | idle 160t in 1 spans | turns: 5 dispatch, 15 observe, 4 clock, 0 fail
t=0-11256 A0 SUMMARY cycles=22 slots/trip={1: 22} lane_mix={'thermal': 15, 'power': 7} mean_cycle=511t idle=5255t (46.7% of survival; threshold 25t of loop 500t) turns={'observe': 183, 'move_to': 45, 'wait_for': 67, 'gather': 22, 'advance_ticks': 21, 'process': 22, 'deposit': 22}
t=3-723 A1.C1 Z0>Z1 ?t | gather x2 XenofloraSamplex2 xeno | >Z0 ?t | process x2 | deposit x2 biofilter [B 18.8->22.8] | idle 354t in 2 spans (long: t=390-659) | turns: 8 dispatch, 11 observe, 5 clock, 0 fail
t=724-1154 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.8->18.8] | idle 190t in 1 spans | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=1155-1757 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 21.0->23.0] | idle 268t in 1 spans (long: t=1457-1725) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=1758-2129 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->21.0] | idle 159t in 1 spans | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=2130-2601 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.2->13.2] | idle 232t in 2 spans | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=2602-3229 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 20.4->22.4] | idle 307t in 1 spans (long: t=2887-3194) | turns: 5 dispatch, 11 observe, 6 clock, 0 fail
t=3230-4037 A1.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 21.0->23.0] | idle 489t in 3 spans (long: t=3627-3896) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=4038-4467 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.3->7.3] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=4468-4906 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 3.8->6.8] | idle 200t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4907-5452 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.4->5.4] | idle 305t in 2 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=5453-6040 A1.C11 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.6->21.6] | idle 269t in 1 spans (long: t=5739-6008) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=6041-6410 A1.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->18.0] | idle 160t in 1 spans | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=6411-7043 A1.C13 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.9->21.9] | idle 314t in 2 spans (long: t=6742-7011) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=7044-7556 A1.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.6->3.6] | idle 273t in 2 spans | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=7557-7986 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.2->3.2] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=7987-8504 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 11 observe, 6 clock, 0 fail
t=8505-9053 A1.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 278t in 3 spans | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=9054-9667 A1.C18 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 328t in 3 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=9668-10264 A1.C19 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 322t in 3 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=10265-10782 A1.C20 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=10783-11256 A1.C21 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 218t in 2 spans | turns: 4 dispatch, 10 observe, 2 clock, 0 fail
t=0-11256 A1 SUMMARY cycles=21 slots/trip={1: 20, 2: 1} lane_mix={'biofilter': 7, 'power': 13, 'thermal': 2} mean_cycle=535t idle=5542t (49.2% of survival; threshold 25t of loop 500t) turns={'observe': 162, 'move_to': 42, 'wait_for': 66, 'gather': 22, 'advance_ticks': 22, 'process': 22, 'deposit': 21}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 211/218 dispatch turns (basis action already ended: 129; arrival bets while basis showed en route: 82; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=263 E.5 conversation_reset (not tied to a compaction row)
t=264 E.6 conversation_reset (not tied to a compaction row)
t=273 E.7 conversation_reset (not tied to a compaction row)
t=288 E.8 conversation_reset (not tied to a compaction row)
t=289 E.9 conversation_reset (not tied to a compaction row)
t=389 E.10 conversation_reset (not tied to a compaction row)
t=390 E.11 conversation_reset (not tied to a compaction row)
t=424 E.12 conversation_reset (not tied to a compaction row)
t=425 E.13 conversation_reset (not tied to a compaction row)
t=455 E.14 conversation_reset (not tied to a compaction row)
t=456 E.15 conversation_reset (not tied to a compaction row)
t=457 E.16 conversation_reset (not tied to a compaction row)
t=617 E.17 conversation_reset (not tied to a compaction row)
t=618 E.18 conversation_reset (not tied to a compaction row)
t=633 E.19 conversation_reset (not tied to a compaction row)
t=634 E.20 conversation_reset (not tied to a compaction row)
t=659 E.21 conversation_reset (not tied to a compaction row)
t=690 E.22 conversation_reset (not tied to a compaction row)
t=692 E.23 conversation_reset (not tied to a compaction row)
t=722 E.24 conversation_reset (not tied to a compaction row)
t=723 E.25 conversation_reset (not tied to a compaction row)
t=724 E.26 conversation_reset (not tied to a compaction row)
t=794 E.27 conversation_reset (not tied to a compaction row)
t=795 E.28 conversation_reset (not tied to a compaction row)
t=826 E.29 conversation_reset (not tied to a compaction row)
t=914 E.30 conversation_reset (not tied to a compaction row)
t=915 E.31 conversation_reset (not tied to a compaction row)
t=931 E.32 conversation_reset (not tied to a compaction row)
t=1121 E.33 conversation_reset (not tied to a compaction row)
t=1122 E.34 conversation_reset (not tied to a compaction row)
t=1152 E.35 conversation_reset (not tied to a compaction row)
t=1153 E.36 conversation_reset (not tied to a compaction row)
t=1154 E.37 conversation_reset (not tied to a compaction row)
t=1155 E.38 conversation_reset (not tied to a compaction row)
t=1423 E.39 conversation_reset (not tied to a compaction row)
t=1424 E.40 conversation_reset (not tied to a compaction row)
t=1425 E.41 conversation_reset (not tied to a compaction row)
t=1455 E.42 conversation_reset (not tied to a compaction row)
t=1456 E.43 conversation_reset (not tied to a compaction row)
t=1457 E.44 conversation_reset (not tied to a compaction row)
t=1642 E.45 conversation_reset (not tied to a compaction row)
t=1646 E.46 conversation_reset (not tied to a compaction row)
t=1647 E.47 conversation_reset (not tied to a compaction row)
t=1662 E.48 conversation_reset (not tied to a compaction row)
t=1663 E.49 conversation_reset (not tied to a compaction row)
t=1723 E.50 conversation_reset (not tied to a compaction row)
t=1724 E.51 conversation_reset (not tied to a compaction row)
t=1725 E.52 conversation_reset (not tied to a compaction row)
t=1726 E.53 conversation_reset (not tied to a compaction row)
t=1726 E.54 no_tool_call x1 (model replied without a tool call; first step 105)
t=1726 E.55 conversation_reset (not tied to a compaction row)
t=1726 E.56 conversation_reset (not tied to a compaction row)
t=1756 E.57 conversation_reset (not tied to a compaction row)
t=1757 E.58 conversation_reset (not tied to a compaction row)
t=1758 E.59 conversation_reset (not tied to a compaction row)
t=1853 E.60 conversation_reset (not tied to a compaction row)
t=1854 E.61 conversation_reset (not tied to a compaction row)
t=1884 E.62 conversation_reset (not tied to a compaction row)
t=1885 E.63 conversation_reset (not tied to a compaction row)
t=1885 E.64 no_tool_call x1 (model replied without a tool call; first step 123)
t=1885 E.65 conversation_reset (not tied to a compaction row)
t=1885 E.66 conversation_reset (not tied to a compaction row)
t=1886 E.67 conversation_reset (not tied to a compaction row)
t=1921 E.68 conversation_reset (not tied to a compaction row)
t=1922 E.69 conversation_reset (not tied to a compaction row)
t=1937 E.70 conversation_reset (not tied to a compaction row)
t=1938 E.71 conversation_reset (not tied to a compaction row)
t=2097 E.72 conversation_reset (not tied to a compaction row)
t=2098 E.73 conversation_reset (not tied to a compaction row)
t=2128 E.74 conversation_reset (not tied to a compaction row)
t=2129 E.75 conversation_reset (not tied to a compaction row)
t=2130 E.76 conversation_reset (not tied to a compaction row)
t=2155 E.77 conversation_reset (not tied to a compaction row)
t=2171 E.78 conversation_reset (not tied to a compaction row)
t=2172 E.79 conversation_reset (not tied to a compaction row)
t=2172 E.80 no_tool_call x1 (model replied without a tool call; first step 153)
t=2172 E.81 conversation_reset (not tied to a compaction row)
t=2172 E.82 conversation_reset (not tied to a compaction row)
t=2362 E.83 conversation_reset (not tied to a compaction row)
t=2363 E.84 conversation_reset (not tied to a compaction row)
t=2378 E.85 conversation_reset (not tied to a compaction row)
t=2379 E.86 conversation_reset (not tied to a compaction row)
t=2444 E.87 conversation_reset (not tied to a compaction row)
t=2445 E.88 conversation_reset (not tied to a compaction row)
t=2475 E.89 conversation_reset (not tied to a compaction row)
t=2476 E.90 conversation_reset (not tied to a compaction row)
t=2477 E.91 conversation_reset (not tied to a compaction row)
t=2569 E.92 conversation_reset (not tied to a compaction row)
t=2570 E.93 conversation_reset (not tied to a compaction row)
t=2600 E.94 conversation_reset (not tied to a compaction row)
t=2602 E.95 conversation_reset (not tied to a compaction row)
t=2602 E.96 INTERRUPT A0 move_to retargeted while moving (est arrival t=2637)
t=2603 E.97 conversation_reset (not tied to a compaction row)
t=2603 E.98 no_tool_call x1 (model replied without a tool call; first step 184)
t=2603 E.99 conversation_reset (not tied to a compaction row)
t=2643 E.100 conversation_reset (not tied to a compaction row)
t=2823 E.101 conversation_reset (not tied to a compaction row)
t=2863 E.102 conversation_reset (not tied to a compaction row)
t=2870 E.103 conversation_reset (not tied to a compaction row)
t=2871 E.104 conversation_reset (not tied to a compaction row)
t=2885 E.105 conversation_reset (not tied to a compaction row)
t=2886 E.106 conversation_reset (not tied to a compaction row)
t=2887 E.107 conversation_reset (not tied to a compaction row)
t=2987 E.108 conversation_reset (not tied to a compaction row)
t=2988 E.109 conversation_reset (not tied to a compaction row)
t=3003 E.110 conversation_reset (not tied to a compaction row)
t=3004 E.111 conversation_reset (not tied to a compaction row)
t=3154 E.112 conversation_reset (not tied to a compaction row)
t=3194 E.113 conversation_reset (not tied to a compaction row)
t=3195 E.114 conversation_reset (not tied to a compaction row)
t=3196 E.115 conversation_reset (not tied to a compaction row)
t=3226 E.116 conversation_reset (not tied to a compaction row)
t=3227 E.117 conversation_reset (not tied to a compaction row)
t=3228 E.118 conversation_reset (not tied to a compaction row)
t=3229 E.119 conversation_reset (not tied to a compaction row)
t=3230 E.120 conversation_reset (not tied to a compaction row)
t=3420 E.121 conversation_reset (not tied to a compaction row)
t=3435 E.122 conversation_reset (not tied to a compaction row)
t=3436 E.123 conversation_reset (not tied to a compaction row)
t=3499 E.124 conversation_reset (not tied to a compaction row)
t=3500 E.125 conversation_reset (not tied to a compaction row)
t=3625 E.126 conversation_reset (not tied to a compaction row)
t=3626 E.127 conversation_reset (not tied to a compaction row)
t=3627 E.128 conversation_reset (not tied to a compaction row)
t=3656 E.129 conversation_reset (not tied to a compaction row)
t=3657 E.130 conversation_reset (not tied to a compaction row)
t=3658 E.131 conversation_reset (not tied to a compaction row)
t=3858 E.132 conversation_reset (not tied to a compaction row)
t=3859 E.133 conversation_reset (not tied to a compaction row)
t=3874 E.134 conversation_reset (not tied to a compaction row)
t=3875 E.135 conversation_reset (not tied to a compaction row)
t=3894 E.136 conversation_reset (not tied to a compaction row)
t=3896 E.137 conversation_reset (not tied to a compaction row)
t=3897 E.138 conversation_reset (not tied to a compaction row)
t=4035 E.139 conversation_reset (not tied to a compaction row)
t=4036 E.140 conversation_reset (not tied to a compaction row)
t=4038 E.141 conversation_reset (not tied to a compaction row)
t=4066 E.142 conversation_reset (not tied to a compaction row)
t=4067 E.143 conversation_reset (not tied to a compaction row)
t=4068 E.144 conversation_reset (not tied to a compaction row)
t=4228 E.145 conversation_reset (not tied to a compaction row)
t=4229 E.146 conversation_reset (not tied to a compaction row)
t=4244 E.147 conversation_reset (not tied to a compaction row)
t=4245 E.148 conversation_reset (not tied to a compaction row)
t=4337 E.149 conversation_reset (not tied to a compaction row)
t=4338 E.150 conversation_reset (not tied to a compaction row)
t=4354 E.151 conversation_reset (not tied to a compaction row)
t=4435 E.152 conversation_reset (not tied to a compaction row)
t=4436 E.153 conversation_reset (not tied to a compaction row)
t=4466 E.154 conversation_reset (not tied to a compaction row)
t=4467 E.155 conversation_reset (not tied to a compaction row)
t=4468 E.156 conversation_reset (not tied to a compaction row)
t=4618 E.157 conversation_reset (not tied to a compaction row)
t=4623 E.158 conversation_reset (not tied to a compaction row)
t=4654 E.159 conversation_reset (not tied to a compaction row)
t=4655 E.160 conversation_reset (not tied to a compaction row)
t=4656 E.161 conversation_reset (not tied to a compaction row)
t=4657 E.162 conversation_reset (not tied to a compaction row)
t=4673 E.163 conversation_reset (not tied to a compaction row)
t=4674 E.164 conversation_reset (not tied to a compaction row)
t=4875 E.165 conversation_reset (not tied to a compaction row)
t=4905 E.166 conversation_reset (not tied to a compaction row)
t=4906 E.167 conversation_reset (not tied to a compaction row)
t=4907 E.168 conversation_reset (not tied to a compaction row)
t=4925 E.169 conversation_reset (not tied to a compaction row)
t=4926 E.170 conversation_reset (not tied to a compaction row)
t=4942 E.171 conversation_reset (not tied to a compaction row)
t=5212 E.172 conversation_reset (not tied to a compaction row)
t=5213 E.173 conversation_reset (not tied to a compaction row)
t=5229 E.174 conversation_reset (not tied to a compaction row)
t=5242 E.175 conversation_reset (not tied to a compaction row)
t=5244 E.176 conversation_reset (not tied to a compaction row)
t=5419 E.177 conversation_reset (not tied to a compaction row)
t=5420 E.178 conversation_reset (not tied to a compaction row)
t=5451 E.179 conversation_reset (not tied to a compaction row)
t=5452 E.180 conversation_reset (not tied to a compaction row)
t=5453 E.181 conversation_reset (not tied to a compaction row)
t=5467 E.182 conversation_reset (not tied to a compaction row)
t=5468 E.183 conversation_reset (not tied to a compaction row)
t=5658 E.184 conversation_reset (not tied to a compaction row)
t=5659 E.185 conversation_reset (not tied to a compaction row)
t=5689 E.186 conversation_reset (not tied to a compaction row)
t=5690 E.187 conversation_reset (not tied to a compaction row)
t=5722 E.188 conversation_reset (not tied to a compaction row)
t=5723 E.189 conversation_reset (not tied to a compaction row)
t=5739 E.190 conversation_reset (not tied to a compaction row)
t=5881 E.191 conversation_reset (not tied to a compaction row)
t=5882 E.192 conversation_reset (not tied to a compaction row)
t=5897 E.193 conversation_reset (not tied to a compaction row)
t=5898 E.194 conversation_reset (not tied to a compaction row)
t=6008 E.195 conversation_reset (not tied to a compaction row)
t=6009 E.196 conversation_reset (not tied to a compaction row)
t=6039 E.197 conversation_reset (not tied to a compaction row)
t=6040 E.198 conversation_reset (not tied to a compaction row)
t=6041 E.199 conversation_reset (not tied to a compaction row)
t=6087 E.200 conversation_reset (not tied to a compaction row)
t=6118 E.201 conversation_reset (not tied to a compaction row)
t=6119 E.202 no_tool_call x1 (model replied without a tool call; first step 391)
t=6119 E.203 conversation_reset (not tied to a compaction row)
t=6119 E.204 conversation_reset (not tied to a compaction row)
t=6120 E.205 conversation_reset (not tied to a compaction row)
t=6201 E.206 conversation_reset (not tied to a compaction row)
t=6202 E.207 conversation_reset (not tied to a compaction row)
t=6217 E.208 conversation_reset (not tied to a compaction row)
t=6218 E.209 conversation_reset (not tied to a compaction row)
t=6310 E.210 conversation_reset (not tied to a compaction row)
t=6311 E.211 conversation_reset (not tied to a compaction row)
t=6326 E.212 conversation_reset (not tied to a compaction row)
t=6327 E.213 conversation_reset (not tied to a compaction row)
t=6378 E.214 conversation_reset (not tied to a compaction row)
t=6379 E.215 conversation_reset (not tied to a compaction row)
t=6409 E.216 conversation_reset (not tied to a compaction row)
t=6410 E.217 conversation_reset (not tied to a compaction row)
t=6411 E.218 conversation_reset (not tied to a compaction row)
t=6517 E.219 conversation_reset (not tied to a compaction row)
t=6518 E.220 conversation_reset (not tied to a compaction row)
t=6548 E.221 conversation_reset (not tied to a compaction row)
t=6549 E.222 conversation_reset (not tied to a compaction row)
t=6550 E.223 conversation_reset (not tied to a compaction row)
t=6678 E.224 conversation_reset (not tied to a compaction row)
t=6680 E.225 conversation_reset (not tied to a compaction row)
t=6681 E.226 conversation_reset (not tied to a compaction row)
t=6740 E.227 conversation_reset (not tied to a compaction row)
t=6741 E.228 conversation_reset (not tied to a compaction row)
t=6742 E.229 conversation_reset (not tied to a compaction row)
t=6756 E.230 conversation_reset (not tied to a compaction row)
t=6757 E.231 conversation_reset (not tied to a compaction row)
t=6947 E.232 conversation_reset (not tied to a compaction row)
t=6948 E.233 conversation_reset (not tied to a compaction row)
t=6978 E.234 conversation_reset (not tied to a compaction row)
t=6979 E.235 conversation_reset (not tied to a compaction row)
t=6980 E.236 conversation_reset (not tied to a compaction row)
t=7011 E.237 conversation_reset (not tied to a compaction row)
t=7012 E.238 conversation_reset (not tied to a compaction row)
t=7042 E.239 conversation_reset (not tied to a compaction row)
t=7043 E.240 conversation_reset (not tied to a compaction row)
t=7044 E.241 conversation_reset (not tied to a compaction row)
t=7139 E.242 conversation_reset (not tied to a compaction row)
t=7140 E.243 conversation_reset (not tied to a compaction row)
t=7155 E.244 conversation_reset (not tied to a compaction row)
t=7156 E.245 conversation_reset (not tied to a compaction row)
t=7316 E.246 conversation_reset (not tied to a compaction row)
t=7317 E.247 conversation_reset (not tied to a compaction row)
t=7318 E.248 conversation_reset (not tied to a compaction row)
t=7333 E.249 conversation_reset (not tied to a compaction row)
t=7334 E.250 conversation_reset (not tied to a compaction row)
t=7347 E.251 conversation_reset (not tied to a compaction row)
t=7348 E.252 conversation_reset (not tied to a compaction row)
t=7349 E.253 conversation_reset (not tied to a compaction row)
t=7524 E.254 conversation_reset (not tied to a compaction row)
t=7525 E.255 conversation_reset (not tied to a compaction row)
t=7556 E.256 conversation_reset (not tied to a compaction row)
t=7618 E.257 conversation_reset (not tied to a compaction row)
t=7619 E.258 conversation_reset (not tied to a compaction row)
t=7634 E.259 conversation_reset (not tied to a compaction row)
t=7635 E.260 conversation_reset (not tied to a compaction row)
t=7747 E.261 conversation_reset (not tied to a compaction row)
t=7748 E.262 conversation_reset (not tied to a compaction row)
t=7763 E.263 conversation_reset (not tied to a compaction row)
t=7764 E.264 conversation_reset (not tied to a compaction row)
t=7904 E.265 conversation_reset (not tied to a compaction row)
t=7935 E.266 conversation_reset (not tied to a compaction row)
t=7936 E.267 conversation_reset (not tied to a compaction row)
t=7954 E.268 conversation_reset (not tied to a compaction row)
t=7955 E.269 conversation_reset (not tied to a compaction row)
t=7986 E.270 conversation_reset (not tied to a compaction row)
t=7987 E.271 conversation_reset (not tied to a compaction row)
t=7987 E.272 A-1 move_to() -> invalid_json valid=false
t=7987 E.273 conversation_reset (not tied to a compaction row)
t=7987 E.274 conversation_reset (not tied to a compaction row)
t=7988 E.275 conversation_reset (not tied to a compaction row)
t=8148 E.276 conversation_reset (not tied to a compaction row)
t=8149 E.277 conversation_reset (not tied to a compaction row)
t=8164 E.278 conversation_reset (not tied to a compaction row)
t=8165 E.279 conversation_reset (not tied to a compaction row)
t=8177 E.280 conversation_reset (not tied to a compaction row)
t=8178 E.281 conversation_reset (not tied to a compaction row)
t=8193 E.282 conversation_reset (not tied to a compaction row)
t=8194 E.283 conversation_reset (not tied to a compaction row)
t=8325 E.284 conversation_reset (not tied to a compaction row)
t=8326 E.285 conversation_reset (not tied to a compaction row)
t=8356 E.286 conversation_reset (not tied to a compaction row)
t=8357 E.287 conversation_reset (not tied to a compaction row)
t=8384-8385 E.288 integrity 100.0->99.5 over 2 steps (declining)
t=8384 E.289 power OFFLINE (buffer 0.00) | agents: 
t=8384 E.290 conversation_reset (not tied to a compaction row)
t=8385 E.291 conversation_reset (not tied to a compaction row)
t=8386-8503 E.292 integrity 99.5->87.7 over 4 steps (declining)
t=8386 E.293 conversation_reset (not tied to a compaction row)
t=8501 E.294 conversation_reset (not tied to a compaction row)
t=8504 E.295 power back ONLINE (offline since t=8384)
t=8504 E.296 conversation_reset (not tied to a compaction row)
t=8505 E.297 conversation_reset (not tied to a compaction row)
t=8546 E.298 conversation_reset (not tied to a compaction row)
t=8547 E.299 conversation_reset (not tied to a compaction row)
t=8562 E.300 conversation_reset (not tied to a compaction row)
t=8563 E.301 conversation_reset (not tied to a compaction row)
t=8724 E.302 conversation_reset (not tied to a compaction row)
t=8725 E.303 conversation_reset (not tied to a compaction row)
t=8740 E.304 conversation_reset (not tied to a compaction row)
t=8741 E.305 conversation_reset (not tied to a compaction row)
t=8754 E.306 conversation_reset (not tied to a compaction row)
t=8755 E.307 conversation_reset (not tied to a compaction row)
t=8756 E.308 conversation_reset (not tied to a compaction row)
t=8931-8932 E.309 integrity 87.7->82.3 over 2 steps (declining)
t=8931 E.310 power OFFLINE (buffer 0.00) | agents: 
t=8931 E.311 conversation_reset (not tied to a compaction row)
t=8932 E.312 conversation_reset (not tied to a compaction row)
t=8997 E.313 integrity 82.3->75.8 over 1 steps (declining)
t=8997 E.314 conversation_reset (not tied to a compaction row)
t=9027 E.315 integrity 75.8->72.8 over 1 steps (declining)
t=9027 E.316 conversation_reset (not tied to a compaction row)
t=9028 E.317 integrity 72.8->72.7 over 1 steps (declining)
t=9028 E.318 conversation_reset (not tied to a compaction row)
t=9048-9051 E.319 integrity 72.7->70.4 over 2 steps (declining)
t=9048 E.320 conversation_reset (not tied to a compaction row)
t=9052 E.321 power back ONLINE (offline since t=8931)
t=9052 E.322 conversation_reset (not tied to a compaction row)
t=9053 E.323 conversation_reset (not tied to a compaction row)
t=9054 E.324 conversation_reset (not tied to a compaction row)
t=9322 E.325 conversation_reset (not tied to a compaction row)
t=9323 E.326 conversation_reset (not tied to a compaction row)
t=9324 E.327 conversation_reset (not tied to a compaction row)
t=9353 E.328 conversation_reset (not tied to a compaction row)
t=9354 E.329 conversation_reset (not tied to a compaction row)
t=9355 E.330 conversation_reset (not tied to a compaction row)
t=9356 E.331 conversation_reset (not tied to a compaction row)
t=9545-9546 E.332 integrity 70.4->58.4 over 2 steps (declining)
t=9545 E.333 power OFFLINE (buffer 0.00) | agents: 
t=9545 E.334 conversation_reset (not tied to a compaction row)
t=9546 E.335 conversation_reset (not tied to a compaction row)
t=9616-9665 E.336 integrity 58.4->46.5 over 2 steps (declining)
t=9616 E.337 conversation_reset (not tied to a compaction row)
t=9666 E.338 power back ONLINE (offline since t=9545)
t=9666 E.339 conversation_reset (not tied to a compaction row)
t=9667 E.340 conversation_reset (not tied to a compaction row)
t=9668 E.341 conversation_reset (not tied to a compaction row)
t=9682 E.342 conversation_reset (not tied to a compaction row)
t=9683 E.343 conversation_reset (not tied to a compaction row)
t=9863 E.344 conversation_reset (not tied to a compaction row)
t=9864 E.345 conversation_reset (not tied to a compaction row)
t=9951 E.346 conversation_reset (not tied to a compaction row)
t=9952 E.347 conversation_reset (not tied to a compaction row)
t=9953 E.348 conversation_reset (not tied to a compaction row)
t=9982 E.349 conversation_reset (not tied to a compaction row)
t=9983 E.350 conversation_reset (not tied to a compaction row)
t=9983 E.351 no_tool_call x1 (model replied without a tool call; first step 655)
t=9983 E.352 conversation_reset (not tied to a compaction row)
t=9983 E.353 conversation_reset (not tied to a compaction row)
t=10143 E.354 integrity 46.5->36.2 over 1 steps (declining)
t=10143 E.355 power OFFLINE (buffer 0.00) | agents: 
t=10143 E.356 conversation_reset (not tied to a compaction row)
t=10144 E.357 integrity 36.2->36.1 over 1 steps (declining)
t=10144 E.358 conversation_reset (not tied to a compaction row)
t=10145 E.359 integrity 36.1->36.0 over 1 steps (declining)
t=10145 E.360 conversation_reset (not tied to a compaction row)
t=10215 E.361 integrity 36.0->29.0 over 1 steps (declining)
t=10215 E.362 conversation_reset (not tied to a compaction row)
t=10245 E.363 integrity 29.0->26.0 over 1 steps (declining)
t=10245 E.364 conversation_reset (not tied to a compaction row)
t=10260-10263 E.365 integrity 26.0->24.2 over 2 steps (declining)
t=10260 E.366 conversation_reset (not tied to a compaction row)
t=10264 E.367 power back ONLINE (offline since t=10143)
t=10264 E.368 conversation_reset (not tied to a compaction row)
t=10265 E.369 conversation_reset (not tied to a compaction row)
t=10305 E.370 conversation_reset (not tied to a compaction row)
t=10306 E.371 conversation_reset (not tied to a compaction row)
t=10455 E.372 conversation_reset (not tied to a compaction row)
t=10456 E.373 conversation_reset (not tied to a compaction row)
t=10457 E.374 conversation_reset (not tied to a compaction row)
t=10471 E.375 conversation_reset (not tied to a compaction row)
t=10472 E.376 conversation_reset (not tied to a compaction row)
t=10617 E.377 conversation_reset (not tied to a compaction row)
t=10618 E.378 conversation_reset (not tied to a compaction row)
t=10653-10656 E.379 integrity 24.2->22.4 over 3 steps (declining)
t=10653 E.380 power OFFLINE (buffer 0.00) | agents: 
t=10653 E.381 conversation_reset (not tied to a compaction row)
t=10656 E.382 conversation_reset (not tied to a compaction row)
t=10662-10663 E.383 integrity 22.4->21.7 over 2 steps (declining)
t=10662 E.384 conversation_reset (not tied to a compaction row)
t=10663 E.385 conversation_reset (not tied to a compaction row)
t=10664 E.386 integrity 21.7->21.6 over 1 steps (declining)
t=10664 E.387 conversation_reset (not tied to a compaction row)
t=10734 E.388 integrity 21.6->14.6 over 1 steps (declining)
t=10734 E.389 conversation_reset (not tied to a compaction row)
t=10764-10781 E.390 integrity 14.6->9.9 over 2 steps (declining)
t=10764 E.391 conversation_reset (not tied to a compaction row)
t=10782 E.392 power back ONLINE (offline since t=10653)
t=10782 E.393 conversation_reset (not tied to a compaction row)
t=10823 E.394 conversation_reset (not tied to a compaction row)
t=10824 E.395 conversation_reset (not tied to a compaction row)
t=10839 E.396 conversation_reset (not tied to a compaction row)
t=10840 E.397 conversation_reset (not tied to a compaction row)
t=10840 E.398 no_tool_call x1 (model replied without a tool call; first step 717)
t=10840 E.399 conversation_reset (not tied to a compaction row)
t=10840 E.400 conversation_reset (not tied to a compaction row)
t=10840 E.401 no_tool_call x1 (model replied without a tool call; first step 721)
t=10840 E.402 conversation_reset (not tied to a compaction row)
t=10840 E.403 conversation_reset (not tied to a compaction row)
t=11000 E.404 conversation_reset (not tied to a compaction row)
t=11001 E.405 conversation_reset (not tied to a compaction row)
t=11002 E.406 conversation_reset (not tied to a compaction row)
t=11031 E.407 conversation_reset (not tied to a compaction row)
t=11032 E.408 conversation_reset (not tied to a compaction row)
t=11032 E.409 A-1 move_to() -> invalid_json valid=false
t=11032 E.410 conversation_reset (not tied to a compaction row)
t=11032 E.411 conversation_reset (not tied to a compaction row)
t=11033 E.412 conversation_reset (not tied to a compaction row)
t=11033 E.413 no_tool_call x1 (model replied without a tool call; first step 741)
t=11033 E.414 conversation_reset (not tied to a compaction row)
t=11033 E.415 conversation_reset (not tied to a compaction row)
t=11223 E.416 integrity 9.9->3.2 over 1 steps (declining)
t=11223 E.417 power OFFLINE (buffer 0.00) | agents: 
t=11223 E.418 conversation_reset (not tied to a compaction row)
t=11224 E.419 integrity 3.2->3.1 over 1 steps (declining)
t=11224 E.420 conversation_reset (not tied to a compaction row)
t=11256 E.421 integrity 3.1->0.0 over 1 steps (declining)
t=11256 E.422 terminal_state -> terminal_loss
t=11032-11256 TERMINAL SEGMENT (last 15 decision turns):
t=11032 A1 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11032 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11032 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11032 A1 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11032 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11032 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.63 P 0.99 B 14.98]
t=11033 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11033 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11033 A1 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11033 A0 observe() -> ok [T 18.63 P 0.99 B 14.98]
t=11033 A1 wait_for(max_ticks=250) -> success [T 17.92 P 0.00 B 14.65]
t=11223 A0 observe() -> ok [T 17.92 P 0.00 B 14.65]
t=11223 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.91 P 0.00 B 14.65]
t=11224 A0 observe() -> ok [T 17.91 P 0.00 B 14.65]
t=11224 A1 advance_ticks(ticks=59) -> finished [T 17.79 P 0.00 B 14.59]
t=10663-11256 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=10663 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.01 P 0.00 B 15.61]
t=10781 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.57 P 2.99 B 15.41]
t=10782 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.57 P 2.98 B 15.41]
t=10823 A0 gather(resource_type=GeothermalOre) -> started [T 18.41 P 2.66 B 15.34]
t=10839 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.35 P 2.53 B 15.31]
t=11000 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.75 P 1.24 B 15.03]
t=11001 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 17.74 P 1.23 B 15.03]
t=11031 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.63 P 0.99 B 14.98]
t=11032 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.63 P 0.99 B 14.98]
t=11223 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.91 P 0.00 B 14.65]

## C. CONTROLLER TURN USE
t=0-3600 dispatch=69 observe=111 wait_for=35 advance_ticks=21 get_rules=0 no_tool=4 fail=0 | dispatch balance A0:34 A1:35
t=3600-7200 dispatch=74 observe=106 wait_for=45 advance_ticks=12 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:40 A1:34
t=7200-10800 dispatch=69 observe=104 wait_for=49 advance_ticks=9 get_rules=0 no_tool=1 fail=1 | dispatch balance A0:33 A1:35
t=10800-14400 dispatch=8 observe=24 wait_for=4 advance_ticks=1 get_rules=0 no_tool=3 fail=1 | dispatch balance A0:4 A1:3
t=1726 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
