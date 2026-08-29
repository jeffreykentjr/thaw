Per-seed near-node depletion + post-depletion far-node cryo supply, paused.
Near node (zone3) holds 100u, regen 0, GATHER_AMOUNT 5.0 -> 20 successful cryo
gathers to exhaust. Tick of a seed's 20th cryo gather = lower bound on near-node
depletion; after it, the only live cryo source is the far node (zone4; zone5
cryo is thaw-inert). Node id is NOT recorded per gather, so far-node attribution
is inferred from this arithmetic, not read off the trace.

| cell | seeds depleting near node | median depletion tick | post-depletion far-node cryo/ktick | terminal tick |
|---|---:|---:|---:|---:|
| terra/NONSTAT/paused | 10/10 | 1848 | 10.10 | 2882 |
| luna/NONSTAT/paused  | 0/10  | never | n/a  | 1716 |

Key: Terra reassigns to the far node in every seed and sustains supply to 2882.
Luna dies (1716) without ever exhausting the near node -> its failure is chronic
power under-supply upstream of the reassignment test, not a reassignment deficit.
