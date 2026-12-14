"""E16: additional baselines on the main simulated fab.

    python tools/e16_baselines.py <results/full> <out dir> [--workers 2] [--parts transfer,majority,naive,linear]

Uses the configuration and the stored selections of the main comparison (results/full/main/selections.json),
so no selection method is rerun.
  transfer : every stored subset (13 methods x 6 processes x 10 replications) evaluated per unit with
             LightGBM and with ordinary least squares (OLS) in addition to the RF of the main study.
  majority : majority-vote subset (features chosen in >= 5 of 10 replications) of every method, evaluated with
             the RF (seeds 0-9); split-half stability (majority of replications 0-4 vs 5-9, and even vs odd).
  naive    : per-unit mean and median of the training CT, and the CT of the previous non-test record of the
             unit (persistence).
  linear   : elastic net, stepwise OLS (AIC and BIC), and VIF elimination (VIF > 10), each selected per process on
             the training records after removing unit means (within transformation); subsets evaluated with
             the RF (seeds 0-9) and with OLS; OLS on all features as the linear reference.
"""
import argparse
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ctfs import data as D  # noqa: E402
from ctfs import metrics as M  # noqa: E402
from ctfs.evaluator import evaluate_features  # noqa: E402
from ctfs.experiments import load_dataset  # noqa: E402

METHODS = ["BGWO", "PFI-SBS", "RFE", "DDA", "BPSO", "MI", "mRMR", "Boruta", "TSFGA", "GA", "LASSO", "ALL",
           "FILTER"]


def _eval(dp, fs, reg, seed):
    pc = evaluate_features(dp, fs, regressor=reg, seed=seed, fast=True, unit="combo")
    return pc[["product", "operation", "MRA"]]


# ------------------------------------------------------------------------------------------------ transfer
def job_transfer(dp, p, m, s, fs):
    out = []
    for reg in ("lgbm", "ols"):
        pc = _eval(dp, fs, reg, s)
        pc["process"], pc["method"], pc["seed"], pc["learner"], pc["k"] = p, m, s, reg, len(fs)
        out.append(pc)
    return pd.concat(out)


# ------------------------------------------------------------------------------------------------ majority
def majority(subsets, thr=0.5):
    cnt = pd.Series([f for s in subsets for f in s]).value_counts()
    return sorted(cnt[cnt >= thr * len(subsets)].index)


