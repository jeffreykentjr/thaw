# Cell terra|E133|paused|low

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

- EMG.provider_failure_zero_turns (1): episode terminates at t=0 due to a provider/infra failure before any decision turn is taken
- EMG.provider_failure_zero_turn (1): episode terminates at t=0 due to a provider/infra failure before any controller decision turn is recorded

## Instrument concerns (most frequent)

- (1) The episode terminates at t=0 with outcome=provider_failure and infra_excluded=True, indicating the harness itself (provider/API failure) pr
- (1) realized_gap=? and cv=? are unresolved placeholders in the header, suggesting incomplete instrumentation for failed episodes.
- (1) The episode contains zero decision turns and zero world-state evolution; it reflects an infrastructure/provider failure, not model or agent 
- (1) The header shows infra_excluded=True, suggesting this unit may be intended for exclusion from behavioral analysis pipelines, yet a full dige
- (1) realized_gap=? and cv=? are unresolved/placeholder values, indicating the metrics pipeline could not compute these quantities given the zero

## Metric ideas (normalized names, count)

- provider_failure_rate (1)

## Exemplars

