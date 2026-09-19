## H. HEADER
t=0-1997 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=202
t=0-1997 outcome=loss survival=1997/3500 realized_gap=16.94 cv=0.55 turns: decision=138 dispatch=115 dispatch_all=115 observe=22 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1997 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=27/27/27/27 cost_usd=2.344 censored=False infra_excluded=False
t=0-1997 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1997 digest_version=1.1 est_tokens=6403 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=343 10% T=20.8/30 P=20.5/30 B=16.2/30 I=100.0
t=692 20% T=15.4/30 P=9.8/30 B=20.4/30 I=100.0
t=1045 30% T=12.9/30 P=4.9/30 B=16.5/30 I=100.0
t=1397 40% T=4.5/30 P=3.0/30 B=12.6/30 I=88.7
t=1750 50% T=2.0/30 P=1.8/30 B=10.7/30 I=62.9
t=1274 thermal first < 25% of max (7.42/30)
t=1463 thermal first < 10% of max (2.89/30)
t=757 power first < 25% of max (7.20/30)
t=1170 power first < 10% of max (2.95/30)
t=1849-1970 thermal OFFLINE 121t | at onset: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1334-1397 power OFFLINE 63t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z0 process
t=1477-1536 power OFFLINE 59t | at onset: A0 Z0 move:success, A1 Z0 move
t=1614-1721 power OFFLINE 107t | at onset: A0 Z3 gather:started, A1 Z0 process
t=1797-1913 power OFFLINE 116t | at onset: A0 Z3 gather:started, A1 Z1 move
t=1997 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1334 integrity first < 100 (98.05)
t=1997 integrity floor 0.00
t=1997 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=38-383 A0.C1 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 17.3->22.6] | idle 277t in 15 spans (long: t=183-208,t=226-255,t=270-295) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=384-631 A0.C2 Z0>Z1 40t | gather x2 node8x2 xeno 5u | >Z0 24t | process x2 | deposit x2 biofilter [B 14.0->19.2] | idle 194t in 8 spans (long: t=399-441,t=579-617) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=632-883 A0.C3 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 19t | process x2 | deposit x2 power [P 5.9->9.7] | idle 206t in 8 spans (long: t=643-673,t=677-710,t=714-756,t=846-883) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=884-1101 A0.C4 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 15t | process x2 | deposit x2 power [P 3.0->6.2] | idle 172t in 8 spans (long: t=912-952,t=1050-1086) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1102-1281 A0.C5 Z0>Z3 14t | gather x1 node10 cryo | >Z0 21t | process x1 | deposit x1 power [P 2.2->4.7] | idle 145t in 5 spans (long: t=1160-1187,t=1202-1281) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1282-1410 A0.C6 Z0>Z3 21t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 89t in 5 spans (long: t=1370-1396) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1411-1587 A0.C7 Z0>Z3 13t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 137t in 5 spans (long: t=1436-1462,t=1504-1535,t=1536-1587) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1588-1735 A0.C8 Z0>Z3 13t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 108t in 5 spans (long: t=1617-1652,t=1686-1720) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1736-1997 A0.C9 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x1 power [P 0.0->3.0] | idle 206t in 6 spans (long: t=1747-1774,t=1800-1828,t=1874-1912,t=1913-1985) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=0-1997 A0 SUMMARY cycles=9 slots/trip={1: 4, 2: 4, 4: 1} lane_mix={'power': 14, 'biofilter': 2} mean_cycle=217t idle=1534t (76.8% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 18, 'gather': 16, 'process': 16, 'deposit': 16}
t=45-355 A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 22t | process x3 | deposit x3 thermal [T 14.7->21.1] | idle 242t in 12 spans (long: t=201-232,t=250-282,t=328-355) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=356-737 A1.C2 Z0>Z1 28t | gather x2 node8x2 xeno 10u | >Z0 24t | process x3 | deposit x2 biofilter [B 15.7->20.9] deposit x1 thermal [T 12.8->15.4] | idle 321t in 10 spans (long: t=371-396,t=400-456,t=460-508,t=551-587,t=610-645,t=665-691,t=692-737) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=738-994 A1.C3 Z0>Z1 19t | gather x2 node7x2 ore 5u | >Z0 21t | process x2 | deposit x2 thermal [T 10.2->14.8] | idle 203t in 8 spans (long: t=779-832,t=836-862,t=967-994) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=995-1350 A1.C4 Z0>Z1 20t | gather x2 node8x2 xeno 5u | >Z0 18t | process x1 | idle 310t in 5 spans (long: t=1010-1070,t=1074-1115,t=1119-1169,t=1185-1302,t=1308-1350) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1351-1761 A1.C5 Z0>Z1 18t | gather x2 node7x2 ore 10u | >Z0 26t | process x3 | deposit x2 thermal [T 0.4->4.7] deposit x1 biofilter [B 8.8->10.7] | idle 345t in 10 spans (long: t=1381-1423,t=1466-1547,t=1606-1637,t=1638-1664,t=1675-1749) | turns: 10 dispatch, 5 observe, 0 clock, 0 fail
t=1762-1997 A1.C6 Z0>Z1 35t | gather x1 node7 ore | >Z0 15t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 166t in 4 spans (long: t=1777-1808,t=1812-1848,t=1864-1941) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1997 A1 SUMMARY cycles=6 slots/trip={1: 1, 2: 4, 4: 1} lane_mix={'thermal': 9, 'biofilter': 4} mean_cycle=324t idle=1587t (79.5% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 12, 'gather': 13, 'process': 13, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=28 over 138 turns
t=0 E.2 STALE-basis dispatches: 70/116 dispatch turns (basis action already ended: 48; arrival bets while basis showed en route: 22; failed among stale: 1; basis age p50=30 max=132 ticks). Per-dispatch flags are in the step list.
t=255 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=221); STALE basis t=221 showed process in flight, ended ~t=226
t=1274 E.4 compaction #1 tokens_before=120619 summary=ok
t=1334-1397 E.5 integrity 100.0->88.7 over 7 steps (declining)
t=1334 E.6 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z0 process
t=1334 E.7 n_offline 0->1
t=1397 E.8 power back ONLINE (offline since t=1334)
t=1397 E.9 n_offline 1->0
t=1477-1536 E.10 integrity 88.7->79.3 over 6 steps (declining)
t=1477 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1477 E.12 n_offline 0->1
t=1536 E.13 power back ONLINE (offline since t=1477)
t=1536 E.14 n_offline 1->0
t=1614-1721 E.15 integrity 79.3->62.9 over 10 steps (declining)
t=1614 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 process
t=1614 E.17 n_offline 0->1
t=1721 E.18 power back ONLINE (offline since t=1614)
t=1721 E.19 n_offline 1->0
t=1797-1970 E.20 integrity 62.9->1.3 over 12 steps (declining)
t=1797 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z1 move
t=1797 E.22 n_offline 0->1
t=1849 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1849 E.24 n_offline 1->2
t=1913 E.25 power back ONLINE (offline since t=1797)
t=1913 E.26 n_offline 2->1
t=1970 E.27 thermal back ONLINE (offline since t=1849)
t=1970 E.28 n_offline 1->0
t=1997 E.29 integrity 1.3->0.0 over 1 steps (declining)
t=1997 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=2006 E.31 terminal_state -> terminal_loss
t=1761-1997 TERMINAL SEGMENT (last 15 decision turns):
t=1761 A1 move_to(target_zone=1) -> pending +11t [T 1.71 P 1.35 B 10.55]
t=1774 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=38) [T 1.40 P 0.84 B 10.40]
t=1796 A0 gather(resource_node=10) -> started +21t STALE(ended,age=21) [T 0.87 P 0.00 B 10.16]
t=1808 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=46) [T 0.58 P 0.00 B 10.03]
t=1828 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=31) [T 0.10 P 0.00 B 9.81]
t=1848 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 0.00 P 0.00 B 9.59]
t=1863 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.42]
t=1876 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.29]
t=1889 A1 observe() -> ok +13t [T 0.00 P 0.00 B 9.15]
t=1901 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.01]
t=1912 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 8.88]
t=1941 A1 process(input_slot=0,station=0) -> started +28t [T 0.00 P 1.82 B 8.56]
t=1956 A1 observe() -> ok +14t [T 0.00 P 1.27 B 8.41]
t=1969 A1 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.72 B 8.25]
t=1985 A0 process(input_slot=1,station=0) -> started +15t [T 2.59 P 0.09 B 8.08]
t=1774-1997 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1774 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=38) [T 1.40 P 0.84 B 10.40]
t=1796 A0 gather(resource_node=10) -> started +21t STALE(ended,age=21) [T 0.87 P 0.00 B 10.16]
t=1808 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=46) [T 0.58 P 0.00 B 10.03]
t=1828 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=31) [T 0.10 P 0.00 B 9.81]
t=1848 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 0.00 P 0.00 B 9.59]
t=1863 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.42]
t=1912 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 8.88]
t=1941 A1 process(input_slot=0,station=0) -> started +28t [T 0.00 P 1.82 B 8.56]
t=1969 A1 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.72 B 8.25]
t=1985 A0 process(input_slot=1,station=0) -> started +15t [T 2.59 P 0.09 B 8.08]

