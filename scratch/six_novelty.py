"""Novelty check for six fading Gaia alerts: SIMBAD (TAP sync, plain HTTP), VizieR all-catalogue cone
(CfA mirror), VSX via VizieR. The Strasbourg endpoints returned HTTP 404 from this machine on 2026-12-06.
Usage: $env:PYTHONIOENCODING='utf-8'; .venv\\Scripts\\python -u scratch\\six_novelty.py > scratch\\six_novelty_out.txt
"""
import urllib.parse
import urllib.request
import warnings

import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

warnings.filterwarnings("ignore")
UA = {"User-Agent": "gaia-dimming-research/0.1"}
SIMBAD_HOSTS = ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.harvard.edu/simbad/sim-tap/sync",
                "https://simbad.u-strasbg.fr/simbad/sim-tap/sync"]

TARGETS = [
    ("Gaia17akq", "5959498364248569088", 260.52216, -42.45834, "AT2017ayg"),
    ("Gaia19apf", "6129723521808742656", 181.04791, -49.82992, "AT2019ayf"),
    ("Gaia19dss", "4268452092069152000", 286.03471, 2.14247, "AT2019ory"),
    ("Gaia19cvt", "5858401671681943552", 193.35731, -66.34838, "AT2019krh"),
    ("Gaia18dhi", "5862467184652460032", 199.35980, -62.67686, "AT2018hyd"),
    ("Gaia19axx", "4118887075850945280", 266.82742, -20.59192, "AT2019bry"),
]


def simbad(adql):
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "tsv", "QUERY": adql}).encode()
    errs = []
    for h in SIMBAD_HOSTS:
        try:
            req = urllib.request.Request(h, data=data, headers=UA)
            return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace"), h
        except Exception as exc:
            errs.append(f"{h}: {exc}")
    return None, " | ".join(errs)


try:
    viz = Vizier(columns=["*"], row_limit=3, vizier_server="vizier.cfa.harvard.edu")
except TypeError:
    viz = Vizier(columns=["*"], row_limit=3)
    viz.VIZIER_SERVER = "vizier.cfa.harvard.edu"

for name, sid, ra, dec, tns in TARGETS:
    print("=" * 100)
    print(name, sid, ra, dec, tns)
    out, host = simbad(f"""SELECT b.main_id, b.otype, b.nbref,
        DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM basic AS b
        WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {ra}, {dec}, {5 / 3600})) = 1 ORDER BY sep""")
    if out is None:
        print("SIMBAD FAIL", host[:400])
    else:
        print("SIMBAD via", host)
        print(out)
        for gid in (f"Gaia DR3 {sid}", f"Gaia DR2 {sid}"):
            o2, _ = simbad(f"SELECT b.main_id, b.otype, b.nbref FROM ident AS i JOIN basic AS b ON i.oidref=b.oid WHERE i.id='{gid}'")
            print(f"   ident '{gid}':", (o2 or "").strip().replace("\n", " || "))
    try:
        c = SkyCoord(ra * u.deg, dec * u.deg)
        res = viz.query_region(c, radius=3 * u.arcsec)
        print(f"VizieR tables with a source within 3\": {len(res)}")
        for k in res.keys():
            print(f"   {k}: {len(res[k])} rows | {str(res[k].meta.get('description', ''))[:100]}")
    except Exception as exc:
        print("VizieR FAIL", str(exc)[:300])
print("finished")
