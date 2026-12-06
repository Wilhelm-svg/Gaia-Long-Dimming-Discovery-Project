import pandas as pd
ep = pd.read_parquet("data/ucd_epoch_all.parquet")
print(ep.describe().T.to_string())
print("EW == 0 fraction:", (ep.ew_espucd_halpha == 0).mean(), " null:", ep.ew_espucd_halpha.isna().mean())
print("time sample:", ep.observation_time.head(3).tolist())
print("DONE")
