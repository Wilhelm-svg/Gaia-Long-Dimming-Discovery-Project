"""Trial #46: fast, large-amplitude variables in gaiadr4.vari_short_timescale (no DR4 science paper uses
this table; kb/03 §3). Pre-registered in docs/trial_log.md #46.

Target: periods under ~1 h with amplitudes of tenths of a magnitude. Known classes there are rare and
valuable: blue large-amplitude pulsators (BLAPs, ~100 known), AM CVn and other ultracompact binaries,
pulsating white dwarfs and hot subdwarfs.
Rule (fixed from the 94 SIMBAD BLAPs, `scratch/blap_ctrl.py`, before any non-control star was seen):
  frequency > 25 /d, amplitude_estimate > 0.14 mag, number_of_fov_transits >= 40, G < 19.5.
  The rule keeps 41 of the 62 controls that have a row (`scratch/blap_rule.py`); the 21 lost ones have
  frequencies of 1-25 /d in the table (aliases of their 20-70 /d true frequencies, e.g. BLAP-009 5.09 /d
  against 45.1 /d), so they are lost by design.
Output: results/sts_fast.csv (all hits, with DR4 class, SIMBAD id/type within 2") and
results/sts_fast_new.csv (not in SIMBAD). Usage: python src/sts_channel.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from novelty import simbad_tap
from tap import RESULTS, query, save_csv

SPAN0 = 2**35 * 4**12  # source_id range of one HEALPix base pixel
SELECT = """
SELECT s.source_id, s.frequency, s.amplitude_estimate AS amp, s.number_of_fov_transits AS nfov,
       s.mean_of_fov_abbe_values AS fov_abbe, s.variogram_char_timescales AS tau,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax, g.parallax_over_error AS plx_snr,
       g.ruwe, g.ipd_frac_multi_peak AS ipd_mp, g.phot_variable_best_class AS vclass
FROM gaiadr4.vari_short_timescale AS s JOIN gaiadr4.gaia_source AS g ON g.source_id = s.source_id
WHERE s.source_id BETWEEN {lo} AND {hi}
  AND s.frequency > 25 AND s.amplitude_estimate > 0.14 AND s.number_of_fov_transits >= 40
  AND g.phot_g_mean_mag < 19.5
"""


def chunk(p):
    try:
        d = query(SELECT.format(lo=p * SPAN0, hi=(p + 1) * SPAN0 - 1), name=f"sts46_hpx0_{p}", timeout=900, retries=2)
    except Exception as e:
        print(f"  chunk {p}: FAILED {str(e)[:100]}", flush=True)
        return pd.DataFrame()
    print(f"  chunk {p}: {len(d)} rows", flush=True)
    return d


def simbad(t, r_as=2.0):
    """SIMBAD 2" match. Rows without a position, and rows of a failed batch, get simbad_id 'ERROR' so they
    are never counted as 'not in SIMBAD' (one failed batch did exactly that in #48 R1)."""
    rows, failed = [], set()
    t = t.drop_duplicates("source_id")
    orig = t[["source_id", "ra", "dec"]]
    t = _to_j2000(t)
    for i in range(0, len(t), 40):
        c = t.iloc[i:i + 40].dropna(subset=["ra", "dec"])
        if c.empty:
            continue
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {r_as/3600}))" for r in c.itertuples())
        try:
            rows += simbad_tap(f"SELECT main_id, otype, nbref, ra, dec FROM basic WHERE {circ}", timeout=120)
        except Exception as e:
            failed |= set(c.source_id)
            print(f"  SIMBAD batch {i}: FAILED {str(e)[:80]}", flush=True)
    failed |= set(t[t.ra.isna() | t.dec.isna()].source_id)
    s = pd.DataFrame(rows)
    out = []
    for r in t.itertuples():
        m = s.iloc[0:0]
        if len(s):
            sep = np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600
            m = s[sep < r_as].assign(sep=sep[sep < r_as]).sort_values("sep")
        if r.source_id in failed:
            out.append({"source_id": r.source_id, "simbad_id": "ERROR", "simbad_otype": None, "simbad_nbref": None})
            continue
        out.append({"source_id": r.source_id, "simbad_id": m.main_id.iloc[0] if len(m) else None,
                    "simbad_otype": m.otype.iloc[0] if len(m) else None, "simbad_nbref": m.nbref.iloc[0] if len(m) else None})
    t = t.drop(columns=["ra", "dec"]).merge(orig, on="source_id")  # return the caller's DR4 positions
    return t.merge(pd.DataFrame(out), on="source_id", how="left")


def _to_j2000(t):
    """SIMBAD positions are epoch J2000; DR4 positions are J2017.5. A star moving 115 mas/yr shifts 2" in
    17.5 yr, so without this the 2" match missed nearby stars (found 2026-12-08: an 8.7 pc ultracool dwarf
    came out 'not in SIMBAD'). Proper motions are fetched from DR4 gaia_source if the caller has none."""
    t = t.copy()
    if not {"pmra", "pmdec"} <= set(t.columns):
        ids, pm = t.source_id.astype("int64").tolist(), []
        for i in range(0, len(ids), 1999):
            pm.append(query("SELECT source_id, pmra, pmdec FROM gaiadr4.gaia_source WHERE source_id IN ("
                            + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"pm_{hash(tuple(ids[i:i + 1999])) & 0xffffffff:x}"))
        t = t.merge(pd.concat(pm, ignore_index=True), on="source_id", how="left")
    ok = t.pmra.notna() & t.pmdec.notna()
    dt = -17.5
    t.loc[ok, "ra"] = t.ra[ok] + t.pmra[ok] * dt / 3.6e6 / np.maximum(np.cos(np.radians(t.dec[ok])), 1e-6)
    t.loc[ok, "dec"] = t.dec[ok] + t.pmdec[ok] * dt / 3.6e6
    return t.drop(columns=["pmra", "pmdec"])


def main():
    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(chunk, range(12)))
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100)
    d.loc[d.plx_snr < 5, "abs_g"] = np.nan  # only where the parallax is meaningful
    ctl = pd.read_csv(RESULTS / "blap_controls.csv", dtype={"source_id": "Int64"})
    got = set(d.source_id) & set(ctl.source_id.dropna().astype("int64"))
    print(f"{len(d)} hits; R0 BLAP controls recovered {len(got)} of {len(ctl)} (expected 41)")
    print("DR4 class:", d.vclass.fillna("NONE").value_counts().head(12).to_dict())
    d = simbad(d)
    save_csv(d, RESULTS / "sts_fast.csv")
    print("SIMBAD otype:", d.simbad_otype.fillna("NOT_IN_SIMBAD").value_counts().head(20).to_dict())
    new = d[d.simbad_id.isna()].sort_values("amp", ascending=False)
    save_csv(new, RESULTS / "sts_fast_new.csv")
    print(f"not in SIMBAD: {len(new)}")
    print("frequency bins (new):", pd.cut(new.frequency, [25, 35, 50, 75, 150, 1000]).value_counts().sort_index().to_dict())
    cols = ["source_id", "gmag", "bp_rp", "abs_g", "b", "frequency", "amp", "nfov", "fov_abbe", "ruwe", "ipd_mp", "vclass"]
    pd.set_option("display.width", 250)
    print(new[cols].head(60).round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