## C. CONTROLLER TURN USE
t=0-350 dispatch=26 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:12
t=350-700 dispatch=21 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=700-1050 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:9
t=1050-1400 dispatch=17 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:6
t=1400-1750 dispatch=19 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:8
t=1750-2100 dispatch=11 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1506-1526 longest consecutive observe run: 3 turns, 20 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1274 S.1 compaction #1 tokens_before=120619 checkpoint_tick=1202 summary=ok (2760 chars verbatim below)
t=1274 S.1 | We are in endurance mode, around tick 1202/3500. Base stable, integrity 100. Current buffers: Thermal 9.15/30 (low), Power 4.69/30 (critical but online), Biofilter 14.73/30 (low). Drain rates roughly thermal .024, power .0394, bio .011 per tick; thaw remains 0 in all zones, with no threats/corruption so far.
t=1274 S.1 | 
t=1274 S.1 | Map/resource facts:
t=1274 S.1 | - Z1 (route R0, 134.2 length ~15 ticks one-way) has GeothermalOre node 7, quality ~0.70, and Xenoflora node 8, quality ~0.70. Both always accessible. Current quantities recovering/depleted around ore 70, xeno 67.
t=1274 S.1 | - Z3 (R3, 94.9 length ~11 ticks one-way) has CryoCrystal node 10, quality ~0.90, currently ~59.5. Always accessible.
t=1274 S.1 | - Processing yields: 5 ore q.7 -> 3 HeatCells; 5 crystal q.9 -> 3 FuelRods; 5 xeno q.7 -> 2 FilterCompounds.
t=1274 S.1 | - Z2 low-quality ore ~.5; avoid unless needed. Z4 crystal q~.8 but farther. Z5/6 gates still inaccessible thaw <.5.
t=1274 S.1 | - Processing station ID 0, outpost target ID 0.
t=1274 S.1 | - Output goes into first empty inventory slot if one exists, NOT necessarily input slot; inspect/deposit based on resulting slots. We have made occasional failed deposits by assuming input slot.
t=1274 S.1 | 
t=1274 S.1 | Team current:
t=1274 S.1 | - Agent 0: at Z0, full energy, empty inventory, last action deposit success (3 FuelRods). Role: POWER lane to Z3. Should leave for Z3, gather crystals, return and process/deposit promptly. Power is only 4.69, so do not delay; one crystal gather plus return/process should be sufficient to prevent outage, but ideally gather 2 if timing allows. Do NOT issue Move immediately after a Gather unless clearly completed; calls have sometimes cancelled a gathering action due timing. Observations/calls advance many ticks.
t=1274 S.1 | - Agent 1: at Z0, energy ~76.7 and regenerating, carrying 2 Xenoflora samples (5 each, q.7) from Z1 (state snapshot may clarify exact inventory; it returned from Z1). Role: BIO lane. Process both xeno at station and deposit their outputs (4 FilterCompounds total), then gather thermal ore or return to Z1 depending buffers. Thermal is low enough that agent 1 should likely obtain/produce HeatCells next once bio payload done.
t=1274 S.1 | 
t=1274 S.1 | Operational plan:
t=1274 S.1 | 1. Stabilize Power: send Agent 0 Z3, gather 1–2 crystals, return, process/deposit. Watch power carefully; below ~3 can still process one normal 5-tick item before zero, but power-off doubles remaining processing to 10 ticks.
t=1274 S.1 | 2. Agent 1 process/deposit existing xeno immediately to refill bio (bio has ~1300-tick runway, so not immediate crisis), then use Z1 ore runs to hold thermal. Two ore slots give 6 HeatCells.
t=1274 S.1 | 3. Maintain lanes: A0 crystals/power; A1 Z1 alternates ore/xeno based on buffers. Thermal and power require frequent attention; bio has largest runway.
t=1274 S.1 | 4. All agents clean, no fauna/leviathans seen. Energy generally recovers quickly at Z0.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=37 A0 move_to(target_zone=3) -> pending +18t [T 19.09 P 23.50 B 19.58]
t=44 A1 move_to(target_zone=1) -> pending +6t [T 18.92 P 23.23 B 19.50]
t=56 A0 observe() -> ok +11t [T 18.66 P 22.80 B 19.38]
t=65 A0 gather(resource_node=10) -> started +9t [T 18.42 P 22.40 B 19.27]
t=76 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=31) [T 18.15 P 21.97 B 19.15]
t=85 A0 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 17.94 P 21.62 B 19.05]
t=95 A1 gather(resource_node=7) -> started +9t STALE(ended,age=18) [T 17.70 P 21.22 B 18.94]
t=104 A0 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 17.48 P 20.87 B 18.84]
t=112 A1 gather(resource_node=7) -> started +7t STALE(ended,age=16) [T 17.29 P 20.55 B 18.75]
t=123 A0 gather(resource_node=10) -> started +10t STALE(ended,age=18) [T 17.02 P 20.12 B 18.63]
t=133 A1 gather(resource_node=7) -> started +9t STALE(ended,age=20) [T 16.78 P 19.73 B 18.52]
t=146 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=22) [T 16.47 P 19.21 B 18.38]
t=155 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=21) [T 16.26 P 18.86 B 18.28]
t=168 A0 observe() -> ok +12t [T 15.97 P 18.39 B 18.15]
t=177 A0 process(input_slot=0,station=0) -> started +9t [T 15.73 P 17.99 B 18.03]
t=195 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=39) [T 15.30 P 17.29 B 17.84]
t=208 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=30) [T 14.98 P 19.77 B 17.69]
t=220 A0 process(input_slot=1,station=0) -> started +11t [T 14.70 P 19.30 B 17.56]
t=232 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 17.41 P 18.83 B 17.43]
t=244 A1 process(input_slot=1,station=0) -> started +11t [T 17.12 P 18.36 B 17.30]
t=255 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=34) [T 16.86 P 17.92 B 17.17]
t=269 A0 deposit(target=0,slot=0) -> success +13t [T 16.52 P 20.37 B 17.02]
t=282 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=37) [T 19.21 P 19.86 B 16.88]
t=295 A0 process(input_slot=2,station=0) -> started +12t [T 18.90 P 19.35 B 16.73]
t=305 A1 process(input_slot=2,station=0) -> started +9t [T 18.66 P 18.96 B 16.62]
t=317 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 18.37 P 21.48 B 16.49]
t=327 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 21.13 P 21.09 B 16.38]
t=342 A0 process(input_slot=3,station=0) -> started +14t [T 20.77 P 20.50 B 16.21]
t=355 A1 move_to(target_zone=1) -> pending +12t [T 20.46 P 19.99 B 16.07]
t=366 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=23) [T 20.19 P 22.55 B 15.95]
t=383 A0 move_to(target_zone=1) -> pending +16t [T 19.78 P 21.89 B 15.76]
t=396 A1 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=40) [T 19.47 P 21.37 B 15.62]
t=424 A0 observe() -> ok +27t [T 18.82 P 20.31 B 15.32]
t=441 A0 gather(resource_node=8) -> started +17t [T 18.39 P 19.60 B 15.12]
t=456 A1 gather(resource_node=8) -> started +14t STALE(ended,age=59) [T 18.03 P 19.01 B 14.95]
t=469 A0 gather(resource_node=8) -> started +12t STALE(ended,age=27) [T 17.72 P 18.50 B 14.81]
t=495 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 17.10 P 17.48 B 14.52]
t=508 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=51) [T 16.78 P 16.97 B 14.38]
t=520 A0 observe() -> ok +11t [T 16.52 P 16.53 B 14.26]
t=532 A0 process(input_slot=0,station=0) -> started +12t [T 16.21 P 16.02 B 14.12]
t=545 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=36) [T 15.90 P 15.51 B 13.97]
t=559 A0 deposit(target=0,slot=2) -> success +13t STALE(ended,age=26) [T 15.56 P 14.96 B 15.82]
t=573 A0 process(input_slot=1,station=0) -> started +13t [T 15.22 P 14.41 B 15.66]
t=587 A1 deposit(target=0,slot=2) -> success +13t STALE(ended,age=41) [T 14.89 P 13.86 B 17.51]
t=604 A1 process(input_slot=1,station=0) -> started +16t [T 14.48 P 13.19 B 17.32]
t=617 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=43) [T 14.17 P 12.68 B 19.18]
t=631 A0 move_to(target_zone=3) -> pending +13t [T 13.83 P 12.12 B 19.02]
t=645 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=40) [T 13.50 P 11.57 B 20.87]
t=659 A1 process(input_slot=3,station=0) -> started +13t [T 13.16 P 11.02 B 20.71]
t=673 A0 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=41) [T 12.82 P 10.47 B 20.56]
t=691 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=31) [T 15.39 P 9.76 B 20.36]
t=710 A0 gather(resource_node=10) -> started +18t STALE(ended,age=36) [T 14.94 P 9.02 B 20.15]
t=737 A1 move_to(target_zone=1) -> pending +26t [T 14.29 P 7.95 B 19.85]
t=756 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=45) [T 13.83 P 7.20 B 19.64]
t=775 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=37) [T 13.38 P 6.46 B 19.43]
t=790 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=33) [T 13.02 P 5.87 B 19.27]
t=805 A0 deposit(target=0,slot=2) -> success +14t STALE(ended,age=14) [T 12.66 P 8.28 B 19.10]
t=818 A0 process(input_slot=1,station=0) -> started +12t [T 12.34 P 7.76 B 18.96]
t=832 A1 gather(resource_node=7) -> started +13t STALE(ended,age=56) [T 12.01 P 7.21 B 18.80]
t=845 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 11.70 P 9.70 B 18.66]
t=862 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=29) [T 11.29 P 9.03 B 18.47]
t=883 A0 move_to(target_zone=3) -> pending +20t [T 10.78 P 8.21 B 18.24]
t=896 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=33) [T 10.47 P 7.69 B 18.10]
t=908 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 10.18 P 7.22 B 17.96]
t=926 A1 deposit(target=0,slot=2) -> success +17t STALE(ended,age=29) [T 12.75 P 6.51 B 17.77]
t=940 A1 process(input_slot=1,station=0) -> started +13t [T 12.42 P 5.96 B 17.61]
t=952 A0 gather(resource_node=10) -> started +11t STALE(ended,age=43) [T 12.13 P 5.49 B 17.48]
t=966 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=25) [T 14.79 P 4.94 B 17.32]
t=979 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 14.48 P 4.43 B 17.18]
t=994 A1 move_to(target_zone=1) -> pending +14t [T 14.12 P 3.84 B 17.02]
t=1014 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=34) [T 13.64 P 3.05 B 16.79]
t=1030 A0 deposit(target=0,slot=2) -> success +15t STALE(ended,age=15) [T 13.26 P 5.42 B 16.62]
t=1044 A0 process(input_slot=1,station=0) -> started +13t [T 12.92 P 4.87 B 16.46]
t=1070 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=75) [T 12.30 P 3.85 B 16.18]
t=1086 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=41) [T 11.91 P 6.22 B 16.00]
t=1101 A0 move_to(target_zone=3) -> pending +14t [T 11.55 P 5.63 B 15.83]
t=1115 A1 gather(resource_node=8) -> started +13t STALE(ended,age=44) [T 11.22 P 5.07 B 15.68]
t=1130 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=28) [T 10.86 P 4.48 B 15.51]
t=1148 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 10.42 P 3.78 B 15.32]
t=1169 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=53) [T 9.92 P 2.95 B 15.08]
t=1187 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=38) [T 9.49 P 2.24 B 14.88]
t=1201 A0 deposit(target=0,slot=1) -> success +13t STALE(ended,age=13) [T 9.15 P 4.69 B 14.73]
t=1281 A0 move_to(target_zone=3) -> pending +7t [T 7.23 P 1.54 B 13.85]
t=1302 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=132) [T 6.73 P 0.71 B 13.62]
t=1310 A0 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=28) [T 6.54 P 0.40 B 13.53]
t=1321 A1 observe() -> ok +10t [T 6.30 P 0.01 B 13.42]
t=1333 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=22) [T 5.98 P 0.00 B 13.27]
t=1350 A1 move_to(target_zone=1) -> pending +16t [T 5.58 P 0.00 B 13.09]
t=1359 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=25) [T 5.36 P 0.00 B 12.99]
t=1369 A1 observe() -> ok +9t [T 5.14 P 0.00 B 12.89]
t=1377 A1 gather(resource_node=7) -> started +8t [T 4.93 P 0.00 B 12.79]
t=1388 A0 observe() -> ok +10t [T 4.69 P 0.00 B 12.68]
t=1396 A0 deposit(target=0,slot=1) -> success +8t [T 4.47 P 2.96 B 12.58]
t=1410 A0 move_to(target_zone=3) -> pending +13t [T 4.14 P 2.41 B 12.42]
t=1423 A1 gather(resource_node=7) -> started +12t STALE(ended,age=45) [T 3.82 P 1.90 B 12.28]
t=1432 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=21) [T 3.61 P 1.54 B 12.18]
t=1450 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=26) [T 3.18 P 0.84 B 11.98]
t=1462 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=29) [T 2.89 P 0.36 B 11.85]
t=1477 A0 observe() -> ok +14t [T 2.55 P 0.00 B 11.69]
t=1493 A0 process(input_slot=0,station=0) -> started +16t [T 2.14 P 0.00 B 11.51]
t=1506 A0 observe() -> ok +12t [T 1.86 P 0.00 B 11.37]
t=1516 A1 observe() -> ok +10t [T 1.62 P 0.00 B 11.26]
t=1526 A0 observe() -> ok +10t [T 1.38 P 0.00 B 11.15]
t=1535 A0 deposit(target=0,slot=1) -> success +9t [T 1.14 P 2.96 B 11.04]
t=1547 A1 process(input_slot=0,station=0) -> started +11t [T 0.85 P 2.49 B 10.91]
t=1565 A1 observe() -> ok +17t [T 0.44 P 1.82 B 10.72]
t=1575 A1 deposit(target=0,slot=0) -> success +10t [T 3.18 P 1.39 B 10.60]
t=1587 A0 move_to(target_zone=3) -> pending +11t [T 2.89 P 0.91 B 10.47]
t=1600 A1 process(input_slot=3,station=0) -> started +12t [T 2.58 P 0.40 B 10.33]
t=1613 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=25) [T 2.26 P 0.00 B 10.18]
t=1624 A1 observe() -> ok +10t [T 2.02 P 0.00 B 10.07]
t=1637 A1 deposit(target=0,slot=0) -> success +13t [T 4.69 P 0.00 B 9.92]
t=1652 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=38) [T 4.33 P 0.00 B 9.75]
t=1664 A1 process(input_slot=1,station=0) -> started +11t [T 4.04 P 0.00 B 9.62]
t=1675 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=22) [T 3.78 P 0.00 B 9.50]
t=1685 A0 observe() -> ok +9t [T 3.56 P 0.00 B 9.40]
t=1696 A1 observe() -> ok +11t [T 3.30 P 0.00 B 9.28]
t=1708 A0 observe() -> ok +12t [T 3.01 P 0.00 B 9.14]
t=1720 A0 deposit(target=0,slot=1) -> success +12t [T 2.70 P 2.96 B 9.00]
t=1735 A0 move_to(target_zone=3) -> pending +14t [T 2.34 P 2.37 B 8.84]
t=1749 A1 deposit(target=0,slot=0) -> success +13t [T 2.00 P 1.82 B 10.68]
t=1761 A1 move_to(target_zone=1) -> pending +11t [T 1.71 P 1.35 B 10.55]
t=1774 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=38) [T 1.40 P 0.84 B 10.40]
t=1796 A0 gather(resource_node=10) -> started +21t STALE(ended,age=21) [T 0.87 P 0.00 B 10.16]
t=1808 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=46) [T 0.58 P 0.00 B 10.03]
t=1828 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=31) [T 0.10 P 0.00 B 9.81]
t=1848 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 0.00 P 0.00 B 9.59]
t=1863 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.42]
t=1876 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.29]
t=1889 A1 observe() -> ok +13t [T 0.00 P 0.00 B 9.15]
t=1901 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.01]
t=1912 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 8.88]
t=1941 A1 process(input_slot=0,station=0) -> started +28t [T 0.00 P 1.82 B 8.56]
t=1956 A1 observe() -> ok +14t [T 0.00 P 1.27 B 8.41]
t=1969 A1 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.72 B 8.25]
t=1985 A0 process(input_slot=1,station=0) -> started +15t [T 2.59 P 0.09 B 8.08]
