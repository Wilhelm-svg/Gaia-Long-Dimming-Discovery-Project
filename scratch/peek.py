import sys
import pandas as pd
d = pd.read_parquet(sys.argv[1])
print(d.shape)
print(d.dtypes.to_string())
print(repr(d.iloc[0, 1])[:400])
print(d.head(3).T.to_string()[:3000])
