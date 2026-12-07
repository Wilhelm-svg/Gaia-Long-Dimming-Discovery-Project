"""Which TAP services already host Gaia DR4 tables (mirror search, 2026-12-07)? Asks each service's TAP_SCHEMA
for table names containing 'dr4'. GET is tried when POST is refused. Output: results/dr4_mirrors.csv."""
import io
import pandas as pd
import requests

SERVICES = {
    "esa_gaia": "https://gea.esac.esa.int/tap-server/tap",
    "ari_gaia": "https://gaia.ari.uni-heidelberg.de/tap",
    "aip_gaia": "https://gaia.aip.de/tap",
    "gavo_dc": "https://dc.g-vo.org/tap",
    "noirlab_datalab": "https://datalab.noirlab.edu/tap",
    "irsa": "https://irsa.ipac.caltech.edu/TAP",
    "mast_caom": "https://mast.stsci.edu/vo-tap/api/v0.1/caom",
    "eso_cat": "https://archive.eso.org/tap_cat",
    "skymapper": "https://api.skymapper.nci.org.au/public/tap",
    "cadc": "https://ws.cadc-ccda.hia-iha.nrc-canada.ca/argus",
}
Q = "SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%dr4%' OR table_name LIKE '%DR4%'"
rows = []
for name, url in SERVICES.items():
    p = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": Q}
    try:
        r = requests.post(url + "/sync", data=p, timeout=120)
        if r.status_code == 405:
            r = requests.get(url + "/sync", params=p, timeout=120)
        if r.status_code != 200:
            rows.append({"service": name, "status": r.status_code, "n_dr4_tables": None, "tables": r.text[:100]})
            continue
        try:
            t = pd.read_csv(io.StringIO(r.text)).iloc[:, 0].tolist()
        except Exception:
            t = []
        rows.append({"service": name, "status": 200, "n_dr4_tables": len(t), "tables": "; ".join(map(str, t))[:600]})
    except Exception as e:
        rows.append({"service": name, "status": None, "n_dr4_tables": None, "tables": str(e)[:100]})
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("results/dr4_mirrors.csv", index=False)
print("DONE")
