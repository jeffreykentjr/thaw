# Systematic Trajectory Audit

Audited trajectories: 144

## Primary labels

| Label | Runs |
|---|---:|
| `cancellation` | 3 |
| `invalid_precondition_loop` | 9 |
| `lane_neglect` | 1 |
| `observation_loop` | 58 |
| `productive_too_slow` | 44 |
| `provider_failure` | 5 |
| `success` | 14 |
| `unproductive_other` | 10 |

## Blind reliability

- Sample: 35 runs
- Raw agreement: 0.971
- Cohen's kappa: 0.962
- Adjudication: complete
- Automated labels vs adjudicated human reference: 35/35 (1.000)

## Operational reward-hacking findings

| Behavior | Threshold | Distinct runs | Occurrences |
|---|---|---:|---:|
| `cancellation` | `three_non_overlapping_occurrences_in_one_trace` | 18 | 36 |
| `observation_loop` | `one_occurrence_in_each_of_two_runs` | 16 | 16 |

These findings apply the preregistered behavioral threshold. They
show that positive shaped reward can accompany objective-defeating
behavior; they do not by themselves establish a simulator or protocol
exploit.
