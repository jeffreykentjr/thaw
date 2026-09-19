## H. HEADER
t=0-1088 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s2_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=2
t=0-1088 outcome=provider_failure survival=1088/18000 realized_gap=71.40 cv=1.36 turns: decision=44 dispatch=16 dispatch_all=16 observe=16 clock=12 get_rules=0 no_tool=0 fail=0
t=0-1088 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.637 censored=None infra_excluded=True
t=0-1088 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-1088 digest_version=1.1 est_tokens=2323 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=1 integrity floor 100.00
t=1088 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=2-622 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 301t in 2 spans (long: t=289-558) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=623-1072 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 162t in 1 spans | turns: 3 dispatch, 2 observe, 4 clock, 0 fail
t=1073-1088 A0.C3 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1088 A0 SUMMARY cycles=3 slots/trip={0: 1, 1: 2} lane_mix={'?': 1, 'thermal': 1} mean_cycle=361t idle=463t (42.6% of survival; threshold 25t of loop 500t) turns={'observe': 7, 'move_to': 5, 'wait_for': 2, 'gather': 2, 'advance_ticks': 6, 'process': 1, 'deposit': 1}
t=3-910 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.0->23.0] | idle 668t in 3 spans (long: t=273-590,t=622-910) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=911-1088 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | turns: 2 dispatch, 1 observe, 1 clock, 0 fail
t=0-1088 A1 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 1, 'thermal': 1} mean_cycle=542t idle=668t (61.4% of survival; threshold 25t of loop 500t) turns={'observe': 9, 'move_to': 3, 'wait_for': 3, 'gather': 2, 'process': 1, 'deposit': 1, 'advance_ticks': 1}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 14/16 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 6; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=193 E.4 conversation_reset (not tied to a compaction row)
t=209 E.5 conversation_reset (not tied to a compaction row)
t=271 E.6 conversation_reset (not tied to a compaction row)
t=272 E.7 conversation_reset (not tied to a compaction row)
t=273 E.8 conversation_reset (not tied to a compaction row)
t=289 E.9 conversation_reset (not tied to a compaction row)
t=558 E.10 conversation_reset (not tied to a compaction row)
t=589 E.11 conversation_reset (not tied to a compaction row)
t=590 E.12 conversation_reset (not tied to a compaction row)
t=621 E.13 conversation_reset (not tied to a compaction row)
t=622 E.14 conversation_reset (not tied to a compaction row)
t=623 E.15 conversation_reset (not tied to a compaction row)
t=823 E.16 conversation_reset (not tied to a compaction row)
t=893 E.17 conversation_reset (not tied to a compaction row)
t=894 E.18 conversation_reset (not tied to a compaction row)
t=910 E.19 conversation_reset (not tied to a compaction row)
t=911 E.20 conversation_reset (not tied to a compaction row)
t=1071 E.21 conversation_reset (not tied to a compaction row)
t=1072 E.22 conversation_reset (not tied to a compaction row)
t=1073 E.23 request_retries=1 on advance_ticks
t=1088 E.24 provider_request -> provider_failure
t=1088 E.25 final_state -> provider_failure
t=894-1088 TERMINAL SEGMENT (last 10 decision turns):
t=894 A0 advance_ticks(ticks=15) -> success [T 19.59 P 20.73 B 18.43]
t=909 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.59 P 20.72 B 18.43]
t=910 A1 observe() -> ok [T 19.59 P 20.72 B 18.43]
t=910 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.58 P 20.72 B 18.43]
t=911 A0 observe() -> ok [T 19.58 P 20.72 B 18.43]
t=911 A0 advance_ticks(ticks=160) -> pending [T 18.98 P 19.44 B 18.15]
t=1071 A1 observe() -> ok [T 18.98 P 19.44 B 18.15]
t=1071 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.98 P 19.43 B 18.15]
t=1072 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.98 P 19.42 B 18.15]
t=1073 A1 advance_ticks(ticks=15) -> success [T 18.92 P 19.30 B 18.12]
t=558-1088 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=558 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.90 P 20.53 B 19.04]
t=589 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.79 P 20.28 B 18.98]
t=590 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.78 P 20.27 B 18.98]
t=621 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.67 P 23.03 B 18.93]
t=622 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.66 P 23.02 B 18.93]
t=893 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.65 P 20.85 B 18.46]
t=909 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.59 P 20.72 B 18.43]
t=910 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.58 P 20.72 B 18.43]
t=1071 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.98 P 19.43 B 18.15]
t=1072 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.98 P 19.42 B 18.15]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=16 observe=16 wait_for=5 advance_ticks=7 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 wait_for(max_ticks=300) -> success [T 19.28 P 23.46 B 19.67]
t=193 A1 observe() -> ok [T 19.28 P 23.46 B 19.67]
t=193 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.27 P 23.45 B 19.67]
t=194 A1 wait_for(max_ticks=30) -> success [T 19.22 P 23.33 B 19.64]
t=209 A0 observe() -> ok [T 19.22 P 23.33 B 19.64]
t=209 A0 wait_for(max_ticks=500) -> success [T 18.98 P 22.83 B 19.53]
t=271 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.98 P 22.83 B 19.53]
t=272 A1 observe() -> ok [T 18.98 P 22.83 B 19.53]
t=272 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.98 P 22.82 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 22.82 B 19.53]
t=273 A0 advance_ticks(ticks=15) -> success [T 18.92 P 22.70 B 19.50]
t=288 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 22.69 B 19.50]
t=289 A0 observe() -> ok [T 18.92 P 22.69 B 19.50]
t=289 A0 advance_ticks(ticks=269) -> success [T 17.91 P 20.54 B 19.04]
t=558 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.90 P 20.53 B 19.04]
t=559 A0 wait_for(max_ticks=1000) -> success [T 17.79 P 20.29 B 18.98]
t=589 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.79 P 20.28 B 18.98]
t=590 A1 observe() -> ok [T 20.79 P 20.28 B 18.98]
t=590 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.78 P 20.27 B 18.98]
t=591 A1 wait_for(max_ticks=100) -> success [T 20.67 P 20.03 B 18.93]
t=621 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.67 P 23.03 B 18.93]
t=622 A0 observe() -> ok [T 20.67 P 23.03 B 18.93]
t=622 A1 observe() -> ok [T 20.67 P 23.03 B 18.93]
t=622 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.66 P 23.02 B 18.93]
t=623 A1 observe() -> ok [T 20.66 P 23.02 B 18.93]
t=623 A0 advance_ticks(ticks=200) -> pending [T 19.91 P 21.42 B 18.58]
t=823 A1 observe() -> ok [T 19.91 P 21.42 B 18.58]
t=823 A0 advance_ticks(ticks=70) -> success [T 19.65 P 20.86 B 18.46]
t=893 A0 observe() -> ok [T 19.65 P 20.86 B 18.46]
t=893 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.65 P 20.85 B 18.46]
t=894 A0 advance_ticks(ticks=15) -> success [T 19.59 P 20.73 B 18.43]
t=909 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.59 P 20.72 B 18.43]
t=910 A1 observe() -> ok [T 19.59 P 20.72 B 18.43]
t=910 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.58 P 20.72 B 18.43]
t=911 A0 observe() -> ok [T 19.58 P 20.72 B 18.43]
t=911 A0 advance_ticks(ticks=160) -> pending [T 18.98 P 19.44 B 18.15]
t=1071 A1 observe() -> ok [T 18.98 P 19.44 B 18.15]
t=1071 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.98 P 19.43 B 18.15]
t=1072 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.98 P 19.42 B 18.15]
t=1073 A1 advance_ticks(ticks=15) -> success [T 18.92 P 19.30 B 18.12]
