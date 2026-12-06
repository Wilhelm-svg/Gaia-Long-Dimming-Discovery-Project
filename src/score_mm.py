"""Track A+ scoring (v2, simplified after the devil's-advocate review).

Cross-modal mismatch with a SIMPLE BASELINE (no black-box model):
  expected log(RV scatter / RV error) and expected log(RUWE) = median of stars with the same
  DR4 class, G bin and BP-RP bin in the TRAINING pixels; score = robust z = (x - median) / (1.4826 MAD).
  Holdout stars are scored with the training medians (no refitting).
Pools (narrowed to avoid the crowded dark-companion field, review point 4g):
  rv_low  ("RV deficit"): classes that SHOULD show RV variation (RR, CEP, T2CEP, LPV, ECL, ELL) but rv_z < -3
          -> blends / misclassified variables / unusual geometry
  rv_high ("RV excess"):  rv_z > 3, not a DR4 non-single star, class not ECL/ELL/RS
          -> mostly undetected binaries (crowded field; kept as low priority, labelled as such)
  astro_high: RUWE z > 3, not NSS, no IPD multi-peak (blend) -> astrometric anomaly for the variability type
  joint: kNN distance in standardised multimodal features / stratum median, ranked globally
Quality: scan-angle filter (Huijse+2026); drop the 10% least certain latent positions.

PRE-REGISTERED TESTS (written 2026-12-06 before the multimodal data were seen; unchanged):
 T1 binaries (non_single_star > 0) have higher rv_z: AUC >= 0.65  [plumbing check only: DPAC fitted those
    orbits from the same RVs, so this is partly circular]
 T2 holdout pixels (no overlap with training): T1 AUC >= 0.65 and robust spread of rv_z 0.8-1.25
 T3 joint novelty ranks rare DR4 classes (<1%) above common ones: AUC >= 0.65 and abs(rho_G) < 0.3
Usage: python src/score_mm.py data/mm_bright_n40_s1.parquet data/mm_bright_n20_s2.parquet
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import NearestNeighbors

from tap import DATA, RESULTS

K = 15
G_EDGES = [-np.inf, 10, 11, 12, 13, 14, 15.5]
MIN_GROUP = 20
RV_CLASSES = {"RR", "CEP", "T2CEP", "LPV", "ECL", "ELL"}


def scan_angle_flag(df):
    s24, s35 = df["sig24"].fillna(1.0), df["sig35"].fillna(1.0)
    flag_b = (s24 > 7.984) | ((s24 > 5.469) & (s24 <= 7.984) & (s35 > 3.715))
    return np.where(df["gmag"] < 15, flag_b, s24 > 7.206)


def prepare(path):
    df = pd.read_parquet(path)
    df = df[~scan_angle_flag(df)].reset_index(drop=True)
    zc = sorted([c for c in df.columns if c.startswith("z") and c[1:].isdigit()], key=lambda c: int(c[1:]))
    if not any(c.startswith("ze") for c in df.columns):  # training pull lacked errors: take them from track A
        a = pd.read_parquet(DATA / "bright_n40_s1.parquet", columns=["source_id"] + [f"ze{c[1:]}" for c in zc])
        df = df.merge(a, on="source_id", how="left")
    df["ze_mean"] = df[[f"ze{c[1:]}" for c in zc]].mean(axis=1)
    df["l_rv"] = np.log10(df["rv_snr"].clip(lower=1e-3))
    df["l_ruwe"] = np.log10(df["ruwe"].clip(lower=0.1))
    df["l_gstd"] = np.log10(df["g_std"].clip(lower=1e-4))
    df["l_chroma"] = np.log10((df["bp_range"] / df["rp_range"]).clip(1e-2, 1e2))
    nss = df["nss_flag"] if "nss_flag" in df else pd.Series(0, index=df.index)
    df["is_binary"] = (nss.fillna(0) > 0).astype(int)
    df["cls"] = df["best_class"].fillna("NONE")
    df["gbin"] = pd.cut(df["gmag"], G_EDGES, labels=False)
    return df, zc


def binned_z(train, target, other=None, col_edges=None):
    """Robust z of `target` relative to the median of its (class, G bin, colour bin) group in `train`."""
    if col_edges is None:
        col_edges = np.nanquantile(train["bp_rp"], [0, .2, .4, .6, .8, 1])
        col_edges[0], col_edges[-1] = -np.inf, np.inf
    out = []
    for d in [train] + ([other] if other is not None else []):
        d = d.copy()
        d["cbin"] = pd.cut(d["bp_rp"], col_edges, labels=False)
        out.append(d)
    t = out[0][out[0][target].notna()]

    def stats(keys):
        g = t.groupby(keys)[target]
        med = g.median()
        mad = g.apply(lambda s: 1.4826 * np.median(np.abs(s - s.median())))
        n = g.size()
        return pd.DataFrame({"med": med, "sig": mad, "n": n})

    fine, coarse = stats(["cls", "gbin", "cbin"]), stats(["gbin", "cbin"])
    res = []
    for d in out:
        f = d.join(fine, on=["cls", "gbin", "cbin"])
        c = d.join(coarse, on=["gbin", "cbin"])
        use_f = f["n"] >= MIN_GROUP
        med = np.where(use_f, f["med"], c["med"])
        sig = np.where(use_f, f["sig"], c["sig"])
        res.append((d[target] - med) / np.clip(sig, 1e-3, None))
    return res, col_edges


def joint_novelty(df, zc):
    feats = zc + ["l_gstd", "g_skew", "g_abbe", "l_chroma", "l_rv", "l_ruwe"]
    X = df[feats].astype(float)
    X = ((X - X.median()) / (X.quantile(0.84) - X.quantile(0.16)).replace(0, 1)).fillna(0).to_numpy()
    strat = df["gbin"].fillna(-1).astype(int) * 10 + pd.qcut(df["bp_rp"].fillna(df["bp_rp"].median()), 5,
                                                              labels=False, duplicates="drop").astype(int)
    out = np.full(len(df), np.nan)
    for s in np.unique(strat):
        i = np.where(strat == s)[0]
        if len(i) <= K + 1:
            continue
        d = NearestNeighbors(n_neighbors=K + 1).fit(X[i]).kneighbors(X[i])[0][:, 1:].mean(axis=1)
        out[i] = d / np.median(d)  # ratio to the stratum's typical distance: comparable across strata
    return out


def auc(y, s):
    ok = np.isfinite(s)
    return float(roc_auc_score(y[ok], s[ok])) if len(set(y[ok])) == 2 else None


def robust_sd(x):
    x = x[np.isfinite(x)]
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def main(train_path, hold_path=None):
    df, zc = prepare(train_path)
    df = df[df["ze_mean"].isna() | (df["ze_mean"] <= df["ze_mean"].quantile(0.90))].reset_index(drop=True)
    h = None
    if hold_path:
        h, _ = prepare(hold_path)
        n_before = len(h)
        h = h[~h["hpx4"].isin(set(df["hpx4"]))].reset_index(drop=True)  # review point 4d
        h = h[h["ze_mean"].isna() | (h["ze_mean"] <= df["ze_mean"].quantile(0.90))].reset_index(drop=True)
    rv_mask = df["n_rv"].fillna(0) >= 10
    df.loc[~rv_mask, "l_rv"] = np.nan
    (rv_tr, *rv_h), edges = binned_z(df, "l_rv", h)
    (as_tr, *as_h), _ = binned_z(df, "l_ruwe", h, edges)
    df["rv_resid"], df["astro_resid"] = rv_tr, as_tr
    df["joint_nov"] = joint_novelty(df, zc)

    rep = {"train_rows": len(df), "rv_rows": int(df["l_rv"].notna().sum()), "binary_frac": float(df["is_binary"].mean()),
           "method": "binned median (class x G x BP-RP) robust z; no fitted model"}
    m = df["rv_resid"].notna()
    rep["T1_auc_binary_rv_z"] = auc(df.loc[m, "is_binary"].to_numpy(), df.loc[m, "rv_resid"].to_numpy())
    rep["T1_pass"] = bool(rep["T1_auc_binary_rv_z"] and rep["T1_auc_binary_rv_z"] >= 0.65)
    rep["train_rv_z_robust_sd"] = robust_sd(df["rv_resid"].to_numpy())

    lab = df[df["best_class"].notna()]
    freq = lab["best_class"].value_counts(normalize=True)
    y = lab["best_class"].isin(freq[freq < 0.01].index).astype(int).to_numpy()
    rep["T3_auc_rare_joint_nov"] = auc(y, lab["joint_nov"].to_numpy())
    rep["T3_rho_G"] = float(spearmanr(df["joint_nov"], df["gmag"], nan_policy="omit")[0])
    rep["T3_pass"] = bool(rep["T3_auc_rare_joint_nov"] and rep["T3_auc_rare_joint_nov"] >= 0.65
                          and abs(rep["T3_rho_G"]) < 0.3)

    if h is not None:
        h["rv_resid"], h["astro_resid"] = rv_h[0], as_h[0]
        h.loc[h["n_rv"].fillna(0) < 10, "rv_resid"] = np.nan
        hm = h["rv_resid"].notna()
        rep["T2_holdout_rows"], rep["T2_holdout_pixels_dropped_overlap"] = len(h), int(n_before - len(h))
        rep["T2_auc"] = auc(h.loc[hm, "is_binary"].to_numpy(), h.loc[hm, "rv_resid"].to_numpy())
        rep["T2_robust_sd"] = robust_sd(h["rv_resid"].to_numpy())
        rep["T2_median"] = float(np.nanmedian(h["rv_resid"]))
        rep["T2_pass"] = bool(rep["T2_auc"] and rep["T2_auc"] >= 0.65 and 0.8 <= rep["T2_robust_sd"] <= 1.25)
        # T1' (pre-registered in trial log #12 before holdout data was read): spectroscopic-binary bit
        sb = ((h.loc[hm, "nss_flag"].fillna(0).astype(int).to_numpy() >> 1) & 1)
        rep["T1prime_holdout_auc_spectroscopic"] = auc(sb, h.loc[hm, "rv_resid"].to_numpy())
        rep["T1prime_pass"] = bool(rep["T1prime_holdout_auc_spectroscopic"]
                                   and rep["T1prime_holdout_auc_spectroscopic"] >= 0.80)
        h.to_parquet(RESULTS / f"{Path(hold_path).stem}_mm_scored.parquet", index=False)

    # Real-bogus filter (SNAD lesson; Riello+2021): BP/RP windows are 3.5" x 2.1" vs 0.35" x 2.1" for G,
    # so a neighbour leaking into BP/RP makes BP/RP "vary" while G is flat. Seen by eye in our first leads.
    df["bprp_contam"] = (df["g_range"] < 0.1) & (df[["bp_range", "rp_range"]].max(axis=1)
                                                 > np.maximum(0.3, 3 * df["g_range"]))
    rep["bprp_contam_frac"] = float(df["bprp_contam"].mean())
    rep["bprp_contam_frac_in_top60_joint_before_filter"] = float(df.nlargest(60, "joint_nov")["bprp_contam"].mean())
    df = df[~df["bprp_contam"]].reset_index(drop=True)
    nb = df["is_binary"] == 0
    pools = {
        "rv_low": df[df["cls"].isin(RV_CLASSES) & (df["rv_resid"] < -3)],
        "rv_high": df[nb & ~df["cls"].isin({"ECL", "ELL", "RS"}) & (df["rv_resid"] > 3)],
        "astro_high": df[nb & (df["ipd_mp"].fillna(0) <= 5) & (df["astro_resid"] > 3)],
        "joint": df.nlargest(60, "joint_nov"),
    }
    for k, v in pools.items():
        rep[f"pool_{k}_n"] = len(v)
        rep[f"pool_{k}_class_mix"] = v["cls"].value_counts().head(8).to_dict()
        v.assign(pool=k).to_parquet(RESULTS / f"mm_pool_{k}.parquet", index=False)
    stem = Path(train_path).stem
    df.to_parquet(RESULTS / f"{stem}_mm_scored.parquet", index=False)
    (RESULTS / f"{stem}_mm_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
