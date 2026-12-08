"""Trial #65: hot-subdwarf candidates from the DR4 XP-spectrum module ESP-HS (ap_hot), independent of variability.
#48/#49 found 140 new candidates, but only among *variable* sources (the variability classifier's SDB class).
Most hot subdwarfs are not variable. ESP-HS fits Teff and log g from XP spectra with its own extinction, so it
can reach reddened and composite sdBs that the colour cuts of earlier catalogues (Geier+2019, Culpan+2022) miss.

Pre-registered (docs/trial_log.md #65), before the scan:
  teff_esphs > 20,000 K, 4.8 < logg_esphs < 6.5 (sdB/sdO regime; #51 used the same Teff/logg rule);
  gaia_source: parallax_over_error > 5 and 2 < M_G < 7 (hot subluminous; excludes OB main sequence and WDs).
  Controls: SIMBAD-known members of the selection (their otypes measure purity).
  Then the unchanged #49b check (catalog_check.py sdbxp, 6 hot-subdwarf catalogues, controls must match >= 0.8)
  and GALEX NUV (MAST, galex.nuv) against the #49 ref_fgk relation.
Output: results/sdb_xp.csv. Usage: python src/sdb_xp.py
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import gaia_bulk
from galex import nuv
from sts_channel import simbad
from tap import RESULTS, query, save_csv

HOT = ["source_id", "teff_esphs", "logg_esphs", "ebpminrp_esphs"]


def main():
    pre = RESULTS / "sdb_xp_pre.csv"  # the first run crashed after 40 min of SIMBAD calls; keep that work
    if pre.exists():
        return post(pd.read_csv(pre, dtype={"source_id": "int64"}))
    h = gaia_bulk.scan("ap_hot", HOT, lambda t: (t.teff_esphs > 20000) & (t.logg_esphs > 4.8) & (t.logg_esphs < 6.5),
                       "sdbxp65").drop_duplicates("source_id")
    print(f"ESP-HS hot and compact: {len(h)}", flush=True)
    ids, ph = h.source_id.tolist(), []
    for i in range(0, len(ids), 1999):  # 1999: tap.query treats exactly 2,000 rows as a row cap
        ph.append(query("SELECT source_id, ra, dec, phot_g_mean_mag AS gmag, bp_rp, parallax, parallax_over_error, ruwe "
                        f"FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str, ids[i:i + 1999]))})",
                        name=f"sdbxp65_src_{i}", timeout=600))
    d = h.merge(pd.concat(ph, ignore_index=True), on="source_id")
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100)
    d = d[(d.parallax_over_error > 5) & d.abs_g.between(2, 7)].copy()
    print(f"after parallax/CMD cut: {len(d)}", flush=True)
    d = d.merge(simbad(d[["source_id", "ra", "dec"]]), on="source_id", how="left")
    print("SIMBAD otypes of known (purity):", d.simbad_otype.value_counts().head(12).to_dict(), flush=True)
    d["role"] = np.where(d.simbad_id.isna(), "candidate", np.where(d.simbad_id.eq("ERROR"), "error", "known"))
    save_csv(d, pre)
    return post(d)


def post(d):
    """Purity diagnostic first (#65a): the first run's SIMBAD-known members were mostly not hot subdwarfs
    ('*' 224, EB* 216, HS? 118, HS* 85, galaxies 47), so ~29k 'candidates' would be mostly contaminants."""
    d = d.rename(columns={"ra_x": "ra", "dec_x": "dec"}).drop(columns=["ra_y", "dec_y"], errors="ignore")
    k = d[d.role == "known"].copy()
    k["is_hs"] = k.simbad_otype.fillna("").str.contains(r"HS|sd", regex=True)
    cols = ["teff_esphs", "logg_esphs", "ebpminrp_esphs", "bp_rp", "abs_g", "ruwe", "gmag", "parallax_over_error"]
    print(f"rows {len(d)}; roles {d.role.value_counts().to_dict()}; known hot subdwarfs {int(k.is_hs.sum())} of {len(k)}")
    print(k.groupby("is_hs")[cols].quantile([0.1, 0.5, 0.9]).round(2).to_string())
    if "--diag" in sys.argv:
        print("DONE")
        return
    # #65b, chosen on the known members only (scratch/_sdb_box.py) before any candidate was inspected: the
    # contaminants are cool stars that ESP-HS fits as hot with large extinction (median BP-RP 1.26,
    # E(BP-RP) 1.61). Box BP-RP < 0.3 and E(BP-RP)_esphs < 0.8: purity 0.75, recall 0.96 on the known.
    box = (d.bp_rp < 0.3) & (d.ebpminrp_esphs < 0.8)
    d.loc[(d.role == "candidate") & ~box, "role"] = "outside_box"
    c = d[d.role == "candidate"].drop(columns=[x for x in d.columns if x.startswith("simbad")])
    c = c.merge(simbad(c[["source_id", "ra", "dec"]]), on="source_id", how="left")  # again, with the J2000 fix
    kn = c[c.simbad_id.notna()].source_id
    d.loc[d.source_id.isin(kn), "role"] = "known"
    print(f"box candidates {int((d.role == 'candidate').sum())} ({len(kn)} more found in SIMBAD with the J2000 fix)", flush=True)
    ref = pd.read_csv(RESULTS / "uv_excess.csv")
    ref = ref[(ref["sample"] == "ref_fgk") & ref.nuv_g.notna()]
    fit = np.polyfit(ref.bp_rp, ref.nuv_g, 1)
    cand = d[d.role == "candidate"]

    def one(r):
        try:
            return {"source_id": r.source_id, **nuv(r.ra, r.dec)}
        except Exception as e:
            return {"source_id": r.source_id, "galex_error": str(e)[:60]}

    with ThreadPoolExecutor(4) as ex:
        g = pd.DataFrame(list(ex.map(one, cand.itertuples())))
    d = d.merge(g, on="source_id", how="left")
    for col in ("nuv_mag", "fuv_mag"):
        if col not in d:  # the first run crashed here: no star had a GALEX match, so the column never existed
            d[col] = np.nan
        d.loc[d[col] < -90, col] = np.nan
    d["uv_excess"] = d.nuv_mag - d.gmag - np.polyval(fit, d.bp_rp)
    d["uv"] = np.where(d.role != "candidate", "", np.where(d.nuv_mag.isna(), "NO_GALEX",
                                                             np.where(d.uv_excess < -1.5, "UV_EXCESS", "NORMAL")))
    save_csv(d, RESULTS / "sdb_xp.csv")
    print(d.role.value_counts().to_dict(), "| candidates UV:", d[d.role == "candidate"].uv.value_counts().to_dict())
    print("DONE")


if __name__ == "__main__":
    main()
