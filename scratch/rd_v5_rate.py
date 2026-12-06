"""How many all-sky v5 hits are main-sequence red dwarfs? Sets the expected all-sky yield of a
dwarf-only v5 run (3072 level-4 pixels) from the pixels already queried."""
import glob
import pandas as pd

import sys
import numpy as np
sys.path.insert(0, "src")
from dimming import scan_angle_flag

fs = sorted(glob.glob("data/cache/dim5_s1.2_a0.65_r0.45_hpx4_*.parquet"))
print(len(fs), "cached v5 pixels")
d = pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates("source_id")
npix = len(fs)
d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100)
d = d[~scan_angle_flag(d)]
rd = d[(d.bp_rp > 1.5) & (d.abs_g > 6.5) & (d.plx_snr > 5)]
print(f"pixels {npix}; hits after scan-angle {len(d)}; red-dwarf MS {len(rd)}; off-plane |b|>10: {(rd.b.abs() > 10).sum()}")
print("expected all-sky red-dwarf hits:", round(len(rd) / npix * 3072))
print(rd[["source_id", "gmag", "bp_rp", "abs_g", "g_range", "g_skew", "g_abbe", "b", "best_class", "in_vari_yso",
          "in_vari_eclipsing_binary"]].sort_values("g_range").to_string())
print("DONE")
