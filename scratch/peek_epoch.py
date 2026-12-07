import glob
import pandas as pd
f = sorted(glob.glob("data/rv_epoch/*.parquet"))[0]
d = pd.read_parquet(f)
print(f, d.shape, list(d.columns))
print(d.head(3).T.to_string())
print(d.obs_time_rv.describe().to_string())
import os
print("service matrix tested:", pd.read_csv("results/service_matrix.csv").tested.iloc[0])
print("DONE")
