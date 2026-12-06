"""Pre-registration check for the scan-scope selection rule (trial #36): where do the positive controls
fall in asym_m and alert direction? Rule must keep all of them."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import alert_lc
from alert_census import event_features, triage

a = pd.read_csv("data/gaia_alerts_index.csv").set_index("Name")
for n in ["Gaia17bpp", "Gaia19dpn", "Gaia20emj", "Gaia19bis", "Gaia17akq", "Gaia20eil", "Gaia19aow"]:
    f = event_features(alert_lc.fetch(n), np.random.default_rng(1))
    f["triage"] = triage(f)
    print(n, {k: f.get(k) for k in ["triage", "asym_m", "depth", "frac_faint", "starts_faint", "ends_faint", "n_episodes"]},
          "alert_fainter", a.loc[n, "AlertMag"] > a.loc[n, "HistoricMag"])
print("DONE")
