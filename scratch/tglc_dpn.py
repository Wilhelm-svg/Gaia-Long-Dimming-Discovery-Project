"""Does MAST hold a TGLC (TESS-Gaia Light Curve, Han & Brandt 2023) or other HLSP light curve for Gaia19dpn?"""
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.mast import Observations

c = SkyCoord(216.992252, -44.891537, unit="deg")
obs = Observations.query_region(c, radius=10 * u.arcsec)
print("observations within 10\":", len(obs))
t = obs[(obs["dataproduct_type"] == "timeseries")]
cols = ["obs_collection", "provenance_name", "target_name", "sequence_number", "t_exptime", "dataURL"]
print(t[[c for c in cols if c in t.colnames]])
for prov in ("TGLC", "QLP", "GSFC-ELEANOR-LITE", "TESS-SPOC", "CDIPS", "PATHOS"):
    m = t[t["provenance_name"] == prov] if "provenance_name" in t.colnames else t[:0]
    print(prov, len(m))
print("DONE")
