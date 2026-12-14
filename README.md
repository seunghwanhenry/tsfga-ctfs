# Feature selection for step cycle-time prediction in wafer fabrication

Code, simulated-fab benchmark and results accompanying

> S. Song, B.K. Lee, *Feature selection for step cycle-time prediction in wafer fabrication: Evidence from a real
> fab and a controlled simulation benchmark*, manuscript under review, 2026.

The paper compares feature selection methods for step cycle-time (CT) prediction. Its two-stage method, TSFGA, removes
collinear features with a Pearson-correlation / mutual-information filter and then searches the remaining features
with a genetic algorithm whose fitness adds feature reduction (PFR) and λ times mean relative accuracy (MRA). The
repository holds

* `ctfs/`: TSFGA, 12 comparison methods (filter, wrapper, embedded and population-based search), the evaluation
  protocol (product and process-step units, random and chronological splits, Wilcoxon, Friedman and Nemenyi tests) and
  the **simulated-fab generator with known CT drivers**;
* `results/full/`: the main simulation study (13 methods, 6 processes, 10 replications), with the raw per-unit scores
  (`main/per_combo.csv`) and the selected subsets of every run (`main/selections.json`);
* `results/revision/`: the additional experiments E11, E12, E16 and E17 and the extra tests (see below);
* `tools/`: scripts for the additional experiments, for statistics on external (for example real-fab) results and
  for the E11 and E12 figures.

The real fab data (577,236 wafer-lot records) are confidential and are **not** included. The loader accepts any
dataset with the schema below.

## Install

```bash
pip install -r requirements.txt        # Python >= 3.10
```

## Reproduce the main simulation study

```bash
# smoke test (about 2 min, 1 core)
python run_experiments.py --preset quick --exp main stats --out results/smoke \
    --set data.processes=2 data.products_per_process=2 data.ops_per_product=2 data.records_per_combo=120 \
          ga.pop_size=6 ga.n_gen=2 seeds=0,1 methods=ALL,FILTER,TSFGA,mRMR

# full study as in the paper (6 processes, P = 80, G = 200, 10 replications, 13 methods; about 400 core-hours)
python run_experiments.py --preset full --exp all --out results/full --set workers=-1
```

Stages: `main` (ablation and 13-method comparison), `stats` (Wilcoxon, Friedman, Nemenyi), `sensitivity` (λ, τ and
GA parameters), `temporal` (chronological split), `interpret` (SHAP, selection frequency, driver recovery), `report`.
Every (process, method, replication) job is cached, so an interrupted run resumes with the same command.
`run_full.ipynb` wraps the same commands for Jupyter; `run_full.bat` is a Windows launcher. The statistics in the
paper exclude the multi-objective NSGA-II run (`results/full/E3_stats_without_NSGA2/`); the 14-method results are in
`results/full/E3_stats/`.

## Additional experiments

```bash
# E11: random-subset reference and size-matched comparison; Windows: run_revision.bat
python run_experiments.py --preset full --exp random --out results/revision --set workers=-1

# E12: structure map (0, 8 or 16 added drivers, additive or gated); notebook: run_map.ipynb
python run_experiments.py --preset full --exp map --out results/revision --set workers=-1
python tools/e12_stability.py results/revision/E12_map

# E16: other learners, majority-vote subsets, classical linear selection, predictors without features
python tools/e16_baselines.py results/full results/revision/E16_baselines --workers 2
python tools/e16_per_unit.py results/full results/revision/E16_baselines

# E17: ranking paths (RFE, PFI) on all 54 or on the filtered features, size set by validation MRA or by the TSFGA fitness
python tools/e17_filter_search.py
```

E11 draws 100 random subsets of every size k from all 54 features and from the filtered set, re-evaluates the stored
subsets of every method and evaluates the ranking paths of the ranking-based methods at every size on the test split
(`ctfs/revision.py`). E12 builds five simulated fabs that differ only in the number of added weak drivers and in
whether they act additively or through a gated interaction, and runs population-based search and the ranking-based
methods in each. E16 reuses the stored subsets of the main study, so no selection method is rerun. The default fab
is unchanged by the new generator options.

## Where each result of the paper comes from

| Paper | Folder |
|---|---|
| Table 6, Fig. 6; Online Resource 1, Tables S4 and S5 | `results/full/main`, `results/full/E3_stats_without_NSGA2` |
| Online Resource 1, Table S3, Figs. S1 and S2 (ablation, convergence) | `results/full/main` |
| Table 7 (filter and search separated) | `results/revision/E17_paths` (`E17_table16.csv`, `E17_contrasts.csv`) |
| Table 8 (driver recovery) | `results/full/main/E10_recovery*.csv`, `results/revision/extra_tests/recovery_strict_vs_proxy.csv` |
| Fig. 8 (random-subset reference) | `results/revision/E11_random` |
| Online Resource 1, Sect. S5, S11 (λ, τ, GA parameters) | `results/full/E4_sensitivity` |
| Online Resource 1, Sect. S6 (chronological split) | `results/full/E7_temporal` |
| Online Resource 1, Sect. S7 (selection frequency, SHAP) | `results/full/main/E2_selection_frequency_TSFGA.csv`, `results/full/E10_interpret` |
| Online Resource 1, Sect. S8 (structure map) | `results/revision/E12_map` (five seeds), `results/revision/E12_map_2seeds` |
| Online Resource 1, Sect. S9 (other learners, majority vote, linear baselines) | `results/revision/E16_baselines` |
| Holm-adjusted tests, unit- and process-level tests | `results/revision/extra_tests` |

## Run on your own fab data

One row per lot and process step (CSV, Parquet or XLSX):

| column | meaning |
|---|---|
| `lot_id`, `product`, `operation`, `process` | identifiers; `process` is the major process used to split the data |
| `timestamp` | step start time (used for the chronological split) |
| `ct` | cycle time of the step, the target |
| all other columns | candidate features |

```bash
python run_experiments.py --preset full --data my_fab.csv --exp all --out results/my_fab
python tools/real_data_stats.py per_unit_results.csv results/my_fab_stats   # statistics for results produced elsewhere
```

`tools/export_synthetic.py` writes a synthetic dataset in this schema as a template.

## Package layout

```
ctfs/data.py            simulated fab (queueing-based CT model, 54 features, redundant proxies, drift), loader, splits
ctfs/filters.py         PCC/MI filter (stage 1), MI, mRMR, best-k selection
ctfs/ga.py              GA (stage 2): roulette selection with elitism, HUX crossover, bit-flip mutation, early stopping
ctfs/metaheuristics.py  binary PSO, binary GWO, NSGA-II
ctfs/wrappers.py        DDA-style stepwise selection, PFI-SBS, RFE, LASSO, Boruta
ctfs/methods.py         uniform interface for all methods
ctfs/evaluator.py       random forest, memoized fitness, per-unit evaluation
ctfs/metrics.py         MRA, PFR, CFS, MAE, RMSE, R², Jaccard, driver recovery
ctfs/stats.py           Wilcoxon, Friedman and Nemenyi tests, CD diagram
ctfs/revision.py        additional experiments E11 to E14
ctfs/experiments.py     experiment orchestration and report
ctfs/config.py          presets (quick, full) and overrides
```

## License

MIT, see `LICENSE`. Please cite the paper (see `CITATION.cff`) if you use the code or the benchmark.
