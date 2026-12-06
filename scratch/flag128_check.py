"""Is phot_ccd_proc_flags bit 128 (G CCDs) tied to the source being fainter than usual? Count, for each
lead, transits with the bit set vs dG from the pre-event median. Output: scratch/flag128_check.txt"""
import numpy as np
import pandas as pd

LEADS = {"Gaia19dpn": (6099341507268272384, 2458550), "Gaia19bis": (5952026151942675328, 2458100),
         "Gaia17akq": (5959498364248569088, 2457380)}


def n128(t):
    v = [int(x) for x in str(t).strip("()[] ").replace(",", " ").split()]
    return int(sum((x & 128) > 0 for x in v[:9]))


with open("scratch/flag128_check.txt", "w") as f:
    for lead, (sid, t_base_end) in LEADS.items():
        d = pd.read_parquet(f"data/lc/{sid}.parquet")
        d["jd"] = d.g_obs_time + 2455197.5
        d["f128"] = d.phot_ccd_proc_flags.apply(n128) > 0
        g0 = d.loc[d.jd < t_base_end, "g_mag"].median()
        d["dG"] = d.g_mag - g0
        for lo, hi in ((-1, 0.1), (0.1, 0.3), (0.3, 0.6), (0.6, 5)):
            s = d[(d.dG > lo) & (d.dG <= hi)]
            f.write(f"{lead}: dG in ({lo},{hi}]: {len(s)} transits, bit-128 set in {int(s.f128.sum())}\n")
        f.write("\n")
