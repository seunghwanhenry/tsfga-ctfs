"""E13: how many of the slowly varying window features each method keeps.

    python tools/e13_time_share.py <E13_time folder>

For every cell, method and seed, counts the selected features that belong to the cell's slowly varying set
(TIME_FEATURE_POOL[:time_feats], from the cell spec in n_jobs.json / the tag) and those among the true drivers
of the original fab (the remaining ones are noise or redundant proxies). Writes time_share_by_cell.csv (means over processes and seeds) next to the input.
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ctfs import data as D  # noqa: E402

# true drivers of the original fab per process (the process structure is drawn before any record, so a tiny
# generator call gives the same drivers as the full one)
TRUE = D.make_synthetic_fab(processes=D.PROCESSES[:3], products_per_process=1, ops_per_product=1,
                            records_per_combo=5, seed=0)[1]["true_features"]


def n_time(tag):
    """Number of slowly varying features from a cell tag such as L5_m16_r3."""
    for part in tag.split("_"):
        if part.startswith("m") and part[1:].isdigit():
            return int(part[1:])
    return 0


def main(d):
    sel = json.load(open(os.path.join(d, "map_selections.json"), encoding="utf-8"))
    rows = []
    for key, feats in sel.items():
        cell, proc, meth, seed = key.split("|")
        tf = set(D.TIME_FEATURE_POOL[:n_time(cell)])
        fs = set(feats)
        rows.append(dict(cell=cell, process=proc, method=meth, seed=int(seed), k=len(fs),
                         n_time=len(fs & tf), n_time_avail=len(tf),
                         n_true=len(fs & set(TRUE[proc])), n_true_avail=len(TRUE[proc]),
                         n_other=len(fs - tf - set(TRUE[proc]))))
    R = pd.DataFrame(rows)
    C = R.groupby(["cell", "method"])[["k", "n_time", "n_time_avail", "n_true", "n_true_avail", "n_other"]].mean().reset_index()
    C.to_csv(os.path.join(d, "time_share_by_cell.csv"), index=False)
    print(C.round(1).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
