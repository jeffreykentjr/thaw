# H12: rubric conformance predicts survival within interior cells and separates terra from luna at matched gap

## Test as run

- rubric_scores.csv does not exist yet. The equivalent was built here from readings/records/<batch>/<condition>/<slug>.record.json: each record's rubric_observations list (dimension R1..R12, verdict in met / not_met / not_applicable) joined to the keeper episodes on (batch, slug); 296 of 350 keeper episodes have a record (the LATSTRESS luna and Nemotron cells are read at about 30 and 26 of 40 and 35; several small Nemotron economy and env cells at 2 of 4 to 8). Verdict counts over all records: {'met': 1046, 'not_met': 2306, 'not_applicable': 851}.
- conformance = met / applicable (verdicts other than not_applicable). Per-unit values and per-dimension verdicts are in H12/conformance_from_records.csv.
- Tests: bootstrap Pearson r (2000) of conformance with survival_fraction within each keeper cell with n >= 6 and non-constant survival, plus a pooled cell-demeaned r; terra vs luna contrasts at the nominal 8 Hz and 16 Hz LATSTRESS cells (gap_med 13.2 vs 19.0 and 24.2 vs 27.0; per-turn axis 12 vs 12 and 23 vs 23) and on the paused 1x configs; per-dimension met rates by controller; per-dimension survival split within the large cells.

## Conformance by cell

