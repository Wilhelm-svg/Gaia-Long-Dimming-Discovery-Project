import glob, pandas as pd
fs = glob.glob("data/cache/dr3nb_*.parquet")
d = pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates()
print(len(fs), "files", len(d), "rows; dtypes", d.dtypes.to_dict())
print("DR4 source_id == DR3 source_id:", (d.source_id == d.dr3_source_id).mean().round(4))
print("DONE")
