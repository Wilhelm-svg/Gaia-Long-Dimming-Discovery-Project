"""How many of the 94 SIMBAD BLAP controls the #46 rule keeps (from results/blap_controls.csv)."""
import pandas as pd
c = pd.read_csv("results/blap_controls.csv")
has = c.frequency.notna()
for f, a in [(25, 0.14), (20, 0.14), (25, 0.10), (30, 0.15)]:
    k = has & (c.frequency > f) & (c.amp > a) & (c.nfov >= 40) & (c.g < 19.5)
    print(f"freq > {f}, amp > {a}: {int(k.sum())} of {int(has.sum())} with a row, {len(c)} total")
k = has & ~((c.frequency > 25) & (c.amp > 0.14))
print("lost:", c[k][["main_id", "frequency", "amp", "nfov"]].round(3).to_string(index=False))
print("DONE")
