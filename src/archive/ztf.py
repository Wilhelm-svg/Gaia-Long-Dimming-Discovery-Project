"""Independent verification light curves from ZTF (IRSA light-curve API, public DRs).

ZTF covers dec > -30 deg, 2018 onwards, so it overlaps the end of the DR4 window
(to 2020-01) and extends years beyond it. That lets us test whether a Gaia event is real
and whether it recurs. Cached in data/ztf/<source_id>.csv.
"""
from pathlib import Path

import io
import pandas as pd
import requests

from tap import DATA

API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
ZDIR = DATA / "ztf"


def fetch(source_id, ra, dec, radius_arcsec=1.5):
    ZDIR.mkdir(parents=True, exist_ok=True)
    f = ZDIR / f"{int(source_id)}.csv"
    if f.exists():
        return pd.read_csv(f)
    if dec < -31:
        return pd.DataFrame()
    r = requests.get(API, timeout=60, params={
        "POS": f"CIRCLE {ra} {dec} {radius_arcsec / 3600}", "FORMAT": "csv",
        "BAD_CATFLAGS_MASK": 32768})
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.to_csv(f, index=False)
    return df
