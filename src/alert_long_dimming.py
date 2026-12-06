"""Separate search for Gaia17bpp-like events that occupy much of the DR4 baseline.

Summary range+Abbe cannot determine whether a long state is fading or brightening. Gaia Science
Alert comments provide the missing historical direction and duration. This script ranks public alert
fades for scientific follow-up; it does not claim the alerts themselves are newly discovered.
Requires results/validation_v1.csv from validate_alerts.py.
"""
import pandas as pd

from tap import RESULTS

LONG = r"long|slow|over\s+\d|year|month|\b\d{2,4}\s*d(?:ay)?"
EXCLUDE = r"SN|supernova|QSO|quasar|AGN|BL Lac|blazar|\bCV\b|cataclysmic|nova|microlens|galaxy"


def main():
    d = pd.read_csv(RESULTS / "validation_v1.csv", dtype={"source_id": "int64"})
    comment = d.Comment.fillna("")
    keep = comment.str.contains(LONG, case=False, regex=True) & ~comment.str.contains(EXCLUDE, case=False, regex=True)
    keep &= ~d.best_class.fillna("").isin(["AGN", "QSO", "SN", "CV"])
    out = d[keep].copy()
    out["alert_depth"] = out.AlertMag - out.HistoricMag
    out["unclassified_dr4"] = out.best_class.isna() | out.best_class.isin(["S", "SYST"])
    out = out.sort_values(["unclassified_dr4", "alert_depth"], ascending=[False, False])
    cols = ["Name", "source_id", "Date", "RaDeg", "DecDeg", "HistoricMag", "AlertMag", "alert_depth",
            "Comment", "best_class", "g_range", "g_skew", "g_abbe", "unclassified_dr4"]
    out[cols].to_csv(RESULTS / "alert_long_dimmers.csv", index=False)
    print(f"{len(d)} alert dimmers -> {len(out)} long/slow candidates; {int(out.unclassified_dr4.sum())} unclassified")
    print(out[cols].head(40).to_string(index=False, max_colwidth=70))
    print("DONE")


if __name__ == "__main__":
    main()
