
"""E17: ranking paths (RFE, PFI) on all 54 vs PCC/MI-filtered features; subset size by best validation MRA or by
the TSFGA fitness (lambda=2). Main simulated fab, 6 processes x 10 seeds. Run: python tools/e17_filter_search.py
"""
import sys, os, json, time, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ctfs import data as D, methods as MT, wrappers as WR
from ctfs.evaluator import evaluate_features
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

CFG = json.load(open(os.path.join(ROOT, "results", "full", "config.json")))
dc = CFG["data"]
DF, META = D.make_synthetic_fab(name="FabA", processes=D.PROCESSES[:dc["processes"]],
                                products_per_process=dc["products_per_process"], ops_per_product=dc["ops_per_product"],
                                records_per_combo=dc["records_per_combo"], seed=dc["seed"], noise_sd=dc["noise_sd"], drift=dc["drift"])
DF = D.assign_splits(DF, CFG["split"]["mode"], tuple(CFG["split"]["ratios"]), CFG["split"]["seed"])
FEATS = META["feature_names"]
OUT = os.path.join(ROOT, "results", "revision", "E17_paths")
LAM = float(CFG["lambda"])

def e17_job(args):
    p, s = args
    fp = os.path.join(OUT, "cache", f"{p}_{s}.json")
    if os.path.exists(fp):
        try:
            json.load(open(fp)); return fp
        except Exception:
            os.remove(fp)
    t0 = time.time()
    dproc = D.process_frame(DF, p)
    ev = MT._evaluator(dproc, FEATS, CFG, s)
    tr = dproc[dproc.split == "train"]; ytr = tr["ct"].to_numpy(float)
    filt, removed, _ = MT._filter_phase(dproc, FEATS, CFG, s)
    idx = {f: i for i, f in enumerate(FEATS)}
    res = dict(process=p, seed=s, filtered=filt, paths={})
    for pool_name, pool in (("A", list(FEATS)), ("F", list(filt))):
        Xp = tr[pool].to_numpy(float)
        ranks = {"RFE": WR.rfe_ranking(Xp, ytr, pool, seed=s, step=CFG.get("rfe_step", 1))}
        rf = RandomForestRegressor(n_estimators=60, random_state=s, n_jobs=1).fit(Xp, ytr)
        pcols = [idx[f] for f in pool]
        pfi = permutation_importance(rf, ev.X_va[:, pcols], ev.y_va, n_repeats=5, random_state=s, n_jobs=1).importances_mean
        ranks["PFI"] = [pool[i] for i in np.argsort(-pfi)]
        for rk, ranking in ranks.items():
            curve = []
            for k in range(1, len(ranking) + 1):
                m = np.zeros(len(FEATS), bool); m[[idx[f] for f in ranking[:k]]] = True
                curve.append((k, ev.mra(m)))
            k_acc = max(curve, key=lambda t: t[1])[0]
            k_fit = max(curve, key=lambda t: (1 - t[0] / len(FEATS)) + LAM * t[1])[0]
            tests = {}
            for rule, k in (("acc", k_acc), ("lam", k_fit)):
                pc = evaluate_features(dproc, ranking[:k], regressor=CFG["eval_regressor"], seed=s,
                                       fast=CFG["eval_fast"], unit=CFG["eval_unit"], n_jobs=1)
                tests[rule] = dict(k=int(k), units=pc[["product", "operation"]].astype(str).agg("|".join, axis=1).tolist(),
                                   MRA=pc.MRA.tolist())
            res["paths"][f"{rk}-{pool_name}"] = dict(ranking=ranking, curve=curve, tests=tests)
    res["seconds"] = time.time() - t0
    json.dump(res, open(fp + ".tmp", "w")); os.replace(fp + ".tmp", fp)
    print(f"done {p} {s} {res['seconds']:.0f}s", flush=True)
    return fp


if __name__ == "__main__":
    import multiprocessing as mp
    os.makedirs(os.path.join(OUT, "cache"), exist_ok=True)
    jobs = [(p, s_) for p in D.PROCESSES[:6] for s_ in CFG["seeds"]]
    with mp.get_context("fork").Pool(int(os.environ.get("E17_WORKERS", "2"))) as pool:
        for _ in pool.imap_unordered(e17_job, jobs):
            pass
