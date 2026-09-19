## H. HEADER
t=0-2086 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=204
t=0-2086 outcome=loss survival=2086/3500 realized_gap=17.74 cv=0.45 turns: decision=156 dispatch=113 dispatch_all=113 observe=40 clock=0 get_rules=0 no_tool=0 fail=3
t=0-2086 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=27/28/28/28 cost_usd=2.808 censored=False infra_excluded=False
t=0-2086 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2086 digest_version=1.1 est_tokens=6622 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=347 10% T=14.7/30 P=14.3/30 B=16.2/30 I=100.0
t=689 20% T=15.5/30 P=9.9/30 B=12.4/30 I=100.0
t=1041 30% T=7.0/30 P=5.0/30 B=14.5/30 I=100.0
t=1392 40% T=4.6/30 P=1.1/30 B=12.6/30 I=85.0
t=1740 50% T=2.5/30 P=0.6/30 B=8.8/30 I=55.7
t=1028 thermal first < 25% of max (7.33/30)
t=1210 thermal first < 10% of max (2.96/30)
t=756 power first < 25% of max (7.24/30)
t=1104 power first < 10% of max (2.55/30)
t=1868 biofilter first < 25% of max (7.38/30)
t=1854-1879 thermal OFFLINE 25t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=2010-2086 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=1171-1182 power OFFLINE 11t | at onset: A0 Z0 noop, A1 Z0 process:success
t=1259-1345 power OFFLINE 86t | at onset: A0 Z1 gather:started, A1 Z3 move
t=1429-1469 power OFFLINE 40t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1547-1679 power OFFLINE 132t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1908-2057 power OFFLINE 149t | at onset: A0 Z0 process:started, A1 Z3 move
t=1171 integrity first < 100 (99.55)
t=2086 integrity floor 0.00
t=2086 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=52-578 A0.C1 Z0>Z1 24t | gather x4 node7x4 ore 20u | >Z0 23t | process x4 | deposit x4 thermal [T 12.6->18.5] | idle 451t in 14 spans (long: t=67-101,t=181-229,t=269-320,t=339-395,t=412-473,t=497-562) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=579-1209 A0.C2 Z0>Z1 22t | gather x4 node8x4 xeno 20u | >Z0 26t | process x4 (1 stalls) | deposit x4 biofilter [B 10.7->15.5] | idle 554t in 15 spans (long: t=692-742,t=787-848,t=864-938,t=953-1027,t=1028-1053,t=1059-1130,t=1131-1158,t=1159-1209) | turns: 14 dispatch, 7 observe, 0 clock, 1 fail
t=1210-1496 A0.C3 Z0>Z1 25t | gather x1 node7 ore | >Z0 15t | process x1 | deposit x1 thermal [T 2.2->5.0] | idle 239t in 5 spans (long: t=1225-1258,t=1262-1307,t=1346-1376,t=1377-1496) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1497-2009 A0.C4 Z0>Z1 24t | gather x2 node7 node8 ore/xeno 5u | >Z0 26t | process x2 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 6.5->8.4] | idle 454t in 8 spans (long: t=1537-1605,t=1609-1806,t=1822-1853,t=1879-1907,t=1918-1960,t=1961-2009) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=2010-2086 A0.C5 Z0>Z1 26t | gather x1 node7 ore | >Z0 ?t | idle 51t in 2 spans (long: t=2025-2067) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2086 A0 SUMMARY cycles=5 slots/trip={1: 2, 2: 1, 4: 2} lane_mix={'thermal': 7, 'biofilter': 5} mean_cycle=406t idle=1749t (83.8% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 10, 'gather': 12, 'process': 12, 'deposit': 11}
t=41-535 A1.C1 Z0>Z3 11t | gather x4 node10x4 cryo 20u | >Z0 14t | process x4 | deposit x4 power [P 14.2->16.5] | idle 427t in 14 spans (long: t=79-112,t=171-199,t=211-252,t=258-287,t=304-359,t=377-434,t=460-521) | turns: 14 dispatch, 7 observe, 0 clock, 0 fail
t=536-997 A1.C2 Z0>Z3 13t | gather x4 node10x4 cryo 20u | >Z0 13t | process x3 | deposit x3 power [P 5.7->7.4] | idle 401t in 12 spans (long: t=547-587,t=591-627,t=678-713,t=725-755,t=761-803,t=832-884,t=908-979) | turns: 12 dispatch, 4 observe, 0 clock, 0 fail
t=998-1245 A1.C3 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 39t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 thermal [T 2.6->5.4] | idle 189t in 10 spans (long: t=1013-1040,t=1107-1144,t=1150-1181) | turns: 9 dispatch, 1 observe, 0 clock, 1 fail
t=1246-1356 A1.C4 Z0>Z3 13t | gather x1 node10 cryo 10u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 71t in 5 spans | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1357-1520 A1.C5 Z0>Z3 20t | gather x1 node10 cryo 10u | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 thermal [T 2.1->4.8] | idle 117t in 7 spans (long: t=1439-1468) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=1521-1894 A1.C6 Z0>Z3 13t | gather x3 node10x3 cryo 15u | >Z0 15t | process x5 | deposit x3 power [P 0.0->4.4] deposit x1 thermal [T 0.1->3.0] | idle 292t in 14 spans (long: t=1693-1721,t=1768-1793,t=1794-1894) | turns: 14 dispatch, 5 observe, 0 clock, 1 fail
t=1895-2086 A1.C7 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 111t in 7 spans (long: t=1937-1976) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=0-2086 A1 SUMMARY cycles=7 slots/trip={1: 2, 3: 2, 4: 3} lane_mix={'power': 17, 'thermal': 3} mean_cycle=291t idle=1608t (77.1% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 14, 'gather': 20, 'process': 18, 'deposit': 19}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=17 max=26 over 156 turns
t=0 E.2 STALE-basis dispatches: 48/116 dispatch turns (basis action already ended: 32; arrival bets while basis showed en route: 16; failed among stale: 2; basis age p50=25 max=200 ticks). Per-dispatch flags are in the step list.
t=1119 E.3 compaction #1 tokens_before=120663 summary=ok
t=1158 E.4 A0 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1131)
t=1171-1182 E.5 integrity 100.0->98.0 over 2 steps (declining)
t=1171 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 process:success
t=1171 E.7 n_offline 0->1
t=1182 E.8 power back ONLINE (offline since t=1171)
t=1182 E.9 n_offline 1->0
t=1222 E.10 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1193); STALE basis t=1193 showed process in flight, ended ~t=1198
t=1259-1345 E.11 integrity 98.0->85.0 over 7 steps (declining)
t=1259 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1259 E.13 n_offline 0->1
t=1345 E.14 power back ONLINE (offline since t=1259)
t=1345 E.15 n_offline 1->0
t=1429-1469 E.16 integrity 85.0->77.8 over 3 steps (declining)
t=1429 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1429 E.18 n_offline 0->1
t=1469 E.19 power back ONLINE (offline since t=1429)
t=1469 E.20 n_offline 1->0
t=1547-1679 E.21 integrity 77.8->57.7 over 11 steps (declining)
t=1547 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1547 E.23 n_offline 0->1
t=1634 E.24 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,ore5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1623); STALE basis t=1623 showed process in flight, ended ~t=1633
t=1679 E.25 power back ONLINE (offline since t=1547)
t=1679 E.26 n_offline 1->0
t=1722 E.27 integrity 57.7->55.7 over 1 steps (declining)
t=1854-1879 E.28 integrity 55.7->50.9 over 3 steps (declining)
t=1854 E.29 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1854 E.30 n_offline 0->1
t=1879 E.31 thermal back ONLINE (offline since t=1854)
t=1879 E.32 n_offline 1->0
t=1908-2086 E.33 integrity 50.9->0.0 over 16 steps (declining)
t=1908 E.34 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 move
t=1908 E.35 n_offline 0->1
t=2010 E.36 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=2010 E.37 n_offline 1->2
t=2057 E.38 power back ONLINE (offline since t=1908)
t=2057 E.39 n_offline 2->1
t=2090 E.40 terminal_state -> terminal_loss
t=1907-2086 TERMINAL SEGMENT (last 15 decision turns):
t=1907 A0 process(input_slot=1,station=0) -> started +12t [T 2.28 P 0.00 B 6.94]
t=1920 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=25) [T 1.97 P 0.00 B 6.79]
t=1933 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 1.66 P 0.00 B 6.65]
t=1949 A0 observe() -> ok +15t [T 1.30 P 0.00 B 6.48]
t=1960 A0 deposit(target=0,slot=0) -> success +11t [T 1.01 P 0.00 B 8.35]
t=1976 A1 gather(resource_node=10) -> started +15t STALE(ended,age=42) [T 0.62 P 0.00 B 8.17]
t=1985 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 0.41 P 0.00 B 8.08]
t=1998 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.10 P 0.00 B 7.93]
t=2009 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 0.00 B 7.81]
t=2022 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 7.67]
t=2036 A1 observe() -> ok +13t [T 0.00 P 0.00 B 7.52]
t=2044 A1 observe() -> ok +8t [T 0.00 P 0.00 B 7.43]
t=2056 A1 deposit(target=0,slot=0) -> success +12t [T 0.00 P 2.96 B 7.29]
t=2067 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=57) [T 0.00 P 2.53 B 7.17]
t=2080 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 2.02 B 7.03]
t=1933-2086 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1933 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 1.66 P 0.00 B 6.65]
t=1960 A0 deposit(target=0,slot=0) -> success +11t [T 1.01 P 0.00 B 8.35]
t=1976 A1 gather(resource_node=10) -> started +15t STALE(ended,age=42) [T 0.62 P 0.00 B 8.17]
t=1985 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 0.41 P 0.00 B 8.08]
t=1998 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.10 P 0.00 B 7.93]
t=2009 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 0.00 B 7.81]
t=2022 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 7.67]
t=2056 A1 deposit(target=0,slot=0) -> success +12t [T 0.00 P 2.96 B 7.29]
t=2067 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=57) [T 0.00 P 2.53 B 7.17]
t=2080 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 2.02 B 7.03]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=350-700 dispatch=20 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:10
t=700-1050 dispatch=16 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:9
t=1050-1400 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:14
t=1400-1750 dispatch=20 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:16
t=1750-2100 dispatch=19 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:11
t=13-22 longest consecutive observe run: 2 turns, 9 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1119 S.1 compaction #1 tokens_before=120663 checkpoint_tick=1104 summary=ok (2405 chars verbatim below)
t=1119 S.1 | We are at tick 1104. Objective is endurance (3500 ticks); all subsystems are still online, integrity 100, thaw levels remain 0.
t=1119 S.1 | 
t=1119 S.1 | Current base:
t=1119 S.1 | - Thermal 5.50/30 (critical, drains 0.024/tick)
t=1119 S.1 | - Power 2.55/30 (critical, drains 0.03936/tick)
t=1119 S.1 | - Biofilter 13.81/30 (low)
t=1119 S.1 | No failures yet. Must urgently process/deposit carried power and thermal materials.
t=1119 S.1 | 
t=1119 S.1 | Agent 0:
t=1119 S.1 | - In Z0, energy 100, clean.
t=1119 S.1 | - Inventory slot 0: FilterCompound x2 (quality .7), others empty.
t=1119 S.1 | - Last action successfully processed final xenoflora. Deposit its FilterCompound immediately (bio to ~15.8).
t=1119 S.1 | - Then idle / assist processing agent 1’s thermal ore as soon as agent 1 reaches Z0. Do not send A0 away until thermal/power safer.
t=1119 S.1 | 
t=1119 S.1 | Agent 1:
t=1119 S.1 | - Returning from Z1 to Z0 on R0 (roughly well into route; energy 61.6), clean.
t=1119 S.1 | - Inventory: slots 0–2 GeothermalOre x5 each, q=.7; slot3 CryoCrystal x5 q=.9.
t=1119 S.1 | - On arrival, process CryoCrystal slot3 first (FuelRod x3), deposit immediately to avert power expiry. Then process ore slots in parallel with A0 (each yields HeatCell x3) and deposit thermal immediately. Processing station 0 has two open slots, so both agents can process concurrently.
t=1119 S.1 | - Thermal buffer has enough runway for return + processing but is low. Power is more urgent and must receive crystal first.
t=1119 S.1 | 
t=1119 S.1 | Resource/map:
t=1119 S.1 | - Z1 adjacent to Z0, route R0 length 134 (~15 ticks); nodes: GeothermalOre node7 (currently ~62.9, q~.70) and Xenoflora node8 (~70.3, q~.70), always accessible.
t=1119 S.1 | - Z3 adjacent Z0, route R3 ~11 ticks; CryoCrystal node10 around 62.3, q~.9.
t=1119 S.1 | - Z2 ore node9 q~.5; avoid except emergency.
t=1119 S.1 | - Z4 crystals high stock q~.8, more distant.
t=1119 S.1 | - Z5 / Z6 gated at thaw .5, still unavailable.
t=1119 S.1 | - Recipes: ore 5*q.7 -> HeatCell x3; crystal 5*.9 -> FuelRod x3; xenoflora 5*.7 -> FilterCompound x2.
t=1119 S.1 | - We have run two complete cycles: first A0 thermal / A1 power, second A0 bio / A1 power. This left thermal dangerously neglected, then A1 was diverted to collect three ore loads plus one crystal.
t=1119 S.1 | 
t=1119 S.1 | Plan after stabilization:
t=1119 S.1 | 1. Deposit A0 FilterCompound.
t=1119 S.1 | 2. When A1 at base: process/deposit crystal to power first; both process/deposit ore to restore thermal above ~15.
t=1119 S.1 | 3. Resume balanced lanes: A1 crystals from Z3 for power, A0 split Z1 xenoflora and ore based on buffers; never let thermal/power approach 8 without dispatching replenishment.
t=1119 S.1 | 4. Bio buffer is currently adequate but should get next xenoflora batch after thermal is stable.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=22 A1 observe() -> ok +9t [T 19.47 P 24.13 B 19.76]
t=40 A1 move_to(target_zone=3) -> pending +18t [T 19.02 P 23.39 B 19.55]
t=51 A0 move_to(target_zone=1) -> pending +10t [T 18.75 P 22.95 B 19.43]
t=62 A1 observe() -> ok +10t [T 18.51 P 22.56 B 19.32]
t=75 A1 gather(resource_node=10) -> started +13t [T 18.18 P 22.01 B 19.16]
t=90 A0 observe() -> ok +14t [T 17.84 P 21.46 B 19.01]
t=101 A0 gather(resource_node=7) -> started +11t [T 17.55 P 20.99 B 18.87]
t=112 A1 gather(resource_node=10) -> started +10t STALE(ended,age=36) [T 17.29 P 20.55 B 18.75]
t=129 A0 gather(resource_node=7) -> started +16t STALE(ended,age=27) [T 16.88 P 19.88 B 18.56]
t=140 A1 gather(resource_node=10) -> started +10t STALE(ended,age=27) [T 16.62 P 19.45 B 18.44]
t=153 A0 gather(resource_node=7) -> started +12t STALE(ended,age=23) [T 16.30 P 18.94 B 18.30]
t=167 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 15.97 P 18.39 B 18.15]
t=177 A0 gather(resource_node=7) -> started +9t STALE(ended,age=23) [T 15.73 P 17.99 B 18.03]
t=191 A1 observe() -> ok +13t [T 15.42 P 17.48 B 17.89]
t=199 A1 move_to(target_zone=0) -> pending +8t [T 15.20 P 17.13 B 17.79]
t=214 A0 observe() -> ok +14t [T 14.86 P 16.58 B 17.64]
t=229 A0 move_to(target_zone=0) -> pending +15t [T 14.48 P 15.95 B 17.46]
t=242 A1 observe() -> ok +12t [T 14.19 P 15.47 B 17.33]
t=252 A1 process(input_slot=0,station=0) -> started +10t [T 13.93 P 15.04 B 17.21]
t=263 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=33) [T 13.66 P 14.61 B 17.09]
t=275 A1 observe() -> ok +11t [T 13.40 P 14.18 B 16.96]
t=287 A1 deposit(target=0,slot=0) -> success +12t [T 13.09 P 16.66 B 16.82]
t=298 A1 process(input_slot=1,station=0) -> started +10t [T 12.82 P 16.23 B 16.70]
t=310 A0 observe() -> ok +11t [T 12.56 P 15.80 B 16.58]
t=320 A0 deposit(target=0,slot=0) -> success +10t [T 15.30 P 15.37 B 16.46]
t=333 A0 process(input_slot=1,station=0) -> started +12t [T 14.98 P 14.85 B 16.31]
t=347 A1 observe() -> ok +13t [T 14.67 P 14.34 B 16.17]
t=359 A1 deposit(target=0,slot=0) -> success +12t [T 14.36 P 16.83 B 16.03]
t=371 A1 process(input_slot=2,station=0) -> started +11t [T 14.07 P 16.36 B 15.89]
t=384 A0 observe() -> ok +12t [T 13.78 P 15.89 B 15.76]
t=395 A0 deposit(target=0,slot=0) -> success +11t [T 16.50 P 15.41 B 15.63]
t=406 A0 process(input_slot=2,station=0) -> started +10t [T 16.23 P 14.98 B 15.51]
t=419 A1 observe() -> ok +12t [T 15.94 P 14.51 B 15.37]
t=434 A1 deposit(target=0,slot=0) -> success +15t [T 15.56 P 16.88 B 15.20]
t=454 A1 process(input_slot=3,station=0) -> started +19t [T 15.08 P 16.09 B 14.98]
t=463 A0 observe() -> ok +8t [T 14.89 P 15.78 B 14.89]
t=473 A0 deposit(target=0,slot=0) -> success +10t [T 17.62 P 15.34 B 14.77]
t=491 A0 process(input_slot=3,station=0) -> started +17t [T 17.19 P 14.63 B 14.57]
t=508 A1 observe() -> ok +16t [T 16.81 P 14.01 B 14.39]
t=521 A1 deposit(target=0,slot=0) -> success +13t [T 16.47 P 16.45 B 14.24]
t=535 A1 move_to(target_zone=3) -> pending +13t [T 16.14 P 15.90 B 14.08]
t=549 A0 observe() -> ok +13t [T 15.82 P 15.39 B 13.94]
t=562 A0 deposit(target=0,slot=0) -> success +13t [T 18.49 P 14.84 B 13.78]
t=578 A0 move_to(target_zone=1) -> pending +15t [T 18.10 P 14.21 B 13.61]
t=587 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=51) [T 17.89 P 13.86 B 13.51]
t=601 A0 observe() -> ok +13t [T 17.58 P 13.34 B 13.37]
t=615 A0 gather(resource_node=8) -> started +14t [T 17.22 P 12.75 B 13.20]
t=627 A1 gather(resource_node=10) -> started +11t STALE(ended,age=39) [T 16.93 P 12.28 B 13.07]
t=639 A0 gather(resource_node=8) -> started +11t STALE(ended,age=23) [T 16.64 P 11.81 B 12.93]
t=653 A1 gather(resource_node=10) -> started +13t STALE(ended,age=25) [T 16.30 P 11.26 B 12.78]
t=666 A0 gather(resource_node=8) -> started +12t STALE(ended,age=26) [T 15.99 P 10.75 B 12.64]
t=674 A1 gather(resource_node=10) -> started +7t STALE(ended,age=20) [T 15.80 P 10.43 B 12.55]
t=688 A0 gather(resource_node=8) -> started +13t STALE(ended,age=21) [T 15.46 P 9.88 B 12.39]
t=703 A1 observe() -> ok +14t [T 15.13 P 9.33 B 12.24]
t=713 A1 move_to(target_zone=0) -> pending +10t [T 14.86 P 8.90 B 12.12]
t=727 A0 observe() -> ok +13t [T 14.55 P 8.39 B 11.97]
t=742 A0 move_to(target_zone=0) -> pending +15t [T 14.17 P 7.76 B 11.80]
t=755 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=41) [T 13.86 P 7.24 B 11.65]
t=769 A0 observe() -> ok +13t [T 13.54 P 6.73 B 11.51]
t=781 A0 process(input_slot=0,station=0) -> started +12t [T 13.23 P 6.22 B 11.37]
t=795 A1 observe() -> ok +13t [T 12.92 P 5.71 B 11.22]
t=803 A1 deposit(target=0,slot=0) -> success +8t [T 12.70 P 8.35 B 11.12]
t=826 A1 process(input_slot=1,station=0) -> started +22t [T 12.15 P 7.45 B 10.87]
t=838 A0 observe() -> ok +11t [T 11.89 P 7.02 B 10.75]
t=848 A0 deposit(target=0,slot=0) -> success +10t [T 11.62 P 6.58 B 12.63]
t=858 A0 process(input_slot=1,station=0) -> started +9t [T 11.38 P 6.19 B 12.52]
t=868 A1 observe() -> ok +9t [T 11.17 P 5.84 B 12.42]
t=884 A1 deposit(target=0,slot=0) -> success +16t [T 10.76 P 8.17 B 12.23]
t=902 A1 process(input_slot=2,station=0) -> started +17t [T 10.33 P 7.46 B 12.03]
t=917 A0 observe() -> ok +14t [T 9.99 P 6.91 B 11.88]
t=938 A0 deposit(target=0,slot=0) -> success +21t [T 9.46 P 6.04 B 13.63]
t=947 A0 process(input_slot=2,station=0) -> started +8t [T 9.25 P 5.69 B 13.53]
t=961 A1 observe() -> ok +13t [T 8.94 P 5.17 B 13.39]
t=979 A1 deposit(target=0,slot=0) -> success +18t [T 8.48 P 7.43 B 13.18]
t=997 A1 move_to(target_zone=1) -> pending +17t [T 8.05 P 6.72 B 12.98]
t=1014 A0 observe() -> ok +16t [T 7.66 P 6.09 B 12.81]
t=1027 A0 deposit(target=0,slot=0) -> success +13t [T 7.33 P 5.54 B 14.65]
t=1040 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=42) [T 7.02 P 5.03 B 14.51]
t=1053 A0 process(input_slot=3,station=0) -> started +12t [T 6.70 P 4.51 B 14.36]
t=1067 A1 gather(resource_node=7) -> started +13t STALE(ended,age=26) [T 6.37 P 3.96 B 14.21]
t=1077 A1 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 6.13 P 3.57 B 14.10]
t=1091 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 5.79 P 3.02 B 13.94]
t=1104 A0 observe() -> ok +12t [T 5.50 P 2.55 B 13.81]
t=1130 A0 deposit(target=0,slot=0) -> success +11t [T 4.86 P 1.48 B 15.51]
t=1144 A1 process(input_slot=3,station=0) -> started +13t STALE(arrival_bet,age=52) [T 4.52 P 0.93 B 15.36]
t=1158 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +13t [T 4.18 P 0.38 B 15.20]
t=1171 A1 observe() -> ok +12t [T 3.90 P 0.00 B 15.07]
t=1181 A1 deposit(target=0,slot=3) -> success +10t [T 3.63 P 2.96 B 14.95]
t=1192 A1 process(input_slot=0,station=0) -> started +10t [T 3.37 P 2.53 B 14.83]
t=1209 A0 move_to(target_zone=1) -> pending +16t [T 2.96 P 1.86 B 14.64]
t=1222 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=29) [T 2.65 P 1.35 B 14.50]
t=1234 A1 deposit(target=0,slot=3) -> success +11t [T 5.36 P 0.87 B 14.37]
t=1245 A1 move_to(target_zone=3) -> pending +10t [T 5.10 P 0.44 B 14.24]
t=1258 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=48) [T 4.78 P 0.00 B 14.10]
t=1276 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=30) [T 4.35 P 0.00 B 13.90]
t=1296 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 3.87 P 0.00 B 13.68]
t=1307 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=48) [T 3.61 P 0.00 B 13.56]
t=1322 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=25) [T 3.25 P 0.00 B 13.39]
t=1335 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 2.94 P 0.00 B 13.25]
t=1344 A1 deposit(target=0,slot=3) -> success +8t STALE(ended,age=21) [T 2.72 P 2.96 B 13.15]
t=1356 A1 move_to(target_zone=3) -> pending +11t [T 2.43 P 2.49 B 13.02]
t=1366 A0 observe() -> ok +9t [T 2.22 P 2.13 B 12.92]
t=1376 A0 deposit(target=0,slot=1) -> success +10t [T 4.95 P 1.70 B 12.80]
t=1391 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=34) [T 4.59 P 1.11 B 12.63]
t=1405 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 4.26 P 0.56 B 12.48]
t=1418 A1 observe() -> ok +12t [T 3.97 P 0.09 B 12.35]
t=1428 A1 process(input_slot=0,station=0) -> started +10t [T 3.70 P 0.00 B 12.22]
t=1455 A1 observe() -> ok +26t [T 3.08 P 0.00 B 11.94]
t=1468 A1 deposit(target=0,slot=3) -> success +13t [T 2.74 P 2.96 B 11.78]
t=1482 A1 process(input_slot=1,station=0) -> started +13t [T 2.41 P 2.41 B 11.63]
t=1496 A0 move_to(target_zone=1) -> pending +13t [T 2.07 P 1.86 B 11.47]
t=1508 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 4.78 P 1.39 B 11.34]
t=1520 A1 move_to(target_zone=3) -> pending +11t [T 4.50 P 0.91 B 11.21]
t=1533 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=36) [T 4.18 P 0.40 B 11.07]
t=1546 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=25) [T 3.87 P 0.00 B 10.92]
t=1567 A1 gather(resource_node=10) -> started +20t STALE(ended,age=20) [T 3.37 P 0.00 B 10.69]
t=1581 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 3.03 P 0.00 B 10.54]
t=1590 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 2.82 P 0.00 B 10.44]
t=1605 A0 gather(resource_node=8) -> started +14t STALE(ended,age=71) [T 2.46 P 0.00 B 10.27]
t=1622 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 2.05 P 0.00 B 10.08]
t=1634 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 1.76 P 0.00 B 9.95]
t=1645 A1 process(input_slot=0,station=0) -> started +10t [T 1.50 P 0.00 B 9.83]
t=1657 A1 observe() -> ok +11t [T 1.23 P 0.00 B 9.71]
t=1670 A1 observe() -> ok +13t [T 0.92 P 0.00 B 9.56]
t=1678 A1 deposit(target=0,slot=0) -> success +8t [T 0.70 P 2.96 B 9.46]
t=1687 A1 process(input_slot=2,station=0) -> started +8t [T 0.49 P 2.61 B 9.36]
t=1703 A1 observe() -> ok +15t [T 0.13 P 2.02 B 9.20]
t=1721 A1 deposit(target=0,slot=0) -> success +18t [T 2.98 P 1.27 B 8.99]
t=1729 A1 process(input_slot=1,station=0) -> started +7t [T 2.78 P 0.95 B 8.90]
t=1740 A1 observe() -> ok +10t [T 2.54 P 0.56 B 8.79]
t=1752 A1 deposit(target=0,slot=0) -> success +12t [T 2.23 P 3.05 B 8.65]
t=1762 A1 process(input_slot=3,station=0) -> started +9t [T 1.99 P 2.65 B 8.54]
t=1775 A1 observe() -> ok +12t [T 1.70 P 2.18 B 8.40]
t=1793 A1 deposit(target=0,slot=0) -> success +18t [T 1.25 P 4.43 B 8.19]
t=1806 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=200) [T 0.94 P 3.92 B 8.05]
t=1833 A0 observe() -> ok +26t [T 0.31 P 2.90 B 7.76]
t=1853 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 2.07 B 7.53]
t=1868 A0 observe() -> ok +14t [T 0.00 P 1.52 B 7.38]
t=1878 A0 deposit(target=0,slot=2) -> success +10t [T 2.98 P 1.09 B 7.26]
t=1894 A1 move_to(target_zone=3) -> pending +15t [T 2.59 P 0.46 B 7.08]
t=1907 A0 process(input_slot=1,station=0) -> started +12t [T 2.28 P 0.00 B 6.94]
t=1920 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=25) [T 1.97 P 0.00 B 6.79]
t=1933 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 1.66 P 0.00 B 6.65]
t=1949 A0 observe() -> ok +15t [T 1.30 P 0.00 B 6.48]
t=1960 A0 deposit(target=0,slot=0) -> success +11t [T 1.01 P 0.00 B 8.35]
t=1976 A1 gather(resource_node=10) -> started +15t STALE(ended,age=42) [T 0.62 P 0.00 B 8.17]
t=1985 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 0.41 P 0.00 B 8.08]
t=1998 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.10 P 0.00 B 7.93]
t=2009 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 0.00 B 7.81]
t=2022 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 7.67]
t=2036 A1 observe() -> ok +13t [T 0.00 P 0.00 B 7.52]
t=2044 A1 observe() -> ok +8t [T 0.00 P 0.00 B 7.43]
t=2056 A1 deposit(target=0,slot=0) -> success +12t [T 0.00 P 2.96 B 7.29]
t=2067 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=57) [T 0.00 P 2.53 B 7.17]
t=2080 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 2.02 B 7.03]
