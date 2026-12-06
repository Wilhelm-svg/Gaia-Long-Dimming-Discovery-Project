import sys, time; sys.path.insert(0, "src")
import pandas as pd
from tap import CACHE, query
ids = sorted(pd.read_parquet(CACHE / "ucd_src.parquet").source_id.astype("int64"))
t0 = time.time()
for i in range(0, len(ids), 400):
    chunk = ",".join(str(s) for s in ids[i:i + 400])
    try:
        d = query(f"SELECT source_id, num_flares, flares_time, flares_g_amplitude FROM gaiadr4.vari_flaring_star "
                  f"WHERE source_id IN ({chunk})", name=f"ucd_flare_{i // 400:03d}", retries=2, timeout=120)
        print(i, len(d), round(time.time() - t0), flush=True)
    except Exception as e:
        print(i, "ERR", str(e)[:100], flush=True)
print("DONE")
