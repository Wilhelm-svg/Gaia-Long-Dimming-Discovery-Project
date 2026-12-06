import zipfile, pandas as pd
z = zipfile.ZipFile("data/known_issue/APValuesHalpha.zip")
print(z.read("gaia-dr4-known-issue-APValuesHalpha/gaia-dr4-known-issue-APValuesHalpha-readme.txt").decode())
z.extract("gaia-dr4-known-issue-APValuesHalpha/fixed_Halpha_ap_xp_epoch.csv", "data/known_issue")
d = pd.read_csv("data/known_issue/gaia-dr4-known-issue-APValuesHalpha/fixed_Halpha_ap_xp_epoch.csv")
print(d.shape); print(d.head().to_string()); print(d.describe().T.to_string())
d.to_parquet("data/ucd_halpha_fixed.parquet", index=False)
print("DONE")
