"""Follow-up list for the 28 phase-locked dark companions (#62/#63), replacing the 17-object list.
Adds #57 (twin-pair exclusion) and external-RV status where available. Output: docs/followup_targets.md."""
import pandas as pd

d = pd.read_csv("results/dark28.csv", dtype={"source_id": "int64"})
t = pd.read_csv("results/triple_test_robust.csv", dtype={"source_id": "int64"})[["source_id", "v_twin_2s"]]
d = d.merge(t, on="source_id", how="left")
ext = {3798169910636154368: "LAMOST 3 nights + DESI 1 on orbit"}
md = ["# Follow-up targets: 28 phase-locked dark companions (2026-12-08)", "",
      "Each star's Gaia DR4 epoch RVs follow the phase, shape and amplitude that its astrometric orbit predicts for "
      "a dark companion (#62; permutation p < 1.6e-4 after Bonferroni over 318 tests, #63). M2 is the dark-companion "
      "mass from the astrometric mass function (#54c); m2_lower is DPAC's lower bound. K is the predicted RV "
      "semi-amplitude. Triple column: twin main-sequence inner pair excluded at 2 sigma (#57; '-' = not tested).", "",
      "| source_id | RA | Dec | G | P (d) | e | K (km/s) | snr | M2 / m2_lower | M1 | triple excl. | ext. RV |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in d.itertuples():
    tri = "-" if pd.isna(r.v_twin_2s) else ("yes" if r.v_twin_2s == "EXCLUDED_ASTROMETRY" else "no")
    md.append(f"| {r.source_id} | {r.ra:.5f} | {r.dec:+.5f} | {r.gmag:.2f} | {r.period:.2f} | {r.eccentricity:.2f} | "
              f"{r.K_pred:.1f} | {r.snr:.1f} | {r.M2_dark:.2f} / {r.m2_lower:.2f} | {r.m1_used:.2f} | {tri} | "
              f"{ext.get(r.source_id, '-')} |")
open("docs/followup_targets.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print(len(d), "rows written")
print("DONE")
