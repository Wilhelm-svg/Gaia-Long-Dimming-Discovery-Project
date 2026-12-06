"""#46a design data: magnitude distribution of the #46 hits in the complete cached chunks vs the BLAP
controls. Distributions only; no hit is inspected individually."""
import glob
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from tap import CACHE

fs = [f for f in glob.glob(str(CACHE / "sts46_hpx0_*.parquet"))]
d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
print(f"{len(d)} hits from {len(fs)} complete base pixels: {[f[-10:] for f in fs]}")
c = pd.read_csv("results/blap_controls.csv")
c = c[(c.frequency > 25) & (c.amp > 0.14) & (c.nfov >= 40)]
bins = [0, 13, 14, 15, 16, 17, 18, 19, 19.5]
print("hits by G:", pd.cut(d.gmag, bins).value_counts().sort_index().to_dict())
print("controls by G:", pd.cut(c.g, bins).value_counts().sort_index().to_dict())
print("hits amp quantiles by G:")
print(d.groupby(pd.cut(d.gmag, bins), observed=True).amp.quantile([.5, .9]).unstack().round(3).to_string())
print("controls amp:", c.amp.describe().round(3).to_dict())
print("hits fov_abbe by G:", d.groupby(pd.cut(d.gmag, bins), observed=True).fov_abbe.median().round(3).to_dict())
print("controls fov_abbe:", c.abbe.describe().round(3).to_dict())
print("hits frequency quantiles:", d.frequency.quantile([.05, .25, .5, .75, .95]).round(2).to_dict())
print("hits ipd_mp > 5:", (d.ipd_mp > 5).mean().round(3), "ruwe > 1.4:", (d.ruwe > 1.4).mean().round(3))
print("hits DR4 class:", d.vclass.fillna("NONE").value_counts().head(10).to_dict())
print("DONE")
