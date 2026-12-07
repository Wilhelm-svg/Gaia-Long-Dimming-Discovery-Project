"""Spectroscopic follow-up list for the 17 RV-confirmed dark-companion candidates (#55-#60): coordinates,
brightness, orbit, predicted primary RV amplitude, and the status of each check. Output: results/followup_targets.csv
and a markdown table in docs/followup_targets.md."""
import numpy as np
import pandas as pd

v = pd.read_csv("results/cc_dark_vet.csv", dtype={"source_id": "int64"})
v = v[v.set == "candidate"]
t = pd.read_csv("results/triple_test_robust.csv", dtype={"source_id": "int64"})[["source_id", "ra", "dec", "v_twin", "v_twin_2s"]]
d = v.merge(t, on="source_id", how="left")
d["triple_excluded_2s"] = d.v_twin_2s.eq("EXCLUDED_ASTROMETRY")
d["grvs_le_12"] = d.grvs <= 12.0
ext = {3798169910636154368: "LAMOST 3 nights + DESI 1: on the Gaia orbit (#58, #60)"}
d["external_rv"] = d.source_id.map(ext).fillna("none found (APOGEE, LAMOST DR6, DESI DR1)")
d["ecc_class"] = np.where(d.eccentricity <= 0.1, "near-circular (post-mass-transfer WD?)", "eccentric (NS-like)")
d["priority"] = (d.triple_excluded_2s.astype(int) * 2 + d.source_id.isin(ext).astype(int) * 2
                 + (d.M2_spec >= 1.3).astype(int) + d.grvs_le_12.astype(int))
d = d.sort_values(["priority", "M2_dark"], ascending=False)
cols = ["source_id", "ra", "dec", "gmag", "bp_rp", "period", "eccentricity", "K_pred", "M2_dark", "M2_spec", "m1_used",
        "grvs", "triple_excluded_2s", "uv", "external_rv", "ecc_class", "priority"]
d[cols].to_csv("results/followup_targets.csv", index=False)
md = ["# Follow-up targets: RV-confirmed dark companions (2026-12-08)", "",
      "Priority = 2 x (inner twin pair excluded at 2 sigma, #57) + 2 x (independent RVs agree) + (RV-based mass >= 1.3) "
      "+ (G_RVS <= 12, pre-registered RV limit). K is the predicted RV semi-amplitude of the visible star "
      "for a dark companion; two spectra at quadrature separate it from a luminous companion.", "",
      "| Gaia DR4 source_id | RA | Dec | G | P (d) | e | K (km/s) | M2 astro / RV (Msun) | M1 | triple excl. | ext. RV | class | prio |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in d.itertuples():
    md.append(f"| {r.source_id} | {r.ra:.5f} | {r.dec:+.5f} | {r.gmag:.2f} | {r.period:.2f} | {r.eccentricity:.2f} | "
              f"{r.K_pred:.1f} | {r.M2_dark:.2f} / {r.M2_spec:.2f} | {r.m1_used:.2f} | {'yes' if r.triple_excluded_2s else 'no'} | "
              f"{'yes' if r.source_id in ext else '-'} | {r.ecc_class.split(' ')[0]} | {r.priority} |")
open("docs/followup_targets.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
print("DONE")
