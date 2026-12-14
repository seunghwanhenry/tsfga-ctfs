"""Additional experiments of the simulation study (E11-E14).

E11  random-subset reference + size-matched comparison

For every process and every subset size k on a grid, R random subsets of size k are drawn
  * from all 54 features            (pool "ALL")  -> does selection beat "fewer features + RF"?
  * from the stage-1 filtered set   (pool "FILT") -> does the GA beat random search after the filter?
and evaluated with exactly the protocol used for the methods (per product-operation unit, RF on the
train split, MRA on the test split). Every method's stored subsets are re-evaluated in the same
environment, and the rankings of the ranking-based methods are evaluated on the test split at every
size of the grid, which gives accuracy-versus-subset-size curves for all methods (comment 2.1).

Outputs (in <out>/E11_random/):
  random_per_unit.csv        one row per (process, pool, k, draw, unit)
  random_summary.csv         per (process, pool, k): median / 5% / 95% of the process-mean MRA, recovery
  methods_per_unit.csv       stored subsets of every method re-evaluated (per unit)
  ranking_curves.csv         test MRA of the top-k prefix of each ranking, per (process, method, seed, k)
  skill_vs_random.csv        per method: MRA minus random median at the SAME k, Wilcoxon over units
  tsfga_percentile.csv       per (process, seed): TSFGA's percentile among random subsets of its size
  recovery_vs_random.csv     driver recovery of each method vs random subsets of the same size
  fig_E11_size_curves.png    accuracy vs subset size, random bands + ranking curves + method points
  fig_E11_skill.png          selection skill over random, per method
  E11_SUMMARY.md             the numbers to quote in the response letter
"""
from __future__ import annotations

import json
import os
import zlib
from collections import defaultdict

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from . import data as D
from . import filters as FL
from . import metrics as M
from . import wrappers as WR
from .evaluator import evaluate_features
from .experiments import _dump, _ensure, _run_jobs, load_dataset, log
from .methods import _evaluator

UNIT = ["process", "product", "operation"]


# --------------------------------------------------------------------------- #
# configuration
# --------------------------------------------------------------------------- #
DEFAULT = dict(
    sizes=list(range(1, 21)) + [24, 28, 32, 36, 40, 44, 48, 54],
    n_draws=100,
    methods=["ALL", "FILTER", "GA", "TSFGA", "BPSO", "BGWO", "mRMR", "MI", "DDA", "PFI-SBS",
             "RFE", "LASSO", "Boruta"],
    rank_methods=["mRMR", "MI", "RFE", "DDA", "PFI-SBS"],
    rank_seeds=[0, 1, 2, 3, 4],
    selections=None,            # default: <out>/main/selections.json, else results/full/main/selections.json
)


def _rcfg(cfg):
    r = dict(DEFAULT)
    r.update(cfg.get("revision", {}) or {})
    for key in ("sizes", "methods", "rank_methods", "rank_seeds"):   # CLI may give a scalar
        if not isinstance(r[key], (list, tuple)):
            r[key] = [r[key]]
    r["sizes"] = sorted({int(k) for k in r["sizes"]})
    return r


def _find_selections(cfg, out):
    r = _rcfg(cfg)
    for cand in (r["selections"], os.path.join(out, "main", "selections.json"),
                 os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "full", "main",
                              "selections.json")):
        if cand and os.path.exists(cand):
            return os.path.abspath(cand)
    raise FileNotFoundError("selections.json of the main run not found; pass --set revision.selections=PATH")


# --------------------------------------------------------------------------- #
# jobs (module-level so that joblib can pickle them)
# --------------------------------------------------------------------------- #
def _eval_rows(dproc, feats_sel, seed, cfg, tag):
    pc = evaluate_features(dproc, feats_sel, regressor=cfg["eval_regressor"], seed=seed,
                           fast=cfg["eval_fast"], unit=cfg["eval_unit"], n_jobs=1)
    for k, v in tag.items():
        pc[k] = v
    return pc[["product", "operation", "MRA", "MAE", "RMSE", "R2"] + list(tag)]


def _cached(fn, cache_path, **kw):
    """Run fn(**kw) once; the pickled result is reused when the experiment is restarted."""
    if os.path.exists(cache_path):
        return pd.read_pickle(cache_path)
    res = fn(**kw)
    pd.to_pickle(res, cache_path + ".tmp")
    os.replace(cache_path + ".tmp", cache_path)
    return res


def _job_random(process, pool_name, pool, k, n_draws, dproc, cfg, true_feats, equivalence, method="random"):
    """R random subsets of size k from `pool`; returns per-unit rows and per-draw recovery."""
    rng = np.random.default_rng(zlib.crc32(f"{process}|{pool_name}|{int(k)}".encode()))
    rows, rec = [], []
    pool = list(pool)
    if k > len(pool):
        return dict(rows=pd.DataFrame(), rec=[])
    n = 1 if k == len(pool) else n_draws          # the full pool is deterministic
    for r in range(n):
        s = list(rng.choice(pool, size=k, replace=False))
        rows.append(_eval_rows(dproc, s, seed=r % 10, cfg=cfg,
                               tag=dict(process=process, pool=pool_name, k=k, draw=r)))
        if true_feats:
            rec.append(dict(process=process, pool=pool_name, k=k, draw=r,
                            **M.recovery(s, true_feats, equivalence)))
    log(f"[E11] random {process:13s} pool={pool_name:4s} k={k:2d} draws={n}")
    return dict(rows=pd.concat(rows, ignore_index=True), rec=rec)


def _job_methods(process, items, dproc, cfg, method=None):
    """Re-evaluate stored subsets: items = [(method, seed, features)]."""
    rows = [_eval_rows(dproc, fs, seed=s, cfg=cfg, tag=dict(process=process, method=m, seed=s, k=len(fs)))
            for m, s, fs in items if fs]
    log(f"[E11] re-evaluated {len(rows)} stored subsets for {process}")
    return dict(rows=pd.concat(rows, ignore_index=True))