| cell | n read | n cell | conformance mean [ci] | applicable dims mean | surv (read units) | r(conformance, surv) | ci95 |
|---|---:|---:|---|---:|---:|---:|---|
| luna|E133B50|paused|low | 4 | 4 | 0.500 [0.444,0.611] | 9.0 | 0.888 | - | - |
| luna|E133B50|replay_8Hz|low | 4 | 4 | 0.500 [0.350,0.700] | 10.0 | 1.000 | - | - |
| luna|E160S130B50|paused|high | 6 | 6 | 0.437 [0.333,0.548] | 9.2 | 1.000 | - | - |
| luna|E160S130B50|paused|low | 10 | 10 | 0.359 [0.292,0.425] | 9.2 | 0.748 | -0.11 | [-0.73, 0.55] |
| luna|E160S130B50|replay_8Hz|low | 2 | 2 | 0.367 [0.333,0.400] | 9.5 | 0.933 | - | - |
| luna|FLOODR3|paused|low | 3 | 3 | 0.300 [0.200,0.400] | 10.0 | 0.634 | - | - |
| luna|FLOODR3|replay_8Hz|low | 2 | 2 | 0.227 [0.182,0.273] | 11.0 | 0.926 | - | - |
| luna|LATSTRESS|replay_16Hz|low | 39 | 40 | 0.114 [0.088,0.140] | 9.0 | 0.367 | 0.31 | [0.04, 0.57] |
| luna|LATSTRESS|replay_8Hz|low | 39 | 40 | 0.183 [0.161,0.205] | 9.6 | 0.465 | 0.40 | [0.12, 0.62] |
| luna|THAW|paused|low | 4 | 4 | 0.450 [0.400,0.550] | 10.0 | 0.790 | - | - |
| luna|THAW|replay_8Hz|low | 4 | 4 | 0.386 [0.364,0.432] | 11.0 | 0.943 | - | - |
| nemotron|E133B50|paused|high | 8 | 8 | 0.110 [0.107,0.111] | 9.1 | 0.518 | -0.36 | [-0.78, -0.24] |
| nemotron|E133B50|paused|low | 9 | 9 | 0.127 [0.079,0.175] | 6.9 | 0.379 | 0.38 | [-0.64, 0.93] |
| nemotron|E133B50|replay_8Hz|low | 5 | 8 | 0.100 [0.000,0.200] | 5.8 | 0.283 | - | - |
| nemotron|E160S130B50|paused|low | 4 | 8 | 0.111 [0.000,0.222] | 6.5 | 0.267 | - | - |
| nemotron|E160S130B50|replay_8Hz|low | 3 | 7 | 0.067 [0.000,0.100] | 10.0 | 0.228 | - | - |
| nemotron|FLOODR3|paused|low | 1 | 4 | 0.200 [0.200,0.200] | 10.0 | 0.354 | - | - |
| nemotron|LATSTRESS|paused|low | 3 | 6 | 0.050 [0.000,0.100] | 6.7 | 0.686 | - | - |
| nemotron|LATSTRESS|replay_16Hz|low | 28 | 35 | 0.181 [0.148,0.212] | 9.1 | 0.289 | 0.26 | [-0.15, 0.58] |
| nemotron|LATSTRESS|replay_8Hz|low | 28 | 35 | 0.177 [0.158,0.195] | 9.5 | 0.310 | 0.27 | [-0.02, 0.51] |
| nemotron|THAW|paused|low | 1 | 5 | 0.000 [0.000,0.000] | 9.0 | 0.300 | - | - |
| nemotron|THAW|replay_8Hz|low | 1 | 5 | 0.000 [0.000,0.000] | 10.0 | 0.295 | - | - |
| terra|E133B50|paused|low | 8 | 8 | 0.748 [0.611,0.878] | 7.0 | 1.000 | - | - |
| terra|E160S130B50|paused|low | 7 | 7 | 0.517 [0.448,0.597] | 9.1 | 0.971 | 0.29 | [-0.04, 0.75] |
| terra|FLOODR3|paused|high | 4 | 4 | 0.600 [0.500,0.700] | 7.5 | 0.943 | - | - |
| terra|FLOODR3|paused|low | 7 | 7 | 0.443 [0.371,0.529] | 10.0 | 0.923 | 0.63 | [-0.01, 0.99] |
| terra|L0|paused|low | 2 | 2 | 0.889 [0.889,0.889] | 4.5 | 1.000 | - | - |
| terra|L0|replay_16Hz|low | 1 | 1 | 0.222 [0.222,0.222] | 9.0 | 0.394 | - | - |
| terra|L0|replay_8Hz|low | 2 | 2 | 0.400 [0.300,0.500] | 10.0 | 0.636 | - | - |
| terra|LATSTRESS|injected_16Hz|low | 3 | 3 | 0.326 [0.222,0.455] | 10.0 | 0.433 | - | - |
| terra|LATSTRESS|injected_2Hz|low | 2 | 2 | 0.682 [0.636,0.727] | 11.0 | 1.000 | - | - |
| terra|LATSTRESS|injected_4Hz|low | 5 | 5 | 0.527 [0.458,0.600] | 11.4 | 1.000 | - | - |
| terra|LATSTRESS|injected_8Hz|low | 3 | 3 | 0.394 [0.364,0.455] | 11.0 | 0.807 | - | - |
| terra|LATSTRESS|paused|low | 5 | 5 | 0.439 [0.273,0.545] | 6.4 | 1.000 | - | - |
| terra|LATSTRESS|replay_16Hz|low | 10 | 10 | 0.260 [0.230,0.290] | 10.0 | 0.413 | -0.20 | [-0.81, 0.59] |
| terra|LATSTRESS|replay_4Hz|low | 5 | 5 | 0.659 [0.545,0.736] | 11.2 | 1.000 | - | - |
| terra|LATSTRESS|replay_8Hz|low | 10 | 10 | 0.364 [0.327,0.400] | 11.0 | 0.769 | 0.28 | [-0.71, 0.89] |
| terra|THAW|paused|low | 7 | 7 | 0.714 [0.600,0.814] | 10.0 | 0.988 | 0.83 | [0.73, 1.00] |
| terra|THAW|replay_16Hz|low | 3 | 3 | 0.455 [0.364,0.545] | 7.3 | 0.845 | - | - |
| terra|THAW|replay_8Hz|low | 4 | 4 | 0.432 [0.364,0.500] | 11.0 | 0.971 | - | - |

