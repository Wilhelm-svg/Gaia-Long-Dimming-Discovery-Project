"""GALEX UV photometry by position from MAST (astroquery.mast, catalog "Galex"), cached per position.
Why MAST: VizieR is unreachable on every mirror we tried on 2026-12-07 (CDS 404; CfA, IUCAA, NAO time out).
Returns the nearest GALEX source within 3": nuv_mag, fuv_mag (NaN where absent), distance in arcsec."""
import json

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord

from tap import CACHE

DIR = CACHE / "galex"


def nuv(ra, dec, radius=3.0):
    DIR.mkdir(parents=True, exist_ok=True)
    f = DIR / f"{ra:.5f}_{dec:+.5f}.json"
    if f.exists():
        return json.loads(f.read_text())
    from astroquery.mast import Catalogs
    t = Catalogs.query_region(SkyCoord(ra * u.deg, dec * u.deg), radius=radius * u.arcsec, catalog="Galex")
    out = {"n_galex": len(t), "nuv_mag": np.nan, "fuv_mag": np.nan, "galex_sep": np.nan}
    if len(t):
        k = int(np.argmin(t["distance_arcmin"]))
        for col, key in (("nuv_mag", "nuv_mag"), ("fuv_mag", "fuv_mag")):
            if col in t.colnames:
                v = t[col][k]
                out[key] = float(v) if v is not np.ma.masked and np.isfinite(float(v)) else np.nan
        out["galex_sep"] = float(t["distance_arcmin"][k]) * 60
    f.write_text(json.dumps(out))
    return out
