"""Data-access deep dive, round 6 (2026-12-07): one probe per remaining outage, testing a specific root-cause
hypothesis each, plus registry discovery of alternative TAP endpoints. Patient: 3 tries, 20-60 s apart,
long timeouts. Output: results/access_deepdive.csv."""
import io
import time

import pandas as pd
import requests

UA = {"User-Agent": "gaia-discovery-project/1.0 (research; python-requests)"}
rows = []


def probe(name, hypothesis, fn, ok):
    last = ""
    for k in range(3):
        t0 = time.time()
        try:
            r = fn()
            good = ok(r)
            last = f"HTTP {r.status_code}, {len(r.content)} B: {' '.join(r.text[:160].split())}"
            if good:
                rows.append({"probe": name, "hypothesis": hypothesis, "ok": True, "secs": round(time.time() - t0, 1), "note": last})
                print("OK  ", name, "|", last[:120], flush=True)
                return r
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:140]}"
        time.sleep(20 * (k + 1))
    rows.append({"probe": name, "hypothesis": hypothesis, "ok": False, "secs": None, "note": last})
    print("FAIL", name, "|", last[:140], flush=True)


tap_ok = lambda r: r.status_code == 200 and 'value="ERROR"' not in r.text[:3000] and not r.text.lstrip().lower().startswith("<!doctype html")
Q = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": "SELECT TOP 1 table_name FROM TAP_SCHEMA.tables"}

# A. VizieR mirrors that CDS lists with http:// (we probed https:// and called them down)
for h in ["http://vizier.nao.ac.jp", "http://vizier.china-vo.org"]:
    probe(f"vizier {h}", "mirror serves plain HTTP only",
          lambda h=h: requests.get(f"{h}/viz-bin/asu-tsv", params={"-source": "I/239/hip_main", "-out.max": 1, "-out": "HIP"}, timeout=120, headers=UA),
          lambda r: r.status_code == 200 and "VizieR" in r.text[:400])
# B. SIMBAD mirror host name as published by CDS
probe("simbad.cfa.harvard.edu TAP", "CDS-published CfA host name differs from simbad.harvard.edu",
      lambda: requests.post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", data=Q, timeout=120, headers=UA), tap_ok)
# C. Gaia DataLink: request variants (our probe got an empty body; with RELEASE it gives HTTP 500)
DL = "https://gea.esac.esa.int/data-server/data"
for rel, ident in [("Gaia DR3", "Gaia DR3 4373465352415301632"), ("Gaia DR4", "Gaia DR4 4373465352415301632"),
                   ("Gaia DR4", "4373465352415301632")]:
    for fmt in ["csv", "votable"]:
        probe(f"DataLink {rel} ID='{ident}' {fmt}", "parameters (RELEASE, ID form, FORMAT) wrong for DR4",
              lambda rel=rel, ident=ident, fmt=fmt: requests.get(DL, params={"RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "ID": ident,
                  "RELEASE": rel, "DATA_STRUCTURE": "INDIVIDUAL", "FORMAT": fmt}, timeout=180, headers=UA),
              lambda r: r.status_code == 200 and len(r.content) > 2000)
# D. NOIRLab Data Lab: TAP_SCHEMA is slow there; try a direct small query and the REST query manager
probe("NOIRLab TAP small query", "TAP_SCHEMA scan is slow, real queries are fine",
      lambda: requests.post("https://datalab.noirlab.edu/tap/sync", data={**Q, "QUERY": "SELECT TOP 1 ra, dec FROM allwise.source"}, timeout=300, headers=UA), tap_ok)
probe("NOIRLab REST query manager", "the REST interface answers when TAP does not",
      lambda: requests.get("https://datalab.noirlab.edu/query/query", params={"sql": "SELECT ra, dec FROM allwise.source LIMIT 1", "ofmt": "csv"},
                           timeout=300, headers=UA), lambda r: r.status_code == 200 and "ra" in r.text[:200])
# E. CADC alternative host names
for u in ["https://ws-cadc.canfar.net/argus", "https://www.cadc-ccda.hia-iha.nrc-canada.ca/argus", "https://ws-uv.canfar.net/argus"]:
    probe(f"CADC {u}", "service moved to another host name", lambda u=u: requests.post(u + "/sync", data=Q, timeout=120, headers=UA), tap_ok)
# F. CDS services restored after the incident (cds.unistra.fr status page, 2026-11-27)
probe("CDS hips2fits cutout", "HiPS2FITS restored: image cutouts for visual vetting",
      lambda: requests.get("https://alasky.cds.unistra.fr/hips-image-services/hips2fits", params={"hips": "CDS/P/DSS2/color", "ra": 262.1712,
          "dec": -0.5809, "fov": 0.02, "width": 64, "height": 64, "format": "jpg"}, timeout=120, headers=UA),
      lambda r: r.status_code == 200 and r.content[:3] == b"\xff\xd8\xff")
probe("CDS MocServer", "MocServer restored", lambda: requests.get("https://alasky.cds.unistra.fr/MocServer/query",
      params={"ID": "CDS/I/355/gaiadr3", "get": "record", "fmt": "json"}, timeout=120, headers=UA), lambda r: r.status_code == 200)
probe("VizieR IDIA Sesame", "name resolver mirror", lambda: requests.get("https://vizier.idia.ac.za/viz-bin/nph-sesame/-ox/?Vega", timeout=60, headers=UA),
      lambda r: r.status_code == 200 and "jradeg" in r.text)
# G. Registry: every TAP endpoint whose access URL mentions the services we lack
reg = requests.post("https://dc.g-vo.org/tap/sync", data={**Q, "QUERY":
    "SELECT DISTINCT access_url FROM rr.interface NATURAL JOIN rr.capability WHERE standard_id LIKE 'ivo://ivoa.net/std/tap%' AND "
    "(access_url LIKE '%aip.de%' OR access_url LIKE '%cadc%' OR access_url LIKE '%canfar%' OR access_url LIKE '%noirlab%' "
    "OR access_url LIKE '%esasky%' OR access_url LIKE '%sky.esa%' OR access_url LIKE '%simbad%' OR access_url LIKE '%tapvizier%')"}, timeout=180)
urls = pd.read_csv(io.StringIO(reg.text)).access_url.tolist() if reg.status_code == 200 else []
print(f"registry: {len(urls)} candidate TAP endpoints", flush=True)
for u in urls:
    u = u.rstrip("/")
    probe(f"registry TAP {u}", "registry access URL differs from the one we used",
          lambda u=u: requests.post(u + "/sync", data=Q, timeout=90, headers=UA), tap_ok)
pd.DataFrame(rows).to_csv("results/access_deepdive.csv", index=False)
print(pd.DataFrame(rows)[["probe", "ok"]].to_string(index=False))
print("DONE")
