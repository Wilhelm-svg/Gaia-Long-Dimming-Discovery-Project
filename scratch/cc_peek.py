import pandas as pd
pd.set_option("display.width", 220)
c = pd.read_parquet("data/VariCompactCompanion.parquet")
print(c[["period", "model_mean_g", "mod_min_mass_ratio", "mod_min_mass_ratio_one_sigma", "mod_min_mass_ratio_three_sigma", "alpha"]].describe().round(3).to_string())
for k in ["mod_min_mass_ratio", "mod_min_mass_ratio_one_sigma", "mod_min_mass_ratio_three_sigma"]:
    print(k, "> 0.5:", int((c[k] > 0.5).sum()), "> 1:", int((c[k] > 1).sum()))
print("G<13:", int((c.model_mean_g < 13).sum()), "G<14:", int((c.model_mean_g < 14).sum()))
r = pd.read_csv("results/rv_anomalies.csv", nrows=3)
print(list(r.columns))
r = pd.read_csv("results/rv_anomalies.csv", usecols=["source_id"])
print("rv_anomalies rows", len(r), "overlap", int(c.source_id.isin(r.source_id).sum()))
print("DONE")
