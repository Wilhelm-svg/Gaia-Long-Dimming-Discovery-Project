"""Track A v2 scoring (round-2 lessons). Input: the *_scored.parquet from score.py.

New scores
- rank_combo : mean percentile rank of kNN and IsoForest (model agreement; Martinez-Galarza+2021)
- strat_score: kNN distance computed within (G-magnitude x BP-RP) strata, as a percentile
               inside the stratum (population-relative anomaly; Crake & Martinez-Galarza 2023)
- misfit     : for sources with a DR4 best_class, the mean distance to the K nearest members
               of the SAME class divided by the class's median of that quantity, i.e. "labelled X
               but unlike other Xs" (Principle 7: question the classifier)
Pre-registered checks (written before running):
- misfit: the median misfit of sources the classifier itself is unsure of
  (best_class_prob < 0.5, if available) must exceed that of confident ones.
  Not available in this sample, so we instead check that misfit is not just magnitude
  (|rho(misfit, G)| < 0.3).
- strat_score keeps rare-class AUC >= 0.65.
Usage: python src/score2.py results/<stem>_scored.parquet
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import NearestNeighbors

from tap import RESULTS

K = 10


def main(path):
    df = pd.read_parquet(path)
    dims = json.loads((RESULTS / (Path(path).stem.replace("_scored", "") + "_report.json")).read_text())["dims_kept"]
    X = df[dims].to_numpy(np.float64)
    n = len(df)
    df["rank_combo"] = (rankdata(df["knn_score"]) + rankdata(df["iso_score"])) / (2 * n)

    # Population-relative score within CMD strata (quintiles of G and BP-RP).
    gq = pd.qcut(df["gmag"], 5, labels=False, duplicates="drop")
    cq = pd.qcut(df["bp_rp"].fillna(df["bp_rp"].median()), 5, labels=False, duplicates="drop")
    df["stratum"] = gq.astype(int) * 10 + cq.astype(int)
    df["strat_score"] = np.nan
    for s, idx in df.groupby("stratum").groups.items():
        idx = np.asarray(list(idx))
        if len(idx) <= K + 1:
            continue
        d, _ = NearestNeighbors(n_neighbors=K + 1).fit(X[idx]).kneighbors(X[idx])
        sc = d[:, 1:].mean(axis=1)
        # ratio to the stratum's typical distance (percentiles saturate at 1.0 in every stratum,
        # which made the global top-N arbitrary; review point 4b)
        df.loc[idx, "strat_score"] = sc / np.median(sc)

    # Class misfits.
    df["misfit"] = np.nan
    for c, idx in df[df["best_class"].notna()].groupby("best_class").groups.items():
        idx = np.asarray(list(idx))
        if len(idx) < 30:  # too few members to define "normal" for the class
            continue
        d, _ = NearestNeighbors(n_neighbors=K + 1).fit(X[idx]).kneighbors(X[idx])
        sc = d[:, 1:].mean(axis=1)
        df.loc[idx, "misfit"] = sc / np.median(sc)

    lab = df[df["best_class"].notna()]
    freq = lab["best_class"].value_counts(normalize=True)
    y = lab["best_class"].isin(freq[freq < 0.01].index).astype(int)
    m = df["misfit"].notna()
    rep = {
        "auc_rank_combo": float(roc_auc_score(y, lab["rank_combo"])),
        "auc_strat": float(roc_auc_score(y, lab["strat_score"].fillna(0))),
        "rho_misfit_gmag": float(spearmanr(df.loc[m, "misfit"], df.loc[m, "gmag"])[0]),
        "rho_strat_gmag": float(spearmanr(df["strat_score"], df["gmag"], nan_policy="omit")[0]),
        "misfit_classes": sorted(df.loc[m, "best_class"].unique().tolist()),
        "top_misfits_by_class": df[m].nlargest(30, "misfit")["best_class"].value_counts().to_dict(),
    }
    print(json.dumps(rep, indent=1))
    stem = Path(path).stem
    df.to_parquet(RESULTS / f"{stem}2.parquet", index=False)
    (RESULTS / f"{stem}2_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
