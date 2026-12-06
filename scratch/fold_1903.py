"""Independent test v2: do ASAS-SN faint epochs fall at the eclipse times predicted by Gaia DR4?
Gaia: f = 0.010486842 +- 2.156e-5 /d  ->  P = 95.358 d, sigma_P = sigma_f / f^2 = 0.196 d.
Predicted eclipse n cycles from the Gaia dip has timing uncertainty |n| x sigma_P (v1 ignored this: error).
Window half-width = 0.6 d (half the ~0.9 d eclipse plus margin) + 3 x |n| x sigma_P.
Null: same windows shifted by random phase, 1000 trials."""
import sys
sys.path.insert(0, "src")
import numpy as np
import asassn

f, sf = 0.010486842299349644, 2.1561433e-5
P, sP = 1 / f, sf / f ** 2
T0 = 2455197.5 + 2770.268
a = asassn.fetch(190305847655407872, 83.091152, 37.684257)
a["rel"] = a["mag"] - a.groupby(["band", "camera"])["mag"].transform("median")
sig = a.groupby(["band", "camera"])["rel"].transform(lambda s: 1.4826 * np.median(np.abs(s))).clip(lower=0.01)
a["faint"] = a["rel"] > 4 * sig
a["faint3"] = a["rel"] > 3 * sig


def in_window(shift):
    n = np.round((a["bjd"] - T0 - shift) / P)
    dt = a["bjd"] - (T0 + shift + n * P)
    return np.abs(dt) < 0.6 + 3 * np.abs(n) * sP, n


w, n = in_window(0.0)
print(f"P = {P:.3f} +- {sP:.3f} d; mean window half-width {np.mean(0.6 + 3 * np.abs(n[w]) * sP):.2f} d")
print(f"epochs in predicted windows: {int(w.sum())} of {len(a)}; faint(>4sig) in windows: {int((w & a['faint']).sum())}; "
      f"faint(>3sig): {int((w & a['faint3']).sum())}")
print(f"median rel mag in windows {a.loc[w, 'rel'].median():.3f}; out {a.loc[~w, 'rel'].median():.3f}")
rng = np.random.default_rng(0)
obs4, obs3 = int((w & a["faint"]).sum()), int((w & a["faint3"]).sum())
null4, null3 = [], []
for _ in range(1000):
    ww, _ = in_window(rng.uniform(0, P))
    null4.append(int((ww & a["faint"]).sum())); null3.append(int((ww & a["faint3"]).sum()))
print(f"null: faint>4sig mean {np.mean(null4):.2f}, P(>= {obs4}) = {np.mean(np.array(null4) >= obs4):.3f}; "
      f"faint>3sig mean {np.mean(null3):.2f}, P(>= {obs3}) = {np.mean(np.array(null3) >= obs3):.3f}")
