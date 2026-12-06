"""Trial #45: variability-induced movers (gaiadr4.nss_vim_fl, 3,775 rows on ARI). Pre-registered in docs/trial_log.md #45.

V0 (validity of the data product): for VIMs with a resolved Gaia neighbour within 2", the VIM displacement axis
   should line up with the neighbour's position angle. Pass: fraction with |dPA| (axial, mod 180) < 30 deg
   is > 0.5 (random = 1/3), binomial p < 1e-3.
V1 (candidates): VIMs whose variable component has a rare DR4 class (anything except ECL, SOLARLIKE, RR, CEP,
   DSCT|SXPHE) and off_sig > 5. Novelty: SIMBAD (IDIA) 3" cone; a SIMBAD object type without a binary or
   blend flag counts as "binarity not known".
Neighbours come from source_id range scans of the target's HEALPix level-12 pixel (source_id >> 35) plus a
2" box; neighbours across a pixel edge are missed (~8% of targets near an edge), which only lowers V0's
sample.
Output: results/vim_neighbours.csv, results/vim_rare.csv. Usage: python src/vim_channel.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from novelty import simbad_tap
from tap import RESULTS, query, save_csv

COMMON = {"ECL", "SOLARLIKE", "RR", "CEP", "DSCT|SXPHE"}
R_NB = 2.0  # arcsec


def vims():
    d = query("""SELECT v.source_id, v.solution_type, v.vim_d_ra, v.vim_d_ra_error, v.vim_d_dec, v.vim_d_dec_error,
       v.derivative_vim_d_ra, v.derivative_vim_d_dec, v.significance, v.parallax, v.parallax_error, v.ref_flux_g,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, f.phot_variable_best_class AS vclass, f.non_single_star AS nss
FROM gaiadr4.nss_vim_fl AS v JOIN gaiadr4.gaia_source AS g ON g.source_id = v.source_id
JOIN gaiadr4.all_source_flags AS f ON f.source_id = v.source_id""", name="vim_all")
    d["off_mas"] = np.hypot(d.vim_d_ra, d.vim_d_dec)
    d["off_sig"] = d.off_mas / np.hypot(d.vim_d_ra_error, d.vim_d_dec_error)
    d["pa_vim"] = np.degrees(np.arctan2(d.vim_d_ra, d.vim_d_dec)) % 180  # axial: sign convention irrelevant
    return d


def nb_batch(args):
    i, b = args
    w = " OR ".join(
        f"(source_id BETWEEN {(r.source_id >> 35) << 35} AND {(((r.source_id >> 35) + 1) << 35) - 1} "
        f"AND dec BETWEEN {r.dec - R_NB / 3600} AND {r.dec + R_NB / 3600} "
        f"AND ra BETWEEN {r.ra - R_NB / 3600 / np.cos(np.radians(r.dec))} AND {r.ra + R_NB / 3600 / np.cos(np.radians(r.dec))})"
        for r in b.itertuples())
    try:
        return query(f"SELECT source_id, ra, dec, phot_g_mean_mag AS g FROM gaiadr4.gaia_source WHERE {w}",
                     name=f"vim45_nb_{i}", timeout=300)
    except Exception as e:
        print(f"  batch {i}: FAILED {str(e)[:100]}", flush=True)
        return pd.DataFrame()


def neighbours(d):
    batches = [(i, d.iloc[j:j + 25]) for i, j in enumerate(range(0, len(d), 25))]
    with ThreadPoolExecutor(4) as ex:
        nb = pd.concat([x for x in ex.map(nb_batch, batches) if len(x)], ignore_index=True)
    rows = []
    for r in d.itertuples():
        c = nb[nb.source_id != r.source_id]
        dra = (c.ra - r.ra) * np.cos(np.radians(r.dec)) * 3600
        ddec = (c.dec - r.dec) * 3600
        sep = np.hypot(dra, ddec)
        m = sep < R_NB
        if not m.any():
            continue
        k = sep[m].idxmin()
        pa = np.degrees(np.arctan2(dra[k], ddec[k])) % 180
        dpa = abs(pa - r.pa_vim) % 180
        rows.append({"source_id": r.source_id, "nb_id": c.source_id[k], "nb_sep": sep[k], "nb_g": c.g[k],
                     "dg": c.g[k] - r.gmag, "pa_nb": pa, "dpa": min(dpa, 180 - dpa)})
    return pd.DataFrame(rows)


def simbad(t):
    rows = []
    for i in range(0, len(t), 40):
        c = t.iloc[i:i + 40]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {3/3600}))" for r in c.itertuples())
        rows += simbad_tap(f"SELECT main_id, otype, nbref, ra, dec FROM basic WHERE {circ}", timeout=120)
    s = pd.DataFrame(rows)
    out = []
    for r in t.itertuples():
        m = s.iloc[0:0]
        if len(s):
            sep = np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600
            m = s[sep < 3].assign(sep=sep[sep < 3]).sort_values("sep")
        out.append({"source_id": r.source_id, "simbad_id": m.main_id.iloc[0] if len(m) else None,
                    "simbad_otype": m.otype.iloc[0] if len(m) else None, "simbad_nbref": m.nbref.iloc[0] if len(m) else None})
    return t.merge(pd.DataFrame(out), on="source_id", how="left")


def main():
    d = vims()
    print(f"{len(d)} VIMs")
    nb = neighbours(d)
    v = d.merge(nb, on="source_id", how="inner")
    save_csv(v, RESULTS / "vim_neighbours.csv")
    for lab, s in [("all", v), ("off_sig>5", v[v.off_sig > 5])]:
        k = int((s.dpa < 30).sum())
        p = binomtest(k, len(s), 1 / 3, alternative="greater").pvalue if len(s) else np.nan
        print(f"V0 {lab}: {len(s)} VIMs with a neighbour < {R_NB}\"; aligned (<30 deg) {k} = {k / max(len(s), 1):.2f}; p = {p:.2g}")
    print("V0 by separation bin (fraction aligned):")
    v["sep_bin"] = pd.cut(v.nb_sep, [0, 0.5, 1.0, 1.5, 2.0])
    print(v.groupby("sep_bin", observed=True).dpa.agg(n="size", aligned=lambda x: (x < 30).mean()).round(2).to_string())
    print(f"fraction of VIMs with a neighbour < {R_NB}\": {len(v) / len(d):.2f}")

    r = d[~d.vclass.fillna("NONE").isin(COMMON) & (d.off_sig > 5)].copy()
    r = r.merge(nb, on="source_id", how="left")
    r = simbad(r)
    save_csv(r, RESULTS / "vim_rare.csv")
    print(f"V1: {len(r)} rare-class VIMs (off_sig > 5)")
    print(r.vclass.fillna("NONE").value_counts().to_string())
    print(r.simbad_otype.fillna("NOT_IN_SIMBAD").value_counts().head(20).to_string())
    cols = ["source_id", "vclass", "gmag", "bp_rp", "off_mas", "off_sig", "nb_sep", "dg", "dpa", "simbad_id", "simbad_otype", "simbad_nbref"]
    print(r.sort_values("off_sig", ascending=False)[cols].round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
