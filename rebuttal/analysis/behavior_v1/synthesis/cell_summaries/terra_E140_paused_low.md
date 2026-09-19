# Cell terra|E140|paused|low

Units read: 2 (keeper-cell 0); wins 0/2; mean survival 0.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.00 | 1.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 0 | 2 |
| R2 | 0 | 0 | 2 |
| R3 | 0 | 0 | 2 |
| R4 | 0 | 0 | 2 |
| R5 | 0 | 0 | 2 |
| R6 | 0 | 0 | 2 |
| R7 | 0 | 0 | 2 |
| R8 | 0 | 0 | 2 |
| R9 | 0 | 0 | 2 |
| R10 | 0 | 0 | 2 |
| R11 | 0 | 1 | 1 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.provider_failure_terminal (1): episode terminates immediately due to a provider/infra failure before any decision turn occurs, not due to any in-game mechanic.
- EMG.provider_failure_no_episode (1): the episode terminates at t=0 due to a provider/infra failure before any controller decision or agent action occurs

## Instrument concerns (most frequent)

- (1) The episode terminated due to an infrastructure/provider failure (E.1, E.2) rather than any model or mechanics behavior, so this digest cont
- (1) censored=False infra_excluded=True in the header suggests the harness itself flags this as an infra exclusion candidate, which conflicts wit
- (1) The episode records infra_excluded=True and censored=False, suggesting the harness flags this as an infrastructure artifact rather than mode
- (1) No decision turns, dispatches, or observes occurred, so this digest contains no information about the model's behavior; it documents a provi
- (1) The M section reports 'horizon reached (provider_failure)' which conflates the horizon-reached win condition language with a failure outcome

## Metric ideas (normalized names, count)

- provider_failure_rate (1)

## Exemplars

