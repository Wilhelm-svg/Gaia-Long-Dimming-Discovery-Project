import pandas as pd, sys
ids = {"Gaia17akq": 5959498364248569088, "Gaia19apf": 6129723521808742656, "Gaia19dss": 4268452092069152000}
for name, sid in ids.items():
    df = pd.read_parquet(f"data/lc/{sid}.parquet")
    print("=====", name, sid, df.shape)
    print(df.columns.tolist())
    print(df.head(3).T)
