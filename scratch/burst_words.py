"""How do alert comments separate outbursts from fades? Check the positive controls first."""
import pandas as pd

a = pd.read_csv("data/gaia_alerts_index.csv")
for n in ["Gaia17bpp", "Gaia19dpn", "Gaia20emj", "Gaia19bis", "Gaia17akq", "Gaia20eil", "Gaia19aow"]:
    r = a[a.Name == n]
    print(n, r[["AlertMag", "HistoricMag", "Class", "Comment"]].to_dict("records"))
BURST = r"outburst|brighten|bright|rise|rising|flare|increase|erupt|nova|superoutburst"
FADE = r"fade|fading|dim|declin|drop|decreas|faint"
c = a.Comment.fillna("")
b, f = c.str.contains(BURST, case=False), c.str.contains(FADE, case=False)
print(pd.crosstab(b, f, rownames=["burst_word"], colnames=["fade_word"]).to_string())
print("both words, examples:")
print(c[b & f].head(15).to_string())
print("DONE")
