"""Selection stability across seeds for the E12 structure map.

    python tools/e12_stability.py <E12_map folder>

For every cell, process and method, the subsets selected with the different seeds are compared with
  * the stability measure of Nogueira, Sechidis and Brown (JMLR 2018), which corrects for chance and allows
    subsets of different sizes (1 = identical subsets, about 0 = no more overlap than random subsets of that size);
  * the mean pairwise Jaccard index.
The number of candidate features d is the size of the ALL subset of the same cell and process.
Writes map_stability_by_process.csv and map_stability_by_cell.csv (mean over the three processes) next to the input.
"""
import itertools
import json
import os
import sys
from collections import defaultdict

import numpy as np
import pandas as pd


def nogueira(subsets, d):
    """Nogueira et al. (2018) stability of M subsets drawn from d features."""
    M = len(subsets)
    if M < 2:
        return np.nan
    feats = sorted(set().union(*subsets))
    p = np.array([sum(f in s for s in subsets) / M for f in feats])
    var = M / (M - 1) * p * (1 - p)                      # unbiased per-feature variance; unselected features add 0
    kbar = np.mean([len(s) for s in subsets])
    denom = (kbar / d) * (1 - kbar / d)
    return 1.0 - var.sum() / d / denom if denom > 0 else np.nan


def jaccard(subsets):
    pairs = [len(a & b) / len(a | b) for a, b in itertools.combinations(subsets, 2) if a | b]
    return float(np.mean(pairs)) if pairs else np.nan


def main(d):
    sel = json.load(open(os.path.join(d, "map_selections.json"), encoding="utf-8"))
    groups = defaultdict(dict)
    for key, feats in sel.items():
        cell, proc, meth, seed = key.split("|")
        groups[(cell, proc, meth)][int(seed)] = set(feats)
    rows = []
    for (cell, proc, meth), by_seed in sorted(groups.items()):
        if meth == "ALL":
            continue
        n_all = len(next(iter(groups[(cell, proc, "ALL")].values())))
        subs = [by_seed[s] for s in sorted(by_seed)]
        rows.append(dict(cell=cell, process=proc, method=meth, n_seeds=len(subs), d=n_all,
                         mean_k=np.mean([len(s) for s in subs]), nogueira=nogueira(subs, n_all),
                         jaccard=jaccard(subs)))
    P = pd.DataFrame(rows)
    P.to_csv(os.path.join(d, "map_stability_by_process.csv"), index=False)
    C = P.groupby(["cell", "method"])[["n_seeds", "mean_k", "nogueira", "jaccard"]].mean().reset_index()
    C.to_csv(os.path.join(d, "map_stability_by_cell.csv"), index=False)
    print(C.pivot(index="method", columns="cell", values="nogueira").round(2).to_string())
    print()
    print(C.pivot(index="method", columns="cell", values="jaccard").round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
