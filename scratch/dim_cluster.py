import pandas as pd
pd.set_option("display.width", 200)
d = pd.read_parquet("data/dimming3_n80_s1_skew1.5_abbe0.65_r0.45.parquet")
d = d[~d["spurious"]]
g = d.groupby("hpx4").agg(n=("source_id", "size"), l=("l", "median"), b=("b", "median"),
                          yso=("best_class", lambda s: (s == "YSO").mean()),
                          ecl=("best_class", lambda s: (s == "ECL").mean()),
                          gmed=("gmag", "median")).sort_values("n", ascending=False)
print(g.head(12).to_string())
print("share of hits in top 4 pixels:", round(g["n"].head(4).sum() / g["n"].sum(), 3))
print("hits with |b|<5:", round((d["b"].abs() < 5).mean(), 3))
