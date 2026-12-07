"""Trial #49: GALEX UV excess as an independent test for hidden hot companions (pre-registered in
docs/trial_log.md #49). Copied from the composite-hot-subdwarf literature (e.g. Vos+2018) and from white-dwarf
+ main-sequence searches: a single F/G/K star has little NUV flux, so NUV - G far bluer than single stars of
the same BP-RP means a hot companion.

Samples (all from earlier trials):
  ref_fgk   100 FGK dwarfs from the #47 v5 hits classified ECL (single-temperature reference)
  ref_sdb   100 SIMBAD-known DR4 SDB-class sources (hot reference)
  sdb_new   344 DR4 SDB-class sources not in SIMBAD (#48): composite candidates if redder than known sdBs
  rv_new    the 12 new SB1 candidates of #44e/f (white-dwarf companion candidates)
Test: for each target, the NUV - G excess against the ref_fgk relation at the same BP-RP (running median
in 0.1-mag bins); excess < -1.5 mag (4x more NUV flux) = UV_EXCESS.
Output: results/uv_excess.csv. Usage: python src/uv_excess.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from galex import nuv
from tap import RESULTS, save_csv


def samples():
    f = pd.read_csv(RESULTS / "fgk_dimmers.csv", dtype={"source_id": "int64"})
    r = pd.read_csv(RESULTS / "rare_dr4_unique.csv", dtype={"source_id": "int64"})
    v = pd.read_csv(RESULTS / "rv_sync.csv", dtype={"source_id": "int64"})
    a = pd.read_csv(RESULTS / "rv_anomalies.csv", dtype={"source_id": "int64"})[["source_id", "ra", "dec", "gmag", "bp_rp"]]
    parts = [f[f.best_class == "ECL"].sample(100, random_state=1).assign(sample="ref_fgk"),
             r[(r.cls == "SDB") & r.simbad_id.notna()].sample(100, random_state=1).assign(sample="ref_sdb"),
             r[(r.cls == "SDB") & r.simbad_id.isna()].assign(sample="sdb_new"),
             v[["source_id"]].merge(a, on="source_id").assign(sample="rv_new")]
    cols = ["source_id", "ra", "dec", "gmag", "bp_rp", "sample"]
    return pd.concat([p[cols] for p in parts], ignore_index=True)


def main():
    s = samples()
    print(s["sample"].value_counts().to_dict(), flush=True)

    def one(r):
        try:
            return {"source_id": r.source_id, **nuv(r.ra, r.dec)}
        except Exception as e:
            return {"source_id": r.source_id, "galex_error": str(e)[:60]}

    with ThreadPoolExecutor(4) as ex:
        g = pd.DataFrame(list(ex.map(one, s.itertuples())))
    d = s.merge(g, on="source_id", how="left").drop_duplicates("source_id")
    for col in ("nuv_mag", "fuv_mag"):  # GALEX uses -999 for "no measurement"; it leaked into #49 once
        d.loc[d[col] < -90, col] = np.nan
    d["nuv_g"] = d.nuv_mag - d.gmag
    ref = d[(d["sample"] == "ref_fgk") & d.nuv_g.notna()]
    bins = np.arange(0.4, 1.7, 0.1)
    med = ref.groupby(pd.cut(ref.bp_rp, bins), observed=True).nuv_g.median()
    fit = np.polyfit(ref.bp_rp, ref.nuv_g, 1) if len(ref) > 10 else None
    d["nuv_g_ref"] = np.polyval(fit, d.bp_rp) if fit is not None else np.nan
    d["uv_excess"] = d.nuv_g - d.nuv_g_ref
    d["verdict"] = np.where(d.nuv_mag.isna(), "NO_GALEX", np.where(d.uv_excess < -1.5, "UV_EXCESS", "NORMAL"))
    save_csv(d, RESULTS / "uv_excess.csv")
    print("errors:", int(d.galex_error.notna().sum()) if "galex_error" in d else 0)
    print(f"ref_fgk NUV-G vs BP-RP: slope {fit[0]:.2f}, intercept {fit[1]:.2f}; scatter "
          f"{(ref.nuv_g - np.polyval(fit, ref.bp_rp)).std():.2f}" if fit is not None else "no reference fit")
    print("binned ref median:", med.round(2).to_dict())
    print(pd.crosstab(d["sample"], d.verdict).to_string())
    for smp in ("ref_fgk", "ref_sdb", "sdb_new", "rv_new"):
        x = d[(d["sample"] == smp) & d.uv_excess.notna()]
        print(f"{smp}: uv_excess quantiles {x.uv_excess.quantile([.05, .25, .5, .75, .95]).round(2).to_dict()}")
    pd.set_option("display.width", 200)
    print(d[d["sample"] == "rv_new"][["source_id", "gmag", "bp_rp", "nuv_mag", "fuv_mag", "nuv_g", "uv_excess", "verdict"]]
          .round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
