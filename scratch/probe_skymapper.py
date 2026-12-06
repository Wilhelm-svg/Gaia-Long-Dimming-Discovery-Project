"""Probe SkyMapper DR4 TAP as a southern 2014-2019 verification channel, on Gaia17akq."""
import io
import sys

import pandas as pd
import requests

TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
RA, DEC = 260.52216, -42.45834


def q(adql, timeout=120):
    r = requests.post(TAP, timeout=timeout, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    print("HTTP", r.status_code, len(r.text), "bytes")
    if r.status_code != 200:
        print(r.text[:800])
        return pd.DataFrame()
    return pd.read_csv(io.StringIO(r.text))


try:
    t = q("SELECT TOP 40 table_name FROM TAP_SCHEMA.tables WHERE schema_name LIKE 'dr4%'")
    print(t.to_string())
    m = q(f"SELECT object_id, raj2000, dej2000, g_psf, r_psf, i_psf, flags, "
          f"DISTANCE(POINT('ICRS', raj2000, dej2000), POINT('ICRS', {RA}, {DEC}))*3600 AS sep "
          f"FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {RA}, {DEC}, {5/3600}))")
    print(m.to_string())
    if len(m):
        oid = int(m.sort_values("sep").object_id.iloc[0])
        cols = q(f"SELECT TOP 80 column_name FROM TAP_SCHEMA.columns WHERE table_name = 'dr4.photometry'")
        print(", ".join(cols.column_name.astype(str)))
        p = q(f"SELECT * FROM dr4.photometry WHERE object_id = {oid}")
        keep = [c for c in p.columns if c in ("date", "filter", "mag_psf", "e_mag_psf", "flags", "nimaflags", "image_id")]
        p.to_csv("scratch/skymapper_17akq.csv", index=False)
        print(p[keep].sort_values(keep[0]).to_string() if keep else p.head(30).to_string())
except Exception as e:
    print("FAIL", str(e)[:300])
print("DONE")
