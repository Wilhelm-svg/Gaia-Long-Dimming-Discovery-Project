import sys
import pandas as pd
sys.path.insert(0, "src")
from tap import query

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
names = ["Gaia17akq", "Gaia19dpn", "Gaia19aow", "Gaia19bis"]
cols = ["Name", "Date", "source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "parallax", "plx_snr", "ruwe", "ipd_mp",
        "ag", "teff", "abs_g", "g_base", "depth", "faint_span_d", "n_g", "asym_m", "col_slope", "ism_slope", "Comment"]
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
d = c[c.Name.isin(names)][cols]
print(d.T.to_string())
for r in d.itertuples():
    nb = query(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{r.ra},{r.dec}))*3600 AS sep "
               f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{6/3600}))",
               name=f"lead_nb6_{r.source_id}")
    print(r.Name, "neighbours within 6\":")
    print(nb.sort_values("sep").to_string(index=False))
print("DONE")