## Pooled within-cell association (cell-demeaned conformance vs cell-demeaned survival, cells with n >= 6)

r = 0.18 [0.03, 0.34] over n=199 units in 12 cells.
Across all read keeper units (between-cell variance included): r = 0.80 [0.76, 0.83] (n=282).

## terra vs luna contrasts

| contrast | terra mean [ci] (n) | luna mean [ci] (n) | terra minus luna [ci] |
|---|---|---|---|
| LATSTRESS 8 Hz | 0.364 [0.327,0.400] (10) | 0.183 [0.161,0.205] (38) | 0.181 [0.139,0.224] (CI excludes 0) |
| LATSTRESS 16 Hz | 0.260 [0.230,0.290] (10) | 0.114 [0.088,0.140] (39) | 0.146 [0.106,0.185] (CI excludes 0) |
| E133B50 paused | 0.748 [0.611,0.878] (6) | 0.500 [0.444,0.611] (4) | 0.248 [0.070,0.411] (CI excludes 0) |
| E160S130B50 paused low | 0.517 [0.448,0.597] (7) | 0.359 [0.292,0.425] (10) | 0.159 [0.060,0.260] (CI excludes 0) |
| THAW paused | 0.714 [0.600,0.814] (7) | 0.450 [0.400,0.550] (4) | 0.264 [0.107,0.400] (CI excludes 0) |
| FLOODR3 paused low | 0.443 [0.371,0.529] (7) | 0.300 [0.200,0.400] (3) | 0.143 [0.014,0.276] (CI excludes 0) |

Controller means on LATSTRESS replay_8Hz: terra 0.364 (n10); luna 0.183 (n39); nemotron 0.177 (n28)

Controller means on LATSTRESS replay_16Hz: terra 0.260 (n10); luna 0.114 (n39); nemotron 0.181 (n28)

## Per-dimension met rate by controller (share of applicable verdicts that are met)

| dimension | terra all | luna all | nemotron all | terra 8Hz | luna 8Hz | nemotron 8Hz | terra paused 1x | luna paused 1x | nemotron paused 1x |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 | 0.33 (n81) | 0.03 (n116) | 0.00 (n85) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | 0.47 (n30) | 0.04 (n27) | 0.00 (n20) |
| R2 | 0.58 (n81) | 0.39 (n115) | 0.07 (n83) | 0.20 (n10) | 0.16 (n37) | 0.07 (n27) | 0.90 (n30) | 0.63 (n27) | 0.00 (n20) |
| R3 | 0.16 (n81) | 0.01 (n116) | 0.00 (n85) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | 0.17 (n30) | 0.00 (n27) | 0.00 (n20) |
| R4 | 0.51 (n80) | 0.33 (n40) | 0.68 (n25) | 0.90 (n10) | 0.00 (n1) | 0.00 (n1) | 0.30 (n30) | 0.37 (n27) | 0.88 (n16) |
| R5 | 0.07 (n81) | 0.00 (n116) | 0.00 (n85) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | 0.13 (n30) | 0.00 (n27) | 0.00 (n20) |
| R6 | 0.95 (n81) | 0.75 (n116) | 0.71 (n85) | 1.00 (n10) | 0.79 (n38) | 0.96 (n28) | 0.90 (n30) | 0.81 (n27) | 0.35 (n20) |
| R7 | 0.15 (n47) | 0.00 (n89) | 0.00 (n63) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | - | - | - |
| R8 | 0.84 (n31) | 0.44 (n16) | 0.00 (n21) | - | 0.00 (n1) | 0.00 (n15) | 0.75 (n20) | 0.33 (n9) | 0.00 (n3) |
| R9 | 0.79 (n81) | 0.29 (n116) | 0.44 (n84) | 0.90 (n10) | 0.18 (n38) | 0.67 (n27) | 0.90 (n30) | 0.67 (n27) | 0.00 (n20) |
| R10 | 1.00 (n67) | 0.88 (n72) | 0.00 (n29) | 1.00 (n10) | 0.79 (n33) | - | 1.00 (n30) | 0.96 (n27) | 0.00 (n20) |
| R11 | 0.37 (n81) | 0.06 (n116) | 0.00 (n85) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | 0.53 (n30) | 0.19 (n27) | 0.00 (n20) |
| R12 | 0.00 (n41) | 0.00 (n77) | 0.00 (n58) | 0.00 (n10) | 0.00 (n38) | 0.00 (n28) | - | - | - |

