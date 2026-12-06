import pandas as pd, os
c = pd.read_csv("results/dimming_stars_s1_candidates.csv")
for k in ["simbad_otype", "vsx_name", "alert_name", "uncatalogued"]:
    print(k, c[k].dtype, [repr(x) for x in c[k].head(5)])
print(os.listdir("results"))
