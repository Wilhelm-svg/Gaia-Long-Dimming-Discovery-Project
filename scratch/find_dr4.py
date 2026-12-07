"""Which working TAP services hold Gaia DR4 (or other catalogues we need)? TAP_SCHEMA search on each service
that answered in the service matrix."""
import io
import requests
import pandas as pd

SVC = {"gavo_dc": "https://dc.g-vo.org/tap", "datalab": "https://datalab.noirlab.edu/tap", "irsa": "https://irsa.ipac.caltech.edu/TAP",
       "heasarc": "https://heasarc.gsfc.nasa.gov/xamin/vo/tap", "ari": "https://gaia.ari.uni-heidelberg.de/tap",
       "eso_cat": "https://archive.eso.org/tap_cat", "mast_caom": "https://mast.stsci.edu/vo-tap/api/v0.1/caom"}
pats = ["gaia", "lamost", "galex", "apogee", "galah", "rave", "subdwarf", "sdss", "ztf"]
pd.set_option("display.width", 220, "display.max_colwidth", 90, "display.max_rows", 300)
for name, url in SVC.items():
    where = " OR ".join(f"LOWER(table_name) LIKE '%{p}%'" for p in pats)
    q = f"SELECT table_name, description FROM TAP_SCHEMA.tables WHERE {where}"
    try:
        r = requests.post(url + "/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
        d = pd.read_csv(io.StringIO(r.text))
        d["description"] = d.description.astype(str).str[:80]
        print(f"\n== {name}: {len(d)} tables")
        print(d.head(60).to_string(index=False))
    except Exception as e:
        print(f"\n== {name}: ERROR {str(e)[:120]}")
print("DONE")