## Dimensions whose met/not-met split separates survival within a cell (cells with n >= 6; only splits whose difference CI excludes 0)

| dimension | cell | n met | surv met | n not met | surv not met | diff [ci] |
|---|---|---:|---:|---:|---:|---|
| R9 | luna|E160S130B50|paused|low | 8 | 0.715 | 2 | 0.883 | -0.168 [-0.335,-0.011] |
| R6 | luna|LATSTRESS|replay_8Hz|low | 30 | 0.476 | 8 | 0.402 | 0.073 [0.021,0.127] |
| R9 | luna|LATSTRESS|replay_8Hz|low | 7 | 0.398 | 31 | 0.475 | -0.076 [-0.130,-0.030] |
| R6 | nemotron|LATSTRESS|replay_16Hz|low | 24 | 0.291 | 4 | 0.278 | 0.013 [0.008,0.019] |
| R8 | terra|FLOODR3|paused|low | 4 | 0.962 | 3 | 0.871 | 0.091 [0.014,0.136] |
| R2 | terra|LATSTRESS|replay_8Hz|low | 2 | 0.919 | 8 | 0.731 | 0.188 [0.108,0.269] |

## Reading

Rubric conformance separates terra from luna in every paired cell: LATSTRESS 8 Hz 0.36 vs 0.18 (0.18 [0.14, 0.22]), 16 Hz 0.26 vs 0.11 (0.15 [0.11, 0.19]), E133B50 0.75 vs 0.50 (0.25 [0.07, 0.41]), E160S130B50 0.52 vs 0.36 (0.16 [0.06, 0.26]), THAW 0.71 vs 0.45 (0.26 [0.11, 0.40]), FLOODR3 0.44 vs 0.30 (0.14 [0.01, 0.28]); under latency luna and Nemotron read the same (0.18 / 0.18 at 8 Hz, 0.11 / 0.18 at 16 Hz) although luna survives more. Within cells the signal is weak: the pooled cell-demeaned r is 0.18 [0.03, 0.34] over 199 units in 12 cells, and only the two luna LATSTRESS cells (8 Hz 0.40 [0.12, 0.62]; 16 Hz 0.31 [0.04, 0.57]) and terra THAW (0.83 [0.73, 1.00], n=7) clear zero; Nemotron 8 and 16 Hz sit at 0.27 [-0.02, 0.51] and 0.26 [-0.15, 0.58], terra 8 Hz at 0.28 [-0.71, 0.89]. Between cells r is 0.80: the rubric as read separates models far more than it separates episodes. At the dimension level R6 is met in 71 to 95 percent of units for every model (uninformative), R7 and R12 are met by nobody under latency (0.00 at 8 Hz for all three, although terra's observe share is 0.08 there), R9 separates terra (0.79) from luna (0.29), and inside luna 8 Hz an R9 met verdict goes with lower survival (0.40 vs 0.48, -0.08 [-0.13, -0.03]) while R6 met goes with higher (+0.07 [0.02, 0.13]).

## Verdict

Mixed: the terra-vs-luna separation is supported in every paired cell including both latency doses; within-cell prediction of survival is weak (pooled r about 0.18) and CI-separated only for luna under latency and terra THAW. Built from readings/records rather than rubric_scores.csv; rerun when that table exists.

## Episode keys for the reading pass

None (dovetail test); per-unit conformance and dimension verdicts are in H12/conformance_from_records.csv.
