"""Where do DR4 BLAP classifications live, and how many are there?"""
import glob
import sys
sys.path.insert(0, "src")
import pandas as pd
from tap import query, CACHE, _post_sync

ARI = "https://gaia.ari.uni-heidelberg.de/tap"
h = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CACHE / "sts46_hpx0_*.parquet"))], ignore_index=True)
print("BLAP-class rows among cached #46 hits:", int((h.vclass == "BLAP").sum()), "of", len(h))
print(_post_sync(ARI, "SELECT TOP 1 * FROM gaiadr4.vari_classifier_result", 120)[:1500])
try:
    print(_post_sync(ARI, "SELECT COUNT(*) AS n FROM gaiadr4.vari_classifier_result WHERE best_class_name = 'BLAP'", 900))
except Exception as e:
    print("count failed:", str(e)[:300])
print("DONE")
