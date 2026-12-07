"""Targeted extraction: DESI DR1 single-night stellar spectra of bright Gaia stars (G < 13.8, DR3
rv_nb_transits >= 6), via the NOIRLab Data Lab Gaia DR3 x DESI DR1 crossmatch, in 10-deg RA slices (cached per
slice). Output: data/desi_dr1_bright.parquet (source_id, DESI RV = c z, error, MJD, G, BP-RP)."""
import sys
import time

import pandas as pd

sys.path.insert(0, "src")
import noirlab  # noqa: E402

C = 299792.458
out = []
for ra0 in range(0, 360, 10):
    sql = ("SELECT x.id1 AS source_id, g.phot_g_mean_mag AS g, g.bp_rp, z.z, z.zerr, z.mean_mjd, z.program "
           "FROM gaia_dr3.x1p5__gaia_source__desi_dr1__zpix AS x JOIN gaia_dr3.gaia_source AS g ON g.source_id = x.id1 "
           "JOIN desi_dr1.zpix AS z ON z.id = x.id2 "
           f"WHERE x.ra1 >= {ra0} AND x.ra1 < {ra0 + 10} AND g.phot_g_mean_mag < 13.8 AND g.rv_nb_transits >= 6 "
           "AND z.spectype = 'STAR' AND z.zwarn = 0 AND z.coadd_numnight = 1")
    t0 = time.time()
    try:
        d = noirlab.query(sql, timeout=1200)
    except noirlab.NoirlabError as e:
        print(f"RA {ra0}: FAILED {e}", flush=True)
        continue
    out.append(d)
    print(f"RA {ra0}-{ra0 + 10}: {len(d)} rows, {time.time() - t0:.0f} s", flush=True)
d = pd.concat(out, ignore_index=True)
d["rv_desi"], d["e_desi"] = d.z * C, d.zerr * C
d = d.drop(columns=["z", "zerr"])
d.to_parquet("data/desi_dr1_bright.parquet", index=False)
print(f"total {len(d)} spectra, {d.source_id.nunique()} stars; slices done {len(out)}/36")
print("DONE")
