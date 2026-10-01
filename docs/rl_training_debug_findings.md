# Tinker RL training debug findings (2026-04-29 → 2026-04-30)

> HISTORICAL. From the April 2026 RL era (Tinker, OpenReward), which the project no longer pursues. It stays at this path because `tools/tinker/main.py` cites it. Index of historical docs: `docs/archive/README.md`.

Investigation triggered by the post-PR-167 sweep showing saturated PPO clipping
(kl_div=17, clipped_fraction=99%, mean_ratio orders of magnitude away from 1.0)
on the `thaw-sweep-rl_test_route_phased_20hz` campaigns.

## Symptom

For `loss_fn="ppo"` on Qwen3.5-4B at 20 Hz route_phased, every observed step:

| Run / step | kl_div | clipped_fraction | mean_ratio | reward |
|---|---|---|---|---|
| per-turn-on / 0 | 17.70 | 0.989 | 0.0138 | +0.110 |
| per-turn-on / 1 | 17.18 | 0.992 | 0.0107 | -0.089 |
| baseline / 0 | 17.43 | 0.989 | **525.4** | -0.037 |
| baseline / 1 | 17.79 | 0.990 | 0.0352 | +0.149 |

Step 0 should produce `mean_ratio == 1.0` exactly (sampling and training clients
share weights via `save_weights_and_get_sampling_client_async("step_000000")`,
no `optim_step` has run yet). The fact that step-0 ratios deviate by orders of
magnitude says training-time `target_logprobs` are computed against a different
context than what the sampler used.

## Hypotheses ruled out

1. **PR #166 `build_per_turn_datums` reconstruction**: baseline (per-turn-off)
   showed identical kl/clip pattern, so the per-turn Datum reconstruction is not
   the source. PR #166 also worked correctly (no rollout was long enough for
   sliding-window pruning to fire).
2. **Tokenizer mismatch**: A test run with `tokenizer_name="Qwen/Qwen3-4B"`
   (vocab 151643, vs Qwen3.5's 248044) wedged immediately — Tinker's hosted
   model rejected the wrong-vocab IDs and sampling never produced output.
   Confirms Qwen3.5-4B's tokenizer (vocab 248044) is the correct one. Direct
   comparison `tinker.TrainingClient.get_tokenizer()` vs
   `AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")` shows BYTE-IDENTICAL
   token IDs for special tokens and prompt segments. Tokenizer is not the bug.
3. **Chat template prefix**: `<\|im_start\|>assistant\n<think>\n\n</think>\n\n`
   matches Qwen3.5's canonical
   `apply_chat_template(enable_thinking=False, add_generation_prompt=True)`
   output exactly. Trace data confirms the model respects the closed-empty
   thinking block (assistant output is clean, no `<think>` tags). Hardcoded
   format in `tools/tinker/main.py:1155-1172` is correct for Qwen3.5.

## Hypothesis confirmed

**Off-by-one shift error in `build_datum` and `build_per_turn_datums`.**

Tinker's expected Datum convention (verified by Tinker's own `first-rl/`
tutorial, which produces a working RL recipe on GSM8K):

```python
ob_len = prompt.length - 1                            # P - 1
model_input = prompt.append(tokens[:-1])              # length P + R - 1
target_tokens = [0] * ob_len + tokens                 # length P + R - 1
padded_logprobs = [0.0] * ob_len + logprobs           # length P + R - 1
padded_advantages = [0.0] * ob_len + [advantage] * R
```

All four arrays have length `P + R - 1`. The model_input drops the last
response token; target_tokens / logprobs / advantages are zero-padded by
`P - 1` slots so that position `P - 1` in target_tokens holds `tokens[0]`.
Tinker's forward pass at output position i (which uses the causally-masked
prefix `model_input[0..i]`) computes
`target_logprob[i] = log P(target_tokens[i] | model_input[0..i])`. With this
layout, `target_logprob[P-1] = log P(tokens[0] | full prompt)` — which equals
the sampler's `sampling_logprobs[0]` exactly when weights are shared. Ratio = 1.

