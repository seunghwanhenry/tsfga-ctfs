"""Manuscript figure for E11 (random-subset reference and size-matched comparison).

Greyscale and print-safe. Reads the CSV files written by `run_experiments.py --exp random`.

    python tools/fig_E11_manuscript.py <E11_random folder> <output folder>

Panels
  (a) test MRA against subset size k, averaged over the six processes: random subsets drawn from all 54
      features (median and 5-95% range), random subsets drawn from the stage-1 filtered set (median),
      the five ranking paths and their upper envelope, and the size and accuracy of every method.
  (b) the upper region of (a), enlarged.
  (c) selection skill: method MRA minus the MRA of random subsets of the same size, per product-operation
      unit, mean over the 90 units with a 95% bootstrap interval, for both random pools.
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ctfs.revision import _interp_unit  # noqa: E402

RANKINGS = ["PFI-SBS", "RFE", "mRMR", "MI", "DDA"]
# marker, filled?, size  (black-and-white encoding; filled = proposed / recommended instances)
MARK = {
    "TSFGA": ("*", True, 120), "BGWO": ("^", True, 60), "GA": ("*", False, 110), "BPSO": ("^", False, 60),
    "PFI-SBS": ("D", False, 34), "RFE": ("P", False, 50), "mRMR": ("o", False, 42), "MI": ("s", False, 40),
    "DDA": ("v", False, 50), "Boruta": ("h", False, 50), "LASSO": ("X", False, 50), "FILTER": ("s", True, 36),
    "ALL": ("o", True, 40),
}
ORDER = ["TSFGA", "GA", "BGWO", "BPSO", "PFI-SBS", "RFE", "mRMR", "MI", "DDA", "Boruta", "LASSO", "FILTER", "ALL"]

plt.rcdefaults()  # ctfs.plots applies a seaborn theme on import; start this figure from plain defaults
plt.rcParams.update({
    "axes.grid": False, "axes.facecolor": "white", "figure.facecolor": "white",
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.minor.width": 0.4, "ytick.minor.width": 0.4, "axes.edgecolor": "0.25", "pdf.fonttype": 42,
    "ps.fonttype": 42, "savefig.dpi": 600,
})


def load(d):
    rs = pd.read_csv(os.path.join(d, "random_summary.csv"))
    rc = pd.read_csv(os.path.join(d, "ranking_curves.csv"))
    mu = pd.read_csv(os.path.join(d, "methods_per_unit.csv"))
    rpu = pd.read_csv(os.path.join(d, "random_per_unit.csv"))
    return rs, rc, mu, rpu


def unit_skill(meth, rand):
    """Per-unit skill (method MRA - random mean MRA at the same k), as in ctfs.revision.analyse."""
    rand = rand.copy()
    rand["k"] = rand["k"].astype(int)
    unit_k = rand.groupby(["process", "pool", "product", "operation", "k"])["MRA"].mean()
    out = {}
    for pool in ("ALL", "FILT"):
        for m in meth.method.unique():
            d_units = []
            for p in meth.process.unique():
                U = unit_k.loc[(p, pool)].unstack("k")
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
                    d_units.append(pd.concat(diffs, axis=1).mean(axis=1))
            if d_units:
                out[(pool, m)] = pd.concat(d_units).dropna().values
    return out


def boot_ci(x, n=5000, seed=0):
    rng = np.random.default_rng(seed)
    b = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return np.percentile(b, [2.5, 97.5])


def draw_size_panel(ax, rs, rc, pts, zoom=False):
    nproc = rs.process.nunique()

    def pmean(pool, cols):  # mean over processes, only at sizes every process has
        g = rs[rs.pool == pool].groupby("k")
        return g[cols].mean()[g.size() == nproc]

    allp = pmean("ALL", ["median", "p05", "p95"])
    filt = pmean("FILT", ["median"])
    curves = rc.groupby(["method", "k"])["MRA"].mean().unstack("method")
    env = curves[RANKINGS].max(axis=1)

    ax.fill_between(allp.index, allp.p05, allp.p95, color="0.86", lw=0, zorder=1)
    ax.plot(allp.index, allp["median"], color="0.45", lw=1.1, zorder=2)
    ax.plot(filt.index, filt["median"], color="0.45", lw=1.1, ls=(0, (4, 2)), zorder=2)
    for m in RANKINGS:
        ax.plot(curves.index, curves[m], color="0.62", lw=0.6, zorder=3)
    ax.plot(env.index, env.values, color="0", lw=1.3, zorder=4)

    for m in ORDER[::-1]:
        if m not in pts.index:
            continue
        mk, filled, size = MARK[m]
        if zoom:
            size *= 1.35
        ax.scatter(pts.loc[m, "k"], pts.loc[m, "MRA"], marker=mk, s=size, zorder=6 if m in ("TSFGA", "BGWO") else 5,
                   facecolor="black" if filled else "white", edgecolor="black", linewidth=0.7)

    ax.set_xscale("log")
    ticks = [1, 2, 5, 10, 20, 54] if not zoom else [3, 5, 7, 10, 20, 54]
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel("subset size $k$ (log scale)")
    ax.set_ylabel("test MRA (mean over six processes)")
    ax.grid(axis="y", color="0.92", lw=0.5, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return env, curves


def main(d, out):
    os.makedirs(out, exist_ok=True)
    rs, rc, mu, rpu = load(d)
    pts = mu.groupby("method")[["MRA", "k"]].mean()

    W, H = 7.1, 7.0                      # inches (double-column width)
    fig = plt.figure(figsize=(W, H))

    def box(l, b, w, h):                 # axes position in inches
        return fig.add_axes([l / W, b / H, w / W, h / H])

    axa = box(0.62, 4.15, 2.95, 2.55)
    axb = box(4.05, 4.15, 2.95, 2.55)
    axl = box(0.62, 3.05, 6.4, 0.62)
    axc = box(0.62, 0.55, 6.4, 2.05)

    env, curves = draw_size_panel(axa, rs, rc, pts)
    axa.set_xlim(0.9, 62)
    axa.set_title("(a) accuracy against subset size", loc="left")
    # zoom window
    x0, x1, y0, y1 = 2.8, 62, 0.684, 0.748
    axa.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=0.6, ls=(0, (2, 1.5)), ec="0.2",
                                zorder=7))
    axa.text(x0 * 0.96, y1, "(b)", fontsize=7.5, ha="right", va="top", color="0.2")

    draw_size_panel(axb, rs, rc, pts, zoom=True)
    axb.set_xlim(x0, x1)
    axb.set_ylim(y0, y1)
    axb.set_title("(b) upper region of (a), enlarged", loc="left")
    axb.set_ylabel("")

    # matched-size reading at TSFGA's mean size (values from matched_size_vs_TSFGA.csv, which interpolates
    # each process's ranking path at that process's own TSFGA size)
    kt, mt = pts.loc["TSFGA", "k"], pts.loc["TSFGA", "MRA"]
    ms = pd.read_csv(os.path.join(d, "matched_size_vs_TSFGA.csv")).set_index("method")
    best = ms.MRA_at_TSFGA_k.idxmax()
    ke = ms.loc[best, "MRA_at_TSFGA_k"]
    axb.annotate("", xy=(kt, ke), xytext=(kt, mt + 0.0017),
                 arrowprops=dict(arrowstyle="<->", lw=0.6, color="0.2", shrinkA=0, shrinkB=0))
    axb.text(kt * 1.05, 0.7312, f"{(ke - mt) * 100:+.1f} %p", ha="left", va="center", fontsize=7)
    wb = dict(boxstyle="square,pad=0.15", facecolor="white", edgecolor="none", alpha=0.9)
    kb, mb = pts.loc["BGWO", "k"], pts.loc["BGWO", "MRA"]
    axb.annotate(f"BGWO: $k$ = {kb:.1f}, MRA = {mb:.3f}", xy=(kb, mb), xytext=(kb * 1.06, mb + 0.0035),
                 fontsize=7, ha="left", va="bottom", bbox=wb,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3", shrinkA=0, shrinkB=3))
    axb.annotate(f"TSFGA: $k$ = {kt:.1f}, MRA = {mt:.3f}", xy=(kt, mt), xytext=(kt, mt - 0.0135),
                 fontsize=7, ha="center", va="top", bbox=wb,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3", shrinkA=0, shrinkB=4))

    # shared legend
    axl.axis("off")
    line_h = [
        Patch(facecolor="0.86", edgecolor="none", label="random subsets from all 54 features: 5–95% range"),
        Line2D([], [], color="0.45", lw=1.1, label="random subsets from all 54 features: median"),
        Line2D([], [], color="0.45", lw=1.1, ls=(0, (4, 2)), label="random subsets from the stage-1 filtered set: median"),
        Line2D([], [], color="0.62", lw=0.6, label="ranking paths (PFI-SBS, RFE, mRMR, MI, DDA)"),
        Line2D([], [], color="0", lw=1.3, label="best ranking path at each $k$ (upper envelope)"),
    ]
    mark_h = []
    for m in ORDER:
        mk, filled, size = MARK[m]
        mark_h.append(Line2D([], [], ls="none", marker=mk, markersize=np.sqrt(size) * 0.95,
                             markerfacecolor="black" if filled else "white", markeredgecolor="black",
                             markeredgewidth=0.7, label=m))
    leg1 = axl.legend(handles=line_h, loc="upper left", bbox_to_anchor=(-0.01, 1.12), ncol=2, frameon=False,
                      handlelength=2.4, columnspacing=1.6, labelspacing=0.3, borderaxespad=0)
    axl.add_artist(leg1)
    axl.legend(handles=mark_h, loc="lower left", bbox_to_anchor=(-0.01, -0.22), ncol=7, frameon=False,
               handlelength=1.0, columnspacing=1.3, labelspacing=0.3, handletextpad=0.55, borderaxespad=0)

    # (c) skill vs random
    sk = unit_skill(mu, rpu)
    methods = [m for m in pd.read_csv(os.path.join(d, "skill_vs_random.csv")).query("pool=='ALL'")
               .sort_values("mean_skill", ascending=False).method if m != "ALL"]
    x = np.arange(len(methods))
    rows = []
    for i, m in enumerate(methods):
        for j, (pool, face, dx) in enumerate([("ALL", "black", -0.13), ("FILT", "white", 0.13)]):
            v = sk.get((pool, m))
            if v is None:
                continue
            lo, hi = boot_ci(v)
            mean = v.mean()
            axc.plot([i + dx, i + dx], [lo * 100, hi * 100], color="black", lw=0.8, zorder=3)
            axc.scatter(i + dx, mean * 100, s=26, marker="o", facecolor=face, edgecolor="black", lw=0.7, zorder=4)
            rows.append(dict(pool=pool, method=m, n_units=len(v), mean_skill_pp=mean * 100,
                             ci_lo_pp=lo * 100, ci_hi_pp=hi * 100, wins=int((v > 0).sum())))
    tab = pd.DataFrame(rows)
    axc.axhline(0, color="0.3", lw=0.6, zorder=2)
    labels = []
    for m in methods:
        w = tab[(tab.pool == "ALL") & (tab.method == m)]
        labels.append(f"{m}\n{int(w.wins.iloc[0])}/{int(w.n_units.iloc[0])}")
    axc.set_xticks(x)
    axc.set_xticklabels(labels)
    axc.tick_params(axis="x", length=0)
    axc.set_xlim(-0.6, len(methods) - 0.4)
    axc.set_ylabel("MRA gain over random\nsubsets of equal size (%p)")
    axc.set_title("(c) selection skill against random subsets of the same size", loc="left")
    axc.grid(axis="y", color="0.92", lw=0.5, zorder=0)
    for s in ("top", "right"):
        axc.spines[s].set_visible(False)
    axc.set_xlabel("method  (below the name: units with a gain over random subsets from all 54 features)",
                   fontsize=7.2, color="0.2", labelpad=4)
    h = [Line2D([], [], ls="none", marker="o", markerfacecolor="black", markeredgecolor="black", markersize=5,
                label="random subsets drawn from all 54 features"),
         Line2D([], [], ls="none", marker="o", markerfacecolor="white", markeredgecolor="black", markersize=5,
                label="random subsets drawn from the stage-1 filtered set"),
         Line2D([], [], color="black", lw=0.8, label="95% bootstrap interval over the 90 units")]
    axc.legend(handles=h, loc="lower left", bbox_to_anchor=(0.01, 0.03), frameon=False, ncol=1,
               handlelength=1.6)

    for ext in ("pdf", "png", "tiff"):
        kw = {"pil_kwargs": {"compression": "tiff_lzw"}} if ext == "tiff" else {}
        fig.savefig(os.path.join(out, f"Fig_E11_random_reference.{ext}"), **kw)
    plt.close(fig)
    tab.to_csv(os.path.join(out, "Fig_E11_panel_c_values.csv"), index=False)
    m_at = {m: float(np.interp(np.log(kt), np.log(curves.index.values.astype(float)), curves[m].values))
            for m in RANKINGS}
    pd.Series(m_at, name=f"MRA_at_k={kt:.2f}").to_csv(os.path.join(out, "Fig_E11_panel_b_matched.csv"))
    print(tab.round(2).to_string(index=False))
    print(f"envelope at TSFGA k={kt:.2f}: {ke:.4f}  (TSFGA {mt:.4f})")
    print(m_at)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
