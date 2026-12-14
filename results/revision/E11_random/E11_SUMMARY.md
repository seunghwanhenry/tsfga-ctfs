# E11 — random-subset reference and size-matched comparison

## Selection skill: MRA of each method minus the mean MRA of random subsets of the same size

Per unit, averaged over seeds; Wilcoxon signed-rank over product–operation units.


### random subsets drawn from all features

| method   |   mean_k |   mean_skill_%p |   wins |   losses |   wilcoxon_p |   n_units |
|:---------|---------:|----------------:|-------:|---------:|-------------:|----------:|
| BGWO     |   4.05   |           39.2  |     90 |        0 |       0      |        90 |
| BPSO     |   5.9    |           34.36 |     90 |        0 |       0      |        90 |
| TSFGA    |   7.15   |           30.21 |     90 |        0 |       0      |        90 |
| PFI-SBS  |   9.7667 |           26.79 |     90 |        0 |       0      |        90 |
| RFE      |   9.1667 |           26.52 |     90 |        0 |       0      |        90 |
| mRMR     |   9.3667 |           26.14 |     90 |        0 |       0      |        90 |
| GA       |   9.2167 |           25.39 |     90 |        0 |       0      |        90 |
| DDA      |  10.65   |           24.92 |     90 |        0 |       0      |        90 |
| MI       |  14.05   |           20.53 |     90 |        0 |       0      |        90 |
| Boruta   |  15.75   |           17.86 |     90 |        0 |       0      |        90 |
| LASSO    |  41      |            1.15 |     73 |       17 |       0      |        90 |
| FILTER   |  43.1667 |            0.59 |     52 |       38 |       0.0262 |        90 |
| ALL      |  54      |           -0.06 |     41 |       49 |       0.645  |        90 |

### random subsets drawn from the stage-1 filtered set

| method   |   mean_k |   mean_skill_%p |   wins |   losses |   wilcoxon_p |   n_units |
|:---------|---------:|----------------:|-------:|---------:|-------------:|----------:|
| BGWO     |   4.05   |           41.99 |     90 |        0 |       0      |        90 |
| BPSO     |   5.9    |           40.35 |     90 |        0 |       0      |        90 |
| TSFGA    |   7.15   |           37.53 |     90 |        0 |       0      |        90 |
| RFE      |   9.1667 |           37.25 |     90 |        0 |       0      |        90 |
| PFI-SBS  |   9.7667 |           36.39 |     90 |        0 |       0      |        90 |
| DDA      |  10.65   |           35.74 |     90 |        0 |       0      |        90 |
| mRMR     |   9.3667 |           35.53 |     90 |        0 |       0      |        90 |
| GA       |   9.2167 |           34.88 |     90 |        0 |       0      |        90 |
| MI       |  14.05   |           30.95 |     90 |        0 |       0      |        90 |
| Boruta   |  15.75   |           27.57 |     90 |        0 |       0      |        90 |
| LASSO    |  41      |            4.74 |     51 |        9 |       0      |        60 |
| FILTER   |  43.1667 |           -0.01 |     44 |       46 |       0.7038 |        90 |


## Percentile of each metaheuristic among random subsets of its own size (process level)

| method   | pool   |   mean_k |   mean_percentile |   min_percentile |   share_above_p95 |   mean_gain_over_median |   n |
|:---------|:-------|---------:|------------------:|-----------------:|------------------:|------------------------:|----:|
| BGWO     | ALL    |    4.05  |           100     |              100 |             1     |                   0.426 |  60 |
| BGWO     | FILT   |    4.05  |           100     |              100 |             1     |                   0.459 |  60 |
| BPSO     | ALL    |    5.9   |           100     |              100 |             1     |                   0.367 |  60 |
| BPSO     | FILT   |    5.9   |            99.917 |               95 |             1     |                   0.436 |  60 |
| GA       | ALL    |    9.018 |            98.727 |               85 |             0.964 |                   0.282 |  55 |
| GA       | FILT   |    9.018 |            99.636 |               90 |             0.964 |                   0.383 |  55 |
| TSFGA    | ALL    |    7.15  |            99.667 |               95 |             1     |                   0.324 |  60 |
| TSFGA    | FILT   |    7.15  |            99.917 |               95 |             1     |                   0.409 |  60 |
