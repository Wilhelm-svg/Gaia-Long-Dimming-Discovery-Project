"""Trial #37 R0: are the two control leads returned? Plus where on the sky the hits are."""
import pandas as pd

d = pd.read_csv("results/rd_dimmers.csv", dtype={"source_id": "int64"})
for n, s in [("Gaia19dpn", 6099341507268272384), ("Gaia20emj", 139780157325418240)]:
    m = d[d.source_id == s]
    print(n, "returned" if len(m) else "NOT returned", m[["g_range", "g_skew", "g_abbe", "spurious"]].to_dict("records"))
k = d[~d.spurious]
k["yso"] = k.best_class.eq("YSO") | k.in_vari_yso.astype(str).str.lower().eq("true")
print("non-YSO:", (~k.yso).sum(), "YSO:", k.yso.sum())
print(k[~k.yso].best_class.fillna("NONE").value_counts().to_string())
k["lb"] = (k.l // 30 * 30).astype(int).astype(str) + "," + (k.b // 10 * 10).astype(int).astype(str)
print(k.lb.value_counts().head(8).to_string())
print(k[~k.yso].g_range.describe().round(2).to_string())
print("DONE")