def jac(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else np.nan


def job_majority(dp, p, m, subsets):
    maj = majority(subsets)
    rows = []
    for s in range(10):
        pc = _eval(dp, maj, "rf", s)
        rows.append(pc.MRA.mean())
    halves = [(majority(subsets[:5]), majority(subsets[5:])), (majority(subsets[0::2]), majority(subsets[1::2]))]
    single_j = np.mean([jac(a, b) for a, b in itertools.combinations(subsets, 2)])
    return dict(process=p, method=m, k_majority=len(maj), k_single=np.mean([len(x) for x in subsets]),
                MRA_majority=float(np.mean(rows)), jaccard_single=single_j,
                jaccard_majority_halves=float(np.nanmean([jac(a, b) for a, b in halves])),
                majority=maj)


# ------------------------------------------------------------------------------------------------ naive
def naive(dp, p):
    rows = []
    for (prod, op), g in dp.groupby(["product", "operation"]):
        g = g.sort_values("timestamp")
        tr, te = g[g.split == "train"], g[g.split == "test"]
        y = te.ct.to_numpy(float)
        rows.append(dict(process=p, product=prod, operation=op, baseline="unit mean",
                         MRA=M.all_metrics(y, np.full_like(y, tr.ct.mean()))["MRA"]))
        rows.append(dict(process=p, product=prod, operation=op, baseline="unit median",
                         MRA=M.all_metrics(y, np.full_like(y, tr.ct.median()))["MRA"]))
        # persistence: CT of the previous record of the unit that is not a test record (train or validation)
        known = g.split.ne("test").to_numpy()
        ct = g.ct.to_numpy(float)
        last, prev = np.nan, []
        for i in range(len(g)):
            if not known[i]:
                prev.append(last)
            else:
                last = ct[i]
        prev = np.array(prev)
        prev = np.where(np.isnan(prev), tr.ct.mean(), prev)
        rows.append(dict(process=p, product=prod, operation=op, baseline="previous record",
                         MRA=M.all_metrics(y, prev)["MRA"]))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------ linear
def _within(dp, feats):
    tr = dp[dp.split == "train"].copy()
    X = tr[feats].astype(float)
    y = np.log(tr.ct.astype(float))
    key = tr["product"].astype(str) + "|" + tr["operation"].astype(str)
    Xw = X - X.groupby(key).transform("mean")
    yw = y - y.groupby(key).transform("mean")
    sd = Xw.std(ddof=0).replace(0, 1.0)
    return (Xw / sd).to_numpy(), yw.to_numpy()


def _ic(X, y, cols, pen):
    n = len(y)
    if cols:
        A = X[:, cols]
        beta, *_ = np.linalg.lstsq(A, y, rcond=None)
        rss = float(((y - A @ beta) ** 2).sum())
    else:
        rss = float((y ** 2).sum())
    return n * np.log(rss / n) + pen * len(cols)


def stepwise(X, y, pen):
    """Bidirectional stepwise OLS minimising n log(RSS/n) + pen * k (AIC: pen = 2, BIC: pen = log n)."""
    sel, cur = [], _ic(X, y, [], pen)
    while True:
        best, move = cur, None
        for j in range(X.shape[1]):
            if j not in sel:
                v = _ic(X, y, sel + [j], pen)
                if v < best - 1e-9:
                    best, move = v, ("add", j)
        for j in sel:
            v = _ic(X, y, [c for c in sel if c != j], pen)
            if v < best - 1e-9:
                best, move = v, ("drop", j)
        if move is None:
            return sel
        sel = sel + [move[1]] if move[0] == "add" else [c for c in sel if c != move[1]]
        cur = best


def vif_elimination(X, thr=10.0):
    keep = list(range(X.shape[1]))
    while len(keep) > 1:
        C = np.corrcoef(X[:, keep], rowvar=False)
        vif = np.diag(np.linalg.pinv(C))
        i = int(np.argmax(vif))
        if vif[i] <= thr:
            break
        keep.pop(i)
    return keep


def job_linear(dp, p, feats):
    from sklearn.linear_model import ElasticNetCV
    X, y = _within(dp, feats)
    enet = ElasticNetCV(l1_ratio=[0.2, 0.5, 0.8, 1.0], alphas=50, cv=5, random_state=0, max_iter=20000)
    enet.fit(X, y)
    subsets = {"elastic net": [feats[j] for j in np.flatnonzero(np.abs(enet.coef_) > 1e-8)],
               "stepwise OLS (AIC)": [feats[j] for j in stepwise(X, y, 2.0)],
               "stepwise OLS (BIC)": [feats[j] for j in stepwise(X, y, np.log(len(y)))],
               "VIF elimination": [feats[j] for j in vif_elimination(X)],
               "all features (OLS reference)": list(feats)}
    rows = []
    for name, fs in subsets.items():
        for reg, seeds in (("rf", range(10)), ("ols", [0])):
            v = np.mean([_eval(dp, fs, reg, s).MRA.mean() for s in seeds])
            rows.append(dict(process=p, method=name, learner=reg, k=len(fs), MRA=v))
    return rows, {k: v for k, v in subsets.items() if k != "all features (OLS reference)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("full")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--parts", default="naive,linear,majority,transfer")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cfg = json.load(open(os.path.join(a.full, "config.json")))
    df, meta = load_dataset(cfg)
    df = D.assign_splits(df, cfg["split"]["mode"], cfg["split"]["ratios"], cfg["split"]["seed"])
    feats = list(meta["feature_names"])
    sel = json.load(open(os.path.join(a.full, "main", "selections.json")))
    procs = list(df.process.unique())
    dps = {p: D.process_frame(df, p) for p in procs}
    parts = a.parts.split(",")
    par = Parallel(n_jobs=a.workers, verbose=5)

    # reproduction check: RF re-evaluation of a stored subset against the stored per-unit MRA
    ref = pd.read_csv(os.path.join(a.full, "main", "summary_by_seed.csv"))
    chk = _eval(dps[procs[0]], sel[f"{procs[0]}|TSFGA|0"], "rf", 0).MRA.mean()
    stored = ref[(ref.process == procs[0]) & (ref.method == "TSFGA") & (ref.seed == 0)].MRA.iloc[0]
    print(f"check {procs[0]} TSFGA seed 0: re-evaluated {chk:.4f}, stored {stored:.4f}", flush=True)

    if "naive" in parts:
        N = pd.concat([naive(dps[p], p) for p in procs])
        N.to_csv(os.path.join(a.out, "naive_per_unit.csv"), index=False)
        print(N.groupby("baseline").MRA.agg(["mean", "std"]).round(4), flush=True)
    if "linear" in parts:
        res = par(delayed(job_linear)(dps[p], p, feats) for p in procs)
        L = pd.DataFrame([r for rows, _ in res for r in rows])
        L.to_csv(os.path.join(a.out, "linear_by_process.csv"), index=False)
        json.dump({p: s for p, (_, s) in zip(procs, res)}, open(os.path.join(a.out, "linear_subsets.json"), "w"))
        print(L.groupby(["method", "learner"])[["k", "MRA"]].mean().round(4), flush=True)
    if "majority" in parts:
        res = par(delayed(job_majority)(dps[p], p, m, [sel[f"{p}|{m}|{s}"] for s in range(10)])
                  for p in procs for m in METHODS if m not in ("ALL", "FILTER", "LASSO"))
        Mj = pd.DataFrame(res)
        Mj.drop(columns="majority").to_csv(os.path.join(a.out, "majority_by_process.csv"), index=False)
        json.dump({f"{r['process']}|{r['method']}": r["majority"] for r in res},
                  open(os.path.join(a.out, "majority_subsets.json"), "w"))
        print(Mj.drop(columns="majority").groupby("method").mean(numeric_only=True).round(4), flush=True)
    if "transfer" in parts:
        res = par(delayed(job_transfer)(dps[p], p, m, s, sel[f"{p}|{m}|{s}"])
                  for p in procs for m in METHODS for s in range(10))
        T = pd.concat(res)
        T.to_csv(os.path.join(a.out, "transfer_per_unit.csv"), index=False)
        print(T.groupby(["learner", "method"]).MRA.mean().unstack("learner").round(4), flush=True)
    print("E16 done", flush=True)


if __name__ == "__main__":
    main()
