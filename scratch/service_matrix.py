"""Data-access deep dive (2026-12-07): which astronomy services answer right now, and how fast.
TAP services get a trivial TAP_SCHEMA query; VizieR hosts get one row of the Hipparcos catalogue through the
classic CGI. Each endpoint gets 2 tries with 20 s between them and a 90 s timeout (patience: some services
are slow, not down). Output: results/service_matrix.csv + logs."""
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

TAP = {
    "esa_gaia": "https://gea.esac.esa.int/tap-server/tap",
    "ari_gaia": "https://gaia.ari.uni-heidelberg.de/tap",
    "aip_gaia": "https://gaia.aip.de/tap",
    "gavo_dc": "https://dc.g-vo.org/tap",
    "cadc": "https://ws.cadc-ccda.hia-iha.nrc-canada.ca/argus",
    "noirlab_datalab": "https://datalab.noirlab.edu/tap",
    "irsa": "https://irsa.ipac.caltech.edu/TAP",
    "mast_panstarrs": "https://mast.stsci.edu/vo-tap/api/v0.1/panstarrs",
    "mast_caom": "https://mast.stsci.edu/vo-tap/api/v0.1/caom",
    "heasarc": "https://heasarc.gsfc.nasa.gov/xamin/vo/tap",
    "ned": "https://ned.ipac.caltech.edu/tap",
    "esasky": "https://sky.esa.int/esasky-tap/tap",
    "eso_cat": "https://archive.eso.org/tap_cat",
    "skymapper": "https://api.skymapper.nci.org.au/public/tap",
    "simbad_cds": "https://simbad.cds.unistra.fr/simbad/sim-tap",
    "simbad_idia": "https://simbad.idia.ac.za/simbad/sim-tap",
    "simbad_harvard": "https://simbad.harvard.edu/simbad/sim-tap",
    "tapvizier_cds": "https://tapvizier.cds.unistra.fr/TAPVizieR/tap",
    "tapvizier_idia": "https://tapvizier.idia.ac.za/TAPVizieR/tap",
    "vizier_idia_tap": "https://vizier.idia.ac.za/TAPVizieR/tap",
    "tapvizier_harvard": "https://tapvizier.cfa.harvard.edu/TAPVizieR/tap",
}
VIZ = ["vizier.cds.unistra.fr", "vizier.u-strasbg.fr", "vizier.cfa.harvard.edu", "vizier.iucaa.in", "vizier.nao.ac.jp",
       "vizier.inasan.ru", "vizier.idia.ac.za", "vizier.china-vo.org"]
Q = "SELECT TOP 1 table_name FROM TAP_SCHEMA.tables"


def try_get(fn):
    last = None
    for attempt in range(2):
        t0 = time.time()
        try:
            r = fn()
            ok = r.status_code == 200 and len(r.text) > 50 and "ERROR" not in r.text[:2000].upper().replace("_ERROR", "")
            return {"status": r.status_code, "ok": ok, "secs": round(time.time() - t0, 1), "note": r.text[:80].replace("\n", " ")}
        except Exception as e:
            last = {"status": None, "ok": False, "secs": round(time.time() - t0, 1), "note": str(e)[:80]}
        time.sleep(20)
    return last


def tap(item):
    name, url = item
    return {"service": name, "kind": "TAP", "url": url, **try_get(lambda: requests.post(
        url + "/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": Q}, timeout=90))}


def viz(host):
    url = f"https://{host}/viz-bin/asu-tsv?-source=I/239/hip_main&-out.max=1&-out=HIP"
    return {"service": host, "kind": "VizieR", "url": url, **try_get(lambda: requests.get(url, timeout=90))}


with ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(tap, TAP.items())) + list(ex.map(viz, VIZ))
d = pd.DataFrame(rows)
d.to_csv("results/service_matrix.csv", index=False)
pd.set_option("display.width", 220, "display.max_colwidth", 70)
print(d[["service", "kind", "ok", "status", "secs", "note"]].to_string(index=False))
print("DONE")
