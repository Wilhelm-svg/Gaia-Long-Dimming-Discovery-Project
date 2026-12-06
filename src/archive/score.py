"""Prototype v0: novelty scores in the DR4 vari_unsupervised latent space.

Steps
1. Scan-angle filter (Huijse et al. 2026, Table 1) removes likely spurious variables.
2. Drop collapsed latent dimensions (std < 0.05; they carry no information).
3. Scores: mean distance to k nearest neighbours (kNN) and Isolation Forest.
4. Pre-registered test: rare DR4 classes (<1% of sample) should score higher than
   common ones (ROC AUC >= 0.65). Diagnostics: correlation with magnitude and
   latent uncertainty (a score that only tracks noise is useless).
Usage: python src/score.py data/<sample>.parquet
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import IsolationForest
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import NearestNeighbors

from tap import RESULTS

K = 20
RARE_FRAC = 0.01


def scan_angle_flag(df):
    s24 = df["sig24"].fillna(1.0)
    s35 = df["sig35"].fillna(1.0)
    bright = df["gmag"] < 15
    flag_b = (s24 > 7.984) | ((s24 > 5.469) & (s24 <= 7.984) & (s35 > 3.715))
    flag_f = s24 > 7.206
    return np.where(bright, flag_b, flag_f)


def main(path):
    df = pd.read_parquet(path)
    n0 = len(df)
    df["spurious"] = scan_angle_flag(df)
    df = df[~df["spurious"]].reset_index(drop=True)
    zcols = [c for c in df.columns if c.startswith("z") and c[1:].isdigit()]
    std = df[zcols].std()
    keep = [c for c in zcols if std[c] >= 0.05]
    X = df[keep].to_numpy(np.float64)
    df["ze_mean"] = df[[f"ze{c[1:]}" for c in keep]].mean(axis=1)

    nn = NearestNeighbors(n_neighbors=K + 1).fit(X)
    dist, _ = nn.kneighbors(X)
    df["knn_score"] = dist[:, 1:].mean(axis=1)
    iso = IsolationForest(n_estimators=300, random_state=0, n_jobs=-1).fit(X)
    df["iso_score"] = -iso.score_samples(X)

    labelled = df["best_class"].notna()
    freq = df.loc[labelled, "best_class"].value_counts(normalize=True)
    rare_classes = sorted(freq[freq < RARE_FRAC].index)
    lab = df[labelled]
    y = lab["best_class"].isin(rare_classes).astype(int)
    report = {
        "input_rows": n0, "after_scan_filter": len(df), "dims_kept": keep,
        "n_labelled": int(labelled.sum()), "n_rare": int(y.sum()), "rare_classes": rare_classes,
        "auc_knn": float(roc_auc_score(y, lab["knn_score"])) if y.sum() else None,
        "auc_iso": float(roc_auc_score(y, lab["iso_score"])) if y.sum() else None,
        "rho_knn_gmag": float(spearmanr(df["knn_score"], df["gmag"], nan_policy="omit")[0]),
        "rho_knn_zerr": float(spearmanr(df["knn_score"], df["ze_mean"], nan_policy="omit")[0]),
        "rho_knn_iso": float(spearmanr(df["knn_score"], df["iso_score"])[0]),
    }
    # Class composition of the top 1% by kNN score vs the whole sample.
    top = df.nlargest(max(1, len(df) // 100), "knn_score")
    report["top1pct_class_mix"] = top["best_class"].fillna("NONE").value_counts().head(15).to_dict()
    report["all_class_mix"] = df["best_class"].fillna("NONE").value_counts().head(15).to_dict()
    report["median_score_by_class"] = (df.groupby(df["best_class"].fillna("NONE"))["knn_score"]
                                       .median().sort_values(ascending=False).round(3).to_dict())
    report["PASS"] = bool(report["auc_knn"] and report["auc_knn"] >= 0.65)

    stem = Path(path).stem
    RESULTS.mkdir(exist_ok=True)
    df.to_parquet(RESULTS / f"{stem}_scored.parquet", index=False)
    (RESULTS / f"{stem}_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