def _ranking(method, dproc, feats, cfg, seed):
    tr = dproc[dproc.split == "train"]
    Xtr, ytr = tr[feats].to_numpy(float), tr["ct"].to_numpy(float)
    if method == "mRMR":
        return FL.mrmr_ranking(Xtr, ytr, feats, seed=seed)
    if method == "MI":
        return FL.mi_ranking(Xtr, ytr, feats, seed=seed)[0]
    if method == "RFE":
        return WR.rfe_ranking(Xtr, ytr, feats, seed=seed, step=cfg.get("rfe_step", 1))
    if method == "DDA":
        from scipy.stats import spearmanr
        rho = np.nan_to_num([abs(spearmanr(Xtr[:, j], ytr).correlation) for j in range(Xtr.shape[1])])
        return [feats[i] for i in np.argsort(-rho)]
    if method == "PFI-SBS":
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.inspection import permutation_importance
        ev = _evaluator(dproc, feats, cfg, seed)
        rf = RandomForestRegressor(n_estimators=60, random_state=seed, n_jobs=1).fit(Xtr, ytr)
        pfi = permutation_importance(rf, ev.X_va, ev.y_va, n_repeats=5, random_state=seed, n_jobs=1)
        return [feats[i] for i in np.argsort(-pfi.importances_mean)]
    raise ValueError(method)


def _job_ranking(process, method, seed, sizes, dproc, feats, cfg):
    rank = _ranking(method, dproc, feats, cfg, seed)
    rows = [_eval_rows(dproc, rank[:k], seed=seed, cfg=cfg,
                       tag=dict(process=process, method=method, seed=seed, k=k))
            for k in sizes if k <= len(rank)]
    log(f"[E11] ranking curve {process:13s} {method:8s} seed={seed}")
    return dict(rows=pd.concat(rows, ignore_index=True), ranking=rank)


# --------------------------------------------------------------------------- #
# main entry
# --------------------------------------------------------------------------- #
def run_random_reference(cfg, out):
    r = _rcfg(cfg)
    o = _ensure(os.path.join(out, "E11_random"))
    df, meta = load_dataset(cfg)
    df = D.assign_splits(df, cfg["split"]["mode"], cfg["split"]["ratios"], cfg["split"]["seed"])
    feats = list(meta["feature_names"])
    sel_path = _find_selections(cfg, out)
    sel = json.load(open(sel_path, encoding="utf-8"))
    log(f"[E11] selections: {sel_path}")
    procs = list(df.process.unique())
    true = meta.get("true_features") or {}
    equiv = meta.get("equivalence")

    pools, jobs_r, jobs_m, jobs_k = {}, [], [], []
    for p in procs:
        dproc = D.process_frame(df, p)
        tr = dproc[dproc.split == "train"]
        kept, removed, _ = FL.pcc_mi_filter(tr[feats].to_numpy(float), tr["ct"].to_numpy(float), feats,
                                            threshold=cfg["pcc_threshold"], seed=0)
        pools[p] = dict(ALL=feats, FILT=kept)
        for pool_name, pool in pools[p].items():
            for k in r["sizes"]:
                if k <= len(pool):
                    jobs_r.append((_job_random, dict(process=p, pool_name=pool_name, pool=pool, k=int(k),
                                                     n_draws=int(r["n_draws"]), dproc=dproc, cfg=cfg,
                                                     true_feats=true.get(p), equivalence=equiv)))
            # make sure the filtered pool's full size is on the grid (= FILTER itself)
            if pool_name == "FILT" and len(pool) not in r["sizes"]:
                jobs_r.append((_job_random, dict(process=p, pool_name="FILT", pool=pool, k=len(pool),
                                                 n_draws=1, dproc=dproc, cfg=cfg,
                                                 true_feats=true.get(p), equivalence=equiv)))
        items = [(m, int(s), fs) for key, fs in sel.items()
                 for (pp, m, s) in [key.split("|")] if pp == p and m in r["methods"]]
        jobs_m.append((_job_methods, dict(process=p, items=items, dproc=dproc, cfg=cfg)))
        for m in r["rank_methods"]:
            for s in r["rank_seeds"]:
                jobs_k.append((_job_ranking, dict(process=p, method=m, seed=int(s), sizes=r["sizes"],
                                                  dproc=dproc, feats=feats, cfg=cfg)))
    _dump({p: dict(FILT=v["FILT"], n_FILT=len(v["FILT"])) for p, v in pools.items()},
          os.path.join(o, "filtered_pools.json"))

    # every job carries a 'method' key so that _run_jobs can order the schedule
    for f, kw in jobs_r:
        kw.setdefault("method", "random")
    for f, kw in jobs_m:
        kw["method"] = "stored"
    # per-job cache: an interrupted run resumes, and the number of files shows the progress
    cdir = _ensure(os.path.join(o, "cache"))
    sz = zlib.crc32(str(r["sizes"]).encode())
    jobs_r = [(_cached, dict(fn=f, cache_path=os.path.join(
        cdir, f"rand_{kw['process']}_{kw['pool_name']}_k{kw['k']}_R{kw['n_draws']}.pkl"), **kw)) for f, kw in jobs_r]
    jobs_m = [(_cached, dict(fn=f, cache_path=os.path.join(
        cdir, f"stored_{kw['process']}_{len(kw['items'])}.pkl"), **kw)) for f, kw in jobs_m]
    jobs_k = [(_cached, dict(fn=f, cache_path=os.path.join(
        cdir, f"rank_{kw['process']}_{kw['method']}_s{kw['seed']}_{sz}.pkl"), **kw)) for f, kw in jobs_k]
    _dump(dict(n_jobs=len(jobs_r) + len(jobs_m) + len(jobs_k)), os.path.join(o, "n_jobs.json"))
    log(f"[E11] {len(jobs_r)} random-subset jobs, {len(jobs_m)} re-evaluation jobs, "
        f"{len(jobs_k)} ranking-curve jobs, workers={cfg.get('workers', 1)}")

    def run(jobs, path):
        if os.path.exists(path):
            log(f"[E11] cached: {path}")
            return pd.read_csv(path), None
        res = _run_jobs(jobs, cfg.get("workers", 1))
        rows = pd.concat([x["rows"] for x in res if len(x["rows"])], ignore_index=True)
        rows.to_csv(path, index=False)
        return rows, res

    meth, _ = run(jobs_m, os.path.join(o, "methods_per_unit.csv"))
    rand, res_r = run(jobs_r, os.path.join(o, "random_per_unit.csv"))
    if res_r is not None:
        pd.DataFrame([x for rr in res_r for x in rr["rec"]]).to_csv(os.path.join(o, "random_recovery.csv"),
                                                                     index=False)
    curves, res_k = run(jobs_k, os.path.join(o, "ranking_curves_per_unit.csv"))
    if res_k is not None:
        _dump({f"{kw['process']}|{kw['method']}|{kw['seed']}": x["ranking"] for (f, kw), x in zip(jobs_k, res_k)},
              os.path.join(o, "rankings.json"))
    analyse(o, rand, meth, curves, sel, meta, pools)


