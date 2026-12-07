import pandas as pd
pd.set_option("display.width", 250)
d = pd.read_csv("results/sdb_new_candidates.csv")
print(d.shape)
print(list(d.columns))
print(d.describe().T.round(2).to_string())
print("DONE")
