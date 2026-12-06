"""Is the 2019.54 NEOWISE fade of Gaia19dpn a qual_frame artefact? Compare W1 by qual_frame in non-event visits."""
import pandas as pd

d = pd.read_parquet("data/cache/neowise_flags_6099341507268272384.parquet")
d["yr"] = 1858.87 + d.mjd / 365.25
d["event"] = (d.yr > 2019.4) & (d.yr < 2019.7)
d = d[d.w1mpro.notna()]
print(d.groupby(["event", "qual_frame"]).w1mpro.agg(["size", "median"]).round(3).to_string())
ne = d[~d.event]
for q in sorted(ne.qual_frame.unique()):
    print(f"non-event qual {q}: median W1 {ne[ne.qual_frame == q].w1mpro.median():.3f} (n={int((ne.qual_frame == q).sum())})")
ev5 = d[d.event & (d.qual_frame == 5)].w1mpro.median()
ne5 = ne[ne.qual_frame == 5].w1mpro.median()
print(f"same-quality comparison (qual 5): event {ev5:.3f} vs non-event {ne5:.3f} -> dW1 {ev5 - ne5:+.3f}")
print("DONE")