# --------------------------------------------------------------------------- #
# analysis
# --------------------------------------------------------------------------- #
def _interp_unit(rand_unit_k, k):
    """Random mean MRA per unit at size k, linearly interpolated between grid sizes.
    rand_unit_k: DataFrame index=(product, operation), columns=k."""
    ks = np.array(sorted(rand_unit_k.columns))
    if k in ks:
        return rand_unit_k[k]
    lo, hi = ks[ks < k].max(), ks[ks > k].min()
    w = (k - lo) / (hi - lo)
    return (1 - w) * rand_unit_k[lo] + w * rand_unit_k[hi]


def analyse(o, rand, meth, curves, sel, meta, pools):
    rand = rand.copy()
    rand["k"] = rand["k"].astype(int)
    # process-mean MRA of every random draw
    draw_mean = rand.groupby(["process", "pool", "k", "draw"])["MRA"].mean().reset_index()
    summ = draw_mean.groupby(["process", "pool", "k"])["MRA"].agg(
        median="median", mean="mean", p05=lambda x: x.quantile(0.05), p95=lambda x: x.quantile(0.95),
        n="size").reset_index()
    rec_path = os.path.join(o, "random_recovery.csv")
    rec = pd.read_csv(rec_path) if os.path.exists(rec_path) and os.path.getsize(rec_path) > 1 else None
    if rec is not None and len(rec):
        rs = rec.groupby(["process", "pool", "k"])[["precision", "recall", "f1"]].mean().reset_index()
        summ = summ.merge(rs, on=["process", "pool", "k"], how="left")
    summ.to_csv(os.path.join(o, "random_summary.csv"), index=False)

    # per-unit random mean at each k
    unit_k = rand.groupby(["process", "pool", "product", "operation", "k"])["MRA"].mean()
    meth_proc = meth.groupby(["process", "method", "seed", "k"])["MRA"].mean().reset_index()

    # ---- selection skill = method MRA - random MRA at the same k (per unit), both pools -------
    rows = []
    for pool in ("ALL", "FILT"):
        for m in meth.method.unique():
            d_units = []
            for p in meth.process.unique():
                U = unit_k.loc[(p, pool)].unstack("k")          # index (product, operation)
                kmax = max(U.columns)
                mp = meth[(meth.process == p) & (meth.method == m)]
                diffs = []
                for s, g in mp.groupby("seed"):
                    k = int(g.k.iloc[0])
                    if k > kmax or k < min(U.columns):
                        continue
                    ref = _interp_unit(U, k)
                    gg = g.set_index(["product", "operation"])["MRA"]
                    diffs.append((gg - ref.reindex(gg.index)).rename(s))
                if diffs:
                    dd = pd.concat(diffs, axis=1).mean(axis=1)
                    d_units.append(dd)
            if not d_units:
                continue
            d = pd.concat(d_units).dropna()
            nz = d[d != 0]
            p_val = wilcoxon(nz).pvalue if len(nz) > 5 else np.nan
            rows.append(dict(pool=pool, method=m, n_units=len(d), mean_skill=d.mean(), median_skill=d.median(),
                             wins=int((d > 0).sum()), losses=int((d < 0).sum()), wilcoxon_p=p_val,
                             mean_k=meth[meth.method == m].groupby(["process", "seed"]).k.first().mean()))
    skill = pd.DataFrame(rows).sort_values(["pool", "mean_skill"], ascending=[True, False])
    skill.to_csv(os.path.join(o, "skill_vs_random.csv"), index=False)

    # ---- TSFGA percentile among random subsets of its own size (process level) ------------------
    prow = []
    for m in [x for x in ("TSFGA", "BGWO", "GA", "BPSO") if x in set(meth_proc.method)]:
        for _, row in meth_proc[meth_proc.method == m].iterrows():
            for pool in ("ALL", "FILT"):
                dm = draw_mean[(draw_mean.process == row.process) & (draw_mean.pool == pool) &
                               (draw_mean.k == row.k)]["MRA"]
                if len(dm) < 2:
                    continue
                prow.append(dict(method=m, process=row.process, seed=row.seed, k=row.k, pool=pool,
                                 MRA=row.MRA, random_median=dm.median(), random_p95=dm.quantile(0.95),
                                 percentile=100.0 * (dm < row.MRA).mean(),
                                 p_empirical=(1 + (dm >= row.MRA).sum()) / (1 + len(dm))))
    pct = pd.DataFrame(prow)
    pct.to_csv(os.path.join(o, "tsfga_percentile.csv"), index=False)

    # ---- driver recovery vs random at the same k -------------------------------------------------
    if meta.get("true_features") and rec is not None and len(rec):
        rr = []
        recm = rec.groupby(["process", "pool", "k"])[["precision", "recall", "f1"]].mean()
        for key, fs in sel.items():
            p, m, s = key.split("|")
            if m not in set(meth.method) or not fs or p not in meta["true_features"]:
                continue
            k = len(fs)
            mr = M.recovery(fs, meta["true_features"][p], meta.get("equivalence"))
            for pool in ("ALL", "FILT"):
                if (p, pool, k) in recm.index:
                    ref = recm.loc[(p, pool, k)]
                    rr.append(dict(method=m, process=p, seed=int(s), k=k, pool=pool,
                                   **{f"{a}": mr[a] for a in ("precision", "recall", "f1")},
                                   **{f"rand_{a}": ref[a] for a in ("precision", "recall", "f1")}))
        rr = pd.DataFrame(rr)
        if len(rr):
            A = rr.groupby(["pool", "method"])[["k", "precision", "rand_precision", "recall", "rand_recall",
                                                 "f1", "rand_f1"]].mean().reset_index()
            A["f1_gain"] = A.f1 - A.rand_f1
            A.sort_values(["pool", "f1_gain"], ascending=[True, False]).to_csv(
                os.path.join(o, "recovery_vs_random.csv"), index=False)

    # ---- ranking curves (test) ------------------------------------------------------------------
    if curves is not None and len(curves):
        cm = curves.groupby(["process", "method", "seed", "k"])["MRA"].mean().reset_index()
        cm.groupby(["process", "method", "k"])["MRA"].mean().reset_index().to_csv(
            os.path.join(o, "ranking_curves.csv"), index=False)
        # matched size: ranking prefix at exactly TSFGA's k (same seed index where available)
        mrow = []
        ts = meth_proc[meth_proc.method == "TSFGA"]
        for _, t in ts.iterrows():
            for m in cm.method.unique():
                c = cm[(cm.process == t.process) & (cm.method == m) & (cm.k == t.k)]
                if len(c):
                    mrow.append(dict(process=t.process, seed=t.seed, k=t.k, method=m,
                                     MRA_at_TSFGA_k=c.MRA.mean(), TSFGA=t.MRA))
        mt = pd.DataFrame(mrow)
        if len(mt):
            mt.groupby("method")[["k", "MRA_at_TSFGA_k", "TSFGA"]].mean().assign(
                diff=lambda d: d.TSFGA - d.MRA_at_TSFGA_k).to_csv(os.path.join(o, "matched_size_vs_TSFGA.csv"))
    else:
        cm = None

    _plots(o, summ, meth_proc, cm, pools)
    _summary_md(o, summ, skill, pct, meth_proc)
    log(f"[E11] done -> {o}")


