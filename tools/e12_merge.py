"""Build an E12 structure map from the caches of one or more machines, one machine per cell.

Two machines can run E12 at the same time on separate caches (e.g. one forward, one with map.order=reverse).
Their results agree statistically but are not bitwise identical (sklearn/numpy versions), so this tool never
mixes machines inside a cell: for every cell it takes the first source (in the order given) that holds all
selection jobs of that cell, copies those cache files into <out>/E12_map/cache, writes provenance.json and
runs the normal E12 analysis on the complete cells only. ALL and DDA are cheap (seconds) and are recomputed
here when a source does not have them. Cells that no source has completed are left out and listed.

usage:
  python tools/e12_merge.py --out results/revision_merged \
      --source sandbox=results/revision/E12_map/cache --source pc=<path to the other cache> [--workers 1]
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ctfs import revision as R          # noqa: E402
from ctfs.config import PRESETS         # noqa: E402

CHEAP = {"ALL", "DDA"}


def _files(src, tag, methods, seeds):
    """cache files of one cell in one source, keyed by (process, method, seed)"""
    out = {}
    for fp in glob.glob(os.path.join(src, f"{tag}_*.json")):
        stem = os.path.basename(fp)[len(tag) + 1:-5]
        proc, rest = stem.split("_", 1)
        meth, seed = rest.rsplit("_", 1)
        if meth in methods and seed.isdigit() and int(seed) in seeds:
            out[(proc, meth, int(seed))] = fp
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--source", action="append", required=True, help="name=path of an E12_map/cache folder")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--processes", default="etching,implantation,lithography")
    ap.add_argument("--seeds", default=None, help="comma-separated seeds, e.g. 0,1,2,3,4 (default: MAP_DEFAULT)")
    a = ap.parse_args()

    cfg = copy.deepcopy(PRESETS["full"])
    cfg["workers"] = a.workers
    if a.seeds:
        cfg.setdefault("map", {})
        cfg["map"] = dict(cfg["map"] or {}, seeds=[int(s) for s in a.seeds.split(",")])
    m = R._mcfg(cfg)
    methods, seeds = list(m["methods"]), [int(s) for s in m["seeds"]]
    procs = a.processes.split(",")
    sources = [s.split("=", 1) for s in a.source]
    need = {(p, mt, s) for p in procs for mt in methods if mt not in CHEAP for s in seeds}

    cache = os.path.join(a.out, "E12_map", "cache")
    os.makedirs(cache, exist_ok=True)
    prov, chosen = {}, []
    for e, g in R._cells(m):
        tag = f"d{e}_g{g:g}"
        pick = None
        for name, src in sources:
            have = _files(src, tag, methods, seeds)
            if need <= set(have):
                pick = (name, have)
                break
        if pick is None:
            counts = {name: len(need & set(_files(src, tag, methods, seeds))) for name, src in sources}
            prov[tag] = dict(source=None, complete_jobs=counts, needed=len(need))
            print(f"{tag}: incomplete in every source {counts} of {len(need)} -> left out")
            continue
        name, have = pick
        for key, fp in have.items():
            shutil.copy2(fp, os.path.join(cache, os.path.basename(fp)))
        recomputed = sorted({mt for p in procs for mt in CHEAP for s in seeds if (p, mt, s) not in have})
        prov[tag] = dict(source=name, files=len(have), recomputed_here=recomputed)
        chosen.append(tag)
        print(f"{tag}: from {name} ({len(have)} files){'; recompute ' + ','.join(recomputed) if recomputed else ''}")
    with open(os.path.join(a.out, "E12_map", "provenance.json"), "w") as f:
        json.dump(dict(sources=dict(sources), cells=prov), f, indent=1)
    if not chosen:
        raise SystemExit("no complete cell")

    orig = R._cells
    R._cells = lambda mm: [c for c in orig(mm) if f"d{c[0]}_g{c[1]:g}" in chosen]
    with open(os.path.join(a.out, "config.json"), "w") as f:
        json.dump(cfg, f, indent=1, default=str)
    R.run_structure_map(cfg, a.out)


if __name__ == "__main__":
    main()
