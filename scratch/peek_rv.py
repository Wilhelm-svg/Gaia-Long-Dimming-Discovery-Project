import pandas as pd
from pathlib import Path
pd.set_option("display.width", 250)
for f in ["rv_candidates_checked.csv", "rv_sync.csv", "rv_external.csv"]:
    d = pd.read_csv("results/" + f)
    print(f, d.shape)
    print(list(d.columns))
print(pd.read_csv("results/rv_candidates_checked.csv").iloc[:, :]. head(20).to_string(max_colwidth=25))
print(list(Path("data/rv_epoch").glob("*"))[:5], len(list(Path("data/rv_epoch").glob("*"))))
print("DONE")
