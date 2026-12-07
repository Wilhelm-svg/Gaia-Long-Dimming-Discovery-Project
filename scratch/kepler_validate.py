"""#44h validation: our Keplerian fits vs the DR3 SB1 orbits cached by rv_independent.py (data/cache/rv44e_dr3nss)."""
import pandas as pd
k = pd.read_csv("results/rv_kepler.csv", dtype={"source_id": "int64"})
d = pd.read_parquet("data/cache/rv44e_dr3nss.parquet").rename(columns={"period": "P_dr3", "eccentricity": "e_dr3",
                                                                  "semi_amplitude_primary": "K_dr3"})
m = k.merge(d, on="source_id")
m["dP_pct"] = 100 * (m.P / m.P_dr3 - 1)
m["de"] = m.e - m.e_dr3
m["ok"] = (m.dP_pct.abs() < 1) & (m.de.abs() < 0.1)
pd.set_option("display.width", 220)
print(m[["source_id", "name", "nss_solution_type", "P", "P_dr3", "dP_pct", "e", "e_dr3", "de", "K", "K_dr3", "model", "ok"]].round(3).to_string(index=False))
print(f"VALIDATION: {int(m.ok.sum())}/{len(m)} DR3 SB1 orbits recovered (P within 1%, e within 0.1): {'PASS' if m.ok.sum() >= 3 else 'FAIL'}")
print("DONE")
