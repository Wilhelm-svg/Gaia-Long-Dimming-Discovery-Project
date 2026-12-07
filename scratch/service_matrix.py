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
    "mast_panstarrs": "https://mast.stsci.edu/vo-tap/api/v0.1/ps1dr2",  # path names from MAST's own error text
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


def kind_tap(r):
    return "/sync" in r.url


def try_get(fn):
    last = None
    for attempt in range(2):
        t0 = time.time()
        try:
            r = fn()
            # v1 required > 50 characters, which marked short valid TAP answers ("table_name x") as failures
            ok = r.status_code == 200 and len(r.text.strip()) > 5 and 'value="ERROR"' not in r.text[:3000]
            if kind_tap(r) and r.text.lstrip()[:15].lower().startswith("<!doctype html"):
                ok = False  # a web page, not a TAP answer (AIP's /tap/sync, 2026-12-07)
            i = r.text.find('value="ERROR"')  # show the service's own error message, not the XML header
            note = r.text[i:i + 300] if i >= 0 else r.text[:80]
            return {"status": r.status_code, "ok": ok, "secs": round(time.time() - t0, 1), "note": " ".join(note.split())[:160]}
        except Exception as e:
            last = {"status": None, "ok": False, "secs": round(time.time() - t0, 1), "note": str(e)[:80]}
        time.sleep(20)
    return last


def tap(item):
    name, url = item
    # HEASARC rejects FORMAT=csv ("Unsupported format"): ask it for the TAP default (VOTable)
    p = {"REQUEST": "doQuery", "LANG": "ADQL", "QUERY": Q, **({} if name == "heasarc" else {"FORMAT": "csv"})}

    def go():  # some services (AIP) answer 405 to POST on /sync; the TAP standard also allows GET
        r = requests.post(url + "/sync", data=p, timeout=90)
        return requests.get(url + "/sync", params=p, timeout=90) if r.status_code == 405 else r
    return {"service": name, "kind": "TAP", "url": url, **try_get(go)}


def viz(host):
    url = f"https://{host}/viz-bin/asu-tsv?-source=I/239/hip_main&-out.max=1&-out=HIP"
    return {"service": host, "kind": "VizieR", "url": url, **try_get(lambda: requests.get(url, timeout=90))}


HTTP = {  # non-TAP services the pipeline uses (GET; 200 with content = up)
    "gaia_datalink": "https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&ID=Gaia+DR3+4373465352415301632&FORMAT=csv",
    "gaia_bulk_cdn": "https://cdn.gea.esac.esa.int/Gaia/gdr4/_catalogue_sizes.txt",
    "gsaweb_alerts": "https://gsaweb.ast.cam.ac.uk/alerts/alertsindex",
    "ztf_lc_api": "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+262.1712+-0.5809+0.0004&FORMAT=csv",
    "asassn_v3": "https://asassn-v3.ifa.hawaii.edu/",
    "atlas_fp": "https://fallingstar-data.com/forcedphot/",
    "ads_api": "https://api.adsabs.harvard.edu/v1/search/query?q=star",
    "vsx": "https://vsx.aavso.org/index.php?view=api.object&ident=RCB&format=json",
    "mast_api": "https://mast.stsci.edu/api/v0/invoke",
    "arxiv": "https://export.arxiv.org/api/query?search_query=all:Gaia&max_results=1",
}


def _env(key):
    for line in open(".env", encoding="utf-8"):
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"')


def http(item):
    """v1 probed ADS without its token (401) and the MAST API without a request (500): both were probe
    failures, not outages. They now get the same kind of call the pipeline makes."""
    name, url = item
    if name == "ads_api":
        fn = lambda: requests.get(url, headers={"Authorization": f"Bearer {_env('ADS_TOKEN')}"}, timeout=90)
    elif name == "mast_api":
        req = '{"service": "Mast.Name.Lookup", "params": {"input": "M101", "format": "json"}, "format": "json"}'
        fn = lambda: requests.post(url, data={"request": req}, timeout=90)
    else:
        fn = lambda: requests.get(url, timeout=90)
    return {"service": name, "kind": "HTTP", "url": url, **try_get(fn)}


with ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(tap, TAP.items())) + list(ex.map(viz, VIZ)) + list(ex.map(http, HTTP.items()))
d = pd.DataFrame(rows)
import datetime
d["tested"] = datetime.datetime.now().isoformat(timespec="minutes")
hist = "results/service_matrix_history.csv"  # keep every run: outages and recoveries over time
d.to_csv(hist, mode="a", index=False, header=not __import__("os").path.exists(hist))
d.to_csv("results/service_matrix.csv", index=False)
pd.set_option("display.width", 220, "display.max_colwidth", 70)
print(d[["service", "kind", "ok", "status", "secs", "note"]].to_string(index=False))
print("DONE")