# --------------------------------------------------------------------------- #
# figures (readable in black and white: markers and line styles carry the meaning)
# --------------------------------------------------------------------------- #
MARK = {"TSFGA": ("*", "k", 13), "GA": ("*", "w", 13), "BGWO": ("^", "k", 9), "BPSO": ("^", "w", 9),
        "mRMR": ("o", "w", 7), "MI": ("s", "w", 7), "DDA": ("v", "w", 7), "PFI-SBS": ("D", "w", 6),
        "RFE": ("P", "w", 8), "LASSO": ("X", "w", 8), "Boruta": ("h", "w", 8), "ALL": ("o", "k", 6),
        "FILTER": ("s", "k", 6)}
LS = {"mRMR": (0, (1, 1)), "MI": (0, (3, 1)), "DDA": (0, (5, 2, 1, 2)), "PFI-SBS": "-", "RFE": (0, (6, 2))}


def _plots(o, summ, meth_proc, cm, pools):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    procs = list(summ.process.unique())
    n = len(procs)
    ncol = 3 if n > 2 else n
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(5.2 * ncol, 4.2 * nrow), squeeze=False)
    mp = meth_proc.groupby(["process", "method"])[["k", "MRA"]].mean().reset_index()
    for ax, p in zip(axes.ravel(), procs):
        for pool, hatch, col, lab in (("ALL", None, "0.80", "random (all 54)"),
                                      ("FILT", "////", "0.55", "random (filtered)")):
            s = summ[(summ.process == p) & (summ.pool == pool) & (summ.n > 1)].sort_values("k")
            if not len(s):
                continue
            ax.fill_between(s.k, s.p05, s.p95, facecolor="none" if hatch else col, hatch=hatch,
                            edgecolor=col if hatch else "none", alpha=1.0 if hatch else 0.6, lw=0)
            ax.plot(s.k, s["median"], color="0.2" if pool == "FILT" else "0.5",
                    ls="--" if pool == "ALL" else "-.", lw=1.4, label=f"{lab}: median, 5–95%")
        if cm is not None:
            for m in cm.method.unique():
                c = cm[(cm.process == p) & (cm.method == m)].groupby("k").MRA.mean()
                ax.plot(c.index, c.values, color="k", lw=0.8, ls=LS.get(m, ":"), label=f"{m} ranking (test)")
        for _, row in mp[mp.process == p].iterrows():
            mk, fc, ms = MARK.get(row.method, ("o", "w", 6))
            ax.plot(row.k, row.MRA, marker=mk, ms=ms, mfc=fc, mec="k", ls="none", label=row.method, zorder=5)
        ax.set_xscale("log")
        ax.set_xticks([1, 2, 5, 10, 20, 54])
        ax.set_xticklabels(["1", "2", "5", "10", "20", "54"])
        ax.set_title(p)
        ax.set_xlabel("subset size k (log scale)")
        ax.set_ylabel("test MRA")
        ax.grid(alpha=0.3)
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    h, l = axes.ravel()[0].get_legend_handles_labels()
    uniq = dict(zip(l, h))
    fig.legend(uniq.values(), uniq.keys(), loc="lower center", ncol=6, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(os.path.join(o, "fig_E11_size_curves.png"), dpi=200)
    plt.close(fig)

    sk = pd.read_csv(os.path.join(o, "skill_vs_random.csv"))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    order = sk[sk.pool == "ALL"].sort_values("mean_skill", ascending=False).method.tolist()
    x = np.arange(len(order))
    for j, (pool, hatch, fc) in enumerate((("ALL", None, "0.35"), ("FILT", "////", "w"))):
        v = sk[sk.pool == pool].set_index("method").reindex(order)["mean_skill"] * 100
        ax.bar(x + (j - 0.5) * 0.4, v, 0.4, color=fc, hatch=hatch, edgecolor="k",
               label="vs random from all 54" if pool == "ALL" else "vs random from filtered set")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(order, rotation=45, ha="right")
    ax.set_ylabel("MRA gain over random subsets\nof the same size (%p)")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(o, "fig_E11_skill.png"), dpi=200)
    plt.close(fig)


