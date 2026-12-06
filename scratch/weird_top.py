"""Trial #41 bookkeeping: what is in the top 2% weirdness, and how many are new dippers?"""
import pandas as pd

w = pd.read_csv("results/weirdness.csv")
t = w[w.pct >= 98].copy()
done = set()
for f in ("alert_census.csv", "alert_census_post.csv", "alert_census_scan.csv"):
    done |= set(pd.read_csv(f"results/{f}", usecols=["Name"]).Name)
t["in_census"] = t.Name.isin(done)
t["dipper"] = (t.asym_m > 0.25) & (t.depth >= 0.8)
t["burst"] = t.asym_m < -0.25
print("top 2%:", len(t), "| in census:", int(t.in_census.sum()), "| dippers:", int(t.dipper.sum()),
      "| new dippers:", int((t.dipper & ~t.in_census).sum()), "| bursting:", int(t.burst.sum()))
with pd.option_context("display.width", 250, "display.max_colwidth", 80):
    print(t[t.dipper][["Name", "pct", "in_census", "n_g", "depth", "asym_m", "longest_faint_d", "Comment"]].round(2).to_string(index=False))
print("DONE")