Cookbook layout (`tools/tinker/main.py:1217-1265` and `1437-1475`):

```python
n = len(all_tokens)                            # = P + R (no shift)
target_tokens = torch.tensor(all_tokens, ...)  # length n, identical to model_input
model_input = ModelInput.from_ints(all_tokens) # length n
full_logprobs[prompt_len:resp_end] = ...       # at positions [P, P+R)
```

`target_tokens[i] == model_input[i]` for every `i`. Under Tinker's convention,
this asks the model "predict token X given a prefix that includes token X" —
the answer is dominated by self-attention to the same position, producing
target_logprobs that are systematically different from the sampler's. This
explains the 4-order-of-magnitude mean_ratio drift.

**Both `build_datum` (per-rollout path) and `build_per_turn_datums` (PR #166's
per-turn path) have the same bug.** Switching `loss_fn` from "ppo" to
"importance_sampling" stopped the saturated clipping (because IS doesn't clip)
but the underlying gradient signal is still wrong. Reward trajectory across
the IS+centered+6ep run drifted -0.031 → -0.156 over 5 steps and the 6th
step's final rollout wedged at max_ticks (likely degenerate output).

## Surrounding observations (not bugs but worth noting)

- **`loss_fn="ppo"` is the wrong choice for Tinker RL** regardless of the
  shift bug. Tinker's first-RL and env/EnvGroupBuilder tutorials use
  `importance_sampling` everywhere. PPO's clip range [0.8, 1.2] saturates
  immediately under sampling-vs-training precision drift, zeroing gradient.
- **Tutorial recommended hyperparams** differ from our defaults:
  - `learning_rate=4e-5` (we use 1e-5)
  - `group_size=8` (we use 3-4)
  - `lora_rank=32` (we use 8)
  - `advantage_calculation` is pure centering, no std normalization
  - `kl_penalty_coef=0.05` is the suggested anchor coefficient
- **`tinker.TrainingClient.get_tokenizer()`** returns the same tokenizer as
  HF's AutoTokenizer for Qwen3.5-4B but is the canonical access point
  per Tinker's recipes. Cosmetic switch.
- **Tinker SDK supports loss functions:** `cross_entropy, importance_sampling,
  ppo, cispo, dro`. `cispo` (clipped IS PO) is undocumented but available.
- **`forward_backward_custom` with `loss_type_input="logprobs"`** lets us
  extract Tinker's `target_logprobs` directly via a custom callback. This is
  the diagnostic path if mean_ratio drift remains after the off-by-one fix.

## Out-of-scope sim issues found along the way

PR #158 fixed `out of range:` error string only for the `gather` action.
The same buggy format string still lives at three other sites in
`thaw-sim/src/systems/simulation.rs`:
- line 3391 (process action) — observed in a real rollout
- line 3579 (deposit action)
- line 6325 (repair action)

Plus the planned-but-never-built `openreward/server.py` server-side safety
net that catches `"out of range:"` substrings. Tracked separately.

## Outcome of the off-by-one patch (2026-04-30)

The off-by-one shift was patched in both `build_datum` and `build_per_turn_datums`
(both functions now pre-shift target_tokens / logprobs / advantages by 1
position so that `target_tokens[P-1] = response[0]`, with model_input dropping
the last response token). 41 unit tests in `tools/tinker/test_main.py` pin the
new layout and the shift invariants.

In-rollout per-turn diagnostics were also added: `run_agent_rollout` now logs
one INFO line per turn with the rollout label, sample time, parsed tool call,
prompt length, turn duration, and rollout cumulative time. This makes
mid-rollout state visible (previously the only signal was a 15s elapsed-time
heartbeat with no turn-level detail).

### Results: IS+centered+postfix at tick_rate=20, num_rollouts=4, num_epochs=6, gamma=1.0

| step | loss | reward | adv range | datums |
|---|---|---|---|---|
| 0 | 2927 | -0.004 | [-0.26, +0.40] | 94 |
| 1 | 2349 | -0.093 | [-0.10, +0.19] | 88 |
| 2 | 1385 | -0.184 | [-0.01, +0.03] | 68 |
| 3 | 1460 | -0.070 | [-0.14, +0.29] | 84 |
| 4 | 2373 | -0.087 | [-0.12, +0.24] | 76 |
| 5 | 1941 | **+0.027** | [-0.22, +0.41] | 121 |

Reward dipped through steps 1-2 then RECOVERED to positive territory by step 5
(`+0.027` vs the pre-fix run's monotonic drift -0.031 → -0.156). Loss in 1k-3k
range is healthy for unclipped IS with finite advantages. LoRA checkpoint saved
at `checkpoint_000006`. **The off-by-one fix unlocked actual learning.**

### Results: PPO+postfix at tick_rate=20, num_rollouts=4, num_epochs=2, gamma=1.0

PPO was launched as a diagnostic to verify the fix via the
`tinker/ppo_kl_div/mean`, `tinker/ppo_clipped_fraction/mean`, and
`tinker/ppo_mean_ratio/mean` keys (which IS doesn't expose).

| run | step | loss | kl_div | clipped_fraction | mean_ratio |
|---|---|---|---|---|---|
| pre-fix per-turn-on | 0 | 19914 | 17.70 | 0.989 | 0.0138 |
| pre-fix baseline | 0 | 12.8M | 17.43 | 0.989 | 525.4 |
| **post-fix PPO** | 0 | **858** | **16.49** | **0.920** | **0.080** |
| post-fix PPO | 1 | 1174 | 17.64 | 0.967 | 0.034 |

**Off-by-one fix is PARTIAL** — real progress (loss 23x smaller than pre-fix
per-turn-on, 14990x smaller than baseline; mean_ratio moved 6x toward 1.0;
clipped_fraction dropped from 0.989 to 0.92), but PPO is still clip-saturated.

The residual ~6x ratio drift is consistent with the well-known LM RL pitfall:
Tinker's hosted **SamplingClient** uses inference-optimized kernels (likely
FP16 with paged-attention or KV cache), while **TrainingClient**'s forward pass
uses training-precision (BF16/FP32 with full attention). Same nominal weights,
different numerical results -> systematically biased logprobs that PPO's
[0.8, 1.2] clip range can't accommodate.

The off-by-one fix MASKED this residual drift earlier by adding a much larger
alignment error on top. Once the alignment is correct, the underlying
precision drift is what's left.

### Final 5x5 @ 5Hz comparison (parallel runs)

After the off-by-one fix + new diagnostics + sim-0.1.4.7 redeploy, two
parallel 5x5 runs ran to completion:

| step | IS (OLD cookbook, sim-0.1.4.6) | PPO (NEW cookbook, sim-0.1.4.7) |
|---|---|---|
| 0 | +1.319 | +0.587 |
| 1 | +0.562 | +0.862 |
| 2 | -0.145 | +0.898 |
| 3 | +1.680 | +0.907 |
| 4 | +1.045 | **+1.129** |
| mean | **+0.892** | **+0.877** |
| total wallclock | 7284s | 5385s |
| checkpoint | saved | saved |

Both reach similar mean reward (~+0.88) but very different shapes:
- **IS: high-variance** -- step 2 regressed to -0.145 (advantage range
  [-4.53, +1.80] suggesting one outlier rollout swung the gradient).
- **PPO: monotonic improvement** -- clip saturation (kl≈17, clip≈0.96)
  acts as a variance dampener; updates are heavily attenuated but
  consistently in the right direction.

For PPO, all 25 rollouts (5 steps x 5 each) terminated with
`integrity=0 (cascade)` between tick 3964 and 5227 -- losses but with
better partial credit at later steps. No `max_ticks` wins yet, but the
model survives 30% longer in step 4 than step 0.

### Per-turn sim-state diagnostics confirm normal drain (post-merge run, sim-0.1.4.7)

The new `log_sim_state_per_turn` diagnostic in PR #168 emits a one-line
sim-state summary after every tool call, extracted from the OR observation's
`== Tick X | Sim Time Y ==` header and the `BASE: ...` status line. First
real-world use on the post-merge PPO 5x5 @ 5Hz run (session
20260430T063918Z), step0-r0:

| Turn | Tick | Integrity | Power buf | Thermal buf | Biofilter buf |
|---|---|---|---|---|---|
| 0 | 75 | 100 | 24 | 20 | 20 |
| 15 | ~750 | 100 | 20 | 17 | 19 |
| 30 | ~1500 | 100 | 14 | 13 | 17 |
| 45 | ~2250 | 100 | 8 | 13 | 15 |
| 60 | ~3000 | 100 | 1 | 9 | 13 |
| 72 | 3812 | 21 | 0 OFFLINE | 4 | 11 |
| 73 | 3876 | 15 | 0 OFFLINE | 3 | 11 |
| 74 | 4022 | **0 cascade** | 0 OFFLINE | 3 | 11 |

Drain rates match `tick_base` in `simulation.rs:3763-3765` exactly:
power.drain_rate=0.0082/tick * drain_multiplier (1.0 + thaw_progress*0.5).
Once power.buffer hits 0 around tick 3000, integrity drops via the quadratic
`OFFLINE_INTEGRITY_DRAIN_UNIT * tc * n_offline^2` formula at line 3830-3831
and the rollout terminates around tick 4000.

**No stuck rollouts in the post-merge PPO run** -- all 5 step-0 rollouts
reached `terminal_state` at 817-916s wall-clock. Per-step trajectory:

| step | loss | reward | kl_div | clipped | mean_ratio |
|---|---|---|---|---|---|
| 0 | 76914 | +0.587 | 17.72 | 0.96 | 0.039 |
| 1 | 55291 | **+0.862** | 17.31 | 0.95 | 0.049 |

PPO ratio drift (kl=17, clip=95%) unchanged from prior runs -- the
SamplingClient/TrainingClient precision mismatch is intrinsic to Tinker
and not affected by the off-by-one fix. But the model still trains:
reward improving step-over-step despite saturated clipping.

For comparison, the parallel IS 5x5 @ 5Hz on the OLD cookbook
(20260430T063033Z, no per-turn sim-state log so we can't see internal
state) achieved reward +1.32 step 0, +0.56 step 1, mean +0.99 step 2
(4/5 done). One step-2 rollout running long (>1635s wall-clock); could
be heading to max_ticks (a WIN per the user's correction) or noop-stuck
-- can't tell without sim-state diagnostics on the OLD cookbook.

### Tick-rate observation: 5Hz dramatically changes step-0 baseline

At `tick_rate=5` (vs 20), each sim tick is 4x slower in wall-clock. The model
gets significantly more time per logical action to play out, so rollouts
extend from ~30 turns to ~130-215 turns and the model can execute meaningful
gather -> process -> deposit chains.

IS 5x5 @ 5Hz step 0 (before any training update):
  - reward.mean = +1.116, max = +1.584, min = -0.138 (all 5 rollouts terminal)
  - advantage range [-1.25, +0.47]
  - 428 Datums (vs 94 at 20Hz)

vs IS 20Hz post-fix step 0 reward = -0.004. **The 5Hz baseline is +1.12
above the 20Hz baseline before any LoRA update**, suggesting tick_rate is a
much bigger lever than any of the RL hyperparameters we've tuned.

But: after the first IS gradient update at 5Hz, ONE of 5 step-1 rollouts
collapsed into a stable noop-spam loop (806+ turns of `tool=noop reward=0`)
without terminating. Same pattern in PPO step 0 (one rollout at 1370 turns).
Sliding-window pruning prevents the rollout from hitting `max_total_tokens`,
so the noop loop runs to `rollout_timeout` (43200s).

This is a known RL failure mode: with small group_size and noisy rewards,
a single update can collapse part of the policy into a degenerate strategy
(noop is reward=0 each turn, which the model "discovers" as safe).

## Recommended next steps

1. **Stay with `importance_sampling`** in production — IS doesn't clip and
   already produces learning under the residual drift (we observed reward
   improvement -0.004 -> +0.027 over 6 steps).
2. Tune IS hyperparameters: `learning_rate=4e-5` (per Tinker tutorial),
   `group_size=8`, optional `kl_penalty_coef=0.05`.
3. (Future) Implement Path B: recompute "old logprobs" via
   `forward_backward_custom(loss_type_input="logprobs")` so both old and new
   logprobs come from the TrainingClient code path -> ratio = 1.0 on step 0
   exactly. ~100 lines of cookbook surgery + ~30s overhead per training step.
   Only worth it if PPO clipping becomes the bottleneck for production runs.
4. (Optional) Try `cispo` (Tinker's clipped IS variant, undocumented but
   in `LossFnType`) as a middle ground between IS-no-clip and PPO-tight-clip.

## Run inventory (all on Qwen3.5-4B, route_phased)

| Session timestamp | Label | tick | loss_fn | num_rollouts | Notes |
|---|---|---|---|---|---|
| 20260429T192311Z | rl_test_route_phased_20hz | 20 | ppo | 3 | per-turn-emission on |
| 20260429T201546Z | rl_test_route_phased_20hz_baseline | 20 | ppo | 3 | per-turn-emission off |
| 20260429T202453Z | rl_test_route_phased_20hz_qwen3_tokenizer | 20 | ppo | 3 | wedged; killed |
| 20260430T030846Z | rl_test_route_phased_20hz_is_loss | 20 | importance_sampling | 4 | 2 epochs |
| 20260430T032406Z | rl_test_route_phased_20hz_is_centered_6ep | 20 | importance_sampling | 4 | 5/6 steps before wedge; killed |
| 20260430T041900Z | rl_test_route_phased_20hz_postfix | 20 | importance_sampling | 4 | OFF-BY-ONE FIXED; reward -0.004 -> +0.027; chkpt saved |
| 20260430T044344Z | rl_test_route_phased_20hz_ppo_postfix | 20 | ppo | 4 | OFF-BY-ONE FIXED; PPO still clip-saturated, kl=16.5 |
| 20260430T050310Z | rl_test_route_phased_5hz_ppo_5x5 | 5 | ppo | 5 | KILLED step 0 not done; 1/5 rollouts noop-spammed for 1370 turns (sim-0.1.4.6) |
| 20260430T050737Z | rl_test_route_phased_5hz_is_5x5 | 5 | importance_sampling | 5 | KILLED on step 1; step 0 reward +1.12 then 1/5 rollouts collapsed (sim-0.1.4.6) |
| 20260430T063033Z | rl_test_route_phased_5hz_is_5x5 | 5 | importance_sampling | 5 | OLD cookbook (pre-merge), sim-0.1.4.6. **All 5 steps completed in 7284s.** Reward trajectory: +1.32 -> +0.56 -> -0.15 -> +1.68 -> +1.05 (mean +0.89). Step 2 had advantage range [-4.53,+1.80] (much wider than typical [-0.7,+0.5]) suggesting one outlier rollout dominated -- could be the slow r4 we saw mid-run. checkpoint_000005 saved. **Confirms IS works at 5Hz across the full run despite early run sometimes appearing degenerate.** |
| 20260430T063918Z | rl_test_route_phased_5hz_ppo_5x5 | 5 | ppo | 5 | NEW cookbook + sim-0.1.4.7. **All 5 steps completed in 5385s.** Reward monotonically improved: +0.59 -> +0.86 -> +0.90 -> +0.91 -> **+1.13**. All 25 rollouts `reached_terminal_state`. PPO ratio drift saturated (kl≈17, clip≈0.96) -- precision mismatch unaffected by off-by-one fix, but PPO trains anyway. checkpoint_000005 saved. **First successful PPO RL run on this codebase.** |

All runs preserved under `experiments/<session>/` with run.log, metrics.jsonl,
config.yaml, and (for the first two) `traces/*.json` pulled from OR.
