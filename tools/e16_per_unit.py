"""E16 follow-up: per-unit RF MRA (seeds 0-9) of the majority-vote subsets and the linear-selection subsets,
for paired tests against the single-run results of the main comparison.
    python tools/e16_per_unit.py results/full results/revision/E16_baselines"""
import json, os, sys
import numpy as np, pandas as pd
from joblib import Parallel, delayed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ctfs import data as D  # noqa: E402
from ctfs.evaluator import evaluate_features  # noqa: E402
from ctfs.experiments import load_dataset  # noqa: E402


def run(dp, p, name, fs):
    out = []
    for s in range(10):
        pc = evaluate_features(dp, fs, "rf", s, True, "combo")[["product", "operation", "MRA"]]
        pc["seed"] = s
        out.append(pc)
    r = pd.concat(out).groupby(["product", "operation"]).MRA.mean().reset_index()
    r["process"], r["method"], r["k"] = p, name, len(fs)
    return r


full, out = sys.argv[1], sys.argv[2]
cfg = json.load(open(os.path.join(full, "config.json")))
df, meta = load_dataset(cfg)
df = D.assign_splits(df, cfg["split"]["mode"], cfg["split"]["ratios"], cfg["split"]["seed"])
dps = {p: D.process_frame(df, p) for p in df.process.unique()}
maj = json.load(open(os.path.join(out, "majority_subsets.json")))
lin = json.load(open(os.path.join(out, "linear_subsets.json")))
tasks = [(p, f"{m} (majority)", fs) for key, fs in maj.items() for p, m in [key.split("|")]]
tasks += [(p, m, fs) for p, d in lin.items() for m, fs in d.items()]
res = Parallel(n_jobs=2)(delayed(run)(dps[p], p, n, fs) for p, n, fs in tasks)
pd.concat(res).to_csv(os.path.join(out, "rf_per_unit_majority_linear.csv"), index=False)
print("done")
