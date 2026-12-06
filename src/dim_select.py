"""Select directional track-B5 hits worth reviewing.

Only instrumental scan-angle failures are removed. DR4 variability class is ranking evidence, not a
veto: a known LPV/ECL/YSO can still have an unreported event. The review order favours non-ordinary
classes, the novelty gap (giants or dec < -30), low-YSO-density fields, and larger depth. Each sky
pixel is capped so one star-forming region cannot dominate.
Usage: python src/dim_select.py data/dimming5_....parquet [N]
"""
import sys

import pandas as pd

from tap import DATA

MAX_PER_PIXEL = 6
ORDINARY = {"LPV", "RR", "CEP", "DSCT|SXPHE", "ECL", "ELL", "RS", "SOLARLIKE", "M", "T2CEP", "ACV"}


def class_keep(df):
    """Compatibility helper: v5 never rejects a source solely from its DR4 class."""
    return pd.Series(True, index=df.index)


def main(path, n=60):
    df = pd.read_parquet(path)
    n0 = len(df)
    df = df[~df["spurious"]].copy()
    in_lpv = df["in_vari_long_period_variable"].astype(str).str.lower() == "true"
    df["ordinary_class"] = df["best_class"].isin(ORDINARY) | in_lpv
    df["in_gap"] = df["giant"].fillna(False).astype(bool) | (df["dec"] < -30)
    # Selection effect: one star-forming region (e.g. Carina, pixel 2376) can dominate with YSO
    # dippers, a known class. Flag pixels where YSOs are common and cap each pixel's share.
    yso_frac = df.groupby("hpx4")["best_class"].transform(lambda s: (s == "YSO").mean())
    df["sfr_field"] = yso_frac > 0.2
    df = df.sort_values(["in_gap", "ordinary_class", "g_range"], ascending=[False, True, False])
    df = df.groupby("hpx4", group_keys=False).head(MAX_PER_PIXEL)
    df = df.sort_values(["sfr_field", "ordinary_class", "in_gap", "g_range"],
                        ascending=[True, True, False, False])
    out = DATA / "dimming_review_pool.parquet"
    df.head(n).to_parquet(out, index=False)
    print(f"{n0} hits -> {len(df)} after scan-angle filtering and per-pixel cap; "
          f"{int(df['in_gap'].sum())} in the gap; top {min(n, len(df))} -> {out}")
    print(df["best_class"].fillna("NONE").value_counts().to_string())
    cols = ["source_id", "gmag", "bp_rp", "abs_g", "giant", "dec", "g_range", "g_skew", "g_abbe", "chroma", "best_class"]
    print(df[cols].head(30).to_string())


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60)
