"""Find published DR3 astrometric compact-companion lists on VizieR through RegTAP (GAVO DC)."""
import io
import pandas as pd
import requests

KW = ["%neutron star%", "%astrometric binar%", "%white dwarf companion%", "%dark compan%", "%compact object%Gaia%",
      "%triage%", "%class III%", "%mass function%Gaia%"]
rows = []
for k in KW:
    q = ("SELECT ivoid, res_title FROM rr.resource WHERE ivoid LIKE 'ivo://cds.vizier/j/%' "
         f"AND 1=ivo_nocasematch(res_title, '{k}')")
    r = requests.post("https://dc.g-vo.org/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                                              "QUERY": q}, timeout=180)
    d = pd.read_csv(io.StringIO(r.text))
    rows.append(d.assign(kw=k))
d = pd.concat(rows).drop_duplicates("ivoid")
pd.set_option("display.width", 250, "display.max_colwidth", 150)
print(d[d.ivoid.str.contains("/j/(?:mnras|oja|a\\+a|apj|aj)/", regex=True)].sort_values("ivoid").to_string(index=False))
print("DONE")
