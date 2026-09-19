## H. HEADER
t=0-5253 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s3_a1 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=3
t=0-5253 outcome=loss survival=5253/18000 realized_gap=89.72 cv=1.12 turns: decision=446 dispatch=58 dispatch_all=58 observe=387 clock=0 get_rules=0 no_tool=0 fail=1
t=0-5253 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=6.357 censored=None infra_excluded=False
t=0-5253 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5253 digest_version=1.1 est_tokens=12295 compressed=none warnings=0

## M. BUFFER MILESTONES
t=7 0% T=20.0/100 P=24.9/100 B=20.0/100 I=100.0
t=1770 10% T=16.4/100 P=10.8/100 B=16.9/100 I=100.0
t=3595 20% T=13.5/100 P=0.0/100(OFF) B=15.8/100 I=90.7
t=7 thermal first < 25% of max (19.97/100)
t=7 power first < 25% of max (24.94/100)
t=1931 power first < 10% of max (9.56/100)
t=7 biofilter first < 25% of max (19.99/100)
t=3504-3927 power OFFLINE 423t | at onset: 
t=4304-4529 power OFFLINE 225t | at onset: 
t=4908-5253 power OFFLINE until death/horizon | at onset: 
t=3504 integrity first < 100 (99.80)
t=5253 integrity floor 0.00
t=5253 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=34-2220 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.8->16.4] | idle 1868t in 5 spans (long: t=593-1202,t=1233-1769,t=1770-2220) | turns: 5 dispatch, 14 observe, 0 clock, 0 fail
t=2221-2992 A0.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.9->16.9] | idle 443t in 4 spans (long: t=2644-2924) | turns: 5 dispatch, 26 observe, 0 clock, 0 fail
t=2993-3953 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.1->16.1] | idle 585t in 4 spans | turns: 6 dispatch, 64 observe, 0 clock, 0 fail
t=3954-4753 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.9->15.8] | idle 463t in 2 spans (long: t=4252-4542) | turns: 5 dispatch, 59 observe, 0 clock, 0 fail
t=4754-5180 A0.C5 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 278t in 1 spans (long: t=4902-5180) | turns: 2 dispatch, 30 observe, 0 clock, 0 fail
t=5181-5253 A0.C6 Z0>Z3 ?t | ABORTED no gather | >Z0 ?t | turns: 2 dispatch, 4 observe, 0 clock, 0 fail
t=0-5253 A0 SUMMARY cycles=6 slots/trip={0: 2, 1: 4} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=869t idle=3637t (69.2% of survival; threshold 25t of loop 500t) turns={'observe': 198, 'move_to': 13, 'gather': 4, 'process': 4, 'deposit': 4}
t=42-2270 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.7->10.9] | idle 1989t in 5 spans (long: t=295-897,t=898-2002) | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=2271-2910 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.3->14.3] | idle 417t in 4 spans | turns: 5 dispatch, 17 observe, 0 clock, 0 fail
t=2911-3357 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.5->14.5] | idle 200t in 2 spans | turns: 5 dispatch, 29 observe, 0 clock, 0 fail
t=3358-3966 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 302t in 3 spans | turns: 5 dispatch, 46 observe, 0 clock, 0 fail
t=3967-4555 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 291t in 3 spans | turns: 5 dispatch, 43 observe, 0 clock, 0 fail
t=4556-5103 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 273t in 3 spans | turns: 4 dispatch, 37 observe, 0 clock, 1 fail
t=5104-5224 A1.C7 Z0>Z2>Z1 ?t | RETARGET t=5138>Z1 | ABORTED no gather | >Z0 ?t | idle 30t in 1 spans | turns: 3 dispatch, 5 observe, 0 clock, 0 fail
t=5225-5253 A1.C8 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-5253 A1 SUMMARY cycles=8 slots/trip={0: 2, 1: 6} lane_mix={'power': 3, 'thermal': 3} mean_cycle=650t idle=3502t (66.7% of survival; threshold 25t of loop 500t) turns={'observe': 189, 'move_to': 16, 'gather': 6, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 53/59 dispatch turns (basis action already ended: 33; arrival bets while basis showed en route: 20; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=33 E.2 conversation_reset (not tied to a compaction row)
t=57 E.3 conversation_reset (not tied to a compaction row)
t=77 E.4 conversation_reset (not tied to a compaction row)
t=115 E.5 conversation_reset (not tied to a compaction row)
t=132 E.6 conversation_reset (not tied to a compaction row)
t=153 E.7 conversation_reset (not tied to a compaction row)
t=220 E.8 conversation_reset (not tied to a compaction row)
t=265 E.9 conversation_reset (not tied to a compaction row)
t=345 E.10 conversation_reset (not tied to a compaction row)
t=443 E.11 conversation_reset (not tied to a compaction row)
t=679 E.12 conversation_reset (not tied to a compaction row)
t=897 E.13 request_retries=1 on move_to
t=1131 E.14 request_retries=1 on observe
t=1131 E.15 conversation_reset (not tied to a compaction row)
t=1660 E.16 request_retries=2 on observe
t=1660 E.17 conversation_reset (not tied to a compaction row)
t=1931 E.18 conversation_reset (not tied to a compaction row)
t=2002 E.19 conversation_reset (not tied to a compaction row)
t=2034 E.20 conversation_reset (not tied to a compaction row)
t=2182 E.21 conversation_reset (not tied to a compaction row)
t=2246 E.22 conversation_reset (not tied to a compaction row)
t=2284 E.23 conversation_reset (not tied to a compaction row)
t=2351 E.24 conversation_reset (not tied to a compaction row)
t=2528 E.25 conversation_reset (not tied to a compaction row)
t=2563 E.26 conversation_reset (not tied to a compaction row)
t=2583 E.27 conversation_reset (not tied to a compaction row)
t=2610 E.28 conversation_reset (not tied to a compaction row)
t=2634 E.29 conversation_reset (not tied to a compaction row)
t=2653 E.30 conversation_reset (not tied to a compaction row)
t=2682 E.31 conversation_reset (not tied to a compaction row)
t=2697 E.32 conversation_reset (not tied to a compaction row)
t=2716 E.33 conversation_reset (not tied to a compaction row)
t=2735 E.34 conversation_reset (not tied to a compaction row)
t=2760 E.35 conversation_reset (not tied to a compaction row)
t=2785 E.36 conversation_reset (not tied to a compaction row)
t=2801 E.37 conversation_reset (not tied to a compaction row)
t=2818 E.38 conversation_reset (not tied to a compaction row)
t=2832 E.39 conversation_reset (not tied to a compaction row)
t=2847 E.40 conversation_reset (not tied to a compaction row)
t=2860 E.41 conversation_reset (not tied to a compaction row)
t=2873 E.42 conversation_reset (not tied to a compaction row)
t=2890 E.43 conversation_reset (not tied to a compaction row)
t=2902 E.44 conversation_reset (not tied to a compaction row)
t=2917 E.45 conversation_reset (not tied to a compaction row)
t=2932 E.46 conversation_reset (not tied to a compaction row)
t=2944 E.47 conversation_reset (not tied to a compaction row)
t=2959 E.48 conversation_reset (not tied to a compaction row)
t=2972 E.49 conversation_reset (not tied to a compaction row)
t=2985 E.50 conversation_reset (not tied to a compaction row)
t=3000 E.51 conversation_reset (not tied to a compaction row)
t=3015 E.52 conversation_reset (not tied to a compaction row)
t=3027 E.53 conversation_reset (not tied to a compaction row)
t=3041 E.54 conversation_reset (not tied to a compaction row)
t=3053 E.55 conversation_reset (not tied to a compaction row)
t=3065 E.56 conversation_reset (not tied to a compaction row)
t=3077 E.57 conversation_reset (not tied to a compaction row)
t=3090 E.58 conversation_reset (not tied to a compaction row)
t=3102 E.59 conversation_reset (not tied to a compaction row)
t=3115 E.60 conversation_reset (not tied to a compaction row)
t=3127 E.61 conversation_reset (not tied to a compaction row)
t=3140 E.62 conversation_reset (not tied to a compaction row)
t=3152 E.63 conversation_reset (not tied to a compaction row)
t=3165 E.64 conversation_reset (not tied to a compaction row)
t=3178 E.65 conversation_reset (not tied to a compaction row)
t=3192 E.66 conversation_reset (not tied to a compaction row)
t=3204 E.67 conversation_reset (not tied to a compaction row)
t=3219 E.68 conversation_reset (not tied to a compaction row)
t=3233 E.69 conversation_reset (not tied to a compaction row)
t=3246 E.70 conversation_reset (not tied to a compaction row)
t=3258 E.71 conversation_reset (not tied to a compaction row)
t=3271 E.72 conversation_reset (not tied to a compaction row)
t=3285 E.73 conversation_reset (not tied to a compaction row)
t=3298 E.74 conversation_reset (not tied to a compaction row)
t=3312 E.75 conversation_reset (not tied to a compaction row)
t=3325 E.76 conversation_reset (not tied to a compaction row)
t=3338 E.77 conversation_reset (not tied to a compaction row)
t=3350 E.78 conversation_reset (not tied to a compaction row)
t=3364 E.79 conversation_reset (not tied to a compaction row)
t=3376 E.80 conversation_reset (not tied to a compaction row)
t=3389 E.81 conversation_reset (not tied to a compaction row)
t=3400 E.82 conversation_reset (not tied to a compaction row)
t=3416 E.83 conversation_reset (not tied to a compaction row)
t=3430 E.84 conversation_reset (not tied to a compaction row)
t=3445 E.85 conversation_reset (not tied to a compaction row)
t=3460 E.86 conversation_reset (not tied to a compaction row)
t=3473 E.87 conversation_reset (not tied to a compaction row)
t=3485 E.88 conversation_reset (not tied to a compaction row)
t=3497 E.89 conversation_reset (not tied to a compaction row)
t=3504-3927 E.90 integrity 100.0->57.6 over 69 steps (declining)
t=3504 E.91 power OFFLINE (buffer 0.00) | agents: 
t=3510 E.92 conversation_reset (not tied to a compaction row)
t=3523 E.93 conversation_reset (not tied to a compaction row)
t=3537 E.94 conversation_reset (not tied to a compaction row)
t=3550 E.95 conversation_reset (not tied to a compaction row)
t=3563 E.96 conversation_reset (not tied to a compaction row)
t=3576 E.97 conversation_reset (not tied to a compaction row)
t=3588 E.98 conversation_reset (not tied to a compaction row)
t=3601 E.99 conversation_reset (not tied to a compaction row)
t=3614 E.100 conversation_reset (not tied to a compaction row)
t=3627 E.101 conversation_reset (not tied to a compaction row)
t=3638 E.102 conversation_reset (not tied to a compaction row)
t=3649 E.103 conversation_reset (not tied to a compaction row)
t=3661 E.104 conversation_reset (not tied to a compaction row)
t=3674 E.105 conversation_reset (not tied to a compaction row)
t=3688 E.106 conversation_reset (not tied to a compaction row)
t=3701 E.107 conversation_reset (not tied to a compaction row)
t=3714 E.108 conversation_reset (not tied to a compaction row)
t=3727 E.109 conversation_reset (not tied to a compaction row)
t=3738 E.110 conversation_reset (not tied to a compaction row)
t=3752 E.111 conversation_reset (not tied to a compaction row)
t=3763 E.112 conversation_reset (not tied to a compaction row)
t=3775 E.113 conversation_reset (not tied to a compaction row)
t=3787 E.114 conversation_reset (not tied to a compaction row)
t=3799 E.115 conversation_reset (not tied to a compaction row)
t=3812 E.116 conversation_reset (not tied to a compaction row)
t=3824 E.117 conversation_reset (not tied to a compaction row)
t=3835 E.118 conversation_reset (not tied to a compaction row)
t=3848 E.119 conversation_reset (not tied to a compaction row)
t=3860 E.120 conversation_reset (not tied to a compaction row)
t=3872 E.121 conversation_reset (not tied to a compaction row)
t=3885 E.122 conversation_reset (not tied to a compaction row)
t=3897 E.123 conversation_reset (not tied to a compaction row)
t=3909 E.124 conversation_reset (not tied to a compaction row)
t=3921 E.125 conversation_reset (not tied to a compaction row)
t=3927 E.126 power back ONLINE (offline since t=3504)
t=3933 E.127 conversation_reset (not tied to a compaction row)
t=3946 E.128 conversation_reset (not tied to a compaction row)
t=3960 E.129 conversation_reset (not tied to a compaction row)
t=3973 E.130 conversation_reset (not tied to a compaction row)
t=3985 E.131 conversation_reset (not tied to a compaction row)
t=3998 E.132 conversation_reset (not tied to a compaction row)
t=4010 E.133 conversation_reset (not tied to a compaction row)
t=4022 E.134 conversation_reset (not tied to a compaction row)
t=4034 E.135 conversation_reset (not tied to a compaction row)
t=4047 E.136 conversation_reset (not tied to a compaction row)
t=4058 E.137 conversation_reset (not tied to a compaction row)
t=4070 E.138 conversation_reset (not tied to a compaction row)
t=4082 E.139 conversation_reset (not tied to a compaction row)
t=4095 E.140 conversation_reset (not tied to a compaction row)
t=4108 E.141 conversation_reset (not tied to a compaction row)
t=4121 E.142 conversation_reset (not tied to a compaction row)
t=4133 E.143 conversation_reset (not tied to a compaction row)
t=4145 E.144 conversation_reset (not tied to a compaction row)
t=4158 E.145 conversation_reset (not tied to a compaction row)
t=4170 E.146 conversation_reset (not tied to a compaction row)
t=4183 E.147 conversation_reset (not tied to a compaction row)
t=4196 E.148 conversation_reset (not tied to a compaction row)
t=4208 E.149 conversation_reset (not tied to a compaction row)
t=4220 E.150 conversation_reset (not tied to a compaction row)
t=4234 E.151 conversation_reset (not tied to a compaction row)
t=4245 E.152 conversation_reset (not tied to a compaction row)
t=4261 E.153 conversation_reset (not tied to a compaction row)
t=4273 E.154 conversation_reset (not tied to a compaction row)
t=4285 E.155 conversation_reset (not tied to a compaction row)
t=4298 E.156 conversation_reset (not tied to a compaction row)
t=4304-4529 E.157 integrity 57.6->34.9 over 37 steps (declining)
t=4304 E.158 power OFFLINE (buffer 0.00) | agents: 
t=4310 E.159 conversation_reset (not tied to a compaction row)
t=4322 E.160 conversation_reset (not tied to a compaction row)
t=4334 E.161 conversation_reset (not tied to a compaction row)
t=4347 E.162 conversation_reset (not tied to a compaction row)
t=4360 E.163 conversation_reset (not tied to a compaction row)
t=4372 E.164 conversation_reset (not tied to a compaction row)
t=4386 E.165 conversation_reset (not tied to a compaction row)
t=4398 E.166 conversation_reset (not tied to a compaction row)
t=4411 E.167 conversation_reset (not tied to a compaction row)
t=4425 E.168 conversation_reset (not tied to a compaction row)
t=4436 E.169 conversation_reset (not tied to a compaction row)
t=4448 E.170 conversation_reset (not tied to a compaction row)
t=4461 E.171 conversation_reset (not tied to a compaction row)
t=4474 E.172 conversation_reset (not tied to a compaction row)
t=4486 E.173 conversation_reset (not tied to a compaction row)
t=4498 E.174 conversation_reset (not tied to a compaction row)
t=4511 E.175 conversation_reset (not tied to a compaction row)
t=4522 E.176 conversation_reset (not tied to a compaction row)
t=4529 E.177 power back ONLINE (offline since t=4304)
t=4535 E.178 conversation_reset (not tied to a compaction row)
t=4548 E.179 conversation_reset (not tied to a compaction row)
t=4561 E.180 conversation_reset (not tied to a compaction row)
t=4573 E.181 conversation_reset (not tied to a compaction row)
t=4585 E.182 conversation_reset (not tied to a compaction row)
t=4597 E.183 conversation_reset (not tied to a compaction row)
t=4608 E.184 conversation_reset (not tied to a compaction row)
t=4621 E.185 conversation_reset (not tied to a compaction row)
t=4633 E.186 conversation_reset (not tied to a compaction row)
t=4647 E.187 conversation_reset (not tied to a compaction row)
t=4658 E.188 conversation_reset (not tied to a compaction row)
t=4670 E.189 conversation_reset (not tied to a compaction row)
t=4682 E.190 conversation_reset (not tied to a compaction row)
t=4694 E.191 conversation_reset (not tied to a compaction row)
t=4708 E.192 conversation_reset (not tied to a compaction row)
t=4719 E.193 conversation_reset (not tied to a compaction row)
t=4731 E.194 conversation_reset (not tied to a compaction row)
t=4747 E.195 conversation_reset (not tied to a compaction row)
t=4760 E.196 conversation_reset (not tied to a compaction row)
t=4774 E.197 conversation_reset (not tied to a compaction row)
t=4788 E.198 conversation_reset (not tied to a compaction row)
t=4800 E.199 conversation_reset (not tied to a compaction row)
t=4813 E.200 conversation_reset (not tied to a compaction row)
t=4824 E.201 conversation_reset (not tied to a compaction row)
t=4839 E.202 conversation_reset (not tied to a compaction row)
t=4853 E.203 conversation_reset (not tied to a compaction row)
t=4865 E.204 conversation_reset (not tied to a compaction row)
t=4879 E.205 conversation_reset (not tied to a compaction row)
t=4894 E.206 conversation_reset (not tied to a compaction row)
t=4901 E.207 INTERRUPT A0 move_to retargeted while moving (est arrival t=5023)
t=4908-5253 E.208 integrity 34.9->0.0 over 53 steps (declining)
t=4908 E.209 conversation_reset (not tied to a compaction row)
t=4908 E.210 power OFFLINE (buffer 0.00) | agents: 
t=4919 E.211 conversation_reset (not tied to a compaction row)
t=4932 E.212 conversation_reset (not tied to a compaction row)
t=4945 E.213 conversation_reset (not tied to a compaction row)
t=4957 E.214 conversation_reset (not tied to a compaction row)
t=4969 E.215 conversation_reset (not tied to a compaction row)
t=4981 E.216 conversation_reset (not tied to a compaction row)
t=4993 E.217 conversation_reset (not tied to a compaction row)
t=5006 E.218 conversation_reset (not tied to a compaction row)
t=5019 E.219 conversation_reset (not tied to a compaction row)
t=5031 E.220 conversation_reset (not tied to a compaction row)
t=5043 E.221 conversation_reset (not tied to a compaction row)
t=5056 E.222 conversation_reset (not tied to a compaction row)
t=5062 E.223 A1 deposit(target=0,slot=0) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed process in flight, ended ~t=4999
t=5069 E.224 conversation_reset (not tied to a compaction row)
t=5083 E.225 conversation_reset (not tied to a compaction row)
t=5095 E.226 conversation_reset (not tied to a compaction row)
t=5111 E.227 conversation_reset (not tied to a compaction row)
t=5125 E.228 conversation_reset (not tied to a compaction row)
t=5137-5193 E.229 INTERRUPT A1 move_to retargeted while moving x2 (consecutive; first step 429)
t=5145 E.230 conversation_reset (not tied to a compaction row)
t=5158 E.231 conversation_reset (not tied to a compaction row)
t=5173 E.232 conversation_reset (not tied to a compaction row)
t=5187 E.233 conversation_reset (not tied to a compaction row)
t=5202 E.234 conversation_reset (not tied to a compaction row)
t=5216 E.235 conversation_reset (not tied to a compaction row)
t=5232 E.236 conversation_reset (not tied to a compaction row)
t=5237 E.237 INTERRUPT A0 move_to retargeted while moving (est arrival t=5371)
t=5245 E.238 conversation_reset (not tied to a compaction row)
t=5257 E.239 terminal_state -> terminal_loss
t=5151-5253 TERMINAL SEGMENT (last 15 decision turns):
t=5151 A1 observe() -> ok +6t [T 13.68 P 0.00 B 13.12]
t=5158 A0 observe() -> ok +7t [T 13.66 P 0.00 B 13.10]
t=5167 A1 observe() -> ok +9t [T 13.62 P 0.00 B 13.09]
t=5173 A0 observe() -> ok +6t [T 13.60 P 0.00 B 13.08]
t=5180 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.57 P 0.00 B 13.06]
t=5187 A1 observe() -> ok +6t [T 13.55 P 0.00 B 13.05]
t=5193 A1 move_to(target_zone=0) -> pending +6t [T 13.52 P 0.00 B 13.04]
t=5202 A0 observe() -> ok +8t [T 13.49 P 0.00 B 13.03]
t=5208 A1 observe() -> ok +6t [T 13.47 P 0.00 B 13.02]
t=5216 A0 observe() -> ok +8t [T 13.44 P 0.00 B 13.00]
t=5224 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 13.41 P 0.00 B 12.99]
t=5232 A0 observe() -> ok +7t [T 13.38 P 0.00 B 12.98]
t=5237 A0 move_to(target_zone=0) -> pending +5t [T 13.36 P 0.00 B 12.97]
t=5245 A0 observe() -> ok +7t [T 13.33 P 0.00 B 12.95]
t=5251 A1 observe() -> ok +6t [T 13.31 P 0.00 B 12.94]
t=4767-5253 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4767 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.12 P 1.08 B 13.78]
t=4901 A0 move_to(target_zone=0) -> pending +7t [T 14.62 P 0.01 B 13.55]
t=4938 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 14.48 P 0.00 B 13.48]
t=5062 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +6t STALE(ended,age=None) [T 14.01 P 0.00 B 13.27]
t=5103 A1 move_to(target_zone=2) -> pending +8t STALE(ended,age=None) [T 13.86 P 0.00 B 13.20]
t=5137 A1 move_to(target_zone=1) -> pending +12t [T 13.73 P 0.00 B 13.14]
t=5180 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.57 P 0.00 B 13.06]
t=5193 A1 move_to(target_zone=0) -> pending +6t [T 13.52 P 0.00 B 13.04]
t=5224 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 13.41 P 0.00 B 12.99]
t=5237 A0 move_to(target_zone=0) -> pending +5t [T 13.36 P 0.00 B 12.97]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=8 observe=20 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=1800-3600 dispatch=24 observe=134 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:14
t=3600-5400 dispatch=27 observe=233 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:16
t=3973-4170 longest consecutive observe run: 33 turns, 197 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=7 A0 observe() -> ok +6t [T 19.97 P 24.94 B 19.99]
t=17 A1 observe() -> ok +10t [T 19.94 P 24.86 B 19.97]
t=33 A0 move_to(target_zone=1) -> pending +16t [T 19.87 P 24.73 B 19.94]
t=41 A1 move_to(target_zone=3) -> pending +7t [T 19.84 P 24.66 B 19.93]
t=57 A0 observe() -> ok +15t [T 19.79 P 24.54 B 19.90]
t=65 A1 observe() -> ok +8t [T 19.76 P 24.48 B 19.89]
t=77 A0 observe() -> ok +12t [T 19.71 P 24.38 B 19.87]
t=99 A1 observe() -> ok +22t [T 19.63 P 24.21 B 19.83]
t=115 A0 observe() -> ok +16t [T 19.57 P 24.08 B 19.80]
t=123 A1 observe() -> ok +8t [T 19.54 P 24.02 B 19.79]
t=132 A0 observe() -> ok +9t [T 19.51 P 23.94 B 19.77]
t=141 A1 observe() -> ok +9t [T 19.47 P 23.87 B 19.76]
t=153 A0 observe() -> ok +12t [T 19.43 P 23.78 B 19.74]
t=203 A0 observe() -> ok +50t [T 19.24 P 23.38 B 19.65]
t=220 A1 observe() -> ok +17t [T 19.18 P 23.24 B 19.62]
t=252 A0 observe() -> ok +32t [T 19.06 P 22.99 B 19.57]
t=265 A1 observe() -> ok +13t [T 19.01 P 22.88 B 19.54]
t=279 A1 gather(resource_type=CryoCrystal) -> started +14t STALE(arrival_bet,age=None) [T 18.95 P 22.76 B 19.52]
t=345 A0 observe() -> ok +65t [T 18.71 P 22.24 B 19.41]
t=426 A0 gather(resource_type=GeothermalOre) -> started +81t STALE(arrival_bet,age=None) [T 18.40 P 21.59 B 19.26]
t=443 A0 observe() -> ok +16t [T 18.34 P 21.46 B 19.24]
t=592 A0 move_to(target_zone=0) -> pending +149t STALE(ended,age=None) [T 17.78 P 20.26 B 18.98]
t=679 A1 observe() -> ok +86t [T 17.45 P 19.57 B 18.83]
t=897 A1 move_to(target_zone=0) -> pending +218t STALE(ended,age=None) [T 16.63 P 17.82 B 18.45]
t=1131 A0 observe() -> ok +233t [T 15.76 P 15.96 B 18.05]
t=1202 A0 process(input_slot=0,station=0) -> started +71t STALE(arrival_bet,age=None) [T 15.49 P 15.38 B 17.93]
t=1660 A0 observe() -> ok +457t [T 13.78 P 11.73 B 17.14]
t=1769 A0 deposit(target=0,slot=1) -> success +109t STALE(ended,age=None) [T 16.36 P 10.85 B 16.95]
t=1931 A0 observe() -> ok +161t [T 15.76 P 9.56 B 16.67]
t=1953 A1 observe() -> ok +22t [T 15.68 P 9.39 B 16.63]
t=2002 A1 process(input_slot=0,station=0) -> started +49t STALE(arrival_bet,age=None) [T 15.49 P 8.99 B 16.55]
t=2012 A0 observe() -> ok +9t [T 15.46 P 8.91 B 16.53]
t=2034 A1 observe() -> ok +22t [T 15.37 P 8.74 B 16.49]
t=2135 A1 deposit(target=0,slot=1) -> success +101t STALE(ended,age=None) [T 14.99 P 10.92 B 16.32]
t=2182 A0 observe() -> ok +46t [T 14.82 P 10.55 B 16.24]
t=2220 A0 move_to(target_zone=1) -> pending +38t STALE(ended,age=None) [T 14.67 P 10.24 B 16.17]
t=2246 A1 observe() -> ok +25t [T 14.58 P 10.04 B 16.13]
t=2270 A1 move_to(target_zone=2) -> pending +24t STALE(ended,age=None) [T 14.48 P 9.84 B 16.08]
t=2284 A0 observe() -> ok +13t [T 14.44 P 9.74 B 16.06]
t=2323 A1 observe() -> ok +39t [T 14.29 P 9.43 B 15.99]
t=2351 A0 observe() -> ok +28t [T 14.18 P 9.20 B 15.95]
t=2449 A1 observe() -> ok +98t [T 13.82 P 8.42 B 15.78]
t=2528 A1 gather(resource_type=GeothermalOre) -> started +79t STALE(arrival_bet,age=None) [T 13.52 P 7.78 B 15.64]
t=2551 A0 observe() -> ok +22t [T 13.43 P 7.60 B 15.60]
t=2563 A1 observe() -> ok +12t [T 13.39 P 7.51 B 15.58]
t=2572 A0 observe() -> ok +9t [T 13.36 P 7.44 B 15.57]
t=2583 A0 observe() -> ok +11t [T 13.31 P 7.35 B 15.55]
t=2599 A0 gather(resource_type=XenofloraSample) -> started +16t STALE(arrival_bet,age=None) [T 13.25 P 7.21 B 15.52]
t=2610 A1 observe() -> ok +10t [T 13.21 P 7.13 B 15.50]
t=2623 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=None) [T 13.16 P 7.02 B 15.48]
t=2634 A0 observe() -> ok +10t [T 13.12 P 6.94 B 15.46]
t=2643 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=None) [T 13.09 P 6.86 B 15.44]
t=2653 A0 observe() -> ok +9t [T 13.05 P 6.79 B 15.43]
t=2662 A1 observe() -> ok +9t [T 13.02 P 6.72 B 15.41]
t=2682 A0 observe() -> ok +20t [T 12.94 P 6.56 B 15.38]
t=2690 A1 observe() -> ok +8t [T 12.91 P 6.49 B 15.36]
t=2697 A0 observe() -> ok +7t [T 12.89 P 6.44 B 15.35]
t=2706 A1 observe() -> ok +9t [T 12.85 P 6.37 B 15.33]
t=2716 A0 observe() -> ok +10t [T 12.82 P 6.29 B 15.32]
t=2727 A1 observe() -> ok +11t [T 12.77 P 6.20 B 15.30]
t=2735 A0 observe() -> ok +8t [T 12.74 P 6.13 B 15.28]
t=2752 A1 observe() -> ok +17t [T 12.68 P 6.00 B 15.25]
t=2760 A0 observe() -> ok +8t [T 12.65 P 5.93 B 15.24]
t=2776 A1 observe() -> ok +16t [T 12.59 P 5.81 B 15.21]
t=2785 A0 observe() -> ok +9t [T 12.56 P 5.73 B 15.20]
t=2792 A1 observe() -> ok +7t [T 12.53 P 5.68 B 15.19]
t=2801 A0 observe() -> ok +9t [T 12.50 P 5.61 B 15.17]
t=2809 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 12.46 P 5.53 B 15.15]
t=2818 A0 observe() -> ok +8t [T 12.43 P 5.47 B 15.14]
t=2825 A1 observe() -> ok +7t [T 12.41 P 5.41 B 15.13]
t=2832 A0 observe() -> ok +7t [T 12.38 P 5.36 B 15.12]
t=2839 A1 observe() -> ok +7t [T 12.35 P 5.30 B 15.10]
t=2847 A1 observe() -> ok +8t [T 12.32 P 5.24 B 15.09]
t=2853 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 14.30 P 5.18 B 15.08]
t=2860 A0 observe() -> ok +6t [T 14.28 P 5.13 B 15.07]
t=2867 A1 observe() -> ok +7t [T 14.25 P 5.08 B 15.06]
t=2873 A0 observe() -> ok +6t [T 14.23 P 5.03 B 15.05]
t=2882 A1 observe() -> ok +9t [T 14.19 P 4.96 B 15.03]
t=2890 A0 observe() -> ok +8t [T 14.16 P 4.89 B 15.02]
t=2896 A1 observe() -> ok +6t [T 14.14 P 4.85 B 15.01]
t=2902 A0 observe() -> ok +6t [T 14.12 P 4.80 B 15.00]
t=2910 A1 move_to(target_zone=2) -> pending +8t STALE(ended,age=None) [T 14.08 P 4.73 B 14.98]
t=2917 A0 observe() -> ok +6t [T 14.06 P 4.68 B 14.97]
t=2924 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 14.03 P 4.61 B 14.96]
t=2932 A0 observe() -> ok +7t [T 14.01 P 4.56 B 14.94]
t=2938 A1 observe() -> ok +6t [T 13.98 P 4.51 B 14.93]
t=2944 A0 observe() -> ok +6t [T 13.96 P 4.46 B 14.92]
t=2951 A1 observe() -> ok +7t [T 13.93 P 4.41 B 14.91]
t=2959 A0 observe() -> ok +8t [T 13.90 P 4.34 B 14.90]
t=2965 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 13.88 P 4.29 B 16.89]
t=2972 A0 observe() -> ok +6t [T 13.86 P 4.24 B 16.87]
t=2978 A1 observe() -> ok +6t [T 13.83 P 4.19 B 16.86]
t=2985 A0 observe() -> ok +7t [T 13.81 P 4.13 B 16.85]
t=2992 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 13.78 P 4.07 B 16.84]
t=3000 A1 observe() -> ok +7t [T 13.75 P 4.01 B 16.83]
t=3007 A1 observe() -> ok +7t [T 13.72 P 3.96 B 16.81]
t=3015 A0 observe() -> ok +8t [T 13.69 P 3.89 B 16.80]
t=3021 A1 observe() -> ok +6t [T 13.67 P 3.85 B 16.79]
t=3027 A0 observe() -> ok +6t [T 13.65 P 3.80 B 16.78]
t=3034 A1 observe() -> ok +7t [T 13.62 P 3.74 B 16.77]
t=3041 A1 observe() -> ok +7t [T 13.60 P 3.69 B 16.76]
t=3047 A0 observe() -> ok +6t [T 13.57 P 3.64 B 16.75]
t=3053 A1 observe() -> ok +6t [T 13.55 P 3.59 B 16.74]
t=3059 A0 observe() -> ok +6t [T 13.53 P 3.54 B 16.72]
t=3065 A1 observe() -> ok +6t [T 13.51 P 3.50 B 16.71]
t=3072 A0 observe() -> ok +7t [T 13.48 P 3.44 B 16.70]
t=3077 A1 observe() -> ok +5t [T 13.46 P 3.40 B 16.69]
t=3083 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 13.44 P 3.34 B 16.68]
t=3090 A1 observe() -> ok +6t [T 13.41 P 3.30 B 16.67]
t=3096 A0 observe() -> ok +6t [T 13.39 P 3.25 B 16.66]
t=3102 A1 observe() -> ok +6t [T 13.37 P 3.20 B 16.65]
t=3109 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 13.34 P 3.14 B 16.64]
t=3115 A0 observe() -> ok +5t [T 13.32 P 3.10 B 16.63]
t=3121 A1 observe() -> ok +6t [T 13.30 P 3.05 B 16.62]
t=3127 A0 observe() -> ok +6t [T 13.27 P 3.00 B 16.61]
t=3135 A1 observe() -> ok +8t [T 13.24 P 2.94 B 16.59]
t=3140 A0 observe() -> ok +5t [T 13.23 P 2.90 B 16.59]
t=3146 A1 observe() -> ok +6t [T 13.20 P 2.85 B 16.57]
t=3152 A0 observe() -> ok +6t [T 13.18 P 2.80 B 16.56]
t=3158 A1 observe() -> ok +6t [T 13.16 P 2.75 B 16.55]
t=3165 A0 observe() -> ok +7t [T 13.13 P 2.70 B 16.54]
t=3172 A1 observe() -> ok +7t [T 13.11 P 2.64 B 16.53]
t=3178 A0 observe() -> ok +6t [T 13.08 P 2.59 B 16.52]
t=3185 A1 observe() -> ok +7t [T 13.06 P 2.54 B 16.51]
t=3192 A0 observe() -> ok +7t [T 13.03 P 2.48 B 16.50]
t=3198 A1 observe() -> ok +6t [T 13.01 P 2.43 B 16.49]
t=3204 A0 observe() -> ok +6t [T 12.99 P 2.38 B 16.47]
t=3212 A1 observe() -> ok +8t [T 12.96 P 2.32 B 16.46]
t=3219 A0 observe() -> ok +7t [T 12.93 P 2.26 B 16.45]
t=3227 A1 observe() -> ok +8t [T 12.90 P 2.20 B 16.44]
t=3233 A0 observe() -> ok +6t [T 12.88 P 2.15 B 16.42]
t=3239 A0 observe() -> ok +6t [T 12.85 P 2.10 B 16.41]
t=3246 A1 observe() -> ok +7t [T 12.83 P 2.05 B 16.40]
t=3252 A0 observe() -> ok +6t [T 12.81 P 2.00 B 16.39]
t=3258 A1 observe() -> ok +6t [T 12.78 P 1.95 B 16.38]
t=3265 A0 observe() -> ok +7t [T 12.76 P 1.90 B 16.37]
t=3271 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 12.73 P 1.84 B 16.36]
t=3278 A1 observe() -> ok +6t [T 12.71 P 1.79 B 16.35]
t=3285 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 12.68 P 1.73 B 16.33]
t=3292 A0 observe() -> ok +6t [T 12.66 P 1.68 B 16.32]
t=3298 A1 observe() -> ok +6t [T 12.63 P 1.63 B 16.31]
t=3304 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 12.61 P 1.58 B 16.30]
t=3312 A1 observe() -> ok +7t [T 12.58 P 1.52 B 16.29]
t=3318 A0 observe() -> ok +6t [T 12.56 P 1.47 B 16.28]
t=3325 A1 observe() -> ok +7t [T 12.53 P 1.42 B 16.27]
t=3331 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 14.51 P 1.36 B 16.25]
t=3338 A0 observe() -> ok +6t [T 14.48 P 1.31 B 16.24]
t=3344 A1 observe() -> ok +6t [T 14.46 P 1.26 B 16.23]
t=3350 A0 observe() -> ok +6t [T 14.44 P 1.22 B 16.22]
t=3357 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 14.41 P 1.15 B 16.21]
t=3364 A0 observe() -> ok +6t [T 14.39 P 1.10 B 16.20]
t=3370 A1 observe() -> ok +6t [T 14.36 P 1.06 B 16.19]
t=3376 A0 observe() -> ok +6t [T 14.34 P 1.01 B 16.18]
t=3382 A1 observe() -> ok +6t [T 14.32 P 0.96 B 16.17]
t=3389 A0 observe() -> ok +7t [T 14.29 P 0.90 B 16.16]
t=3394 A0 observe() -> ok +5t [T 14.27 P 0.86 B 16.15]
t=3400 A1 observe() -> ok +6t [T 14.25 P 0.82 B 16.14]
t=3410 A0 observe() -> ok +10t [T 14.21 P 0.74 B 16.12]
t=3416 A1 observe() -> ok +6t [T 14.19 P 0.69 B 16.11]
t=3424 A0 observe() -> ok +8t [T 14.16 P 0.62 B 16.10]
t=3430 A1 observe() -> ok +6t [T 14.14 P 0.58 B 16.09]
t=3437 A0 observe() -> ok +7t [T 14.11 P 0.52 B 16.07]
t=3445 A1 observe() -> ok +8t [T 14.08 P 0.46 B 16.06]
t=3454 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=None) [T 14.04 P 0.38 B 16.04]
t=3460 A0 observe() -> ok +5t [T 14.03 P 0.34 B 16.03]
t=3467 A1 observe() -> ok +7t [T 14.00 P 0.28 B 16.02]
t=3473 A0 observe() -> ok +6t [T 13.98 P 0.23 B 16.01]
t=3479 A1 observe() -> ok +6t [T 13.95 P 0.19 B 16.00]
t=3485 A0 observe() -> ok +6t [T 13.93 P 0.14 B 15.99]
t=3491 A1 observe() -> ok +6t [T 13.91 P 0.09 B 15.98]
t=3497 A0 observe() -> ok +6t [T 13.89 P 0.04 B 15.97]
t=3504 A1 observe() -> ok +7t [T 13.86 P 0.00 B 15.96]
t=3510 A0 observe() -> ok +6t [T 13.84 P 0.00 B 15.95]
t=3517 A1 observe() -> ok +7t [T 13.81 P 0.00 B 15.94]
t=3523 A0 observe() -> ok +6t [T 13.79 P 0.00 B 15.92]
t=3531 A1 observe() -> ok +8t [T 13.76 P 0.00 B 15.91]
t=3537 A0 observe() -> ok +6t [T 13.74 P 0.00 B 15.90]
t=3544 A1 observe() -> ok +7t [T 13.71 P 0.00 B 15.89]
t=3550 A0 observe() -> ok +6t [T 13.69 P 0.00 B 15.88]
t=3556 A1 observe() -> ok +6t [T 13.67 P 0.00 B 15.87]
t=3563 A1 observe() -> ok +7t [T 13.64 P 0.00 B 15.86]
t=3569 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 13.61 P 0.00 B 15.84]
t=3576 A1 observe() -> ok +6t [T 13.59 P 0.00 B 15.83]
t=3582 A0 observe() -> ok +6t [T 13.57 P 0.00 B 15.82]
t=3588 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 13.54 P 0.00 B 15.81]
t=3595 A1 observe() -> ok +6t [T 13.52 P 0.00 B 15.80]
t=3601 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 13.49 P 0.00 B 15.79]
t=3608 A0 observe() -> ok +6t [T 13.47 P 0.00 B 15.78]
t=3614 A1 observe() -> ok +6t [T 13.45 P 0.00 B 15.77]
t=3620 A0 observe() -> ok +6t [T 13.43 P 0.00 B 15.76]
t=3627 A1 observe() -> ok +7t [T 13.40 P 0.00 B 15.75]
t=3632 A0 observe() -> ok +5t [T 13.38 P 0.00 B 15.74]
t=3638 A1 observe() -> ok +6t [T 13.36 P 0.00 B 15.73]
t=3644 A0 observe() -> ok +6t [T 13.34 P 0.00 B 15.72]
t=3649 A1 observe() -> ok +5t [T 13.32 P 0.00 B 15.71]
t=3655 A0 observe() -> ok +6t [T 13.29 P 0.00 B 15.70]
t=3661 A1 observe() -> ok +6t [T 13.27 P 0.00 B 15.69]
t=3667 A0 observe() -> ok +6t [T 13.25 P 0.00 B 15.68]
t=3674 A1 observe() -> ok +7t [T 13.22 P 0.00 B 15.66]
t=3681 A0 observe() -> ok +7t [T 13.20 P 0.00 B 15.65]
t=3688 A1 observe() -> ok +7t [T 13.17 P 0.00 B 15.64]
t=3695 A0 observe() -> ok +7t [T 13.14 P 0.00 B 15.63]
t=3701 A1 observe() -> ok +6t [T 13.12 P 0.00 B 15.62]
t=3708 A0 observe() -> ok +7t [T 13.10 P 0.00 B 15.61]
t=3714 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.07 P 0.00 B 15.59]
t=3721 A1 observe() -> ok +6t [T 16.05 P 0.00 B 15.58]
t=3727 A0 observe() -> ok +6t [T 16.02 P 0.00 B 15.57]
t=3732 A1 observe() -> ok +5t [T 16.01 P 0.00 B 15.56]
t=3738 A0 observe() -> ok +6t [T 15.98 P 0.00 B 15.55]
t=3745 A1 observe() -> ok +7t [T 15.96 P 0.00 B 15.54]
t=3752 A0 observe() -> ok +7t [T 15.93 P 0.00 B 15.53]
t=3758 A1 observe() -> ok +6t [T 15.91 P 0.00 B 15.52]
t=3763 A0 observe() -> ok +5t [T 15.89 P 0.00 B 15.51]
t=3770 A1 observe() -> ok +7t [T 15.86 P 0.00 B 15.50]
t=3775 A0 observe() -> ok +5t [T 15.84 P 0.00 B 15.49]
t=3781 A1 observe() -> ok +6t [T 15.82 P 0.00 B 15.48]
t=3787 A0 observe() -> ok +6t [T 15.80 P 0.00 B 15.47]
t=3793 A1 observe() -> ok +6t [T 15.78 P 0.00 B 15.46]
t=3799 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 15.75 P 0.00 B 15.45]
t=3806 A0 observe() -> ok +6t [T 15.73 P 0.00 B 15.44]
t=3812 A1 observe() -> ok +6t [T 15.71 P 0.00 B 15.43]
t=3818 A1 observe() -> ok +6t [T 15.68 P 0.00 B 15.42]
t=3824 A0 observe() -> ok +6t [T 15.66 P 0.00 B 15.41]
t=3829 A1 observe() -> ok +5t [T 15.64 P 0.00 B 15.40]
t=3835 A0 observe() -> ok +6t [T 15.62 P 0.00 B 15.39]
t=3841 A1 observe() -> ok +6t [T 15.60 P 0.00 B 15.38]
t=3848 A0 observe() -> ok +7t [T 15.57 P 0.00 B 15.36]
t=3854 A1 observe() -> ok +6t [T 15.55 P 0.00 B 15.35]
t=3860 A0 observe() -> ok +6t [T 15.53 P 0.00 B 15.34]
t=3866 A1 observe() -> ok +6t [T 15.50 P 0.00 B 15.33]
t=3872 A0 observe() -> ok +6t [T 15.48 P 0.00 B 15.32]
t=3879 A1 observe() -> ok +7t [T 15.45 P 0.00 B 15.31]
t=3885 A0 observe() -> ok +6t [T 15.43 P 0.00 B 15.30]
t=3891 A1 observe() -> ok +6t [T 15.41 P 0.00 B 15.29]
t=3897 A1 observe() -> ok +6t [T 15.39 P 0.00 B 15.28]
t=3903 A0 observe() -> ok +6t [T 15.36 P 0.00 B 15.27]
t=3909 A1 observe() -> ok +6t [T 15.34 P 0.00 B 15.26]
t=3915 A1 observe() -> ok +6t [T 15.32 P 0.00 B 15.25]
t=3921 A1 observe() -> ok +6t [T 15.30 P 0.00 B 15.24]
t=3926 A1 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 15.27 P 2.99 B 15.23]
t=3933 A0 observe() -> ok +6t [T 15.25 P 2.94 B 15.22]
t=3940 A1 observe() -> ok +7t [T 15.23 P 2.89 B 15.21]
t=3946 A0 observe() -> ok +6t [T 15.20 P 2.84 B 15.20]
t=3953 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 15.17 P 2.78 B 15.18]
t=3960 A1 observe() -> ok +6t [T 15.15 P 2.73 B 15.17]
t=3966 A1 move_to(target_zone=3) -> pending +6t STALE(ended,age=None) [T 15.12 P 2.67 B 15.16]
t=3973 A0 observe() -> ok +6t [T 15.10 P 2.62 B 15.15]
t=3979 A1 observe() -> ok +6t [T 15.08 P 2.58 B 15.14]
t=3985 A0 observe() -> ok +6t [T 15.06 P 2.53 B 15.13]
t=3992 A0 observe() -> ok +7t [T 15.03 P 2.47 B 15.12]
t=3998 A0 observe() -> ok +6t [T 15.01 P 2.42 B 15.11]
t=4004 A1 observe() -> ok +6t [T 14.99 P 2.38 B 15.10]
t=4010 A0 observe() -> ok +6t [T 14.96 P 2.33 B 15.08]
t=4016 A0 observe() -> ok +6t [T 14.94 P 2.28 B 15.07]
t=4022 A1 observe() -> ok +6t [T 14.92 P 2.23 B 15.06]
t=4028 A0 observe() -> ok +6t [T 14.90 P 2.18 B 15.05]
t=4034 A1 observe() -> ok +6t [T 14.87 P 2.14 B 15.04]
t=4041 A1 observe() -> ok +7t [T 14.85 P 2.08 B 15.03]
t=4047 A0 observe() -> ok +6t [T 14.82 P 2.03 B 15.02]
t=4052 A1 observe() -> ok +5t [T 14.81 P 1.99 B 15.01]
t=4058 A0 observe() -> ok +6t [T 14.78 P 1.94 B 15.00]
t=4064 A1 observe() -> ok +6t [T 14.76 P 1.90 B 14.99]
t=4070 A0 observe() -> ok +6t [T 14.74 P 1.85 B 14.98]
t=4076 A1 observe() -> ok +6t [T 14.72 P 1.80 B 14.97]
t=4082 A0 observe() -> ok +6t [T 14.69 P 1.75 B 14.96]
t=4088 A1 observe() -> ok +6t [T 14.67 P 1.70 B 14.95]
t=4095 A0 observe() -> ok +7t [T 14.64 P 1.65 B 14.94]
t=4102 A1 observe() -> ok +7t [T 14.62 P 1.59 B 14.93]
t=4108 A0 observe() -> ok +6t [T 14.60 P 1.54 B 14.92]
t=4115 A1 observe() -> ok +7t [T 14.57 P 1.49 B 14.90]
t=4121 A0 observe() -> ok +6t [T 14.55 P 1.44 B 14.89]
t=4127 A0 observe() -> ok +6t [T 14.52 P 1.39 B 14.88]
t=4133 A1 observe() -> ok +6t [T 14.50 P 1.35 B 14.87]
t=4139 A0 observe() -> ok +6t [T 14.48 P 1.30 B 14.86]
t=4145 A1 observe() -> ok +6t [T 14.46 P 1.25 B 14.85]
t=4152 A1 observe() -> ok +7t [T 14.43 P 1.19 B 14.84]
t=4158 A0 observe() -> ok +6t [T 14.41 P 1.15 B 14.83]
t=4163 A1 observe() -> ok +5t [T 14.39 P 1.11 B 14.82]
t=4170 A1 observe() -> ok +7t [T 14.36 P 1.05 B 14.81]
t=4175 A1 gather(resource_type=CryoCrystal) -> started +5t STALE(arrival_bet,age=None) [T 14.34 P 1.00 B 14.80]
t=4183 A1 observe() -> ok +7t [T 14.31 P 0.95 B 14.79]
t=4189 A0 observe() -> ok +6t [T 14.29 P 0.90 B 14.78]
t=4196 A1 observe() -> ok +7t [T 14.27 P 0.84 B 14.76]
t=4201 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=None) [T 14.24 P 0.79 B 14.75]
t=4208 A0 observe() -> ok +6t [T 14.22 P 0.75 B 14.74]
t=4214 A1 observe() -> ok +6t [T 14.20 P 0.70 B 14.73]
t=4220 A0 observe() -> ok +6t [T 14.18 P 0.65 B 14.72]
t=4226 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 14.15 P 0.59 B 14.71]
t=4234 A0 observe() -> ok +7t [T 14.12 P 0.54 B 14.70]
t=4239 A1 observe() -> ok +5t [T 14.10 P 0.50 B 14.69]
t=4245 A0 observe() -> ok +6t [T 14.08 P 0.45 B 14.68]
t=4251 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.06 P 0.39 B 14.67]
t=4261 A1 observe() -> ok +9t [T 14.02 P 0.32 B 14.65]
t=4267 A0 observe() -> ok +6t [T 14.00 P 0.27 B 14.64]
t=4273 A1 observe() -> ok +6t [T 13.98 P 0.23 B 14.63]
t=4279 A0 observe() -> ok +6t [T 13.95 P 0.18 B 14.62]
t=4285 A1 observe() -> ok +6t [T 13.93 P 0.13 B 14.61]
t=4291 A0 observe() -> ok +6t [T 13.91 P 0.08 B 14.60]
t=4298 A1 observe() -> ok +7t [T 13.88 P 0.03 B 14.59]
t=4304 A0 observe() -> ok +6t [T 13.86 P 0.00 B 14.58]
t=4310 A1 observe() -> ok +6t [T 13.84 P 0.00 B 14.57]
t=4316 A0 observe() -> ok +6t [T 13.82 P 0.00 B 14.56]
t=4322 A1 observe() -> ok +6t [T 13.79 P 0.00 B 14.55]
t=4328 A0 observe() -> ok +6t [T 13.77 P 0.00 B 14.54]
t=4334 A1 observe() -> ok +6t [T 13.75 P 0.00 B 14.53]
t=4340 A1 observe() -> ok +6t [T 13.73 P 0.00 B 14.52]
t=4347 A0 observe() -> ok +7t [T 13.70 P 0.00 B 14.50]
t=4354 A1 observe() -> ok +7t [T 13.67 P 0.00 B 14.49]
t=4360 A0 observe() -> ok +6t [T 13.65 P 0.00 B 14.48]
t=4367 A1 observe() -> ok +7t [T 13.62 P 0.00 B 14.47]
t=4372 A0 observe() -> ok +5t [T 13.61 P 0.00 B 14.46]
t=4379 A1 observe() -> ok +7t [T 13.58 P 0.00 B 14.45]
t=4386 A0 observe() -> ok +7t [T 13.55 P 0.00 B 14.44]
t=4392 A1 observe() -> ok +6t [T 13.53 P 0.00 B 14.43]
t=4398 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 13.50 P 0.00 B 14.41]
t=4405 A0 observe() -> ok +6t [T 13.48 P 0.00 B 14.40]
t=4411 A1 observe() -> ok +6t [T 13.46 P 0.00 B 14.39]
t=4418 A0 observe() -> ok +7t [T 13.43 P 0.00 B 14.38]
t=4425 A1 observe() -> ok +7t [T 13.41 P 0.00 B 14.37]
t=4430 A0 observe() -> ok +5t [T 13.39 P 0.00 B 14.36]
t=4436 A1 observe() -> ok +6t [T 13.37 P 0.00 B 14.35]
t=4442 A0 observe() -> ok +6t [T 13.34 P 0.00 B 14.34]
t=4448 A1 observe() -> ok +6t [T 13.32 P 0.00 B 14.33]
t=4454 A0 observe() -> ok +6t [T 13.30 P 0.00 B 14.32]
t=4461 A1 observe() -> ok +7t [T 13.27 P 0.00 B 14.31]
t=4467 A0 observe() -> ok +6t [T 13.25 P 0.00 B 14.30]
t=4474 A1 observe() -> ok +7t [T 13.22 P 0.00 B 14.28]
t=4480 A0 observe() -> ok +6t [T 13.20 P 0.00 B 14.27]
t=4486 A1 observe() -> ok +6t [T 13.18 P 0.00 B 14.26]
t=4492 A0 observe() -> ok +6t [T 13.16 P 0.00 B 14.25]
t=4498 A1 observe() -> ok +6t [T 13.13 P 0.00 B 14.24]
t=4505 A0 observe() -> ok +7t [T 13.11 P 0.00 B 14.23]
t=4511 A1 observe() -> ok +6t [T 13.08 P 0.00 B 14.22]
t=4516 A0 observe() -> ok +5t [T 13.07 P 0.00 B 14.21]
t=4522 A1 observe() -> ok +6t [T 13.04 P 0.00 B 14.20]
t=4528 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 13.02 P 2.99 B 14.19]
t=4535 A0 observe() -> ok +6t [T 12.99 P 2.94 B 14.18]
t=4542 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 12.96 P 2.88 B 14.17]
t=4548 A1 observe() -> ok +5t [T 12.95 P 2.84 B 14.16]
t=4555 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 12.92 P 2.78 B 14.14]
t=4561 A0 observe() -> ok +5t [T 12.90 P 2.74 B 14.13]
t=4567 A1 observe() -> ok +6t [T 12.87 P 2.69 B 14.12]
t=4573 A0 observe() -> ok +6t [T 12.85 P 2.64 B 14.11]
t=4579 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 15.83 P 2.58 B 14.10]
t=4585 A0 observe() -> ok +5t [T 15.81 P 2.54 B 14.09]
t=4590 A1 observe() -> ok +5t [T 15.79 P 2.50 B 14.08]
t=4597 A0 observe() -> ok +7t [T 15.76 P 2.45 B 14.07]
t=4602 A1 observe() -> ok +5t [T 15.74 P 2.41 B 14.06]
t=4608 A0 observe() -> ok +6t [T 15.72 P 2.36 B 14.05]
t=4615 A1 observe() -> ok +7t [T 15.69 P 2.30 B 14.04]
t=4621 A0 observe() -> ok +6t [T 15.67 P 2.26 B 14.03]
t=4627 A1 observe() -> ok +6t [T 15.65 P 2.21 B 14.02]
t=4633 A0 observe() -> ok +6t [T 15.63 P 2.16 B 14.01]
t=4640 A1 observe() -> ok +7t [T 15.60 P 2.10 B 14.00]
t=4647 A0 observe() -> ok +7t [T 15.57 P 2.05 B 13.99]
t=4652 A1 observe() -> ok +5t [T 15.56 P 2.01 B 13.98]
t=4658 A0 observe() -> ok +6t [T 15.53 P 1.96 B 13.97]
t=4664 A1 observe() -> ok +6t [T 15.51 P 1.91 B 13.96]
t=4670 A0 observe() -> ok +6t [T 15.49 P 1.86 B 13.95]
t=4676 A1 observe() -> ok +6t [T 15.47 P 1.82 B 13.94]
t=4682 A0 observe() -> ok +6t [T 15.44 P 1.77 B 13.93]
t=4688 A1 observe() -> ok +6t [T 15.42 P 1.72 B 13.91]
t=4694 A0 observe() -> ok +6t [T 15.40 P 1.67 B 13.90]
t=4700 A1 observe() -> ok +6t [T 15.38 P 1.62 B 13.89]
t=4708 A0 observe() -> ok +8t [T 15.35 P 1.56 B 13.88]
t=4713 A1 observe() -> ok +5t [T 15.33 P 1.52 B 13.87]
t=4719 A0 observe() -> ok +6t [T 15.30 P 1.47 B 13.86]
t=4725 A1 observe() -> ok +6t [T 15.28 P 1.42 B 13.85]
t=4731 A0 observe() -> ok +6t [T 15.26 P 1.38 B 13.84]
t=4737 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 15.23 P 1.32 B 13.83]
t=4747 A0 observe() -> ok +9t [T 15.20 P 1.25 B 13.81]
t=4753 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 15.17 P 1.19 B 13.80]
t=4760 A1 observe() -> ok +6t [T 15.15 P 1.15 B 13.79]
t=4767 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.12 P 1.08 B 13.78]
t=4774 A1 observe() -> ok +6t [T 15.10 P 1.03 B 13.77]
t=4782 A0 observe() -> ok +8t [T 15.07 P 0.97 B 13.75]
t=4788 A1 observe() -> ok +6t [T 15.05 P 0.92 B 13.74]
t=4794 A0 observe() -> ok +6t [T 15.02 P 0.87 B 13.73]
t=4800 A1 observe() -> ok +6t [T 15.00 P 0.83 B 13.72]
t=4806 A0 observe() -> ok +6t [T 14.98 P 0.78 B 13.71]
t=4813 A1 observe() -> ok +7t [T 14.95 P 0.72 B 13.70]
t=4819 A0 observe() -> ok +6t [T 14.93 P 0.67 B 13.69]
t=4824 A1 observe() -> ok +5t [T 14.91 P 0.63 B 13.68]
t=4833 A0 observe() -> ok +9t [T 14.88 P 0.56 B 13.66]
t=4839 A1 observe() -> ok +6t [T 14.85 P 0.51 B 13.65]
t=4847 A0 observe() -> ok +8t [T 14.82 P 0.45 B 13.64]
t=4853 A1 observe() -> ok +6t [T 14.80 P 0.40 B 13.63]
t=4859 A1 observe() -> ok +6t [T 14.78 P 0.35 B 13.62]
t=4865 A0 observe() -> ok +6t [T 14.76 P 0.31 B 13.61]
t=4873 A1 observe() -> ok +8t [T 14.73 P 0.24 B 13.60]
t=4879 A0 observe() -> ok +6t [T 14.70 P 0.19 B 13.59]
t=4888 A1 observe() -> ok +9t [T 14.67 P 0.12 B 13.57]
t=4894 A0 observe() -> ok +6t [T 14.65 P 0.07 B 13.56]
t=4901 A0 move_to(target_zone=0) -> pending +7t [T 14.62 P 0.01 B 13.55]
t=4908 A1 observe() -> ok +6t [T 14.60 P 0.00 B 13.54]
t=4913 A0 observe() -> ok +5t [T 14.58 P 0.00 B 13.53]
t=4919 A1 observe() -> ok +6t [T 14.55 P 0.00 B 13.52]
t=4926 A0 observe() -> ok +7t [T 14.53 P 0.00 B 13.50]
t=4932 A1 observe() -> ok +6t [T 14.51 P 0.00 B 13.49]
t=4938 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 14.48 P 0.00 B 13.48]
t=4945 A1 observe() -> ok +6t [T 14.46 P 0.00 B 13.47]
t=4950 A0 observe() -> ok +5t [T 14.44 P 0.00 B 13.46]
t=4957 A0 observe() -> ok +7t [T 14.41 P 0.00 B 13.45]
t=4963 A1 observe() -> ok +6t [T 14.39 P 0.00 B 13.44]
t=4969 A0 observe() -> ok +6t [T 14.37 P 0.00 B 13.43]
t=4975 A1 observe() -> ok +6t [T 14.34 P 0.00 B 13.42]
t=4981 A0 observe() -> ok +6t [T 14.32 P 0.00 B 13.41]
t=4987 A1 observe() -> ok +6t [T 14.30 P 0.00 B 13.40]
t=4993 A1 observe() -> ok +6t [T 14.28 P 0.00 B 13.39]
t=5000 A0 observe() -> ok +7t [T 14.25 P 0.00 B 13.38]
t=5006 A0 observe() -> ok +6t [T 14.23 P 0.00 B 13.37]
t=5013 A1 observe() -> ok +7t [T 14.20 P 0.00 B 13.35]
t=5019 A0 observe() -> ok +6t [T 14.18 P 0.00 B 13.34]
t=5025 A1 observe() -> ok +6t [T 14.16 P 0.00 B 13.33]
t=5031 A0 observe() -> ok +6t [T 14.13 P 0.00 B 13.32]
t=5037 A1 observe() -> ok +6t [T 14.11 P 0.00 B 13.31]
t=5043 A0 observe() -> ok +6t [T 14.09 P 0.00 B 13.30]
t=5050 A1 observe() -> ok +7t [T 14.06 P 0.00 B 13.29]
t=5056 A0 observe() -> ok +6t [T 14.04 P 0.00 B 13.28]
t=5062 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +6t STALE(ended,age=None) [T 14.01 P 0.00 B 13.27]
t=5069 A0 observe() -> ok +6t [T 13.99 P 0.00 B 13.26]
t=5076 A0 observe() -> ok +7t [T 13.97 P 0.00 B 13.25]
t=5083 A0 observe() -> ok +7t [T 13.94 P 0.00 B 13.23]
t=5089 A1 observe() -> ok +6t [T 13.92 P 0.00 B 13.22]
t=5095 A0 observe() -> ok +6t [T 13.89 P 0.00 B 13.21]
t=5103 A1 move_to(target_zone=2) -> pending +8t STALE(ended,age=None) [T 13.86 P 0.00 B 13.20]
t=5111 A0 observe() -> ok +7t [T 13.83 P 0.00 B 13.19]
t=5118 A1 observe() -> ok +7t [T 13.81 P 0.00 B 13.17]
t=5125 A0 observe() -> ok +7t [T 13.78 P 0.00 B 13.16]
t=5137 A1 move_to(target_zone=1) -> pending +12t [T 13.73 P 0.00 B 13.14]
t=5145 A0 observe() -> ok +7t [T 13.71 P 0.00 B 13.13]
t=5151 A1 observe() -> ok +6t [T 13.68 P 0.00 B 13.12]
t=5158 A0 observe() -> ok +7t [T 13.66 P 0.00 B 13.10]
t=5167 A1 observe() -> ok +9t [T 13.62 P 0.00 B 13.09]
t=5173 A0 observe() -> ok +6t [T 13.60 P 0.00 B 13.08]
t=5180 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.57 P 0.00 B 13.06]
t=5187 A1 observe() -> ok +6t [T 13.55 P 0.00 B 13.05]
t=5193 A1 move_to(target_zone=0) -> pending +6t [T 13.52 P 0.00 B 13.04]
t=5202 A0 observe() -> ok +8t [T 13.49 P 0.00 B 13.03]
t=5208 A1 observe() -> ok +6t [T 13.47 P 0.00 B 13.02]
t=5216 A0 observe() -> ok +8t [T 13.44 P 0.00 B 13.00]
t=5224 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 13.41 P 0.00 B 12.99]
t=5232 A0 observe() -> ok +7t [T 13.38 P 0.00 B 12.98]
t=5237 A0 move_to(target_zone=0) -> pending +5t [T 13.36 P 0.00 B 12.97]
t=5245 A0 observe() -> ok +7t [T 13.33 P 0.00 B 12.95]
t=5251 A1 observe() -> ok +6t [T 13.31 P 0.00 B 12.94]
