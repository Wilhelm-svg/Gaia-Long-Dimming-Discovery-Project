"""Explore v4 signature on the DEV half ONLY (trial_log #24). Prints dev recall for candidate rules
and how many of the 80-pixel v3 base sample would pass (cost proxy needs a wider server query; here we
only look at dev recall and the feature distribution of dev misses)."""
import hashlib, sys
sys.path.insert(0, "src")
import numpy as np, pandas as pd
d = pd.read_csv("results/validation_v1.csv")
d["half"] = [int(hashlib.md5(n.encode()).hexdigest(), 16) % 2 for n in d.Name]
dev = d[d.half == 0].copy()
print("dev", len(dev), "test", int((d.half == 1).sum()))
base = dev.ruwe & dev["ipd_mp<=5"] & dev["G<19.5"] & dev.extgal & dev.scan_angle_ok & dev["n_g>=40"]
print("dev objects passing non-signature cuts:", int(base.sum()))
x = dev[base]
print(x[["g_range", "g_skew", "g_abbe"]].describe().round(3).to_string())
def rule(df, s1=1.5, a1=0.65, a2=0.05, r2=1.0):
    return ((df.g_skew > s1) & (df.g_abbe < a1)) | ((df.g_abbe < a2) & (df.g_range > r2))
for a2 in (0.05, 0.10, 0.15, 0.20):
    for s1 in (1.5, 1.2, 1.0):
        print(f"s1={s1} a2={a2}: dev recall among base = {rule(x, s1=s1, a2=a2).mean():.2f}")
print("DONE")
