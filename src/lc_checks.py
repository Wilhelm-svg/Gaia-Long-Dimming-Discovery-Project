"""Simple, explainable light-curve checks on downloaded Gaia DR4 epoch photometry (data/lc/*.parquet).

Rules, derived from visual inspection of the first candidates (SNAD-style real/bogus lesson):
  BPRP_ONLY  : G is flat but BP and/or RP vary. BP/RP windows (3.5" x 2.1") are larger than G's,
               so a neighbour leaks in depending on scan direction. Instrumental, not astrophysical.
               amp_g < 0.05 mag AND max(amp_bp, amp_rp) > max(0.15, 3 x amp_g)
  SINGLE_DIP : an isolated faint excursion: >= 2 G epochs within 10 days that are > 5 robust sigma
               fainter than the median, seen in BP or RP at the same epochs (same dip, real light loss),
               and fewer than 10% of epochs faint (so not a frequently eclipsing system)
  VARIABLE   : amp_g >= 0.05 and not BPRP_ONLY
  FLAT       : none of the above
amp = 5th-95th percentile range. Robust sigma = 1.4826 x MAD of the G magnitudes.
Usage: python src/lc_checks.py results/<candidates>.csv  (adds columns, writes *_lc.csv)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tap import DATA

LC = DATA / "lc"


def amp(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(np.quantile(x, 0.95) - np.quantile(x, 0.05)) if len(x) >= 10 else np.nan


def check(df):
    g, bp, rp = df["g_mag"].to_numpy(float), df["bp_mag"].to_numpy(float), df["rp_mag"].to_numpy(float)
    tg, tb, tr = df["g_obs_time"].to_numpy(float), df["bp_obs_time"].to_numpy(float), df["rp_obs_time"].to_numpy(float)
    ok = np.isfinite(g) & np.isfinite(tg)
    out = {"n_g": int(ok.sum()), "amp_g": amp(g), "amp_bp": amp(bp), "amp_rp": amp(rp)}
    if ok.sum() < 20:
        out["lc_verdict"] = "TOO_FEW_EPOCHS"
        return out
    med = np.median(g[ok])
    sig = 1.4826 * np.median(np.abs(g[ok] - med))
    sig = max(sig, 0.003)
    faint = ok & (g > med + 5 * sig)
    out["n_faint"], out["frac_faint"] = int(faint.sum()), float(faint.sum() / ok.sum())
    # same-epoch confirmation in BP/RP: their own > 3-sigma faint points within 0.1 d of a faint G epoch
    conf = 0
    for t0 in tg[faint]:
        for m, t in ((bp, tb), (rp, tr)):
            good = np.isfinite(m) & np.isfinite(t)
            if good.sum() < 20:
                continue
            mm, ss = np.median(m[good]), max(1.4826 * np.median(np.abs(m[good] - np.median(m[good]))), 0.005)
            near = good & (np.abs(t - t0) < 0.1)
            if np.any(m[near] > mm + 3 * ss):
                conf += 1
                break
    out["n_faint_confirmed_bprp"] = conf
    clustered = faint.sum() >= 2 and np.ptp(tg[faint]) <= 10 if faint.sum() >= 2 else False
    if out["amp_g"] < 0.05 and np.nanmax([out["amp_bp"], out["amp_rp"]]) > max(0.15, 3 * out["amp_g"]):
        out["lc_verdict"] = "BPRP_ONLY"
    elif faint.sum() >= 2 and out["frac_faint"] < 0.10 and conf >= 2 and clustered:
        out["lc_verdict"] = "SINGLE_DIP"
        out["dip_time"], out["dip_depth_g"] = float(np.median(tg[faint])), float(np.max(g[faint]) - med)
    elif out["amp_g"] >= 0.05:
        out["lc_verdict"] = "VARIABLE"
    else:
        out["lc_verdict"] = "FLAT"
    return out


def main(path):
    cand = pd.read_csv(path)
    rows = []
    for sid in cand["source_id"]:
        f = LC / f"{int(sid)}.parquet"
        rows.append({"source_id": sid, **(check(pd.read_parquet(f)) if f.exists() else {"lc_verdict": "NO_LC"})})
    res = cand.merge(pd.DataFrame(rows), on="source_id", how="left")
    out = Path(path).with_name(Path(path).stem + "_lc.csv")
    res.to_csv(out, index=False)
    print(res["lc_verdict"].value_counts().to_string())
    cols = ["rank", "source_id", "gmag", "best_class", "status", "lc_verdict", "amp_g", "amp_bp", "amp_rp",
            "n_faint", "n_faint_confirmed_bprp", "dip_time", "dip_depth_g"]
    print(res[[c for c in cols if c in res]][res["lc_verdict"] != "NO_LC"].to_string())


if __name__ == "__main__":
    main(sys.argv[1])
