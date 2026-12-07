"""Which TAP services host a table whose name matches a pattern? python scratch/find_table.py %astrophysical%"""
import sys
import requests
S = {"irsa": "https://irsa.ipac.caltech.edu/TAP", "gavo_dc": "https://dc.g-vo.org/tap",
     "noirlab": "https://datalab.noirlab.edu/tap", "aip": "https://gaia.aip.de/tap", "ari": "https://gaia.ari.uni-heidelberg.de/tap",
     "esa": "https://gea.esac.esa.int/tap-server/tap"}
pat = sys.argv[1]
for n, u in S.items():
    p = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
         "QUERY": f"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '{pat}'"}
    try:
        r = requests.post(u + "/sync", data=p, timeout=150)
        if r.status_code == 405:
            r = requests.get(u + "/sync", params=p, timeout=150)
        print(n, r.status_code, " ".join(r.text.split())[:400], flush=True)
    except Exception as e:
        print(n, "ERROR", str(e)[:100], flush=True)
print("DONE")
