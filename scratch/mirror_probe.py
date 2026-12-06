"""Where else can Gaia DR4 epoch photometry be read while ESA DataLink returns 503?
Probes (each with a short timeout, results printed as they come):
  1. ESA CDN bulk files (cdn.gea.esac.esa.int/Gaia/gdr4/): directory listing in plain HTTP form
  2. Gaia partner data centres' TAP services: which gaiadr4 tables mention epoch photometry
  3. ESA DataLink and TAP themselves (status code now)."""
import re
import requests

def get(u, **kw):
    try:
        r = requests.get(u, timeout=40, **kw)
        return r.status_code, r.headers.get("content-type", ""), r.text
    except Exception as e:
        return None, "", str(e)[:120]

for u in ["https://cdn.gea.esac.esa.int/Gaia/gdr4/?format=json", "https://cdn.gea.esac.esa.int/Gaia/gdr4/",
          "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/", "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/epoch_photometry/",
          "https://cdn.gea.esac.esa.int/Gaia/gdr3/Photometry/epoch_photometry/"]:
    s, ct, t = get(u)
    links = sorted(set(re.findall(r'href="([^"?#]+)"', t)))[:25]
    print("CDN", u, s, ct, len(t), links or t[:200].replace("\n", " "), flush=True)

Q = "SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%dr4%'"
for svc in ["https://gaia.aip.de/tap", "https://gaia.ari.uni-heidelberg.de/tap", "https://dc.zah.uni-heidelberg.de/tap",
            "https://gaiaportal.ssdc.asi.it/tap-server/tap", "https://gaia.obspm.fr/tap-server/tap",
            "https://tapvizier.cds.unistra.fr/TAPVizieR/tap", "https://gea.esac.esa.int/tap-server/tap"]:
    try:
        r = requests.get(f"{svc}/sync", timeout=40, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": Q})
        names = [l.strip('"') for l in r.text.splitlines()[1:]]
        ep = [n for n in names if re.search("epoch|photometry|light", n, re.I)]
        print("TAP", svc, r.status_code, len(names), "tables; epoch-like:", ep[:15], flush=True)
    except Exception as e:
        print("TAP", svc, "ERR", str(e)[:100], flush=True)

s, ct, t = get("https://gea.esac.esa.int/data-server/data", params={"RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "RELEASE": "Gaia DR4",
               "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_GAIA", "ID": "6099341507268272384"})
print("DataLink GET", s, ct, t[:200].replace("\n", " "))
s, ct, t = get("https://gea.esac.esa.int/archive/")
print("archive page", s, len(t))
print("DONE")
