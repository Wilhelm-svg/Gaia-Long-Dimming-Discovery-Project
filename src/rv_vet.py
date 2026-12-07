"""Trial #44e vetting of RV ORBIT_CANDIDATEs (results/rv_epochs_robust.csv): the RVS window (~12" x 1.8"
on the sky) can include a neighbour, whose spectrum then moves the measured RV (expected false positive
logged in #44b). Flag CONTAMINATION_RISK if a Gaia source within 12" is brighter than G_target + 1.
SIMBAD status: 'SB*'/'EB*' types mean the binarity is already known.
Output: results/rv_candidates.csv. Usage: python src/rv_vet.py
"""
import numpy as np
import pandas as pd

from tap import RESULTS, query, save_csv

R = 12.0


def neighbours(r):
    d = query(f"""SELECT source_id, ra, dec, phot_g_mean_mag AS g FROM gaiadr4.gaia_source
        WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {R / 3600}))""",
              name=f"rv44e_nb_{r.source_id}")
    d = d[d.source_id != r.source_id]
    sep = np.hypot((d.ra - r.ra) * np.cos(np.radians(r.dec)), d.dec - r.dec) * 3600
    b = d[d.g < r.gmag + 1]
    return {"source_id": r.source_id, "n_nb12": len(d), "n_bright_nb": len(b),
            "nb_min_sep": float(sep.min()) if len(d) else np.nan, "nb_bright_g": float(b.g.min()) if len(b) else np.nan}


def main():
    e = pd.read_csv(RESULTS / "rv_epochs_robust.csv", dtype={"source_id": "int64"})
    a = pd.read_csv(RESULTS / "rv_anomalies.csv", dtype={"source_id": "int64"})[["source_id", "ra", "dec"]]
    c = e[e.verdict == "ORBIT_CANDIDATE"].merge(a, on="source_id", how="left", suffixes=("", "_a"))
    for k in ("ra", "dec"):
        if f"{k}_a" in c:
            c[k] = c[k].fillna(c[f"{k}_a"])
    c = c.merge(pd.DataFrame([neighbours(r) for r in c.itertuples()]), on="source_id")
    otype = c.simbad_otype.fillna("")
    c["status"] = np.where(c.n_bright_nb > 0, "CONTAMINATION_RISK",
                           np.where(otype.str.contains("SB|EB"), "KNOWN_BINARY", "BINARITY_UNKNOWN"))
    save_csv(c, RESULTS / "rv_candidates.csv")
    print(c.status.value_counts().to_string())
    cols = ["source_id", "gmag", "abs_g", "bp_rp", "amp_clean", "n_epochs", "period_d", "K", "f_m", "n_bright_nb",
            "nb_min_sep", "nb_bright_g", "simbad_id", "simbad_otype", "status"]
    pd.set_option("display.width", 250)
    print(c.sort_values(["status", "f_m"], ascending=[True, False])[cols].round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
