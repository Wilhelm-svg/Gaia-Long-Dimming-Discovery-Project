"""(1) Columns of ARI's gaiadr4.all_source_photometry (epoch or mean photometry?) and one row for Gaia19dpn.
(2) The ESA CDN file browser's script, to find the JSON listing endpoint it calls."""
import re
import requests

ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"


def q(adql):
    r = requests.get(ARI, timeout=120, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    return r.status_code, r.text


s, t = q("SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name = 'gaiadr4.all_source_photometry'")
print("columns", s)
print(t[:4000])
s, t = q("SELECT TOP 1 * FROM gaiadr4.all_source_photometry WHERE source_id = 6099341507268272384")
print("row", s, t[:1500])
h = requests.get("https://cdn.gea.esac.esa.int/Gaia/gdr4/", timeout=40).text
print("CDN script:", "\n".join(l for l in h.splitlines() if re.search(r"fetch|url|json|api|href|location", l, re.I))[:2500])
print("DONE")
