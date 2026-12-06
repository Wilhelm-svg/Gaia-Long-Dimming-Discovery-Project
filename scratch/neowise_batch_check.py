"""Validate the TAP_UPLOAD batch against the per-source cones already cached for Gaia19dpn and Gaia20emj."""
import sys
import pandas as pd
sys.path.insert(0, "src")
import neowise_batch
from tap import CACHE

df = pd.DataFrame({"source_id": [6099341507268272384, 139780157325418240],
                   "ra": [216.992252, 42.817051315627154], "dec": [-44.891537, 33.95616688685477]})
res = neowise_batch.fetch(df)
for sid in df.source_id:
    cone = pd.read_parquet(CACHE / f"neowise_{sid}.parquet")
    b = res[res.sid == sid]
    same = sorted(cone.mjd.round(5)) == sorted(b.mjd.round(5))
    print(sid, "cone rows", len(cone), "batch rows", len(b), "same epochs:", same,
          "W1 median cone/batch", round(cone.w1mpro.median(), 3), round(b.w1mpro.median(), 3))
print("DONE")
