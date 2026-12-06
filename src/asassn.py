"""Independent verification light curves from ASAS-SN Sky Patrol V3 (anonymous HTTP API).

Sky Patrol V2 (pyasassn) was retired on 2026-12-01; V3 serves 164M stars all-sky, 2012 onwards,
g/V bands (https://asassn-v3.ifa.hawaii.edu/docs). Two calls per source:
  1. cone search within 4" of the position moved to epoch 2015.5 (V3 catalogue epoch)
  2. light curve CSV, with ASAS-SN's default quality mask applied on the server (exclude_quality=0x617)
Only 5-sigma detections are kept (detected == 1). Cached in data/asassn/<source_id>.csv.
The V3 docs ask for bulk downloads above ~16 sources; we stay well below that per run.
"""
import io
import time

import numpy as np
import pandas as pd
import requests

from tap import DATA

API = "https://asassn-v3.ifa.hawaii.edu/v3"
ADIR = DATA / "asassn"


def fetch(source_id, ra, dec, pmra=np.nan, pmdec=np.nan, radius_arcsec=4.0):
    ADIR.mkdir(parents=True, exist_ok=True)
    f = ADIR / f"{int(source_id)}.csv"
    if f.exists():
        return pd.read_csv(f)
    if np.isfinite(pmra) and np.isfinite(pmdec):  # Gaia DR4 epoch 2017.5 -> V3 epoch 2015.5
        dec_r = np.radians(dec)
        ra, dec = ra - pmra * 2.0 / 3.6e6 / max(np.cos(dec_r), 1e-6), dec - pmdec * 2.0 / 3.6e6
    c = requests.get(f"{API}/stars/cone", timeout=60, params={"ra": ra, "dec": dec, "r": radius_arcsec})
    c.raise_for_status()
    rows = c.json().get("rows") or []
    if not rows:
        df = pd.DataFrame()
    else:
        star = rows[0]  # nearest first
        time.sleep(0.5)
        r = requests.get(f"{API}/stars/{star['star_id']}/lc", timeout=120,
                         params={"format": "csv", "exclude_quality": "0x617"})
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text), comment="#")
        df = df[df["detected"] == 1].copy()
        df["v3_star_id"], df["v3_sep_arcsec"], df["v3_mag"] = star["star_id"], star.get("sep_arcsec"), star.get("mag")
    df.to_csv(f, index=False)
    return df
