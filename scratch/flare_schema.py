import sys, textwrap; sys.path.insert(0, "src")
from tap import query
for t in ["vari_flaring_star", "ap_emission"]:
    c = query(f"SELECT column_name, datatype, description FROM tap_schema.columns WHERE table_name = 'gaiadr4.{t}'",
              name=f"schema_{t}")
    print("==", t)
    for r in c.itertuples():
        print(" ", r.column_name, r.datatype, "::", textwrap.shorten(str(r.description), 150))
n = query("SELECT COUNT(*) AS n FROM gaiadr4.vari_flaring_star", name="count_flaring")
print(n)
print("DONE")
