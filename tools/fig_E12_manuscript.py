"""Manuscript figure for E12 (structure map: driver density x interaction), greyscale and print-safe.

    python tools/fig_E12_manuscript.py <E12_map folder> <output folder>

Panels
  (a) rank of each method by mean test MRA in every simulated cell, next to its rank on the real fab
      (published Table 6). Only the six methods with a published real-fab value are ranked.
  (b) error reduction of TSFGA, 1 - (1 - MRA_TSFGA) / (1 - MRA_other), against all features, the filters
      (mean of MI and mRMR), PFI-SBS and DDA, per cell and on the real fab; distance of each cell's
      signature to the real one under the axis.
  (c) mean subset size per cell, with the real-fab TSFGA size (54 x (1 - PFR)).
  (d) matched objectives, per cell: TSFGA and BGWO minus the best ranking path re-scored with the same
      fitness (PFR + lambda * MRA), and BGWO-acc minus the best ranking wrapper (both maximise accuracy);
      mean over the 18 product-operation units with a 95% bootstrap interval.
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ctfs.revision import REAL_MRA, REAL_PFR_TSFGA  # noqa: E402

N_FEATS = 54
CELL_ORDER = ["d0_g0", "d8_g0", "d8_g1", "d16_g0", "d16_g1"]
CELL_LABEL = {"d0_g0": "base\n(0)", "d8_g0": "+8\nadditive", "d8_g1": "+8\ngated",
              "d16_g0": "+16\nadditive", "d16_g1": "+16\ngated"}
MARK = {  # same encoding as the E11 figure
    "TSFGA": ("*", True, 120), "BGWO": ("^", True, 60), "PFI-SBS": ("D", False, 34), "RFE": ("P", False, 50),
    "mRMR": ("o", False, 42), "MI": ("s", False, 40), "DDA": ("v", False, 50), "ALL": ("o", True, 40),
}
RANKED = ["TSFGA", "PFI-SBS", "DDA", "MI", "mRMR", "ALL"]          # methods with a published real-fab MRA
SIG = [("ER vs ALL", "vs all features", "o", True), ("ER vs MI/mRMR", "vs MI / mRMR (mean)", "s", False),
       ("ER vs PFI-SBS", "vs PFI-SBS", "D", False), ("ER vs DDA", "vs DDA", "v", False)]

plt.rcdefaults()
plt.rcParams.update({
    "axes.grid": False, "axes.facecolor": "white", "figure.facecolor": "white",
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.2, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.0, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.edgecolor": "0.25", "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 600,
})


def mk(ax, x, y, m, z=4, size=None, **kw):
    mark, filled, s = MARK[m]
    ax.scatter(x, y, marker=mark, s=size or s, facecolor="k" if filled else "w", edgecolor="k",
               linewidth=0.8, zorder=z, **kw)


def main(d, out, cell_order=None, cell_label=None, prefix="Fig_E12", stem_name="structure_map"):
    """cell_order / cell_label default to the E12 cells; E13 passes its own (tools/fig_E13_manuscript.py)."""
    cell_order = cell_order or CELL_ORDER
    cell_label = cell_label or CELL_LABEL
    os.makedirs(out, exist_ok=True)
    mra = pd.read_csv(os.path.join(d, "map_MRA_by_cell.csv")).set_index("cell")
    size = pd.read_csv(os.path.join(d, "map_subset_size_by_cell.csv")).set_index("cell")
    sig = pd.read_csv(os.path.join(d, "map_signature.csv")).set_index("cell")
    cells = [c for c in cell_order if c in mra.index]
    xs = np.arange(len(cells) + 1)                      # last column: real fab
    xl = [cell_label[c] for c in cells] + ["real\nfab"]

    W, H = 7.1, 5.9
    fig = plt.figure(figsize=(W, H))
    box = lambda l, b, w, h: fig.add_axes([l / W, b / H, w / W, h / H])  # noqa: E731
    axa = box(0.55, 3.3, 2.9, 2.3)
    axb = box(4.05, 3.3, 2.95, 2.3)
    axc = box(0.55, 0.62, 2.9, 2.0)
    axd = box(4.05, 0.62, 2.95, 2.0)
    for ax in (axa, axb, axc):
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xticks(xs)
        ax.set_xticklabels(xl)
        ax.set_xlim(-0.45, len(cells) + 0.45)
        ax.axvspan(len(cells) - 0.5, len(cells) + 0.5, color="0.92", zorder=0, lw=0)

    # (a) ranks
    R = pd.DataFrame({c: mra.loc[c, RANKED].rank(ascending=False) for c in cells})
    R["real"] = pd.Series({m: REAL_MRA[m] for m in RANKED}).rank(ascending=False)
    for m in RANKED:
        y = R.loc[m].values
        lw, col, ls = (1.6, "k", "-") if m == "TSFGA" else (0.8, "0.45", "-")
        axa.plot(xs, y, color=col, lw=lw, ls=ls, zorder=2 if m != "TSFGA" else 3)
        mk(axa, xs, y, m, size=MARK[m][2] * (0.8 if m != "TSFGA" else 0.9))
        axa.text(xs[-1] + 0.28, y[-1], m, va="center", ha="left", fontsize=7, fontweight="bold" if m == "TSFGA" else None)
    axa.set_ylim(len(RANKED) + 0.5, 0.5)
    axa.set_yticks(range(1, len(RANKED) + 1))
    axa.set_ylabel("rank by mean test MRA (1 = best)")
    axa.set_xlim(-0.45, len(cells) + 1.3)
    axa.set_title("(a) method ranking, simulated cells vs real fab", loc="left")

    # (b) signature
    real_sig = sig.loc["REAL (published)"]
    off = np.linspace(-0.18, 0.18, len(SIG))
    for (col, lab, mark, filled), o in zip(SIG, off):
        y = [sig.loc[c, col] * 100 for c in cells] + [real_sig[col] * 100]
        axb.plot(xs[:-1] + o, y[:-1], color="0.35", lw=0.8, zorder=2)
        axb.scatter(xs + o, y, marker=mark, s=30, facecolor="k" if filled else "w", edgecolor="k", lw=0.8,
                    zorder=4, label=lab)
    axb.axhline(0, color="0.3", lw=0.6, ls=(0, (3, 2)), zorder=1)
    axb.set_ylabel("error reduction of TSFGA (%)")
    axb.set_title("(b) TSFGA error-reduction signature", loc="left")
    axb.legend(loc="upper left", frameon=False, handletextpad=0.3, borderaxespad=0.2, ncol=1)
    lo, hi = axb.get_ylim()
    axb.set_ylim(lo - 0.10 * (hi - lo), hi)
    lo = axb.get_ylim()[0]
    for c, x in zip(cells, xs):
        axb.text(x, lo + 0.03 * (hi - lo), f"d={sig.loc[c, 'distance_to_real']:.2f}", ha="center", va="bottom",
                 fontsize=6.5, color="0.2")

    # (c) subset size
    meths = [m for m in ["TSFGA", "BGWO", "PFI-SBS", "RFE", "DDA", "mRMR", "MI"] if m in size.columns]
    off = np.linspace(-0.3, 0.3, len(meths))
    for m, o in zip(meths, off):
        y = [size.loc[c, m] for c in cells]
        mk(axc, xs[:-1] + o, y, m, size=MARK[m][2] * 0.6)
    mk(axc, [xs[-1]], [N_FEATS * (1 - REAL_PFR_TSFGA)], "TSFGA", size=MARK["TSFGA"][2] * 0.6)
    axc.set_ylabel("mean subset size k")
    axc.set_ylim(0, N_FEATS * 0.85)
    axc.set_title("(c) subset size", loc="left")
    h = [Line2D([], [], ls="", marker=MARK[m][0], ms=np.sqrt(MARK[m][2] * 0.6), mfc="k" if MARK[m][1] else "w",
                mec="k", mew=0.8, label=m) for m in meths]
    axc.legend(handles=h, loc="upper left", ncol=4, frameon=False, handletextpad=0.1, columnspacing=0.6,
               borderaxespad=0.1, fontsize=6.6)

    # (d) matched objectives
    pu = pd.read_csv(os.path.join(d, "map_per_unit.csv"))
    U = pu.groupby(["cell", "process", "product", "operation", "method"])["MRA"].mean().unstack("method")
    lam = [f"{m}(λ)" for m in ("PFI-SBS", "RFE", "mRMR", "MI")]
    acc = ["PFI-SBS", "RFE", "DDA"]
    rng = np.random.default_rng(0)
    series = [("TSFGA", lam, "TSFGA − best ranking path,\nsame objective", "*", True, 70),
              ("BGWO", lam, "BGWO − best ranking path,\nsame objective", "^", True, 36),
              ("BGWO-acc", acc, "BGWO-acc − best ranking wrapper,\naccuracy objective", "^", False, 36)]
    rows = []
    off = np.linspace(-0.2, 0.2, len(series))
    for (a, pool, lab, mark, filled, s), o in zip(series, off):
        ys, lo_, hi_ = [], [], []
        for c in cells:
            dd = U.loc[c]
            best = dd[pool].mean().idxmax()
            diff = (dd[a] - dd[best]).dropna().values * 100
            bs = [rng.choice(diff, len(diff)).mean() for _ in range(4000)]
            ys.append(diff.mean())
            lo_.append(np.percentile(bs, 2.5))
            hi_.append(np.percentile(bs, 97.5))
            rows.append(dict(cell=c, contrast=f"{a} - {best}", mean_pp=diff.mean(), ci_lo=lo_[-1], ci_hi=hi_[-1],
                             wins=int((diff > 0).sum()), n=len(diff)))
        x = np.arange(len(cells)) + o
        axd.vlines(x, lo_, hi_, color="k", lw=0.8, zorder=2)
        axd.scatter(x, ys, marker=mark, s=s, facecolor="k" if filled else "w", edgecolor="k", lw=0.8, zorder=4,
                    label=lab)
    axd.axhline(0, color="0.3", lw=0.6, ls=(0, (3, 2)), zorder=1)
    axd.spines[["top", "right"]].set_visible(False)
    axd.set_xticks(np.arange(len(cells)))
    axd.set_xticklabels([cell_label[c] for c in cells])
    axd.set_xlim(-0.5, len(cells) - 0.5)
    axd.set_ylabel("difference in test MRA (%p)")
    axd.set_title("(d) matched objectives", loc="left")
    lo, hi = axd.get_ylim()
    axd.set_ylim(lo, hi + 0.55 * (hi - lo))
    axd.legend(loc="upper left", frameon=False, fontsize=6.4, handletextpad=0.3, borderaxespad=0.1, ncol=1,
               labelspacing=0.35)
    pd.DataFrame(rows).to_csv(os.path.join(out, f"{prefix}_panel_d_values.csv"), index=False)

    stem = os.path.join(out, f"{prefix}_{stem_name}")
    fig.savefig(stem + ".pdf")
    fig.savefig(stem + ".png", dpi=300)
    fig.savefig(stem + ".tiff", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    R.to_csv(os.path.join(out, f"{prefix}_panel_a_ranks.csv"))
    print("saved", stem)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
