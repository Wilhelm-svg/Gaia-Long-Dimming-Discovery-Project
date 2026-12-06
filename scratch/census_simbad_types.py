import pandas as pd
s = pd.read_csv("results/alert_census_simbad.csv")
print(s.simbad_otype.value_counts().head(25).to_string())
ev = s[s.simbad_otype == "ev"]
print("\n'ev' entries:", len(ev), " with nbref<=1:", int((ev.simbad_nbref <= 1).sum()))
print("main_id examples:", ev.simbad_main_id.head(8).tolist())
print("\nsimbad_has_alert:", int(s.simbad_has_alert.sum()))
print("DONE")
