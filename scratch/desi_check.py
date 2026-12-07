"""NOIRLab Data Lab serves DESI DR1 with a precomputed Gaia DR3 crossmatch. Do any of our 584 massive
compact-companion candidates (#54c; 17 RV-confirmed in #55) have DESI spectra? For stars DESI's redshift z
gives an RV (c z): an epoch independent of Gaia. Positive control: the crossmatch must return rows for a
random set of bright Gaia stars in the DESI footprint (any non-empty answer to the column probe)."""
import sys

import pandas as pd

sys.path.insert(0, "src")
import noirlab  # noqa: E402

x = noirlab.query("SELECT * FROM gaia_dr3.x1p5__gaia_source__desi_dr1__zpix LIMIT 2")
print("crossmatch columns:", list(x.columns))
print(x.to_string(index=False))
z = noirlab.query("SELECT * FROM desi_dr1.zpix LIMIT 1")
print("zpix columns:", list(z.columns))
ids = pd.read_csv("results/ns_candidates_new.csv", dtype={"source_id": "int64"}).source_id.tolist()
conf = set(pd.read_csv("results/cc_dark_confirmed.csv", dtype={"source_id": "int64"}).source_id)
idcol, tcol = "id1", "id2"  # id1 = Gaia DR3 source_id, id2 = desi_dr1.zpix.id
rows = []
for i in range(0, len(ids), 300):
    rows.append(noirlab.query(f"SELECT * FROM gaia_dr3.x1p5__gaia_source__desi_dr1__zpix WHERE {idcol} IN "
                              f"({','.join(map(str, ids[i:i + 300]))})", dtype={"id2": str}))
m = pd.concat(rows, ignore_index=True)
print(f"{m[idcol].nunique()} of {len(ids)} candidates have DESI DR1 spectra; RV-confirmed among them: "
      f"{len(set(m[idcol]) & conf)}")
if len(m):
    t = ",".join(m[tcol].astype(str).unique())
    zz = noirlab.query(f"SELECT id, targetid, z, zerr, spectype, zwarn, min_mjd, max_mjd, coadd_numexp, coadd_numnight, "
                       f"survey, program FROM desi_dr1.zpix WHERE id IN ({t})", dtype={"id": str})
    m[tcol], zz["id"] = m[tcol].astype(str), zz["id"].astype(str)
    out = m[[idcol, tcol, "distance"]].merge(zz, left_on=tcol, right_on="id")
    out["rv_kms"] = out.z * 299792.458
    out["rv_err"] = out.zerr * 299792.458
    out.to_csv("results/desi_candidates.csv", index=False)
    print(out.to_string(index=False))
print("DONE")
