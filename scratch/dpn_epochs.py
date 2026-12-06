"""Gaia19dpn: DR4 epoch photometry during the 2019 event (G, BP, RP per transit), to test whether
the hour-scale changes in the alert light curve are seen in all three bands. Output: scratch/dpn_epochs.txt"""
import numpy as np
import pandas as pd
d = pd.read_parquet("data/lc/6099341507268272384.parquet").sort_values("g_obs_time")
d["jd"] = d["g_obs_time"] + 2455197.5  # DR4 epoch times are BJD(TCB) - 2455197.5
base = d[d.jd < 2458550]
gb, bb, rb = base.g_mag.median(), base.bp_mag.median(), base.rp_mag.median()
def _n128(t):
    v = [int(x) for x in str(t).strip("()[] ").replace(",", " ").split()]
    return int(sum((x & 128) > 0 for x in v[:9]))  # first 9 entries = G (AF) CCDs
d["flag128"] = d.phot_ccd_proc_flags.apply(_n128)
d["dG"], d["dBP"], d["dRP"] = d.g_mag - gb, d.bp_mag - bb, d.rp_mag - rb
d["dt_h"] = d.jd.diff() * 24
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
with open("scratch/dpn_epochs.txt", "w") as f:
    f.write(f"baseline medians (JD<2458550, n={len(base)}): G {gb:.3f} BP {bb:.3f} RP {rb:.3f}; "
            f"G rms {base.g_mag.std():.3f}; G 5-95% {np.nanpercentile(base.g_mag,95)-np.nanpercentile(base.g_mag,5):.3f}\n")
    nb = (d.loc[d.jd < 2458550, "flag128"] > 0).sum()
    f.write(f"baseline transits with flag 128 on any G CCD: {nb} of {len(base)}\n")
    cols = ["jd", "dt_h", "g_mag", "g_flux_over_error", "dG", "dBP", "dRP", "flag128"]
    f.write(d[d.jd > 2458480][cols].round(3).to_string())
