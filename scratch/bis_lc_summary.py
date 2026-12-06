"""Half-year medians of the Gaia19bis and Gaia17akq alert light curves. Output: scratch/bis_lc_summary.txt"""
import pandas as pd

with open("scratch/bis_lc_summary.txt", "w") as f:
    for name in ("Gaia19bis", "Gaia17akq"):
        a = pd.read_csv(f"data/alert_lc/{name}.csv", skiprows=1)
        a.columns = ["date", "jd", "mag"]
        a["mag"] = pd.to_numeric(a.mag, errors="coerce")
        a = a.dropna()
        a["yr"] = 2000.0 + (a.jd - 2451544.5) / 365.25
        a["bin"] = (a.yr * 2).astype(int) / 2
        s = a.groupby("bin").mag.agg(["count", "median", "min", "max"]).round(2)
        f.write(f"=== {name}: {len(a)} points {a.yr.min():.2f}-{a.yr.max():.2f}\n{s.to_string()}\n\n")
