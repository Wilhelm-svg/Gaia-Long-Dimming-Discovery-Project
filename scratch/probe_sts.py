"""Schema and size hints of gaiadr4.vari_short_timescale on ARI (0 arXiv papers per kb/03)."""
import requests

ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"


def q(adql):
    r = requests.get(ARI, timeout=300, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    return r.status_code, r.text


s, t = q("SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name = 'gaiadr4.vari_short_timescale'")
print(s)
print(t[:5000])
s, t = q("SELECT TOP 3 * FROM gaiadr4.vari_short_timescale")
print("sample", s, t[:1500])
print("DONE")
