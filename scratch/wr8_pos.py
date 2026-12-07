import pandas as pd
a = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})
m = pd.read_csv("results/wrcat_match.csv", dtype={"source_id": "int64"})
c = a[(a.cls == "WR") & a.wr_els & (a.role == "candidate")].merge(m[["source_id", "match", "sep_arcsec", "wr_name"]], on="source_id")
pd.set_option("display.width", 250)
print(list(a.columns))
print(c[["source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "classlabel_espels", "match", "sep_arcsec", "wr_name"]].round(3).to_string(index=False))
print("DONE")
