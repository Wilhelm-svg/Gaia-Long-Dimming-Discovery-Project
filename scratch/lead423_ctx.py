"""Lead 423817344029845632: catalogue context (all VizieR tables via Harvard mirror, ALeRCE, NGC 281 separation)."""
import json, requests
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.vizier import Vizier

RA, DEC = 13.368083, 56.672482
c = SkyCoord(RA, DEC, unit="deg")
ngc281 = SkyCoord("00h52m59.3s +56d37m19s")  # SIMBAD-style centre of NGC 281 (to verify against catalogue below)
print("sep to NGC 281 nominal centre: %.2f arcmin" % c.separation(ngc281).arcmin)
print("galactic l b:", c.galactic.l.deg, c.galactic.b.deg)

Vizier.VIZIER_SERVER = "vizier.cfa.harvard.edu"
v = Vizier(columns=["*"], row_limit=20, timeout=120)
try:
    res = v.query_region(c, radius=3 * u.arcsec)
    print("VizieR tables with a source within 3 arcsec:", len(res))
    for k in res.keys():
        t = res[k]
        print("==", k, len(t), "|", t.meta.get("description", "")[:100])
except Exception as e:
    print("VizieR error", e)

# cluster catalogues near: Hunt & Reffert 2023 (J/A+A/673/A114), Cantat-Gaudin 2020 (J/A+A/640/A1)
for cat in ["J/A+A/673/A114/clusters", "J/A+A/640/A1/table1"]:
    try:
        r = Vizier(columns=["*"], row_limit=20, timeout=120).query_region(c, radius=20 * u.arcmin, catalog=cat)
        for t in r:
            print("== clusters", cat, len(t)); print(t[:10])
    except Exception as e:
        print(cat, "error", e)

try:
    r = requests.get("https://api.alerce.online/ztf/v1/objects",
                     params={"ra": RA, "dec": DEC, "radius": 3}, timeout=60)
    print("ALeRCE", r.status_code, json.dumps(r.json().get("items", []), default=str)[:2000])
except Exception as e:
    print("ALeRCE error", e)
print("DONE")
