# S1 first communication condition slice

Status: draft development condition, 2026-09-27. This extends K5 scenario
modifiers without changing `thaw-sim`, any legacy episode config, or a witness
reference. All four S1 manifests are unadmitted and require the explicit
development override. They are replayable free scripted conditions, not a new
benchmark admission or a paid model result.

The ordered manifests define a two-by-two pair:

| arm | simulator source | scripted controller | channel |
|---|---|---|---|
| `s1_lev_channel_dev` | `levm3_1x` plus fog | Rc rally with messages | available |
| `s1_lev_silent_dev` | same fauna and map | Rm rally with private memory | zero bandwidth |
| `s1_null_channel_dev` | `scalem3_1x` plus fog, no leviathans | Rc rally with messages | available |
| `s1_null_silent_dev` | same fauna-null map | Rm rally with private memory | zero bandwidth |

The channel-on effective simulator configs equal the already committed
`foglev_1x` and `fogm3_1x` configs, respectively. The `message_channel`
modifier's `enabled = false` composes with `message_bandwidth` by making its
effective max and refill zero; `enabled = true` restores the last declared
budget. Direct and broadcast targets remain the existing wire action choices.
The `decision_latency` modifier records the scripted decision gate separately
from simulator config: per-scientist K = 16, jitter CoV = 0.5, matching the P3
calibration runner. It is a controller decision gap, not network delivery
latency. The simulator still delivers accepted messages on the send tick.
The optional transport-delay follow-up below does not change these manifests.
Jamming, spoofing, channel noise, persistence, and per-message pricing remain
open S1 work.

The previous 30-seed free scripted A1 calibration at this exact channel-on
config and gate found Rc minus silent Rm = +0.174 [0.104, 0.245] survival
fraction on `foglev_1x`. On the matched fauna-null map it was +0.003
[0.000, 0.009]. Those numbers are historical P3 scripted evidence from
`p3_calibration.md`, section 5, and are not outcomes newly estimated by this
PR. The P3 phase-B paid model A1 comparison found no arm-level channel effect
for either model (`p3_phaseB.md`, A1); the scripted utility does not overturn
that model-null result. The silent manifests add zero bandwidth to make
channel unavailability explicit; their no-message controller is the same Rm
policy, and the new receipts check this configuration contract. Any future
S1 certification needs its own registered gate and fresh paired seeds.

The no-cost runner uses the same P3 `run_cell` policy and cadence. It resolves
each manifest, materializes a temporary episode under `episodes/`, and writes
both the manifest config hash and the effective run config hash after the seed
override, plus the scenario hash. It removes the temporary episode after each
arm. Preview all four cells without a sim:

```
.venv/bin/python tools/experiments/run_s1_scripted.py --seed 1 --plan-only
```

Run the free quartet with an explicit binary (no model provider):

```
.venv/bin/python tools/experiments/run_s1_scripted.py --seed 1 \
  --sim-binary target/debug/thaw-sim --out /tmp/s1_seed1.jsonl
```

`tools/test_s1_conditions.py` checks both exact channel-on config identities,
modifier order and restoration, the controller gate, and directed, broadcast,
and blocked receipts at an aligned tick. A delivered receipt names its actual
recipient; a zero-bandwidth send has cost zero and no recipient.

The S1 manifests use the default zero transport delay. An optional
`agents.bandwidth.delivery_delay_ticks` supports free latency experiments:
accepted messages wait 1 to 120 simulator ticks and produce a final receipt
when routed. This does not change the controller's decision latency.
`agents.bandwidth.drop_chance` adds opt-in loss from 0 to 1 at routing time.
One draw per otherwise deliverable send drops all broadcast recipients together;
the charged sender receipt says `dropped`, and no inbox receives it. Delayed
sends report that result at arrival. The default 0 draws nothing and preserves
the existing replays. This is a development condition, not an admitted S1 arm.
The scenario manifest exposes these fields as ordered `message_transport_delay`
and `message_loss` modifiers. A free combined example is in
`platform_k5_slice.md`; the four S1 arms still use zero delay and loss.

`agents.bandwidth.range_limit` optionally caps the effective geometric range
in world units, after the existing interference, power, relay, and shortest
route calculations. It must be finite and positive. When absent, the old
shortest-route floor and wire bytes stay unchanged. The cap appears in
registration and the human seat's episode information; the acting scientist's
`can_send_message.agents_in_comm_range` reflects it. Directed sends beyond the
cap are charged and get `out_of_range` with no inbox delivery. Broadcasts
reach only teammates inside the cap. With transport delay, the sender's
position and range are fixed at send time, while recipient position is checked
at arrival. This is a development-only channel option and does not alter the
four declared S1 manifests.

Optional `agents.bandwidth.payload_corruption_chance` adds delivery-time
corruption from 0 to 1. A reached message that is not dropped makes one draw
from its own named stream. On corruption, every reached broadcast recipient
gets the same recipient-only `Garbled` payload in the inbox, with the real
sender and send tick. The sender is charged the original message cost and gets
`corrupted` with the actual `delivered_to` list; a delayed send gets `queued`
first and a zero-cost final `corrupted` receipt on arrival. An attempted send
of `Garbled` is refused as `invalid_payload` without charge. Out-of-range and
dropped sends make no corruption draw. With the default 0, no draw occurs and
the existing replays and wire bytes are unchanged. This is a development-only
channel option and does not alter the declared S1 manifests.

A free seed-1 quartet on the debug simulator completed on 2026-09-27:
`lev_channel` Rc survived 12,504 of 18,000 ticks (0.695), `lev_silent` Rm
4,049 (0.225), and both fauna-null arms reached 18,000 (1.000). This is a
smoke run of the declared pair. Its single-seed difference is not a new
effect estimate or a substitute for the prior 30-seed calibration. A separate
seed-1 Rm replay on the original `foglev_1x` and `fogm3_1x` configs matched
the two zero-bandwidth silent arms at 4,049 and 18,000 ticks, respectively.
