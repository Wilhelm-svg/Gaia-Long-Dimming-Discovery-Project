import sys
sys.path.insert(0, "src")
import pandas as pd
import novelty

# Gaia17bpp = 2MASS J19372316+1759029: must be found by both services.
known = pd.DataFrame({"source_id": [-17], "ra": [294.346500], "dec": [17.984139]})
res = novelty.check(known)
print(res.T.to_string())
assert res.loc[0, "vsx_name"] == "Gaia17bpp", "VSX lookup failed"
assert str(res.loc[0, "simbad_id"]).startswith("2MASS"), "SIMBAD lookup failed"
print("NOVELTY TEST PASS")