def _summary_md(o, summ, skill, pct, meth_proc):
    L = ["# E11 — random-subset reference and size-matched comparison\n"]
    L.append("## Selection skill: MRA of each method minus the mean MRA of random subsets of the same size\n")
    L.append("Per unit, averaged over seeds; Wilcoxon signed-rank over product–operation units.\n")
    for pool, title in (("ALL", "random subsets drawn from all features"),
                        ("FILT", "random subsets drawn from the stage-1 filtered set")):
        s = skill[skill.pool == pool].copy()
        s["mean_skill_%p"] = (100 * s.mean_skill).round(2)
        L.append(f"\n### {title}\n")
        L.append(s[["method", "mean_k", "mean_skill_%p", "wins", "losses", "wilcoxon_p", "n_units"]]
                 .round(4).to_markdown(index=False))
    if len(pct):
        L.append("\n\n## Percentile of each metaheuristic among random subsets of its own size (process level)\n")
        A = (pct.assign(above_p95=pct.MRA > pct.random_p95, gain=pct.MRA - pct.random_median)
                .groupby(["method", "pool"])
                .agg(mean_k=("k", "mean"), mean_percentile=("percentile", "mean"),
                     min_percentile=("percentile", "min"), share_above_p95=("above_p95", "mean"),
                     mean_gain_over_median=("gain", "mean"), n=("percentile", "size")).reset_index())
        L.append(A.round(3).to_markdown(index=False))
    with open(os.path.join(o, "E11_SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# =========================================================================== #
# E12  structure map: driver density x interaction
# =========================================================================== #
"""
Controlled experiment on fab instances that differ only in the structure of the CT model.

  extra_drivers  (density)     : 0, 8, 16 additional drivers on top of the 10-13 of the original fab
  interaction    (gating)      : 0, 1  share of each extra pair's effect that is a gated interaction
                                 (b acts only when a is above its median; a is uncorrelated with CT alone)

The total extra signal is the same for 8 and 16 extra drivers, so density changes only how widely it is
spread. In every cell the same methods are run, and the question is when population search (TSFGA,
BGWO) beats the ranking-based wrappers (PFI-SBS, RFE, DDA) and filters (mRMR, MI).

The real-fab "signature" is taken from the published numbers only (Tables 5-6): the error reduction of
TSFGA over ALL, over the mean of MI and mRMR, over PFI-SBS and over DDA. Error reduction
ER(a, b) = 1 - (1 - MRA_a) / (1 - MRA_b) removes the difference in MRA level between real and simulated data.
"""

MAP_DEFAULT = dict(
    extra=[0, 8, 16], interaction=[0.0, 1.0], strength=0.5,
    processes=3, products=2, ops=3, records=600,
    seeds=[0, 1, 2, 3, 4],
    methods=["ALL", "TSFGA", "BGWO", "BGWO-acc", "PFI-SBS", "RFE", "DDA", "mRMR", "MI"],
)
# ranking-based methods whose cached validation path is re-scored with the TSFGA fitness (same objective)
PATH_METHODS = ["PFI-SBS", "RFE", "mRMR", "MI"]
# published real-fab averages (Table 6); used only to place the real data on the map
REAL_MRA = {"TSFGA": 0.9346, "ALL": 0.9130, "MI": 0.9099, "mRMR": 0.9098, "PFI-SBS": 0.9277, "DDA": 0.9250}
REAL_PFR_TSFGA = 0.475


def _er(a, b):
    return 1.0 - (1.0 - a) / (1.0 - b)


def _signature(mra):
    """Error-reduction contrasts of TSFGA; `mra` maps method -> mean MRA."""
    filt = np.mean([mra["MI"], mra["mRMR"]])
    return {"vs ALL": _er(mra["TSFGA"], mra["ALL"]), "vs MI/mRMR": _er(mra["TSFGA"], filt),
            "vs PFI-SBS": _er(mra["TSFGA"], mra["PFI-SBS"]), "vs DDA": _er(mra["TSFGA"], mra["DDA"])}


def _mcfg(cfg):
    m = dict(MAP_DEFAULT)
    m.update(cfg.get("map", {}) or {})
    for key in ("extra", "interaction", "seeds", "methods"):
        if not isinstance(m[key], (list, tuple)):
            m[key] = [m[key]]
    return m


def _cells(m):
    out = []
    for e in m["extra"]:
        for g in m["interaction"]:
            if int(e) == 0 and float(g) != float(m["interaction"][0]):
                continue                      # no extra drivers -> the interaction knob has no effect
            out.append((int(e), float(g)))
    return out


def run_structure_map(cfg, out):
    m = _mcfg(cfg)
    cells = [(f"d{e}_g{g:g}", dict(extra_drivers=e, interaction=g, extra_strength=float(m["strength"])), e, g)
             for e, g in _cells(m)]
    _run_cell_map(cfg, out, m, cells, name="E12", folder="E12_map", heatmap=True)


def _run_cell_map(cfg, out, m, cells, name, folder, heatmap):
    """Shared runner of E12 and E13. cells: list of (tag, generator kwargs, x value, y value); x and y are
    stored in the columns 'extra' and 'interaction' (E12: extra drivers, interaction share;
    E13: number of slowly varying features, their correlation with the latent state)."""
    import copy
    o = _ensure(os.path.join(out, folder))
    cache = _ensure(os.path.join(o, "cache"))
    jobs, cell_data = [], {}
    only = m.get("process_filter")
    only = None if not only else ([only] if isinstance(only, str) else list(only))
    # 'order' only changes the schedule (e.g. two machines sharing one cache can work from opposite ends);
    # results and outputs do not depend on it
    cells_sched = cells[::-1] if str(m.get("order", "forward")) == "reverse" else cells
    for tag, kw, e, g in cells_sched:
        c = copy.deepcopy(cfg)
        c["data"] = dict(source="synthetic", path=None, processes=int(m["processes"]),
                         products_per_process=int(m["products"]), ops_per_product=int(m["ops"]),
                         records_per_combo=int(m["records"]), seed=0, noise_sd=cfg["data"].get("noise_sd", 0.1),
                         drift=cfg["data"].get("drift", 0.15), name=tag)
        c["data"].update(kw)                      # a cell may also change the size (E14)
        df, meta = load_dataset(c)
        df = D.assign_splits(df, c["split"]["mode"], c["split"]["ratios"], c["split"]["seed"])
        if only:
            df = df[df.process.isin(only)].reset_index(drop=True)
        feats = list(meta["feature_names"])
        meta_small = {k: v for k, v in meta.items() if k != "proc_cfg"}
        cell_data[tag] = (df, feats, c, e, g)
        for p in df.process.unique():
            dproc = D.process_frame(df, p)
            for meth in m["methods"]:
                for s in m["seeds"]:
                    jobs.append((_map_job, dict(cell=tag, extra=e, interaction=g, process=p, method=meth,
                                                seed=int(s), dproc=dproc, feats=feats, cfg=c, meta=meta_small,
                                                cache_path=os.path.join(cache, f"{tag}_{p}_{meth}_{s}.json"),
                                                name=name)))
    _dump(dict(n_jobs=len(jobs), cells=[t for t, *_ in cells]), os.path.join(o, "n_jobs.json"))
    log(f"[{name}] {len(cells)} cells, {len(jobs)} jobs, workers={cfg.get('workers', 1)}")
    with open(os.path.join(o, "run_started.txt"), "w") as f:
        f.write(str(__import__("time").time()))
    workers = cfg.get("workers", 1)
    for attempt in range(8):
        try:
            res = _run_jobs(jobs, workers)
            break
        except Exception as e:                       # a worker killed by the OS (memory) or crashed
            if "Terminated" not in type(e).__name__ and "terminated" not in str(e):
                raise
            workers = max(2, int(workers * 0.75)) if workers and workers > 2 else workers
            log(f"[{name}] a worker process was terminated; restarting with workers={workers} "
                f"(finished jobs are cached, attempt {attempt + 2})")
    else:
        raise RuntimeError(f"[{name}] workers kept terminating; lower workers and restart")
    rows = pd.DataFrame([r["row"] for r in res])
    pcs = pd.concat([r["pc"] for r in res], ignore_index=True)
    sel = {f"{r['cell']}|{r['process']}|{r['method']}|{r['seed']}": r["selected"] for r in res}
    # same objective for the ranking paths: pick k on the cached validation path by PFR + lambda * MRA
    lam = float(cfg["lambda"])
    extra_pc = []
    for tag, (df, feats, c, e, g) in cell_data.items():
        for p in df.process.unique():
            dproc = D.process_frame(df, p)
            for meth in [x for x in PATH_METHODS if x in m["methods"]]:
                for s_ in m["seeds"]:
                    fp = os.path.join(cache, f"{tag}_{p}_{meth}_{s_}.json")
                    if not os.path.exists(fp):
                        continue
                    ex = json.load(open(fp, encoding="utf-8"))["extra"]
                    curve, ranking = ex.get("curve"), ex.get("ranking")
                    if not curve or not ranking:
                        continue
                    k = max(curve, key=lambda t: (1 - t[0] / len(feats)) + lam * t[1])[0]
                    pc = evaluate_features(dproc, ranking[:int(k)], regressor=c["eval_regressor"], seed=int(s_),
                                           fast=c["eval_fast"], unit=c["eval_unit"], n_jobs=1)
                    extra_pc.append(pc.assign(process=p, method=f"{meth}(λ)", seed=int(s_), cell=tag,
                                              extra=e, interaction=g))
                    rows.loc[len(rows)] = dict(process=p, method=f"{meth}(λ)", seed=int(s_), n_selected=int(k),
                                               MRA=pc.MRA.mean(), cell=tag, extra=e, interaction=g)
    if extra_pc:
        pcs = pd.concat([pcs] + extra_pc, ignore_index=True)
    rows.to_csv(os.path.join(o, "map_summary_by_seed.csv"), index=False)
    pcs.to_csv(os.path.join(o, "map_per_unit.csv"), index=False)
    _dump(sel, os.path.join(o, "map_selections.json"))
    analyse_map(o, rows, pcs, m, name=name, heatmap=heatmap)


# --------------------------------------------------------------------------------------------------------- #
# E13  time structure: a latent congestion state and slowly varying window features
# --------------------------------------------------------------------------------------------------------- #
# Hypothesis: in the real extract many of the 54 features are window aggregates (previous 24 h / previous week)
# that change slowly over the 90 days and act like a time stamp ('ID-like' keys), while CT also follows a slowly
# varying congestion state that no single feature measures. A model can then recover that state only from a
# combination of such features. The simulated fab of the paper has neither, which may be why the subsets there
# are small (TSFGA 7-8 features) while on the real fab every method kept many (TSFGA 28, PFI-SBS 42-51).
# cell spec "tag:time_state:time_feats:time_rho"
TMAP_DEFAULT = dict(
    cells=["L0_m0:0:0:0", "L5_m0:0.5:0:0", "L5_m16_r0:0.5:16:0", "L5_m16_r3:0.5:16:0.3", "L0_m16_r0:0:16:0"],
    tau_days=3.0, processes=3, products=2, ops=3, records=600, seeds=[0, 1, 2, 3, 4],
    methods=["ALL", "TSFGA", "BGWO", "BGWO-acc", "PFI-SBS", "RFE", "DDA", "mRMR", "MI"],
)


def _tcfg(cfg):
    m = dict(TMAP_DEFAULT)
    m.update(cfg.get("tmap", {}) or {})
    for key in ("cells", "seeds", "methods"):
        if not isinstance(m[key], (list, tuple)):
            m[key] = [m[key]]
    return m


def run_time_map(cfg, out):
    m = _tcfg(cfg)
    cells = []
    for spec in m["cells"]:
        tag, s, k, r = str(spec).split(":")
        kw = dict(time_state=float(s), time_feats=int(k), time_rho=float(r), time_tau_days=float(m["tau_days"]))
        cells.append((tag, kw, int(k), float(r)))
    _run_cell_map(cfg, out, m, cells, name="E13", folder="E13_time", heatmap=False)


# --------------------------------------------------------------------------------------------------------- #
# E14  data volume: number of product-operation units per process and records per unit
# --------------------------------------------------------------------------------------------------------- #
# Hypothesis: the real fab has about 25x more validation records per process than the simulated cells (more
# units and more records per unit). The GA's fitness is then far less noisy and weak features add measurable
# accuracy, so the fitness (1 - k/54) + 2 MRA can keep many features (TSFGA kept 28 on the real fab).
# cell spec "tag:products:ops:records"
SMAP_DEFAULT = dict(
    cells=["N6x600:2:3:600", "N24x600:4:6:600", "N6x2400:2:3:2400"],
    processes=3, products=2, ops=3, records=600, seeds=[0, 1, 2, 3, 4],
    methods=["ALL", "TSFGA", "BGWO", "BGWO-acc", "PFI-SBS", "RFE", "DDA", "mRMR", "MI"],
)


def run_size_map(cfg, out):
    m = dict(SMAP_DEFAULT)
    m.update(cfg.get("smap", {}) or {})
    for key in ("cells", "seeds", "methods"):
        if not isinstance(m[key], (list, tuple)):
            m[key] = [m[key]]
    cells = []
    for spec in m["cells"]:
        tag, npr, nop, nrec = str(spec).split(":")
        kw = dict(products_per_process=int(npr), ops_per_product=int(nop), records_per_combo=int(nrec))
        cells.append((tag, kw, int(npr) * int(nop), int(nrec)))
    _run_cell_map(cfg, out, m, cells, name="E14", folder="E14_size", heatmap=False)


def _map_job(cell, extra, interaction, process, method, seed, dproc, feats, cfg, meta, cache_path, name="E12"):
    from .experiments import _job
    r = _job(process, method, seed, dproc, feats, cfg, meta, cache_path, tag=f"{name} {cell}")
    for d in (r["row"],):
        d.update(cell=cell, extra=extra, interaction=interaction)
    r["pc"] = r["pc"].assign(cell=cell, extra=extra, interaction=interaction)
    r.update(cell=cell)
    return r


def analyse_map(o, rows, pcs, m, name="E12", heatmap=True):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pcs = pcs.copy()
    # per unit: average over seeds
    u = pcs.groupby(["cell", "extra", "interaction", "process", "product", "operation", "method"])["MRA"].mean()
    u = u.unstack("method")
    cell_mra = u.groupby(["cell", "extra", "interaction"]).mean()
    cell_mra.to_csv(os.path.join(o, "map_MRA_by_cell.csv"))
    size = rows.groupby(["cell", "method"])["n_selected"].mean().unstack("method")
    size.to_csv(os.path.join(o, "map_subset_size_by_cell.csv"))
    if "rec_f1" in rows.columns:
        rows.groupby(["cell", "method"])["rec_f1"].mean().unstack("method").to_csv(
            os.path.join(o, "map_recovery_f1_by_cell.csv"))
    ranking = [x for x in ("PFI-SBS", "RFE", "DDA") if x in u.columns]
    pairs = [("TSFGA", "PFI-SBS"), ("TSFGA", "RFE"), ("TSFGA", "DDA"), ("TSFGA", "MI"), ("TSFGA", "mRMR"),
             ("TSFGA", "ALL"), ("BGWO", "PFI-SBS"), ("BGWO", "RFE"), ("BGWO", "TSFGA"),
             ("TSFGA-pm05", "PFI-SBS"), ("TSFGA-pm05", "TSFGA"),
             ("TSFGA-acc", "PFI-SBS"), ("TSFGA-acc", "ALL"), ("TSFGA-acc", "TSFGA"), ("TSFGA-acc", "BGWO-acc"),
             ("TSFGA-l20", "PFI-SBS"), ("TSFGA-l20", "ALL"), ("TSFGA-l20", "TSFGA")]
    trow = []
    for (cell, e, g), d in u.groupby(["cell", "extra", "interaction"]):
        for a, b in pairs:
            if a in d.columns and b in d.columns:
                diff = (d[a] - d[b]).dropna()
                nz = diff[diff != 0]
                trow.append(dict(cell=cell, extra=e, interaction=g, contrast=f"{a} - {b}",
                                 mean_diff_pp=100 * diff.mean(), wins=int((diff > 0).sum()),
                                 losses=int((diff < 0).sum()),
                                 wilcoxon_p=wilcoxon(nz).pvalue if len(nz) > 5 else np.nan))
        # same objective (PFR + lambda*MRA): population search vs the ranking paths re-scored with it
        lam_rank = [x for x in (f"{r}(λ)" for r in PATH_METHODS) if x in d.columns]
        if lam_rank:
            best_l = d[lam_rank].mean().idxmax()
            for a in ("TSFGA", "TSFGA-pm05", "BGWO"):
                if a in d.columns:
                    diff = (d[a] - d[best_l]).dropna()
                    nz = diff[diff != 0]
                    trow.append(dict(cell=cell, extra=e, interaction=g,
                                     contrast=f"{a} - best ranking, same objective ({best_l})",
                                     mean_diff_pp=100 * diff.mean(), wins=int((diff > 0).sum()),
                                     losses=int((diff < 0).sum()),
                                     wilcoxon_p=wilcoxon(nz).pvalue if len(nz) > 5 else np.nan))
        # accuracy objective: BGWO maximising validation MRA vs the ranking wrappers' best k
        for acc_m in ("BGWO-acc", "TSFGA-acc"):
            if ranking and acc_m in d.columns:
                best_rank = d[ranking].mean().idxmax()
                diff = (d[acc_m] - d[best_rank]).dropna()
                nz = diff[diff != 0]
                trow.append(dict(cell=cell, extra=e, interaction=g,
                                 contrast=f"{acc_m} - best ranking, accuracy objective ({best_rank})",
                                 mean_diff_pp=100 * diff.mean(), wins=int((diff > 0).sum()),
                                 losses=int((diff < 0).sum()),
                                 wilcoxon_p=wilcoxon(nz).pvalue if len(nz) > 5 else np.nan))
        if ranking:
            best_rank = d[ranking].mean().idxmax()
            for a in ("TSFGA", "TSFGA-pm05", "BGWO"):
                if a in d.columns:
                    diff = (d[a] - d[best_rank]).dropna()
                    nz = diff[diff != 0]
                    trow.append(dict(cell=cell, extra=e, interaction=g, contrast=f"{a} - best ranking ({best_rank})",
                                     mean_diff_pp=100 * diff.mean(), wins=int((diff > 0).sum()),
                                     losses=int((diff < 0).sum()),
                                     wilcoxon_p=wilcoxon(nz).pvalue if len(nz) > 5 else np.nan))
    T = pd.DataFrame(trow)
    T.to_csv(os.path.join(o, "map_contrasts.csv"), index=False)

    # real-data signature and distance of every cell
    real = _signature(REAL_MRA)
    srow = []
    for (cell, e, g), r in cell_mra.iterrows():
        mra = r.to_dict()
        if not all(k in mra for k in ("TSFGA", "ALL", "MI", "mRMR", "PFI-SBS", "DDA")):
            continue
        sig = _signature(mra)
        dist = float(np.sqrt(np.mean([(sig[k] - real[k]) ** 2 for k in real])))
        pfr = 1 - size.loc[cell, "TSFGA"] / 54 if "TSFGA" in size.columns else np.nan
        srow.append(dict(cell=cell, extra=e, interaction=g, **{f"ER {k}": v for k, v in sig.items()},
                         TSFGA_PFR=pfr, distance_to_real=dist))
        for var in ("TSFGA-l20", "TSFGA-acc"):           # the variant in the place of TSFGA
            if var in mra and np.isfinite(mra[var]):
                sig_v = _signature(dict(mra, TSFGA=mra[var]))
                dist_v = float(np.sqrt(np.mean([(sig_v[k] - real[k]) ** 2 for k in real])))
                pfr_v = 1 - size.loc[cell, var] / 54 if var in size.columns else np.nan
                srow.append(dict(cell=f"{cell} [{var}]", extra=e, interaction=g,
                                 **{f"ER {k}": v for k, v in sig_v.items()}, TSFGA_PFR=pfr_v, distance_to_real=dist_v))
    srow.append(dict(cell="REAL (published)", extra=np.nan, interaction=np.nan,
                     **{f"ER {k}": v for k, v in real.items()}, TSFGA_PFR=REAL_PFR_TSFGA, distance_to_real=0.0))
    S = pd.DataFrame(srow)
    S.to_csv(os.path.join(o, "map_signature.csv"), index=False)

    if heatmap:
        _map_heatmaps(o, rows, T, S)
    _map_summary(o, cell_mra, size, T, S, name)


def _map_heatmaps(o, rows, T, S):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # heatmaps (grey scale, numbers printed in each cell)
    E_ = sorted({int(x) for x in rows.extra})
    G_ = sorted({float(x) for x in rows.interaction})
    panels = [("BGWO - best ranking, same objective", "same objective (PFR + λ·MRA):\nBGWO − best ranking path (%p)"),
              ("BGWO-acc - best ranking, accuracy", "accuracy objective:\nBGWO − best ranking wrapper (%p)"),
              ("TSFGA - ALL", "TSFGA − all features (%p)"),
              ("distance", "distance of the signature\nto the real fab")]
    fig, axes = plt.subplots(1, 4, figsize=(17, 3.8))
    for ax, (key, title) in zip(axes, panels):
        M_ = np.full((len(G_), len(E_)), np.nan)
        for i, g in enumerate(G_):
            for j, e in enumerate(E_):
                if key == "distance":
                    v = S[(S.extra == e) & (S.interaction == g)].distance_to_real
                else:
                    sel_ = T[(T.extra == e) & (T.interaction == g) & T.contrast.str.startswith(key)]
                    v = sel_.mean_diff_pp
                if len(v):
                    M_[i, j] = float(v.iloc[0])
        if key == "distance":
            im = ax.imshow(M_, cmap="Greys_r", origin="lower", aspect="auto")
        else:
            lim = np.nanmax(np.abs(M_)) if np.isfinite(M_).any() else 1
            im = ax.imshow(M_, cmap="Greys", origin="lower", aspect="auto", vmin=-lim, vmax=lim)
        for i in range(len(G_)):
            for j in range(len(E_)):
                if np.isfinite(M_[i, j]):
                    ax.text(j, i, f"{M_[i, j]:+.2f}" if key != "distance" else f"{M_[i, j]:.3f}",
                            ha="center", va="center", fontsize=10,
                            color="w" if (key != "distance" and abs(M_[i, j]) > 0.5 * np.nanmax(np.abs(M_)))
                            else "k", bbox=dict(boxstyle="round,pad=0.15", fc="w", ec="none", alpha=0.8))
        ax.set_xticks(range(len(E_)))
        ax.set_xticklabels([str(e) for e in E_])
        ax.set_yticks(range(len(G_)))
        ax.set_yticklabels([f"{g:g}" for g in G_])
        ax.set_xlabel("extra drivers (density)")
        ax.set_ylabel("interaction share")
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(o, "fig_E12_map.png"), dpi=200)
    plt.close(fig)


def _map_summary(o, cell_mra, size, T, S, name):
    title = {"E12": "structure map (driver density x interaction)",
             "E13": "time structure (latent congestion state x slowly varying window features)",
             "E14": "data volume (units per process x records per unit)"}.get(name, "")
    L = [f"# {name} — {title}\n",
         "## Mean test MRA per cell\n", cell_mra.round(4).to_markdown(),
         "\n\n## Mean subset size per cell\n", size.round(1).to_markdown(),
         "\n\n## Paired contrasts (per unit, averaged over seeds; Wilcoxon over units)\n",
         T.round(4).to_markdown(index=False),
         "\n\n## Signature: error reduction of TSFGA, simulated cells vs the real fab (published numbers)\n",
         S.round(3).to_markdown(index=False)]
    with open(os.path.join(o, f"{name}_SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    log(f"[{name}] done -> {o}")
