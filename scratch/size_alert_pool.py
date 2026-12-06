"""Size the fading-alert population: how many, what classes, how many unknown."""
import pandas as pd

a = pd.read_csv("data/gaia_alerts_index.csv")
print("columns:", list(a.columns))
a["Date"] = pd.to_datetime(a["Date"], errors="coerce")
FADE = r"\bfad|\bdim|\bdip|declin|\bdrop|\bdecreas"
fade = a.Comment.fillna("").str.contains(FADE, case=False, regex=True)
win = (a.Date >= "2014-07-25") & (a.Date <= "2020-01-20")
dm = a.AlertMag - a.HistoricMag
print(f"all alerts {len(a)}; fade comment {fade.sum()}; in DR4 window {(fade & win).sum()}; "
      f"fade & window & dmag>=0.5 {(fade & win & (dm >= 0.5)).sum()}; dmag>=1 {(fade & win & (dm >= 1)).sum()}")
print("\nClass of fading alerts in window:")
print(a[fade & win].Class.fillna("NaN").value_counts().head(25).to_string())
print("\nAll alerts after window with fade comment:", (fade & (a.Date > "2020-01-20")).sum())
print("DONE")
